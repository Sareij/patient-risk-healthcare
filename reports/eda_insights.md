# EDA Insights

## 1. Age Distribution
QUESTION: What age range are most patients in this cohort?
OBSERVATION: Mean age 33.2, median 29.0, most patients between 21-40.
INTERPRETATION: The dataset skews toward younger adults; the model's applicability to elderly populations is limited.
ACTIONABLE INSIGHT: If deployed, validate model performance separately across age bands before trusting it for older patients.

## 2. Risk Category Distribution
QUESTION: How balanced are the two outcome classes?
OBSERVATION: 500 lower-risk vs 268 higher-risk (34.9% positive rate).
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
OBSERVATION: glucose (0.49), bmi (0.31), and age (0.24) show the strongest positive correlation with outcome among the raw features.
INTERPRETATION: These are the strongest linear associations in the data - real-world risk is multi-factorial and nonlinear, which is why tree-based models are also compared.
ACTIONABLE INSIGHT: Expect these three to dominate feature_importances_ in the Random Forest model (Phase 9-10) - verify this rather than assuming it.
