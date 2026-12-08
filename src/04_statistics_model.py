# ======================================================================
# STEP 4 - STATISTICAL TESTS & BASELINE CLASSIFICATION EXPERIMENT
#
# Business question: can pre-payment attributes help identify unpaid fines?
# Important: Fine_Paid is the target. Payment_Method and other post-outcome
# fields are deliberately excluded to prevent target leakage.
# The supplied dataset appears synthetic; results are exploratory only.
# ======================================================================

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, classification_report,
    confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import make_column_selector
from utils import DB_PATH, TABLE_DIR, save_fig, show

# Load records from SQLite.
conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query('SELECT * FROM violations', conn)
conn.close()
print('Modeling dataset:', df.shape)

# Correlation matrix: descriptive only; not a causal analysis.
numeric = [
    'Fine_Amount', 'Penalty_Points', 'Driver_Age', 'Vehicle_Age',
    'Alcohol_Level', 'Speed_Diff', 'Previous_Violations',
    'Number_of_Passengers',
]
sns.heatmap(df[numeric].corr(), annot=True, fmt='.2f', cmap='coolwarm', center=0)
plt.title('Correlation Matrix (Numeric Features)')
save_fig('17_correlation_matrix')
plt.close()

# Hypothesis tests. These are exploratory and should be interpreted with the
# synthetic-data caveat documented in README.md.
chi = stats.chi2_contingency(pd.crosstab(df['Violation_Type'], df['Vehicle_Type']))
anova = stats.f_oneway(*[g['Fine_Amount'].values for _, g in df.groupby('Violation_Type')])
day_binom = stats.binomtest(int((df['Time_Period'] == 'Day').sum()), len(df), 0.5)
paid_chi = stats.chi2_contingency(pd.crosstab(df['Issuing_Agency'], df['Fine_Paid']))
tests = pd.DataFrame([
    ['Violation type vs vehicle type', 'Chi-square', chi.pvalue],
    ['Mean fine across violation types', 'One-way ANOVA', anova.pvalue],
    ['Day vs night split', 'Binomial test', day_binom.pvalue],
    ['Fine paid vs issuing agency', 'Chi-square', paid_chi.pvalue],
], columns=['question', 'test', 'p_value'])
tests['significant_at_5pct'] = tests['p_value'] < 0.05
tests.to_csv(TABLE_DIR / 'statistical_tests.csv', index=False)
show(tests.round(4))

# Predict unpaid fines (1 = unpaid). Exclude Fine_Paid and Payment_Method,
# because they directly encode the outcome. Also exclude identifiers and
# fields only known after collection (e.g. payment method).
target = (df['Fine_Paid'] == 'No').astype(int)
feature_columns = [
    'Violation_Type', 'Location', 'Vehicle_Type', 'Driver_Age',
    'Driver_Gender', 'License_Type', 'Penalty_Points', 'Weather_Condition',
    'Road_Condition', 'Issuing_Agency', 'Hour', 'Day', 'Speed_Limit',
    'Recorded_Speed', 'Alcohol_Level', 'Previous_Violations',
    'Number_of_Passengers', 'Fine_Amount', 'License_Validity',
]
X = df[feature_columns].copy()
X_train, X_test, y_train, y_test = train_test_split(
    X, target, test_size=0.20, random_state=42, stratify=target
)

categorical_features = X.select_dtypes(include=['object', 'str']).columns.tolist()
numeric_features = X.select_dtypes(exclude=['object', 'str']).columns.tolist()

numeric_preprocess = Pipeline([
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', StandardScaler(with_mean=False)),
])
categorical_preprocess = Pipeline([
    ('imputer', SimpleImputer(strategy='most_frequent')),
    ('onehot', OneHotEncoder(handle_unknown='ignore')),
])
preprocessor = ColumnTransformer([
    ('numeric', numeric_preprocess, numeric_features),
    ('categorical', categorical_preprocess, categorical_features),
])

models = {
    'Majority baseline': DummyClassifier(strategy='most_frequent'),
    'Logistic regression': LogisticRegression(
        max_iter=2000, class_weight='balanced', random_state=42
    ),
    'Random forest': RandomForestClassifier(
        n_estimators=300, min_samples_leaf=8, class_weight='balanced',
        random_state=42, n_jobs=-1,
    ),
}

metric_rows = []
trained = {}
for model_name, estimator in models.items():
    pipeline = Pipeline([
        ('preprocess', preprocessor),
        ('model', estimator),
    ])
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)
    probabilities = pipeline.predict_proba(X_test)[:, 1]
    metric_rows.append({
        'model': model_name,
        'accuracy': accuracy_score(y_test, predictions),
        'balanced_accuracy': balanced_accuracy_score(y_test, predictions),
        'precision_unpaid': precision_score(y_test, predictions, zero_division=0),
        'recall_unpaid': recall_score(y_test, predictions, zero_division=0),
        'f1_unpaid': f1_score(y_test, predictions, zero_division=0),
        'roc_auc': roc_auc_score(y_test, probabilities),
    })
    trained[model_name] = (pipeline, predictions)

metrics = pd.DataFrame(metric_rows)
metrics.to_csv(TABLE_DIR / 'model_metrics.csv', index=False)
show(metrics.round(3))

# Save a readable classification report for the best non-baseline experiment
# by ROC AUC. This is not presented as a production-ready model.
chosen_name = metrics.loc[metrics['model'].isin(['Logistic regression', 'Random forest'])]
chosen_name = chosen_name.sort_values('roc_auc', ascending=False).iloc[0]['model']
chosen_pipeline, chosen_predictions = trained[chosen_name]
report = pd.DataFrame(classification_report(
    y_test, chosen_predictions, labels=[0, 1],
    target_names=['Fine paid', 'Fine unpaid'], output_dict=True, zero_division=0,
)).transpose().reset_index(names='class')
report.to_csv(TABLE_DIR / 'model_classification_report.csv', index=False)

cm = confusion_matrix(y_test, chosen_predictions, labels=[0, 1])
pd.DataFrame(cm, index=['Actual paid', 'Actual unpaid'],
             columns=['Predicted paid', 'Predicted unpaid']).to_csv(
                 TABLE_DIR / 'model_confusion_matrix.csv', index=True
             )

# Visual comparison makes it easy to see whether models improve on baseline.
plot_data = metrics.set_index('model')[['accuracy', 'balanced_accuracy', 'roc_auc']]
plot_data.plot(kind='bar', figsize=(10, 5), ylim=(0, 1), rot=0)
plt.title('Unpaid Fine Classification: Model Comparison')
plt.ylabel('Score')
plt.xlabel('')
plt.legend(loc='lower right')
save_fig('18_model_comparison')
plt.close()

sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['Predicted paid', 'Predicted unpaid'],
            yticklabels=['Actual paid', 'Actual unpaid'])
plt.title(f'Confusion Matrix - {chosen_name}')
plt.ylabel('Actual')
plt.xlabel('Predicted')
save_fig('19_unpaid_fine_confusion_matrix')
plt.close()

print('Selected exploratory model:', chosen_name)
print('Classification report:')
print(classification_report(y_test, chosen_predictions,
                            target_names=['Fine paid', 'Fine unpaid'], zero_division=0))
print('Note: do not use this model operationally; dataset quality and synthetic origin limit validity.')
