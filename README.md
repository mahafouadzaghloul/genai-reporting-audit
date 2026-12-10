# Data and code for: Can we trust the numbers? A statistical audit of reporting quality in generative AI adoption research

- `S1_audited_reports.csv` – the 82 audited reports (DOI, method, checks applicable and failed)
- `S2_confirmed_inconsistencies.csv` – every confirmed inconsistency with the printed and recomputed values
- `S3_LLM1_rec*.json` – first transcription of each report's tables (verbatim, with table and page)
- `S4_LLM2_rec*.json` – independent blind re-transcription of flagged and control reports
- `AUDIT_PROTOCOL.md` – pre-specified checks (v1.0, amendments v1.1)
- `COLLECTOR_INSTRUCTIONS.md`, `VERIFIER_INSTRUCTIONS.md` – instructions given to the transcribing models
- `code_*.py` – audit checks, verification, accuracy, analysis and figures (Python 3; numpy, scipy, pandas, statsmodels, matplotlib). The scripts expect the S3 files in a folder `raw/` and the S4 files in `raw_v/` with their original names (`rec<ID>.json`).
- `checks_long.csv`, `study_level.csv`, `C7_manual.csv`, `transcription_agreement.csv` – analysis data sets
- `Figure1_flow.png`, `Figure2_availability.png`, `Figure3_inconsistencies.png` – figures
