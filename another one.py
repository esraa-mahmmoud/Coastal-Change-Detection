# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 13:23:12 2026

@author: user
"""

from pathlib import Path
import rasterio

BASE_DIR = Path(r"C:\Users\user\Desktop\data set\data set")

for region in ["alexandria", "abu_qir"]:

    folder = BASE_DIR / region
    files = sorted(folder.glob("*.tif"))

    print("\n" + "=" * 50)
    print("REGION:", region)
    print("TOTAL FILES:", len(files))
    print("=" * 50)

    for file in files:
        with rasterio.open(file) as src:
            print(
                file.name,
                "| Date:", src.tags().get("ACQUISITION_DATE"),
                "| Shape:", (src.height, src.width),
                "| Bands:", src.count,
                "| CRS:", src.crs
            )
            
from pathlib import Path
import rasterio
import numpy as np

BASE_DIR = Path(r"C:\Users\user\Desktop\data set\data set")

for region in ["alexandria", "abu_qir"]:

    print("\n==========", region, "==========")

    for file in sorted((BASE_DIR / region).glob("*.tif")):

        with rasterio.open(file) as src:
            arr = src.read(1, masked=True)

            total = arr.size
            valid = np.ma.count(arr)
            nodata = total - valid

            nodata_pct = (nodata / total) * 100

            print(
                file.name,
                "| Resolution:", src.res,
                "| NoData:", round(nodata_pct, 2), "%",
                "| Bounds:", tuple(round(x, 2) for x in src.bounds)
            )
            
            
from pathlib import Path
import rasterio
import numpy as np

BASE_DIR = Path(r"C:\Users\user\Desktop\data set\data set")

bad_dates = [
    "2018_Q4_Autumn",
    "2019_Q3_Summer",
    "2020_Q4_Autumn",
    "2022_Q4_Autumn",
    "2023_Q1_Winter",
    "2023_Q3_Summer",
    "2026_Q1_Winter"
]

for region in ["alexandria", "abu_qir"]:

    print("\n==========", region, "==========")

    for date in bad_dates:

        path = BASE_DIR / region / f"{date}.tif"

        with rasterio.open(path) as src:

            print("\n", date)

            for band in range(1, 10):

                arr = src.read(band, masked=True)
                valid = np.ma.count(arr)
                total = arr.size

                print(
                    f"Band {band}: "
                    f"Valid = {valid}, "
                    f"NoData = {100 * (total-valid)/total:.2f}%"
                )
                
                
from pathlib import Path
import rasterio

BASE_DIR = Path(r"C:\Users\user\Desktop\data set\data set")

bad_dates = [
    "2018_Q4_Autumn",
    "2019_Q3_Summer",
    "2020_Q4_Autumn",
    "2022_Q4_Autumn",
    "2023_Q1_Winter",
    "2023_Q3_Summer",
    "2026_Q1_Winter"
]

for region in ["alexandria", "abu_qir"]:

    print("\n==========", region, "==========")

    for date in bad_dates:

        path = BASE_DIR / region / f"{date}.tif"

        with rasterio.open(path) as src:

            tags = src.tags()

            print("\n", date)
            print("SOURCE_SCENE:", tags.get("SOURCE_SCENE"))
            print("ACQUISITION_DATE:", tags.get("ACQUISITION_DATE"))
            print("CLOUD_COVER_PCT:", tags.get("CLOUD_COVER_PCT"))
            print("PROCESSING_BASELINE:", tags.get("PROCESSING_BASELINE"))
            
import rasterio
import numpy as np
from pathlib import Path

path = Path(
    r"C:\Users\user\Desktop\data set\data set"
    r"\alexandria\2018_Q4_Autumn.tif"
)

with rasterio.open(path) as src:

    print("NoData metadata:", src.nodata)
    print("Band count:", src.count)
    print("Mask flags:", src.mask_flag_enums)

    for b in range(1, 10):
        arr = src.read(b)

        print(
            f"Band {b}: "
            f"Min={np.min(arr)}, "
            f"Max={np.max(arr)}, "
            f"Unique values={len(np.unique(arr))}, "
            f"First values={np.unique(arr)[:5]}"
        )
        
from pathlib import Path
import rasterio
import numpy as np

BASE_DIR = Path(r"C:\Users\user\Desktop\data set\data set")

regions = ["alexandria", "abu_qir"]

bad_dates = [
    "2018_Q4_Autumn",
    "2019_Q3_Summer",
    "2020_Q4_Autumn",
    "2022_Q4_Autumn",
    "2023_Q1_Winter",
    "2023_Q3_Summer",
    "2026_Q1_Winter",
]

valid_files = {}

for region in regions:
    folder = BASE_DIR / region
    valid_files[region] = []

    for file in sorted(folder.glob("*.tif")):
        if any(date in file.stem for date in bad_dates):
            continue

        try:
            with rasterio.open(file) as src:
                sample = src.read(1)
                valid = np.isfinite(sample) & (sample != src.nodata)

                if valid.any():
                    valid_files[region].append(file)
        except Exception as e:
            print(f"Skipped: {file.name} | {e}")

    print(f"\n{region}: {len(valid_files[region])} valid files")
    
import rasterio
import numpy as np
import matplotlib.pyplot as plt

test_file = valid_files["abu_qir"][0]

with rasterio.open(test_file) as src:
    mndwi = src.read(7)
    rgb = src.read([3, 2, 1])
    nodata = src.nodata

valid = np.isfinite(mndwi) & (mndwi != nodata)

plt.figure(figsize=(12, 6))
plt.imshow(np.where(valid, mndwi, np.nan), cmap="RdYlBu", vmin=-1, vmax=1)
plt.colorbar(label="MNDWI")
plt.title(test_file.name)
plt.axis("off")
plt.show()

print("Test image:", test_file.name)
print("Valid pixels:", valid.sum())
print("MNDWI min:", np.nanmin(np.where(valid, mndwi, np.nan)))
print("MNDWI max:", np.nanmax(np.where(valid, mndwi, np.nan)))

import rasterio
import numpy as np
import matplotlib.pyplot as plt

test_file = valid_files["abu_qir"][0]

with rasterio.open(test_file) as src:
    mndwi = src.read(7)
    rgb = src.read([3, 2, 1]).astype(np.float32)
    nodata = src.nodata

valid = np.isfinite(mndwi) & (mndwi != nodata)

# Water classification
water = (mndwi > 0) & valid

# Normalize RGB for display
rgb_display = np.zeros_like(rgb)

for i in range(3):
    band = rgb[i]
    values = band[valid]
    low, high = np.percentile(values, [2, 98])
    rgb_display[i] = np.clip((band - low) / (high - low), 0, 1)

rgb_display = np.moveaxis(rgb_display, 0, -1)

# Plot
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

axes[0].imshow(rgb_display)
axes[0].set_title("Original RGB")
axes[0].axis("off")

axes[1].imshow(rgb_display)
axes[1].imshow(
    np.ma.masked_where(~water, water),
    cmap="Blues",
    alpha=0.55
)
axes[1].set_title("Water Classification (MNDWI > 0)")
axes[1].axis("off")

plt.tight_layout()
plt.show()

print("Water pixels:", water.sum())
print("Water percentage:", water.sum() / valid.sum() * 100)
print("Land pixels:", valid.sum() - water.sum())