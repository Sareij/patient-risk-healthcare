-- ==========================================================
-- insert_data.sql
-- Loads the cleaned CSVs produced by src/data_preprocessing.py and
-- src/generate_synthetic_operations.py into the MySQL schema.
--
-- Run schema.sql first. Adjust file paths to your local machine.
-- secure_file_priv restrictions may require moving CSVs into MySQL's
-- allowed import directory, or use `mysqlimport` / a Python loader
-- (see src/load_to_mysql.py) instead of LOAD DATA INFILE.
-- ==========================================================

USE patient_risk_db;

-- patients
LOAD DATA LOCAL INFILE 'data/processed/patients_clean.csv'
INTO TABLE patients
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(patient_id, pregnancies, glucose, blood_pressure, skin_thickness, insulin,
 bmi, diabetes_pedigree, age, outcome)
SET bmi_category = CASE
    WHEN bmi < 18.5 THEN 'Underweight'
    WHEN bmi < 25   THEN 'Normal'
    WHEN bmi < 30   THEN 'Overweight'
    ELSE 'Obese'
END;

-- clinical_measurements (same source file, different column subset)
INSERT INTO clinical_measurements (patient_id, glucose, blood_pressure, skin_thickness, insulin, diabetes_pedigree)
SELECT patient_id, glucose, blood_pressure, skin_thickness, insulin, diabetes_pedigree
FROM patients_staging;  -- see src/load_to_mysql.py for the staging-table approach

-- medical_history
INSERT INTO medical_history (patient_id, outcome)
SELECT patient_id, outcome FROM patients_staging;

-- hospital_visits (SYNTHETIC data - see README)
LOAD DATA LOCAL INFILE 'data/processed/hospital_visits_SYNTHETIC.csv'
INTO TABLE hospital_visits
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(visit_id, patient_id, visit_date, department, length_of_stay, readmission);
