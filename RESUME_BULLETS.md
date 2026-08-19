# Resume Bullets — Patient Risk Analysis & Healthcare Resource Optimization System

Pick 3-4 depending on the role. All numbers are real, from this project's
actual run — do not inflate them further.

**Full version (project section):**
- Built an end-to-end healthcare analytics system (Python, SQL, scikit-learn,
  Streamlit) on the UCI Pima Indians Diabetes dataset, covering data
  cleaning, a normalized MySQL schema with 18 analytical SQL queries
  (joins, CTEs, window functions), EDA, feature engineering, and ML.
- Trained and compared 3 classification models (Logistic Regression,
  Decision Tree, Random Forest) with stratified splitting and
  class-weight balancing; selected best model by F1-score (0.711),
  achieving 79.6% recall and 0.83 ROC-AUC on held-out test data.
- Identified and fixed a data-leakage bug in the imputation step
  (target-grouped median imputation inflating accuracy to ~88%);
  corrected to an honest, reproducible ~77% test accuracy.
- Built a 4-page interactive Streamlit dashboard for live risk-screening,
  population analytics, and department-level resource prioritization,
  backed by a transparent, documented scoring formula.
- Clearly separated real clinical data from a synthetic operational layer
  (hospital visits/departments) generated to demonstrate the SQL and
  resource-optimization components, with all synthetic data explicitly labeled.

**Short version (1-2 lines):**
- Built a healthcare risk-screening system (Python/SQL/scikit-learn/Streamlit)
  achieving 0.83 ROC-AUC across 3 compared ML models, backed by a normalized
  MySQL schema (18 queries) and a 4-page analytics dashboard.

**Skills line for a skills/tech section:**
Python, Pandas, NumPy, SQL (MySQL), Scikit-learn, Matplotlib, Seaborn,
Streamlit, Joblib, data cleaning, feature engineering, classification,
model evaluation, class-imbalance handling, data-leakage prevention.
