# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 20:29:24 2026
boundary_length_distribution.py
@author: user
"""


import ijson
from collections import defaultdict
from pathlib import Path
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform

INPUT_FILE = Path(
    r"C:\Users\user\Desktop\data set\data set\shoreline_output\all_water_boundaries.geojson"
)

thresholds = [20, 50, 100, 250, 500, 1000, 5000]

counts = defaultdict(lambda: {
    "total": 0,
    **{f"over_{t}m": 0 for t in thresholds}
})

transformer = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32635",
    always_xy=True
)

print("Analyzing length distribution...")

with open(INPUT_FILE, "rb") as f:

    for feature in ijson.items(f, "features.item"):

        region = feature["properties"]["region"]

        try:
            geom = shape(feature["geometry"])
            geom_utm = transform(
                transformer.transform,
                geom
            )

            length = geom_utm.length

            counts[region]["total"] += 1

            for t in thresholds:
                if length >= t:
                    counts[region][f"over_{t}m"] += 1

        except Exception:
            continue

print("\n========== LENGTH DISTRIBUTION ==========")

for region, stats in counts.items():

    print(f"\n{region.upper()}")
    print("Total:", stats["total"])

    for t in thresholds:
        print(
            f"Lines >= {t} m:",
            stats[f"over_{t}m"]
        )

print("\nAnalysis completed.")
