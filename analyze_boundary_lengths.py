# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 20:21:31 2026
analyze_boundary_lengths.py

@author: user
"""

import ijson
import numpy as np
from pathlib import Path
from shapely.geometry import shape
from collections import defaultdict

# Input file
INPUT_FILE = Path(
    r"C:\Users\user\Desktop\data set\data set\shoreline_output\all_water_boundaries.geojson"
)

# Statistics for each region
lengths_by_region = defaultdict(list)

feature_count = 0
invalid_count = 0

print("Starting boundary length analysis...")

with open(INPUT_FILE, "rb") as f:

    features = ijson.items(f, "features.item")

    for feature in features:

        try:
            region = feature["properties"]["region"]

            geom = shape(feature["geometry"])

            # GeoJSON coordinates are lon/lat.
            # Transform to UTM before measuring.
            from pyproj import Transformer

            if region == "alexandria":
                transformer = Transformer.from_crs(
                    "EPSG:4326", "EPSG:32635", always_xy=True
                )
            else:
                transformer = Transformer.from_crs(
                    "EPSG:4326", "EPSG:32635", always_xy=True
                )

            from shapely.ops import transform

            geom_utm = transform(
                transformer.transform,
                geom
            )

            length_m = geom_utm.length

            if length_m > 0:
                lengths_by_region[region].append(length_m)
                feature_count += 1
            else:
                invalid_count += 1

            if feature_count % 50000 == 0:
                print("Analyzed:", feature_count)

        except Exception:
            invalid_count += 1


# Final statistics
print("\n========== RESULTS ==========")

for region, values in lengths_by_region.items():

    arr = np.array(values)

    print(f"\nRegion: {region}")
    print("Number of lines:", len(arr))
    print("Minimum length:", round(arr.min(), 2), "m")
    print("Median length:", round(np.median(arr), 2), "m")
    print("75th percentile:", round(np.percentile(arr, 75), 2), "m")
    print("90th percentile:", round(np.percentile(arr, 90), 2), "m")
    print("95th percentile:", round(np.percentile(arr, 95), 2), "m")
    print("Maximum length:", round(arr.max(), 2), "m")

print("\nTotal analyzed:", feature_count)
print("Invalid features:", invalid_count)
print("Analysis completed.")

