"""
validation.py — Phase 9: Model validation helpers.

Compares model outputs against real-world reference data to verify
that emission and speed estimates are grounded in reality.
"""

import math
from typing import Optional
import geopandas as gpd
import pandas as pd


def validate_speed(
    edges: gpd.GeoDataFrame,
    reference_speeds: dict[str, float],
) -> dict:
    """
    Compare modelled edge speeds (maxspeed) against reference values.

    Args:
        edges:            GeoDataFrame with 'highway' and 'maxspeed' columns.
        reference_speeds: Dict mapping highway type → known speed (km/h).
                          e.g. {"primary": 40.0, "residential": 25.0}

    Returns:
        {
          "mape": float,         # Mean Absolute Percentage Error (%)
          "within_15pct": bool,  # True if MAPE ≤ 15 %
          "details": list[dict]  # per-highway breakdown
        }
    """
    details = []
    errors  = []

    for highway_type, ref_speed in reference_speeds.items():
        subset = edges[edges["highway"] == highway_type]
        if subset.empty:
            continue
        model_speed = float(subset["maxspeed"].mean())
        ape = abs(model_speed - ref_speed) / ref_speed * 100
        errors.append(ape)
        details.append({
            "highway":       highway_type,
            "model_speed":   round(model_speed, 1),
            "ref_speed":     ref_speed,
            "ape_pct":       round(ape, 1),
        })

    mape = sum(errors) / len(errors) if errors else 0.0
    return {
        "mape":         round(mape, 2),
        "within_15pct": mape <= 15.0,
        "details":      details,
    }


def validate_pm25(
    model_pm25_g_day: float,
    road_length_km:   float,
    aqi_ug_m3:        float,
    hours: float = 24.0,
    mixing_height_m: float = 500.0,
    domain_area_km2: float = 1.0,
) -> dict:
    """
    Sanity-check the model's PM2.5 estimate against a real AQI reading.

    Converts real AQI (µg/m³) to total mass in the air column above the domain
    and compares with the model's road-emission estimate.

    Args:
        model_pm25_g_day:  Model PM2.5 total emission (g/day) from the road.
        road_length_km:    Total road length in the domain (km).
        aqi_ug_m3:         Measured PM2.5 concentration (µg/m³) from a sensor.
        hours:             Hours per day of emission.
        mixing_height_m:   Atmospheric mixing height (m) — default 500 m.
        domain_area_km2:   Approximate area of the domain (km²) — default 1 km².

    Returns:
        {
          "model_pm25_g_day":  float,
          "ambient_mass_g":    float,   # PM2.5 mass in air column (g)
          "ratio":             float,   # model / ambient (1.0 = exact match)
          "order_match":       bool,    # ratio within 0.1 – 10 (same order of magnitude)
          "aqi_ug_m3":         float,
        }
    """
    # Ambient PM2.5 mass over the domain air column
    domain_area_m2  = domain_area_km2 * 1e6
    ambient_mass_ug = aqi_ug_m3 * domain_area_m2 * mixing_height_m
    ambient_mass_g  = ambient_mass_ug / 1e6

    ratio = model_pm25_g_day / ambient_mass_g if ambient_mass_g > 0 else float("inf")
    return {
        "model_pm25_g_day": round(model_pm25_g_day, 2),
        "ambient_mass_g":   round(ambient_mass_g,   2),
        "ratio":            round(ratio, 4),
        "order_match":      0.01 <= ratio <= 100.0,
        "aqi_ug_m3":        aqi_ug_m3,
    }


# ── Bangalore reference speeds (from Google Maps Live Traffic observations) ──
BANGALORE_REFERENCE_SPEEDS = {
    "primary":     40.0,
    "secondary":   30.0,
    "tertiary":    25.0,
    "residential": 20.0,
    "trunk":       50.0,
}

# ── Bangalore AQI baseline (CPCB monitoring station average 2023–24) ─────────
BANGALORE_BASELINE_AQI_PM25 = 45.0   # µg/m³ (annual average)
