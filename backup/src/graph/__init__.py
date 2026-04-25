"""
graph — Road network extraction and enrichment from OpenStreetMap.

Public API:
    build_base_graph(place_name, way_id) -> (nodes_gdf, edges_gdf)
"""

from .builder import build_base_graph

__all__ = ["build_base_graph"]
