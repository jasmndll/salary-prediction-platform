import json
import os
import sys

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

_ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from ml.predict import predict as run_prediction

MODEL_PATH = os.path.join(_ROOT_DIR, "ml", "artifacts", "salary_model.joblib")
SCHEMA_PATH = os.path.join(_ROOT_DIR, "ml", "schema.json")
PERSONAS_PATH = os.path.join(_ROOT_DIR, "ml", "artifacts", "career_personas.csv")
RULES_PATH = os.path.join(_ROOT_DIR, "ml", "artifacts", "association_rules.csv")
PREDICTIONS_PATH = os.path.join(_ROOT_DIR, "outputs", "predictions.csv")
TRAIN_PATH = os.path.join(_ROOT_DIR, "data", "processed", "train.csv")
TEST_PATH = os.path.join(_ROOT_DIR, "data", "processed", "test.csv")

st.set_page_config(page_title="Employee Salary Prediction (IBM HR)", layout="wide")


@st.cache_resource
def load_bundle():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_schema():
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_tables():
    train_df = pd.read_csv(TRAIN_PATH)
    test_df = pd.read_csv(TEST_PATH)
    full_df = pd.concat([train_df, test_df], ignore_index=True)
    personas_df = pd.read_csv(PERSONAS_PATH)
    rules_df = pd.read_csv(RULES_PATH)
    preds_df = pd.read_csv(PREDICTIONS_PATH)
    return full_df, personas_df, rules_df, preds_df


bundle = load_bundle()
schema = load_schema()
full_df, personas_df, rules_df, preds_df = load_tables()

bench_m = bundle["variants"]["benchmark"]["metrics"]
prof_m = bundle["variants"]["profile"]["metrics"]

st.title("Employee Salary Prediction Platform — IBM HR Analytics")
st.caption(
    "Project 17 · MonthlyIncome regression (Benchmark & Profile variants). "
    "Currency unit is not explicitly stated in the source dataset."
)

# KPI Row (read dynamically from dataset & model artifacts)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Employees", f"{len(full_df):,}")
k2.metric("Median MonthlyIncome", f"{full_df['MonthlyIncome'].median():,.0f}")
k3.metric(
    "Benchmark R² / MAE",
    f"{bench_m['test_r2']:.4f}",
    f"MAE {bench_m['test_mae']:,.0f}",
)
k4.metric(
    "Profile R² / MAE",
    f"{prof_m['test_r2']:.4f}",
    f"MAE {prof_m['test_mae']:,.0f}",
)

tab_overview, tab_personas, tab_insights, tab_perf, tab_predict = st.tabs(
    ["Overview", "Career Personas", "Insights", "Model Performance", "Predict"]
)

with tab_overview:
    st.subheader("MonthlyIncome by Department, JobRole, and JobLevel")
    c1, c2 = st.columns(2)
    with c1:
        fig_dept = px.box(
            full_df, x="Department", y="MonthlyIncome", color="Department",
            title="MonthlyIncome by Department",
        )
        st.plotly_chart(fig_dept, use_container_width=True)
    with c2:
        fig_lvl = px.box(
            full_df, x="JobLevel", y="MonthlyIncome", color="JobLevel",
            title="MonthlyIncome by JobLevel",
        )
        st.plotly_chart(fig_lvl, use_container_width=True)

    role_order = (
        full_df.groupby("JobRole")["MonthlyIncome"]
        .median()
        .sort_values(ascending=False)
        .index.tolist()
    )
    fig_role = px.box(
        full_df, x="JobRole", y="MonthlyIncome",
        category_orders={"JobRole": role_order},
        title="MonthlyIncome by JobRole (Ordered by Median)",
    )
    fig_role.update_layout(xaxis_tickangle=-25)
    st.plotly_chart(fig_role, use_container_width=True)

with tab_personas:
    st.subheader("K-Means Career Personas (Training Set Profiles)")
    st.dataframe(personas_df, use_container_width=True, hide_index=True)
    fig_persona = px.bar(
        personas_df,
        x="CareerPersona",
        y="Median_MonthlyIncome",
        color="CareerPersona",
        text="Employee_Count",
        title="Median MonthlyIncome by Career Persona (Label = Employee Count)",
    )
    st.plotly_chart(fig_persona, use_container_width=True)

