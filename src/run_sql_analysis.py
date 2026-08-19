"""
run_sql_analysis.py
--------------------
Builds a local SQLite database (same normalized schema as sql/schema.sql,
translated to SQLite syntax) from the cleaned + synthetic CSVs, and
actually EXECUTES the 18 queries in sql/analysis_queries.sql so their
output is real and reproducible -- not fabricated.

SQLite is used here only because this sandbox has no MySQL server
available. The schema and query logic are identical; sql/schema.sql and
sql/insert_data.sql remain the MySQL-ready versions for local/production
use (see README "How to run" section).
"""

import sqlite3
import pandas as pd
import os

DB_PATH = "data/processed/patient_risk.db"
RESULTS_PATH = "reports/sql_query_results.md"


def build_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)

    patients = pd.read_csv("data/processed/patients_clean.csv")
    visits = pd.read_csv("data/processed/hospital_visits_SYNTHETIC.csv")

    def bmi_cat(b):
        if b < 18.5:
            return "Underweight"
        elif b < 25:
            return "Normal"
        elif b < 30:
            return "Overweight"
        return "Obese"

    patients_tbl = patients[["patient_id", "age", "pregnancies", "bmi"]].copy()
    patients_tbl["bmi_category"] = patients_tbl["bmi"].apply(bmi_cat)
    patients_tbl.to_sql("patients", conn, index=False, if_exists="replace")

    cm = patients[["patient_id", "glucose", "blood_pressure", "skin_thickness",
                    "insulin", "diabetes_pedigree"]].copy()
    cm.to_sql("clinical_measurements", conn, index=False, if_exists="replace")

    mh = patients[["patient_id", "outcome"]].copy()
    mh.to_sql("medical_history", conn, index=False, if_exists="replace")

    visits.to_sql("hospital_visits", conn, index=False, if_exists="replace")

    conn.commit()
    return conn


