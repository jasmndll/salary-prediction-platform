# Employee Salary Prediction Platform (Project 17)

Predicts an employee's **`MonthlyIncome`** using the **IBM HR Analytics Employee Attrition & Performance** dataset. Built for a university Predictive Analytics course, the platform pairs a reproducible Python ML pipeline (regression + clustering + association rules + PCA + salary-band classification) with a Streamlit app and a React dashboard prepared for a future Spring Boot REST API.

> **v1 → v2 Migration Note**: `v1` used the Stack Overflow Developer Survey 2025 dataset and is preserved in Git history at tag **`v1-stackoverflow`**. `v2` moved to the IBM HR Analytics dataset to cover department, job-level, role, tenure, and performance attributes using strictly course-syllabus models and leak-free train-only fitting.

---

## Two Model Variants

| Variant | Includes `JobLevel`? | Business Use Case |
|---|---|---|
| **Benchmark** | Yes | **Internal equity & benchmarking**: Is an existing employee paid in line with peers at the same grade/role? |
| **Profile** | No | **Candidate offer estimation**: What monthly income range should we offer a candidate from profile attributes alone? |

---

## Dataset

- **Source**: [IBM HR Analytics Employee Attrition & Performance](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset) on Kaggle.
- **Nature**: Fictional dataset created by IBM data scientists. **The currency unit of `MonthlyIncome` is not explicitly stated** in the source dataset, so all figures are reported in original income units.
- **Size**: `1,470` rows × `35` columns (`0` missing values, `0` duplicate rows).
- **Cleaned split**: `26` columns (`25` candidate features + `MonthlyIncome`) split 80/20 (`random_state=42`): **`1,176` train** / **`294` test**.
- See [data/README.md](data/README.md) for download and placement instructions (`data/` is gitignored except `data/README.md`).

---

## Course Syllabus Coverage

| Area / Topic | Technique | Notebook |
|---|---|---|
| Problem & Data Understanding | Regression setup, distribution/skewness check, sanity-check CV | `notebooks/01_problem_and_data.ipynb` |
| Data Preprocessing | Leakage/constant/ID drops, IQR outlier audit, train/test split | `notebooks/02_preprocessing.ipynb` |
| Exploratory Data Analysis | Boxplots, correlation heatmap, scatter by `JobLevel`, anomaly audit | `notebooks/03_eda.ipynb` |
| Unsupervised — Clustering | K-Means (`k-means++`, elbow, silhouette) career personas | `notebooks/04_feature_engineering.ipynb` |
| Unsupervised — Hierarchical | Agglomerative dendrograms (`single`, `complete`, `average`, `centroid`) | `notebooks/04_feature_engineering.ipynb` |
| Association Rule Mining | Apriori (`mlxtend`) rules predicting top-tertile `{HighIncome}` | `notebooks/04_feature_engineering.ipynb` |
| Dimensionality Reduction | PCA on correlated `Age`/`Years*` features (explained variance + 2D plot) | `notebooks/04_feature_engineering.ipynb` |
| Regression Models | Dummy, Simple Linear, Multiple Linear (OLS), Polynomial (deg 2), KNN, Decision Tree, SVR (RBF), MLP | `notebooks/05_models.ipynb` |
| Ensemble Learning | Bagging (Trees), Random Forest, Gradient Boosting, AdaBoost | `notebooks/05_models.ipynb` |
| Tuning & Bias–Variance | `GridSearchCV`, validation curve, learning curves, OOF residual intervals | `notebooks/06_tuning_evaluation.ipynb` |
| Explainability & Error Analysis | Permutation importance, tree `feature_importances_`, dept/level/decile error | `notebooks/07_explainability.ipynb` |
| Classification Extension | Logistic Regression, Gaussian NB, KNN, Decision Tree, SVC (`prob=True`), MLP | `notebooks/08_salary_band_classification.ipynb` |

---

## Pipeline Summary

