-- ==========================================================
-- analysis_queries.sql
-- 18 business/clinical analysis queries against patient_risk_db.
-- Demonstrates: SELECT, WHERE, GROUP BY, HAVING, ORDER BY, JOIN,
-- LEFT JOIN, INNER JOIN, CASE, subqueries, CTEs, aggregate
-- functions, window functions.
--
-- NOTE: risk_category here is a temporary CASE-based bucket for
-- pure-SQL demonstration (bmi/glucose based). The ML-model-based
-- risk_category (Phase 8-10) is written into risk_predictions and
-- used for the real dashboard.
-- ==========================================================

USE patient_risk_db;

-- 1. Average age by outcome (historical risk label)
SELECT outcome, ROUND(AVG(mh.a), 1) AS avg_age
FROM (SELECT patient_id, age AS a FROM patients) p
JOIN medical_history mh USING (patient_id)
GROUP BY outcome;

-- 2. Average BMI by outcome
SELECT mh.outcome, ROUND(AVG(p.bmi), 1) AS avg_bmi
FROM patients p
JOIN medical_history mh ON p.patient_id = mh.patient_id
GROUP BY mh.outcome
ORDER BY avg_bmi DESC;

-- 3. Patients with repeated hospital visits (>= 3 visits)
SELECT patient_id, COUNT(*) AS visit_count
FROM hospital_visits
GROUP BY patient_id
HAVING COUNT(*) >= 3
ORDER BY visit_count DESC;

-- 4. Top clinical risk factors: % of positive-outcome patients with
--    each risk flag present (using CASE to bucket)
SELECT
  SUM(CASE WHEN cm.glucose >= 140 THEN 1 ELSE 0 END) AS high_glucose_cnt,
  SUM(CASE WHEN cm.blood_pressure >= 90 THEN 1 ELSE 0 END) AS high_bp_cnt,
  SUM(CASE WHEN p.bmi >= 30 THEN 1 ELSE 0 END) AS obese_cnt,
  COUNT(*) AS total_positive
FROM patients p
JOIN clinical_measurements cm ON p.patient_id = cm.patient_id
JOIN medical_history mh ON p.patient_id = mh.patient_id
WHERE mh.outcome = 1;

-- 5. Department-wise patient count (distinct patients seen per department)
SELECT department, COUNT(DISTINCT patient_id) AS patient_count
FROM hospital_visits
GROUP BY department
ORDER BY patient_count DESC;

-- 6. Average length of stay overall and by department
SELECT department, ROUND(AVG(length_of_stay), 2) AS avg_los
FROM hospital_visits
GROUP BY department
ORDER BY avg_los DESC;

-- 7. Readmission rate by department
SELECT department,
       ROUND(100.0 * SUM(readmission) / COUNT(*), 1) AS readmission_rate_pct
FROM hospital_visits
GROUP BY department
ORDER BY readmission_rate_pct DESC;

-- 8. High-risk patient count (outcome = 1)
SELECT COUNT(*) AS high_risk_patients
FROM medical_history
WHERE outcome = 1;

-- 9. Risk distribution by age group (CASE-based bucketing)
SELECT
  CASE
    WHEN p.age < 30 THEN '<30'
    WHEN p.age < 45 THEN '30-44'
    WHEN p.age < 60 THEN '45-59'
    ELSE '60+'
  END AS age_group,
  mh.outcome,
  COUNT(*) AS n
FROM patients p
JOIN medical_history mh ON p.patient_id = mh.patient_id
GROUP BY age_group, mh.outcome
ORDER BY age_group, mh.outcome;

-- 10. Patients with multiple risk factors (glucose, bp, bmi all elevated)
SELECT p.patient_id, p.bmi, cm.glucose, cm.blood_pressure
FROM patients p
JOIN clinical_measurements cm ON p.patient_id = cm.patient_id
WHERE p.bmi >= 30 AND cm.glucose >= 140 AND cm.blood_pressure >= 90;

-- 11. Average glucose by outcome
SELECT mh.outcome, ROUND(AVG(cm.glucose), 1) AS avg_glucose
FROM clinical_measurements cm
JOIN medical_history mh ON cm.patient_id = mh.patient_id
GROUP BY mh.outcome;

-- 12. Average insulin by outcome (proxy used since raw dataset has no
--     separate cholesterol column - documented in README limitations)
SELECT mh.outcome, ROUND(AVG(cm.insulin), 1) AS avg_insulin
FROM clinical_measurements cm
JOIN medical_history mh ON cm.patient_id = mh.patient_id
GROUP BY mh.outcome;

-- 13. Monthly patient-visit volume (synthetic operational data)
SELECT DATE_FORMAT(visit_date, '%Y-%m') AS month, COUNT(*) AS visit_volume
FROM hospital_visits
GROUP BY month
ORDER BY month;

-- 14. High-risk cases by department (INNER JOIN + WHERE)
SELECT hv.department, COUNT(DISTINCT hv.patient_id) AS high_risk_patients
FROM hospital_visits hv
INNER JOIN medical_history mh ON hv.patient_id = mh.patient_id
WHERE mh.outcome = 1
GROUP BY hv.department
ORDER BY high_risk_patients DESC;

-- 15. Rank departments by high-risk patient percentage (window function + CTE)
WITH dept_totals AS (
    SELECT department, COUNT(DISTINCT patient_id) AS total_patients
    FROM hospital_visits
    GROUP BY department
),
dept_high_risk AS (
    SELECT hv.department, COUNT(DISTINCT hv.patient_id) AS high_risk_patients
    FROM hospital_visits hv
    JOIN medical_history mh ON hv.patient_id = mh.patient_id
    WHERE mh.outcome = 1
    GROUP BY hv.department
)
SELECT dt.department,
       dhr.high_risk_patients,
       dt.total_patients,
       ROUND(100.0 * dhr.high_risk_patients / dt.total_patients, 1) AS high_risk_pct,
       RANK() OVER (ORDER BY 100.0 * dhr.high_risk_patients / dt.total_patients DESC) AS risk_rank
FROM dept_totals dt
JOIN dept_high_risk dhr ON dt.department = dhr.department
ORDER BY risk_rank;

-- 16. Patients whose glucose is above the overall average (subquery)
SELECT patient_id, glucose
FROM clinical_measurements
WHERE glucose > (SELECT AVG(glucose) FROM clinical_measurements)
ORDER BY glucose DESC
LIMIT 20;

-- 17. LEFT JOIN demo: every patient with their visit count (including
--     patients who, hypothetically, might have zero visits)
SELECT p.patient_id, COUNT(hv.visit_id) AS visit_count
FROM patients p
LEFT JOIN hospital_visits hv ON p.patient_id = hv.patient_id
GROUP BY p.patient_id
ORDER BY visit_count ASC
LIMIT 20;

-- 18. Running cumulative high-risk patient count over visit dates (window function)
SELECT visit_date,
       patient_id,
       SUM(CASE WHEN mh.outcome = 1 THEN 1 ELSE 0 END)
           OVER (ORDER BY visit_date) AS cumulative_high_risk_flagged
FROM hospital_visits hv
JOIN medical_history mh ON hv.patient_id = mh.patient_id
ORDER BY visit_date
LIMIT 30;
