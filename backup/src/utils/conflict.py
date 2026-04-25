"""
conflict.py — Phase 3: Utility conflict detection engine.

Detects clashes between planned road interventions and buried utility
infrastructure (water, sewer, electric, telecom). Only processes real
uploaded GeoJSON/Shapefile data — no synthetic utilities are generated.

Steps:
    1. Buffer each edge geometry to simulate excavation zone (~5–8 m).
    2. Overlay buffered edges with utility geometries (geopandas overlay).
    3. Compute per-edge conflict flag, severity score, and cost multiplier.
"""

import geopandas as gpd
import pandas as pd
from shapely.geometry import MultiPolygon, Polygon
from src.utils.cost_model import SEVERITY_MULTIPLIERS, _severity_label

# Excavation buffer in metres (realistic urban trench width)
BUFFER_M = 6.0


def load_utilities(filepath: str) -> gpd.GeoDataFrame:
    """
    Load a utility GeoDataFrame from a GeoJSON or Shapefile path.

    Args:
        filepath: Path to .geojson, .json, or .shp file.

    Returns:
        GeoDataFrame with a 'utility_type' column (or 'type' if available).

    Raises:
        ValueError: If the file cannot be read or is empty.
    """
    try:
        gdf = gpd.read_file(filepath)
    except Exception as e:
        raise ValueError(f"Could not load utility file '{filepath}': {e}") from e

    if gdf.empty:
        raise ValueError(f"Utility file '{filepath}' contains no features.")

    # Normalise the type column name
    if "utility_type" not in gdf.columns:
        for candidate in ("type", "utility", "category", "name"):
            if candidate in gdf.columns:
                gdf = gdf.rename(columns={candidate: "utility_type"})
                break
        else:
            gdf["utility_type"] = "unknown"

    return gdf.to_crs(epsg=4326)


def _reproject_to_metric(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Reproject to UTM zone 43N (covers Bangalore) for accurate buffering."""
    return gdf.to_crs(epsg=32643)


def detect_conflicts(
    edges: gpd.GeoDataFrame,
    utilities: gpd.GeoDataFrame,
    buffer_m: float = BUFFER_M,
) -> gpd.GeoDataFrame:
    """
    Detect utility conflicts for a set of road edges.

    Args:
        edges:     GeoDataFrame of road edges (must have 'geometry' column).
        utilities: GeoDataFrame of utility lines/points (from load_utilities).
        buffer_m:  Buffer radius around each edge in metres.

    Returns:
        GeoDataFrame identical to `edges` but with additional columns:
            - conflict        (bool)  : True if any utility intersects
            - n_conflicts     (int)   : number of intersecting utility features
            - conflict_types  (str)   : comma-separated list of utility types hit
            - severity        (float) : overlap area fraction (0–1)
            - cost_multiplier (float) : 1.0 + 0.20 × n_conflicts (capped at 2.5)
            - warnings        (list)  : human-readable warning strings
    """
    if utilities is None or utilities.empty:
        # No utilities uploaded — return clean defaults
        out = edges.copy()
        out["conflict"]        = False
        out["n_conflicts"]     = 0
        out["conflict_types"]  = ""
        out["severity"]        = 0.0
        out["cost_multiplier"] = 1.0
        out["warnings"]        = [[] for _ in range(len(out))]
        return out

    # Reproject both layers to metric CRS for accurate buffer/overlay
    edges_m = _reproject_to_metric(edges.reset_index(drop=False))
    utils_m = _reproject_to_metric(utilities)

    # Build buffered zones around each edge
    edges_m["buffer_geom"] = edges_m.geometry.buffer(buffer_m)

    # Work with the buffer polygons as the active geometry for overlay
    buffers = edges_m.copy()
    buffers = buffers.set_geometry("buffer_geom")
    buffers = buffers.drop(columns=["geometry"])

    # Spatial overlay: find all utility features inside each buffer
    try:
        buf_gdf = buffers[["buffer_geom", "u", "v", "key"]].copy()
        buf_gdf = buf_gdf.rename(columns={"buffer_geom": "geometry"})
        buf_gdf = gpd.GeoDataFrame(buf_gdf, geometry="geometry", crs=buffers.crs)
        intersections = gpd.overlay(
            buf_gdf,
            utils_m[["utility_type", "geometry"]],
            how="intersection",
            keep_geom_type=False,
        )
    except Exception:
        # Fallback: use sjoin with properly set active geometry
        buf_gdf = buffers[["buffer_geom", "u", "v", "key"]].copy()
        buf_gdf = buf_gdf.rename(columns={"buffer_geom": "geometry"})
        buf_gdf = gpd.GeoDataFrame(buf_gdf, geometry="geometry", crs=buffers.crs)
        intersections = gpd.sjoin(
            buf_gdf,
            utils_m[["utility_type", "geometry"]],
            how="left",
            predicate="intersects",
        )

    # Aggregate conflicts per edge (u, v, key)
    if intersections.empty:
        agg = pd.DataFrame(columns=["u", "v", "key", "n_conflicts", "conflict_types"])
    else:
        agg = (
            intersections.groupby(["u", "v", "key"])
            .agg(
                n_conflicts=("utility_type", "count"),
                conflict_types=("utility_type", lambda x: ", ".join(x.dropna().unique())),
            )
            .reset_index()
        )

    # Merge back onto original edges
    out = edges.copy().reset_index(drop=False)
    out = out.merge(agg, on=["u", "v", "key"], how="left")
    out["n_conflicts"]    = out["n_conflicts"].fillna(0).astype(int)
    out["conflict_types"] = out["conflict_types"].fillna("")
    out["conflict"]       = out["n_conflicts"] > 0

    # Severity label: none / low / medium / high
    out["severity"]        = out["n_conflicts"].apply(_severity_label)
    # Cost multiplier from the severity tier (matches cost_model.py)
    out["cost_multiplier"] = out["severity"].map(SEVERITY_MULTIPLIERS).fillna(1.0)

    def _make_warnings(row):
        if not row["conflict"]:
            return []
        types = [t.strip() for t in row["conflict_types"].split(",") if t.strip()]
        return [f"⚠️ {t} utility within {buffer_m:.0f} m of edge" for t in types]

    out["warnings"] = out.apply(_make_warnings, axis=1)

    # Restore index to match original edges
    if "u" in out.columns and "v" in out.columns and "key" in out.columns:
        out = out.set_index(["u", "v", "key"])

    return out
