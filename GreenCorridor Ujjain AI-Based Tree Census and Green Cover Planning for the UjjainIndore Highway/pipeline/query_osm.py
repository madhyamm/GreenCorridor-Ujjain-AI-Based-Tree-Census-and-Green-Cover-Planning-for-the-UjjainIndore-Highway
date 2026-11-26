import requests
import json

bbox = "22.65,75.7,23.25,76.0"
query = f"""[out:json][timeout:35];
(
  way["ref"~"59"]({bbox});
  way["highway"]["name"~"Ujjain|Indore"]({bbox});
);
out tags;
"""
url = "https://overpass-api.de/api/interpreter"
headers = {"User-Agent": "GreenCorridorUjjain/1.0 (GIS research)"}
resp = requests.post(url, data={"data": query}, headers=headers, timeout=45)
print("Status Code:", resp.status_code)
print("Response text preview:", resp.text[:300])
