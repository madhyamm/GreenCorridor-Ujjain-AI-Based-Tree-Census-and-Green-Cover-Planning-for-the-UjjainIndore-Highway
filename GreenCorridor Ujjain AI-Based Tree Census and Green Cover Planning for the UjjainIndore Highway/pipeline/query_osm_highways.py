import requests
import json
import os
import yaml
import geopandas as gpd
from shapely.geometry import LineString, MultiLineString, Point
from shapely.ops import linemerge, unary_union, substring
from pyproj import Transformer

BBOX = "22.65,75.7,23.25,76.0"

def query_osm_highways():
    """Query Overpass API for all highway candidates in the Ujjain-Indore bounding box."""
    # Several public Overpass endpoints for reliability
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter"
    ]
    
    query = f"""[out:json][timeout:60];
(
  way["highway"]["ref"~"59"]({BBOX});
  way["highway"]["ref"~"27"]({BBOX});
  way["highway"]["ref"~"52"]({BBOX});
  way["highway"]["name"~"Ujjain|Indore"]({BBOX});
);
out geom;
"""
    headers = {"User-Agent": "GreenCorridorUjjain/2.0 (Highway GIS)"}
    
    data = None
    for url in endpoints:
        try:
            print(f"Querying Overpass API via {url}...")
            resp = requests.post(url, data={"data": query}, headers=headers, timeout=60)
            if resp.status_code == 200:
                data = resp.json()
                print(f"Successfully retrieved {len(data.get('elements', []))} elements!")
                break
        except Exception as e:
            print(f"Error querying {url}: {e}")
            
    if not data:
        raise RuntimeError("Failed to fetch data from Overpass API")
        
    return data

if __name__ == "__main__":
    data = query_osm_highways()
    with open("data/processed/osm_raw_ways.json", "w", encoding="utf-8") as f:
        json.dump(data, f)
    print("Saved raw OSM ways to data/processed/osm_raw_ways.json")
