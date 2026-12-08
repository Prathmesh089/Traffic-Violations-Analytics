# Create a portfolio-ready project snapshot from the generated report tables.
# Output: reports/figures/00_project_overview.png

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch

from utils import FIG_DIR, PROCESSED, TABLE_DIR

violation_types = pd.read_csv(TABLE_DIR / 'violations_by_type.csv').sort_values('cases', ascending=True)
by_hour = pd.read_csv(TABLE_DIR / 'violations_by_hour.csv')
quality = pd.read_csv(TABLE_DIR / 'data_quality_summary.csv')
quality_counts = dict(zip(quality['check_name'], quality['issue_count']))

records = int(quality_counts['Total records'])
future_count = int(quality_counts.get('Records dated in the future', 0))
payment_conflicts = int(quality_counts.get('Fine paid = Yes but payment method = Not Paid', 0)) + int(
    quality_counts.get('Fine paid = No but payment method recorded', 0)
)
breathalyzer_conflicts = int(quality_counts.get('Negative breathalyzer but alcohol >= 0.08', 0)) + int(
    quality_counts.get('Positive breathalyzer but alcohol < 0.03', 0)
)
helmet_conflicts = int(quality_counts.get('Helmet Not Applicable for Bike/Scooter', 0)) + int(
    quality_counts.get('Helmet recorded for Car/Bus/Truck', 0)
)
review_count = int(quality_counts.get('Records requiring quality review', 0))

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'axes.titleweight': 'bold',
    'axes.titlesize': 12,
    'axes.labelsize': 9,
})

fig = plt.figure(figsize=(16, 10), facecolor='#F4F7FB')
grid = GridSpec(
    3, 4, figure=fig, height_ratios=[0.8, 1.45, 1.25],
    hspace=0.45, wspace=0.35, left=0.06, right=0.96, top=0.91, bottom=0.09,
)
fig.text(0.06, 0.965, 'TRAFFIC VIOLATIONS ANALYTICS', fontsize=23, fontweight='bold', color='#142B4A')
fig.text(0.06, 0.932, 'Python  •  SQL  •  Excel  •  Power BI-ready reporting', fontsize=11, color='#52647A')

# KPI cards
kpis = [
    ('RECORDS', f'{records:,}'),
    ('TOTAL FINES', f"₹{pd.read_csv(TABLE_DIR / 'violations_by_type.csv')['total_fine'].sum() / 1_000_000:.2f}M"),
    ('PAID RECORDS', f"{100 * pd.read_csv(PROCESSED / 'traffic_cleaned.csv')['Fine_Paid'].eq('Yes').mean():.1f}%"),
    ('QUALITY REVIEW', f'{review_count:,}'),
]
for index, (label, value) in enumerate(kpis):
    axis = fig.add_subplot(grid[0, index])
    axis.set_axis_off()
    card = FancyBboxPatch(
        (0, 0), 1, 1, boxstyle='round,pad=0.025,rounding_size=0.04',
        transform=axis.transAxes, facecolor='white', edgecolor='#D9E2EF', linewidth=1.2,
    )
    axis.add_patch(card)
    axis.text(0.08, 0.68, label, transform=axis.transAxes, fontsize=9, fontweight='bold', color='#61738A')
    axis.text(0.08, 0.27, value, transform=axis.transAxes, fontsize=22, fontweight='bold', color='#173A63')

# Violation types
axis = fig.add_subplot(grid[1, :2])
axis.barh(violation_types['Violation_Type'], violation_types['cases'], color='#3677A8')
axis.set_title('Most frequent violation categories', loc='left', pad=10)
axis.set_xlabel('Records')
axis.grid(axis='x', alpha=0.2)
axis.set_axisbelow(True)

# Hourly pattern
axis = fig.add_subplot(grid[1, 2:])
axis.plot(by_hour['Hour'], by_hour['cases'], marker='o', linewidth=2, color='#D17A32')
axis.set_title('Recorded cases by hour', loc='left', pad=10)
axis.set_xlabel('Hour of day')
axis.set_ylabel('Records')
axis.set_xticks(range(0, 24, 2))
axis.grid(alpha=0.2)

# Payment status
axis = fig.add_subplot(grid[2, 0:2])
payment_records = pd.read_csv(PROCESSED / 'traffic_cleaned.csv')['Fine_Paid']
paid = int(payment_records.eq('Yes').sum())
unpaid = int(payment_records.eq('No').sum())
axis.pie(
    [paid, unpaid], labels=['Paid', 'Unpaid'], autopct='%1.1f%%', startangle=90,
    colors=['#4C9A78', '#D17A32'], wedgeprops={'width': 0.42, 'edgecolor': 'white'},
)
axis.set_title('Fine payment status (record count)', loc='left', pad=10)

# Data quality checks; categories overlap and are not additive.
axis = fig.add_subplot(grid[2, 2:])
labels = ['Future-dated', 'Payment conflict', 'Breathalyzer conflict', 'Helmet / vehicle conflict']
values = [future_count, payment_conflicts, breathalyzer_conflicts, helmet_conflicts]
axis.barh(labels[::-1], values[::-1], color='#B75D5D')
axis.set_title('Source-data checks (counts may overlap)', loc='left', pad=10)
axis.set_xlabel('Flagged records')
axis.grid(axis='x', alpha=0.2)
axis.set_axisbelow(True)

fig.text(
    0.06, 0.035,
    'DATA NOTE: supplied dataset appears synthetic; findings describe this file only. '
    'Quality flags are review indicators, not automatic corrections.',
    fontsize=9, color='#8A3E3E', fontweight='bold',
)
fig.savefig(FIG_DIR / '00_project_overview.png', dpi=180, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.close(fig)
print('Saved project overview to', FIG_DIR / '00_project_overview.png')
