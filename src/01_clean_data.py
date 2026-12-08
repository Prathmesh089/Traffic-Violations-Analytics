# ======================================================================
# STEP 1 - DATA CLEANING & FEATURE ENGINEERING
#
# Tool: Python (pandas)
# Input : data/raw/Indian_Traffic_Violations.csv
# Output: data/processed/traffic_cleaned.csv
# What it does: loads the raw file, checks quality, fixes data types,
# and creates new columns (hour, age group, speed difference, etc.) used by later steps.
# ======================================================================

# Make the src/ folder importable so 'from utils import ...' works
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

# Libraries and shared helpers
import numpy as np
import pandas as pd
from utils import RAW, PROCESSED, show

# Load the raw CSV.
# keep_default_na=False: the text 'N/A' in Helmet_Worn / Seatbelt_Worn means
# 'Not Applicable' (e.g. car drivers need no helmet) - it is NOT a missing value.
raw = pd.read_csv(RAW / 'Indian_Traffic_Violations.csv', keep_default_na=False, na_values=[''])
print('Rows, columns:', raw.shape)
show(raw.head())

# Profile the data: data types, missing values, distinct values and duplicate IDs.
profile = pd.DataFrame({'dtype': raw.dtypes.astype(str), 'nulls': raw.isna().sum(), 'unique': raw.nunique()})
show(profile)
print('Duplicate IDs:', raw['Violation_ID'].duplicated().sum())

# Summary statistics of the numeric columns - look for impossible values or outliers.
show(raw[['Fine_Amount', 'Driver_Age', 'Alcohol_Level', 'Speed_Limit', 'Recorded_Speed', 'Penalty_Points']].describe().round(2))

# Clean the data:
# - drop 'Comments' (25% blank free text, not useful for analysis)
# - rename 'N/A' to 'Not Applicable'
# - convert Date / Time text into proper formats
df = raw.drop(columns=['Comments']).copy()
for column in ['Helmet_Worn', 'Seatbelt_Worn']:
    df[column] = df[column].replace('N/A', 'Not Applicable')
df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%Y')
df['Time'] = pd.to_datetime(df['Time'], format='%H:%M').dt.strftime('%H:%M')
print('Date range:', df['Date'].min().date(), 'to', df['Date'].max().date())

# Feature engineering - create columns that make analysis easier:
# Hour, Day/Night, weekday, month, year, age group, speed above limit,
# repeat-offender flag and vehicle age.
df['Hour'] = df['Time'].str[:2].astype(int)
df['Time_Period'] = np.where(df['Hour'].between(6, 17), 'Day', 'Night')
df['Day'] = df['Date'].dt.day_name()
df['Month'] = df['Date'].dt.strftime('%Y-%m')
df['Year'] = df['Date'].dt.year
df['Age_Group'] = pd.cut(df['Driver_Age'], bins=[17, 25, 35, 45, 60, 100], labels=['18-25', '26-35', '36-45', '46-60', '60+']).astype(str)
df['Speed_Diff'] = df['Recorded_Speed'] - df['Speed_Limit']
df['Over_Speeding'] = (df['Speed_Diff'] > 0).astype(int)
df['Repeat_Offender'] = (df['Previous_Violations'] > 0).astype(int)
df['Vehicle_Age'] = df['Year'] - df['Vehicle_Model_Year']

# Data-quality flags: retain questionable source values and flag them for review.
# The raw CSV is never overwritten; these flags make anomalies visible downstream.
as_of_date = pd.Timestamp.today().normalize()
df['Is_Future_Dated'] = (df['Date'] > as_of_date).astype(int)
df['Payment_Status_Consistent'] = (
    ((df['Fine_Paid'] == 'Yes') & (df['Payment_Method'] != 'Not Paid')) |
    ((df['Fine_Paid'] == 'No') & (df['Payment_Method'] == 'Not Paid'))
).astype(int)
df['Breathalyzer_Consistent'] = ~(
    ((df['Breathalyzer_Result'] == 'Negative') & (df['Alcohol_Level'] >= 0.08)) |
    ((df['Breathalyzer_Result'] == 'Positive') & (df['Alcohol_Level'] < 0.03))
)
df['Breathalyzer_Consistent'] = df['Breathalyzer_Consistent'].astype(int)
df['Vehicle_Model_Year_Valid'] = (df['Vehicle_Age'] >= 0).astype(int)
df['Driver_Age_Valid'] = df['Driver_Age'].between(18, 100).astype(int)
quality_flags = [
    'Is_Future_Dated', 'Payment_Status_Consistent',
    'Breathalyzer_Consistent', 'Vehicle_Model_Year_Valid', 'Driver_Age_Valid'
]
df['Data_Quality_Issue_Count'] = (1 - df[quality_flags]).sum(axis=1)
df['Needs_Data_Quality_Review'] = (df['Data_Quality_Issue_Count'] > 0).astype(int)

show(df[['Hour', 'Time_Period', 'Day', 'Age_Group', 'Speed_Diff', 'Over_Speeding',
         'Repeat_Offender', 'Vehicle_Age', *quality_flags,
         'Data_Quality_Issue_Count']].head())

# Save the cleaned data (dates as YYYY-MM-DD so SQL and Power BI read them correctly).
df['Date'] = df['Date'].dt.strftime('%Y-%m-%d')
df.to_csv(PROCESSED / 'traffic_cleaned.csv', index=False)
print('Saved', df.shape, 'to', PROCESSED / 'traffic_cleaned.csv')
