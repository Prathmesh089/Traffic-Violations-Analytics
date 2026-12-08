# ======================================================================
# STEP 5 - EXPORT FOR POWER BI AND EXCEL
#
# Tools: SQL views -> CSV for Power BI, Python (openpyxl) -> Excel workbook
# Output: powerbi/violations.csv, powerbi/dim_date.csv, excel/Traffic_Analysis_Excel.xlsx
# What it does: hands the analysed data to the reporting tools.
# ======================================================================

# Make the src/ folder importable so 'from utils import ...' works
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

# Libraries and shared helpers
import sqlite3
import pandas as pd
from build_excel_report import build_workbook
from utils import DB_PATH, PROCESSED, EXCEL_DIR, POWERBI_DIR, show

# Export the Power BI view and calendar table from the database to CSV files.
conn = sqlite3.connect(DB_PATH)
fact = pd.read_sql_query('SELECT * FROM vw_powerbi_violations', conn)
calendar = pd.read_sql_query('SELECT * FROM dim_date', conn)
conn.close()
fact.to_csv(POWERBI_DIR / 'violations.csv', index=False)
calendar.to_csv(POWERBI_DIR / 'dim_date.csv', index=False)
print('violations.csv', fact.shape, '| dim_date.csv', calendar.shape)
show(calendar.head())

# Build the Excel workbook (src/build_excel_report.py) - every number in it is a live formula.
build_workbook(PROCESSED / 'traffic_cleaned.csv', EXCEL_DIR / 'Traffic_Analysis_Excel.xlsx')
print('Excel workbook saved to', EXCEL_DIR / 'Traffic_Analysis_Excel.xlsx')
