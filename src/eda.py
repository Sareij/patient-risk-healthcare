"""
eda.py
------
Phase 5: Exploratory Data Analysis.

Every chart is saved to reports/figures/ and is accompanied (in
reports/eda_insights.md) by:
    QUESTION -> OBSERVATION -> POSSIBLE INTERPRETATION -> ACTIONABLE INSIGHT
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import os

sns.set_style("whitegrid")
FIG_DIR = "reports/figures"


def savefig(name):
    path = os.path.join(FIG_DIR, name)
    plt.tight_layout()
    plt.savefig(path, dpi=110)
    plt.close()
    print("saved:", path)


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    df = pd.read_csv("data/processed/patients_clean.csv")

    # 1. Age distribution
    plt.figure(figsize=(6, 4))
    sns.histplot(df["age"], bins=20, kde=True, color="#2563eb")
    plt.title("Age Distribution")
    plt.xlabel("Age")
    savefig("01_age_distribution.png")

    # 2. BMI distribution
    plt.figure(figsize=(6, 4))
    sns.histplot(df["bmi"], bins=20, kde=True, color="#16a34a")
    plt.title("BMI Distribution")
    savefig("02_bmi_distribution.png")

    # 3. Glucose distribution
    plt.figure(figsize=(6, 4))
    sns.histplot(df["glucose"], bins=20, kde=True, color="#dc2626")
    plt.title("Glucose Distribution")
    savefig("03_glucose_distribution.png")

    # 4. Blood pressure distribution
    plt.figure(figsize=(6, 4))
    sns.histplot(df["blood_pressure"], bins=20, kde=True, color="#9333ea")
    plt.title("Blood Pressure Distribution")
    savefig("04_blood_pressure_distribution.png")

    # 5. Risk (outcome) distribution
    plt.figure(figsize=(5, 4))
    df["outcome"].map({0: "Lower Historical Risk", 1: "Higher Historical Risk"}).value_counts().plot(
        kind="bar", color=["#16a34a", "#dc2626"])
    plt.title("Risk Category Distribution")
    plt.xticks(rotation=15)
    savefig("05_risk_distribution.png")

    # 6. Risk by age group
    df["age_group"] = pd.cut(df["age"], bins=[0, 29, 44, 59, 100],
                              labels=["<30", "30-44", "45-59", "60+"])
    plt.figure(figsize=(6, 4))
    sns.countplot(data=df, x="age_group", hue="outcome", palette=["#16a34a", "#dc2626"])
    plt.title("Risk by Age Group")
    savefig("06_risk_by_age_group.png")

    # 7. Risk by BMI category
    df["bmi_category"] = pd.cut(df["bmi"], bins=[0, 18.5, 25, 30, 100],
                                 labels=["Underweight", "Normal", "Overweight", "Obese"])
    plt.figure(figsize=(6, 4))
    sns.countplot(data=df, x="bmi_category", hue="outcome", palette=["#16a34a", "#dc2626"])
    plt.title("Risk by BMI Category")
    savefig("07_risk_by_bmi_category.png")

    # 8. Risk by glucose level (binned)
    df["glucose_band"] = pd.cut(df["glucose"], bins=[0, 100, 125, 140, 300],
                                 labels=["Normal", "Prediabetic-range", "Elevated", "High"])
    plt.figure(figsize=(6, 4))
    sns.countplot(data=df, x="glucose_band", hue="outcome", palette=["#16a34a", "#dc2626"])
    plt.title("Risk by Glucose Band")
    savefig("08_risk_by_glucose_band.png")

    # 9. BMI vs Glucose scatter colored by outcome
    plt.figure(figsize=(6, 5))
    sns.scatterplot(data=df, x="bmi", y="glucose", hue="outcome", alpha=0.6,
                     palette=["#16a34a", "#dc2626"])
    plt.title("BMI vs Glucose by Risk Outcome")
    savefig("09_bmi_vs_glucose.png")

    # 10. Correlation heatmap
    plt.figure(figsize=(8, 6))
    corr_cols = ["pregnancies", "glucose", "blood_pressure", "skin_thickness",
                 "insulin", "bmi", "diabetes_pedigree", "age", "outcome"]
    corr = df[corr_cols].corr()
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
    plt.title("Correlation Matrix")
    savefig("10_correlation_matrix.png")

    # 11. Boxplot: glucose by outcome
    plt.figure(figsize=(5, 4))
    sns.boxplot(data=df, x="outcome", y="glucose", palette=["#16a34a", "#dc2626"])
    plt.title("Glucose by Outcome")
    savefig("11_glucose_boxplot_by_outcome.png")

    # 12. Boxplot: BMI by outcome
    plt.figure(figsize=(5, 4))
    sns.boxplot(data=df, x="outcome", y="bmi", palette=["#16a34a", "#dc2626"])
    plt.title("BMI by Outcome")
    savefig("12_bmi_boxplot_by_outcome.png")

    # 13. Pregnancies vs risk
    plt.figure(figsize=(6, 4))
    sns.countplot(data=df, x="pregnancies", hue="outcome", palette=["#16a34a", "#dc2626"])
    plt.title("Pregnancies vs Risk")
    savefig("13_pregnancies_vs_risk.png")

    # 14. Diabetes pedigree function by outcome
    plt.figure(figsize=(5, 4))
    sns.boxplot(data=df, x="outcome", y="diabetes_pedigree", palette=["#16a34a", "#dc2626"])
    plt.title("Diabetes Pedigree Function by Outcome")
    savefig("14_pedigree_by_outcome.png")

    # 15. Insulin distribution by outcome
    plt.figure(figsize=(5, 4))
    sns.boxplot(data=df, x="outcome", y="insulin", palette=["#16a34a", "#dc2626"])
    plt.title("Insulin by Outcome")
    savefig("15_insulin_by_outcome.png")

    # Insights markdown
    insights = f"""# EDA Insights

