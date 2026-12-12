# Traffic Violations Analytics

**End-to-End Data Analytics Project | Python • SQL • Excel • Power BI**

An end-to-end analytics project exploring 4,000 traffic-violation records through data cleaning, SQL-based business analysis, statistical testing, machine-learning evaluation and report preparation.

### Key Deliverables

- Python-based data cleaning and analysis pipeline
- SQL database with 17 business analysis queries
- Excel dashboard and data-quality report
- 20 analytical visualizations
- Power BI-ready datasets and DAX measures
- Statistical tests and classification model comparison

**Technical Skills:** Python, Pandas, NumPy, SQL, SQLite, Excel, Power BI, Matplotlib, Seaborn, SciPy and Scikit-learn.

> **Dataset limitation:** The supplied dataset appears synthetic and contains inconsistencies. Findings describe this dataset only; they must not be interpreted as actual Indian traffic statistics or used for operational decisions.

## Project snapshot

![Traffic Violations Analytics project overview](reports/figures/00_project_overview.png)

## Business questions

- Which violation categories and vehicle types appear most often in the file?
- How do recorded cases and fine amounts vary by location and hour?
- What share of fine records are marked paid or unpaid?
- Which source-data fields are internally inconsistent and need review?
- Do pre-payment attributes help identify unpaid fines better than a simple baseline?

## Tools and skills

| Tool                 | How it is used                                                                                     |
| -------------------- | -------------------------------------------------------------------------------------------------- |
| Python               | Reproducible pipeline and analysis                                                                 |
| Pandas / NumPy       | Data cleaning, profiling and feature engineering                                                   |
| SQLite / SQL         | Schema, constraints, data-quality queries, aggregations, CTEs, window functions and Power BI views |
| Matplotlib / Seaborn | 19+ analytical charts and model evaluation visuals                                                 |
| SciPy                | Chi-square, ANOVA and binomial hypothesis tests                                                    |
| Scikit-learn         | Baseline comparison and exploratory classification                                                 |
| Excel / openpyxl     | Formula-driven workbook, dashboard and data-quality sheet                                          |
| Power BI             | CSV model exports, date dimension, DAX measures and dashboard build guide                          |
| VS Code / Git        | Development and version control                                                                    |

## Workflow

1. **Profile and clean:** read the raw CSV, inspect missing values and duplicates, parse date/time fields, and create analysis features. The raw source file is not overwritten.
2. **Flag data-quality issues:** add explicit flags for future-dated records, payment-status conflicts, breathalyzer contradictions, invalid vehicle model years and out-of-range driver ages. Questionable values are retained for review rather than silently corrected.
3. **Load to SQLite:** create a relational table with a primary key, checks and indexes.
4. **Analyze with SQL:** run 17 named business queries using aggregations, CTEs, ranking and window functions.
5. **Visualize:** generate charts for violation types, locations, vehicles, hourly patterns, age groups, payment status, speeding and data relationships.
6. **Test statistically:** run exploratory chi-square, one-way ANOVA and binomial tests.
7. **Evaluate a model carefully:** compare a majority-class baseline, logistic regression and random forest for unpaid-fine classification. `Fine_Paid` and `Payment_Method` are excluded from model inputs to avoid direct target leakage. Results are evaluated with accuracy, balanced accuracy, precision, recall, F1 and ROC AUC.
8. **Export reports:** create a formula-driven Excel workbook and Power BI-ready fact/date CSVs with DAX measures.

## Selected findings from this file

| Measure                                                    |      Result |
| ---------------------------------------------------------- | ----------: |
| Records                                                    |       4,000 |
| Total fine amount                                          | ₹10,119,285 |
| Average fine                                               |      ₹2,530 |
| Records marked paid                                        |       49.3% |
| Records above recorded speed limit                         |       59.0% |
| Records with prior violations                              |       82.9% |
| Records flagged for at least one implemented quality check |       3,094 |

The most frequent category in this file is **Drunk Driving** (488 records). The most frequent recorded hour is **08:00**. The 3,094 review count reflects the date this packaged pipeline was run and can change because future-date flags are recalculated at runtime. These are descriptive results from this particular file, not evidence of real-world prevalence.

## Data-quality review

The pipeline preserves source values and writes review flags rather than guessing corrections. Examples found in the supplied file:

