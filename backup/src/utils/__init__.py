"""
utils — Shared utilities: conflict detection and PDF report generation.

Public API:
    load_utilities(filepath)              → GeoDataFrame
    detect_conflicts(edges, utilities)    → GeoDataFrame
    generate_report(...)                  → bytes (PDF)
"""

from .conflict import load_utilities, detect_conflicts
from .pdf_report import generate_report

__all__ = [
    "load_utilities",
    "detect_conflicts",
    "generate_report",
]
