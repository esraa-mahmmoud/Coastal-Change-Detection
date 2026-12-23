# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 22:30:49 2026

@author: user
"""


import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE = Path(
    r"C:\Users\user\Desktop\data set\data set\shoreline_output"
)

INPUT = BASE / "coastal_change.csv"

df = pd.read_csv(INPUT)

# تحويل التواريخ إلى أرقام زمنية
df["old_time"] = pd.to_datetime(
    df["old_date"].str.replace(
        r"_Q[1-4]_(Winter|Spring|Summer|Autumn)", "", regex=True
    ) + "-01-01"
).dt.year

df["new_time"] = pd.to_datetime(
    df["new_date"].str.replace(
        r"_Q[1-4]_(Winter|Spring|Summer|Autumn)", "", regex=True
    ) + "-01-01"
).dt.year

df["year_gap"] = df["new_time"] - df["old_time"]

results = []

for region in df["region"].unique():

    part = df[df["region"] == region].copy()
    part = part.sort_values("new_time")

    X = part[["old_time", "new_time", "year_gap"]]
    y = part["mean_distance_m"]

    if len(part) < 10:
        print("Not enough data:", region)
        continue

    split = int(len(part) * 0.8)

    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=5,
        random_state=42
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    joblib.dump(
        model,
        BASE / f"{region}_coastal_model.pkl"
    )

    results.append({
        "region": region,
        "samples": len(part),
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    })

    print(f"\n{region}")
    print("MAE:", round(mae, 3))
    print("RMSE:", round(rmse, 3))
    print("R2:", round(r2, 3))

pd.DataFrame(results).to_csv(
    BASE / "model_evaluation.csv",
    index=False
)

print("\nTraining completed!")
