# Patient Risk Analysis & Healthcare Resource Optimization System

> **Educational / prototype project.** This system does **not** diagnose disease
> and does **not** replace a doctor. It is a decision-support, risk-screening
> tool that helps a (simulated) healthcare team identify higher-risk cases in
> historical data and think about how to prioritize attention and resources.

---

## 1. Problem Statement

Healthcare teams work with limited time and large amounts of patient data.
When that data is only reviewed after a problem becomes severe, chances for
earlier attention can be missed.

**This project asks:** can historical patient measurements be used to
estimate a *screening-level* risk score that helps a team decide who to
review sooner — and can those individual risk scores be rolled up into an
operational view (which departments look busiest / highest-risk) to support
resource-prioritization conversations?

**What this project is NOT trying to do:** predict with certainty whether a
specific person has a disease. It estimates statistical association between
historical measurements and a historical outcome label, in one public
dataset, at a reported ~77% test accuracy — nothing more.

| | |
|---|---|
| Who has the problem | Hospitals / clinics triaging limited clinical attention across many patients |
| Why it matters | Earlier review of higher-risk cases can support better outcomes |
| What data is available | Individual measurements (glucose, BMI, blood pressure, etc.) + historical outcome label |
| Existing difficulty | Manually reviewing every patient record for risk patterns doesn't scale |
| How this system helps | Turns raw measurements into a probability + explainable risk band + suggested next action |
| Measurable outcomes | Precision / recall / F1 / ROC-AUC on held-out test data (reported honestly below) |

---

## 2. Dataset

