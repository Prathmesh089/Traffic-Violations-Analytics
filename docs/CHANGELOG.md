# Project update notes

## Portfolio-ready revision

- Replaced the repeat-offender prediction experiment that contained target leakage (`Repeat_Offender` was derived from `Previous_Violations`, which had also been used as a predictor).
- Added an unpaid-fine classification experiment with `Fine_Paid` as the target and excluded `Fine_Paid` / `Payment_Method` from predictors.
- Added a majority-class baseline and evaluation metrics: accuracy, balanced accuracy, precision, recall, F1 and ROC AUC.
- Added row-level data-quality flags without overwriting the raw source values.
- Added a dedicated Excel `Data_Quality` worksheet and exported quality fields to the Power BI fact CSV.
- Added Power BI data-quality measures and a fourth-page dashboard specification.
- Added a portfolio overview image, embedded chart screenshots in the README, a LinkedIn post draft and a publishing checklist.
- Documented that the supplied dataset appears synthetic and that no finished `.pbix` file is included.
