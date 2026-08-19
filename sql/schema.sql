-- ==========================================================
-- schema.sql
-- Patient Risk Analysis & Healthcare Resource Optimization
-- MySQL schema (normalized, 3NF)
--
-- NOTE: patients / clinical_measurements / medical_history come from
-- the REAL Pima Indians Diabetes dataset (UCI ML Repository).
-- hospital_visits is SYNTHETIC data generated for this project to
-- demonstrate the operational/SQL layer only. See README for details.
-- ==========================================================

CREATE DATABASE IF NOT EXISTS patient_risk_db;
USE patient_risk_db;

DROP TABLE IF EXISTS resource_recommendations;
DROP TABLE IF EXISTS risk_predictions;
DROP TABLE IF EXISTS hospital_visits;
DROP TABLE IF EXISTS medical_history;
DROP TABLE IF EXISTS clinical_measurements;
DROP TABLE IF EXISTS patients;

CREATE TABLE patients (
    patient_id      VARCHAR(10) PRIMARY KEY,
    age             INT NOT NULL,
    pregnancies     INT NOT NULL,
    bmi             DECIMAL(5,2),
    bmi_category    VARCHAR(20)
);

CREATE TABLE clinical_measurements (
    measurement_id  INT AUTO_INCREMENT PRIMARY KEY,
    patient_id      VARCHAR(10) NOT NULL,
    glucose         DECIMAL(6,2),
    blood_pressure  DECIMAL(6,2),
    skin_thickness  DECIMAL(6,2),
    insulin         DECIMAL(6,2),
    diabetes_pedigree DECIMAL(6,3),
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);

CREATE TABLE medical_history (
    history_id      INT AUTO_INCREMENT PRIMARY KEY,
    patient_id      VARCHAR(10) NOT NULL,
    outcome         TINYINT NOT NULL COMMENT '1 = historically diabetes-positive cohort label, 0 = negative',
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);

-- SYNTHETIC TABLE (see note above)
CREATE TABLE hospital_visits (
    visit_id        INT PRIMARY KEY,
    patient_id      VARCHAR(10) NOT NULL,
    visit_date      DATE,
    department      VARCHAR(50),
    length_of_stay  INT,
    readmission     TINYINT,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);

CREATE TABLE risk_predictions (
    prediction_id    INT AUTO_INCREMENT PRIMARY KEY,
    patient_id       VARCHAR(10) NOT NULL,
    prediction_date  DATE,
    risk_probability DECIMAL(5,4),
    risk_category    VARCHAR(10),
    model_version    VARCHAR(20),
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);

CREATE TABLE resource_recommendations (
    recommendation_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id         VARCHAR(10) NOT NULL,
    risk_category       VARCHAR(10),
    priority_level       VARCHAR(20),
    recommended_action  VARCHAR(255),
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);
