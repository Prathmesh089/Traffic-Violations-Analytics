# Insights Summary — Supplied Dataset Only

> The source file appears synthetic. Dates extend to 2033, categories are unusually evenly distributed, and multiple fields contradict one another. The figures below describe this file only and must not be presented as real Indian traffic statistics.

## Descriptive findings

| Area | Finding |
|---|---|
| Volume and fines | 4,000 records; ₹10,119,285 total fine amount; ₹2,530 average fine |
| Violation types | Drunk Driving is the most frequent category (488 records, 12.2%); the distribution across categories is relatively even |
| Location | Gujarat has the highest record count (520); Karnataka has the lowest (479) |
| Vehicles | Scooter (699), Truck (689) and Bike (684) have the largest counts |
| Time | 08:00 is the most frequent recorded hour (205); 15:00 is the least frequent (144) |
| Speed | 59.0% of records are above the recorded speed limit; average excess among speeding records is approximately 35 km/h |
| Collections | 49.3% of records are marked paid; the unpaid fine value is approximately ₹5.19 million |
| Prior violations | 82.9% of records have `Previous_Violations` greater than zero |

## Data quality findings

- 2,563 records are dated after the pipeline run date used for this report.
- 2,002 records have a conflict between `Fine_Paid` and `Payment_Method`.
- 1,197 records have a positive/negative breathalyzer result that conflicts with the configured alcohol-level review thresholds.
- SQL checks also flag helmet/vehicle-type conflicts and unusually high recorded speeds.
- 3,094 records had at least one of the implemented row-level review flags at the time this report was generated. The future-date flag is recalculated on each run, so this count can change. Individual flags can overlap.

These are review indicators. The pipeline preserves the source values and does not infer replacement values.

## Statistical tests

The exploratory chi-square, one-way ANOVA and binomial tests in `reports/tables/statistical_tests.csv` did not identify statistically significant differences at the 5% level for the tested questions. Statistical results from synthetic or internally inconsistent data should not be generalized.

## Classification experiment

The target is unpaid fine (`Fine_Paid = No`). Payment outcome fields (`Fine_Paid` and `Payment_Method`) are excluded from the predictors. A majority baseline, logistic regression and random forest are compared on the same stratified 80/20 holdout split. The results are close to chance (ROC AUC around 0.50), so the available features do not provide useful predictive performance. This experiment is retained as a model-evaluation exercise, not as an operational prediction system.

## Recommendations for a real deployment

1. Obtain a verified, documented dataset with a clear collection period and data dictionary.
2. Resolve payment and breathalyzer contradictions with the data owner before operational reporting.
3. Define business rules for vehicle-specific safety fields and speed measurement outliers.
4. Validate date coverage and exclude future-dated records from time-series reporting when appropriate.
5. Only revisit predictive modelling after target definitions, data lineage, leakage controls and representative data are established.
