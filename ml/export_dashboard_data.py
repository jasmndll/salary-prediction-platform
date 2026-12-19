import json
import os
import sys

import joblib
import numpy as np
import pandas as pd

_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT_DIR = os.path.abspath(os.path.join(_CURRENT_DIR, ".."))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

TRAIN_PATH = os.path.join(_ROOT_DIR, "data", "processed", "train.csv")
TEST_PATH = os.path.join(_ROOT_DIR, "data", "processed", "test.csv")
MODEL_PATH = os.path.join(_ROOT_DIR, "ml", "artifacts", "salary_model.joblib")
SCHEMA_PATH = os.path.join(_ROOT_DIR, "ml", "schema.json")
PERSONAS_PATH = os.path.join(_ROOT_DIR, "ml", "artifacts", "career_personas.csv")
RULES_PATH = os.path.join(_ROOT_DIR, "ml", "artifacts", "association_rules.csv")
PREDICTIONS_PATH = os.path.join(_ROOT_DIR, "outputs", "predictions.csv")
OUT_PATH = os.path.join(_ROOT_DIR, "frontend", "src", "data", "dashboard.json")


def main() -> None:
    train_df = pd.read_csv(TRAIN_PATH)
    test_df = pd.read_csv(TEST_PATH)
    full_df = pd.concat([train_df, test_df], ignore_index=True)

    bundle = joblib.load(MODEL_PATH)
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema = json.load(f)

    personas_df = pd.read_csv(PERSONAS_PATH)
    rules_df = pd.read_csv(RULES_PATH)
    preds_df = pd.read_csv(PREDICTIONS_PATH)

    bench_m = bundle["variants"]["benchmark"]["metrics"]
    prof_m = bundle["variants"]["profile"]["metrics"]

    # Department summary
    dept_summary = (
        full_df.groupby("Department")["MonthlyIncome"]
        .agg(["count", "median", "mean"])
        .sort_values("median", ascending=False)
        .reset_index()
        .to_dict(orient="records")
    )

    # JobRole summary
    role_summary = (
        full_df.groupby("JobRole")["MonthlyIncome"]
        .agg(["count", "median", "mean"])
        .sort_values("median", ascending=False)
        .reset_index()
        .to_dict(orient="records")
    )

    # JobLevel summary
    level_summary = (
        full_df.groupby("JobLevel")["MonthlyIncome"]
        .agg(["count", "median", "mean"])
        .sort_index()
        .reset_index()
        .to_dict(orient="records")
    )

    # OverTime & BusinessTravel summary
    overtime_summary = (
        full_df.groupby("OverTime")["MonthlyIncome"]
        .agg(["count", "median", "mean"])
        .reset_index()
        .to_dict(orient="records")
    )
    travel_summary = (
        full_df.groupby("BusinessTravel")["MonthlyIncome"]
        .agg(["count", "median", "mean"])
        .sort_values("median", ascending=False)
        .reset_index()
        .to_dict(orient="records")
    )

    # Sample rows for table view (real IBM HR attributes, anonymized row IDs)
    sample_cols = [
        "Department", "JobRole", "JobLevel", "Age", "TotalWorkingYears",
        "Education", "OverTime", "BusinessTravel", "MonthlyIncome",
    ]
    sample_rows = []
    for idx, row in full_df[sample_cols].head(40).iterrows():
        sample_rows.append(
            {
                "id": f"EMP-{idx + 1:04d}",
                "department": str(row["Department"]),
                "jobRole": str(row["JobRole"]),
                "jobLevel": int(row["JobLevel"]),
                "age": int(row["Age"]),
                "totalWorkingYears": int(row["TotalWorkingYears"]),
                "education": int(row["Education"]),
                "overTime": str(row["OverTime"]),
                "businessTravel": str(row["BusinessTravel"]),
                "monthlyIncome": int(row["MonthlyIncome"]),
            }
        )

    # Experience progression bins
    exp_bins = [0, 3, 6, 10, 15, 20, 25, 45]
    exp_labels = ["0-3y", "4-6y", "7-10y", "11-15y", "16-20y", "21-25y", "26+y"]
    tmp_exp = full_df.copy()
    tmp_exp["exp_bin"] = pd.cut(
        tmp_exp["TotalWorkingYears"], bins=exp_bins, labels=exp_labels, include_lowest=True
    )
    exp_progression = (
        tmp_exp.groupby("exp_bin", observed=False)["MonthlyIncome"]
        .median()
        .fillna(0)
        .reset_index()
        .rename(columns={"exp_bin": "label", "MonthlyIncome": "medianIncome"})
        .to_dict(orient="records")
    )

    # Compact predictions sample for predicted-vs-actual chart
    pred_comparison = {
        v: preds_df[preds_df["variant"] == v][["actual", "predicted", "low", "high"]]
        .round(1)
        .to_dict(orient="records")
        for v in ["benchmark", "profile"]
    }

    # Top association rules
    top_rules = (
        rules_df[["antecedents", "consequents", "support", "confidence", "lift"]]
        .head(15)
        .round(4)
        .to_dict(orient="records")
    )

    # Personas
    personas = personas_df.round(2).to_dict(orient="records")

    payload = {
        "meta": {
            "dataset": "IBM HR Analytics Employee Attrition & Performance",
            "totalEmployees": int(len(full_df)),
            "trainRows": int(len(train_df)),
            "testRows": int(len(test_df)),
            "medianIncome": float(full_df["MonthlyIncome"].median()),
            "meanIncome": float(round(full_df["MonthlyIncome"].mean(), 2)),
            "minIncome": int(full_df["MonthlyIncome"].min()),
            "maxIncome": int(full_df["MonthlyIncome"].max()),
            "currencyNote": "Currency unit is not explicitly stated in the source dataset.",
        },
        "models": {
            "benchmark": {
                "name": bundle["variants"]["benchmark"]["model_name"],
                "bestParams": bundle["variants"]["benchmark"]["best_params"],
                "residualRange": bundle["variants"]["benchmark"]["residual_quantiles"],
                "metrics": {k: round(float(v), 4) for k, v in bench_m.items()},
            },
            "profile": {
                "name": bundle["variants"]["profile"]["model_name"],
                "bestParams": bundle["variants"]["profile"]["best_params"],
                "residualRange": bundle["variants"]["profile"]["residual_quantiles"],
                "metrics": {k: round(float(v), 4) for k, v in prof_m.items()},
            },
        },
        "byDepartment": dept_summary,
        "byJobRole": role_summary,
        "byJobLevel": level_summary,
        "byOverTime": overtime_summary,
        "byBusinessTravel": travel_summary,
        "experienceProgression": exp_progression,
        "careerPersonas": personas,
        "associationRules": top_rules,
        "predictions": pred_comparison,
        "sampleEmployees": sample_rows,
        "schema": schema,
    }

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Exported real dashboard data to {OUT_PATH}")


if __name__ == "__main__":
    main()