1. **Preprocessing (`02_preprocessing.ipynb`)**: Dropped 9 columns (`EmployeeCount`, `Over18`, `StandardHours`, `EmployeeNumber`, `DailyRate`, `HourlyRate`, `MonthlyRate`, `PercentSalaryHike`, `Attrition`); retained all 114 IQR upper-tail earners (`JobLevel` 4–5); saved `data/processed/train.csv` and `test.csv` (verified index match with `01_problem_and_data.ipynb`).
2. **Feature Engineering (`04_feature_engineering.ipynb` & `ml/features.py`)**:
   - Engineered ratios: `YearsPerCompany`, `TenureRatio`, `PromotionGap`.
   - K-Means `CareerPersona` (`k = 4`, non-pay features only).
   - Hierarchical `RoleGroup` (`k = 3`, all four linkages produced identical groups: `Entry_Operational`, `Mid_Specialist`, `Senior_Leadership`), fit strictly on training data inside sklearn pipelines.
   - Apriori association rules (`min_support = 0.05`, `35` `{HighIncome}` rules exported to `ml/artifacts/association_rules.csv`).
   - PCA on 6 correlated `Age`/`Years*` features (`4` components capture `92.73%` variance).
   - **Ablation Winner**: `+Clusters` (`Baseline + ratios + CareerPersona + RoleGroup`) achieved the lowest 5-fold CV MAE on both variants (Benchmark: `757.28 ± 33.89`, Profile: `1,140.69 ± 32.10`).
3. **Modeling & Evaluation (`05_models.ipynb` & `06_tuning_evaluation.ipynb`)**:
   - Target: `np.log(MonthlyIncome)`, evaluated in original income units after `np.exp`.
   - Validation: `KFold(n_splits=5, shuffle=True, random_state=42)` on `train.csv` only.
   - Uncertainty intervals: 25th and 75th percentiles of out-of-fold CV log-residuals (`exp(pred_log + q25)` to `exp(pred_log + q75)`).
4. **Deployment Package (`ml/`)**:
   - `ml/train.py` reproduces both winning pipelines and exports `ml/artifacts/salary_model.joblib` and `ml/schema.json`.
   - `ml/predict.py` validates payloads against `ml/schema.json`, selects `"benchmark"` or `"profile"` (default `"profile"`), and outputs `{"variant", "estimate", "low", "high", "period": "month"}` rounded to the nearest `10`.

---

## Results (Verified Executed Runs)

### 1. 5-Fold CV Regression Comparison (`notebooks/05_models.ipynb`, Income Units)

| Model | Benchmark CV MAE | Benchmark CV R² | Profile CV MAE | Profile CV R² |
|---|---|---|---|---|
| **Random Forest** | **757.28 ± 33.89** | 0.9506 ± 0.0122 | **1,140.69 ± 32.10** | **0.8942 ± 0.0123** |
| Bagging (Trees) | 759.28 ± 33.28 | 0.9504 ± 0.0123 | 1,144.82 ± 34.13 | 0.8939 ± 0.0124 |
| Gradient Boosting | 772.92 ± 29.94 | **0.9509 ± 0.0103** | 1,161.30 ± 49.45 | 0.8887 ± 0.0118 |
| AdaBoost | 982.82 ± 41.56 | 0.9240 ± 0.0171 | 1,220.60 ± 77.24 | 0.8845 ± 0.0120 |
| Decision Tree | 984.54 ± 70.21 | 0.9147 ± 0.0206 | 1,557.35 ± 104.57 | 0.7963 ± 0.0233 |
| Polynomial (deg 2 exp) | 1,054.35 ± 30.88 | 0.9015 ± 0.0122 | 1,273.24 ± 44.18 | 0.8665 ± 0.0100 |
| Multiple Linear (OLS) | 1,068.18 ± 33.30 | 0.8990 ± 0.0098 | 1,329.04 ± 53.00 | 0.8490 ± 0.0091 |
| SVR (RBF) | 1,176.03 ± 71.48 | 0.8732 ± 0.0205 | 1,513.23 ± 79.11 | 0.7960 ± 0.0213 |
| KNN (k=5) | 1,484.76 ± 130.79 | 0.7914 ± 0.0486 | 1,938.72 ± 170.23 | 0.6085 ± 0.0692 |
| MLPRegressor | 1,870.57 ± 107.80 | 0.5080 ± 0.0420 | 2,159.86 ± 159.21 | 0.3846 ± 0.0979 |
| Simple Linear (`TotalWorkingYears`) | 2,295.43 ± 187.28 | 0.4866 ± 0.0831 | 2,295.43 ± 187.28 | 0.4866 ± 0.0831 |
| Median Baseline | 3,347.82 ± 226.17 | -0.1278 ± 0.0453 | 3,347.82 ± 226.17 | -0.1278 ± 0.0453 |

