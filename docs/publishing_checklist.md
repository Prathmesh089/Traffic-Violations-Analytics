# Publishing Checklist — GitHub and LinkedIn

## Before pushing to GitHub

- [ ] Run `python src/run_pipeline.py` from the project root.
- [ ] Confirm the pipeline ends with `Pipeline finished`.
- [ ] Check `reports/figures/00_project_overview.png` and the other chart PNGs.
- [ ] Open `excel/Traffic_Analysis_Excel.xlsx` and review the Dashboard and Data_Quality sheets.
- [ ] Confirm `powerbi/violations.csv`, `powerbi/dim_date.csv` and `powerbi/measures.dax` are present.
- [ ] If an interactive Power BI report is created, save `powerbi/Traffic_Analysis.pbix` and add a real screenshot to the README.
- [ ] Review the README synthetic-data caveat and model limitations.
- [ ] Check `git status`, commit, and push the reviewed changes.

## Before posting on LinkedIn

- [ ] Use the draft in `docs/linkedin_project_post.md`.
- [ ] Attach `reports/figures/00_project_overview.png` or actual Power BI screenshots.
- [ ] Include the GitHub repository URL.
- [ ] Do not claim professional experience from a portfolio project.
- [ ] Do not present synthetic-data findings as real-world traffic facts.
