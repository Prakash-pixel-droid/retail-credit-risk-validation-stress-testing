\# Retail Credit Risk: Independent Validation and Stress Testing



An end-to-end build and independent validation of a 24-month probability-of-default (PD) model for prime mortgages, followed by a Fed-scenario stress test and a CECL lifetime reserve estimate. Data: Freddie Mac Single-Family Loan-Level Dataset (vintages 2007, 2008, 2010, 2012, 2014).



\## Headline results



| Measure | Result |

| --- | --- |

| Out-of-time AUC (2014) | 0.825 |

| 2014 predicted vs actual default rate | 0.63% vs 0.53% |

| 2007 predicted vs actual default rate | 0.66% vs 5.29% (about 8x under-prediction) |

| CECL reserve, baseline | 27.7 bps of balance |

| CECL reserve, severely adverse (central / upper bound) | 122.2 bps (4.4x) / 319.6 bps (11.5x) |



Conclusion: the model ranks borrowers well but should not set reserves without a macro overlay, and the overlay is unstable across specifications. The model is fit for risk ranking, not yet for reserving.



\## What is in this repo



\- `src/data\_prep.py` builds the loan-level default target and the monthly hazard panel

\- `notebooks/` holds the analysis: data checks, model build, validation, stress test, CECL

\- The validation report (SR 11-7 style, nine rated findings) is listed under Reports below



\## Method



1\. Data: 24-month default window anchored on first payment date, because loan age resets after modifications.

2\. Model: logistic regression (FICO, LTV, DTI, HARP flag, rate spread, term, borrowers, occupancy).

3\. Validation: AUC, Gini, KS, calibration, PSI, out-of-time and crisis back-tests, bootstrap intervals.

4\. Challengers: LightGBM (plain and monotonic), random forest, neural net.

5\. Stress test: macro hazard model (unemployment and house prices) applied to loan-level PD under the Federal Reserve 2026 severely adverse scenario.

6\. CECL: lifetime expected loss with stress, then reversion, over an 84-month life.



\## Data problems found and fixed



\- Loan age resets after modification, which overstated default rates

\- Loans entering the data late, and missing DTI on all HARP loans

\- Leakage from imputation medians computed on all years

\- Raw interest rate looked predictive only because of market-rate timing; replaced by rate spread



\## Limitations



\- Developer and validator are the same person (portfolio exercise)

\- LGD and exposure are assumptions, not calibrated

\- Stress path is stylized from the Fed's peak and trough quarters



\## Reports



Validation report: to be added to this repo as a PDF.



\## Reproduce



The raw data is not included. Download the Freddie Mac sample files, place them under `data/raw/`, and set the path in `src/data\_prep.py`.



Author: Ambati Prakash