QUERIES = {
    "1. Average age by outcome": """
        SELECT mh.outcome, ROUND(AVG(p.age), 1) AS avg_age
        FROM patients p JOIN medical_history mh ON p.patient_id = mh.patient_id
        GROUP BY mh.outcome
    """,
    "2. Average BMI by outcome": """
        SELECT mh.outcome, ROUND(AVG(p.bmi), 1) AS avg_bmi
        FROM patients p JOIN medical_history mh ON p.patient_id = mh.patient_id
        GROUP BY mh.outcome ORDER BY avg_bmi DESC
    """,
    "3. Patients with >=3 hospital visits": """
        SELECT patient_id, COUNT(*) AS visit_count
        FROM hospital_visits GROUP BY patient_id
        HAVING COUNT(*) >= 3 ORDER BY visit_count DESC LIMIT 10
    """,
    "4. Risk-factor prevalence among positive-outcome patients": """
        SELECT
          SUM(CASE WHEN cm.glucose >= 140 THEN 1 ELSE 0 END) AS high_glucose_cnt,
          SUM(CASE WHEN cm.blood_pressure >= 90 THEN 1 ELSE 0 END) AS high_bp_cnt,
          SUM(CASE WHEN p.bmi >= 30 THEN 1 ELSE 0 END) AS obese_cnt,
          COUNT(*) AS total_positive
        FROM patients p
        JOIN clinical_measurements cm ON p.patient_id = cm.patient_id
        JOIN medical_history mh ON p.patient_id = mh.patient_id
        WHERE mh.outcome = 1
    """,
    "5. Department-wise distinct patient count": """
        SELECT department, COUNT(DISTINCT patient_id) AS patient_count
        FROM hospital_visits GROUP BY department ORDER BY patient_count DESC
    """,
    "6. Average length of stay by department": """
        SELECT department, ROUND(AVG(length_of_stay), 2) AS avg_los
        FROM hospital_visits GROUP BY department ORDER BY avg_los DESC
    """,
    "7. Readmission rate by department (%)": """
        SELECT department, ROUND(100.0 * SUM(readmission) / COUNT(*), 1) AS readmission_rate_pct
        FROM hospital_visits GROUP BY department ORDER BY readmission_rate_pct DESC
    """,
    "8. Total high-risk patients (outcome=1)": """
        SELECT COUNT(*) AS high_risk_patients FROM medical_history WHERE outcome = 1
    """,
    "9. Risk distribution by age group": """
        SELECT
          CASE WHEN p.age < 30 THEN '<30'
               WHEN p.age < 45 THEN '30-44'
               WHEN p.age < 60 THEN '45-59'
               ELSE '60+' END AS age_group,
          mh.outcome, COUNT(*) AS n
        FROM patients p JOIN medical_history mh ON p.patient_id = mh.patient_id
        GROUP BY age_group, mh.outcome ORDER BY age_group, mh.outcome
    """,
    "10. Patients with multiple elevated risk factors": """
        SELECT COUNT(*) AS patients_with_3_risk_factors
        FROM patients p JOIN clinical_measurements cm ON p.patient_id = cm.patient_id
        WHERE p.bmi >= 30 AND cm.glucose >= 140 AND cm.blood_pressure >= 90
    """,
    "11. Average glucose by outcome": """
        SELECT mh.outcome, ROUND(AVG(cm.glucose), 1) AS avg_glucose
        FROM clinical_measurements cm JOIN medical_history mh ON cm.patient_id = mh.patient_id
        GROUP BY mh.outcome
    """,
    "12. Average insulin by outcome": """
        SELECT mh.outcome, ROUND(AVG(cm.insulin), 1) AS avg_insulin
        FROM clinical_measurements cm JOIN medical_history mh ON cm.patient_id = mh.patient_id
        GROUP BY mh.outcome
    """,
    "13. Monthly visit volume": """
        SELECT strftime('%Y-%m', visit_date) AS month, COUNT(*) AS visit_volume
        FROM hospital_visits GROUP BY month ORDER BY month
    """,
    "14. High-risk patients by department": """
        SELECT hv.department, COUNT(DISTINCT hv.patient_id) AS high_risk_patients
        FROM hospital_visits hv
        INNER JOIN medical_history mh ON hv.patient_id = mh.patient_id
        WHERE mh.outcome = 1
        GROUP BY hv.department ORDER BY high_risk_patients DESC
    """,
    "15. Department rank by high-risk % (CTE + window function)": """
        WITH dept_totals AS (
            SELECT department, COUNT(DISTINCT patient_id) AS total_patients
            FROM hospital_visits GROUP BY department
        ),
        dept_high_risk AS (
            SELECT hv.department, COUNT(DISTINCT hv.patient_id) AS high_risk_patients
            FROM hospital_visits hv JOIN medical_history mh ON hv.patient_id = mh.patient_id
            WHERE mh.outcome = 1 GROUP BY hv.department
        )
        SELECT dt.department, dhr.high_risk_patients, dt.total_patients,
               ROUND(100.0 * dhr.high_risk_patients / dt.total_patients, 1) AS high_risk_pct,
               RANK() OVER (ORDER BY 100.0 * dhr.high_risk_patients / dt.total_patients DESC) AS risk_rank
        FROM dept_totals dt JOIN dept_high_risk dhr ON dt.department = dhr.department
        ORDER BY risk_rank
    """,
    "16. Patients with above-average glucose (subquery)": """
        SELECT patient_id, glucose FROM clinical_measurements
        WHERE glucose > (SELECT AVG(glucose) FROM clinical_measurements)
        ORDER BY glucose DESC LIMIT 10
    """,
    "17. LEFT JOIN - visit count per patient (lowest first)": """
        SELECT p.patient_id, COUNT(hv.visit_id) AS visit_count
        FROM patients p LEFT JOIN hospital_visits hv ON p.patient_id = hv.patient_id
        GROUP BY p.patient_id ORDER BY visit_count ASC LIMIT 10
    """,
    "18. Cumulative high-risk flags over time (window function)": """
        SELECT hv.visit_date, hv.patient_id,
               SUM(CASE WHEN mh.outcome = 1 THEN 1 ELSE 0 END)
                   OVER (ORDER BY hv.visit_date) AS cumulative_high_risk_flagged
        FROM hospital_visits hv JOIN medical_history mh ON hv.patient_id = mh.patient_id
        ORDER BY hv.visit_date LIMIT 15
    """,
}


def main():
    os.makedirs("reports", exist_ok=True)
    conn = build_database()

    lines = ["# SQL Analysis - Query Results (executed against SQLite mirror of MySQL schema)\n"]
    for title, sql in QUERIES.items():
        df = pd.read_sql_query(sql, conn)
        lines.append(f"## {title}\n")
        lines.append(df.to_markdown(index=False))
        lines.append("\n")
        print(f"\n=== {title} ===")
        print(df.to_string(index=False))

    with open(RESULTS_PATH, "w") as f:
        f.write("\n".join(lines))

    conn.close()
    print(f"\nSaved full results -> {RESULTS_PATH}")
    print(f"SQLite DB saved -> {DB_PATH}")


if __name__ == "__main__":
    main()
