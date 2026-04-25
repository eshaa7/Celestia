"""
pipeline.py — Phase 5: Re-computation pipeline engine.

Single entry point for the Streamlit UI and tests.
Chains: interventions → KPI recomputation → conflict detection → cost rollup.
"""

import copy
from typing import Optional

import geopandas as gpd

from src.kpi.calculator import compute_per_edge_kpis, compute_all_kpis
from src.utils.conflict import detect_conflicts
from src.interventions.actions import INTERVENTION_REGISTRY


def apply_pipeline(
    edges: gpd.GeoDataFrame,
    interventions: list[dict],
    utilities: Optional[gpd.GeoDataFrame] = None,
) -> dict:
    """
    Apply a sequence of interventions, recompute KPIs, run conflict detection,
    and return a complete result bundle.

    Args:
        edges:         GeoDataFrame of road edges (from build_base_graph).
        interventions: List of intervention specs. Each spec is a dict:
                         {
                           "name":         str,   # key in INTERVENTION_REGISTRY
                           "edge_index":   tuple, # (u, v, key)
                           "params":       dict,  # extra kwargs for the function
                         }
        utilities:     Optional GeoDataFrame of utility lines (from load_utilities).
                       Pass None or empty GDF when no file is uploaded.

    Returns:
        {
            "edges":          GeoDataFrame,  # with KPI + conflict columns
            "kpis":           dict,          # aggregated totals
            "conflicts":      GeoDataFrame,  # edges with conflict columns
            "interventions":  list[dict],    # metadata from each intervention
            "total_cost_inr": float,         # sum of all intervention costs
        }
    """

    # ── Step 1: Apply each intervention in order ────────────────────────────
    working = edges.copy()
    intervention_metas = []

    for spec in interventions:
        name       = spec.get("name", "")
        edge_index = spec.get("edge_index")
        params     = spec.get("params", {})

        fn = INTERVENTION_REGISTRY.get(name)
        if fn is None:
            raise ValueError(
                f"Unknown intervention '{name}'. "
                f"Valid names: {list(INTERVENTION_REGISTRY.keys())}"
            )
        if edge_index is None:
            raise ValueError(f"Intervention '{name}' requires 'edge_index'.")

        # Run conflict detection first to get the multiplier for this edge
        multiplier = _get_edge_multiplier(working, edge_index, utilities)
        params["conflict_multiplier"] = multiplier

        working, meta = fn(working, edge_index, **params)
        intervention_metas.append(meta)

    # ── Step 2: Recompute KPIs on the modified edge set ─────────────────────
    working   = compute_per_edge_kpis(working)
    kpis      = compute_all_kpis(working)

    # ── Step 3: Run full conflict detection ─────────────────────────────────
    conflicts = detect_conflicts(working, utilities)

    # Merge conflict columns back onto working edges
    conflict_cols = ["conflict", "n_conflicts", "conflict_types",
                     "severity", "cost_multiplier", "warnings"]
    for col in conflict_cols:
        if col in conflicts.columns:
            working[col] = conflicts[col]

    # ── Step 4: Sum total cost ───────────────────────────────────────────────
    total_cost = sum(m.get("cost_inr", 0.0) for m in intervention_metas)

    return {
        "edges":          working,
        "kpis":           kpis,
        "conflicts":      conflicts,
        "interventions":  intervention_metas,
        "total_cost_inr": total_cost,
    }


def _get_edge_multiplier(
    edges: gpd.GeoDataFrame,
    edge_index,
    utilities: Optional[gpd.GeoDataFrame],
) -> float:
    """
    Return the cost multiplier for a single edge by checking utility conflicts.
    Falls back to 1.0 if no utilities are provided.
    """
    if utilities is None or utilities.empty:
        return 1.0
    try:
        single = edges.loc[[edge_index]]
        result = detect_conflicts(single, utilities)
        return float(result.loc[edge_index, "cost_multiplier"])
    except (KeyError, Exception):
        return 1.0
