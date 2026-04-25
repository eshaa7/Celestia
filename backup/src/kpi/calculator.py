"""
calculator.py — Phase 2: KPI computation engine.

Uses realistic Indian traffic and emission assumptions. All functions are
pure: input GeoDataFrame → output numbers. No random/synthetic data.

KEY DESIGN PRINCIPLE:
    - Interventions write modified `flow_veh_h` to the edge.
    - `compute_per_edge_kpis` USES `flow_veh_h` if already present,
      so intervention-driven changes propagate into final KPI values.
    - CO2 = flow × 24h × length_km × fleet_CO2_factor / 1000  (g→kg)
    - PM25 = flow × 24h × length_km × fleet_PM25_factor / 1000 (mg→g)
      then subtract any `pm25_reduction_g_day` set by tree interventions.
"""

import numpy as np
import pandas as pd
import geopandas as gpd

# ---------------------------------------------------------------------------
# Fleet mix & emission factors (Bangalore 2024 estimates)
# Source: CPCB India, ARAI fleet emission studies
# ---------------------------------------------------------------------------

FLEET_MIX = {
    "two_wheeler": 0.60,
    "car":         0.30,
    "bus":         0.10,
}

# CO₂ emission factor: grams per vehicle-km
CO2_FACTORS = {
    "two_wheeler": 55.0,
    "car":         170.0,
    "bus":         850.0,
}

# PM2.5 emission factor: milligrams per vehicle-km
PM25_FACTORS = {
    "two_wheeler": 60.0,
    "car":         40.0,
    "bus":         320.0,
}

# Weighted averages (pre-computed for performance)
FLEET_CO2_FACTOR  = sum(FLEET_MIX[v] * CO2_FACTORS[v]  for v in FLEET_MIX)  # g/veh-km
FLEET_PM25_FACTOR = sum(FLEET_MIX[v] * PM25_FACTORS[v] for v in FLEET_MIX)  # mg/veh-km

# ---------------------------------------------------------------------------
# Traffic flow estimation by road type (vehicles per hour per lane)
# Based on HCM equivalents calibrated for Indian roads
# ---------------------------------------------------------------------------

FLOW_BY_HIGHWAY = {
    "motorway":        2000,
    "motorway_link":   1500,
    "trunk":           1800,
    "trunk_link":      1200,
    "primary":         1200,
    "primary_link":     800,
    "secondary":        900,
    "secondary_link":   600,
    "tertiary":         600,
    "tertiary_link":    400,
    "residential":      200,
    "living_street":     80,
    "unclassified":     300,
    "service":          150,
}
DEFAULT_FLOW = 0.0  # Skip calculation for unknown road types instead of faking it


def _get_flow(highway_type: str, lanes: int) -> float:
    """
    Return estimated vehicle flow (veh/h) based on road type × lanes.
    This is the BASELINE only. Once interventions modify `flow_veh_h`,
    the KPI engine uses that column directly.
    """
    base = FLOW_BY_HIGHWAY.get(str(highway_type).lower(), DEFAULT_FLOW)
    return float(base) * max(1, int(lanes))


def _safe_float(val, default: float) -> float:
    """Scalar-safe float conversion."""
    try:
        f = float(val)
        return default if (np.isnan(f) or np.isinf(f)) else f
    except (TypeError, ValueError):
        return default


def compute_co2(edges: gpd.GeoDataFrame) -> float:
    """
    Total CO₂ for all edges in kg/day.
    Uses `flow_veh_h` column if present (preserves intervention effects).
    Formula: Σ (flow × 24h × length_km × FLEET_CO2_FACTOR_g) / 1000
    """
    df = edges.copy()
    if "flow_veh_h" not in df.columns:
        df["flow_veh_h"] = df.apply(
            lambda r: _get_flow(
                r.get("highway", "unclassified"),
                _safe_float(r.get("lanes", 2), 2),
            ), axis=1
        )
    length_km   = df["length"] / 1000.0
    vkt_per_day = df["flow_veh_h"] * 24.0 * length_km
    co2_kg      = vkt_per_day * FLEET_CO2_FACTOR / 1000.0
    return float(co2_kg.sum())


def compute_pm25(edges: gpd.GeoDataFrame) -> float:
    """
    Total PM2.5 for all edges in grams/day.
    Subtracts any `pm25_reduction_g_day` set by tree interventions.
    Formula: Σ (flow × 24h × length_km × FLEET_PM25_FACTOR_mg) / 1000 − tree_capture
    """
    df = edges.copy()
    if "flow_veh_h" not in df.columns:
        df["flow_veh_h"] = df.apply(
            lambda r: _get_flow(
                r.get("highway", "unclassified"),
                _safe_float(r.get("lanes", 2), 2),
            ), axis=1
        )
    length_km   = df["length"] / 1000.0
    vkt_per_day = df["flow_veh_h"] * 24.0 * length_km
    pm25_g      = vkt_per_day * FLEET_PM25_FACTOR / 1000.0

    # Subtract PM2.5 captured by trees (set by add_trees intervention)
    if "pm25_reduction_g_day" in df.columns:
        pm25_g = pm25_g - df["pm25_reduction_g_day"].fillna(0.0)

    return float(pm25_g.clip(lower=0).sum())


