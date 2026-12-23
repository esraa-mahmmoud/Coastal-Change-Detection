# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 12:55:39 2026

@author: user
"""
from pathlib import Path

data_path = Path(r"C:\Users\user\Desktop\data set")

tif_files = list(data_path.rglob("*.tif"))

image_path = tif_files[0]

print(image_path)

import rasterio
import numpy as np
import matplotlib.pyplot as plt

with rasterio.open(image_path) as src:

    # قراءة NDWI و MNDWI
    ndwi = src.read(6, masked=True)
    mndwi = src.read(7, masked=True)

    # تحويل البيانات إلى مصفوفات صالحة
    ndwi_values = ndwi.compressed()
    mndwi_values = mndwi.compressed()

    # رسم توزيع NDWI
    plt.figure(figsize=(10, 5))

    plt.hist(ndwi_values, bins=100)
    plt.axvline(0, color="red", linestyle="--",
                label="Threshold = 0")

    plt.title("NDWI Distribution")
    plt.xlabel("NDWI Value")
    plt.ylabel("Pixel Count")
    plt.legend()
    plt.show()

    # رسم توزيع MNDWI
    plt.figure(figsize=(10, 5))

    plt.hist(mndwi_values, bins=100)
    plt.axvline(0, color="red", linestyle="--",
                label="Threshold = 0")

    plt.title("MNDWI Distribution")
    plt.xlabel("MNDWI Value")
    plt.ylabel("Pixel Count")
    plt.legend()
    plt.show()

    # حساب نسبة البكسلات الموجبة والسالبة
    print("NDWI ANALYSIS")
    print("Positive pixels:",
          np.mean(ndwi_values > 0) * 100, "%")

    print("Negative pixels:",
          np.mean(ndwi_values < 0) * 100, "%")

    print("\nMNDWI ANALYSIS")
    print("Positive pixels:",
          np.mean(mndwi_values > 0) * 100, "%")

    print("Negative pixels:",
          np.mean(mndwi_values < 0) * 100, "%")
    
    

import rasterio
import numpy as np
import matplotlib.pyplot as plt

with rasterio.open(image_path) as src:

    ndwi = src.read(6, masked=True)
    mndwi = src.read(7, masked=True)

    # استبعاد NoData
    valid = (~np.ma.getmaskarray(ndwi) &
             ~np.ma.getmaskarray(mndwi))

    ndwi_data = ndwi.data
    mndwi_data = mndwi.data

    # إنشاء Water Masks باستخدام Threshold = 0
    ndwi_water = (ndwi_data > 0) & valid
    mndwi_water = (mndwi_data > 0) & valid

    # مقارنة التصنيفين
    agreement = np.mean(
        ndwi_water[valid] == mndwi_water[valid]
    ) * 100

    print("NDWI Water Pixels:",
          np.sum(ndwi_water))

    print("MNDWI Water Pixels:",
          np.sum(mndwi_water))

    print("Classification Agreement:",
          agreement, "%")

    print("NDWI Water Percentage:",
          np.mean(ndwi_water[valid]) * 100)

    print("MNDWI Water Percentage:",
          np.mean(mndwi_water[valid]) * 100)

    # عرض Water Mask
    plt.figure(figsize=(10, 7))
    plt.imshow(ndwi_water, cmap="gray")
    plt.title("NDWI Water Mask (Threshold = 0)")
    plt.axis("off")
    plt.show()

    plt.figure(figsize=(10, 7))
    plt.imshow(mndwi_water, cmap="gray")
    plt.title("MNDWI Water Mask (Threshold = 0)")
    plt.axis("off")
    plt.show()

import rasterio
import numpy as np

with rasterio.open(image_path) as src:

    ndwi = src.read(6, masked=True)
    mndwi = src.read(7, masked=True)

    valid = (
        ~np.ma.getmaskarray(ndwi) &
        ~np.ma.getmaskarray(mndwi)
    )

    ndwi_water = (ndwi.data > 0) & valid
    mndwi_water = (mndwi.data > 0) & valid

    # تقسيم البكسلات حسب اتفاق المؤشرين
    both_water = ndwi_water & mndwi_water

    both_land = (~ndwi_water) & (~mndwi_water) & valid

    ndwi_only = ndwi_water & (~mndwi_water)

    mndwi_only = mndwi_water & (~ndwi_water)

    total = np.sum(valid)

    print("=== CLASSIFICATION COMPARISON ===")

    print("Both Water:",
          np.sum(both_water))

    print("Both Land:",
          np.sum(both_land))

    print("NDWI Water Only:",
          np.sum(ndwi_only))

    print("MNDWI Water Only:",
          np.sum(mndwi_only))

    print("\nDisagreement Percentage:",
          (np.sum(ndwi_only) + np.sum(mndwi_only))
          / total * 100)
    
    
import rasterio
import numpy as np

with rasterio.open(image_path) as src:
    ndwi = src.read(6, masked=True)
    mndwi = src.read(7, masked=True)

    valid = (
        ~np.ma.getmaskarray(ndwi) &
        ~np.ma.getmaskarray(mndwi)
    )

    ndwi_data = ndwi.data
    mndwi_data = mndwi.data

    thresholds = [-0.2, -0.1, 0, 0.1, 0.2]

    print("=== THRESHOLD ANALYSIS ===")

    for threshold in thresholds:

        ndwi_water = (ndwi_data > threshold) & valid
        mndwi_water = (mndwi_data > threshold) & valid

        ndwi_percentage = (
            np.sum(ndwi_water) / np.sum(valid) * 100
        )

        mndwi_percentage = (
            np.sum(mndwi_water) / np.sum(valid) * 100
        )

        print(f"\nThreshold: {threshold}")
        print(f"NDWI Water: {ndwi_percentage:.2f}%")
        print(f"MNDWI Water: {mndwi_percentage:.2f}%")

import rasterio
import numpy as np
import matplotlib.pyplot as plt

with rasterio.open(image_path) as src:
    ndwi = src.read(6, masked=True)
    mndwi = src.read(7, masked=True)

    valid = (
        ~np.ma.getmaskarray(ndwi) &
        ~np.ma.getmaskarray(mndwi)
    )

    ndwi_data = ndwi.data
    mndwi_data = mndwi.data

thresholds = [-0.1, 0, 0.1]

fig, axes = plt.subplots(2, 3, figsize=(15, 9))

for i, threshold in enumerate(thresholds):

    ndwi_mask = np.where(
        valid, ndwi_data > threshold, np.nan
    )

    mndwi_mask = np.where(
        valid, mndwi_data > threshold, np.nan
    )

    axes[0, i].imshow(ndwi_mask, cmap="Blues")
    axes[0, i].set_title(f"NDWI Threshold = {threshold}")

    axes[1, i].imshow(mndwi_mask, cmap="Blues")
    axes[1, i].set_title(f"MNDWI Threshold = {threshold}")

    axes[0, i].axis("off")
    axes[1, i].axis("off")

plt.tight_layout()
plt.show()

import rasterio
import numpy as np
from scipy import ndimage

with rasterio.open(image_path) as src:
    ndwi = src.read(6, masked=True)

    valid = ~np.ma.getmaskarray(ndwi)
    water = (ndwi.data > 0) & valid

# تحديد المناطق المتصلة
structure = np.ones((3, 3), dtype=int)

labels, number = ndimage.label(
    water,
    structure=structure
)

sizes = np.bincount(labels.ravel())
sizes[0] = 0

largest = np.sort(sizes)[::-1]

print("Total water regions:", number)
print("Largest 10 regions:", largest[:10])
print("Regions smaller than 100 pixels:",
      np.sum((sizes > 0) & (sizes < 100)))

import numpy as np

small_regions = sizes[sizes > 0]
small_regions = small_regions[small_regions < 100]

print("Small regions count:", len(small_regions))
print("Small regions total pixels:", np.sum(small_regions))
print("Average small region size:", np.mean(small_regions))
print("Largest small region:", np.max(small_regions))

print("\nRegion size distribution:")

for limit in [1, 5, 10, 20, 50, 100]:
    count = np.sum(
        (sizes > 0) & (sizes < limit)
    )
    print(f"Smaller than {limit}: {count}")
    
import rasterio
import numpy as np
from scipy import ndimage

with rasterio.open(image_path) as src:
    ndwi = src.read(6, masked=True)
    water = (ndwi.data > 0) & (~np.ma.getmaskarray(ndwi))

labels, number = ndimage.label(
    water,
    structure=np.ones((3, 3), dtype=int)
)

sizes = np.bincount(labels.ravel())
sizes[0] = 0

largest_labels = np.argsort(sizes)[-6:][::-1]

print("=== LARGEST WATER REGIONS ===")

for label_id in largest_labels:
    rows, cols = np.where(labels == label_id)

    print(
        f"Region ID: {label_id}, "
        f"Pixels: {sizes[label_id]}, "
        f"Rows: {rows.min()}-{rows.max()}, "
        f"Columns: {cols.min()}-{cols.max()}"
    )
    
    
import rasterio
import numpy as np
import matplotlib.pyplot as plt

with rasterio.open(image_path) as src:
    rgb = src.read([3, 2, 1]).astype("float32")
    ndwi = src.read(6, masked=True)

    valid = ~np.ma.getmaskarray(ndwi)
    water = (ndwi.data > 0) & valid

# تحسين عرض الألوان
rgb = np.moveaxis(rgb, 0, -1)

p2, p98 = np.percentile(rgb, [2, 98])

rgb = np.clip((rgb - p2) / (p98 - p2), 0, 1)

plt.figure(figsize=(12, 8))

plt.imshow(rgb)

plt.contour(
    water.astype(float),
    levels=[0.5],
    colors="red",
    linewidths=0.5
)

plt.title("Sentinel-2 RGB with NDWI Water Boundary")
plt.axis("off")

plt.show()

import rasterio
import numpy as np

from scipy import ndimage

with rasterio.open(image_path) as src:
    ndwi = src.read(6, masked=True)

    valid = ~np.ma.getmaskarray(ndwi)
    water = (ndwi.data > 0) & valid

labels, number = ndimage.label(
    water,
    structure=np.ones((3, 3), dtype=int)
)

# المناطق المائية المتصلة بحواف الصورة
edge_labels = np.unique(np.concatenate([
    labels[0, :],
    labels[-1, :],
    labels[:, 0],
    labels[:, -1]
]))

edge_labels = edge_labels[edge_labels != 0]

print("Water regions touching image edges:", len(edge_labels))

for label_id in edge_labels:
    print(
        "Region:", label_id,
        "| Pixels:", np.sum(labels == label_id)
    )
    
import numpy as np

main_water = (labels == 1)

print("=== MAIN WATER REGION EDGE CONTACT ===")

print("Top edge pixels:",
      np.sum(main_water[0, :]))

print("Bottom edge pixels:",
      np.sum(main_water[-1, :]))

print("Left edge pixels:",
      np.sum(main_water[:, 0]))

print("Right edge pixels:",
      np.sum(main_water[:, -1]))

import rasterio

with rasterio.open(image_path) as src:

    print("CRS:", src.crs)

    print("Top Left:", src.transform * (0, 0))

    print("Top Right:", src.transform * (src.width, 0))

    print("Bottom Left:", src.transform * (0, src.height))

    print("Bottom Right:",
          src.transform * (src.width, src.height))