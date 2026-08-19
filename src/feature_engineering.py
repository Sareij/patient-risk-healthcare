"""
feature_engineering.py
-----------------------
Phase 7: Feature Engineering.

Adds a small number of JUSTIFIED engineered features on top of the
cleaned data. Nothing is added "just because" - each one is used
somewhere downstream (model input or dashboard explanation).
"""

import pandas as pd
import os


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # age_group: nonlinear age effects are common in health risk; binning
    # lets simpler models (Logistic Regression) capture that nonlinearity.
    df["age_group"] = pd.cut(df["age"], bins=[0, 29, 44, 59, 100],
                              labels=["<30", "30-44", "45-59", "60+"])

    # bmi_category: standard WHO-style bucket, directly interpretable to
    # a clinician reading the dashboard (more intuitive than raw BMI).
    df["bmi_category"] = pd.cut(df["bmi"], bins=[0, 18.5, 25, 30, 100],
                                 labels=["Underweight", "Normal", "Overweight", "Obese"])

    # risk_factor_count: a simple additive count of individually elevated
    # markers. This gives the model (and a human) a single interpretable
    # "how many red flags does this patient have" number, on top of the
    # individual raw values.
    df["high_glucose_flag"] = (df["glucose"] >= 140).astype(int)
    df["high_bp_flag"] = (df["blood_pressure"] >= 90).astype(int)
    df["obese_flag"] = (df["bmi"] >= 30).astype(int)
    df["high_pedigree_flag"] = (df["diabetes_pedigree"] >= df["diabetes_pedigree"].median()).astype(int)
    df["risk_factor_count"] = (
        df["high_glucose_flag"] + df["high_bp_flag"] + df["obese_flag"] + df["high_pedigree_flag"]
    )

    return df


def main():
    df = pd.read_csv("data/processed/patients_clean.csv")
    engineered = engineer_features(df)
    os.makedirs("data/processed", exist_ok=True)
    out_path = "data/processed/patients_features.csv"
    engineered.to_csv(out_path, index=False)
    print("Engineered features added:", ["age_group", "bmi_category", "high_glucose_flag",
          "high_bp_flag", "obese_flag", "high_pedigree_flag", "risk_factor_count"])
    print(engineered[["patient_id", "risk_factor_count", "bmi_category", "age_group"]].head())
    print(f"\nSaved -> {out_path}")


if __name__ == "__main__":
    main()
