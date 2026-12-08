-- Business analysis queries (SQLite). Each block starts with '-- name:' and is loaded by src/utils.py

-- name: violations_by_type
-- question: Which violation types are most common, and what do they cost?
SELECT Violation_Type,
       COUNT(*) AS cases,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct,
       ROUND(AVG(Fine_Amount), 0) AS avg_fine,
       SUM(Fine_Amount) AS total_fine
FROM violations
GROUP BY Violation_Type
ORDER BY cases DESC;

-- name: violations_by_location
-- question: Which states record the most violations?
SELECT Location,
       COUNT(*) AS cases,
       ROUND(AVG(Fine_Amount), 0) AS avg_fine,
       ROUND(100.0 * SUM(Over_Speeding) / COUNT(*), 1) AS speeding_pct
FROM violations
GROUP BY Location
ORDER BY cases DESC;

-- name: location_rank
-- question: How concentrated are violations across states (cumulative share)?
WITH by_location AS (
    SELECT Location, COUNT(*) AS cases FROM violations GROUP BY Location
)
SELECT RANK() OVER (ORDER BY cases DESC) AS rank_no,
       Location,
       cases,
       ROUND(100.0 * SUM(cases) OVER (ORDER BY cases DESC) / SUM(cases) OVER (), 1) AS cumulative_share_pct
FROM by_location
ORDER BY rank_no;

-- name: violations_by_vehicle
-- question: Which vehicle types are involved most, and how fast do they go over the limit?
SELECT Vehicle_Type,
       COUNT(*) AS cases,
       ROUND(AVG(Fine_Amount), 0) AS avg_fine,
       ROUND(AVG(Speed_Diff), 1) AS avg_speed_diff
FROM violations
GROUP BY Vehicle_Type
ORDER BY cases DESC;

-- name: violations_by_hour
-- question: At which hours do violations peak?
SELECT Hour, COUNT(*) AS cases
FROM violations
GROUP BY Hour
ORDER BY Hour;

-- name: day_vs_night
-- question: Do day and night differ in volume or fine size?
SELECT Time_Period, COUNT(*) AS cases, ROUND(AVG(Fine_Amount), 0) AS avg_fine
FROM violations
GROUP BY Time_Period;

-- name: monthly_running_total
-- question: How do violations trend month to month?
WITH monthly AS (
    SELECT strftime('%Y-%m', Date) AS month, COUNT(*) AS cases, SUM(Fine_Amount) AS total_fine
    FROM violations
    GROUP BY month
)
SELECT month,
       cases,
       total_fine,
       SUM(cases) OVER (ORDER BY month) AS running_total,
       cases - LAG(cases) OVER (ORDER BY month) AS change_vs_prev_month
FROM monthly
ORDER BY month;

-- name: yearly_trend
-- question: How do volume and fines change by year?
SELECT strftime('%Y', Date) AS year, COUNT(*) AS cases, SUM(Fine_Amount) AS total_fine
FROM violations
GROUP BY year
ORDER BY year;

-- name: age_gender
-- question: Who commits violations: which age and gender groups?
SELECT Age_Group,
       Driver_Gender,
       COUNT(*) AS cases,
       ROUND(100.0 * AVG(Repeat_Offender), 1) AS repeat_pct
FROM violations
GROUP BY Age_Group, Driver_Gender
ORDER BY Age_Group, Driver_Gender;

-- name: payment_status
-- question: How much fine money is unpaid, by violation type?
SELECT Violation_Type,
       ROUND(100.0 * SUM(CASE WHEN Fine_Paid = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS paid_pct,
       SUM(CASE WHEN Fine_Paid = 'No' THEN Fine_Amount ELSE 0 END) AS unpaid_amount
FROM violations
GROUP BY Violation_Type
ORDER BY unpaid_amount DESC;

-- name: agency_performance
-- question: Which issuing agencies collect the most fines?
SELECT Issuing_Agency,
       COUNT(*) AS cases,
       ROUND(100.0 * SUM(CASE WHEN Fine_Paid = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS paid_pct,
       ROUND(AVG(Fine_Amount), 0) AS avg_fine
FROM violations
GROUP BY Issuing_Agency
ORDER BY cases DESC;

-- name: top_violation_per_vehicle
-- question: What is the most common violation for each vehicle type?
WITH counts AS (
    SELECT Vehicle_Type, Violation_Type, COUNT(*) AS cases
    FROM violations
    GROUP BY Vehicle_Type, Violation_Type
),
ranked AS (
    SELECT *, RANK() OVER (PARTITION BY Vehicle_Type ORDER BY cases DESC) AS rnk
    FROM counts
)
SELECT Vehicle_Type, Violation_Type, cases
FROM ranked
WHERE rnk = 1
ORDER BY Vehicle_Type;

-- name: high_risk_segments
-- question: Which vehicle and time-of-day combinations carry the most risk?
SELECT Vehicle_Type,
       Time_Period,
       COUNT(*) AS cases,
       ROUND(AVG(Fine_Amount), 0) AS avg_fine,
       ROUND(100.0 * AVG(Over_Speeding), 1) AS speeding_pct,
       ROUND(100.0 * AVG(Repeat_Offender), 1) AS repeat_pct
FROM violations
GROUP BY Vehicle_Type, Time_Period
ORDER BY cases DESC;

-- name: speeding_bands
-- question: How severe is over-speeding?
SELECT CASE WHEN Speed_Diff <= 0 THEN '1. Within limit'
            WHEN Speed_Diff <= 20 THEN '2. 1-20 over'
            WHEN Speed_Diff <= 40 THEN '3. 21-40 over'
            ELSE '4. 41+ over' END AS speed_band,
       COUNT(*) AS cases,
       ROUND(AVG(Fine_Amount), 0) AS avg_fine
FROM violations
GROUP BY speed_band
ORDER BY speed_band;

-- name: alcohol_vs_breathalyzer
-- question: Does the breathalyzer result agree with the alcohol level?
SELECT Breathalyzer_Result,
       COUNT(*) AS cases,
       ROUND(AVG(Alcohol_Level), 3) AS avg_alcohol,
       SUM(CASE WHEN Alcohol_Level >= 0.08 THEN 1 ELSE 0 END) AS high_alcohol_cases
FROM violations
GROUP BY Breathalyzer_Result;

-- name: weather_road
-- question: Do weather and road conditions change violation counts?
SELECT Weather_Condition, Road_Condition, COUNT(*) AS cases
FROM violations
GROUP BY Weather_Condition, Road_Condition
ORDER BY cases DESC;

-- name: repeat_offender_profile
-- question: Do drivers with more prior violations pay larger fines?
SELECT Previous_Violations,
       COUNT(*) AS cases,
       ROUND(AVG(Fine_Amount), 0) AS avg_fine,
       ROUND(AVG(Penalty_Points), 2) AS avg_points
FROM violations
GROUP BY Previous_Violations
ORDER BY Previous_Violations;