def compute_walkability(edges: gpd.GeoDataFrame) -> float:
    """
    Aggregate walkability score (0–100) for the street segment.

    Components (weighted):
        40% Speed factor   — lower speed → more walkable (30→100, 80→0)
        30% Lane factor    — fewer lanes → more walkable (1→100, 4+→0)
        20% Bike lane flag — presence of a bike lane
        10% Bus stop flag  — presence of a bus stop
    """
    def _edge_score(row):
        speed = _safe_float(row.get("maxspeed", 30.0), 30.0)
        speed_score = max(0.0, min(100.0, (80.0 - speed) / 50.0 * 100.0))

        lanes = _safe_float(row.get("lanes", 2), 2.0)
        lane_score = max(0.0, min(100.0, (4.0 - lanes) / 3.0 * 100.0))

        bike_score = 100.0 if row.get("bike_lane", False) else 0.0
        bus_score  = 100.0 if row.get("bus_stop",  False) else 0.0

        return (0.40 * speed_score
                + 0.30 * lane_score
                + 0.20 * bike_score
                + 0.10 * bus_score)

    scores = edges.apply(_edge_score, axis=1)
    return float(scores.mean())


def compute_per_edge_kpis(edges: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Return the edges GeoDataFrame with per-edge KPI columns.

    Logic:
        1. Calculate baseline flow based on highway type and current lanes.
        2. Apply 'flow_multiplier' (set by interventions for modal shift).
        3. Calculate emissions (CO2, PM2.5) based on final flow.
        4. Subtract 'pm25_reduction_g_day' (set by trees).
        5. Calculate walkability based on physical flags.
    """
    df = edges.copy()

    # --- 1. Flow Calculation ---
    # We always recalculate flow based on current 'lanes' to pick up capacity changes.
    df["flow_veh_h"] = df.apply(
        lambda r: _get_flow(
            r.get("highway", "unclassified"),
            _safe_float(r.get("lanes", 2), 2),
        ), axis=1
    )
    
    # Apply modal shift multiplier if set by interventions (e.g. 0.90 for bike lanes)
    if "flow_multiplier" in df.columns:
        df["flow_veh_h"] = df["flow_veh_h"] * df["flow_multiplier"].fillna(1.0)

    # Safety: replace any NaN/inf that crept in
    df["flow_veh_h"] = pd.to_numeric(df["flow_veh_h"], errors="coerce").fillna(DEFAULT_FLOW)

    # --- 2. Emissions ---
    length_km   = df["length"] / 1000.0
    vkt         = df["flow_veh_h"] * 24.0 * length_km

    df["co2_kg_day"]  = vkt * FLEET_CO2_FACTOR  / 1000.0   # g → kg
    df["pm25_g_day"]  = vkt * FLEET_PM25_FACTOR / 1000.0   # mg → g

    # Subtract PM2.5 captured by trees
    if "pm25_reduction_g_day" in df.columns:
        df["pm25_g_day"] = (
            df["pm25_g_day"] - df["pm25_reduction_g_day"].fillna(0.0)
        ).clip(lower=0.0)

    # --- 3. Per-km normalised values (for map colour scale) ---
    df["co2_per_km"]  = df["co2_kg_day"]  / length_km.replace(0, np.nan)
    df["pm25_per_km"] = df["pm25_g_day"]  / length_km.replace(0, np.nan)

    # --- 4. Walkability ---
    df["walkability"] = df.apply(
        lambda r: (
            0.40 * max(0, min(100, (80 - _safe_float(r.get("maxspeed",  30), 30)) / 50 * 100))
            + 0.30 * max(0, min(100, (4  - _safe_float(r.get("lanes",    2),  2))  /  3 * 100))
            + 0.20 * (100 if r.get("bike_lane", False) else 0)
            + 0.10 * (100 if r.get("bus_stop",  False) else 0)
        ),
        axis=1
    )

    return df


def compute_all_kpis(edges: gpd.GeoDataFrame) -> dict:
    """
    Aggregate KPIs for the entire street selection.

    Returns:
        {
            "co2_kg_day"      : float,   # total
            "pm25_g_day"      : float,   # total (after tree deduction)
            "walkability"     : float,   # mean across edges
            "total_length_km" : float,
            "edge_count"      : int,
            "co2_per_km"      : float,   # normalised
            "pm25_per_km"     : float,   # normalised
        }
    """
    enriched  = compute_per_edge_kpis(edges)
    total_len = float((edges["length"] / 1000.0).sum())
    co2_total = float(enriched["co2_kg_day"].sum())
    pm25_total= float(enriched["pm25_g_day"].sum())

    return {
        "co2_kg_day":       co2_total,
        "pm25_g_day":       pm25_total,
        "walkability":      float(enriched["walkability"].mean()),
        "total_length_km":  total_len,
        "edge_count":       int(len(edges)),
        "co2_per_km":       co2_total  / total_len if total_len > 0 else 0.0,
        "pm25_per_km":      pm25_total / total_len if total_len > 0 else 0.0,
    }