with tab_insights:
    st.subheader("Top Association Rules Predicting {HighIncome}")
    st.caption("Apriori rules fit on training set top-tertile income, sorted by lift.")
    display_cols = ["antecedents", "consequents", "support", "confidence", "lift"]
    st.dataframe(
        rules_df[display_cols].head(20),
        use_container_width=True,
        hide_index=True,
    )
    top_rules = rules_df.head(10).copy()
    fig_rules = px.bar(
        top_rules,
        x="lift",
        y="antecedents",
        orientation="h",
        color="confidence",
        title="Top 10 HighIncome Rules by Lift",
    )
    fig_rules.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_rules, use_container_width=True)

with tab_perf:
    st.subheader("Final Model Performance Comparison")
    perf_rows = []
    for vname in ["benchmark", "profile"]:
        vb = bundle["variants"][vname]
        m = vb["metrics"]
        perf_rows.append(
            {
                "Variant": vname,
                "Model": vb["model_name"],
                "CV MAE": round(m["cv_mae"], 2),
                "Test MAE": round(m["test_mae"], 2),
                "Test RMSE": round(m["test_rmse"], 2),
                "Test MSE": round(m["test_mse"], 2),
                "Test R²": round(m["test_r2"], 4),
                "Coverage (%)": round(m["coverage_pct"], 2),
            }
        )
    st.dataframe(pd.DataFrame(perf_rows), use_container_width=True, hide_index=True)

    sel_var = st.radio("Select variant to plot:", ["benchmark", "profile"], horizontal=True)
    sub_preds = preds_df[preds_df["variant"] == sel_var]
    fig_pva = px.scatter(
        sub_preds,
        x="actual",
        y="predicted",
        opacity=0.65,
        title=f"Predicted vs Actual MonthlyIncome ({sel_var}, Test Set n={len(sub_preds)})",
        labels={"actual": "Actual MonthlyIncome", "predicted": "Predicted MonthlyIncome"},
    )
    min_v = float(min(sub_preds["actual"].min(), sub_preds["predicted"].min()))
    max_v = float(max(sub_preds["actual"].max(), sub_preds["predicted"].max()))
    fig_pva.add_shape(
        type="line", x0=min_v, y0=min_v, x1=max_v, y1=max_v,
        line=dict(color="red", dash="dash"),
    )
    st.plotly_chart(fig_pva, use_container_width=True)

with tab_predict:
    st.subheader("Estimate MonthlyIncome")
    variant = st.radio(
        "Model Variant",
        options=schema["allowed_variants"],
        index=schema["allowed_variants"].index(schema["default_variant"]),
        format_func=lambda v: "Profile (Candidate Offer — excludes JobLevel)" if v == "profile" else "Benchmark (Internal Equity — includes JobLevel)",
        horizontal=True,
    )
    v_schema = schema["variants"][variant]

    with st.form("predict_form"):
        payload = {"variant": variant}
        cols = st.columns(3)
        idx = 0
        for col, opts in v_schema["categorical"].items():
            with cols[idx % 3]:
                payload[col] = st.selectbox(col, opts)
            idx += 1
        for col, bounds in v_schema["numeric"].items():
            with cols[idx % 3]:
                lo = int(bounds["min"])
                hi = int(bounds["max"])
                default_val = min(max(lo, (lo + hi) // 3), hi)
                payload[col] = st.number_input(col, min_value=lo, max_value=hi, value=default_val, step=1)
            idx += 1
        submitted = st.form_submit_button("Predict MonthlyIncome")

    if submitted:
        res = run_prediction(payload)
        p1, p2, p3 = st.columns(3)
        p1.metric("Low (25th OOF Residual)", f"{res['low']:,}")
        p2.metric("Estimated MonthlyIncome", f"{res['estimate']:,}")
        p3.metric("High (75th OOF Residual)", f"{res['high']:,}")
        st.caption(f"Variant: `{res['variant']}` · Period: `{res['period']}` · Rounded to nearest 10")
