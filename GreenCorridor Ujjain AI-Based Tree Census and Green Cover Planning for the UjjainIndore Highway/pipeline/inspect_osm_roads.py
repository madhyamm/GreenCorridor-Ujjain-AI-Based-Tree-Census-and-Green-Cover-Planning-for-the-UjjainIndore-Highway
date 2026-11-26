import json
from collections import defaultdict
from shapely.geometry import LineString
from pyproj import Transformer

transformer = Transformer.from_crs("EPSG:4326", "EPSG:32643", always_xy=True)

with open("data/processed/osm_raw_ways.json", "r", encoding="utf-8") as f:
    data = json.load(f)

elements = data.get("elements", [])
print(f"Total elements: {len(elements)}")

ref_stats = defaultdict(lambda: {"count": 0, "length_km": 0.0, "names": set()})

for el in elements:
    tags = el.get("tags", {})
    geom = el.get("geometry", [])
    if len(geom) < 2:
        continue
    pts = [(g["lon"], g["lat"]) for g in geom]
    proj_pts = [transformer.transform(lon, lat) for lon, lat in pts]
    length_km = LineString(proj_pts).length / 1000.0
    
    ref = tags.get("ref", tags.get("name", "Unassigned"))
    name = tags.get("name", "")
    
    ref_stats[ref]["count"] += 1
    ref_stats[ref]["length_km"] += length_km
    if name:
        ref_stats[ref]["names"].add(name)

print("\n=== Road References & Lengths Found in Ujjain-Indore Bounding Box ===")
for ref, s in sorted(ref_stats.items(), key=lambda x: x[1]["length_km"], reverse=True):
    names_str = ", ".join(list(s["names"])[:2])
    c = s["count"]
    l = s["length_km"]
    print(f"Ref: {ref:20s} | Ways: {c:3d} | Length: {l:6.1f} km | Names: {names_str}")
