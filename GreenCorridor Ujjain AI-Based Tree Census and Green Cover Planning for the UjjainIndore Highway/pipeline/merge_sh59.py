import json
from shapely.geometry import LineString, MultiLineString, Point
from shapely.ops import linemerge, unary_union
from pyproj import Transformer
import geopandas as gpd

with open("data/processed/osm_raw_ways.json", "r", encoding="utf-8") as f:
    data = json.load(f)

elements = data.get("elements", [])
sh59_ways = []
for el in elements:
    tags = el.get("tags", {})
    ref = tags.get("ref", "")
    if "59" in ref:
        geom = el.get("geometry", [])
        if len(geom) >= 2:
            pts = [(g["lon"], g["lat"]) for g in geom]
            sh59_ways.append({
                "id": el["id"],
                "tags": tags,
                "geom": LineString(pts),
                "oneway": tags.get("oneway", "no")
            })

print(f"Total SH59 ways found: {len(sh59_ways)}")

# Check min/max latitude of all SH59 ways
all_lats = []
all_lons = []
for w in sh59_ways:
    for lon, lat in w["geom"].coords:
        all_lats.append(lat)
        all_lons.append(lon)

print(f"SH59 Latitude span: {min(all_lats):.5f} to {max(all_lats):.5f}")
print(f"SH59 Longitude span: {min(all_lons):.5f} to {max(all_lons):.5f}")

# Try linemerge
merged = linemerge([w["geom"] for w in sh59_ways])
print("Merged geometry type:", merged.geom_type)
if merged.geom_type == "MultiLineString":
    print(f"MultiLineString contains {len(merged.geoms)} lines")
    for i, g in enumerate(merged.geoms):
        lons, lats = zip(*g.coords)
        print(f"  Line {i}: {g.length * 111:.2f} km | Lat: {min(lats):.4f} -> {max(lats):.4f} | Lon: {min(lons):.4f} -> {max(lons):.4f}")
else:
    print(f"Single LineString of length {merged.length * 111:.2f} km")
