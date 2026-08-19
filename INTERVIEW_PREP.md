# Interview Prep — Patient Risk Analysis & Healthcare Resource Optimization

Keep answers short (30-60 sec) and always tie back to a real number from
this project. Numbers below are from the actual run — use them, don't
round them up.

**1. Why did you choose this project?**
I wanted a project that touched the full data-science pipeline a real
company would care about — not just a Jupyter notebook with a model at the
end, but data cleaning, SQL, EDA, ML, evaluation, and a usable dashboard —
and healthcare risk-screening is a domain where getting the evaluation
metrics right (not just accuracy) actually matters.

**2. What real-world problem does it solve?**
Healthcare teams have limited time to review every patient. This system
turns raw measurements into a risk-screening score so teams can prioritize
who to look at sooner — a decision-support tool, not a diagnostic one.

**3. Why healthcare?**
It's a domain with genuinely high stakes for correctness, which forced me
to think carefully about class imbalance, recall vs. precision trade-offs,
and honest reporting — skills that transfer to any analytics role.

**4. What dataset did you use?**
The UCI Pima Indians Diabetes Database — 768 patients, 8 clinical features
(glucose, BMI, blood pressure, etc.) plus a binary outcome label. I was
upfront that it doesn't include hospital operations data, so I built a
clearly-labeled synthetic table separately for the SQL/resource layer.

**5. Why Python?**
Its data-science ecosystem (pandas/numpy/scikit-learn) let me go from raw
CSV to a deployed dashboard in one language, and it's the standard tool for
this kind of analytics role.

**6. Why Pandas?**
For all data manipulation — cleaning, grouping, merging the clinical and
synthetic operational tables, and building the department-level rollup.

**7. Why NumPy?**
Underlying numerical operations (array math, IQR calculations for outlier
capping) — pandas itself is built on it.

**8. Why SQL?**
Because a lot of real healthcare/business data lives in relational
databases. I designed a normalized (3NF) MySQL schema and wrote 18
queries covering joins, CTEs, and window functions — that's the level SQL
comes up at in interviews and on the job.

**9. Why Matplotlib?**
For all 15 EDA charts and the model-evaluation plots (ROC curves,
confusion matrices, feature importance) — full control over what each
chart needs to show.

**10. Why Scikit-learn?**
For the whole ML workflow — `Pipeline` (to avoid data leakage),
`ColumnTransformer` (to encode categoricals + scale numerics together),
three classifiers, and every evaluation metric.

**11. Why did you choose classification?**
The target (higher-risk vs. lower-risk) is categorical, not continuous —
this is a binary classification problem by definition.

**12. Why Logistic Regression?**
It's simple, fast, and interpretable — its coefficients directly show
feature influence, which matters in a healthcare context where a
clinician would want to know "why." It also ended up winning on F1-score
(0.711) in my actual comparison.

**13. Why Random Forest?**
As a stronger, nonlinear baseline to compare against — it got the best
ROC-AUC (0.834) but slightly lower recall (0.704) than Logistic Regression,
which is why I didn't just pick the "fanciest" model.

**14. How did you handle missing data?**
This dataset uses 0 as a placeholder for missing values in glucose, blood
pressure, skin thickness, insulin, and BMI — I converted those to NaN and
imputed with the **overall** median (explicitly not grouped by the target
label, to avoid leaking target info into features).

**15. How did you handle outliers?**
Capped at 1.5×IQR rather than deleting rows — with only 768 rows, deleting
outliers would throw away real signal.

**16. How did you handle categorical data?**
One-hot encoded `age_group` and `bmi_category` inside a `ColumnTransformer`,
fit only on the training data, inside the pipeline.

**17. How did you handle class imbalance?**
~65:35 split (500 vs 268). Used stratified train/test split plus
`class_weight="balanced"` in all three models rather than SMOTE, since
oversampling a small dataset risks creating unrealistic synthetic
patients.

**18. What is data leakage? Did you run into it?**
Yes — actually. My first version imputed missing values using the median
**grouped by the outcome label**, which leaks target information into the
features. That version scored ~88% accuracy, which was suspiciously high;
`insulin` alone had 0.72 feature importance. I caught it, switched to an
overall (non-grouped) median, and got a more honest ~77% accuracy. I'd
tell this story in an interview — it shows I actually understand leakage,
not just define it.

**19. Why is recall important here?**
In a screening context, a false negative (missing a genuinely higher-risk
patient) can be more costly than a false positive (an unnecessary extra
look). My selected model has 79.6% recall on the positive class.

**20. What is precision?**
Of everyone the model flags as higher-risk, what fraction actually is.
Mine is 64.2% — meaning about a third of flagged cases are false alarms,
which I'd disclose honestly if asked.

**21. What is F1-score?**
The harmonic mean of precision and recall — used as my model-selection
criterion because it balances both rather than over-optimizing one.

**22. Why not use accuracy alone?**
With a 65:35 class split, a model that always predicts "lower risk" would
get ~65% accuracy while catching zero actual high-risk cases — accuracy
alone hides that failure. That's why I reported precision/recall/F1/ROC-AUC
for every model.

**23. Which model performed best and why?**
Logistic Regression, by F1-score (0.711), driven mainly by the highest
recall (0.796) among the three. I show the full comparison table rather
than hiding the other two models' results.

**24. Which features were most important?**
Glucose was consistently the top raw predictor (0.49 correlation with
outcome), followed by BMI and the engineered `bmi_category` /
`age_group` buckets.

**25. How does the system help healthcare teams?**
It converts raw numbers into a probability + LOW/MEDIUM/HIGH band + a
plain-language list of which factors drove that patient's specific score,
so a reviewer doesn't have to interpret 8 raw numbers themselves.

**26. How does resource prioritization work?**
I merge risk predictions with the (synthetic) hospital-visits table and
compute a transparent department-level `priority_score` from high-risk %,
readmission rate, and patient volume — not a black box.

**27. What are the limitations?**
Small, single-cohort dataset; the label is a diabetes-diagnosis flag being
used as a proxy for general "risk," not a purpose-built hospital-risk
label; hospital operations data is entirely synthetic; no real clinical
validation. All stated explicitly in the README, not glossed over.

**28. What would you improve in version 2?**
A dataset with a real hospital-outcome label instead of a diabetes proxy;
SHAP for true per-patient explanations; hyperparameter tuning with
cross-validation; a real MySQL ETL pipeline.

**29. How would you deploy this in a real organization?**
Behind an internal dashboard/API, with a clinical team validating the risk
thresholds before anyone acts on them, logging predictions for audit, and
monitoring for model drift over time — not as a fully automated decision-maker.

**30. How would you protect patient data?**
The source dataset is already anonymized with no PII. In a real deployment
I'd use role-based access control, encryption at rest/in transit, and
audit logging on the `risk_predictions` table — and I'd never put real
patient identifiers in a public GitHub repo (my synthetic `patient_id`
values are not real IDs).
