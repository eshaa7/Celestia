"""
builder.py — Phase 1: Real road graph builder using OSMnx.
"""

import os
import hashlib
import networkx as nx
import osmnx as ox
import numpy as np
import pandas as pd
import geopandas as gpd

# Configure OSMnx to use its built-in request cache
ox.settings.use_cache = True
ox.settings.log_console = False

CACHE_DIR = "data/cache"
os.makedirs(CACHE_DIR, exist_ok=True)


def _parse_lanes(lanes_tag, default=2):
    """Safely parse OSM lanes tag, handling lists, None, or missing values."""
    # 1. Handle lists/tuples immediately
    if isinstance(lanes_tag, (list, tuple)):
        lanes_tag = lanes_tag[0] if lanes_tag else default
    
    # 2. Check for null/NaN using a scalar-safe check
    if lanes_tag is None or (isinstance(lanes_tag, float) and np.isnan(lanes_tag)):
        return default
        
    try:
        # 3. Stringify and parse
        s = str(lanes_tag).strip()
        if not s or s.lower() == 'nan' or s.lower() == 'none':
            return default
        val = int(float(s)) # handle '2.0' as well
        return val if val > 0 else default
    except (ValueError, TypeError, OverflowError):
        return default


def _parse_maxspeed(speed_tag, default=30.0):
    """Safely parse OSM maxspeed tag, handling lists, None, or missing values."""
    # 1. Handle lists/tuples immediately
    if isinstance(speed_tag, (list, tuple)):
        speed_tag = speed_tag[0] if speed_tag else default
        
    # 2. Check for null/NaN using a scalar-safe check
    if speed_tag is None or (isinstance(speed_tag, float) and np.isnan(speed_tag)):
        return default
        
    try:
        # 3. Stringify and parse
        s = str(speed_tag).lower().replace('km/h', '').replace('mph', '').strip()
        if not s or s.lower() == 'nan' or s.lower() == 'none':
            return default
        return float(s)
    except (ValueError, TypeError, OverflowError):
        return default


def _get_cache_path(identifier: str) -> str:
    """Generate a valid file path for caching the graphml."""
    safe_name = hashlib.md5(str(identifier).encode('utf-8')).hexdigest()
    return os.path.join(CACHE_DIR, f"{safe_name}.graphml")


def build_base_graph(place_name: str = None, way_id: int = None) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    """
    Fetch the road network from OpenStreetMap and return enriched nodes and edges GeoDataFrames.
    
    Args:
        place_name: Location query (e.g., "JP nagar, Bangalore, India").
        way_id: Specific OSM Way ID to extract a single corridor.
        
    Returns:
        (nodes_gdf, edges_gdf)
    """
    if not place_name and not way_id:
        raise ValueError("Must provide either place_name or way_id")
        
    identifier = str(place_name) if place_name else f"way_{way_id}"
    cache_path = _get_cache_path(identifier)
    
    if os.path.exists(cache_path):
        G = ox.load_graphml(cache_path)
    else:
        if place_name:
            G = ox.graph_from_place(place_name, network_type="drive", simplify=True)
        else:
            # Overpass query to get a specific way and its neighborhood/buffer
            query = f"""
            [out:json][timeout:90];
            way({way_id});
            (._;>;);
            out body;
            """
            G = ox.graph_from_xml(ox.downloader.overpass_request({'data': query}))
            
        # Clean attributes directly on the graph edges to prevent ox.add_edge_speeds from crashing
        for u, v, k, d in G.edges(data=True, keys=True):
            if 'lanes' in d:
                d['lanes'] = _parse_lanes(d['lanes'])
            if 'maxspeed' in d:
                d['maxspeed'] = _parse_maxspeed(d['maxspeed'])
            if 'highway' in d:
                h = d['highway']
                if isinstance(h, (list, tuple)):
                    d['highway'] = h[0] if h else 'unclassified'
        
        # Enrich missing edge attributes
        G = ox.add_edge_speeds(G)
        G = ox.add_edge_travel_times(G)
        
        ox.save_graphml(G, cache_path)
        
    # Convert to GeoDataFrames
    nodes, edges = ox.graph_to_gdfs(G)
    
    # Final cleanup on GDF columns
    if 'lanes' not in edges.columns:
        edges['lanes'] = 2
    else:
        edges['lanes'] = edges['lanes'].apply(_parse_lanes)
        
    if 'maxspeed' not in edges.columns:
        edges['maxspeed'] = 30.0
    else:
        edges['maxspeed'] = edges['maxspeed'].apply(_parse_maxspeed)
        
    # 3. Highway type — clean up list values and unknown types
    if 'highway' not in edges.columns:
        edges['highway'] = 'unclassified'
    else:
        def _parse_highway(x):
            if isinstance(x, (list, tuple)):
                x = x[0] if x else 'unclassified'
            return str(x) if x else 'unclassified'
        edges['highway'] = edges['highway'].apply(_parse_highway)

    # 4. Length (osmnx adds 'length' in meters; use geometry as fallback)
    if 'length' not in edges.columns:
        # Fallback: re-project to UTM 43N (Bangalore) to get length in meters
        edges['length'] = edges.to_crs(epsg=32643).geometry.length
    else:
        edges['length'] = pd.to_numeric(edges['length'], errors='coerce').fillna(
            edges.to_crs(epsg=32643).geometry.length
        )

    return nodes, edges


def fetch_buildings(place_name: str) -> gpd.GeoDataFrame:
    """
    Fetch building footprints using osmnx.features_from_place.
    Filters only Polygon geometries and returns as GeoDataFrame.
    """
    tags = {"building": True}
    try:
        # For OSMnx 1.3.0+, use features_from_place
        if hasattr(ox, "features_from_place"):
            gdf = ox.features_from_place(place_name, tags=tags)
        else:
            # Fallback for older versions
            gdf = ox.geometries_from_place(place_name, tags=tags)
            
        if gdf.empty:
            return gpd.GeoDataFrame(columns=["geometry"], crs="EPSG:4326")
            
        # Filter for polygons and multipolygons
        gdf = gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon"])]
        return gdf[["geometry"]].to_crs(epsg=4326)
    except Exception:
        # Return empty GeoDataFrame if fetch fails or no buildings found
        return gpd.GeoDataFrame(columns=["geometry"], crs="EPSG:4326")
