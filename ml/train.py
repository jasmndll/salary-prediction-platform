import json
import os
import sys
from datetime import datetime

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    root_mean_squared_error,
)
from sklearn.model_selection import KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT_DIR = os.path.abspath(os.path.join(_CURRENT_DIR, ".."))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from ml.features import HRFeatureEngineer

_TRAIN_PATH = os.path.join(_ROOT_DIR, "data", "processed", "train.csv")
_TEST_PATH = os.path.join(_ROOT_DIR, "data", "processed", "test.csv")
_ARTIFACTS_DIR = os.path.join(_CURRENT_DIR, "artifacts")
_MODEL_PATH = os.path.join(_ARTIFACTS_DIR, "salary_model.joblib")
_SCHEMA_PATH = os.path.join(_CURRENT_DIR, "schema.json")


def make_rf_pipeline(max_depth: int, min_samples_leaf: int = 4, n_estimators: int = 200) -> Pipeline:
    prep = ColumnTransformer(
        [
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                make_column_selector(dtype_include=["object", "category"]),
            ),
            (
                "num",
                "passthrough",
                make_column_selector(dtype_exclude=["object", "category"]),
            ),
        ]
    )
    return Pipeline(
        [
            (
                "fe",
                HRFeatureEngineer(
                    add_ratios=True,
                    add_kmeans=True,
                    add_rolegroup=True,
                    use_pca=False,
                ),
            ),
            ("prep", prep),
            (
                "reg",
                RandomForestRegressor(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    min_samples_leaf=min_samples_leaf,
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )


def build_variant_schema(df_full: pd.DataFrame, feature_cols: list) -> dict:
    cat_cols = df_full[feature_cols].select_dtypes(include=["object", "category"]).columns.tolist()
    num_cols = [c for c in feature_cols if c not in cat_cols]
    return {
        "required_fields": feature_cols,
        "categorical": {
            col: sorted(df_full[col].dropna().astype(str).unique().tolist())
            for col in cat_cols
        },
        "numeric": {
            col: {
                "min": float(df_full[col].min()),
                "max": float(df_full[col].max()),
            }
            for col in num_cols
        },
    }


def main() -> None:
    if not os.path.exists(_TRAIN_PATH) or not os.path.exists(_TEST_PATH):
        raise FileNotFoundError(
            f"Processed data not found. Expected {_TRAIN_PATH} and {_TEST_PATH}."
        )

    train_df = pd.read_csv(_TRAIN_PATH)
    test_df = pd.read_csv(_TEST_PATH)
    full_df = pd.concat([train_df, test_df], ignore_index=True)

    y_train = train_df["MonthlyIncome"]
    y_test = test_df["MonthlyIncome"]
    y_train_log = np.log(y_train)

    kf = KFold(n_splits=5, shuffle=True, random_state=42)

    configs = {
        "benchmark": {
            "drop_cols": ["MonthlyIncome"],
            "max_depth": 12,
            "min_samples_leaf": 4,
            "n_estimators": 200,
        },
        "profile": {
            "drop_cols": ["MonthlyIncome", "JobLevel"],
            "max_depth": 20,
            "min_samples_leaf": 4,
            "n_estimators": 200,
        },
    }

    variant_artifacts = {}
    variant_schemas = {}

    for vname, cfg in configs.items():
        X_train = train_df.drop(columns=cfg["drop_cols"])
        X_test = test_df.drop(columns=cfg["drop_cols"])
        feature_cols = X_train.columns.tolist()

        base_pipe = make_rf_pipeline(
            max_depth=cfg["max_depth"],
            min_samples_leaf=cfg["min_samples_leaf"],
            n_estimators=cfg["n_estimators"],
        )

        # Out-of-fold CV predictions & residuals in log space (TRAIN only)
        oof_pred_log = np.zeros(len(X_train))
        fold_maes = []
        for tr_idx, val_idx in kf.split(X_train, y_train):
            fold_pipe = clone(base_pipe)
            fold_pipe.fit(X_train.iloc[tr_idx], y_train_log.iloc[tr_idx])
            pred_val_log = fold_pipe.predict(X_train.iloc[val_idx])
            oof_pred_log[val_idx] = pred_val_log
            fold_maes.append(
                mean_absolute_error(y_train.iloc[val_idx], np.exp(pred_val_log))
            )

        oof_residuals = y_train_log.values - oof_pred_log
        q25, q75 = np.percentile(oof_residuals, [25, 75])

        # Fit final pipeline on full training set and evaluate ONCE on test set
        fitted_pipe = clone(base_pipe)
        fitted_pipe.fit(X_train, y_train_log)

        test_pred_log = fitted_pipe.predict(X_test)
        y_pred = np.exp(test_pred_log)
        y_low = np.exp(test_pred_log + q25)
        y_high = np.exp(test_pred_log + q75)

        mae = float(mean_absolute_error(y_test, y_pred))
        mse = float(mean_squared_error(y_test, y_pred))
        rmse = float(root_mean_squared_error(y_test, y_pred))
        r2 = float(r2_score(y_test, y_pred))
        coverage = float(np.mean((y_test.values >= y_low) & (y_test.values <= y_high)) * 100.0)
        cv_mae = float(np.mean(fold_maes))

        print(
            f"[{vname}] CV MAE={cv_mae:,.2f} | Test MAE={mae:,.2f} | "
            f"RMSE={rmse:,.2f} | R2={r2:.4f} | Coverage={coverage:.2f}% | "
            f"q25={q25:.4f}, q75={q75:.4f}"
        )

        variant_artifacts[vname] = {
            "pipeline": fitted_pipe,
            "model_name": "RandomForestRegressor",
            "best_params": {
                "n_estimators": cfg["n_estimators"],
                "max_depth": cfg["max_depth"],
                "min_samples_leaf": cfg["min_samples_leaf"],
            },
            "feature_columns": feature_cols,
            "residual_quantiles": {
                "q25": float(q25),
                "q75": float(q75),
            },
            "metrics": {
                "cv_mae": cv_mae,
                "test_mae": mae,
                "test_mse": mse,
                "test_rmse": rmse,
                "test_r2": r2,
                "coverage_pct": coverage,
            },
        }

        variant_schemas[vname] = build_variant_schema(full_df, feature_cols)

    os.makedirs(_ARTIFACTS_DIR, exist_ok=True)
    artifact_bundle = {
        "variants": variant_artifacts,
        "default_variant": "profile",
        "sklearn_version": sklearn.__version__,
        "trained_on_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "total_dataset_rows": int(len(full_df)),
        "created_at": datetime.now().isoformat(),
    }
    joblib.dump(artifact_bundle, _MODEL_PATH)
    print(f"Saved model bundle to {_MODEL_PATH}")

    schema_doc = {
        "allowed_variants": ["benchmark", "profile"],
        "default_variant": "profile",
        "variants": variant_schemas,
    }
    with open(_SCHEMA_PATH, "w", encoding="utf-8") as f:
        json.dump(schema_doc, f, indent=2)
    print(f"Saved schema to {_SCHEMA_PATH}")


if __name__ == "__main__":
    main()
