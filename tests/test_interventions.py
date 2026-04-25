"""
test_interventions.py — Unit tests for all five intervention modules (Phase 4).
"""

import pytest
import geopandas as gpd
from shapely.geometry import LineString

from src.kpi.calculator import compute_per_edge_kpis
from src.interventions import (
    add_trees, remove_lane, add_bus_stop, add_bike_lane, upgrade_led_lighting,
)


def _make_edges():
    data = {
        "u": [1, 2], "v": [2, 3], "key": [0, 0],
        "highway": ["primary", "residential"],
        "lanes":   [4, 2],
        "maxspeed":[50.0, 30.0],
        "length":  [500.0, 200.0],
        "geometry": [
            LineString([(77.58, 12.93), (77.59, 12.93)]),
            LineString([(77.59, 12.93), (77.60, 12.93)]),
        ],
    }
    return gpd.GeoDataFrame(data, crs="EPSG:4326").set_index(["u", "v", "key"])


@pytest.fixture
def enriched_edges():
    return compute_per_edge_kpis(_make_edges())


class TestAddTrees:
    def test_canopy_added(self, enriched_edges):
        out, meta = add_trees(enriched_edges, (1, 2, 0), n=10, canopy_type="medium")
        assert out.loc[(1, 2, 0), "tree_canopy_m2"] == 250.0  # 10 × 25 m²

    def test_pm25_reduction_positive(self, enriched_edges):
        _, meta = add_trees(enriched_edges, (1, 2, 0), n=10)
        assert meta["pm25_reduction_g_day"] > 0

    def test_cost_scales_with_n(self, enriched_edges):
        _, m10 = add_trees(enriched_edges, (1, 2, 0), n=10)
        _, m20 = add_trees(enriched_edges, (1, 2, 0), n=20)
        assert m20["cost_inr"] == pytest.approx(m10["cost_inr"] * 2)

    def test_conflict_multiplier_applied(self, enriched_edges):
        _, meta = add_trees(enriched_edges, (1, 2, 0), n=10, conflict_multiplier=1.4)
        assert meta["cost_inr"] == pytest.approx(10 * 15_000 * 1.4)


class TestRemoveLane:
    def test_lanes_decrease(self, enriched_edges):
        before = int(enriched_edges.loc[(1, 2, 0), "lanes"])
        out, _ = remove_lane(enriched_edges, (1, 2, 0))
        assert out.loc[(1, 2, 0), "lanes"] == before - 1

    def test_flow_decreases(self, enriched_edges):
        before = float(enriched_edges.loc[(1, 2, 0), "flow_veh_h"])
        out, _ = remove_lane(enriched_edges, (1, 2, 0))
        assert out.loc[(1, 2, 0), "flow_veh_h"] < before

    def test_skips_single_lane(self, enriched_edges):
        enriched_edges.loc[(1, 2, 0), "lanes"] = 1
        out, meta = remove_lane(enriched_edges, (1, 2, 0))
        assert meta.get("status", "").startswith("skipped")


class TestAddBusStop:
    def test_bus_stop_flag(self, enriched_edges):
        out, _ = add_bus_stop(enriched_edges, (1, 2, 0))
        assert out.loc[(1, 2, 0), "bus_stop"] is True or out.loc[(1, 2, 0), "bus_stop"] == True

    def test_flow_decreases_8pct(self, enriched_edges):
        before = float(enriched_edges.loc[(1, 2, 0), "flow_veh_h"])
        out, _ = add_bus_stop(enriched_edges, (1, 2, 0))
        assert out.loc[(1, 2, 0), "flow_veh_h"] == pytest.approx(before * 0.92)


class TestAddBikeLane:
    def test_bike_lane_flag(self, enriched_edges):
        out, _ = add_bike_lane(enriched_edges, (1, 2, 0))
        assert out.loc[(1, 2, 0), "bike_lane"] == True

    def test_lanes_decrease(self, enriched_edges):
        before = int(enriched_edges.loc[(1, 2, 0), "lanes"])
        out, _ = add_bike_lane(enriched_edges, (1, 2, 0))
        assert out.loc[(1, 2, 0), "lanes"] == before - 1

    def test_flow_decreases_10pct(self, enriched_edges):
        before = float(enriched_edges.loc[(1, 2, 0), "flow_veh_h"])
        out, _ = add_bike_lane(enriched_edges, (1, 2, 0))
        assert out.loc[(1, 2, 0), "flow_veh_h"] == pytest.approx(before * 0.90)


class TestUpgradeLED:
    def test_led_flag(self, enriched_edges):
        out, _ = upgrade_led_lighting(enriched_edges, (1, 2, 0))
        assert out.loc[(1, 2, 0), "led_lighting"] == True

    def test_co2_decreases(self, enriched_edges):
        before = float(enriched_edges.loc[(1, 2, 0), "co2_kg_day"])
        out, _ = upgrade_led_lighting(enriched_edges, (1, 2, 0))
        assert out.loc[(1, 2, 0), "co2_kg_day"] <= before

    def test_cost_positive(self, enriched_edges):
        _, meta = upgrade_led_lighting(enriched_edges, (1, 2, 0))
        assert meta["cost_inr"] > 0
