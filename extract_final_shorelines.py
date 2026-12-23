# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 22:21:21 2026
extract_final_shorelines.py
@author: user
"""


import rasterio
import numpy as np
import json
from pathlib import Path
from scipy import ndimage
from skimage.measure import find_contours
from shapely.geometry import LineString, mapping
from pyproj import Transformer

BASE = Path(r"C:\Users\user\Desktop\data set\data set")
OUTPUT = BASE / "shoreline_output" / "final_shorelines.geojson"

REGIONS = ["alexandria", "abu_qir"]
BAD_DATES = {
    "2018_Q4_Autumn", "2019_Q3_Summer",
    "2020_Q4_Autumn", "2022_Q4_Autumn",
    "2023_Q1_Winter", "2023_Q3_Summer",
    "2026_Q1_Winter"
}

to_geo = Transformer.from_crs(
    "EPSG:32635", "EPSG:4326", always_xy=True
)

features = []

for region in REGIONS:
    folder = BASE / region

    for tif in sorted(folder.glob("*.tif")):
        date = tif.stem

        if date in BAD_DATES:
            continue

        print("Processing:", region, date)

        with rasterio.open(tif) as src:
            mndwi = src.read(7)
            valid = np.isfinite(mndwi) & (mndwi != -9999)

            water = (mndwi > 0) & valid

            # تحديد الماء المتصل بالحافة الشمالية للصورة
            labels, count = ndimage.label(
                water,
                structure=np.ones((3, 3), dtype=np.uint8)
            )

            edge_labels = np.unique(labels[0, :])
            edge_labels = edge_labels[edge_labels != 0]

            sea = np.isin(labels, edge_labels) & water

            contours = find_contours(
                sea.astype(np.uint8), 0.5
            )

            for contour in contours:
                if len(contour) < 10:
                    continue

                coords = []
                for row, col in contour:
                    x, y = src.transform * (col, row)
                    lon, lat = to_geo.transform(x, y)
                    coords.append((lon, lat))

                line = LineString(coords)

                if line.length == 0:
                    continue

                features.append({
                    "type": "Feature",
                    "properties": {
                        "region": region,
                        "date": date
                    },
                    "geometry": mapping(line)
                })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump({
        "type": "FeatureCollection",
        "features": features
    }, f)

print("\nFinished!")
print("Total shoreline lines:", len(features))
print("Saved:", OUTPUT)
