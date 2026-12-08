# LinkedIn project post draft

I’m sharing an end-to-end **Traffic Violations Analytics** portfolio project built with Python, SQL, Excel and Power BI-ready reporting.

The project demonstrates a complete analytics workflow on a 4,000-row traffic-violation dataset:

- Cleaned and transformed data using Python (Pandas and NumPy)
- Built a SQLite database and wrote SQL analysis using aggregations, CTEs, window functions and views
- Created visual reports with Matplotlib and Seaborn
- Performed exploratory statistical tests
- Built a formula-driven Excel workbook with dashboard and data-quality review sheets
- Prepared Power BI fact/date tables and DAX measures
- Compared classification models against a simple baseline while checking for target leakage

One important learning was that data quality matters as much as visualizations. The supplied dataset contains future dates and inconsistent payment and breathalyzer fields. I preserved the source values, added quality flags and documented why the findings should not be interpreted as real-world traffic statistics. The classification experiment also showed no useful predictive signal, which I reported rather than overstating model performance.

**Tech stack:** Python | Pandas | NumPy | SQL | SQLite | Excel | Matplotlib | Seaborn | SciPy | Scikit-learn | Power BI

GitHub repository: https://github.com/Prathmesh089/Traffic-Analysis-VSCode

I’d appreciate feedback and suggestions for improving the analysis and reporting.

#DataAnalytics #Python #SQL #Excel #PowerBI #Pandas #DataVisualization #PortfolioProject

---

**Before posting:** Attach `reports/figures/00_project_overview.png` as the main visual and, if useful, one or two chart screenshots from `reports/figures/`. Do not describe the supplied dataset as verified real Indian traffic data. If you create an interactive `.pbix` later, add a screenshot of the actual Power BI report rather than implying the static PNG is an interactive dashboard.
