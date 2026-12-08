# ======================================================================
# STEP 2 - SQL DATABASE, DATA-QUALITY CHECKS & ANALYSIS
#
# Tool: SQL (SQLite) driven from Python
# Input : data/processed/traffic_cleaned.csv and the .sql files in sql/
# Output: data/database/traffic.db and result tables in reports/tables/
# What it does: creates the database from sql/01_schema.sql, loads the cleaned data,
# runs the data-quality checks and business queries, and creates views for Power BI.
# ======================================================================

# Make the src/ folder importable so 'from utils import ...' works
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

# Libraries and shared helpers
import sqlite3
import pandas as pd
from utils import PROCESSED, DB_PATH, SQL_DIR, TABLE_DIR, run_named_queries, show

# Create a fresh SQLite database from the schema file (primary key, CHECK constraints,
# indexes) and load the cleaned data into the 'violations' table.
df = pd.read_csv(PROCESSED / 'traffic_cleaned.csv')
if DB_PATH.exists():
    DB_PATH.unlink()
conn = sqlite3.connect(DB_PATH)
conn.executescript((SQL_DIR / '01_schema.sql').read_text())
df.to_sql('violations', conn, if_exists='append', index=False)
show(pd.read_sql_query('SELECT COUNT(*) AS rows_loaded FROM violations', conn))

# Run the data-quality checks written in SQL (duplicates, future dates, contradictory fields).
# Each query result is also saved as a CSV in reports/tables/.
quality = run_named_queries(conn, SQL_DIR / '02_data_quality_checks.sql')
for name, table in quality.items():
    table.to_csv(TABLE_DIR / f'{name}.csv', index=False)
show(quality['data_quality_summary'])

# Run all business-analysis queries from sql/03_business_analysis.sql
# (GROUP BY, CTEs, window functions) and save each result as a CSV.
analysis = run_named_queries(conn, SQL_DIR / '03_business_analysis.sql')
for name, table in analysis.items():
    table.to_csv(TABLE_DIR / f'{name}.csv', index=False)
print(len(analysis), 'analysis queries saved to', TABLE_DIR)

# Check: violations by type (share % uses a window function).
show(analysis['violations_by_type'])

# Check: states ranked by cases with a cumulative share (RANK + running SUM).
show(analysis['location_rank'])

# Check: most common violation for each vehicle type (CTE + RANK).
show(analysis['top_violation_per_vehicle'])

# Check: unpaid fine amount and paid % by violation type.
show(analysis['payment_status'])

# Check: highest-volume vehicle / time-of-day combinations.
show(analysis['high_risk_segments'].head(6))

# Create the views and the calendar table (dim_date) used by Power BI, then list
# the tables and views now in the database and show the KPI summary.
conn.executescript((SQL_DIR / '04_powerbi_views.sql').read_text())
show(pd.read_sql_query("SELECT name, type FROM sqlite_master WHERE type IN ('table', 'view') ORDER BY type, name", conn))
show(pd.read_sql_query('SELECT * FROM vw_kpi_summary', conn))
conn.close()
