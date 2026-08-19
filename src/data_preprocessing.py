"""
data_preprocessing.py
----------------------
Phase 3: Data Cleaning

Loads the raw Pima Indians Diabetes dataset, validates it, fixes known
data-quality issues (biologically impossible zero values used as a
placeholder for missing data in this dataset), and writes a cleaned
version to data/processed/ along with a data-quality report.

Dataset source:
    UCI Machine Learning Repository - Pima Indians Diabetes Database
    National Institute of Diabetes and Digestive and Kidney Diseases
    Mirror used: https://raw.githubusercontent.com/jbrownlee/Datasets/master/pima-indians-diabetes.data.csv

IMPORTANT (honesty rule): This dataset is a disease-risk dataset only.
It does NOT contain hospital operational data (departments, visits,
length of stay). That operational layer is generated separately as a
clearly-labeled SYNTHETIC table in src/generate_synthetic_operations.py
purely to demonstrate the SQL/resource-optimization layer of this
project. It must never be presented as real hospital data.
"""

import pandas as pd
import numpy as np
import json
import os

RAW_PATH = "data/raw/diabetes.csv"
PROCESSED_PATH = "data/processed/patients_clean.csv"
REPORT_PATH = "reports/data_quality_report.json"

COLUMN_NAMES = [
    "pregnancies",
    "glucose",
    "blood_pressure",
    "skin_thickness",
    "insulin",
    "bmi",
    "diabetes_pedigree",
    "age",
    "outcome",  # 1 = diabetes-positive in this historical cohort, 0 = negative
]

# For these physiological columns, a value of 0 is not physiologically
# possible and was used in the original dataset as a missing-value
# placeholder. We treat 0 as NaN for these columns only.
ZERO_AS_MISSING_COLS = ["glucose", "blood_pressure", "skin_thickness", "insulin", "bmi"]


def load_raw_data(path: str = RAW_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, header=None, names=COLUMN_NAMES)
    return df


def profile_data(df: pd.DataFrame) -> dict:
    """Build a data-quality report BEFORE cleaning."""
    profile = {
        "n_rows": int(df.shape[0]),
        "n_columns": int(df.shape[1]),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_values_per_column": df.isnull().sum().to_dict(),
        "zero_values_in_physio_columns": {
            col: int((df[col] == 0).sum()) for col in ZERO_AS_MISSING_COLS
        },
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "numerical_ranges": {
            col: {"min": float(df[col].min()), "max": float(df[col].max())}
            for col in df.columns
        },
        "target_distribution": df["outcome"].value_counts().to_dict(),
    }
    return profile


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleaning steps (each justified, nothing silently dropped):

    1. Replace biologically-impossible 0 values in glucose, blood_pressure,
       skin_thickness, insulin, bmi with NaN (they are missing, not zero).
    2. Impute missing values using the overall MEDIAN of each column.
       Median is used (not mean) because these columns are right-skewed
       and median is robust to outliers. IMPORTANT: the median is
       computed WITHOUT looking at the outcome/target column - imputing
       separately per target class would leak target information into
       the features (data leakage) and artificially inflate model
       performance. This is a common mistake and is deliberately avoided
       here (see README "Data Leakage" note).
    3. Drop exact duplicate rows (if any).
    4. Cap extreme outliers (beyond 1.5*IQR) instead of deleting them,
       since deleting rows in a small (768-row) medical dataset throws
       away information. We cap rather than delete.
    5. Add a synthetic patient_id primary key (the source dataset has none).
    """
    df = df.copy()

    # Step 1: zero -> NaN for physiologically-impossible zero columns
    for col in ZERO_AS_MISSING_COLS:
        df[col] = df[col].replace(0, np.nan)

    # Step 2: overall median imputation (NOT grouped by outcome - see
    # docstring above on why grouping by target would be data leakage)
    for col in ZERO_AS_MISSING_COLS:
        df[col] = df[col].fillna(df[col].median())

    # Step 3: drop exact duplicates
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    duplicates_removed = before - len(df)

    # Step 4: cap outliers using IQR method (winsorization), per column
    capped_counts = {}
    for col in ["glucose", "blood_pressure", "skin_thickness", "insulin", "bmi",
                "diabetes_pedigree", "age"]:
        q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        n_capped = int(((df[col] < lower) | (df[col] > upper)).sum())
        capped_counts[col] = n_capped
        df[col] = df[col].clip(lower=lower, upper=upper)

    # Step 5: synthetic patient_id (safe to include: not real PII, just a row key)
    df.insert(0, "patient_id", [f"P{100000+i}" for i in range(len(df))])

    # Cast integer-like columns
    df["pregnancies"] = df["pregnancies"].astype(int)
    df["age"] = df["age"].round(0).astype(int)
    df["outcome"] = df["outcome"].astype(int)

    df.attrs["duplicates_removed"] = duplicates_removed
    df.attrs["capped_counts"] = capped_counts
    return df


def main():
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    raw = load_raw_data()
    before_profile = profile_data(raw)

    cleaned = clean_data(raw)
    after_profile = profile_data(cleaned.drop(columns=["patient_id"]))

    report = {
        "before_cleaning": before_profile,
        "duplicates_removed": cleaned.attrs.get("duplicates_removed", 0),
        "outliers_capped_per_column": cleaned.attrs.get("capped_counts", {}),
        "after_cleaning": after_profile,
    }

    cleaned.to_csv(PROCESSED_PATH, index=False)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("Raw shape:", raw.shape)
    print("Cleaned shape:", cleaned.shape)
    print("Duplicates removed:", report["duplicates_removed"])
    print("Outliers capped per column:", report["outliers_capped_per_column"])
    print("Target distribution (0=low historical risk, 1=high historical risk):")
    print(cleaned["outcome"].value_counts())
    print(f"\nSaved cleaned data -> {PROCESSED_PATH}")
    print(f"Saved data quality report -> {REPORT_PATH}")


if __name__ == "__main__":
    main()
