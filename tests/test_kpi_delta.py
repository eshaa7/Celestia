import geopandas as gpd
from shapely.geometry import LineString
from src.kpi.calculator import compute_per_edge_kpis, compute_all_kpis
from src.interventions import add_trees, remove_lane, add_bus_stop, add_bike_lane

data = {
    "u": [1, 2, 3], "v": [2, 3, 4], "key": [0, 0, 0],
    "highway": ["primary", "secondary", "residential"],
    "lanes":   [4, 3, 2],
    "maxspeed":[50.0, 40.0, 30.0],
    "length":  [500.0, 300.0, 200.0],
    "geometry": [
        LineString([(77.58, 12.93), (77.585, 12.93)]),
        LineString([(77.585, 12.93), (77.59, 12.93)]),
        LineString([(77.59, 12.93), (77.60, 12.93)]),
    ],
}
edges = gpd.GeoDataFrame(data, crs="EPSG:4326").set_index(["u","v","key"])

# Pre-enrich
edges_enriched = compute_per_edge_kpis(edges)
baseline = compute_all_kpis(edges_enriched)
print("BASELINE  CO2=%.2f  PM25=%.2f  Walk=%.1f" % (
    baseline["co2_kg_day"], baseline["pm25_g_day"], baseline["walkability"]
))

# Apply interventions
target = edges_enriched["co2_kg_day"].idxmax()
e, m1 = add_trees(edges_enriched, target, n=30, canopy_type="large")
e, m2 = add_bike_lane(e, target)
e, m3 = remove_lane(e, target)
e, m4 = add_bus_stop(e, target)

# Recompute
e_final = compute_per_edge_kpis(e)
after = compute_all_kpis(e_final)
print("AFTER     CO2=%.2f  PM25=%.2f  Walk=%.1f" % (
    after["co2_kg_day"], after["pm25_g_day"], after["walkability"]
))

co2_delta  = baseline["co2_kg_day"] - after["co2_kg_day"]
pm25_delta = baseline["pm25_g_day"] - after["pm25_g_day"]
walk_delta = after["walkability"]   - baseline["walkability"]
print("CO2 saved  = %.2f kg/day" % co2_delta)
print("PM25 saved = %.2f g/day"  % pm25_delta)
print("Walk gain  = +%.1f pts"   % walk_delta)

assert co2_delta  > 0, "FAIL: CO2 did not decrease"
assert pm25_delta > 0, "FAIL: PM2.5 did not decrease"
assert walk_delta > 0, "FAIL: Walkability did not increase"
print("ALL ASSERTIONS PASSED")
