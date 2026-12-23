# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 22:25:53 2026
calculate_coastal_change.py
@author: user
"""


import json
import csv
from pathlib import Path
from collections import defaultdict
from shapely.geometry import shape
from shapely.ops import transform, nearest_points
from shapely.strtree import STRtree
from pyproj import Transformer

BASE = Path(
    r"C:\Users\user\Desktop\data set\data set\shoreline_output"
)

INPUT = BASE / "final_shorelines.geojson"
OUTPUT = BASE / "coastal_change.csv"

project = Transformer.from_crs(
    "EPSG:4326", "EPSG:32635", always_xy=True
).transform

groups = defaultdict(list)

print("Loading shorelines...")

with open(INPUT, "r", encoding="utf-8") as f:
    data = json.load(f)

for feature in data["features"]:
    props = feature["properties"]
    geom_data = feature.get("geometry")

    if not geom_data:
        continue

    line = transform(project, shape(geom_data))

    if line.is_empty or line.length < 100:
        continue

    groups[(props["region"], props["date"])].append(line)

print("Calculating change...")

results = []

for region in ["alexandria", "abu_qir"]:
    dates = sorted(
        date for r, date in groups if r == region
    )

    for old_date, new_date in zip(dates, dates[1:]):
        old_lines = groups[(region, old_date)]
        new_lines = groups[(region, new_date)]

        tree = STRtree(old_lines)

        distances = []

        for new_line in new_lines:
            candidates = tree.query(new_line)

            for idx in candidates:
                distance = new_line.distance(old_lines[int(idx)])
                if distance > 0:
                    distances.append(distance)

        if not distances:
            continue

        results.append([
            region,
            old_date,
            new_date,
            round(sum(distances) / len(distances), 2),
            round(min(distances), 2),
            round(max(distances), 2),
            len(distances)
        ])

with open(OUTPUT, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow([
        "region", "old_date", "new_date",
        "mean_distance_m", "min_distance_m",
        "max_distance_m", "measurements"
    ])
    writer.writerows(results)

print("Finished!")
print("Comparisons:", len(results))
print("Saved:", OUTPUT)
