import json
import os
import sys

import joblib
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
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
OVERVIEW_PATH = os.path.join(_ROOT_DIR, "ml", "artifacts", "overview_data.csv")
TRAIN_PATH = os.path.join(_ROOT_DIR, "data", "processed", "train.csv")
TEST_PATH = os.path.join(_ROOT_DIR, "data", "processed", "test.csv")

ACCENT = "#2dd4bf"
ACCENT_SOFT = "#0f766e"
INK = "#f1f5f9"
MUTED = "#94a3b8"
GRID = "#1e222b"
PALETTE = ["#2dd4bf", "#38bdf8", "#818cf8", "#fbbf24", "#fb7185", "#a78bfa", "#34d399", "#f97316", "#f472b6"]

ORDINAL_LABELS = {
    "Education": {
        1: "1 — Below College",
        2: "2 — College",
        3: "3 — Bachelor",
        4: "4 — Master",
        5: "5 — Doctor",
    },
    "JobLevel": {
        1: "1 — Entry",
        2: "2 — Junior / Mid",
        3: "3 — Senior",
        4: "4 — Lead / Director",
        5: "5 — Executive",
    },
    "EnvironmentSatisfaction": {1: "1 — Low", 2: "2 — Medium", 3: "3 — High", 4: "4 — Very High"},
    "JobInvolvement": {1: "1 — Low", 2: "2 — Medium", 3: "3 — High", 4: "4 — Very High"},
    "JobSatisfaction": {1: "1 — Low", 2: "2 — Medium", 3: "3 — High", 4: "4 — Very High"},
    "RelationshipSatisfaction": {1: "1 — Low", 2: "2 — Medium", 3: "3 — High", 4: "4 — Very High"},
    "WorkLifeBalance": {1: "1 — Bad", 2: "2 — Good", 3: "3 — Better", 4: "4 — Best"},
    "PerformanceRating": {3: "3 — Excellent", 4: "4 — Outstanding"},
    "StockOptionLevel": {0: "0 — None", 1: "1 — Level 1", 2: "2 — Level 2", 3: "3 — Level 3"},
}

