# Statistical audit protocol — reporting quality in GenAI adoption research

Version 1.1, 7 December 2026. Version 1.0 was written before any audit value was computed; v1.1 changes are marked.

## Sample
All 82 full-text reports assessed in the meta-analysis (64 included, 18 excluded at full text).
The 27 open-access reports that could not be retrieved and the 77 paywalled reports are out of scope
(same open-access restriction as the meta-analysis; reported as a limitation).

## Unit of analysis
Study (report). Where a report contains several independent samples, checks are applied per sample and
aggregated to the report (a report fails a check if any sample fails).

## Data collection
LLM-1 re-opens each report from its DOI in the browser and saves, verbatim and with page/table numbers:
measurement model tables (loadings, alpha, CR, AVE), discriminant validity tables (Fornell–Larcker, HTMT),
structural model tables (beta, SE, t, p, CI), correlation matrices, every stated sample size, software and
estimation method. Values are transcribed exactly as printed (including decimals shown). A second model
(LLM-2) re-transcribes the numeric tables blind from the saved images/text; disagreements are resolved by
re-reading the source.

## Checks (A = availability, C = consistency)
A1 Correlation matrix (or covariance) of latent variables reported.
A2 Reliability (alpha or CR) reported for every construct.
A3 Item loadings reported.
A4 Item wording reported.
A5 Sample size reported unambiguously.
A6 Inferential information for every structural path (t or SE or p or CI).
A7 Common-method bias assessed.
C1 CR recomputed from reported standardized loadings: CR = (Σλ)² / ((Σλ)² + Σ(1−λ²)). Inconsistent if
   |reported − recomputed| > 0.02 (allows rounding of two-decimal loadings).
C2 AVE recomputed: AVE = Σλ²/k. Inconsistent if |reported − recomputed| > 0.02.
C3 p versus t: two-tailed p recomputed from t for every rounding of t and every df between 30 and infinity
   (amended in v1.1 after the first 28 reports: degrees of freedom are rarely reported and vary with the
   estimator and bootstrap settings, so the most lenient df is used; only p-values that no plausible df can produce are flagged).
   Inconsistent if the reported p (or significance label/threshold) cannot be produced by any rounding of t;
   "gross" if the inconsistency changes significance at .05.
C4 Correlation matrix admissibility: smallest eigenvalue ≥ −0.001 after rounding (not positive semidefinite = inconsistent).
C5 Fornell–Larcker: reported claim "met/established" versus recomputation from √AVE and the printed correlations.
C6 HTMT: any value > 1, or values ≥ 0.90 while claiming discriminant validity without qualification.
C7 Sample-size consistency: all stated analysed Ns (abstract, method, tables, df) agree. Distributed,
   returned and pre-cleaning counts are not inconsistencies; each flagged case is judged by reading the quotes (v1.1).
C8 Construct–item mismatch (jingle-jangle): items reported and the label does not describe the items
   (judged against the construct definitions used in the meta-analysis, Table 2 there).
C9 Impossible values: |r| > 1, loadings > 1, AVE or CR > 1 or < 0, negative variance, R² outside [0,1].

## Outcomes
Per check: proportion of checkable reports failing; per report: number of failed checks.
Predictors explored (descriptive, no inferential claims beyond exploratory logistic models):
publication year, journal indexed in Web of Science/Scopus quartile, analysis software (SmartPLS/AMOS/other),
region, included vs excluded in the meta-analysis.

## Reporting
Each flagged inconsistency is listed in the supplement with source page and the recomputation, so that
readers and the original authors can verify it. Flags are described as "inconsistencies", not errors or
misconduct; benign explanations (rounding, typos, different software defaults) are acknowledged.
