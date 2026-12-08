# Shared helper code used by all pipeline scripts.
# - Defines the project folder paths (relative to the project root)
# - Sets a common chart style
# - Provides helpers: show(), save_fig(), load_named_queries(), run_named_queries()

import re
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Project root folder (one level above src/)
BASE = Path(__file__).resolve().parents[1]
RAW = BASE / 'data' / 'raw'
PROCESSED = BASE / 'data' / 'processed'
DB_PATH = BASE / 'data' / 'database' / 'traffic.db'
SQL_DIR = BASE / 'sql'
FIG_DIR = BASE / 'reports' / 'figures'
TABLE_DIR = BASE / 'reports' / 'tables'
EXCEL_DIR = BASE / 'excel'
POWERBI_DIR = BASE / 'powerbi'

# Create any output folders that do not exist yet
for folder in (PROCESSED, DB_PATH.parent, FIG_DIR, TABLE_DIR, EXCEL_DIR, POWERBI_DIR):
    folder.mkdir(parents=True, exist_ok=True)

# Common chart style
sns.set_theme(style='whitegrid')
plt.rcParams['figure.figsize'] = (10, 5)


# Print a table or value in a readable way
def show(obj):
    if isinstance(obj, (pd.DataFrame, pd.Series)):
        print(obj.to_string())
    else:
        print(obj)


# Save the current chart to reports/figures/<name>.png
def save_fig(name):
    plt.tight_layout()
    plt.savefig(FIG_DIR / f'{name}.png', dpi=150, bbox_inches='tight')


# Read a .sql file that holds several queries.
# Each query starts with a line like:  -- name: my_query
def load_named_queries(path):
    text = Path(path).read_text()
    parts = re.split(r'^-- name:\s*(\w+)\s*$', text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


# Run every named query in a .sql file and return {query_name: DataFrame}
def run_named_queries(conn, path):
    return {name: pd.read_sql_query(sql, conn) for name, sql in load_named_queries(path).items()}
