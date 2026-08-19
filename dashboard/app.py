"""
dashboard/app.py
-----------------
Phase 12: Streamlit Dashboard.

Run with:  streamlit run dashboard/app.py   (from the project root)

4 pages: Overview, Patient Risk Analysis, Population Analytics,
Resource Prioritization.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

from src.predict import categorize_risk, RESOURCE_ACTIONS
from src.train_model import NUMERIC_FEATURES, CATEGORICAL_FEATURES

st.set_page_config(page_title="Patient Risk Analysis & Resource Optimization",
                    layout="wide")

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


@st.cache_data
def load_data():
    patients = pd.read_csv(os.path.join(BASE, "data/processed/patients_features.csv"))
    visits = pd.read_csv(os.path.join(BASE, "data/processed/hospital_visits_SYNTHETIC.csv"))
    preds = pd.read_csv(os.path.join(BASE, "data/processed/patient_risk_predictions.csv"))
    dept_summary = pd.read_csv(os.path.join(BASE, "reports/department_resource_summary.csv"))
    return patients, visits, preds, dept_summary


@st.cache_resource
def load_model():
    return joblib.load(os.path.join(BASE, "models/model.pkl"))


patients, visits, preds, dept_summary = load_data()
pipeline = load_model()
merged = patients.merge(preds, on="patient_id")

st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", [
    "1. Overview", "2. Patient Risk Analysis", "3. Population Analytics",
    "4. Resource Prioritization"
])

st.sidebar.markdown("---")
st.sidebar.caption(
    "⚠️ Educational prototype. Not a diagnostic tool. Clinical dataset: "
    "UCI Pima Indians Diabetes Database. Hospital-operations data is "
    "SYNTHETIC (simulated for demo purposes only)."
)

# ----------------------------------------------------------------------
if page == "1. Overview":
    st.title("🏥 Patient Risk Analysis & Healthcare Resource Optimization")
    st.caption("Decision-support prototype for risk-screening and resource prioritization")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Patients", len(merged))
    c2.metric("High Risk %", f"{(merged['risk_category']=='HIGH').mean()*100:.1f}%")
    c3.metric("Medium Risk %", f"{(merged['risk_category']=='MEDIUM').mean()*100:.1f}%")
    c4.metric("Low Risk %", f"{(merged['risk_category']=='LOW').mean()*100:.1f}%")

    c5, c6 = st.columns(2)
    c5.metric("Average Age", f"{merged['age'].mean():.1f}")
    c6.metric("Avg. Visits / Patient", f"{visits.groupby('patient_id').size().mean():.2f}")

    st.markdown("### Risk Category Distribution")
    fig, ax = plt.subplots(figsize=(5, 3))
    merged["risk_category"].value_counts().reindex(["LOW", "MEDIUM", "HIGH"]).plot(
        kind="bar", ax=ax, color=["#16a34a", "#eab308", "#dc2626"])
    ax.set_ylabel("Patients")
    st.pyplot(fig)

    with open(os.path.join(BASE, "models/model_comparison.json")) as f:
        import json
        comp = json.load(f)
    st.markdown(f"**Active model:** `{comp['best_model']}` selected by highest F1-score "
                f"(F1={comp['results'][comp['best_model']]['f1_score']}, "
                f"ROC-AUC={comp['results'][comp['best_model']]['roc_auc']})")

# ----------------------------------------------------------------------
elif page == "2. Patient Risk Analysis":
    st.title("Patient Risk Screening")
    st.caption("Enter patient measurements to get a prototype risk estimate. "
               "This is NOT a medical diagnosis.")

    col1, col2, col3 = st.columns(3)
    with col1:
        pregnancies = st.number_input("Pregnancies", 0, 20, 2)
        glucose = st.number_input("Glucose (mg/dL)", 40, 300, 120)
        blood_pressure = st.number_input("Blood Pressure (mmHg)", 30, 180, 72)
    with col2:
        skin_thickness = st.number_input("Skin Thickness (mm)", 0, 100, 23)
        insulin = st.number_input("Insulin (mu U/mL)", 0, 900, 80)
        bmi = st.number_input("BMI", 10.0, 70.0, 28.0)
    with col3:
        diabetes_pedigree = st.number_input("Diabetes Pedigree Function", 0.0, 3.0, 0.37)
        age = st.number_input("Age", 18, 100, 35)

    if st.button("Get Risk Estimate", type="primary"):
        from src.predict import predict_patient
        result = predict_patient({
            "pregnancies": pregnancies, "glucose": glucose,
            "blood_pressure": blood_pressure, "skin_thickness": skin_thickness,
            "insulin": insulin, "bmi": bmi,
            "diabetes_pedigree": diabetes_pedigree, "age": age,
        }, model_path=os.path.join(BASE, "models/model.pkl"))

        color = {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🔴"}[result["risk_category"]]
        st.markdown(f"## {color} Risk Category: **{result['risk_category']}**")
        st.metric("Risk Probability", f"{result['risk_probability']*100:.1f}%")
        st.markdown(f"**Recommended action:** {result['recommended_action']}")
        st.markdown("**Top contributing factors (this patient):**")
        for f in result["top_contributing_factors"]:
            st.markdown(f"- {f}")
        st.warning(result["disclaimer"])

# ----------------------------------------------------------------------
elif page == "3. Population Analytics":
    st.title("Population Analytics")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Risk by Age Group")
        fig, ax = plt.subplots(figsize=(5, 3.5))
        sns.countplot(data=merged, x="age_group", hue="risk_category",
                       hue_order=["LOW", "MEDIUM", "HIGH"],
                       palette=["#16a34a", "#eab308", "#dc2626"], ax=ax)
        st.pyplot(fig)
    with col2:
        st.markdown("#### Risk by BMI Category")
        fig, ax = plt.subplots(figsize=(5, 3.5))
        sns.countplot(data=merged, x="bmi_category", hue="risk_category",
                       hue_order=["LOW", "MEDIUM", "HIGH"],
                       palette=["#16a34a", "#eab308", "#dc2626"], ax=ax)
        st.pyplot(fig)

    st.markdown("#### Risk-Factor Count Distribution")
    fig, ax = plt.subplots(figsize=(8, 3.5))
    sns.countplot(data=merged, x="risk_factor_count", hue="risk_category",
                   hue_order=["LOW", "MEDIUM", "HIGH"],
                   palette=["#16a34a", "#eab308", "#dc2626"], ax=ax)
    st.pyplot(fig)

    st.markdown("#### Department-Level Visit Trends (Synthetic Operations Data)")
    monthly = visits.copy()
    monthly["month"] = pd.to_datetime(monthly["visit_date"]).dt.to_period("M").astype(str)
    trend = monthly.groupby("month").size()
    st.line_chart(trend)

# ----------------------------------------------------------------------
elif page == "4. Resource Prioritization":
    st.title("Resource Prioritization")
    st.caption("Prototype operational summary based on SYNTHETIC hospital-visit data "
               "combined with real model risk predictions.")

    st.dataframe(dept_summary.style.background_gradient(subset=["priority_score"], cmap="Reds"))

    st.markdown("#### Priority Ranking")
    fig, ax = plt.subplots(figsize=(7, 3.5))
    order = dept_summary.sort_values("priority_score", ascending=True)
    ax.barh(order["department"], order["priority_score"], color="#dc2626")
    ax.set_xlabel("Priority Score (higher = needs more operational attention)")
    st.pyplot(fig)

    st.info(
        "Priority score = 0.5×(high-risk %) + 0.3×(readmission rate) + 0.2×(patient volume), "
        "each normalized to the department maximum. This is a transparent, project-defined "
        "formula for demonstration - not a validated staffing/resourcing model."
    )
