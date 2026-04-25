"""
app.py — Phase 6: Celestia Street Twin — Hackathon Dashboard
"""

import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import tempfile
import geopandas as gpd
import pandas as pd
import streamlit as st
import folium
from streamlit_folium import st_folium
import json

from src.graph.builder import build_base_graph, fetch_buildings
# Re-imported to sync buildings layer
from src.kpi.calculator import compute_per_edge_kpis, compute_all_kpis
from src.utils.conflict import load_utilities, detect_conflicts
from src.utils.cost_model import compute_cost_breakdown, aggregate_cost_breakdown
from src.interventions.actions import (
    add_trees, remove_lane, add_bus_stop, add_bike_lane, upgrade_led_lighting,
)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Celestia — Bangalore Street Twin",
    page_icon="🌆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.main { background: #0F0F1A; }

.kpi-card {
    background: linear-gradient(135deg, #1A1A2E 0%, #16213E 100%);
    border: 1px solid #2D2D4E;
    border-radius: 16px;
    padding: 20px 24px;
    text-align: center;
    transition: transform 0.2s;
}
.kpi-card:hover { transform: translateY(-2px); }
.kpi-label  { font-size: 0.75rem; color: #8888AA; letter-spacing: 0.08em; text-transform: uppercase; }
.kpi-value  { font-size: 1.8rem; font-weight: 700; color: #E8E8F0; margin: 4px 0; }
.kpi-delta-good { color: #4ADE80; font-size: 0.9rem; font-weight: 600; }
.kpi-delta-bad  { color: #F87171; font-size: 0.9rem; font-weight: 600; }
.kpi-delta-neutral { color: #94A3B8; font-size: 0.9rem; }

.warning-box {
    background: #2D1B00;
    border-left: 4px solid #F59E0B;
    border-radius: 8px;
    padding: 10px 16px;
    margin: 6px 0;
    color: #FCD34D;
    font-size: 0.875rem;
}
.cost-panel {
    background: linear-gradient(135deg, #1A1A2E 0%, #0F3460 100%);
    border: 1px solid #2D4A7A;
    border-radius: 16px;
    padding: 20px 24px;
}
.section-title {
    font-size: 1rem; font-weight: 600; color: #A78BFA;
    letter-spacing: 0.05em; text-transform: uppercase;
    margin-bottom: 12px; border-bottom: 1px solid #2D2D4E; padding-bottom: 8px;
}
div[data-testid="stSidebar"] { background: #0A0A14; border-right: 1px solid #1E1E3A; }
div[data-testid="stSidebar"] h1 { color: #A78BFA; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
CORRIDORS = {
    "JP Nagar, Bangalore":        "JP Nagar, Bangalore, India",
    "Koramangala, Bangalore":     "Koramangala, Bangalore, India",
    "Indiranagar, Bangalore":     "Indiranagar, Bangalore, India",
    "Jayanagar, Bangalore":       "Jayanagar, Bangalore, India",
    "Malleswaram, Bangalore":     "Malleswaram, Bangalore, India",
}

# ── Cached loaders ────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="🗺️ Fetching road network from OpenStreetMap…")
def cached_graph(place_name: str):
    nodes, edges = build_base_graph(place_name=place_name)
    edges = compute_per_edge_kpis(edges)
    buildings = fetch_buildings(place_name)
    return nodes, edges, buildings

# ── Helper: build Folium map ──────────────────────────────────────────────────
def _emission_color(val: float, vmin: float, vmax: float) -> str:
    """Green → yellow → red based on emissions."""
    if vmax == vmin:
        return "#22C55E"
    t = (val - vmin) / (vmax - vmin)
    t = max(0.0, min(1.0, t))
    if t < 0.5:
        r = int(255 * t * 2); g = 200; b = 50
    else:
        r = 220; g = int(200 * (1 - (t - 0.5) * 2)); b = 50
    return f"#{r:02X}{g:02X}{b:02X}"

def build_map(
    edges: gpd.GeoDataFrame, 
    buildings: gpd.GeoDataFrame = None, 
    utilities: gpd.GeoDataFrame = None,
    selected_id=None,
    show_roads=True,
    show_buildings=True,
    show_utilities=True,
    show_conflicts=True,
    show_glow=True,
    markers=[]
) -> folium.Map:
    # Use union_all if available, else unary_union
    try:
        centroid = edges.geometry.union_all().centroid
    except AttributeError:
        centroid = edges.geometry.unary_union.centroid

    m = folium.Map(
        location=[centroid.y, centroid.x],
        zoom_start=18,
        tiles="CartoDB dark_matter",
        control_scale=True
    )

    # 1. Render Buildings (Cyan Wireframe)
    if show_buildings and buildings is not None and not buildings.empty:
        folium.GeoJson(
            buildings,
            style_function=lambda x: {"fillOpacity": 0, "color": "#00FFFF", "weight": 1, "opacity": 0.3},
            name="Buildings"
        ).add_to(m)

    # 2. Render Utilities (Only if data exists)
    if show_utilities and utilities is not None and not utilities.empty:
        def get_color(t):
            t = str(t).lower()
            if "water" in t: return "blue"
            elif "sewer" in t or "drain" in t: return "purple"
            elif "gas" in t: return "yellow"
            elif "telecom" in t or "fiber" in t: return "orange"
            elif "electrical" in t or "elect" in t: return "red"
            else: return "gray"

        folium.GeoJson(
            utilities, 
            style_function=lambda x: {
                "color": get_color(x["properties"].get("type", "gray")),
                "weight": 1,
                "opacity": 0.8
            },
            tooltip=folium.GeoJsonTooltip(fields=["type"] if "type" in utilities.columns else list(utilities.columns[:1])),
            name="Utilities"
        ).add_to(m)

    # 3. Render Roads as GeoJson
    if show_roads:
        edges_4326 = edges.to_crs(epsg=4326).copy()
        edges_4326["id"] = [str(i) for i in edges_4326.index]

        def style_fn(feature):
            props = feature["properties"]
            eid_str = props["id"]
            is_selected = (eid_str == str(selected_id))
            is_conflict = props.get("conflict", False)
            
            # Base color based on state
            if show_conflicts and is_conflict:
                color, weight = "#EF4444", 4 # Red for conflicts
            elif is_selected:
                color, weight = "#FFFFFF", 6 # White for selected
            elif props.get("bike_lane"):
                color, weight = "#34D399", 4
            elif props.get("bus_stop"):
                color, weight = "#818CF8", 4
            else:
                color, weight = "#00FFFF", 2 # Cyan blueprint
            
            return {"color": color, "weight": weight, "opacity": 0.6}

        # Glow Effect Layer
        if show_glow:
            folium.GeoJson(
                edges_4326,
                style_function=lambda x: {"color": "#00FFFF", "weight": 8, "opacity": 0.1},
                interactive=False
            ).add_to(m)

        folium.GeoJson(
            edges_4326,
            style_function=style_fn,
            tooltip=folium.GeoJsonTooltip(
                fields=["highway", "lanes", "co2_kg_day", "walkability"],
                aliases=["Road:", "Lanes:", "CO2:", "Walkability:"],
                localize=True
            ),
            name="Roads"
        ).add_to(m)

    # 4. Render Point Markers
    for p in markers:
        icon = "tree" if p["type"] == "tree" else "bus"
        color = "green" if p["type"] == "tree" else "blue"
        folium.Marker(
            location=[p["lat"], p["lon"]],
            icon=folium.Icon(color=color, icon=icon, prefix="fa"),
            tooltip=f"Placed {p['type']}"
        ).add_to(m)

    # 5. Legend
    legend_html = f"""
    <div style="position:fixed;bottom:30px;right:30px;z-index:1000;
         background:#0A0A14;border:1px solid #1E1E3A;border-radius:12px;
         padding:12px 16px;font-family:Inter,sans-serif;font-size:12px;color:#E8E8F0;
         box-shadow: 0 4px 20px rgba(0,0,0,0.5);">
    <b style="color:#A78BFA">Map Layers</b><br>
    <span style="color:#FFFFFF">━━</span> Selected Target<br>
    <span style="color:#00FFFF">━━</span> Baseline Road<br>
    <span style="color:#EF4444">━━</span> Utility Conflict<br>
    <span style="color:#34D399">━━</span> Bike Lane<br>
    <span style="color:#818CF8">━━</span> Bus Stop<br>
    <hr style="border-color:#1E1E3A;margin:8px 0">
    <span style="color:#3B82F6">━━</span> Water &nbsp; <span style="color:#EF4444">━━</span> Electric<br>
    <span style="color:#F97316">━━</span> Telecom &nbsp; <span style="color:#EAB308">━━</span> Gas
    </div>"""
    m.get_root().html.add_child(folium.Element(legend_html))
    return m

# ── KPI card renderer ─────────────────────────────────────────────────────────
def kpi_card(label: str, value: float, before: float, unit: str, lower_is_better=True):
    delta = value - before
    pct   = (delta / before * 100) if before else 0
    if abs(delta) < 0.01:
        delta_html = f"<div class='kpi-delta-neutral'>— No change</div>"
    elif (delta < 0) == lower_is_better:
        arrow = "▼" if delta < 0 else "▲"
        delta_html = f"<div class='kpi-delta-good'>{arrow} {abs(pct):.1f}% improvement</div>"
    else:
        arrow = "▲" if delta > 0 else "▼"
        delta_html = f"<div class='kpi-delta-bad'>{arrow} {abs(pct):.1f}% worse</div>"

    st.markdown(f"""
    <div class='kpi-card'>
        <div class='kpi-label'>{label}</div>
        <div class='kpi-value'>{value:,.1f}<span style='font-size:0.9rem;color:#8888AA'> {unit}</span></div>
        {delta_html}
    </div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
utilities_gdf = None
all_metas = [] # Initialize for debug panel
with st.sidebar:
    st.markdown("## 🌆 Celestia")
    st.markdown("<div style='color:#8888AA;font-size:0.8rem'>Bangalore Street Digital Twin</div>", unsafe_allow_html=True)
    st.divider()

    st.markdown("### 📍 Select Area")
    corridor_choice = st.selectbox("Bangalore Neighbourhood", list(CORRIDORS.keys()), index=0)
    place_name = CORRIDORS[corridor_choice]

    st.divider()
    st.divider()
    st.markdown("### 🗺️ Map Layers")
    show_roads     = st.checkbox("Show Roads", value=True)
    show_buildings = st.checkbox("Show Buildings", value=True)
    
    # Utility Toggle (Disabled if no data)
    util_disabled = (utilities_gdf is None or utilities_gdf.empty)
    show_utilities = st.checkbox("Show Utilities", value=not util_disabled, disabled=util_disabled)
    if util_disabled:
        st.info("ℹ️ No utility data available. Upload GeoJSON to enable.")
        
    show_conflicts = st.checkbox("Show Conflicts", value=True, disabled=util_disabled)
    show_glow      = st.checkbox("Enable Blueprint Glow", value=True)

    st.divider()
    st.markdown("### ⚡ Interventions")
    
    place_mode = st.radio("Placement Mode", ["None", "🌳 Tree", "🚌 Bus Stop"], index=0)
    
    # Action Buttons
    c1, c2 = st.columns(2)
    if c1.button("🚀 Confirm Placement", help="Apply all pending markers to the model"):
        if st.session_state.placed_points:
            st.session_state.confirmed_points.extend(st.session_state.placed_points)
            st.session_state.placed_points = []
            st.rerun()
            
    if c2.button("🗑️ Reset Map", help="Clear all markers"):
        st.session_state.placed_points = []
        st.session_state.confirmed_points = []
        st.rerun()

    st.divider()
    do_trees    = st.checkbox("🌳 Edge Trees (Mass)", value=False)
    n_trees     = st.slider("Trees per edge", 5, 100, 20, step=5, disabled=not do_trees)
    canopy_type = st.selectbox("Canopy size", ["small", "medium", "large"], index=1, disabled=not do_trees)

    do_bike     = st.checkbox("🚲 Add Bike Lane", value=False)
    do_lane     = st.checkbox("🚗 Remove a Lane", value=False)
    do_bus      = st.checkbox("🚌 Add Bus Stop", value=False)
    do_led      = st.checkbox("💡 Upgrade to LED Lighting", value=False)

    st.divider()
    st.markdown("### 📁 Utility Data (optional)")
    utility_file = st.file_uploader(
        "Upload utility GeoJSON", type=["geojson", "json", "zip"],
        help="Upload utility infrastructure to detect conflicts"
    )

    st.divider()
    with st.expander("🛠️ Debug Panel", expanded=False):
        st.write(f"- Edges: `{len(edges_base) if 'edges_base' in locals() else 0}`")
        st.write(f"- Buildings: `{len(buildings_base) if 'buildings_base' in locals() else 0}`")
        st.write(f"- Utilities: `{len(utilities_gdf) if utilities_gdf is not None else 0}`")
        st.write(f"- Interventions: `{len(st.session_state.get('confirmed_points', [])) + len(all_metas) if 'all_metas' in locals() else 0}`")

    st.caption("Data: OpenStreetMap | Emissions: CPCB India | Grid: CEA 2023")

# ═══════════════════════════════════════════════════════════════════════════════
#  LOAD DATA
# ═══════════════════════════════════════════════════════════════════════════════
with st.spinner("Loading road network…"):
    try:
        nodes, edges_base, buildings_base = cached_graph(place_name)
        # Spatial Graph for snapping
        import osmnx as ox
    except Exception as e:
        st.error(f"❌ Could not load road network: {e}")
        st.stop()

baseline_kpis = compute_all_kpis(edges_base)

# Load utilities if uploaded
if utility_file:
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".geojson") as tmp:
            tmp.write(utility_file.read())
            tmp_path = tmp.name
        utilities_gdf = load_utilities(tmp_path)
        
        # Ensure 'type' column exists for standard rendering
        if not utilities_gdf.empty:
            if "type" not in utilities_gdf.columns:
                # Try to map from other common tags
                for tag in ["utility_type", "layer", "utility"]:
                    if tag in utilities_gdf.columns:
                        utilities_gdf["type"] = utilities_gdf[tag]
                        break
                if "type" not in utilities_gdf.columns:
                    utilities_gdf["type"] = "unknown"
            
            print("Utility Types Detected:", utilities_gdf["type"].unique())
            st.sidebar.success(f"✅ {len(utilities_gdf)} utility features loaded")
    except Exception as e:
        st.sidebar.error(f"⚠️ Could not load utilities: {e}")

# ─── Apply interventions ──────────────────────────────────────────────────────
# Physical properties are modified FIRST, then KPIs are recalculated.
edges_after = edges_base.copy()
all_metas   = []
any_intervention = any([do_trees, do_bike, do_lane, do_bus, do_led]) or len(st.session_state.confirmed_points) > 0

if "target_edge" not in st.session_state:
    st.session_state.target_edge = edges_after["co2_kg_day"].idxmax()
if "placed_points" not in st.session_state:
    st.session_state.placed_points = []
if "confirmed_points" not in st.session_state:
    st.session_state.confirmed_points = []

target_idx = st.session_state.target_edge

# Apply CONFIRMED points (point interventions)
G_base = ox.graph_from_gdfs(nodes, edges_base)
for p in st.session_state.confirmed_points:
    # Snap to nearest edge
    u, v, k = ox.nearest_edges(G_base, p["lon"], p["lat"])
    p_idx = (u, v, k)
    if p["type"] == "tree":
        print("Intervention applied: confirmed_tree")
        edges_after, meta = add_trees(edges_after, p_idx, n=1)
        all_metas.append(meta)
    elif p["type"] == "bus_stop":
        print("Intervention applied: confirmed_bus_stop")
        edges_after, meta = add_bus_stop(edges_after, p_idx)
        all_metas.append(meta)

if do_trees:
    print("Intervention applied: edge_trees")
    edges_after, meta = add_trees(edges_after, target_idx, n=n_trees, canopy_type=canopy_type)
    total_cost += meta.get("cost_inr", 0)
    all_metas.append(meta)
if do_lane:
    print("Intervention applied: remove_lane")
    edges_after, meta = remove_lane(edges_after, target_idx)
    total_cost += meta.get("cost_inr", 0)
    all_metas.append(meta)
if do_bus:
    print("Intervention applied: add_bus_stop")
    edges_after, meta = add_bus_stop(edges_after, target_idx)
    total_cost += meta.get("cost_inr", 0)
    all_metas.append(meta)
if do_bike:
    print("Intervention applied: add_bike_lane")
    edges_after, meta = add_bike_lane(edges_after, target_idx)
    total_cost += meta.get("cost_inr", 0)
    all_metas.append(meta)
if do_led:
    print("Intervention applied: upgrade_led")
    edges_after, meta = upgrade_led_lighting(edges_after, target_idx)
    total_cost += meta.get("cost_inr", 0)
    all_metas.append(meta)

# ─── Recalculate KPIs ────────────────────────────────────────────────────────
# Now that physical properties (lanes, trees, etc.) are set, calculate final KPIs.
edges_after = compute_per_edge_kpis(edges_after)

# Run conflict detection
edges_display = detect_conflicts(edges_after, utilities_gdf)
after_kpis    = compute_all_kpis(edges_display)

# Merge conflict columns back
for col in ["conflict", "n_conflicts", "conflict_types", "severity", "cost_multiplier", "warnings"]:
    if col in edges_display.columns:
        edges_after[col] = edges_display[col]

# ── Global cost aggregation ────────────────────────────────────────────────
# We now compute costs for EVERY edge that was modified
project_breakdowns = []
modified_indices = edges_after[
    (edges_after.get("tree_canopy_m2", 0) > 0) | 
    (edges_after.get("bike_lane", False)) |
    (edges_after.get("bus_stop", False)) |
    (edges_after.get("lanes", 2) != edges_base.get("lanes", 2))
].index

for idx in modified_indices:
    row = edges_after.loc[idx]
    # Find how many trees were added specifically to this edge
    base_trees = float(edges_base.loc[idx, "tree_canopy_m2"]) if "tree_canopy_m2" in edges_base.columns else 0
    after_trees = float(row.get("tree_canopy_m2", 0))
    n_trees_edge = int((after_trees - base_trees) / 25.0) # Assume medium canopy for cost calc
    
    bd = compute_cost_breakdown(
        length_m         = float(row["length"]),
        n_conflicts      = int(row.get("n_conflicts", 0)),
        n_trees          = max(0, n_trees_edge),
        has_bike_lane    = bool(row.get("bike_lane", False)),
        has_bus_stop     = bool(row.get("bus_stop", False)),
        has_lane_removal = int(row.get("lanes", 2)) < int(edges_base.loc[idx, "lanes"] if "lanes" in edges_base.columns else 2),
        has_led          = do_led and idx == target_idx, # LED is usually target-only for now
    )
    project_breakdowns.append(bd)

# Aggregate into a single project total
cost_summary = aggregate_cost_breakdown(project_breakdowns)
final_cost = cost_summary["final_cost"]

# For the UI breakdown table, we still show the target edge details specifically
if any_intervention:
    target_bd = compute_cost_breakdown(
        length_m         = float(edges_after.loc[target_idx, "length"]),
        n_conflicts      = int(edges_after.loc[target_idx, "n_conflicts"] if "n_conflicts" in edges_after.columns else 0),
        n_trees          = n_trees if do_trees else 0,
        has_bike_lane    = do_bike,
        has_bus_stop     = do_bus,
        has_lane_removal = do_lane,
        has_led          = do_led,
    )
else:
    target_bd = cost_summary # empty defaults


# ═══════════════════════════════════════════════════════════════════════════════
#  HEADER
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown(f"""
<div style='background:linear-gradient(90deg,#1A1A2E,#0F3460);border-radius:16px;
     padding:24px 32px;margin-bottom:24px;border:1px solid #2D4A7A'>
  <h1 style='color:#E8E8F0;margin:0;font-size:1.8rem'>🌆 Celestia Street Twin</h1>
  <p style='color:#A78BFA;margin:4px 0 0'>
    {corridor_choice} &nbsp;·&nbsp; {after_kpis['edge_count']} edges &nbsp;·&nbsp;
    {after_kpis['total_length_km']:.2f} km total
  </p>
</div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  KPI CARDS
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("<div class='section-title'>📊 Key Performance Indicators</div>", unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("CO₂ Emissions", after_kpis["co2_kg_day"], baseline_kpis["co2_kg_day"], "kg/day", lower_is_better=True)
with c2:
    kpi_card("PM2.5 Pollution", after_kpis["pm25_g_day"], baseline_kpis["pm25_g_day"], "g/day", lower_is_better=True)
with c3:
    kpi_card("Walkability", after_kpis["walkability"], baseline_kpis["walkability"], "/100", lower_is_better=False)
with c4:
    n_conflicts = int(edges_after["n_conflicts"].sum()) if "n_conflicts" in edges_after.columns else 0
    st.markdown(f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Utility Conflicts</div>
        <div class='kpi-value' style='color:{"#F97316" if n_conflicts else "#4ADE80"}'>{n_conflicts}</div>
        <div class='kpi-delta-{"bad" if n_conflicts else "neutral"}'>
            {"⚠️ Review required" if n_conflicts else "✅ Clear"}
        </div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  MAP + COST PANEL
# ═══════════════════════════════════════════════════════════════════════════════
map_col, panel_col = st.columns([3, 1])

with map_col:
    st.markdown("<div class='section-title'>🗺️ Road Network Map</div>", unsafe_allow_html=True)
    fmap = build_map(
        edges_after, buildings_base, utilities_gdf, 
        selected_id=target_idx,
        show_roads=show_roads,
        show_buildings=show_buildings,
        show_utilities=show_utilities,
        show_conflicts=show_conflicts,
        show_glow=show_glow,
        markers=st.session_state.confirmed_points + st.session_state.placed_points
    )
    map_data = st_folium(fmap, width=None, height=600, returned_objects=["last_object_clicked", "last_clicked"])
    
    # Handle Click Selection / Placement
    if map_data:
        # 1. Handle Point Placement
        if map_data.get("last_clicked") and place_mode != "None":
            p = map_data["last_clicked"]
            p_type = "tree" if "Tree" in place_mode else "bus_stop"
            # Avoid duplicate placements in same frame
            if not st.session_state.placed_points or st.session_state.placed_points[-1] != {"type": p_type, "lat": p["lat"], "lon": p["lng"]}:
                st.session_state.placed_points.append({"type": p_type, "lat": p["lat"], "lon": p["lng"]})
                st.rerun()
        
        # 2. Handle Road Selection
        elif map_data.get("last_object_clicked"):
            clicked_id_str = map_data["last_object_clicked"].get("id")
            if clicked_id_str:
                try:
                    new_idx = eval(clicked_id_str)
                    if new_idx != st.session_state.target_edge:
                        st.session_state.target_edge = new_idx
                        st.rerun()
                except: pass

with panel_col:
    # ── Detailed Cost Breakdown ────────────────────────────────────────────
    st.markdown("<div class='section-title'>💰 Project Costing</div>", unsafe_allow_html=True)
    
    st.info(f"Viewing: `{target_idx}`")
    
    # Detailed line items for the comparison table (Target Edge)
    breakdown_data = []
    if target_bd["trees_cost"] > 0:
        breakdown_data.append({"Item": "🌳 Tree Plantation", "Rate": "₹5k/unit", "Total": target_bd["trees_cost"]})
    if target_bd["bike_lane_cost"] > 0:
        breakdown_data.append({"Item": "🚲 Bike Lane Const.", "Rate": "₹15L/km", "Total": target_bd["bike_lane_cost"]})
    if target_bd["bus_stop_cost"] > 0:
        breakdown_data.append({"Item": "🚌 Bus Stop Install", "Rate": "₹10L/ea", "Total": target_bd["bus_stop_cost"]})
    if target_bd["lane_removal_cost"] > 0:
        breakdown_data.append({"Item": "🚗 Lane Removal", "Rate": "₹5L/km", "Total": target_bd["lane_removal_cost"]})
    if target_bd["led_cost"] > 0:
        breakdown_data.append({"Item": "💡 LED Retrofitting", "Rate": "₹2L/km", "Total": target_bd["led_cost"]})
    
    if breakdown_data:
        df_works = pd.DataFrame(breakdown_data)
        st.dataframe(df_works, hide_index=True, use_container_width=True)
        st.markdown(f"**Edge Subtotal:** ₹{target_bd['intervention_cost']:,.0f}")
    
    if target_bd["excavation_cost_base"] > 0:
        st.divider()
        st.markdown("### ⛏️ Edge Utilities")
        c1, c2 = st.columns(2)
        c1.metric("Surcharge", f"₹{target_bd['excavation_cost_base']:,.0f}")
        c2.metric("Multiplier", f"x{target_bd['multiplier']}", f"{target_bd.get('severity', 'none').upper()} severity")
        st.markdown(f"**Edge Utility Cost:** ₹{target_bd['excavation_cost']:,.0f}")

    st.markdown(f"""
    <div style='background:linear-gradient(135deg, #1A1A2E 0%, #0F3460 100%);
                border: 2px solid #A78BFA; border-radius: 12px; padding: 15px; 
                margin-top: 20px; text-align: center;'>
      <div style='color:#94A3B8; font-size: 0.8rem; letter-spacing: 0.1em;'>PROJECT TOTAL (ALL EDGES)</div>
      <div style='color:#E8E8F0; font-size: 1.8rem; font-weight: 800;'>₹{cost_summary['final_cost']:,.0f}</div>
    </div>""", unsafe_allow_html=True)

    # ── AI Planner Insight ──────────────────────────────────────────────────
    target_row = edges_after.loc[target_idx]
    co2_val = target_row.get("co2_kg_day", 0)
    walk_val = target_row.get("walkability", 0)
    
    insight_html = ""
    if any_intervention:
        if do_trees and co2_val > 200:
            insight_html = "✅ **Excellent Idea:** High-emission corridor. Trees will maximize PM2.5 capture here."
        elif do_bike and walk_val < 40:
            insight_html = "✅ **Critical Placement:** This road has poor walkability. A bike lane is highly recommended."
        elif do_bus and co2_val > 300:
            insight_html = "✅ **Strategic:** High traffic area. Adding a bus stop will encourage modal shift."
        else:
            insight_html = "💡 **Insight:** Placement is valid, but consider targeting roads with higher CO₂ (red lines) for maximum impact."
            
    if insight_html:
        st.success(insight_html)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Interventions Applied Summary ──────────────────────────────────────
    if all_metas:
        st.markdown("<div class='section-title'>🔧 Applied</div>", unsafe_allow_html=True)
        for m in all_metas:
            label_map = {
                "add_trees":           f"🌳 {m.get('n_trees',0)} Trees",
                "remove_lane":         "🚗 Lane Removed",
                "add_bus_stop":        "🚌 Bus Stop",
                "add_bike_lane":       "🚲 Bike Lane",
                "upgrade_led_lighting":f"💡 LED ({m.get('n_luminaires',0)} lights)",
            }
            name = m.get("intervention", "")
            st.markdown(f"""
            <div style='background:#1A1A2E;border-radius:8px;padding:8px 12px;margin:4px 0;
                 border-left:3px solid #A78BFA;font-size:0.85rem'>
              <b style='color:#E8E8F0'>{label_map.get(name, name)}</b>
            </div>""", unsafe_allow_html=True)
    else:
        st.info("Enable interventions in the sidebar to see changes.")



# ═══════════════════════════════════════════════════════════════════════════════
#  WARNINGS PANEL
# ═══════════════════════════════════════════════════════════════════════════════
all_warnings = []
if "warnings" in edges_after.columns:
    for w_list in edges_after["warnings"].dropna():
        if isinstance(w_list, list):
            all_warnings.extend(w_list)

if all_warnings:
    st.markdown("<div class='section-title'>⚠️ Utility Conflict Warnings</div>", unsafe_allow_html=True)
    for w in all_warnings:
        st.markdown(f"<div class='warning-box'>{w}</div>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  BEFORE / AFTER TABLE
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("<div class='section-title'>📋 Baseline vs After Comparison</div>", unsafe_allow_html=True)
comparison_df = pd.DataFrame({
    "Metric":   ["CO₂ (kg/day)", "PM2.5 (g/day)", "Walkability (0–100)", "Length (km)", "Edges"],
    "Baseline": [
        f"{baseline_kpis['co2_kg_day']:,.1f}",
        f"{baseline_kpis['pm25_g_day']:,.1f}",
        f"{baseline_kpis['walkability']:.1f}",
        f"{baseline_kpis['total_length_km']:.2f}",
        str(baseline_kpis['edge_count']),
    ],
    "After":    [
        f"{after_kpis['co2_kg_day']:,.1f}",
        f"{after_kpis['pm25_g_day']:,.1f}",
        f"{after_kpis['walkability']:.1f}",
        f"{after_kpis['total_length_km']:.2f}",
        str(after_kpis['edge_count']),
    ],
})
st.dataframe(comparison_df, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  EDGE DETAIL TABLE (expandable)
# ═══════════════════════════════════════════════════════════════════════════════
with st.expander("🔍 Detailed Edge Data"):
    display_cols = [c for c in ["highway","lanes","maxspeed","length",
                                "co2_kg_day","pm25_g_day","walkability",
                                "conflict","cost_multiplier"]
                    if c in edges_after.columns]
    st.dataframe(
        edges_after[display_cols].reset_index(drop=True).round(2),
        use_container_width=True,
    )

# ═══════════════════════════════════════════════════════════════════════════════
#  PDF REPORT (Phase 8)
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("<div class='section-title'>📄 Download Report</div>", unsafe_allow_html=True)

col_pdf, col_info = st.columns([1, 3])
with col_pdf:
    if st.button("📥 Generate PDF Report", type="primary", use_container_width=True):
        try:
            from src.utils.pdf_report import generate_report
            pdf_bytes = generate_report(
                street_name=corridor_choice,
                area_name=place_name,
                kpis_before=baseline_kpis,
                kpis_after=after_kpis,
                interventions=all_metas,
                conflicts=all_warnings,
                total_cost_inr=total_cost,
                conflict_multiplier=avg_multiplier,
            )
            st.download_button(
                label="⬇️ Download PDF",
                data=pdf_bytes,
                file_name=f"celestia_{corridor_choice.replace(' ','_').replace(',','')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"PDF generation failed: {e}")
with col_info:
    st.markdown("""
    <div style='background:#1A1A2E;border-radius:10px;padding:12px 16px;
         border:1px solid #2D2D4E;font-size:0.85rem;color:#94A3B8'>
    The PDF report includes: KPI baseline vs after table · Interventions applied ·
    Cost breakdown with conflict multiplier · Utility conflict warnings.
    Ready to share with municipal planners.
    </div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  VALIDATION PANEL (Phase 9)
# ═══════════════════════════════════════════════════════════════════════════════
with st.expander("🔬 Model Validation (Phase 9)"):
    from src.utils.validation import (
        validate_speed, validate_pm25,
        BANGALORE_REFERENCE_SPEEDS, BANGALORE_BASELINE_AQI_PM25,
    )

    st.markdown("#### Speed Validation")
    speed_result = validate_speed(edges_after, BANGALORE_REFERENCE_SPEEDS)
    mape = speed_result["mape"]
    ok   = speed_result["within_15pct"]
    st.markdown(f"""
    **MAPE vs Google Maps reference speeds:** `{mape:.1f}%`
    {"✅ Within 15% threshold" if ok else "⚠️ Exceeds 15% threshold — consider calibrating `maxspeed` defaults"}
    """)
    if speed_result["details"]:
        st.dataframe(pd.DataFrame(speed_result["details"]), use_container_width=True, hide_index=True)

    st.markdown("#### PM2.5 Sanity Check")
    pm25_result = validate_pm25(
        model_pm25_g_day=after_kpis["pm25_g_day"],
        road_length_km=after_kpis["total_length_km"],
        aqi_ug_m3=BANGALORE_BASELINE_AQI_PM25,
    )
    order_ok = pm25_result["order_match"]
    st.markdown(f"""
    **Model PM2.5:** `{pm25_result['model_pm25_g_day']:.1f} g/day` &nbsp;|&nbsp;
    **Ambient mass (CPCB reference):** `{pm25_result['ambient_mass_g']:.1f} g` &nbsp;|&nbsp;
    **Ratio:** `{pm25_result['ratio']:.4f}`
    {"✅ Same order of magnitude as CPCB ambient readings" if order_ok else "⚠️ Large deviation — model may need recalibration"}
    """)

