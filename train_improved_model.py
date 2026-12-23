# -*- coding: utf-8 -*-
"""
Created on Tue Dec 22 22:38:49 2026

@author: user
"""



import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline

BASE = Path(r"C:\Users\user\Desktop\data set\data set\shoreline_output")

df = pd.read_csv(BASE / "ml_features_dataset.csv")

results = []

for region in df["region"].unique():

    part = df[df["region"] == region].sort_values("new_date")

    excluded = {
        "region", "old_date", "new_date", "target_distance_m"
    }

    X = part.drop(columns=list(excluded))
    y = part["target_distance_m"]

    if len(part) < 10:
        continue

    split = int(len(part) * 0.8)

    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]

    models = {
        "RandomForest": RandomForestRegressor(
            n_estimators=300, max_depth=5, random_state=42
        ),
        "ExtraTrees": ExtraTreesRegressor(
            n_estimators=300, max_depth=5, random_state=42
        ),
        "GradientBoosting": GradientBoostingRegressor(
            n_estimators=100, max_depth=2, learning_rate=0.03,
            random_state=42
        )
    }

    best_model = None
    best_mae = float("inf")

    print("\nREGION:", region)

    for name, estimator in models.items():

        model = make_pipeline(
            SimpleImputer(strategy="median"),
            estimator
        )

        model.fit(X_train, y_train)
        pred = model.predict(X_test)

        mae = mean_absolute_error(y_test, pred)
        rmse = np.sqrt(mean_squared_error(y_test, pred))
        r2 = r2_score(y_test, pred)

        print(name, "| MAE:", round(mae, 2),
              "| RMSE:", round(rmse, 2),
              "| R2:", round(r2, 3))

        results.append({
            "region": region,
            "model": name,
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2
        })

        if mae < best_mae:
            best_mae = mae
            best_model = model

    joblib.dump(best_model, BASE / f"{region}_improved_model.pkl")

pd.DataFrame(results).to_csv(
    BASE / "improved_model_evaluation.csv", index=False
)

print("\nComparison completed!")