### 2. Final Tuned Model Test Metrics (`notebooks/06_tuning_evaluation.ipynb`, `n = 294`)

| Variant | Model | Best Params | CV MAE | Test MAE | Test MSE | Test RMSE | Test R² | Log Resid `q25` / `q75` | Coverage |
|---|---|---|---|---|---|---|---|---|---|
| **benchmark** | `RandomForestRegressor` | `max_depth=12, min_samples_leaf=4, n_estimators=200` | 748.99 | **813.70** | 1,206,408.04 | **1,098.37** | **0.9448** | `-0.1259` / `+0.1133` | **52.04%** |
| **profile** | `RandomForestRegressor` | `max_depth=20, min_samples_leaf=4, n_estimators=200` | 1,125.54 | **1,289.06** | 2,835,320.65 | **1,683.84** | **0.8703** | `-0.1769` / `+0.1609` | **45.58%** |

### 3. Salary Band Classification (`notebooks/08_salary_band_classification.ipynb`, Profile Features, Tertiles `q33=3,407.67`, `q67=6,408.00`)

| Model | CV Accuracy | Test Accuracy | Precision (Macro) | Recall (Macro) | F1 (Macro) | ROC-AUC (OvR) | Log Loss |
|---|---|---|---|---|---|---|---|
| **SVC (RBF, prob=True)** | 0.6794 ± 0.0336 | **0.6667** | **0.6671** | **0.6860** | **0.6713** | 0.8367 | 0.7147 |
| **MLPClassifier** | 0.6454 ± 0.0730 | **0.6667** | 0.6597 | 0.6819 | 0.6675 | 0.8568 | 0.6703 |
| DecisionTreeClassifier | 0.6514 ± 0.0112 | 0.6497 | 0.6452 | 0.6710 | 0.6549 | 0.7444 | 12.6275 |
| LogisticRegression | **0.7134 ± 0.0283** | 0.6463 | 0.6460 | 0.6842 | 0.6526 | **0.8615** | **0.6261** |
| GaussianNB | 0.6862 ± 0.0417 | 0.5748 | 0.6515 | 0.6412 | 0.5822 | 0.8202 | 9.5195 |
| KNeighborsClassifier | 0.5603 ± 0.0382 | 0.5238 | 0.5283 | 0.5574 | 0.5228 | 0.7365 | 3.1752 |

---

## Explainability Findings (`notebooks/07_explainability.ipynb`)

- **Benchmark** permutation importance is dominated by **`JobLevel` (`0.4717`)**, followed by `JobRole` (`0.0440`) and `TotalWorkingYears` (`0.0237`). Tree importance puts `num__JobLevel` at **`0.8929`**.
- **Profile** shifts importance to **`JobRole` (`0.3305`)** and **`TotalWorkingYears` (`0.1124`)**. Tree importance spreads across `RoleGroup` categories (`Entry_Operational`: `0.6249`, `Mid_Specialist`: `0.0903`, `Senior_Leadership`: `0.0804`) and `TotalWorkingYears` (`0.0983`).
- **Department MdAPE**: Benchmark achieves `10.62%` (Sales), `13.08%` (R&D), `14.42%` (HR); Profile achieves `16.21%` (Sales), `17.63%` (HR), `20.42%` (R&D).
- **Extremes**: Bottom decile (`<= 2,526`) is over-predicted by both variants (mean residual `-526.67` Benchmark, `-643.45` Profile). Top decile (`>= 14,521`) is nearly unbiased on Benchmark (`+14.40`) but under-predicted on Profile (`+739.73`).

