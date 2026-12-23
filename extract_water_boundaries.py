
import json
import numpy as np
import rasterio

from pathlib import Path
from skimage.measure import find_contours
from pyproj import Transformer


# ==========================================
# 1. PATHS AND SETTINGS
# ==========================================

BASE_DIR = Path(r"C:\Users\user\Desktop\data set\data set")

OUTPUT_DIR = BASE_DIR / "shoreline_output"
OUTPUT_DIR.mkdir(exist_ok=True)

REGIONS = ["alexandria", "abu_qir"]

BAD_DATES = [
    "2018_Q4_Autumn",
    "2019_Q3_Summer",
    "2020_Q4_Autumn",
    "2022_Q4_Autumn",
    "2023_Q1_Winter",
    "2023_Q3_Summer",
    "2026_Q1_Winter",
]

THRESHOLD = 0.0

transformer = Transformer.from_crs(
    "EPSG:32635",
    "EPSG:4326",
    always_xy=True
)


# ==========================================
# 2. CHECK TIFF VALIDITY
# ==========================================

def is_valid_file(file):

    try:
        with rasterio.open(file) as src:

            if src.count < 7:
                return False

            mndwi = src.read(7)

            valid = (
                np.isfinite(mndwi) &
                (mndwi != src.nodata)
            )

            return valid.any()

    except Exception as e:
        print(f"Skipped corrupted file: {file.name} | {e}")
        return False


# ==========================================
# 3. EXTRACT WATER BOUNDARIES
# ==========================================

features = []

processed = 0
skipped = 0

for region in REGIONS:

    folder = BASE_DIR / region

    files = sorted(folder.glob("*.tif"))

    print(f"\nProcessing region: {region}")
    print(f"Found files: {len(files)}")

    for file in files:

        # Skip known corrupted dates
        if any(date in file.stem for date in BAD_DATES):
            skipped += 1
            print(f"Skipped known bad file: {file.name}")
            continue

        # Check file validity
        if not is_valid_file(file):
            skipped += 1
            print(f"Skipped invalid file: {file.name}")
            continue

        try:

            with rasterio.open(file) as src:

                mndwi = src.read(7)

                valid = (
                    np.isfinite(mndwi) &
                    (mndwi != src.nodata)
                )

                # Water classification
                water = (mndwi > THRESHOLD) & valid

                # Extract boundaries
                contours = find_contours(
                    water.astype(np.uint8),
                    level=0.5,
                    mask=valid
                )

                for contour in contours:

                    rows = contour[:, 0]
                    cols = contour[:, 1]

                    # Convert pixel coordinates to map coordinates
                    xs, ys = rasterio.transform.xy(
                        src.transform,
                        rows,
                        cols,
                        offset="center"
                    )

                    # Convert UTM to longitude and latitude
                    lon, lat = transformer.transform(xs, ys)

                    coordinates = [
                        [float(x), float(y)]
                        for x, y in zip(lon, lat)
                    ]

                    if len(coordinates) < 2:
                        continue

                    features.append({
                        "type": "Feature",
                        "properties": {
                            "region": region,
                            "date": file.stem,
                            "points": len(coordinates)
                        },
                        "geometry": {
                            "type": "LineString",
                            "coordinates": coordinates
                        }
                    })

            processed += 1

            print(
                f"Processed: {region} | "
                f"{file.name} | "
                f"Total lines: {len(features)}"
            )

        except Exception as e:

            skipped += 1

            print(
                f"Error processing {file.name}: {e}"
            )


# ==========================================
# 4. SAVE GEOJSON
# ==========================================

output = {
    "type": "FeatureCollection",
    "features": features
}

output_path = OUTPUT_DIR / "all_water_boundaries.geojson"

with open(output_path, "w", encoding="utf-8") as f:

    json.dump(
        output,
        f,
        ensure_ascii=False
    )


# ==========================================
# 5. FINAL REPORT
# ==========================================

print("\n" + "=" * 45)
print("PROCESSING COMPLETED")
print("=" * 45)

print("Processed files:", processed)
print("Skipped files:", skipped)
print("Total boundary lines:", len(features))

print("Output file:")
print(output_path)


from pathlib import Path

output_path = Path(
    r"C:\Users\user\Desktop\data set\data set\shoreline_output\all_water_boundaries.geojson"
)

size_mb = output_path.stat().st_size / (1024 * 1024)

print("GeoJSON file size:", round(size_mb, 2), "MB")