- Dates extend from 2023 to December 2033; records later than the pipeline run date are flagged.
- `Fine_Paid` and `Payment_Method` disagree in many records.
- Some negative breathalyzer results are paired with alcohol levels at or above 0.08, and some positive results are paired with very low alcohol levels.
- Some helmet values conflict with vehicle type, and some recorded speeds are more than twice the stated speed limit.
- Category distributions are unusually even, which further supports treating this as a synthetic or demonstration dataset.

See `reports/tables/data_quality_summary.csv`, `reports/tables/null_check.csv`, `docs/data_dictionary.md` and the Excel `Data_Quality` sheet.

## Classification experiment and limitations

The target is **unpaid fine** (`Fine_Paid = No`). Only attributes available before payment are used as model inputs; payment outcome fields are excluded. On the fixed stratified 80/20 holdout split (random state 42), the majority baseline achieves **50.7% accuracy** and **0.500 ROC AUC**, logistic regression achieves **48.9% accuracy** and **0.510 ROC AUC**, and random forest achieves **50.6% accuracy** and **0.499 ROC AUC**. All three models perform close to chance and do not provide a useful operational prediction signal. The full metrics and confusion matrix are saved in `reports/tables/model_metrics.csv` and `reports/figures/19_unpaid_fine_confusion_matrix.png`.

This is an example of evaluating a model honestly—not a claim that the project produces a deployable prediction system. The synthetic nature and data-quality issues limit any generalization.

## Repository structure

```text
Traffic-Violations-Analytics-VSCode/
├── data/
│   ├── raw/                 # Original CSV; do not edit
│   ├── processed/           # Cleaned data + quality flags
│   └── database/            # SQLite database created by the pipeline
├── sql/                     # Schema, quality checks, business queries, BI views
├── src/                     # Python pipeline and Excel report builder
├── reports/
│   ├── figures/             # PNG charts and project overview image
│   ├── tables/              # SQL outputs, tests and model metrics
│   └── insights_summary.md
├── excel/                   # Formula-driven Excel dashboard/workbook
├── powerbi/                 # CSV exports, date dimension, DAX and build guide
├── docs/                    # Data dictionary and publishing notes
├── requirements.txt
└── README.md
```

## Run the project in VS Code

**Requirements:** Python 3.10 or later.

### 1. Clone the repository

```bash
git clone https://github.com/Prathmesh089/Traffic-Violations-Analytics.git
cd Traffic-Violations-Analytics
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the full pipeline

From the project root:

```bash
python src/run_pipeline.py
```

The pipeline regenerates the cleaned CSV, SQLite database, SQL result tables, chart images, model metrics, Excel workbook and Power BI CSV exports.

## Excel and Power BI deliverables

- Open `excel/Traffic_Analysis_Excel.xlsx` in Microsoft Excel. It includes an overview dashboard, findings, analysis sheets and a `Data_Quality` review sheet.
- The repository contains Power BI-ready `powerbi/violations.csv`, `powerbi/dim_date.csv`, `powerbi/measures.dax` and `powerbi/dashboard_guide.md`.
- **A finished `.pbix` file is not included.** Build and save the interactive report in Power BI Desktop by following the guide.

## Screenshots

### Violation categories

![Violations by type](reports/figures/01_violations_by_type.png)

### Hourly pattern

![Violations by hour](reports/figures/05_violations_by_hour.png)

### Weekday and hour heatmap

![Day and hour heatmap](reports/figures/06_day_hour_heatmap.png)

### Fine payment analysis

![Fine payment status](reports/figures/11_fine_paid_share.png)

### Model evaluation

![Model comparison](reports/figures/18_model_comparison.png)

### Unpaid-fine model confusion matrix

![Unpaid-fine confusion matrix](reports/figures/19_unpaid_fine_confusion_matrix.png)

## Publishing assets

- LinkedIn post draft: `docs/linkedin_project_post.md`
- Publishing checklist: `docs/publishing_checklist.md`
- Data dictionary: `docs/data_dictionary.md`

## Author

**Prathmesh Patil**  
GitHub: [Prathmesh089](https://github.com/Prathmesh089)

Project repository: [Traffic-Violations-Analytics](https://github.com/Prathmesh089/Traffic-Violations-Analytics)

## Power BI Dashboard

The interactive Power BI dashboard provides insights into traffic violations, fine amounts, payment methods, and violation locations.

![Traffic Violations Power BI Dashboard](reports/figures/Traffic_Violations_Dashboard.png)
