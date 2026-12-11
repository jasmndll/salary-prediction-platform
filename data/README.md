# Dataset: IBM HR Analytics Employee Attrition & Performance

## Source
- **Platform**: Kaggle
- **Dataset**: [IBM HR Analytics Employee Attrition & Performance](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)
- **Author / Origin**: Fictional dataset created by IBM data scientists to model employee attrition, compensation, and workplace factors.
- **Dimensions**: 1,470 rows × 35 columns (`WA_Fn-UseC_-HR-Employee-Attrition.csv`).
- **Target Variable**: `MonthlyIncome` (currency unit is not explicitly stated in the source dataset).

## How to Download & Place
1. Download `WA_Fn-UseC_-HR-Employee-Attrition.csv` from the Kaggle dataset page above (or via Kaggle CLI):
   ```bash
   kaggle datasets download -d pavansubhasht/ibm-hr-analytics-attrition-dataset -p data --unzip
   ```
2. Ensure the CSV file is placed at:
   ```text
   data/WA_Fn-UseC_-HR-Employee-Attrition.csv
   ```

> **Note**: Raw and processed CSV files inside `data/` are excluded from version control via `.gitignore` (only this `data/README.md` is tracked).
