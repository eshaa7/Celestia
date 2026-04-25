"""
bike_lane.py — Intervention: Add a protected bike lane to a road edge.

Effect on KPIs:
  - CO₂ ↓ (10 % modal shift: car → bicycle, zero emissions)
  - Walkability ↑ (bike_lane flag improves walkability score)

Mechanism: equivalent to lane removal + bike_lane flag.

Cost: ₹1,200,000 per 100 m × conflict_multiplier
"""

import geopandas as gpd

FLOW_REDUCTION_FACTOR = 0.90   # 10 % car trip reduction
COST_PER_100M_INR     = 1_200_000


def add_bike_lane(
    edges: gpd.GeoDataFrame,
    edge_index,
    conflict_multiplier: float = 1.0,
) -> tuple[gpd.GeoDataFrame, dict]:
    """
    Convert one lane to a protected bike lane on the specified edge.

    Args:
        edges:               GeoDataFrame of road edges.
        edge_index:          Index label (u, v, key) of the target edge.
        conflict_multiplier: Cost multiplier from the conflict engine.

    Returns:
        (updated_edges, metadata_dict)
    """
    edges = edges.copy()

    # Remove one traffic lane
    current_lanes = int(edges.loc[edge_index, "lanes"]) if "lanes" in edges.columns else 2
    new_lanes = max(1, current_lanes - 1)
    edges.loc[edge_index, "lanes"]     = new_lanes
    edges.loc[edge_index, "bike_lane"] = True

    # Apply modal shift multiplier (cumulative)
    prev_mult = float(edges.loc[edge_index, "flow_multiplier"]) if "flow_multiplier" in edges.columns else 1.0
    edges.loc[edge_index, "flow_multiplier"] = prev_mult * FLOW_REDUCTION_FACTOR

    length_m = edges.loc[edge_index, "length"] if "length" in edges.columns else 100.0
    cost = (length_m / 100.0) * COST_PER_100M_INR * conflict_multiplier

    meta = {
        "intervention":      "add_bike_lane",
        "edge_index":        edge_index,
        "lanes_before":      current_lanes,
        "lanes_after":       new_lanes,
        "flow_reduction_pct": (1 - FLOW_REDUCTION_FACTOR) * 100,
        "cost_inr":          cost,
        "conflict_multiplier": conflict_multiplier,
    }
    return edges, meta
