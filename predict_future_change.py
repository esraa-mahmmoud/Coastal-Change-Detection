# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 22:45:58 2026

@author: user
"""


import pandas as pd
import joblib
from pathlib import Path

BASE = Path(
    r"C:\Users\user\Desktop\data set\data set\shoreline_output"
)

INPUT = BASE / "ml_features_dataset.csv"
OUTPUT = BASE / "future_predictions.csv"

df = pd.read_csv(INPUT)

results = []

for region in ["alexandria", "abu_qir"]:

    part = df[df["region"] == region].copy()
    part = part.sort_values("new_date")

    if part.empty:
        print("No data for:", region)
        continue

    last = part.iloc[-1]

    # نفس أعمدة التدريب بالضبط
    excluded = {
        "region",
        "old_date",
        "new_date",
        "target_distance_m"
    }

    feature_cols = [
        col for col in part.columns
        if col not in excluded
    ]

    future = {}

    for col in feature_cols:

        if col == "year_gap":
            future[col] = 1

        elif col.startswith("old_"):
            new_col = "new_" + col[4:]
            future[col] = last[new_col]

        elif col.startswith("new_"):
            future[col] = last[col]

        elif col.startswith("change_"):
            future[col] = 0.0

    X_future = pd.DataFrame(
        [future],
        columns=feature_cols
    )

    model_path = BASE / f"{region}_improved_model.pkl"

    model = joblib.load(model_path)

    prediction = float(model.predict(X_future)[0])

    results.append({
        "region": region,
        "last_observed_date": last["new_date"],
        "predicted_next_period_distance_m": round(
            prediction, 2
        )
    })

    print("\nRegion:", region)
    print("Last date:", last["new_date"])
    print("Predicted distance:", round(prediction, 2), "m")

result_df = pd.DataFrame(results)

result_df.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

print("\nPrediction completed!")
print("Saved:", OUTPUT)
