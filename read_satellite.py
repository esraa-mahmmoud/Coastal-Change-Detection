# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 12:43:17 2026

@author: user
"""


import rasterio
from pathlib import Path

# تحديد مكان الداتا
data_path = Path(r"C:\Users\user\Desktop\data set")

# البحث عن ملفات TIFF داخل كل الفولدرات الفرعية
tif_files = list(data_path.rglob("*.tif"))
tif_files += list(data_path.rglob("*.tiff"))

# عرض عدد الصور
print("Total TIFF files:", len(tif_files))

# التأكد من وجود صور
if len(tif_files) > 0:

    # اختيار أول صورة
    image_path = tif_files[0]

    print("\nSelected image:", image_path.name)

    # فتح الصورة وقراءة معلوماتها
    with rasterio.open(image_path) as src:

        print("\n--- IMAGE INFORMATION ---")

        print("Width:", src.width)
        print("Height:", src.height)

        print("Number of Bands:", src.count)

        print("Data Types:", src.dtypes)

        print("CRS:", src.crs)

        print("Bounds:", src.bounds)

        print("Resolution:", src.res)

        print("No Data Value:", src.nodata)

else:
    print("No TIFF files found!")




import rasterio

with rasterio.open(image_path) as src:

    print("IMAGE METADATA")
    print("----------------------")

    # معلومات عامة
    print("Driver:", src.driver)
    print("CRS:", src.crs)
    print("Shape:", src.shape)

    # معلومات كل Band
    print("\nBANDS INFORMATION")

    for band_num in range(1, src.count + 1):

        print(f"\nBand {band_num}")
        print("Description:", src.descriptions[band_num - 1])
        print("Data Type:", src.dtypes[band_num - 1])
        print("NoData:", src.nodatavals[band_num - 1])

    # Tags الموجودة داخل الصورة
    print("\nIMAGE TAGS")
    print(src.tags())

    

import rasterio
import numpy as np
import matplotlib.pyplot as plt

with rasterio.open(image_path) as src:

    # قراءة الصورة مع استبعاد قيم NoData
    data = src.read(masked=True)

    print("BAND STATISTICS")
    print("-" * 45)

    band_names = [
        "Blue", "Green", "Red", "NIR",
        "SWIR1", "NDWI", "MNDWI", "NDVI", "NDBI"
    ]

    for i, name in enumerate(band_names):

        band = data[i]
        values = band.compressed()

        if len(values) == 0:
            print(name, ": No valid data")
            continue

        print(f"\n{name}")
        print("Min:", np.min(values))
        print("Max:", np.max(values))
        print("Mean:", np.mean(values))
        print("Median:", np.median(values))
        print("Valid pixels:", len(values))


    # RGB Visualization
    red = data[2]
    green = data[1]
    blue = data[0]

    def normalize(band):
        values = band.compressed()
        low, high = np.percentile(values, [2, 98])

        return np.clip(
            (band - low) / (high - low),
            0, 1
        )

    rgb = np.ma.dstack([
        normalize(red),
        normalize(green),
        normalize(blue)
    ])

    plt.figure(figsize=(10, 7))
    plt.imshow(rgb)
    plt.title("Sentinel-2 RGB Image - Abu Qir")
    plt.axis("off")
    plt.show()


    # NDWI Visualization
    plt.figure(figsize=(10, 7))
    plt.imshow(data[5], cmap="RdYlBu", vmin=-1, vmax=1)
    plt.colorbar(label="NDWI")
    plt.title("NDWI - Water Index")
    plt.axis("off")
    plt.show()

