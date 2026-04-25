"""
trees.py — Intervention: Add street trees to a road edge.

Effect on KPIs:
  - PM2.5 ↓ (canopy captures particulates)
  - Walkability ↑ (shade_factor increases)

Cost: base ₹15,000 per tree × conflict_multiplier
"""

import copy
import geopandas as gpd

# Canopy area (m²) by tree type
CANOPY_AREA = {
    "small":  12.0,   # e.g. flowering ornamentals
    "medium": 25.0,   # e.g. neem, peepal (young)
    "large":  50.0,   # e.g. rain tree, banyan
}

# PM2.5 capture rate: grams per m² canopy per day
PM25_CAPTURE_G_PER_M2_DAY = 0.006

COST_PER_TREE_INR = 15_000  # base cost per tree in INR


def add_trees(
    edges: gpd.GeoDataFrame,
    edge_index,
    n: int = 10,
    canopy_type: str = "medium",
    conflict_multiplier: float = 1.0,
) -> tuple[gpd.GeoDataFrame, dict]:
    """
    Plant `n` trees along the specified edge.

    Args:
        edges:               GeoDataFrame of road edges.
        edge_index:          Index label (u, v, key) of the target edge.
        n:                   Number of trees to plant.
        canopy_type:         One of 'small', 'medium', 'large'.
        conflict_multiplier: Cost multiplier from the conflict engine.

    Returns:
        (updated_edges, metadata_dict)
    """
    edges = edges.copy()
    canopy_m2 = CANOPY_AREA.get(canopy_type, CANOPY_AREA["medium"])

    # Accumulate canopy on the edge (additive so multiple calls stack)
    prev_canopy = float(edges.loc[edge_index, "tree_canopy_m2"]) if "tree_canopy_m2" in edges.columns else 0.0
    new_canopy  = prev_canopy + n * canopy_m2
    edges.loc[edge_index, "tree_canopy_m2"] = new_canopy

    # Shade factor 0–1 (caps at 1.0); used by walkability scorer
    edges.loc[edge_index, "shade_factor"] = min(1.0, new_canopy / 500.0)

    # PM2.5 reduction: store cumulative value for KPI engine to deduct
    pm25_reduction = n * canopy_m2 * PM25_CAPTURE_G_PER_M2_DAY
    prev_reduction = float(edges.loc[edge_index, "pm25_reduction_g_day"]) if "pm25_reduction_g_day" in edges.columns else 0.0
    edges.loc[edge_index, "pm25_reduction_g_day"] = prev_reduction + pm25_reduction

    cost = n * COST_PER_TREE_INR * conflict_multiplier

    meta = {
        "intervention":         "add_trees",
        "edge_index":           edge_index,
        "n_trees":              n,
        "canopy_type":          canopy_type,
        "canopy_added_m2":      n * canopy_m2,
        "pm25_reduction_g_day": pm25_reduction,
        "cost_inr":             cost,
        "conflict_multiplier":  conflict_multiplier,
    }
    return edges, meta

