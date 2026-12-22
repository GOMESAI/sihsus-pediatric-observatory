# Release Notes — v4.0.0 (English Repo Standardization, SQLite Star Schema, Power BI Package, Factorial Analytics & Full 2015–2025 Series)

**Date:** `2026-12-13` · **Author:** Gabriel Gomes da Silva (`GOMESAI`)

## Summary of Changes

1. **100% English Repository Structure (Recruiter Optimization + Strictly Bilingual UI)**
   - Standardized versioned study documentation filenames via `git mv`: `docs/study_plan/notes/week-01.md`..`week-04.md`, `schedule.md`, and `resources.md` (retired `anotacoes/`, `cronograma.md`, `recursos.md`).
   - Consolidated root web dashboard to a single entrypoint (`index.html`; retired duplicate `PAINEL_ESTUDOS.html`) while keeping the interactive Quantum Workspace strictly bilingual (`EN` / `PT-BR`).

2. **Stage 2 — SQLite Star Schema & Power BI Export (`sql/` + `src/sql_warehouse.py`)**
   - Built English Star Schema (`sql/schema.sql`: `dim_calendar`, `dim_age_stratum`, `dim_icd10_group`, `dim_aih_type`, `dim_clinical_plausibility`, `fact_aih_admissions`, `fact_secondary_diagnoses`) and 7 BI views (`sql/views_powerbi.sql`).
   - Verified `10/10` mathematical reconciliation checks (`SQL == Python: True`) across `46,134` fact rows and `fact_secondary_diagnoses` (`4,792` unique `DIAGSEC1` AIHs; total row count `suppr.` to protect `<5` rows in `DIAGSEC2..9` — redacted in Etapa 1A), with deterministic SHA-256 `aih_hash_id` pseudonymization and zero raw `N_AIH`, `NASC`, `CEP`, or `CPF_AUT` exposure.
   - Added CLI command `python -m acquisition.cli build-warehouse` exporting 14 LGPD-safe `.parquet` / `.csv` files under `data/warehouse/powerbi_export/`.

3. **Stage 3 — Power BI Semantic Package (`bi/`)**
   - Created `bi/dax_measures.dax`, `bi/power_query_m/load_star_schema.pq`, `bi/theme_quantum_sihsus.json`, and `bi/POWERBI_INTEGRATION_GUIDE.md` with built-in methodological safeguards (`[Accepted AIHs]` never labeled as unique patients; `Self-Harm X60-X84` isolated from confirmed suicide attempts).

4. **Factorial & Historical Analytics (`src/epidemiological_analytics.py` + `src/historical_analytics.py`)**
   - Added 6-dimension factorial care profile (`SEXO` inversion by subgroup, `CAR_INT` urgency, `MUNIC_MOV` hospital retention, `ESPEC` + `CNES` network concentration, `DIAS_PERM` stay buckets, `MORTE` mortality, and `Q1–Q4` seasonality).
   - Added `src/historical_analytics.py` consolidating 11 annual time series (`2015–2025`), pre/during/post-pandemic comparison, and historical research explorer.

5. **Mode 3 Full 2015–2025 Acquisition & Verification (`132/132` Monthly Competencies)**
   - Executed resumable Mode 3 (`run_full_extraction`) across `MG 2015-01..2025-12` (`132/132` validated, `0` errors, `reconciliation_balanced = True`):
     - **`14,308,588`** raw MG AIHs → **`295,933`** Montes Claros (`MUNIC_RES = 314330`) → **`46,134`** accepted pediatric `0–17` AIHs (`46,134` unique `N_AIH`, `0` cross-month duplicates) → **`715`** Chapter V (`F00–F99`) principal AIHs (`709` clinically plausible after excluding `6` under-5 anomalies).
     - Factorial highlights (`2015–2025`): Female share jumps from **`46.5%`** overall (`0–17`) to **`63.1%`** in Chapter V (`F00–F99`) and **`80.9%`** in Depressive Episodes (`F32–F33`), **`93.8%`** urgency care (`CAR_INT = 02`), **`>99%`** in-municipality retention (`MUNIC_MOV = 314330`; outside-municipality `<5` & complementary `suppr.` protected), **`0`** in-hospital deaths among Chapter V AIHs, and `56.4%` H2 (`Q3+Q4`) volume.
