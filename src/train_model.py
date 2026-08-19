"""
train_model.py
---------------
Phase 8-10: Machine Learning, Model Comparison, Evaluation, Interpretability.

Trains Logistic Regression, Decision Tree, and Random Forest on the
engineered feature set, using a proper sklearn Pipeline (no leakage),
a stratified train/test split, and class_weight='balanced' to handle
the ~35:65 class imbalance found in the EDA phase (rather than
oversampling, which is simpler and avoids synthetic-data leakage risk
in a dataset this small).

Saves:
    models/model.pkl                (best model, full pipeline)
    models/model_comparison.json    (metrics for all 3 models)
    reports/feature_importance.png
    reports/confusion_matrices.png
    reports/roc_curves.png
"""

import pandas as pd
import numpy as np
import json
import os
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, roc_curve, classification_report
)

RANDOM_STATE = 42

NUMERIC_FEATURES = [
    "pregnancies", "glucose", "blood_pressure", "skin_thickness", "insulin",
    "bmi", "diabetes_pedigree", "age", "risk_factor_count",
]
CATEGORICAL_FEATURES = ["age_group", "bmi_category"]
TARGET = "outcome"


def build_preprocessor():
    return ColumnTransformer(transformers=[
        ("num", StandardScaler(), NUMERIC_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
    ])


def get_models():
    return {
        "logistic_regression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE
        ),
        "decision_tree": DecisionTreeClassifier(
            max_depth=5, class_weight="balanced", random_state=RANDOM_STATE
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=300, max_depth=8, class_weight="balanced",
            random_state=RANDOM_STATE
        ),
    }


def evaluate(y_true, y_pred, y_proba):
    return {
        "accuracy": round(accuracy_score(y_true, y_pred), 4),
        "precision": round(precision_score(y_true, y_pred), 4),
        "recall": round(recall_score(y_true, y_pred), 4),
        "f1_score": round(f1_score(y_true, y_pred), 4),
        "roc_auc": round(roc_auc_score(y_true, y_proba), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def main():
    os.makedirs("models", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    df = pd.read_csv("data/processed/patients_features.csv")
    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )
    print(f"Train size: {len(X_train)}, Test size: {len(X_test)}")
    print(f"Train class balance:\n{y_train.value_counts(normalize=True).round(3)}")

    results = {}
    fitted_pipelines = {}

    plt.figure(figsize=(6, 5))  # ROC curve figure, filled in the loop

    for name, model in get_models().items():
        pipe = Pipeline(steps=[
            ("preprocessor", build_preprocessor()),
            ("classifier", model),
        ])
        pipe.fit(X_train, y_train)

        y_pred = pipe.predict(X_test)
        y_proba = pipe.predict_proba(X_test)[:, 1]

        metrics = evaluate(y_test, y_pred, y_proba)
        results[name] = metrics
        fitted_pipelines[name] = pipe

        print(f"\n=== {name} ===")
        print(json.dumps(metrics, indent=2))
        print(classification_report(y_test, y_pred, target_names=["Lower Risk", "Higher Risk"]))

        fpr, tpr, _ = roc_curve(y_test, y_proba)
        plt.plot(fpr, tpr, label=f"{name} (AUC={metrics['roc_auc']:.2f})")

    plt.plot([0, 1], [0, 1], "k--", label="Random")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Curves - Model Comparison")
    plt.legend()
    plt.tight_layout()
    plt.savefig("reports/roc_curves.png", dpi=110)
    plt.close()

    # Confusion matrices, side by side
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for ax, (name, metrics) in zip(axes, results.items()):
        cm = np.array(metrics["confusion_matrix"])
        ax.imshow(cm, cmap="Blues")
        ax.set_title(name)
        for i in range(2):
            for j in range(2):
                ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                         color="white" if cm[i, j] > cm.max() / 2 else "black")
        ax.set_xticks([0, 1]); ax.set_xticklabels(["Pred Lower", "Pred Higher"])
        ax.set_yticks([0, 1]); ax.set_yticklabels(["True Lower", "True Higher"])
    plt.tight_layout()
    plt.savefig("reports/confusion_matrices.png", dpi=110)
    plt.close()

    # Select best model by F1 (balances precision/recall; we discuss the
    # recall-vs-precision trade-off explicitly in README rather than
    # picking on recall alone, per project spec).
    best_name = max(results, key=lambda k: results[k]["f1_score"])
    best_pipeline = fitted_pipelines[best_name]
    print(f"\nBest model selected (by F1-score): {best_name}")
    print(json.dumps(results[best_name], indent=2))

    # Feature importance (best model, if tree-based; else logistic coefficients)
    cat_encoder = best_pipeline.named_steps["preprocessor"].named_transformers_["cat"]
    cat_feature_names = list(cat_encoder.get_feature_names_out(CATEGORICAL_FEATURES))
    all_feature_names = NUMERIC_FEATURES + cat_feature_names

    classifier = best_pipeline.named_steps["classifier"]
    if hasattr(classifier, "feature_importances_"):
        importances = classifier.feature_importances_
    else:
        importances = np.abs(classifier.coef_[0])

    importance_df = pd.DataFrame({
        "feature": all_feature_names, "importance": importances
    }).sort_values("importance", ascending=False)

    plt.figure(figsize=(7, 5))
    plt.barh(importance_df["feature"][:10][::-1], importance_df["importance"][:10][::-1],
              color="#2563eb")
    plt.title(f"Top 10 Feature Importances - {best_name}")
    plt.tight_layout()
    plt.savefig("reports/feature_importance.png", dpi=110)
    plt.close()

    importance_df.to_csv("reports/feature_importance.csv", index=False)

    # Save best model + comparison report
    joblib.dump(best_pipeline, "models/model.pkl")
    with open("models/model_comparison.json", "w") as f:
        json.dump({
            "results": results,
            "best_model": best_name,
            "selection_criterion": "highest F1-score (balances precision & recall)",
            "features_used": NUMERIC_FEATURES + CATEGORICAL_FEATURES,
            "train_size": len(X_train),
            "test_size": len(X_test),
            "random_state": RANDOM_STATE,
        }, f, indent=2)

    print("\nTop feature importances:")
    print(importance_df.head(8).to_string(index=False))
    print("\nSaved model -> models/model.pkl")
    print("Saved comparison -> models/model_comparison.json")


if __name__ == "__main__":
    main()
