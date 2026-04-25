"""
test_conflict_engine.py — Unit tests for the utility conflict engine (Phase 3).
"""

import pytest
import geopandas as gpd
from shapely.geometry import LineString, Point

from src.utils.conflict import detect_conflicts
from src.kpi.calculator import compute_per_edge_kpis


def _make_edges():
    data = {
        "u": [1], "v": [2], "key": [0],
        "highway": ["primary"],
        "lanes":   [4],
        "maxspeed":[50.0],
        "length":  [200.0],
        "geometry": [LineString([(77.580, 12.930), (77.582, 12.930)])],
    }
    return gpd.GeoDataFrame(data, crs="EPSG:4326").set_index(["u", "v", "key"])


def _make_utility_crossing():
    """A utility line that crosses the road edge."""
    data = {
        "utility_type": ["water"],
        "geometry": [LineString([(77.581, 12.929), (77.581, 12.931)])],
    }
    return gpd.GeoDataFrame(data, crs="EPSG:4326")


def _make_utility_far():
    """A utility line 500 m away — no conflict."""
    data = {
        "utility_type": ["telecom"],
        "geometry": [LineString([(77.590, 12.940), (77.591, 12.940)])],
    }
    return gpd.GeoDataFrame(data, crs="EPSG:4326")


class TestDetectConflicts:
    def test_no_utilities_no_conflict(self):
        edges = compute_per_edge_kpis(_make_edges())
        out   = detect_conflicts(edges, None)
        assert out.loc[(1, 2, 0), "conflict"] == False
        assert out.loc[(1, 2, 0), "cost_multiplier"] == 1.0

    def test_crossing_utility_detected(self):
        edges = compute_per_edge_kpis(_make_edges())
        utils = _make_utility_crossing()
        out   = detect_conflicts(edges, utils)
        assert out.loc[(1, 2, 0), "conflict"] == True
        assert out.loc[(1, 2, 0), "n_conflicts"] >= 1
        assert out.loc[(1, 2, 0), "cost_multiplier"] > 1.0

    def test_far_utility_no_conflict(self):
        edges = compute_per_edge_kpis(_make_edges())
        utils = _make_utility_far()
        out   = detect_conflicts(edges, utils)
        assert out.loc[(1, 2, 0), "conflict"] == False

    def test_multiplier_formula(self):
        """cost_multiplier = 1.0 + 0.20 × n_conflicts."""
        edges = compute_per_edge_kpis(_make_edges())
        utils = _make_utility_crossing()
        out   = detect_conflicts(edges, utils)
        n     = out.loc[(1, 2, 0), "n_conflicts"]
        expected = min(1.0 + 0.20 * n, 2.5)
        assert out.loc[(1, 2, 0), "cost_multiplier"] == pytest.approx(expected, abs=0.01)

    def test_warnings_populated(self):
        edges = compute_per_edge_kpis(_make_edges())
        utils = _make_utility_crossing()
        out   = detect_conflicts(edges, utils)
        warnings = out.loc[(1, 2, 0), "warnings"]
        assert isinstance(warnings, list)
        assert len(warnings) > 0
