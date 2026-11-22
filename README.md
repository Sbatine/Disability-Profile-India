# Disability Profile of Indian States: Types of Disability and Links to Education and Work

## Project overview
This project uses India's Census 2011 C-21 workbook to describe disability categories across States and Union Territories and applies an exploratory unsupervised machine-learning method (K-means clustering) to group state/UT profiles by the composition of disability types.

## Research questions
1. Which disability categories account for the largest recorded counts in the C-21 table?
2. Which States/UTs have the largest absolute counts?
3. Do States/UTs form distinguishable groups when compared by the proportions of disability categories?

## Dataset and important limitation
The supplied C-21 table is titled *Disabled Population by Type of Disability, Marital Status, Age and Sex*. It contains disability type, age, sex and marital status. It does **not** contain education or employment outcome variables. Therefore this project does not claim to model school attendance, educational attainment, employment or unemployment. To add those analyses, download and merge the matching official Census tables:
- C-29: education level by disability type and sex — https://censusindia.gov.in/nada/index.php/catalog/2255
- C-22: educational attendance among ages 5–19 — https://censusindia.gov.in/census.website/en/data/tables
- C-23: main workers, marginal workers and non-workers by disability type — https://censusindia.gov.in/nada/index.php/catalog/2251

## Machine-learning method
- Unit of analysis: one record per State/UT (district code 000).
- Features: each disability category's share of the State/UT's total disabled population.
- Preprocessing: standardisation with `StandardScaler`.
- Model: K-means clustering, tested for k=2, 3, 4, 5 and 6.
- Validation: silhouette coefficient; this measures separation/cohesion, not predictive accuracy.
- PCA is used only to display the profiles in two dimensions.

## Run locally
```bash
pip install pandas openpyxl matplotlib scikit-learn
python disability_ml.py DDW-0000C-21.xlsx --out results
```

## Output files
- `state_disability_profile.csv`
- `state_disability_clusters.csv`
- `national_disability_types.csv`
- `model_validation_scores.csv`
- `national_disability_types.png`
- `top_states.png`
- `silhouette_comparison.png`
- `cluster_pca.png`

## Reproducibility
The script fixes `random_state=42` and uses 20 K-means initialisations. Results are written to the output directory. The supplied Excel workbook should be placed in the same folder or its path passed as the first argument.

## Interpretation caution
The dataset contains only 35 State/UT observations, and silhouette scores may be low. Clusters are exploratory groupings, not official categories or evidence of causal relationships. Absolute counts are not prevalence rates; population denominators are needed for prevalence comparisons.
