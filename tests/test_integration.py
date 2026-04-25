"""
test_integration.py — Integration test: load graph → apply interventions → assert KPI deltas.
"""

import pytest
import geopandas as gpd
from shapely.geometry import LineString

from src.kpi.calculator import compute_per_edge_kpis, compute_all_kpis
from src.engine.pipeline import apply_pipeline


def _make_edges():
    data = {
        "u": [1, 2, 3], "v": [2, 3, 4], "key": [0, 0, 0],
        "highway": ["primary", "secondary", "residential"],
        "lanes":   [4, 3, 2],
        "maxspeed":[50.0, 40.0, 30.0],
        "length":  [500.0, 300.0, 200.0],
        "geometry": [
            LineString([(77.58, 12.93), (77.585, 12.93)]),
            LineString([(77.585, 12.93), (77.59, 12.93)]),
            LineString([(77.59, 12.93), (77.60, 12.93)]),
        ],
    }
    return gpd.GeoDataFrame(data, crs="EPSG:4326").set_index(["u", "v", "key"])


@pytest.fixture
def baseline_edges():
    return compute_per_edge_kpis(_make_edges())


class TestPipelineIntegration:
    def test_single_intervention_trees(self, baseline_edges):
        specs = [{"name": "add_trees", "edge_index": (1, 2, 0), "params": {"n": 20}}]
        result = apply_pipeline(baseline_edges, specs, utilities=None)
        assert "kpis" in result
        assert "edges" in result
        assert "total_cost_inr" in result
        assert result["total_cost_inr"] > 0

    def test_three_interventions_co2_drops(self, baseline_edges):
        baseline = compute_all_kpis(baseline_edges)
        specs = [
            {"name": "add_bike_lane",  "edge_index": (1, 2, 0), "params": {}},
            {"name": "add_bus_stop",   "edge_index": (2, 3, 0), "params": {}},
            {"name": "remove_lane",    "edge_index": (3, 4, 0), "params": {}},
        ]
        result = apply_pipeline(baseline_edges, specs, utilities=None)
        after = result["kpis"]
        assert after["co2_kg_day"] < baseline["co2_kg_day"], "CO₂ should drop after interventions"

    def test_walkability_improves_with_bike_lane(self, baseline_edges):
        baseline = compute_all_kpis(baseline_edges)
        specs = [{"name": "add_bike_lane", "edge_index": (1, 2, 0), "params": {}}]
        result = apply_pipeline(baseline_edges, specs, utilities=None)
        assert result["kpis"]["walkability"] >= baseline["walkability"]

    def test_cost_positive_for_all_interventions(self, baseline_edges):
        specs = [
            {"name": "add_trees",            "edge_index": (1, 2, 0), "params": {"n": 10}},
            {"name": "add_bike_lane",         "edge_index": (1, 2, 0), "params": {}},
            {"name": "add_bus_stop",          "edge_index": (2, 3, 0), "params": {}},
            {"name": "remove_lane",           "edge_index": (3, 4, 0), "params": {}},
            {"name": "upgrade_led_lighting",  "edge_index": (1, 2, 0), "params": {}},
        ]
        result = apply_pipeline(baseline_edges, specs, utilities=None)
        assert result["total_cost_inr"] > 0

    def test_no_utilities_multiplier_is_one(self, baseline_edges):
        specs = [{"name": "add_trees", "edge_index": (1, 2, 0), "params": {"n": 5}}]
        result = apply_pipeline(baseline_edges, specs, utilities=None)
        meta   = result["interventions"][0]
        assert meta["conflict_multiplier"] == 1.0

    def test_invalid_intervention_raises(self, baseline_edges):
        with pytest.raises(ValueError, match="Unknown intervention"):
            apply_pipeline(baseline_edges, [{"name": "paint_rainbow", "edge_index": (1, 2, 0)}])