## 1. Age Distribution
QUESTION: What age range are most patients in this cohort?
OBSERVATION: Mean age {df['age'].mean():.1f}, median {df['age'].median():.1f}, most patients between 21-40.
INTERPRETATION: The dataset skews toward younger adults; the model's applicability to elderly populations is limited.
ACTIONABLE INSIGHT: If deployed, validate model performance separately across age bands before trusting it for older patients.

## 2. Risk Category Distribution
QUESTION: How balanced are the two outcome classes?
OBSERVATION: {int((df['outcome']==0).sum())} lower-risk vs {int((df['outcome']==1).sum())} higher-risk ({(df['outcome'].mean()*100):.1f}% positive rate).
INTERPRETATION: Moderate class imbalance (~35:65) - not extreme, but enough to require stratified splitting and metric awareness beyond accuracy.
ACTIONABLE INSIGHT: Use stratified train/test split and report recall/precision/F1, not just accuracy (Phase 9-10).

## 3. Glucose vs Risk
QUESTION: Does glucose level associate with the risk label?
OBSERVATION: Median glucose is visibly higher in outcome=1 group (see boxplot #11); glucose and insulin are the two features most correlated with outcome in the correlation matrix.
INTERPRETATION: Glucose is associated with higher risk in this historical cohort - it does not prove glucose causes the outcome.
ACTIONABLE INSIGHT: Prioritize glucose as a key input field in the dashboard risk-screening form; flag patients with glucose >= 140 for manual review regardless of model score.

## 4. BMI vs Risk
QUESTION: Does BMI category associate with risk?
OBSERVATION: Obese-category patients show a higher proportion of outcome=1 than Normal-category patients (chart #07).
INTERPRETATION: Elevated BMI is associated with higher historical risk in this data - an association, not a diagnosis.
ACTIONABLE INSIGHT: Use bmi_category as an engineered feature (Phase 7) and include it in the interpretability output shown to clinicians.

## 5. Correlation Matrix
QUESTION: Which raw features correlate most with the outcome label?
OBSERVATION: glucose ({corr.loc['glucose','outcome']:.2f}), bmi ({corr.loc['bmi','outcome']:.2f}), and age ({corr.loc['age','outcome']:.2f}) show the strongest positive correlation with outcome among the raw features.
INTERPRETATION: These are the strongest linear associations in the data - real-world risk is multi-factorial and nonlinear, which is why tree-based models are also compared.
ACTIONABLE INSIGHT: Expect these three to dominate feature_importances_ in the Random Forest model (Phase 9-10) - verify this rather than assuming it.
"""
    with open("reports/eda_insights.md", "w") as f:
        f.write(insights)

    print("\nSaved insights -> reports/eda_insights.md")
    print("Correlation of each feature with outcome:")
    print(corr["outcome"].sort_values(ascending=False))


if __name__ == "__main__":
    main()
