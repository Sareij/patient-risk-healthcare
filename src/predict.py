"""
predict.py
----------
Phase 11: Risk Categorization + Resource Prioritization logic.

Loads the trained pipeline and exposes a single function,
predict_patient(), that a dashboard or batch script can call.

RISK THRESHOLDS BELOW ARE PROJECT-DEFINED PROTOTYPE THRESHOLDS.
They are NOT clinical standards and have not been validated against
real patient outcomes. A real deployment would require validation
with a clinical team before any threshold is used operationally.
"""

import joblib
import pandas as pd
import numpy as np

MODEL_PATH = "models/model.pkl"

# Prototype thresholds (project-defined, not clinical)
LOW_THRESHOLD = 0.33
HIGH_THRESHOLD = 0.66

RESOURCE_ACTIONS = {
    "HIGH": "Priority clinical review; consider earlier follow-up; allocate resource priority.",
    "MEDIUM": "Routine follow-up; schedule monitoring check-in.",
    "LOW": "Standard workflow; no additional action required.",
}


def categorize_risk(probability: float) -> str:
    if probability < LOW_THRESHOLD:
        return "LOW"
    elif probability < HIGH_THRESHOLD:
        return "MEDIUM"
    return "HIGH"


def top_contributing_factors(pipeline, patient_row: pd.DataFrame, top_n: int = 4):
    """
    Returns a short, human-readable list of which model features were
    most influential in general (global feature_importances_), annotated
    with this patient's own values so the explanation is patient-specific
    in *presentation* even though importance itself is global (a
    documented, honest simplification - not per-patient SHAP).
    """
    classifier = pipeline.named_steps["classifier"]
    preprocessor = pipeline.named_steps["preprocessor"]
    cat_encoder = preprocessor.named_transformers_["cat"]

    from src.train_model import NUMERIC_FEATURES, CATEGORICAL_FEATURES
    cat_names = list(cat_encoder.get_feature_names_out(CATEGORICAL_FEATURES))
    all_names = NUMERIC_FEATURES + cat_names

    if hasattr(classifier, "feature_importances_"):
        importances = classifier.feature_importances_
    else:
        importances = np.abs(classifier.coef_[0])

    # Rank ALL features by global importance, but only surface ones that
    # actually apply to / describe this specific patient - showing an
    # important-but-inapplicable dummy (e.g. "age_group_60+" for a
    # 46-year-old) would be misleading, not explanatory.
    ranked = np.argsort(importances)[::-1]
    factors = []
    for idx in ranked:
        fname = all_names[idx]
        if fname in NUMERIC_FEATURES:
            factors.append(f"{fname} (patient value: {patient_row[fname].values[0]})")
        else:
            # one-hot dummy like "age_group_45-59" or "bmi_category_Obese"
            base_col, _, level = fname.partition("_")
            # handle multi-word base cols like bmi_category -> split differently
            for cat_col in CATEGORICAL_FEATURES:
                if fname.startswith(cat_col + "_"):
                    level = fname[len(cat_col) + 1:]
                    actual_value = str(patient_row[cat_col].values[0])
                    if actual_value == level:  # only show if it applies to THIS patient
                        factors.append(f"{cat_col} = {level}")
                    break
        if len(factors) >= top_n:
            break
    return factors


def predict_patient(patient_dict: dict, model_path: str = MODEL_PATH) -> dict:
    """
    patient_dict must contain: pregnancies, glucose, blood_pressure,
    skin_thickness, insulin, bmi, diabetes_pedigree, age
    """
    pipeline = joblib.load(model_path)
    row = pd.DataFrame([patient_dict])

    row["age_group"] = pd.cut(row["age"], bins=[0, 29, 44, 59, 100],
                               labels=["<30", "30-44", "45-59", "60+"])
    row["bmi_category"] = pd.cut(row["bmi"], bins=[0, 18.5, 25, 30, 100],
                                  labels=["Underweight", "Normal", "Overweight", "Obese"])
    row["risk_factor_count"] = (
        (row["glucose"] >= 140).astype(int)
        + (row["blood_pressure"] >= 90).astype(int)
        + (row["bmi"] >= 30).astype(int)
        + (row["diabetes_pedigree"] >= 0.37).astype(int)  # approx. dataset median
    )

    proba = pipeline.predict_proba(row)[0, 1]
    category = categorize_risk(proba)

    return {
        "risk_probability": round(float(proba), 4),
        "risk_category": category,
        "recommended_action": RESOURCE_ACTIONS[category],
        "top_contributing_factors": top_contributing_factors(pipeline, row),
        "disclaimer": (
            "This is a prototype risk-screening estimate for portfolio/educational "
            "purposes only. It is NOT a medical diagnosis and must not be used for "
            "real clinical decisions without validation by qualified healthcare "
            "professionals."
        ),
    }


if __name__ == "__main__":
    # Example patient (values chosen manually to demonstrate the function -
    # not a real record)
    example = {
        "pregnancies": 4, "glucose": 155, "blood_pressure": 88,
        "skin_thickness": 32, "insulin": 180, "bmi": 34.2,
        "diabetes_pedigree": 0.6, "age": 46,
    }
    import json
    result = predict_patient(example)
    print(json.dumps(result, indent=2))
