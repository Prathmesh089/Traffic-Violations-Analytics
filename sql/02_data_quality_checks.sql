-- name: data_quality_summary
-- question: Is the data complete, unique and internally consistent?
SELECT 'Total records' AS check_name, COUNT(*) AS issue_count, 'Rows loaded into violations' AS note FROM violations
UNION ALL
SELECT 'Duplicate Violation_ID', COUNT(*) - COUNT(DISTINCT Violation_ID), 'Should be 0' FROM violations
UNION ALL
SELECT 'Records dated in the future', COUNT(*), 'Dates run past today: dataset looks synthetic' FROM violations WHERE Date > date('now')
UNION ALL
SELECT 'Negative breathalyzer but alcohol >= 0.08', COUNT(*), 'Result contradicts alcohol level' FROM violations WHERE Breathalyzer_Result = 'Negative' AND Alcohol_Level >= 0.08
UNION ALL
SELECT 'Positive breathalyzer but alcohol < 0.03', COUNT(*), 'Result contradicts alcohol level' FROM violations WHERE Breathalyzer_Result = 'Positive' AND Alcohol_Level < 0.03
UNION ALL
SELECT 'Fine paid = Yes but payment method = Not Paid', COUNT(*), 'Payment fields contradict each other' FROM violations WHERE Fine_Paid = 'Yes' AND Payment_Method = 'Not Paid'
UNION ALL
SELECT 'Fine paid = No but payment method recorded', COUNT(*), 'Payment fields contradict each other' FROM violations WHERE Fine_Paid = 'No' AND Payment_Method <> 'Not Paid'
UNION ALL
SELECT 'Helmet Not Applicable for Bike/Scooter', COUNT(*), 'Helmet field should apply to two-wheelers' FROM violations WHERE Vehicle_Type IN ('Bike', 'Scooter') AND Helmet_Worn = 'Not Applicable'
UNION ALL
SELECT 'Helmet recorded for Car/Bus/Truck', COUNT(*), 'Helmet field should not apply' FROM violations WHERE Vehicle_Type IN ('Car', 'Bus', 'Truck') AND Helmet_Worn <> 'Not Applicable'
UNION ALL
SELECT 'Recorded speed above twice the limit', COUNT(*), 'Possible measurement error' FROM violations WHERE Recorded_Speed > 2 * Speed_Limit
UNION ALL
SELECT 'Vehicle model year after violation year', COUNT(*), 'Impossible vehicle age' FROM violations WHERE Vehicle_Model_Year_Valid = 0
UNION ALL
SELECT 'Driver age outside 18-100', COUNT(*), 'Review age values outside expected range' FROM violations WHERE Driver_Age_Valid = 0
UNION ALL
SELECT 'Records requiring quality review', COUNT(*), 'At least one source-data anomaly flag is set' FROM violations WHERE Needs_Data_Quality_Review = 1;

-- name: null_check
-- question: Which columns contain missing values?
SELECT 'Alcohol_Level' AS column_name, SUM(Alcohol_Level IS NULL) AS null_count FROM violations
UNION ALL SELECT 'Driver_Age', SUM(Driver_Age IS NULL) FROM violations
UNION ALL SELECT 'Fine_Amount', SUM(Fine_Amount IS NULL) FROM violations
UNION ALL SELECT 'Location', SUM(Location IS NULL) FROM violations
UNION ALL SELECT 'Speed_Limit', SUM(Speed_Limit IS NULL) FROM violations
UNION ALL SELECT 'Recorded_Speed', SUM(Recorded_Speed IS NULL) FROM violations;

-- name: category_values
-- question: What categories does each key field contain?
SELECT 'Violation_Type' AS field, COUNT(DISTINCT Violation_Type) AS distinct_values FROM violations
UNION ALL SELECT 'Location', COUNT(DISTINCT Location) FROM violations
UNION ALL SELECT 'Vehicle_Type', COUNT(DISTINCT Vehicle_Type) FROM violations
UNION ALL SELECT 'Issuing_Agency', COUNT(DISTINCT Issuing_Agency) FROM violations
UNION ALL SELECT 'Payment_Method', COUNT(DISTINCT Payment_Method) FROM violations;
