"""
engine — Re-computation pipeline.

Public API:
    apply_pipeline(edges, interventions, utilities) → dict
"""

from .pipeline import apply_pipeline

__all__ = ["apply_pipeline"]