---

## Limitations

- **Fictional dataset**: Generated synthetically by IBM data scientists; patterns may not generalize directly to real-world labor markets.
- **No currency unit or location field**: `MonthlyIncome` has no stated currency and there is no city/country/cost-of-living feature.
- **`JobLevel` dominance**: In the Benchmark model, `JobLevel` accounts for `89.29%` of tree importance and `0.4717` permutation drop, motivating the separate Profile variant for offer estimation.
- **`PerformanceRating` restriction**: Only values `3` (`1,244` rows) and `4` (`226` rows) exist, limiting performance-based differentiation.
- **`NumCompaniesWorked == 0` encoding quirk**: All `197` rows with `NumCompaniesWorked == 0` satisfy `TotalWorkingYears == YearsAtCompany + 1` (`100%`), whereas `90.98%` (`474 / 521`) of rows with `1` satisfy `TotalWorkingYears == YearsAtCompany`. The raw column is kept **as-is** (not silently modified) and affects `YearsPerCompany` interpretation.
- **Small dataset size**: `1,470` total employees (`294` test rows) yields relatively wide fold-to-fold variance for subgroups like HR (`13` test rows).
- **Leakage improvement over v1**: Unlike `v1` (which grouped rare categories before the train/test split), `v2` fits all target-derived (`RoleGroup`), clustering (`CareerPersona`), and scaling/PCA transformers strictly on the training split inside sklearn pipelines.

---

## Repository Layout

```text
data/                    IBM HR CSV (gitignored), processed/ splits (gitignored), data/README.md
notebooks/               01_problem_and_data.ipynb through 08_salary_band_classification.ipynb
ml/                      features.py, train.py, predict.py, test_predict.py, schema.json, export_dashboard_data.py
ml/artifacts/            salary_model.joblib, association_rules.csv, career_personas.csv
outputs/                 predictions.csv (test-set predictions and residual ranges for both variants)
dashboard/               app.py (Streamlit interactive analytics & prediction tool)
frontend/                React 19 + Vite + Tailwind + Recharts web UI (reads dashboard.json)
backend/                 Planned Spring Boot REST API (not implemented yet)
```

---

## How to Run

**1. Setup Python environment**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r ml\requirements.txt
```

**2. Place dataset** at `data/WA_Fn-UseC_-HR-Employee-Attrition.csv` (see [data/README.md](data/README.md)).

**3. Run notebooks** `01` → `08` in order inside `notebooks/`.

**4. Train, export artifacts & run tests**
```powershell
python ml\train.py
python ml\export_dashboard_data.py
pytest ml\ -v
```

**5. Launch Streamlit dashboard**
```powershell
streamlit run dashboard\app.py
```

**6. Launch React frontend**
```powershell
cd frontend
npm install
npm run dev
```

---

## Planned Backend Architecture (Spring Boot)

```text
React Frontend / Client
        |
Spring Boot REST API  --->  PostgreSQL (users, prediction history)
        |
   Python ML Service (wrapping ml/predict.py)
```

Planned endpoints:
- `GET /api/options` — serves allowed categorical values and numeric bounds from `ml/schema.json`.
- `POST /api/predictions` — accepts the IBM HR JSON payload + `"variant": "profile"|"benchmark"` and returns `{"variant", "estimate", "low", "high", "period": "month"}`.

---

## Tech Stack

- **ML & Data**: Python 3.13, pandas, NumPy, scikit-learn, SciPy, mlxtend, joblib, matplotlib, seaborn, pytest
- **Python Dashboard**: Streamlit, Plotly
- **Frontend**: React 19, Vite 8, Tailwind CSS, Recharts, lucide-react
- **Planned Backend**: Java 21, Spring Boot, PostgreSQL

## License

Code: MIT (see `LICENSE`). Dataset: IBM HR Analytics Employee Attrition & Performance (fictional dataset distributed via Kaggle).
