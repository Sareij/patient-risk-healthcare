"""
resource_analysis.py
---------------------
Phase 14-15: Resource Optimization / Department-level operational analysis.

Combines the (real) risk predictions with the (SYNTHETIC) hospital_visits
table to produce a department-level operational summary and priority
ranking. This is a prototype workflow demonstration, not a staffing plan.
"""

import pandas as pd
import joblib
import json
import os


def main():
    patients = pd.read_csv("data/processed/patients_features.csv")
    visits = pd.read_csv("data/processed/hospital_visits_SYNTHETIC.csv")
    pipeline = joblib.load("models/model.pkl")

    from src.train_model import NUMERIC_FEATURES, CATEGORICAL_FEATURES
    X = patients[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    patients["risk_probability"] = pipeline.predict_proba(X)[:, 1]

    from src.predict import categorize_risk
    patients["risk_category"] = patients["risk_probability"].apply(categorize_risk)

    merged = visits.merge(
        patients[["patient_id", "risk_category", "risk_probability"]],
        on="patient_id", how="left"
    )

    dept_summary = merged.groupby("department").agg(
        patient_count=("patient_id", "nunique"),
        total_visits=("visit_id", "count"),
        avg_length_of_stay=("length_of_stay", "mean"),
        avg_visit_frequency=("visit_id", lambda x: len(x) / merged.loc[x.index, "patient_id"].nunique()),
        readmission_rate=("readmission", "mean"),
    ).reset_index()

    high_risk_pct = (
        merged[merged["risk_category"] == "HIGH"]
        .groupby("department")["patient_id"].nunique()
        / merged.groupby("department")["patient_id"].nunique()
    ).fillna(0) * 100
    dept_summary["high_risk_pct"] = dept_summary["department"].map(high_risk_pct).round(1)

    dept_summary["avg_length_of_stay"] = dept_summary["avg_length_of_stay"].round(2)
    dept_summary["readmission_rate"] = (dept_summary["readmission_rate"] * 100).round(1)
    dept_summary["avg_visit_frequency"] = dept_summary["avg_visit_frequency"].round(2)

    # priority score = simple, transparent weighted combination
    # (documented formula, not a black box) - for demo/prioritization only
    dept_summary["priority_score"] = (
        0.5 * dept_summary["high_risk_pct"] / dept_summary["high_risk_pct"].max()
        + 0.3 * dept_summary["readmission_rate"] / dept_summary["readmission_rate"].max()
        + 0.2 * dept_summary["patient_count"] / dept_summary["patient_count"].max()
    ).round(3)
    dept_summary = dept_summary.sort_values("priority_score", ascending=False)

    os.makedirs("reports", exist_ok=True)
    dept_summary.to_csv("reports/department_resource_summary.csv", index=False)

    print("Department-level operational summary (SYNTHETIC operations data):\n")
    print(dept_summary.to_string(index=False))
    print("\nSaved -> reports/department_resource_summary.csv")

    # Also save full patient predictions
    patients[["patient_id", "risk_probability", "risk_category"]].to_csv(
        "data/processed/patient_risk_predictions.csv", index=False
    )
    print("Saved -> data/processed/patient_risk_predictions.csv")


if __name__ == "__main__":
    main()
