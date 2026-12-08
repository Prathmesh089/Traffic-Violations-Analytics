DROP VIEW IF EXISTS vw_powerbi_violations;
DROP VIEW IF EXISTS vw_kpi_summary;
DROP TABLE IF EXISTS dim_date;

CREATE VIEW vw_powerbi_violations AS
SELECT Violation_ID, Violation_Type, Fine_Amount, Location, Date, Time, Hour, Time_Period, Day,
       Vehicle_Type, Driver_Age, Age_Group, Driver_Gender, License_Type, Penalty_Points,
       Weather_Condition, Road_Condition, Issuing_Agency, Helmet_Worn, Seatbelt_Worn,
       Speed_Limit, Recorded_Speed, Speed_Diff, Over_Speeding, Alcohol_Level, Breathalyzer_Result,
       Towed, Fine_Paid, Payment_Method, Court_Appearance_Required, Previous_Violations, Repeat_Offender,
       Is_Future_Dated, Payment_Status_Consistent, Breathalyzer_Consistent,
       Vehicle_Model_Year_Valid, Driver_Age_Valid, Data_Quality_Issue_Count,
       Needs_Data_Quality_Review
FROM violations;

CREATE VIEW vw_kpi_summary AS
SELECT COUNT(*) AS total_violations,
       SUM(Fine_Amount) AS total_fines,
       ROUND(AVG(Fine_Amount), 0) AS avg_fine,
       ROUND(100.0 * SUM(CASE WHEN Fine_Paid = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS paid_records_pct,
       ROUND(100.0 * AVG(Over_Speeding), 1) AS over_speeding_pct,
       ROUND(100.0 * AVG(Repeat_Offender), 1) AS repeat_offender_pct,
       ROUND(100.0 * SUM(CASE WHEN Time_Period = 'Night' THEN 1 ELSE 0 END) / COUNT(*), 1) AS night_pct
FROM violations;

CREATE TABLE dim_date AS
WITH RECURSIVE calendar(Date) AS (
    SELECT (SELECT MIN(Date) FROM violations)
    UNION ALL
    SELECT date(Date, '+1 day') FROM calendar WHERE Date < (SELECT MAX(Date) FROM violations)
)
SELECT Date,
       CAST(strftime('%Y', Date) AS INTEGER) AS Year,
       CAST(strftime('%m', Date) AS INTEGER) AS Month_Number,
       CASE strftime('%m', Date) WHEN '01' THEN 'Jan' WHEN '02' THEN 'Feb' WHEN '03' THEN 'Mar' WHEN '04' THEN 'Apr'
            WHEN '05' THEN 'May' WHEN '06' THEN 'Jun' WHEN '07' THEN 'Jul' WHEN '08' THEN 'Aug'
            WHEN '09' THEN 'Sep' WHEN '10' THEN 'Oct' WHEN '11' THEN 'Nov' ELSE 'Dec' END AS Month,
       'Q' || ((CAST(strftime('%m', Date) AS INTEGER) + 2) / 3) AS Quarter,
       CASE strftime('%w', Date) WHEN '0' THEN 'Sunday' WHEN '1' THEN 'Monday' WHEN '2' THEN 'Tuesday'
            WHEN '3' THEN 'Wednesday' WHEN '4' THEN 'Thursday' WHEN '5' THEN 'Friday' ELSE 'Saturday' END AS Day_Name,
       CASE WHEN strftime('%w', Date) IN ('0', '6') THEN 'Weekend' ELSE 'Weekday' END AS Day_Type
FROM calendar;
