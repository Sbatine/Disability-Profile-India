Disability Profile of Indian States: Types of Disability and Links to Education and Work
Reproducibility package for the Census of India 2011 research report by Shelton Rogerio Batine (Computer Science, Ramanujan College).
Research scope
- C-21: national descriptive analysis of eight disability categories across 35 State/UT aggregate records; standardised category shares; K-means clustering (k=2–6), 30-seed stability checks, Ward comparison, adjusted Rand index (ARI), and PCA visualisation.
- C-29 and C-23: descriptive case study for Uttar Pradesh only (State code 09). These tables have five broad disability groupings and a Total-row denominator of 3,453,369. C-21 reports 4,157,514 for Uttar Pradesh. These table totals are not interchangeable and must not be merged.
All counts refer to Census 2011. Counts are not prevalence rates. C-29/C-23 are Uttar Pradesh-only and do not support national education/employment correlations or causal claims.
Project structure
Disability_Profile_Project/
├── data/                         # Original and converted Census workbooks
├── report/                       # Journal-format PDF
├── outputs/                      # Generated CSV tables and figures
├── reproduce_analysis.py         # C-21 clustering + C-29/C-23 extracts
├── generate_charts.py            # Seven report figures
├── run_project.py                # One-command runner
├── requirements.txt
└── README.md
Run locally
Python 3.10 or newer is recommended.
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run_project.py
The runner reads the three .xlsx files in data/, then writes tables to outputs/ and seven PNG charts to outputs/charts/.
Main outputs
- india_disability_categories.csv
- top10_state_counts.csv
- state_category_shares.csv
- cluster_membership.csv, cluster_profiles.csv
- elbow_inertia.csv, silhouette_scores.csv, stability.csv, method_comparison.csv
- C29_education_UP.csv, C23_work_UP.csv
- pca_coordinates.csv, C23_work_shares_by_disability_UP.csv
- Seven PNG figures in outputs/charts/
Method notes
For each State/UT, category share = category count / total disabled population in the C-21 State/UT row. The eight shares are z-score standardised before Euclidean-distance clustering. PCA is used for visualisation only; it is not used to fit K-means. K-means k=6 is retained to match the exploratory report, not because the separation is strong. Silhouette is a cohesion/separation diagnostic, not classification accuracy. Ward hierarchical clustering is the alternative method.
Data dictionary
- state_code: Census State/UT code (identifier; not a measurement).
- state: State/UT name.
- disabled_total: persons in the C-21 aggregate Total row.
- Disability category columns: persons in each C-21 disability category.
- Category shares: proportion of the C-21 disabled-person total (0–1).
- C-29 disabled_persons: persons in an education category; C-23 worker columns: persons in work-status categories.
Missing required C-21 category counts or non-positive denominators cause the analysis to fail rather than being silently imputed. Outliers are not deleted automatically. The Census vintage is 2011; results must not be presented as current estimates.
Source files and academic integrity
The included workbooks are the Census 2011 tables used for this analysis. Check the original Census catalogue terms and your institution's data-sharing rules before making source workbooks public. If necessary, remove data/ from a public repository and explain how authorised users can obtain the source tables.

AI tools were used to support report organisation/editing and development/debugging of parts of the analysis code. The author remains responsible for checking all data, outputs, interpretations and compliance with the institution's academic-integrity policy.