**Source:** [UCI Machine Learning Repository — Pima Indians Diabetes Database](https://archive.ics.uci.edu/dataset/34/diabetes)
(originally from the National Institute of Diabetes and Digestive and Kidney
Diseases). Downloaded via the well-known GitHub mirror
`jbrownlee/Datasets/pima-indians-diabetes.data.csv`.

- 768 patients, 8 clinical features + 1 binary outcome label
- Columns: `pregnancies, glucose, blood_pressure, skin_thickness, insulin, bmi, diabetes_pedigree, age, outcome`
- No personally identifiable information (already anonymized by the source)
- **`outcome`** is the historical binary label used by this dataset (1 = diabetes-positive
  in that cohort). In this project it is treated as a stand-in "higher
  historical risk" label for screening purposes — see Limitations.

### ⚠️ Synthetic operational layer (clearly separated)
The Pima dataset has **no hospital operations data** (no departments, visit
dates, or length of stay). Per the project brief, a **separate, clearly
labeled synthetic table** (`data/processed/hospital_visits_SYNTHETIC.csv`,
built by `src/generate_synthetic_operations.py`, fixed random seed = 42) was
generated **only** to demonstrate the SQL/resource-optimization layer of the
pipeline. **It is simulated data and must never be presented as real
hospital records.** Every file, script, and dashboard section that uses it
is labeled "SYNTHETIC."

---

## 3. Technologies

Python · Pandas · NumPy · SQL (MySQL schema; SQLite used locally to execute
and verify queries, since this sandbox has no MySQL server) · Matplotlib ·
Seaborn · Scikit-learn · Streamlit · Joblib

---

## 4. Project Architecture

```
patient-risk-healthcare/
├── data/
│   ├── raw/diabetes.csv                       # real, downloaded dataset
│   └── processed/                              # cleaned + engineered + synthetic ops
├── sql/
│   ├── schema.sql                              # MySQL DDL (normalized, 3NF)
│   ├── insert_data.sql                         # MySQL load script
│   └── analysis_queries.sql                    # 18 queries (joins, CTEs, window fns...)
├── src/
│   ├── data_preprocessing.py                   # Phase 3
│   ├── generate_synthetic_operations.py        # synthetic ops table (labeled)
│   ├── run_sql_analysis.py                     # builds SQLite mirror + runs all 18 queries
│   ├── eda.py                                  # Phase 5 - 15 charts + insights
│   ├── feature_engineering.py                  # Phase 7
│   ├── train_model.py                          # Phase 8-10 - train, compare, evaluate
│   ├── predict.py                               # Phase 11 - risk categorization
│   └── resource_analysis.py                    # Phase 14-15 - department rollup
├── models/
│   ├── model.pkl                               # best pipeline (preprocessing + classifier)
│   └── model_comparison.json                   # full metrics for all 3 models
├── dashboard/app.py                            # Phase 12 - 4-page Streamlit app
├── reports/                                     # generated charts, insights, SQL results
├── requirements.txt
└── README.md
```

---

## 5. Database Design (MySQL, normalized / 3NF)

`patients` → `clinical_measurements` (1:1), `medical_history` (1:1),
`hospital_visits` (1:many, **synthetic**), `risk_predictions` (model output),
`resource_recommendations` (derived action per patient). See `sql/schema.sql`
for full DDL with foreign keys.

`sql/analysis_queries.sql` contains **18 queries** demonstrating: `SELECT`,
`WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, `JOIN`, `LEFT JOIN`, `INNER JOIN`,
`CASE`, subqueries, **CTEs**, aggregate functions, and **window functions**
(`RANK() OVER`, running `SUM() OVER`).

Because this sandbox has no MySQL server, `src/run_sql_analysis.py` builds an
**identical-schema SQLite database** from the same CSVs and actually
**executes** all 18 queries so the results in `reports/sql_query_results.md`
are real, reproducible output — not invented numbers. To run the exact
MySQL versions locally: `mysql -u root -p < sql/schema.sql` then adapt
`insert_data.sql` to your local file paths (or use a Python loader with
`mysql-connector-python`).

**Real query result — Query 15 (department ranked by high-risk %, CTE + window function), run against the synthetic operations table:**

| department | high_risk_patients | total_patients | high_risk_pct | risk_rank |
|---|---|---|---|---|
| Cardiology | 137 | 315 | 43.5 | 1 |
| Emergency | 143 | 341 | 41.9 | 2 |
| Endocrinology | 158 | 410 | 38.5 | 3 |
| General Medicine | 132 | 419 | 31.5 | 4 |
| Outpatient | 61 | 208 | 29.3 | 5 |

Full results for all 18 queries: `reports/sql_query_results.md`.

---

## 6. Data Cleaning (Phase 3)

- **Zero-as-missing fix:** in this dataset, biologically-impossible zeros in
  `glucose, blood_pressure, skin_thickness, insulin, bmi` are known
  placeholders for missing values (not real zeros) → converted to `NaN`.
- **Imputation:** overall column **median** (right-skewed data → median is
  robust to outliers). **Important:** the median is computed *without*
  looking at the outcome column. Grouping the imputation by `outcome` was
  tried first and produces artificially inflated results (~88% accuracy,
  `insulin` importance = 0.72) because it leaks the target into the
  features — this bug was caught and fixed; see `src/data_preprocessing.py`
  docstring. The honest, leakage-free version reports ~77% accuracy.
- **Outlier handling:** capped (not deleted) using the 1.5×IQR rule —
  deleting rows in a 768-row dataset would throw away information.
  `blood_pressure`: 14 capped, `skin_thickness`: 87, `insulin`: 346,
  `bmi`: 8, `diabetes_pedigree`: 29, `age`: 9 (see
  `reports/data_quality_report.json` for the full before/after profile).
- **Duplicates:** 0 found.

---

## 7. EDA Highlights (Phase 5)

15 charts saved to `reports/figures/`; full QUESTION → OBSERVATION →
INTERPRETATION → ACTIONABLE INSIGHT writeups in `reports/eda_insights.md`.

Correlation with `outcome` (after the leakage fix):

| feature | correlation with outcome |
|---|---|
| glucose | 0.49 |
| bmi | 0.31 |
| insulin | 0.27 |
| age | 0.24 |
| pregnancies | 0.22 |

**Correlation ≠ causation** — the writeups are careful to say "associated
with," never "causes."

---

## 8. Feature Engineering (Phase 7)

- `age_group`, `bmi_category` — bucket nonlinear effects, and make the
  dashboard explanation readable to a non-technical reviewer.
- `risk_factor_count` — sum of 4 binary flags (high glucose, high BP,
  obesity, above-median pedigree score) → a single interpretable
  "how many red flags" number.

---

## 9-10. Machine Learning & Evaluation (real, honest results)

Stratified 80/20 split (614 train / 154 test), `class_weight="balanced"` to
handle the ~65:35 class split (no SMOTE — avoided oversampling risk on an
already-small, 768-row dataset). All preprocessing done inside an
`sklearn.Pipeline` (scaling + one-hot encoding fit only on train data — no
leakage).

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| **Logistic Regression** ✅ (selected) | 0.773 | 0.642 | **0.796** | **0.711** | 0.832 |
| Decision Tree (depth=5) | 0.747 | 0.609 | 0.778 | 0.683 | 0.776 |
| Random Forest (300 trees) | 0.773 | 0.667 | 0.704 | 0.685 | **0.834** |

**Selection:** highest F1-score → Logistic Regression. Random Forest has a
marginally higher ROC-AUC but lower recall; the write-up in the dashboard
explicitly shows this trade-off rather than hiding it.

**Why recall matters here:** missing a genuinely higher-risk patient (a
false negative) is arguably more costly in a screening context than
flagging a lower-risk patient for an unnecessary extra look (a false
positive) — but the project does **not** pick a model on recall alone;
all four metrics + the confusion matrix are shown together
(`reports/confusion_matrices.png`, `reports/roc_curves.png`).

Full metrics for every model (including full confusion matrices):
`models/model_comparison.json`.

---

## 11. Model Interpretability (Phase 10)

Top global feature importances (Logistic Regression, |coefficient|):
`glucose`, `age_group` buckets, `bmi_category` buckets, `bmi`,
`diabetes_pedigree` (`reports/feature_importance.png` /
`.csv`). Per-patient explanations in the dashboard show **which of these
factors actually apply to that specific patient** (e.g. "bmi_category =
Obese") — not just global importances, so the explanation is not
misleading. These are reported as **influential model features**, never as
medical causes.

---

## 12. Risk Categorization & Resource Prioritization (Phase 11, 13-15)

Prototype, project-defined thresholds (not clinical standards):

| Probability | Category | Suggested action (prototype workflow) |
|---|---|---|
| < 0.33 | 🟢 LOW | Standard workflow |
| 0.33 – 0.66 | 🟡 MEDIUM | Routine follow-up / monitoring |
| ≥ 0.66 | 🔴 HIGH | Priority clinical review, earlier follow-up consideration |

Department-level rollup (`src/resource_analysis.py`) combines real model
predictions with the **synthetic** operations table into a transparent
`priority_score = 0.5×(high-risk %) + 0.3×(readmission rate) + 0.2×(patient volume)`
(each normalized to the department max) — a documented formula, not a
black box, and explicitly **not** a validated staffing model.
See `reports/department_resource_summary.csv`.

---

## 13. Dashboard (Phase 12)

```bash
streamlit run dashboard/app.py
```

4 pages: **Overview** (KPIs) · **Patient Risk Analysis** (live risk-screening
form) · **Population Analytics** (risk by age/BMI, visit trends) ·
**Resource Prioritization** (department table + ranking chart).

---

## 14. Business Impact — stated honestly

This prototype demonstrates how predictive analytics *could* support
earlier identification and prioritization of higher-risk cases in a
screening workflow. It does **not** claim to have saved lives or reduced
hospital costs — there is no real deployment, so there is no such evidence.
Measurable, real KPIs from this build: 79.6% recall / 64.2% precision /
0.83 ROC-AUC on held-out test data; 18 working SQL queries; a 4-page
interactive dashboard.

---

## 15. Limitations (stated honestly)

- The clinical dataset is small (768 rows) and specific to one historical
  cohort (Pima heritage women, per the original study) — it will **not**
  generalize to a broader population without revalidation.
- `outcome` is a diabetes-diagnosis label, used here as a proxy for
  "higher historical risk," not a general hospital risk-of-deterioration
  label — a real system would need a dataset actually labeled for that use case.
  The project brief's original columns (cholesterol, smoking status, alcohol
  use, hospital-specific readmission history) are **not present** in this
  public dataset and were not fabricated to fill the gap.
- Hospital operations data (departments, visits, length of stay) is
  **entirely synthetic** — real deployment would require real operational data.
- 77% accuracy / 0.71 F1 is a reasonable prototype result, not
  clinical-grade performance.
- No real clinical validation has been performed. Thresholds and the
  priority-score formula are project-defined, not validated.

## 16. Future Improvements

- Replace the diabetes-outcome label with an actual hospital-deterioration /
  readmission label if such a dataset becomes available.
- Try SHAP for genuinely per-patient (not just filtered-global) explanations.
- Cross-validation + hyperparameter tuning (GridSearchCV) instead of fixed
  hyperparameters.
- Real MySQL deployment with a proper ETL job instead of a one-off load script.

---

## 17. How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the pipeline, in order, from the project root
python3 src/data_preprocessing.py
python3 src/generate_synthetic_operations.py
python3 -m src.feature_engineering        # (or: python3 src/feature_engineering.py)
python3 src/eda.py
python3 src/run_sql_analysis.py           # SQLite demo of sql/*.sql
python3 src/train_model.py
python3 -m src.resource_analysis

# 3. Launch the dashboard
streamlit run dashboard/app.py

# 4. (Optional) Load into a real MySQL server
mysql -u root -p < sql/schema.sql
# then adapt sql/insert_data.sql file paths and load, or write a small
# mysql-connector-python loader from the processed CSVs
```

---

## Honesty note

Every number in this README (accuracy, F1, ROC-AUC, correlation values,
department stats, dataset size) was generated by running the scripts in
this repository, not estimated or invented. Re-running the pipeline with
`random_state=42` should reproduce the same numbers.
