"""
generate_synthetic_operations.py
---------------------------------
The Pima Indians Diabetes dataset (our real clinical source) contains
ONLY risk-factor data - it has no hospital operations info (department,
visit dates, length of stay, readmission).

Section 3 of the project spec explicitly allows creating a SEPARATE
synthetic table for operational demonstration ONLY, as long as it is
clearly labeled. This script does exactly that.

*** THIS ENTIRE FILE PRODUCES SYNTHETIC / SIMULATED DATA. ***
*** IT IS NOT REAL HOSPITAL DATA AND MUST NEVER BE PRESENTED AS SUCH. ***

It exists only so the SQL layer (hospital_visits table, department
analysis, resource prioritization) has something realistic to query
against. A fixed random seed is used so results are reproducible.
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

DEPARTMENTS = ["General Medicine", "Endocrinology", "Cardiology", "Emergency", "Outpatient"]


def generate_visits(patients: pd.DataFrame) -> pd.DataFrame:
    """
    For every patient, simulate 1-5 hospital visits over a synthetic
    12-month window. Higher-risk (outcome=1) patients are given a
    modestly higher chance of more visits and longer stays, mirroring
    a plausible (but SIMULATED, not measured) real-world pattern.
    """
    rows = []
    visit_id = 1
    start_date = pd.Timestamp("2025-01-01")

    for _, p in patients.iterrows():
        risk_bump = 1 if p["outcome"] == 1 else 0
        n_visits = np.random.randint(1, 4) + np.random.binomial(2, 0.35 + 0.15 * risk_bump)
        n_visits = min(n_visits, 6)

        for _ in range(n_visits):
            day_offset = np.random.randint(0, 365)
            visit_date = start_date + pd.Timedelta(days=int(day_offset))
            dept = np.random.choice(
                DEPARTMENTS,
                p=[0.30, 0.20, 0.15, 0.20, 0.15] if risk_bump == 0
                else [0.20, 0.30, 0.20, 0.20, 0.10],
            )
            length_of_stay = max(0, int(np.random.poisson(2 + 2 * risk_bump)))
            readmission = int(np.random.rand() < (0.12 + 0.18 * risk_bump))

            rows.append({
                "visit_id": visit_id,
                "patient_id": p["patient_id"],
                "visit_date": visit_date.date().isoformat(),
                "department": dept,
                "length_of_stay": length_of_stay,
                "readmission": readmission,
            })
            visit_id += 1

    return pd.DataFrame(rows)


def main():
    patients = pd.read_csv("data/processed/patients_clean.csv")
    visits = generate_visits(patients)

    os.makedirs("data/processed", exist_ok=True)
    out_path = "data/processed/hospital_visits_SYNTHETIC.csv"
    visits.to_csv(out_path, index=False)

    print("Generated SYNTHETIC hospital visits:", visits.shape)
    print(visits.head())
    print(f"\nSaved -> {out_path}  (SYNTHETIC DATA - for SQL/operational demo only)")


if __name__ == "__main__":
    main()
