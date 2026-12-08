# ======================================================================
# STEP 3 - EXPLORATORY DATA ANALYSIS (CHARTS)
#
# Tool: Python (matplotlib, seaborn)
# Input : database + SQL result tables from step 2
# Output: PNG charts in reports/figures/
# What it does: draws charts for violation types, locations, vehicles, time patterns,
# drivers, fines/payment, speeding, alcohol and weather.
# ======================================================================

# Make the src/ folder importable so 'from utils import ...' works
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

# Libraries and shared helpers
import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from utils import DB_PATH, TABLE_DIR, save_fig, show

# Load the data from the database, and load the SQL result tables saved in step 2.
conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query('SELECT * FROM violations', conn)
conn.close()
tables = {path.stem: pd.read_csv(path) for path in TABLE_DIR.glob('*.csv')}
print(df.shape, len(tables), 'result tables loaded')

# Chart 1: number of violations by type.
vt = tables['violations_by_type'].sort_values('cases')
plt.barh(vt['Violation_Type'], vt['cases'], color='steelblue')
plt.title('Violations by Type')
plt.xlabel('Cases')
save_fig('01_violations_by_type')
plt.close()

# Chart 2: average fine by violation type.
vt = tables['violations_by_type'].sort_values('avg_fine')
plt.barh(vt['Violation_Type'], vt['avg_fine'], color='indianred')
plt.title('Average Fine by Violation Type (Rs)')
plt.xlabel('Average fine')
save_fig('02_avg_fine_by_type')
plt.close()

# Chart 3: violations by state (location).
sns.barplot(data=tables['violations_by_location'], x='cases', y='Location', color='teal')
plt.title('Violations by Location')
save_fig('03_violations_by_location')
plt.close()

# Chart 4: violations by vehicle type.
sns.barplot(data=tables['violations_by_vehicle'], x='cases', y='Vehicle_Type', color='slateblue')
plt.title('Violations by Vehicle Type')
save_fig('04_violations_by_vehicle')
plt.close()

# Chart 5: violations by hour of day (dashed line = average) to find peak hours.
hour = tables['violations_by_hour']
plt.plot(hour['Hour'], hour['cases'], marker='o')
plt.axhline(hour['cases'].mean(), ls='--', c='grey', label='average')
plt.xticks(range(24))
plt.xlabel('Hour')
plt.ylabel('Cases')
plt.title('Violations by Hour of Day')
plt.legend()
save_fig('05_violations_by_hour')
plt.close()

# Chart 6: heatmap of weekday vs hour - darker = more violations.
days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
sns.heatmap(pd.crosstab(df['Day'], df['Hour']).reindex(days), cmap='YlOrRd')
plt.title('Violations by Day and Hour')
save_fig('06_day_hour_heatmap')
plt.close()

# Chart 7: monthly trend of violations.
month = tables['monthly_running_total']
plt.plot(month['month'], month['cases'])
plt.xticks(month['month'][::12], rotation=45)
plt.title('Monthly Violations')
plt.ylabel('Cases')
save_fig('07_monthly_trend')
plt.close()

# Chart 8: violations by age group and gender.
ag = tables['age_gender']
sns.barplot(data=ag, x='Age_Group', y='cases', hue='Driver_Gender')
plt.title('Violations by Age Group and Gender')
save_fig('08_age_gender')
plt.close()

# Chart 9: share of repeat offenders in each age group.
sns.heatmap(df.pivot_table(index='Age_Group', values='Repeat_Offender', aggfunc='mean'), annot=True, fmt='.1%', cmap='Blues')
plt.title('Repeat Offender Share by Age Group')
save_fig('09_repeat_by_age')
plt.close()

# Chart 10: unpaid fine amount by violation type.
pay = tables['payment_status'].sort_values('unpaid_amount')
plt.barh(pay['Violation_Type'], pay['unpaid_amount'], color='darkorange')
plt.title('Unpaid Fine Amount by Violation Type (Rs)')
save_fig('10_unpaid_by_type')
plt.close()

# Chart 11: share of fines paid vs not paid.
df['Fine_Paid'].value_counts().plot(kind='pie', autopct='%1.1f%%')
plt.ylabel('')
plt.title('Fine Payment Status')
save_fig('11_fine_paid_share')
plt.close()

# Chart 12: how far above the limit drivers were (speed bands).
sns.barplot(data=tables['speeding_bands'], x='speed_band', y='cases', color='firebrick')
plt.title('Cases by Speed Band')
plt.xlabel('')
save_fig('12_speeding_bands')
plt.close()

# Chart 13: recorded speed minus speed limit for each vehicle type (red line = limit).
sns.boxplot(data=df, x='Vehicle_Type', y='Speed_Diff')
plt.axhline(0, c='red', ls='--')
plt.title('Recorded Speed minus Speed Limit')
save_fig('13_speed_diff_by_vehicle')
plt.close()

# Chart 14: alcohol level for each breathalyzer result - should differ, but does not (data issue).
sns.boxplot(data=df, x='Breathalyzer_Result', y='Alcohol_Level')
plt.title('Alcohol Level by Breathalyzer Result')
save_fig('14_alcohol_vs_breathalyzer')
plt.close()

# Chart 15: heatmap of weather condition vs violation type.
sns.heatmap(pd.crosstab(df['Weather_Condition'], df['Violation_Type']), cmap='Blues', annot=True, fmt='d')
plt.title('Weather Condition and Violation Type')
save_fig('15_weather_violation_heatmap')
plt.close()

# Chart 16: cases by vehicle type and day/night.
risk = tables['high_risk_segments'].pivot(index='Vehicle_Type', columns='Time_Period', values='cases')
sns.heatmap(risk, annot=True, fmt='d', cmap='OrRd')
plt.title('Cases by Vehicle Type and Time Period')
save_fig('16_high_risk_segments')
plt.close()
