# Power BI Dashboard Build Guide

This repository includes Power BI-ready CSV exports, a date dimension, and DAX measures. It does **not** include a `.pbix` file; create and save the interactive report in Power BI Desktop after importing the files.

## 1. Load the data

1. Open Power BI Desktop.
2. Select **Home → Get data → Text/CSV**.
3. Import `powerbi/violations.csv` and `powerbi/dim_date.csv`.
4. Set both `Date` columns to the **Date** data type.
5. Confirm numeric fields (fine amount, speeds, hour, flags) are numeric and not text.

## 2. Create the model

- Create a one-to-many relationship from `dim_date[Date]` to `violations[Date]`.
- Use single-direction filtering from `dim_date` to `violations`.
- Mark `dim_date` as the date table using `dim_date[Date]`.
- Sort `dim_date[Month]` by `dim_date[Month_Number]`.
- Add the measures from `powerbi/measures.dax` to the `violations` table.

## 3. Recommended report pages

### Page 1 — Executive overview

- KPI cards: Total Violations, Total Fines, Average Fine, Paid Records %, Over Speeding %, Repeat Offender %.
- Bar chart: Violation Type by Total Violations.
- Column chart: Vehicle Type by Total Violations.
- Bar chart: Location by Total Violations.
- Slicers: Year, Violation Type, Vehicle Type, Location.

### Page 2 — When violations were recorded

- Line chart: Hour by Total Violations.
- Line chart: Year/Month by Total Violations.
- Matrix heatmap: Day Name (rows) by Hour (columns), conditional formatting by Total Violations.
- Donut chart: Time Period.

### Page 3 — Fine collection and driver profile

- Column chart: Age Group by Total Violations, legend Driver Gender.
- Donut chart: Fine Paid by record count.
- Bar chart: Violation Type by Unpaid Fine Amount.
- Column chart: Issuing Agency by Paid Records %.
- Scatter chart: Speed Limit vs Recorded Speed.

### Page 4 — Data quality

- KPI cards: Records Needing Review, Records Needing Review %, Future-Dated Records.
- KPI cards: Payment Status Consistency %, Breathalyzer Consistency %.
- Bar chart: Data_Quality_Issue_Count by count of Violation_ID.
- Table: Violation_ID, Date, Fine_Paid, Payment_Method, Breathalyzer_Result, Alcohol_Level, and quality flags.
- Add a page note that the flags identify records for review; they do not automatically correct source values.

## 4. Finish and save

- Use a consistent theme, align visuals, label units, and add a source/data-caveat note.
- Save the report as `powerbi/Traffic_Analysis.pbix`.
- Do not publish the report as evidence of real Indian traffic patterns: the source dataset appears synthetic and contains future dates and internal inconsistencies.
