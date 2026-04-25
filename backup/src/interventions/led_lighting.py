"""
led_lighting.py — Intervention: Upgrade street lighting to LED.

Effect on KPIs:
  - CO₂ ↓ (electricity savings: 100 W → 40 W per luminaire)
  - Safety score ↑ (flagged for UI display)

Assumptions:
  - 1 luminaire per 30 m of road (Indian road standard)
  - 12 h/day operation
  - Indian grid emission factor: 0.82 kg CO₂ / kWh (CEA 2023)

Cost: ₹18,000 per luminaire × conflict_multiplier
"""

import geopandas as gpd

OLD_WATT          = 100.0     # sodium vapour lamp
NEW_WATT          = 40.0      # LED equivalent
HOURS_PER_DAY     = 12.0
SPACING_M         = 30.0      # one luminaire every 30 m
GRID_FACTOR_KG_KWH = 0.82    # kg CO₂ per kWh (India CEA 2023)
COST_PER_LUMINAIRE = 18_000  # INR


def upgrade_led_lighting(
    edges: gpd.GeoDataFrame,
    edge_index,
    conflict_multiplier: float = 1.0,
) -> tuple[gpd.GeoDataFrame, dict]:
    """
    Upgrade street luminaires to LED on the specified edge.

    Args:
        edges:               GeoDataFrame of road edges.
        edge_index:          Index label (u, v, key) of the target edge.
        conflict_multiplier: Cost multiplier from the conflict engine.

    Returns:
        (updated_edges, metadata_dict)
    """
    edges = edges.copy()

    length_m      = float(edges.loc[edge_index, "length"]) if "length" in edges.columns else 100.0
    n_luminaires  = max(1, int(length_m / SPACING_M))

    # Energy saved per day in kWh
    watt_saved        = OLD_WATT - NEW_WATT                          # 60 W saved per unit
    energy_saved_kwh  = n_luminaires * watt_saved / 1000 * HOURS_PER_DAY

    # CO₂ reduction from grid
    co2_reduction_kg  = energy_saved_kwh * GRID_FACTOR_KG_KWH

    # Flag the edge
    edges.loc[edge_index, "led_lighting"]     = True
    edges.loc[edge_index, "led_co2_saved_kg"] = co2_reduction_kg

    # Apply reduction to pre-computed emission column if available
    if "co2_kg_day" in edges.columns:
        edges.loc[edge_index, "co2_kg_day"] = max(
            0.0,
            edges.loc[edge_index, "co2_kg_day"] - co2_reduction_kg,
        )

    cost = n_luminaires * COST_PER_LUMINAIRE * conflict_multiplier

    meta = {
        "intervention":       "upgrade_led_lighting",
        "edge_index":         edge_index,
        "n_luminaires":       n_luminaires,
        "energy_saved_kwh_day": energy_saved_kwh,
        "co2_reduction_kg_day": co2_reduction_kg,
        "cost_inr":           cost,
        "conflict_multiplier": conflict_multiplier,
    }
    return edges, meta
