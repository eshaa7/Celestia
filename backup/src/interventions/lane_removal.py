"""
lane_removal.py — Intervention: Remove one lane from a road edge.

Effect on KPIs:
  - CO₂ ↓ (reduced vehicle capacity → 5 % modal shift)
  - Walkability ↑ (narrower road → safer for pedestrians)

Cost: base ₹800,000 per 100 m of lane removed × conflict_multiplier
"""

import geopandas as gpd

FLOW_REDUCTION_FACTOR = 0.95   # 5 % traffic reduction from lane removal
COST_PER_100M_INR     = 800_000


def remove_lane(
    edges: gpd.GeoDataFrame,
    edge_index,
    conflict_multiplier: float = 1.0,
) -> tuple[gpd.GeoDataFrame, dict]:
    """
    Remove one traffic lane from the specified edge.

    Args:
        edges:               GeoDataFrame of road edges.
        edge_index:          Index label (u, v, key) of the target edge.
        conflict_multiplier: Cost multiplier from the conflict engine.

    Returns:
        (updated_edges, metadata_dict)
    """
    edges = edges.copy()

    current_lanes = int(edges.loc[edge_index, "lanes"]) if "lanes" in edges.columns else 2
    if current_lanes <= 1:
        return edges, {
            "intervention": "remove_lane",
            "edge_index": edge_index,
            "status": "skipped — already 1 lane",
            "cost_inr": 0.0,
        }

    new_lanes = current_lanes - 1
    edges.loc[edge_index, "lanes"] = new_lanes

    # Apply modal shift multiplier (cumulative)
    prev_mult = float(edges.loc[edge_index, "flow_multiplier"]) if "flow_multiplier" in edges.columns else 1.0
    edges.loc[edge_index, "flow_multiplier"] = prev_mult * FLOW_REDUCTION_FACTOR

    length_m = edges.loc[edge_index, "length"] if "length" in edges.columns else 100.0
    cost = (length_m / 100.0) * COST_PER_100M_INR * conflict_multiplier

    meta = {
        "intervention":      "remove_lane",
        "edge_index":        edge_index,
        "lanes_before":      current_lanes,
        "lanes_after":       new_lanes,
        "flow_reduction_pct": (1 - FLOW_REDUCTION_FACTOR) * 100,
        "cost_inr":          cost,
        "conflict_multiplier": conflict_multiplier,
    }
    return edges, meta
