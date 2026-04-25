"""
kpi — Key Performance Indicator computation.

Public API:
    compute_all_kpis(edges_gdf)        → dict
    compute_per_edge_kpis(edges_gdf)   → GeoDataFrame
    compute_co2(edges_gdf)             → float [kg/day]
    compute_pm25(edges_gdf)            → float [g/day]
    compute_walkability(edges_gdf)     → float [0–100]
"""

from .calculator import (
    compute_co2,
    compute_pm25,
    compute_walkability,
    compute_per_edge_kpis,
    compute_all_kpis,
)

__all__ = [
    "compute_co2",
    "compute_pm25",
    "compute_walkability",
    "compute_per_edge_kpis",
    "compute_all_kpis",
]
