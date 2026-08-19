# SQL Analysis - Query Results (executed against SQLite mirror of MySQL schema)

## 1. Average age by outcome

|   outcome |   avg_age |
|----------:|----------:|
|         0 |      31.1 |
|         1 |      37   |


## 2. Average BMI by outcome

|   outcome |   avg_bmi |
|----------:|----------:|
|         1 |      35.2 |
|         0 |      30.9 |


## 3. Patients with >=3 hospital visits

| patient_id   |   visit_count |
|:-------------|--------------:|
| P100744      |             5 |
| P100704      |             5 |
| P100690      |             5 |
| P100638      |             5 |
| P100634      |             5 |
| P100630      |             5 |
| P100611      |             5 |
| P100609      |             5 |
| P100607      |             5 |
| P100603      |             5 |


## 4. Risk-factor prevalence among positive-outcome patients

|   high_glucose_cnt |   high_bp_cnt |   obese_cnt |   total_positive |
|-------------------:|--------------:|------------:|-----------------:|
|                135 |            29 |         221 |              268 |


## 5. Department-wise distinct patient count

| department       |   patient_count |
|:-----------------|----------------:|
| General Medicine |             419 |
| Endocrinology    |             410 |
| Emergency        |             341 |
| Cardiology       |             315 |
| Outpatient       |             208 |


## 6. Average length of stay by department

| department       |   avg_los |
|:-----------------|----------:|
| Emergency        |      2.81 |
| Endocrinology    |      2.8  |
| Cardiology       |      2.8  |
| General Medicine |      2.65 |
| Outpatient       |      2.59 |


## 7. Readmission rate by department (%)

| department       |   readmission_rate_pct |
|:-----------------|-----------------------:|
| Cardiology       |                   24.1 |
| Endocrinology    |                   19.1 |
| General Medicine |                   18.3 |
| Outpatient       |                   16.7 |
| Emergency        |                   16.7 |


## 8. Total high-risk patients (outcome=1)

|   high_risk_patients |
|---------------------:|
|                  268 |


## 9. Risk distribution by age group

| age_group   |   outcome |   n |
|:------------|----------:|----:|
| 30-44       |         0 | 121 |
| 30-44       |         1 | 118 |
| 45-59       |         0 |  44 |
| 45-59       |         1 |  57 |
| 60+         |         0 |  23 |
| 60+         |         1 |   9 |
| <30         |         0 | 312 |
| <30         |         1 |  84 |


## 10. Patients with multiple elevated risk factors

|   patients_with_3_risk_factors |
|-------------------------------:|
|                             21 |


## 11. Average glucose by outcome

|   outcome |   avg_glucose |
|----------:|--------------:|
|         0 |         110.7 |
|         1 |         142.1 |


## 12. Average insulin by outcome

|   outcome |   avg_insulin |
|----------:|--------------:|
|         0 |         123.1 |
|         1 |         127.6 |


## 13. Monthly visit volume

| month   |   visit_volume |
|:--------|---------------:|
| 2025-01 |            183 |
| 2025-02 |            161 |
| 2025-03 |            174 |
| 2025-04 |            184 |
| 2025-05 |            198 |
| 2025-06 |            180 |
| 2025-07 |            186 |
| 2025-08 |            172 |
| 2025-09 |            181 |
| 2025-10 |            198 |
| 2025-11 |            155 |
| 2025-12 |            193 |


## 14. High-risk patients by department

| department       |   high_risk_patients |
|:-----------------|---------------------:|
| Endocrinology    |                  158 |
| Emergency        |                  143 |
| Cardiology       |                  137 |
| General Medicine |                  132 |
| Outpatient       |                   61 |


## 15. Department rank by high-risk % (CTE + window function)

| department       |   high_risk_patients |   total_patients |   high_risk_pct |   risk_rank |
|:-----------------|---------------------:|-----------------:|----------------:|------------:|
| Cardiology       |                  137 |              315 |            43.5 |           1 |
| Emergency        |                  143 |              341 |            41.9 |           2 |
| Endocrinology    |                  158 |              410 |            38.5 |           3 |
| General Medicine |                  132 |              419 |            31.5 |           4 |
| Outpatient       |                   61 |              208 |            29.3 |           5 |


## 16. Patients with above-average glucose (subquery)

| patient_id   |   glucose |
|:-------------|----------:|
| P100661      |       199 |
| P100561      |       198 |
| P100008      |       197 |
| P100228      |       197 |
| P100408      |       197 |
| P100579      |       197 |
| P100022      |       196 |
| P100206      |       196 |
| P100359      |       196 |
| P100498      |       195 |


## 17. LEFT JOIN - visit count per patient (lowest first)

| patient_id   |   visit_count |
|:-------------|--------------:|
| P100005      |             1 |
| P100007      |             1 |
| P100027      |             1 |
| P100058      |             1 |
| P100075      |             1 |
| P100077      |             1 |
| P100079      |             1 |
| P100081      |             1 |
| P100083      |             1 |
| P100085      |             1 |


## 18. Cumulative high-risk flags over time (window function)

| visit_date   | patient_id   |   cumulative_high_risk_flagged |
|:-------------|:-------------|-------------------------------:|
| 2025-01-01   | P100021      |                              1 |
| 2025-01-01   | P100572      |                              1 |
| 2025-01-01   | P100619      |                              1 |
| 2025-01-02   | P100366      |                              3 |
| 2025-01-02   | P100368      |                              3 |
| 2025-01-02   | P100372      |                              3 |
| 2025-01-02   | P100403      |                              3 |
| 2025-01-02   | P100404      |                              3 |
| 2025-01-03   | P100050      |                              5 |
| 2025-01-03   | P100097      |                              5 |
| 2025-01-03   | P100139      |                              5 |
| 2025-01-03   | P100151      |                              5 |
| 2025-01-03   | P100164      |                              5 |
| 2025-01-03   | P100279      |                              5 |
| 2025-01-03   | P100284      |                              5 |

