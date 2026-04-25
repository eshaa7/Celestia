"""
bus_stop.py — Intervention: Add a bus stop on a road edge.

Effect on KPIs:
  - CO₂ ↓ (8 % modal shift: car → bus)
  - Walkability ↑ (transit access improves pedestrian utility)

Cost: fixed ₹250,000 per bus stop × conflict_multiplier
"""

import geopandas as gpd

FLOW_REDUCTION_FACTOR  = 0.92   # 8 % car trip reduction
COST_PER_BUS_STOP_INR  = 250_000


def add_bus_stop(
    edges: gpd.GeoDataFrame,
    edge_index,
    conflict_multiplier: float = 1.0,
) -> tuple[gpd.GeoDataFrame, dict]:
    """
    Add a bus stop to the specified edge.

    Args:
        edges:               GeoDataFrame of road edges.
        edge_index:          Index label (u, v, key) of the target edge.
        conflict_multiplier: Cost multiplier from the conflict engine.

    Returns:
        (updated_edges, metadata_dict)
    """
    edges = edges.copy()

    # Flag the bus stop presence (used by walkability scorer)
    edges.loc[edge_index, "bus_stop"] = True

    # Apply modal shift multiplier (cumulative)
    prev_mult = float(edges.loc[edge_index, "flow_multiplier"]) if "flow_multiplier" in edges.columns else 1.0
    edges.loc[edge_index, "flow_multiplier"] = prev_mult * FLOW_REDUCTION_FACTOR

    cost = COST_PER_BUS_STOP_INR * conflict_multiplier

    meta = {
        "intervention":       "add_bus_stop",
        "edge_index":         edge_index,
        "flow_reduction_pct": (1 - FLOW_REDUCTION_FACTOR) * 100,
        "cost_inr":           cost,
        "conflict_multiplier": conflict_multiplier,
    }
    return edges, meta