st.set_page_config(
    page_title="Salary Predictor",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1180px;
      }
      .page-title {
        font-size: 1.85rem;
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: -0.025em;
        margin: 0;
      }
      .page-sub {
        font-size: 0.95rem;
        color: #94a3b8;
        margin: 0.25rem 0 1.5rem 0;
      }
      .kpi {
        background: #14171d;
        border: 1px solid #232730;
        border-radius: 12px;
        padding: 1rem 1.2rem;
      }
      .kpi-label {
        font-size: 0.78rem;
        font-weight: 500;
        color: #94a3b8;
      }
      .kpi-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: -0.02em;
        margin-top: 0.15rem;
      }
      .kpi-note {
        font-size: 0.76rem;
        color: #64748b;
        margin-top: 0.15rem;
      }
      .lead {
        font-size: 0.9rem;
        color: #94a3b8;
        margin-bottom: 1rem;
      }
      .estimate-box {
        background: #14171d;
        border: 1px solid #232730;
        border-left: 4px solid #2dd4bf;
        border-radius: 12px;
        padding: 1.4rem 1.6rem;
        margin-top: 1.2rem;
      }
      .estimate-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #2dd4bf;
      }
      .estimate-main {
        font-size: 2.4rem;
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: -0.03em;
        margin: 0.15rem 0;
      }
      .estimate-meta {
        font-size: 0.88rem;
        color: #cbd5e1;
      }
      .stTabs [data-baseweb="tab-list"] {
        gap: 1.2rem;
        border-bottom: 1px solid #232730;
        margin-bottom: 1.2rem;
      }
      .stTabs [data-baseweb="tab"] {
        padding: 0.55rem 0.1rem;
        font-size: 0.9rem;
        font-weight: 500;
        color: #94a3b8;
      }
      .stTabs [aria-selected="true"] {
        color: #2dd4bf !important;
        font-weight: 600 !important;
      }
      div[data-testid="stSidebar"] {
        background: #111419;
        border-right: 1px solid #232730;
      }
      hr { margin: 1.2rem 0; border-color: #232730; }
    </style>
    """,
    unsafe_allow_html=True,
)


def style_fig(fig, title: str = "", height: int = 340):
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color=INK), x=0.0, pad=dict(b=8)),
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#14171d",
        font=dict(color="#cbd5e1", size=12),
        margin=dict(l=12, r=12, t=44, b=28),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.12, x=0),
        xaxis=dict(gridcolor=GRID, linecolor="#232730", zeroline=False),
        yaxis=dict(gridcolor=GRID, linecolor="#232730", zeroline=False),
    )
    return fig


def kpi(label: str, value: str, note: str):
    st.markdown(
        f"""
        <div class="kpi">
          <div class="kpi-label">{label}</div>
          <div class="kpi-value">{value}</div>
          <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource
def load_bundle():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_schema():
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_tables():
    if os.path.exists(TRAIN_PATH) and os.path.exists(TEST_PATH):
        train_df = pd.read_csv(TRAIN_PATH)
        test_df = pd.read_csv(TEST_PATH)
        full_df = pd.concat([train_df, test_df], ignore_index=True)
    else:
        full_df = pd.read_csv(OVERVIEW_PATH)
    personas_df = pd.read_csv(PERSONAS_PATH)
    rules_df = pd.read_csv(RULES_PATH)
    preds_df = pd.read_csv(PREDICTIONS_PATH)
    return full_df, personas_df, rules_df, preds_df


bundle = load_bundle()
schema = load_schema()
full_df, personas_df, rules_df, preds_df = load_tables()

bench_m = bundle["variants"]["benchmark"]["metrics"]
prof_m = bundle["variants"]["profile"]["metrics"]

# Minimal sidebar for optional filtering
with st.sidebar:
    st.markdown("### Filters")
    st.caption("Adjust the Overview charts.")
    all_depts = sorted(full_df["Department"].unique().tolist())
    sel_depts = st.multiselect("Department", all_depts, default=all_depts)

    all_levels = sorted(full_df["JobLevel"].unique().tolist())
    sel_levels = st.multiselect("Job Level", all_levels, default=all_levels)

    all_ot = sorted(full_df["OverTime"].unique().tolist())
    sel_ot = st.multiselect("Overtime", all_ot, default=all_ot)

    st.divider()
    st.caption(
        "IBM HR Analytics dataset (fictional). "
        "Currency unit of MonthlyIncome is not stated in the source data."
    )

filtered_df = full_df[
    full_df["Department"].isin(sel_depts)
    & full_df["JobLevel"].isin(sel_levels)
    & full_df["OverTime"].isin(sel_ot)
]

# Clean, minimal page header
st.markdown('<h1 class="page-title">Employee Salary Prediction</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="page-sub">Understand what drives monthly income and estimate fair pay ranges from the IBM HR dataset.</p>',
    unsafe_allow_html=True,
)

# 4 quiet KPI tiles
k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi("Employees", f"{len(filtered_df):,}", f"of {len(full_df):,} total")
with k2:
    med_val = filtered_df["MonthlyIncome"].median() if len(filtered_df) else full_df["MonthlyIncome"].median()
    kpi("Median monthly income", f"{med_val:,.0f}", f"Range {full_df['MonthlyIncome'].min():,}–{full_df['MonthlyIncome'].max():,}")
with k3:
    kpi("Benchmark R²", f"{bench_m['test_r2']:.3f}", f"Avg error ±{bench_m['test_mae']:,.0f} (with Job Level)")
with k4:
    kpi("Offer Mode R²", f"{prof_m['test_r2']:.3f}", f"Avg error ±{prof_m['test_mae']:,.0f} (without Job Level)")

st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

tab_overview, tab_predict, tab_personas, tab_insights, tab_accuracy = st.tabs(
    ["Overview", "Estimate Salary", "Career Personas", "High-Pay Patterns", "Model Accuracy"]
)

# ------------------------------------------------------------------------------
# TAB 1 — OVERVIEW
# ------------------------------------------------------------------------------
with tab_overview:
    st.markdown(
        '<p class="lead">How monthly pay varies by role, job level, and years of experience. Open the left sidebar to filter by department or level.</p>',
        unsafe_allow_html=True,
    )
    if len(filtered_df) == 0:
        st.info("No employees match your filters. Select at least one option in the sidebar.")
    else:
        role_summary = (
            filtered_df.groupby("JobRole")["MonthlyIncome"]
            .agg(count="count", median="median")
            .sort_values("median", ascending=True)
            .reset_index()
        )
        c1, c2 = st.columns([1.15, 1])
        with c1:
            fig_role = px.bar(
                role_summary,
                x="median",
                y="JobRole",
                orientation="h",
                color="median",
                color_continuous_scale="Tealgrn",
                text="median",
                labels={"median": "Median Monthly Income", "JobRole": ""},
            )
            fig_role.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
            fig_role.update_layout(xaxis_range=[0, role_summary["median"].max() * 1.18], coloraxis_showscale=False)
            st.plotly_chart(style_fig(fig_role, "Median Pay by Role", height=360), use_container_width=True)

        with c2:
            lvl_summary = (
                filtered_df.groupby("JobLevel")["MonthlyIncome"]
                .median()
                .reset_index()
            )
            lvl_summary["JobLevel"] = lvl_summary["JobLevel"].apply(lambda x: f"Level {x}")
            fig_lvl = px.bar(
                lvl_summary,
                x="JobLevel",
                y="MonthlyIncome",
                color="JobLevel",
                text="MonthlyIncome",
                color_discrete_sequence=PALETTE,
                labels={"MonthlyIncome": "Median Income", "JobLevel": ""},
            )
            fig_lvl.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
            fig_lvl.update_layout(yaxis_range=[0, lvl_summary["MonthlyIncome"].max() * 1.2], showlegend=False)
            st.plotly_chart(style_fig(fig_lvl, "Median Pay by Job Level", height=360), use_container_width=True)

        fig_exp = px.scatter(
            filtered_df,
            x="TotalWorkingYears",
            y="MonthlyIncome",
            color=filtered_df["JobLevel"].apply(lambda x: f"Level {x}"),
            opacity=0.65,
            color_discrete_sequence=PALETTE,
            hover_data=["Department", "JobRole", "Age"],
            labels={"TotalWorkingYears": "Total Working Years", "MonthlyIncome": "Monthly Income", "color": ""},
        )
        st.plotly_chart(style_fig(fig_exp, "Experience vs. Monthly Income", height=340), use_container_width=True)

# ------------------------------------------------------------------------------
# TAB 2 — ESTIMATE SALARY
# ------------------------------------------------------------------------------
with tab_predict:
    st.markdown(
        '<p class="lead">Choose <b>Offer Mode</b> to estimate pay without knowing an internal grade, or <b>Benchmark Mode</b> to compare an existing employee at their current job level.</p>',
        unsafe_allow_html=True,
    )

    variant = st.radio(
        "Mode",
        options=schema["allowed_variants"],
        index=schema["allowed_variants"].index(schema["default_variant"]),
        format_func=lambda v: (
            "Offer Mode (excludes Job Level)" if v == "profile" else "Benchmark Mode (includes Job Level)"
        ),
        horizontal=True,
        label_visibility="collapsed",
    )
    v_schema = schema["variants"][variant]

    role_defaults = {
        "Department": "Research & Development",
        "JobRole": "Research Scientist",
        "BusinessTravel": "Travel_Rarely",
        "EducationField": "Life Sciences",
        "MaritalStatus": "Married",
        "Gender": "Male",
        "OverTime": "No",
    }
    num_defaults = {
        "Age": 35, "DistanceFromHome": 7, "NumCompaniesWorked": 2,
        "TotalWorkingYears": 10, "TrainingTimesLastYear": 3, "YearsAtCompany": 5,
        "YearsInCurrentRole": 3, "YearsSinceLastPromotion": 1, "YearsWithCurrManager": 3,
        "JobLevel": 2, "Education": 3, "EnvironmentSatisfaction": 3, "JobInvolvement": 3,
        "JobSatisfaction": 3, "RelationshipSatisfaction": 3, "WorkLifeBalance": 3,
        "PerformanceRating": 3, "StockOptionLevel": 1,
    }
    exp_cols = [
        "Age", "TotalWorkingYears", "YearsAtCompany", "YearsInCurrentRole",
        "YearsSinceLastPromotion", "YearsWithCurrManager", "NumCompaniesWorked",
        "DistanceFromHome", "TrainingTimesLastYear",
    ]

    with st.form("predict_form"):
        payload = {"variant": variant}

        left, right = st.columns(2)
        with left:
            st.markdown("**Role & Background**")
            for col, opts in v_schema["categorical"].items():
                d_opt = role_defaults.get(col, opts[0])
                payload[col] = st.selectbox(col, opts, index=opts.index(d_opt) if d_opt in opts else 0)
            if "JobLevel" in v_schema["numeric"]:
                jl_map = ORDINAL_LABELS["JobLevel"]
                payload["JobLevel"] = st.selectbox(
                    "Job Level",
                    options=list(jl_map.keys()),
                    index=1,
                    format_func=lambda k: jl_map[k],
                )

        with right:
            st.markdown("**Experience & Tenure**")
            for col in exp_cols:
                if col in v_schema["numeric"]:
                    bounds = v_schema["numeric"][col]
                    lo, hi = int(bounds["min"]), int(bounds["max"])
                    payload[col] = st.slider(col, lo, hi, min(max(lo, num_defaults.get(col, lo)), hi))

        with st.expander("Education, ratings & satisfaction (optional adjustments)", expanded=False):
            ecols = st.columns(4)
            i = 0
            for col in [
                "Education", "PerformanceRating", "StockOptionLevel",
                "EnvironmentSatisfaction", "JobInvolvement", "JobSatisfaction",
                "RelationshipSatisfaction", "WorkLifeBalance",
            ]:
                if col in v_schema["numeric"]:
                    lbl_map = ORDINAL_LABELS[col]
                    keys = list(lbl_map.keys())
                    d_val = num_defaults.get(col, keys[0])
                    with ecols[i % 4]:
                        payload[col] = st.selectbox(
                            col, keys, index=keys.index(d_val) if d_val in keys else 0,
                            format_func=lambda k, m=lbl_map: m[k],
                        )
                    i += 1

        submitted = st.form_submit_button("Calculate Estimate", type="primary")

    if submitted:
        res = run_prediction(payload)
        role_med = float(full_df.loc[full_df["JobRole"] == payload["JobRole"], "MonthlyIncome"].median())
        overall_med = float(full_df["MonthlyIncome"].median())

        st.markdown(
            f"""
            <div class="estimate-box">
              <div class="estimate-label">Estimated Monthly Income · {'Offer Mode' if res['variant'] == 'profile' else 'Benchmark Mode'}</div>
              <div class="estimate-main">{res['estimate']:,}</div>
              <div class="estimate-meta">
                Typical range: <b>{res['low']:,} – {res['high']:,}</b> per month &nbsp;·&nbsp;
                {payload['JobRole']} median: <b>{role_med:,.0f}</b> &nbsp;·&nbsp;
                Company median: <b>{overall_med:,.0f}</b>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        fig_rng = go.Figure()
        fig_rng.add_trace(
            go.Scatter(
                x=[res["low"], res["high"]], y=["", ""],
                mode="lines", line=dict(color="#0ea5e9", width=14),
                name="Estimated range", hoverinfo="skip",
            )
        )
        fig_rng.add_trace(
            go.Scatter(
                x=[res["estimate"]], y=[""],
                mode="markers", marker=dict(color="#2dd4bf", size=15, line=dict(color="#f8fafc", width=2)),
                name="Estimate",
            )
        )
        fig_rng.add_vline(x=role_med, line_dash="dash", line_color="#fbbf24", annotation_text=f"Role median ({role_med:,.0f})")
        fig_rng.add_vline(x=overall_med, line_dash="dot", line_color="#a78bfa", annotation_text=f"Overall ({overall_med:,.0f})", annotation_position="bottom")
        fig_rng.update_layout(
            yaxis=dict(showticklabels=False, showgrid=False),
            xaxis=dict(title="Monthly Income", range=[0, max(res["high"], role_med, overall_med) * 1.25]),
        )
        st.plotly_chart(style_fig(fig_rng, "", height=190), use_container_width=True)

# ------------------------------------------------------------------------------
# TAB 3 — CAREER PERSONAS
# ------------------------------------------------------------------------------
with tab_personas:
    st.markdown(
        '<p class="lead">Four employee groups discovered with K-Means clustering using only non-pay traits (age, experience, tenure, companies worked, and promotion gap).</p>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns([1, 1.1])
    with c1:
        p_sorted = personas_df.sort_values("Median_MonthlyIncome", ascending=True)
        fig_p = px.bar(
            p_sorted,
            x="Median_MonthlyIncome",
            y="CareerPersona",
            orientation="h",
            color="CareerPersona",
            text="Median_MonthlyIncome",
            color_discrete_sequence=PALETTE,
            labels={"Median_MonthlyIncome": "Median Income", "CareerPersona": ""},
        )
        fig_p.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
        fig_p.update_layout(xaxis_range=[0, p_sorted["Median_MonthlyIncome"].max() * 1.22], showlegend=False)
        st.plotly_chart(style_fig(fig_p, "Median Income by Persona", height=320), use_container_width=True)
    with c2:
        fig_b = px.scatter(
            personas_df,
            x="Mean_TotalWorkingYears",
            y="Mean_Age",
            size="Employee_Count",
            color="CareerPersona",
            text="CareerPersona",
            size_max=46,
            color_discrete_sequence=PALETTE,
            labels={"Mean_TotalWorkingYears": "Avg Total Experience (yrs)", "Mean_Age": "Avg Age"},
        )
        fig_b.update_traces(textposition="top center")
        fig_b.update_layout(showlegend=False)
        st.plotly_chart(style_fig(fig_b, "Experience vs. Age (Size = Headcount)", height=320), use_container_width=True)

    st.dataframe(
        personas_df[[
            "CareerPersona", "Employee_Count", "Mean_Age",
            "Mean_TotalWorkingYears", "Mean_YearsAtCompany",
            "Mean_NumCompaniesWorked", "Median_MonthlyIncome",
        ]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "CareerPersona": "Persona",
            "Employee_Count": st.column_config.NumberColumn("Employees", format="%d"),
            "Mean_Age": st.column_config.NumberColumn("Avg Age", format="%.1f"),
            "Mean_TotalWorkingYears": st.column_config.NumberColumn("Avg Exp (yrs)", format="%.1f"),
            "Mean_YearsAtCompany": st.column_config.NumberColumn("Avg Tenure (yrs)", format="%.1f"),
            "Mean_NumCompaniesWorked": st.column_config.NumberColumn("Avg Companies", format="%.1f"),
            "Median_MonthlyIncome": st.column_config.NumberColumn("Median Income", format="%,.0f"),
        },
    )

# ------------------------------------------------------------------------------
# TAB 4 — HIGH-PAY PATTERNS (ASSOCIATION RULES)
# ------------------------------------------------------------------------------
with tab_insights:
    st.markdown(
        '<p class="lead">Combinations of job traits most strongly linked to being in the top third of monthly income (found with Apriori association rules). A lift of 3.0 means 3× more likely than average.</p>',
        unsafe_allow_html=True,
    )
    top_rules = rules_df.head(10).copy()
    fig_r = px.bar(
        top_rules,
        x="lift",
        y="antecedents",
        orientation="h",
        color="confidence",
        color_continuous_scale="Plasma",
        text="lift",
        labels={"lift": "Lift (vs. average)", "antecedents": "", "confidence": "Confidence"},
    )
    fig_r.update_traces(texttemplate="%{text:.2f}×", textposition="outside")
    fig_r.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_range=[0, top_rules["lift"].max() * 1.18])
    st.plotly_chart(style_fig(fig_r, "Top 10 Patterns Linked to High Income", height=390), use_container_width=True)

    st.dataframe(
        rules_df[["antecedents", "support", "confidence", "lift"]].head(15),
        use_container_width=True,
        hide_index=True,
        column_config={
            "antecedents": st.column_config.TextColumn("Employee Profile Pattern", width="large"),
            "support": st.column_config.NumberColumn("Share of Staff", format="%.1%"),
            "confidence": st.column_config.NumberColumn("Prob. of High Pay", format="%.1%"),
            "lift": st.column_config.NumberColumn("Lift", format="%.2f×"),
        },
    )

# ------------------------------------------------------------------------------
# TAB 5 — MODEL ACCURACY
# ------------------------------------------------------------------------------
with tab_accuracy:
    st.markdown(
        '<p class="lead">Performance on 294 held-out employees never seen during training. Closer points to the dashed diagonal mean more accurate predictions.</p>',
        unsafe_allow_html=True,
    )
    perf_rows = []
    for vname, label in [("benchmark", "Benchmark (with Job Level)"), ("profile", "Offer Mode (without Job Level)")]:
        vb = bundle["variants"][vname]
        m = vb["metrics"]
        perf_rows.append({
            "Mode": label,
            "Model": vb["model_name"],
            "Test MAE": m["test_mae"],
            "Test RMSE": m["test_rmse"],
            "Test R²": m["test_r2"],
            "Range Coverage": m["coverage_pct"] / 100.0,
        })
    st.dataframe(
        pd.DataFrame(perf_rows),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Test MAE": st.column_config.NumberColumn("Avg Error (MAE)", format="%,.0f"),
            "Test RMSE": st.column_config.NumberColumn("RMSE", format="%,.0f"),
            "Test R²": st.column_config.NumberColumn("R²", format="%.3f"),
            "Range Coverage": st.column_config.NumberColumn("Inside Low–High Range", format="%.1%"),
        },
    )

    sel_var = st.radio(
        "Plot predictions for:",
        ["benchmark", "profile"],
        format_func=lambda v: "Benchmark (with Job Level)" if v == "benchmark" else "Offer Mode (without Job Level)",
        horizontal=True,
    )
    sub = preds_df[preds_df["variant"] == sel_var].copy()
    sub["residual"] = sub["actual"] - sub["predicted"]
    sub["in_range"] = ((sub["actual"] >= sub["low"]) & (sub["actual"] <= sub["high"])).map(
        {True: "Inside range", False: "Outside range"}
    )

    c1, c2 = st.columns(2)
    with c1:
        fig_pva = px.scatter(
            sub, x="actual", y="predicted", color="in_range", opacity=0.72,
            color_discrete_map={"Inside range": "#2dd4bf", "Outside range": "#fb7185"},
            labels={"actual": "Actual Income", "predicted": "Predicted Income", "in_range": ""},
        )
        lo_v = float(min(sub["actual"].min(), sub["predicted"].min()))
        hi_v = float(max(sub["actual"].max(), sub["predicted"].max()))
        fig_pva.add_shape(type="line", x0=lo_v, y0=lo_v, x1=hi_v, y1=hi_v, line=dict(color="#fbbf24", dash="dash"))
        st.plotly_chart(style_fig(fig_pva, "Actual vs. Predicted Income", height=330), use_container_width=True)
    with c2:
        fig_res = px.histogram(
            sub, x="residual", nbins=26, color_discrete_sequence=["#38bdf8"],
            labels={"residual": "Error (Actual − Predicted)"},
        )
        fig_res.add_vline(x=0, line_dash="dash", line_color="#fb7185")
        st.plotly_chart(style_fig(fig_res, "Prediction Error Distribution", height=330), use_container_width=True)
