"""
test_kpi.py — Unit tests for the KPI computation engine (Phase 2).
"""

import pytest
import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString

from src.kpi.calculator import (
    compute_co2, compute_pm25, compute_walkability,
    compute_per_edge_kpis, compute_all_kpis,
    FLEET_CO2_FACTOR, FLEET_PM25_FACTOR,
)


def _make_edges(**overrides):
    """Create a minimal 2-edge GeoDataFrame for testing."""
    data = {
        "u": [1, 2], "v": [2, 3], "key": [0, 0],
        "highway":  ["primary",   "residential"],
        "lanes":    [4,            2],
        "maxspeed": [50.0,         30.0],
        "length":   [500.0,        200.0],
        "geometry": [
            LineString([(77.58, 12.93), (77.59, 12.93)]),
            LineString([(77.59, 12.93), (77.60, 12.93)]),
        ],
    }
    data.update(overrides)
    return gpd.GeoDataFrame(data, crs="EPSG:4326").set_index(["u", "v", "key"])


class TestCO2:
    def test_co2_positive(self):
        edges = _make_edges()
        assert compute_co2(edges) > 0

    def test_more_lanes_more_co2(self):
        few  = _make_edges(lanes=[2, 2])
        many = _make_edges(lanes=[8, 8])
        assert compute_co2(many) > compute_co2(few)

    def test_longer_road_more_co2(self):
        short = _make_edges(length=[100.0, 100.0])
        long_ = _make_edges(length=[1000.0, 1000.0])
        assert compute_co2(long_) > compute_co2(short)


class TestPM25:
    def test_pm25_positive(self):
        edges = _make_edges()
        assert compute_pm25(edges) > 0

    def test_pm25_proportional_to_co2(self):
        """PM2.5 and CO2 should scale together (same VKT)."""
        edges = _make_edges()
        co2   = compute_co2(edges)
        pm25  = compute_pm25(edges)
        # Ratio should match fleet-weighted factor ratio
        expected_ratio = FLEET_PM25_FACTOR / FLEET_CO2_FACTOR
        assert abs((pm25 / co2) - expected_ratio) < 0.01


class TestWalkability:
    def test_score_range(self):
        edges = _make_edges()
        score = compute_walkability(edges)
        assert 0.0 <= score <= 100.0

    def test_low_speed_higher_walk(self):
        slow = _make_edges(maxspeed=[20.0, 20.0], lanes=[1, 1])
        fast = _make_edges(maxspeed=[80.0, 80.0], lanes=[6, 6])
        assert compute_walkability(slow) > compute_walkability(fast)

    def test_bike_lane_increases_walkability(self):
        edges = _make_edges()
        edges_enriched = compute_per_edge_kpis(edges)
        edges_enriched["bike_lane"] = False
        base = compute_walkability(edges_enriched)

        edges_with_bike = edges_enriched.copy()
        edges_with_bike["bike_lane"] = True
        improved = compute_walkability(edges_with_bike)

        assert improved > base


class TestComputeAllKpis:
    def test_returns_all_keys(self):
        edges = _make_edges()
        kpis  = compute_all_kpis(edges)
        for key in ["co2_kg_day", "pm25_g_day", "walkability", "total_length_km", "edge_count"]:
            assert key in kpis

    def test_edge_count(self):
        edges = _make_edges()
        kpis  = compute_all_kpis(edges)
        assert kpis["edge_count"] == 2

    def test_total_length(self):
        edges = _make_edges()
        kpis  = compute_all_kpis(edges)
        assert abs(kpis["total_length_km"] - 0.7) < 0.01
