# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 22:12:24 2026

@author: user
"""



import json
from pathlib import Path
from shapely.geometry import shape, box
from shapely.ops import transform
from pyproj import Transformer

BASE = Path(
    r"C:\Users\user\Desktop\data set\data set\shoreline_output"
)

INPUT = BASE / "coastline_candidates_clean.geojson"
OUTPUT = BASE / "coastline_spatial_candidates.geojson"

# حدود تقريبية لمناطق الدراسة بالدرجات
REGIONS = {
    "alexandria": (29.82, 31.14, 30.02, 31.26),
    "abu_qir": (30.02, 31.24, 30.22, 31.36),
}

transformer = Transformer.from_crs(
    "EPSG:4326", "EPSG:32635", always_xy=True
)

features_out = []

print("Filtering candidate lines...")

with open(INPUT, "r", encoding="utf-8") as f:
    data = json.load(f)

for feature in data["features"]:
    props = feature.get("properties", {})
    region = props.get("region")

    if region not in REGIONS:
        continue

    geom = shape(feature["geometry"])

    # الاحتفاظ بالخطوط التي تلامس نطاق الساحل الشمالي
    min_lon, min_lat, max_lon, max_lat = REGIONS[region]

    # نطاق بحري تقريبي شمال منطقة الدراسة
    coastal_zone = box(
        min_lon, max_lat - 0.025,
        max_lon, max_lat
    )

    if geom.intersects(coastal_zone):
        features_out.append(feature)

print("Saving...")

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(
        {
            "type": "FeatureCollection",
            "features": features_out
        },
        f,
        ensure_ascii=False
    )

print("Finished")
print("Selected lines:", len(features_out))
print("Output:", OUTPUT)
