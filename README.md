# SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)

*Observatório Pediátrico de Internações SIH/SUS (0–17 anos, 2015–2025)* · **Author:** Gabriel Gomes da Silva (`GOMESAI`) · **Release:** `v5.7.0`  

> A reproducible, privacy-preserving data engineering pipeline and descriptive epidemiological observatory for SIH/SUS pediatric hospitalization records (ages 0–17, 2015–2025), integrating neutral Bronze ingestion, automated quality gates, IBGE 2022 denominators (Garwood 95% CI), and LGPD/ECA small-cell suppression (`<5`).

[![Live Interactive Panel](https://img.shields.io/badge/Live_Panel-GitHub_Pages-2563eb?style=for-the-badge&logo=github)](https://gomesai.github.io/sihsus-pediatric-observatory/)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-0ea5e9?style=for-the-badge)](./LICENSE)
[![Stack](https://img.shields.io/badge/Stack-Python_%7C_SQLite_Star_Schema_%7C_Power_BI-16a34a?style=for-the-badge)](#)
[![Data Source](https://img.shields.io/badge/Source-DATASUS_SIH%2FSUS-0f172a?style=for-the-badge)](#)
[![Status](https://img.shields.io/badge/Status-2015--2025_(132%2F132)_%C2%B7_SQL==Python_Verified-16a34a?style=for-the-badge)](#)

> **Seal & Claim Freeze Status (`IN DEVELOPMENT`):** The **Triad of Judges** seal is currently locked in **`IN DEVELOPMENT`** pending **Ma'at**'s re-audit of the External Manager Audit (`v5.7.0`). Existing presentation/management numbers are under Claim Freeze until all P0/P1 gates clear — see [`P0_AUDIT_AND_ERRATA_2026_12_23.md`](./P0_AUDIT_AND_ERRATA_2026_12_23.md).

> **Interactive Study & Project Dashboard:** [**Open the Live Bilingual Panel (EN / PT-BR)**](https://gomesai.github.io/sihsus-pediatric-observatory/)  
> Follow the unified **Observatory Workspace** (`Project Cover → 5-Category Hierarchical Directory`, collapsible chapters, `Ctrl+K` Global Search, Executive/Technical lenses), inspect verified `2015–2025` (`132/132` months, **`46,134`** AIHs), `2024` (`5,281` AIHs), and `RDMG2401` pilot (`407` AIHs) reconciliation results, explore the **SQLite Star Schema & Power BI package**, import local `.jsonl`/`.json` logs, and manage checklists and backups.

### Quick Recruiter & Tech Lead Snapshot

| Evaluation Area | Concrete Repository Evidence |
| :--- | :--- |
| **Domain & Public Health Scope** | Pediatric & adolescent mental-health inpatient admissions (`0–17` yrs, Montes Claros/MG, `MUNIC_RES = 314330`) across **`2015–2025` (`132/132` months)** from Brazilian SUS public microdata (`DATASUS / SIH-SUS`). |
| **Engineering, SQL & BI Stack** | Modular **Python 3.12** (`acquisition/`, `core/`, `studies/`, `src/`), **Pandas / PyArrow / DuckDB 1.5.6 / Pandera 0.37.1**, verified **SQLite Star Schema** (`sql/`, **`SQL == Python`** across `10` queries & `7` BI views), **Power BI `.pbip`** (`8` M partitions, `30` DAX measures, `20` `visualContainers`), **`187` automated `pytest` checks**, local **Streamlit** UI, and **GitHub Pages** (`EN`/`PT-BR` Observatory Cover + symmetric `A/B/C` Niche Hub + per-niche Sandbox). |
| **Full Series & Factorial Findings** | **`14,430,324`** raw MG rows → **`298,329`** MOC (`314330`) → **`46,134`** accepted `0–17` AIHs (`46,134` unique `N_AIH`, `0` cross-month repeats) → **`715`** Chapter V principal (`709` plausible); female share reaches **`63.1%`** in Cap. V (`80.9%` in `F32–F33` vs. `46.5%` all `0–17`), **`93.8%`** urgency (`CAR_INT=02`), **`>99%`** local hospital retention (`MUNIC_MOV=314330`; outside-municipality `<5` & complementary `suppr.` protected). |
| **Methodological Guardrails & Child Privacy** | Strict separation of **AIH billing records ≠ hospital episodes ≠ unique patients** (`IDENT='1'`, readmissions formally closed in [READMISSION_METHODOLOGICAL_BOUNDARY.md](./docs/READMISSION_METHODOLOGICAL_BOUNDARY.md)); **`X60–X84` never equated to suicide attempts**; **11-block ICD-10 semantics & forensic `F01` SIGTAP audit** ([CID10_SEMANTIC_AND_F01_REPORT.md](./docs/CID10_SEMANTIC_AND_F01_REPORT.md)); **LGPD Art. 14 / ECA Digital `<5` suppression & zero row-level child PII in public artifacts** ([PRIVACY_POLICY_AND_NORMATIVE_MATRIX.md](./docs/PRIVACY_POLICY_AND_NORMATIVE_MATRIX.md)). |
| **Security, Licensing & Provenance** | **Apache-2.0** ([LICENSE](./LICENSE)) · SHA-256 integrity manifest ([PROJECT_INTEGRITY_MANIFEST.json](./PROJECT_INTEGRITY_MANIFEST.json)) · LGPD zero-PII SQLite/Power BI exports · Defensive scanner ([SECURITY.md](./SECURITY.md)) · PR checklist ([.github/pull_request_template.md](./.github/pull_request_template.md)). |

---

## Apresentação do Projeto / Project Overview

### Português (PT-BR)
O projeto **Observatório Pediátrico de Internações SIH/SUS (0–17 anos, 2015–2025)** *(anteriormente `Engenharia & Ciência de Dados em Saúde — SIH/SUS`)* nasceu da necessidade de tornar dados públicos de saúde mais acessíveis, organizados, confiáveis e úteis para a produção de conhecimento. Em um cenário no qual transformar grandes bases de dados em informações compreensíveis ainda representa um desafio para pesquisadores, estudantes e gestores, a iniciativa propõe uma infraestrutura integrada de aquisição, processamento, validação e análise de dados, utilizando tecnologias de Engenharia e Ciência de Dados. Seu propósito é oferecer suporte técnico e metodológico para que diferentes públicos possam explorar informações de saúde com maior transparência, rastreabilidade e reprodutibilidade, contribuindo para pesquisas, compreensão de cenários epidemiológicos e qualificação da informação que apoia a gestão em saúde. Mais do que apresentar números, o projeto busca aproximar dados, conhecimento e sociedade.

### English (EN)
The **SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)** *(formerly `Health Data Science & Engineering — SIH/SUS`)* emerged from the need to make public healthcare data more accessible, organized, reliable, and useful for knowledge generation. In a landscape where transforming large databases into intelligible information remains a challenge for researchers, students, and public-health managers, the initiative establishes an integrated infrastructure for data acquisition, processing, validation, and analysis powered by Data Engineering and Data Science technologies. Its purpose is to provide technical and methodological support so different audiences can explore health information with greater transparency, traceability, and reproducibility—contributing to research, clearer understanding of epidemiological contexts, and higher-quality information to inform healthcare management. Beyond presenting numbers, the project seeks to bring data, knowledge, and society closer together.

> **Institutional Scope Note:** This initiative serves strictly as an **analytical and methodological data infrastructure**—not as a clinical decision or patient diagnosis tool.

---

## 1. Executive Summary

This project applies **Data Engineering, Data Science, and controlled automation** to transform complex public hospital admission records from Brazil’s **SIH/SUS (DATASUS)** into structured, verifiable, and reproducible datasets focused on pediatric and adolescent mental health (**ages 0–17**) among residents of **Montes Claros (Minas Gerais, Brazil)** across **2015–2025** (subject to coverage verification).

Rather than building isolated scripts or ad-hoc spreadsheets, the repository integrates a controlled **Extraction Harness (`acquisition/`)**, modular **Python + Pandas ETL & data validation (`src/`)**, automated **Pytest quality suites (`tests/`)**, verified **SQLite Star Schema & analytical views (`sql/`, `src/sql_warehouse.py`)**, a **Power BI semantic package (`bi/`)**, documented methodological safeguards (`docs/`), and a bilingual static interactive dashboard (`index.html`).

- **Current Real State (`v5.7.0`):** Starting from the homologated pilot (`RDMG2401.dbc`, `407` AIHs) and controlled `2024` 12-month cohort (`5,281` `0–17` AIHs), **Mode 3 (`run_full_extraction`)** was executed under explicit operator authorization across all **`132/132` monthly competencies (`MG / 2015-01..2025-12`)**: **`14,430,324`** raw MG AIHs → **`298,329`** Montes Claros (`MUNIC_RES = 314330`) → **`46,134`** accepted `0–17` AIHs (`46,134` unique `N_AIH`, `0` cross-month duplicates) → **`715`** Chapter V (`F00–F99`) principal AIHs across all **11 WHO blocks** (`0` invalid F-codes; forensic **`F01`** audit confirming `17` `F012` cases in `14–17y` inside 1 establishment with psychiatric SIGTAP codes `0303170131`/`0303170140`). Since **`v5.0.0–v5.7.0`**, the repository also enforces **7 deterministic preventive barriers**, a shared **`core/` Neutral Bronze layer (`DuckDB 1.5.6` + `Pandera 0.37.1`)** reusing the single `132`-DBC repository for **3 isolated `0–17y` studies** (`A`: Mental Health `314330` — `715` Cap. V AIHs across `2015–2025`; `B`: MG Scorpionism `T63.2 + X22` — `5,515` T63.2 AIHs across `2015–2025` [`416` in `2024`]; `C`: MG COVID-19 `B34.2` — `3,992` union AIHs in the **active `2020–2025` pandemic window [`72` active months from the first 2020 cases]**, with `2015–2019 = 0` pre-pandemic negative control and `0` `U07.1/U07.2` [`150` in `2024`]), official **IBGE Censo 2022 denominators (`t/9514` & `t/6579`) with exact Garwood Poisson 95% CI**, bilingual **Government Brief (`<60s`)** & **Families and Public Guide (`CVV 188`, `CAPS`, `UBS`, `SAMU 192`)**, a pre-wired **`.pbip` Power BI project** (`8` M partitions, `30` DAX measures, `20` visuals), **`7/7` CI release gates (`scripts/verify_release_gates.py`)**, **`requirements.lock` (`pyyaml==6.0.5` CVE-2026-142207 fix)**, full public-doc `<5` + complementary privacy hardening (Parte 1), and **`187` automated `pytest` checks**. See [docs/AUTHOR_DEVELOPMENT_DIARY.md](./docs/AUTHOR_DEVELOPMENT_DIARY.md), [docs/SCIENTIFIC_REVALIDATION_P1.md](./docs/SCIENTIFIC_REVALIDATION_P1.md), [docs/RISK_REGISTER_AND_MITIGATIONS.md](./docs/RISK_REGISTER_AND_MITIGATIONS.md), and [docs/INTEGRATION_AND_AUDIT_REPORT_v4.1.md](./docs/INTEGRATION_AND_AUDIT_REPORT_v4.1.md).

---

## 2. Context and Relevance

Understanding patterns of hospital admissions related to mental and behavioral disorders among children and adolescents is essential for hospital planning, specialized mental-health network organization, and public health surveillance. Brazil’s public Hospital Information System (**SIH/SUS**, managed by DATASUS) aggregates administrative Hospital Admission Authorizations (**AIHs**) across public and contracted SUS hospitals.

However, administrative hospitalization databases are complex and cannot simply be charted straight from raw files without context:
- Territorial accuracy requires distinguishing municipality of residence (`MUNIC_RES`, Montes Claros `314330`) from municipality of hospitalization (`MUNIC_MOV`).
- Pediatric age stratification (`0–17` years) requires understanding SIH/SUS multi-unit age encoding (`COD_IDADE` + `IDADE`), where infants under 1 year are encoded in days or months and centenarians wrap numerically.
- Epidemiological interpretation must explicitly delimit conclusions to **recorded SUS hospital admissions**—never presenting SIH/SUS hospitalizations as total community prevalence or outpatient emergency demand.

---

## 3. Research Problem and Analytical Gap

Public healthcare databases in Brazil are openly accessible, yet transforming them into organized, verifiable, and territorially contextualized research datasets typically requires specialized acquisition, standardization, encoding verification, and validation procedures before consistent quantitative analysis can begin.

The **operational and analytical gap** addressed by this project is:

> **The difficulty of turning raw, multi-file administrative hospitalization records (`SIH/SUS .dbc`) into organized, traceable, mathematically reconciled, and reproducible datasets suited for specific territorial, demographic, and epidemiological inquiries.**

Specifically, raw data workflows often suffer from:
1. **Acquisition and format complexity:** proprietary `.dbc` compression, inconsistent local exports, accidental bulk downloads, and undocumented encoding differences between TabNet summaries and Reduced AIH (`RD`) microdata.
2. **Insufficient standardization and quality control:** missing or unverified age-unit rules (`COD_IDADE`), muddled exclusion counts across geography vs. quality filters, and unlogged discarded rows.
3. **Low reproducibility and traceability:** manual file handling without cryptographic hashes, version tracking, execution histories, or automated regression tests.

---

## 4. Technological Differentiation and Applied Innovation

**Core Innovation Concept:**  
*Integrated application of Data Engineering, Data Science, and automation technologies to strengthen research processes and the acquisition, collection, processing, validation, and organization of public healthcare data.*

The project’s differentiation does not lie merely in writing scripts or rendering a dashboard—it lies in uniting these technologies into a **controlled, auditable, end-to-end research workflow** structured around four pillars:

### A. Automation of Healthcare Research and Data Collection
- **Implemented (`acquisition/`):** Automates single-competency, 12-month reference-year (`run-annual`), and resumable Mode 3 (`full-extract` across `2015–2025`) verification and download from official DATASUS FTP, manual `.dbc` import, cryptographic **SHA-256** duplicate detection, raw file preservation, execution manifest tracking (`RUNNING` → `COMPLETED`/`FAILED`), isolated extraction logs (`logs/execution_history.jsonl`), historical & clinical plausibility audit reports ([docs/historical_2015_2025_report.md](./docs/historical_2015_2025_report.md), [docs/clinical_plausibility_audit_2015_2025.md](./docs/clinical_plausibility_audit_2015_2025.md)), SQL warehouse builds (`build-warehouse`), defensive static security auditing (`acquisition/services/security_guard.py`), and dashboard snapshot synchronization (`acquisition/services/dashboard_sync.py`).
- **Governance Guardrail:** Mode 3 enforces an explicit CLI confirmation phrase gate (`--confirm AUTHORIZE_FULL_2015_2025`); static browser views never trigger live downloads.

### B. Data Engineering Applied to Healthcare
- Integrates **DATASUS / SIH-SUS** (`.dbc` microdata) → **Extraction Harness** (`acquisition/`) → **Python + Pandas** ETL, factorial & historical analytics (`src/extract_pilot.py`, `src/transform_clean.py`, `src/validate_data.py`, `src/epidemiological_analytics.py`, `src/annual_analytics.py`, `src/historical_analytics.py`, `src/sql_warehouse.py`) → **SQLite Star Schema & Views** (`sql/`) → **Power BI Semantic Package** (`bi/`) → **Pytest** automated checks (`tests/`) → modular **Observatory Workspace (`assets/`, `index.html`)**.

### C. Reproducibility and Reliability
- Every execution produces versioned pipeline metadata (`pipeline_version`, `rules_version`), SHA-256 checksums, preserved untouched raw `.dbc` inputs, stage-by-stage mathematical reconciliation with traceable rejected CSVs (`*_rejected.csv`), blocking errors separated from epidemiological warnings, and automated unit tests (`pytest`).

### D. Transformation of Data into Knowledge
```text
Acquisition (Mode 1/2) → Automation & Integrity → Processing (ETL) → Validation & Reconciliation → Structured Storage → Contextualized Analysis → Bilingual Documentation
```

---

## 5. Advantages and Value Proposition

| Audience | Concrete Value Provided |
| :--- | :--- |
| **Researchers & Students** | Documented analytical workflow, verified SIH/SUS field dictionary, reproducible Python + Pytest pipeline, explicit exclusion audit, and transparent limitations. |
| **Public Health Managers & Professionals** | Territorially delimited data (`MUNIC_RES = 314330`), standardized 5 pediatric strata (`0–17`), and traceable diagnostic grouping to support public-health discussions without unverified causal claims. |
| **Data Engineering & Technology** | Real-world application of acquisition control, cryptographic integrity, crash-resilient execution manifests, automated testing, and static-vs-backend separation. |

> **Scope Disclaimer:** This project is strictly a **data engineering, organization, and epidemiological analysis infrastructure**—not a clinical diagnostic or patient treatment decision system.

---

## 6. Project Objectives

- **General Objective:** Develop a reproducible Data Engineering and Data Science solution applied to public health using SIH/SUS data to acquire, organize, validate, and analyze hospital admission records related to mental and behavioral health among residents aged **0–17** in **Montes Claros, MG (2015–2025)**.
- **Specific Objectives:**
  1. Implement controlled data acquisition procedures with safety gates and original-file preservation.
  2. Automate decompression, transformation, validation, reporting, and snapshot synchronization stages.
  3. Inspect and document SIH/SUS variables directly against real microdata (`docs/data_dictionary.md`).
  4. Codify verifiable quality rules (`COD_IDADE`, `MUNIC_RES`, dates, `IDENT`, `DIAS_PERM`, `VAL_TOT`) in Python.
  5. Maintain relational SQL schema and analytical queries aligned with AIH-unit safeguards (`sql/`).
  6. Support subsequent Power BI visual exploration after historical validation.
  7. Document readmission, `IDENT`, ICD-10, and 2025 coverage limitations explicitly.
  8. Guarantee transparency, auditability, and reproducibility through automated tests.

---

## 7. Scope and Epidemiological Delimitation

| Dimension | Defined Criterion |
| :--- | :--- |
| **Municipality of residence** | **Montes Claros (MG)** via `MUNIC_RES = "314330"` (6-digit IBGE verified in `RDMG2401.dbc`); `MUNIC_MOV` retained supplementary only |
| **Target population** | Residents aged **0 to 17 years** (`COD_IDADE` + `IDADE` normalized) |
| **5 Age strata** | `< 1 year` · `1–4 years` · `5–9 years` · `10–14 years` · `15–17 years` |
| **Intended period** | **2015 to 2025** (*monthly consolidation of 2025 must be verified prior to full-year comparison*) |
| **Primary source & setting** | **SIH/SUS (`RD` reduced AIH microdata)** via DATASUS — **exclusively hospital admissions** |
| **ICD-10 target groups (`DIAG_PRINC`)** | Mutually exclusive primary assignment: **Depressive episodes** (`F32–F33`), **Other mood disorders** (`F30–F31`, `F34–F39`), **Other Chapter V mental/behavioral disorders** (`F00–F29`, `F40–F99`), and **Intentional self-harm** (`X60–X84`) |

---

## 8. Technical Architecture

```text
  [1] DATASUS / SIH-SUS (Official FTP · RD*.dbc microdata)
               │
               ▼
  [2] Extraction Harness — HEALTH DATA ACQUISITION MANAGER (acquisition/)
      • Local GUI (Streamlit: acquisition/app.py) & CLI (acquisition/cli.py)
      • Mode 1: Manual DBC Import | Mode 2: Controlled Pilot/Annual | Mode 3: 2015–2025 (CLI Gated)
      • SHA-256 verification, duplicate guard, manifests (logs/manifests/), JSONL history
               │
               ▼
  [3] Python + Pandas ETL, Quality, Factorial & Historical Engine (src/)
      • extract_pilot.py (ASCII-safe pyreaddbc decompression, CSV/Parquet export)
      • transform_clean.py (Stage 1–3 funnel, multi-reason rejection tracking)
      • validate_data.py (blocking errors vs. epidemiological & LOS/value warnings)
      • epidemiological_analytics.py, annual_analytics.py & historical_analytics.py
        (Cap. V × Age, DIAGSEC1..9, X60–X84, plausibility flags, 6-dim factorial, 2015–2025)
               │
               ▼
  [4] SQLite Star Schema & Power BI Semantic Layer (src/sql_warehouse.py, sql/, bi/)
      • Verified SQLite Star Schema (5 dims + 2 facts + 7 views, SQL == Python across 10 checks)
      • LGPD-pseudonymized Parquet/CSV export + Power BI DAX, Power Query M & Quantum theme
               │
               ▼
  [5] Reproducibility, Security & Observatory Workspace (tests/, docs/, assets/, index.html)
      • Automated Pytest suite, security_guard static audit, SHA-256 integrity manifest
      • GitHub Pages Unified Workspace: Cover + 5-Folder Directory + Global Search + Mobile Drawer
```

### Repository Organization (100% English File Structure · Bilingual Web UI)
- **`acquisition/`** — Extraction Harness (`cli.py`, Streamlit `app.py`, shared `services/` including `coverage_checker.py`, `dashboard_sync.py`, `security_guard.py`).
- **`src/`** — ETL, validation, epidemiological & factorial analytics (`epidemiological_analytics.py`), annual/historical consolidators (`annual_analytics.py`, `historical_analytics.py`), and Stage 2 warehouse builder (`sql_warehouse.py`).
- **`sql/`** — Relational English Star Schema (`schema.sql`), 7 BI analytical views (`views_powerbi.sql`), and 10 AIH-unit SQL verification queries (`epidemiological_queries.sql`).
- **`bi/`** — Stage 3 Power BI semantic package (`dax_measures.dax`, `power_query_m/load_star_schema.pq`, `theme_quantum_sihsus.json`, `POWERBI_INTEGRATION_GUIDE.md`).
- **`core/`** — Layer A shared infrastructure (`dbc_adapter.py`, `contracts.py` with `PEDIATRIC_ENVELOPE_0_17` & `Pandera 0.37.1`, `bronze.py` neutral ingestion reusing the single `132`-DBC repository, `duckdb_engine.py`, and `protocol_gate.py` for the **Menu Especial** checkpoint).
- **`studies/`** — Layer B isolated pediatric (`0–17y`) research protocols sharing the Bronze source without mixing denominators: **`study_a_pediatric_mh`** (`314330`), **`study_b_scorpionism`** (`T63.2 + X22`), and **`study_c_covid19`** (`B34.2` & `U07.1/U07.2`).
- **`assets/`** — Modular Observatory Design System CSS (`assets/css/`) and JS (`assets/js/project-profile.js`, `navigation-schema.js`, `scroll-manager.js`, `search-index.js`, `niche-icons.js`, `workspace-shell.js`) with `?v=5.7.0` cache-busting and CSP-safe inline SVGs for offline `file://` & GitHub Pages compatibility.
- **`tests/`** — Automated unit, warehouse, BI, epidemiological, security, and UI architecture checks (`tests/`).
- **`docs/` & `docs/study_plan/`** — Technical reports ([docs/historical_2015_2025_report.md](./docs/historical_2015_2025_report.md)), release notes ([docs/RELEASE_NOTES_v4.0.0.md](./docs/RELEASE_NOTES_v4.0.0.md)), clinical plausibility audit ([docs/clinical_plausibility_audit_2015_2025.md](./docs/clinical_plausibility_audit_2015_2025.md)), data dictionary, security audit, and English-standardized study docs ([docs/study_plan/](./docs/study_plan/README.md) with `notes/week-01..04.md`, `schedule.md`, `resources.md`).
- **`index.html`** — Single root bilingual (`EN` / `PT-BR`) Observatory Workspace (GitHub Pages entry point & local CLI/Streamlit sync target).

---

## 9. Extraction Harness

Think of `src/` as the data-processing engine and **`acquisition/`** as its **operational control layer and safety belt**:

1. **Mode 1 — Manual Import (`import-dbc`):** Accepts a local `.dbc` file, verifies extension, non-zero byte size, and real decompression (`pyreaddbc`), computes SHA-256 to prevent duplicates, copies into `data/raw/sihsus/` without altering or overwriting originals, and writes `.meta.json` provenance.
2. **Mode 2 — Controlled Pilot & Single-Year Cohort (`download-pilot` / `run-pilot` / `run-annual`):** Permits **one selected UF + competency month** (or up to **12 months of one authorized reference year**, e.g. `2024`); checks remote availability and byte size on `ftp.datasus.gov.br` before promoting `.part` → `.dbc`, logs `source_url` and `source_sha256`, executes ETL + validation + reconciliation reports, and detects duplicate runs.
3. **Mode 3 — Complete Series 2015–2025 (`full-extract`):** Protected by explicit confirmation phrase gating (`pilot_approved: true`, `full_extraction_enabled: true`, and `--confirm AUTHORIZE_FULL_2015_2025`). Executed safely on local hardware across all `132/132` monthly competencies (`MG 2015-01..2025-12`). Static frontend changes can never authorize or execute real extractions.

---

## 10. Pipeline, Development Stages & Actual Implementation Status

| Component | Current Status | Evidence |
| :--- | :--- | :--- |
| Extraction Harness CLI & Shared Services (`acquisition/`) | **IMPLEMENTED AND TESTED** | Verified via `pytest` & `132/132` real 2015–2025 runs (`exec-*` manifests, SHA-256 duplicate guard) |
| Temporal Coverage Matrix (`coverage_checker.py`) | **IMPLEMENTED AND TESTED** | Audits all 132 competencies (`2015–2025`): **`132/132` validated (`MG 2015-01..2025-12`)**, `0` pending ([docs/temporal_coverage_report.md](./docs/temporal_coverage_report.md)) |
| Streamlit Local Interface (`acquisition/app.py`) | **IMPLEMENTED, IMPORT-TESTED** | Python module & syntax verified; includes SQL Warehouse & Mode 3 tabs for local use |
| Python ETL, Factorial & Historical Engine (`src/`) | **IMPLEMENTED AND TESTED** | Stage 1–4 reconciliation, factorial profiling & `historical_analytics.py` verified on `132/132` months (`46,134` `0–17` AIHs, `715` Cap. V, `0` invalid dates) |
| SQLite Star Schema & Views (`sql/`, `src/sql_warehouse.py`) | **IMPLEMENTED & SQLITE-VERIFIED (`SQL == Python`)** | `5` dims + `2` facts (`46,134` AIHs, `fact_secondary_diagnoses` row total `suppr.` protecting `<5` rows in `DIAGSEC2..9`; `4,792` unique AIHs with `DIAGSEC1`), `7` BI views, `10/10` reconciled queries, `14` Parquet/CSV exports |
| Power BI `.pbip` Project (`bi/`) | **PRE-WIRED (`.pbix` DESKTOP REFRESH PENDING)** | `bi/sihsus_analytics.pbip`: `8` M partitions (`pWarehouseFolder`), `30` DAX measures (`<5` safe), `20` `visualContainers` across `4` pages, Quantum theme |
| Bilingual Static Dashboard (`index.html` + `assets/`) | **IMPLEMENTED AND TESTED** | Headless Edge (`375×812`..`1440×900`, `0px` overflow) + Charts 1–8 + `2015–2025`/`2024`/`2024-01` scope switcher + SQL/BI showcase |
| Full Historical Extraction 2015–2025 (`Mode 3`) | **VALIDATED (`132/132` · CLI GATED)** | Completed with `0` errors & balanced reconciliation; CLI confirmation phrase guardrail retained |

> **Static Web vs. Local Execution:** GitHub Pages (`index.html`) is strictly a **static client-side viewer and interactive demonstration sandbox**. It does **not** execute Python or connect to DATASUS FTP; however, evaluators can inspect the audited demo snapshot or import local `.json`/`.jsonl` logs generated by the real Python Harness without overwriting the demonstration snapshot.

---

## 11. Data Dictionary Highlights (`10 Core + 3 Complementary Fields`, `RDMG2401.dbc`)

Verified across `122,143` MG rows (`113` source columns) and cross-checked against official DATASUS layout **`IT_SIHSUS_1603.pdf`** — complete `#1–#10` + `C1–C3` breakdown in [docs/data_dictionary.md](./docs/data_dictionary.md):

- **10 Core Configured Fields (`config/project_config.yaml`):**
  1. `MUNIC_RES` — 6-digit IBGE municipality of residence (`"314330"` = Montes Claros, MG; primary filter).
  2. `MUNIC_MOV` — 6-digit IBGE municipality of hospitalization (supplementary analysis only).
  3. `DIAG_PRINC` — 3–4 char uppercase ICD-10 principal diagnosis (`0` nulls/blanks in `122,143` MG rows).
  4. `SEXO` — `'1'` (Male) and `'3'` (Female) in RD microdata (not `'2'`).
  5. `IDADE` — integer age interpreted strictly alongside `COD_IDADE`.
  6. `DT_INTER` — `YYYYMMDD` admission date string (listed as `DI_INTER` alias in `IT_SIHSUS_1603.pdf`; `2024-01` contains admissions from `2023` & `2024`).
  7. `DT_SAIDA` — `YYYYMMDD` discharge date string (`0` missing/invalid dates and `0` rows with `DT_SAIDA < DT_INTER` across `122,143` MG rows & `2,803` MOC rows).
  8. `DIAS_PERM` — non-negative integer length of stay (`0` nulls/negatives in `2,803` MOC rows).
  9. `VAL_TOT` — non-negative float total AIH value in BRL (`0` nulls/negatives in `2,803` MOC rows).
  10. `IDENT` — `char(1)` AIH type identifier (*Identificação do tipo da AIH* per `IT_SIHSUS_1603.pdf`): observed `'1'` (`121,572` MG / `407` 0–17) and `'5'` (`571` MG / `0` MOC); complete numeric domain table flagged as pending external *Manual Técnico Operacional do SIH/SUS* check (see Section 13.4).
- **3 Essential Complementary Structural Fields:**
  - `C1 · COD_IDADE` — `'2'`=days (`0–30` → `<1 yr`), `'3'`=months (`1–11` → `<1 yr`), `'4'`=years (`1–99`), `'5'`=`100+` (`100 + IDADE`).
  - `C2 · DIAGSEC1..DIAGSEC9` (paired with `TPDISEC1..9`) — active secondary ICD-10 fields (`DIAG_SECUN` is zeroed `'0000'` from `201501` onwards per `IT_SIHSUS_1603.pdf`).
  - `C3 · SEQ_AIH5` — `char(3)` long-stay sequence (*Sequencial de longa permanência (AIH tipo 5)* per `IT_SIHSUS_1603.pdf`; observed `'000'` across all `RDMG2401.dbc` rows including `IDENT='5'`).

### Temporal Coverage Matrix (`2015–2025`)
Generated directly from local raw files, integrity checks, and `logs/execution_history.jsonl` via `python -m acquisition.cli coverage-matrix` ([docs/temporal_coverage_report.md](./docs/temporal_coverage_report.md)):
- **Total monthly competencies in scope (`MG`, `2015–2025`):** `132` (`12 months × 11 years`)
- **Available & Validated (`AVAILABLE_VALIDATED`):** `132` (`2015-01` .. `2025-12`, complete 11-year MG cohort `RDMG1501.dbc` .. `RDMG2512.dbc`)
- **Pending / Integrity Failures / Missing Files:** `0` (`full_series_complete = True`)

---

## 12. Reproducibility and Quality Assurance

1. **Data dictionary:** [docs/data_dictionary.md](./docs/data_dictionary.md)  
2. **Transformation & expansion rules:** [docs/transformation_rules.md](./docs/transformation_rules.md) · [docs/METHODOLOGY.md](./docs/METHODOLOGY.md) · [docs/EPIDEMIOLOGICAL_EXPANSION.md](./docs/EPIDEMIOLOGICAL_EXPANSION.md) · [docs/annual_2024_report.md](./docs/annual_2024_report.md) · [docs/historical_2015_2025_report.md](./docs/historical_2015_2025_report.md) · [docs/study_plan/](./docs/study_plan/README.md)  
3. **Configuration:** [config/project_config.yaml](./config/project_config.yaml)  
4. **Modular Python, SQL & BI code:** [src/](./src/), [acquisition/](./acquisition/), [sql/](./sql/), [bi/](./bi/)  
5. **Security & integrity governance:** [SECURITY.md](./SECURITY.md) · [docs/SECURITY_AUDIT.md](./docs/SECURITY_AUDIT.md) · [docs/PROMPT_SECURITY.md](./docs/PROMPT_SECURITY.md) · [PROJECT_INTEGRITY_MANIFEST.json](./PROJECT_INTEGRITY_MANIFEST.json)  
6. **Authorship & IP provenance:** [AUTHORS.md](./AUTHORS.md) · [COPYRIGHT.md](./COPYRIGHT.md) · [PROJECT_ORIGIN.md](./PROJECT_ORIGIN.md) · [INTELLECTUAL_PROPERTY.md](./INTELLECTUAL_PROPERTY.md) · [CREATOR_GLOSSARY.md](./CREATOR_GLOSSARY.md)  
7. **Pinned dependencies:** [requirements.txt](./requirements.txt)  
8. **Automated test suite (`182` tests):** [tests/](./tests/) · **First-Person Diary & Build Journal:** [docs/AUTHOR_DEVELOPMENT_DIARY.md](./docs/AUTHOR_DEVELOPMENT_DIARY.md) · [docs/BUILD_JOURNAL.md](./docs/BUILD_JOURNAL.md) · [docs/DIARY_SYNC_PROTOCOL.md](./docs/DIARY_SYNC_PROTOCOL.md) · [docs/AI_DISCLOSURE_AND_PROVENANCE.md](./docs/AI_DISCLOSURE_AND_PROVENANCE.md) · **Plausibility Audits:** [docs/clinical_plausibility_audit_2024.md](./docs/clinical_plausibility_audit_2024.md) · [docs/clinical_plausibility_audit_2015_2025.md](./docs/clinical_plausibility_audit_2015_2025.md)

---

## 13. Readmissions and Methodological Limitations

> **Versão equivalente em Português:** Disponível integralmente na aba **Escopo Completo (README) → PT-BR** do painel interativo ([index.html](./index.html)) como *6. Reinternações e Limitações Metodológicas*.

### 13.1. Background
Investigating hospital readmissions is central to understanding hospital service utilization, severe clinical recurrence, and continuity of outpatient vs. inpatient mental healthcare for children and adolescents.

### 13.2. Individual Identification Limitations
Public **SIH/SUS (`RD`) microdata do not contain a stable, persistent individual patient identifier** (such as a verified national longitudinal patient key) capable of reliably linking separate hospitalizations to the same person over time. Therefore, **distinct AIH records cannot automatically be attributed to the same individual**.

### 13.3. Distinguishing AIHs, Hospital Admissions, and Patients
These three units of observation are **not interchangeable**:
- **AIH administrative record:** A billing/authorization unit issued under SIH/SUS (`N_AIH` + `IDENT`). A single prolonged hospital stay can generate more than one AIH (e.g., initial authorization plus long-stay continuation billing).
- **Hospitalization event (admission episode):** A clinical episode of inpatient care from admission (`DT_INTER`) to discharge (`DT_SAIDA`).
- **Individual patient:** A unique child or adolescent—which **cannot be reliably counted** from anonymized public RD microdata alone.

### 13.4. `IDENT` Field Analysis and Documentary Verification Status
Inspection of both primary official DATASUS layout documentation (`IT_SIHSUS_1603.pdf`, `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Doc/IT_SIHSUS_1603.pdf`) and real pilot microdata (`RDMG2401.dbc`) established:
- **Verified in `IT_SIHSUS_1603.pdf`:** Field 7 `IDENT` (`char(1)`) is officially defined as *"Identificação do tipo da AIH"*, and Field 67 `SEQ_AIH5` (`char(3)`) is officially defined as *"Sequencial de longa permanência (AIH tipo 5)"*.
- **Observed in `RDMG2401.dbc`:** `IDENT = '1'` (`121,572` MG / `2,803` MOC / `407` target `0–17`) and `IDENT = '5'` (`571` MG / `0` MOC), with `SEQ_AIH5 = '000'` across all rows including `'5'` in that single competency.
- **Residual Pending Validation:** Because `IT_SIHSUS_1603.pdf` lists field names/sizes without printing the complete code-value table (`'1'`, `'3'`, `'5'`), exact administrative subtype definitions remain explicitly **flagged as pending verification against the complete *Manual Técnico Operacional do SIH/SUS* (`SISAIH01`)** before multi-year quantitative aggregation.
- Under all circumstances, a continuation AIH must **never** automatically be counted as an independent new hospitalization or a patient readmission.

### 13.5. Limitations in Calculating Readmission Rates
Without authorized patient-level record linkage, **this project does not compute or report individual readmission rates** as though children or adolescents were tracked longitudinally. Published metrics are strictly restricted to **AIH record counts** stratified by `IDENT`, age stratum, sex, and ICD-10 group.

### 13.6. Future Research Opportunities
Future longitudinal studies—conducted under formal ethics approval, institutional authorization, and Brazil’s Data Protection Law (**LGPD**)—could link SIH/SUS records with authorized identifiers to examine:
- Recurrence of psychiatric hospital admissions in youth;
- Inter-admission time intervals;
- Continuity of care between hospital discharge and psychosocial care centers (CAPS);
- Longitudinal hospital utilization trajectories.

### Positioning Statement
> **Recognizing the limitations of individual identification and avoiding conclusions that cannot be supported by the available data are essential to scientific quality, transparency, and reproducibility.**

---

## 14. Scientific Limitations and Responsibility

- Never equate **AIH counts** with **unique patients**.
- Hospital admissions capture severe inpatient episodes billed to SUS—never total population mental health incidence or prevalence.
- **Intentional self-harm (`X60–X84`) ≠ Suicide attempts:** coding in emergency/inpatient settings does not automatically establish suicidal intent; both concepts must remain explicitly separated.
- **2025 coverage:** verify monthly DATASUS consolidation status directly before comparing 2025 against full prior years.

---

## 15. Results and Current Status (Audited Pilot `RDMG2401.dbc`)

Verified real pilot execution (`exec-20261210T081424Z-ede190`, `pipeline_version=1.1.0`, `rules_version=2024.1-pilot-verified`, `validation_status=PASSED`):

| Stage / Metric | Remaining AIHs | Excluded in Stage | Mathematical Verification |
| :--- | ---: | ---: | :--- |
| Stage 0 · Raw AIHs read (`MG / 2024-01`) | `122,143` | `0` | Raw `RDMG2401.dbc` input |
| Stage 1 · Primary residence filter (`MUNIC_RES = 314330`) | `2,803` | `119,340` | `122,143 − 119,340 = 2,803` |
| Stage 2 · Age range `0–17` (`COD_IDADE` normalized) | `407` | `2,396` | `2,803 − 2,396 = 407` |
| Stage 3 · Date consistency (`DT_SAIDA >= DT_INTER`) | `407` | `0` | `407 − 0 = 407` (`0` missing/invalid overall or MOC) |
| Stage 4 · Core quality (`DIAG_PRINC` & `IDENT` non-blank) | `407` | `0` | `407 − 0 = 407` (`0` missing/blank overall or MOC) |
| **Target Municipality Rejected (`Stages 2 + 3 + 4`)** | — | **`2,396`** | `2,803 − 407 = 2,396` |
| **All-Stage Unique Rejected Records (`Stages 1..4`)** | — | **`121,736`** | `122,143 − 407 = 121,736` |

- **Records failing multiple rules simultaneously:** `105,063` overall (records outside `314330` that also fell outside ages `0–17`; `0` multi-rule failures within `314330`), tracked in `ALL_REJECTION_REASONS` without double-counting unique records (`reconciliation_balanced = True`).
- **Validated Montes Claros `0–17` Age Strata (`407` AIHs, `IDENT = '1'`):** `< 1 year`: `153` · `1–4 years`: `69` · `5–9 years`: `96` · `10–14 years`: `44` · `15–17 years`: `45`.
- **Mutually Exclusive Primary ICD-10 Groups (`407` AIHs):** `Depressive episodes (F32–F33)`: `supr.` · `Other mood disorders (F30–F31, F34–F39)`: `0` · `Other Chapter V (F00–F29, F40–F99)`: `<5` *(Total Chapter V `F00–F99` = `10` AIHs; primary `<5` + complementary suppression applied under LGPD Art. 14 / ECA)* · `Intentional self-harm (X60–X84)`: `0` · `Other pediatric hospitalizations`: `397`.

### 15.1. Epidemiological Expansion Summary (`RDMG2401.dbc`, Verified)
Computed deterministically via [src/epidemiological_analytics.py](./src/epidemiological_analytics.py) and synchronized into the interactive dashboard tab **Epidemiological Analytics** (full tables in [docs/EPIDEMIOLOGICAL_EXPANSION.md](./docs/EPIDEMIOLOGICAL_EXPANSION.md)):
- **Chapter V Primary × Age (`10` AIHs):** `F32–F33` (`supr.`; age strata `<5` suppressed) · `F30–F31, F34–F39` (`0`) · `Other Cap. V` (`<5`; age strata `<5` suppressed). *(Exact `1–4` cells and `F32–F33` vs. `Other Cap. V` split suppressed under LGPD Art. 14 / ECA; see [docs/EPIDEMIOLOGICAL_EXPANSION.md](./docs/EPIDEMIOLOGICAL_EXPANSION.md).)*
- **Secondary Chapter V Across Non-Primary Accepted AIHs (`397` AIHs):** `42` carried non-psychiatric secondary ICD-10 codes (`DIAGSEC1..9` / `TPDISEC1..9`), `355` carried no secondary code, and **`0`** carried a Chapter V secondary code (`DIAG_SECUN` is structurally zeroed `'0000'` per DATASUS post-201501 spec).
- **Intentional Self-Harm (`X60–X84`) Cohort Groups A / B / C:** **`0`** AIHs across all diagnostic positions in `RDMG2401.dbc`. *Rule preserved: `X60–X84` is never equated with suicide attempt without clinical confirmation.*
- **Length of Stay (`DIAS_PERM`, `407/407` non-null):** Chapter V (`n = 10`): `42` total days, mean **`4.20`**, median **`2.0`**, range `0–12`, SD `4.02`; Other pediatric AIHs (`n = 397`): mean **`5.92`**, median **`3.0`**, range `0–97`; All accepted (`n = 407`): mean **`5.88`**, median **`3.0`**, `63` zero-day stays.

### 15.2. 12-Month 2024 Annual Cohort Summary (`RDMG2401`..`RDMG2412`, Verified)
Consolidated automatically across all `12/12` validated monthly competencies of `MG / 2024` via [src/annual_analytics.py](./src/annual_analytics.py) and reported in [docs/annual_2024_report.md](./docs/annual_2024_report.md):
- **Annual Reconciliation (`reconciliation_balanced = True`):** `1,558,079` raw MG AIHs → `34,454` Montes Claros (`314330`) → **`5,281`** accepted `0–17` AIHs (`5,281` unique `N_AIH` across months, `0` cross-month repeats; `29,173` rejected in MOC; `1,552,798` all-stage rejected) → **`115`** principal Chapter V (`F00–F99`) AIHs.
- **Peak AIH Volume Months (Chapter V `F00–F99` — inpatient billing counts, not population prevalence or incidence):** **`2024-08` (August)** & **`2024-12` (December)** tied with **`13` AIHs (`11.3%` each)**; all accepted `0–17` peak was **`2024-05` (`536` AIHs, `10.1%`)**. *(Guardrails: `AIH ≠ unique patient` · `X60–X84 ≠ confirmed suicide attempt` · `MUNIC_RES ≠ MUNIC_MOV`.)*
- **Dominant Age Stratum (Chapter V):** **`15 to 17 years`** (`74` AIHs, **`64.3%`** of annual Cap. V; overall `0–17` dominant stratum: `< 1 year` with `1,806`).
- **Top Chapter V Pathology in Dominant Age Stratum (`15–17 years`):** Category **`F32`** (*Depressive episode*, `suppr.` — complementary suppression protecting `F33` `<5` split, see [docs/annual_2024_report.md](./docs/annual_2024_report.md)); Specific code **`F329`** (`13` AIHs, `17.6%`).
- **Top Chapter V Pathology Overall (`2024` Closure):** Category **`F32`** (*Depressive episode*, `suppr.` — complementary suppression protecting `F320` `<5` 4-char split); Specific code **`F329`** (`20` AIHs, `17.4%`), followed by `F01` (`9`, `7.8%`), `F20` (`8`, `7.0%`), and `F33` (`6`, `5.2%`).

### 15.3. Full 2015–2025 Historical Series, Factorial Profile & SQL Warehouse (`132/132` Validated)
Executed across all `132/132` monthly `RDMG*.dbc` competencies via [src/historical_analytics.py](./src/historical_analytics.py) and loaded into SQLite via [src/sql_warehouse.py](./src/sql_warehouse.py) ([docs/historical_2015_2025_report.md](./docs/historical_2015_2025_report.md)):
- **11-Year Reconciliation (`reconciliation_balanced = True`):** **`14,430,324`** raw MG AIHs → **`298,329`** Montes Claros (`MUNIC_RES = 314330`, `-14,131,995` out-of-municipality) → **`46,134`** accepted pediatric `0–17` AIHs (`46,134` unique `N_AIH`, `0` cross-month duplicates, `0` invalid dates) → **`715`** Chapter V (`F00–F99`) principal AIHs (`709` plausible after flagging `6` under-5 anomalies).
- **Yearly Evolution & Peak:** `2015: 42` · `2016: 25` · `2017: 14` · `2018: 44` · `2019: 42` · `2020: 44` · `2021: 75` · `2022: 95` · `2023: 94` · `2024: 115` · **`2025: 125`** (peak year, out of `5,389` total `0–17` AIHs); depressive episodes (`F32–F33`): **`282`** AIHs (`supr.` plausible count after `<5` under-5 anomaly flag — see [docs/clinical_plausibility_audit_2015_2025.md](./docs/clinical_plausibility_audit_2015_2025.md)); self-harm (`X60–X84`): **`28`** AIHs (`11` plausible, `0` linked to Chapter V); secondary Chapter V: **`0`**; `Y10–Y34`: **`21`**; `T36–T50`: **`155`**; plausibility flags: **`29`** (`23` HIGH, `6` REVIEW); `DIAGSEC1` filled: **`4,792`** unique AIHs (`fact_secondary_diagnoses` row total `suppr.` to protect `<5` rows in `DIAGSEC2..9`).
- **Factorial Highlights (`715` Cap. V AIHs):** Female share shifts from **`46.5%`** overall (`0–17`) to **`63.1%`** in Chapter V (`451` vs. `264`) and **`80.9%`** in Depressive Episodes (`F32–F33`, `228/282`); **`93.8%`** urgency admissions (`CAR_INT = 02`, `671/715`); **`>99%`** local retention (`MUNIC_MOV = 314330`; outside-municipality `<5` & complementary `suppr.` protected); `ESPEC 87`: **`66.3%`** (`474`); **`0`** in-hospital deaths (`MORTE = 1`, `0.0%` vs. `621` / `1.35%` across all `46,134` pediatric AIHs); Q1–Q4 distribution: `135 / 177 / 181 / 222` (`56.4%` H2); mean Chapter V LOS: **`4.61`** days.
- **SQLite Star Schema Verification:** `5` dimensions + `2` fact tables + `7` BI views (`sql/views_powerbi.sql`), **`10/10` queries verified**, **`sql_vs_python_reconciled = True`**, and **`14`** LGPD-sanitized `.parquet`/`.csv` tables exported for Power BI (`bi/`).

### 15.4. Multi-Niche Expansion (`2015–2025`): Study B (Scorpionism) & Study C (COVID-19, Active `2020–2025`)
Reusing the single `132`-DBC Neutral Bronze layer (`1,982,744` pediatric `0–17` AIHs across Minas Gerais, IBGE Censo 2022 denominator = `4,517,400`), without duplicating raw downloads:
- **Study B — Pediatric Scorpionism (`2015–2025`, `132/132` months):** **`5,515`** `DIAG_PRINC = T63.2` AIHs **occurring in MG** (`5,485` **MG residents treated in MG**, `30` other-UF residents, `0` unknown/invalid; resident-aligned IBGE 2022 rate: **`11.04/100k/yr`**, **`121.42/100k`** 11y cum., Garwood `95% CI 118.23–124.68` — excludes MG residents treated outside MG), with `3,209` paired with `X22`, **`73.87%` (`4,074`) aged `<=7` years** and **`88.29%` (`4,869`) aged `<=10` years**, `405` ICU admissions, `70` in-hospital deaths, median LOS `2.0d` (IQR `1–2`), and `R$ 2,171,497.18` `VAL_TOT` (`100%` completeness).
- **Study C — Pediatric COVID-19 (`2020–2025` active window, `72/72` months from first 2020 cases; `2015–2019 = 0` pre-pandemic negative control):** **`3,992`** deduplicated `B34.2` AIHs **occurring in MG** (`3,823` primary `DIAG_PRINC` + `169` secondary-only; **`3,967` MG residents treated in MG** union / `3,798` primary, `25` other-UF residents, `0` unknown/invalid; resident-aligned IBGE 2022 rate: **`14.64/100k/yr`**, **`87.82/100k`** 6y cum., Garwood `95% CI 85.10–90.59` — excludes MG residents treated outside MG; WHO `U07.1`/`U07.2` = `0`), concentrated in infants `<1y` (`1,479` AIHs, `37.05%`), with `527` ICU admissions, `97` in-hospital deaths, median LOS `4.0d` (IQR `2–6`), and `R$ 9,903,941.97` `VAL_TOT` (`100%` completeness).

---

## 16. Execution Instructions (Windows PowerShell)

```powershell
# 1. Enter repository root and install dependencies
cd "<path-to-repository>\sihsus-pediatric-observatory"
pip install -r requirements.txt

# 2. Run automated test suite
pytest -v

# 3. Launch local Streamlit Acquisition Harness (GUI)
python -m streamlit run acquisition/app.py

# 4. Run single pilot, 12-month cohort, controlled Mode 3 (2015-2025), SQL warehouse & audits
python -m acquisition.cli check-remote --uf MG --year 2024 --month 12
python -m acquisition.cli run-annual --uf MG --year 2024 --download-missing
python -m acquisition.cli full-extract --uf MG --confirm AUTHORIZE_FULL_2015_2025
python -m acquisition.cli build-warehouse --uf MG --historical
python -m acquisition.cli audit-plausibility --uf MG --year 2024 --export-local-csv --write-public-md
python -m acquisition.cli coverage-matrix --uf MG
python -m acquisition.cli security-audit
python -m acquisition.cli build-manifest
python -m acquisition.cli history

# 5. Shared Neutral Bronze, Menu Especial gate & local gzip preview server
python -m acquisition.cli bronze-ingest --scope annual2024 --uf MG
python -m acquisition.cli gate-review --study study_c_covid19 --decision REVIEW_AND_PROCEED
python -m acquisition.cli serve-dashboard --port 8080

# 6. Synchronize static dashboard snapshot with latest execution logs & warehouse summary
python -m acquisition.cli sync-dashboard

# 7. Publish updates via isolated branch + Pull Request (main enforces PR ruleset)
git checkout -b <branch-name>
git add README.md index.html assets/ bi/ core/ studies/ docs/ acquisition/ src/ config/ sql/ tests/ manifests/ PROJECT_METADATA.json PROJECT_INTEGRITY_MANIFEST.json
git status --short
git commit -m "v5.7.0: <concise change summary>"
git push -u origin <branch-name>
```

---

## 17. Intellectual Property, Attribution & Security Notice

- **License:** Released under the **Apache License, Version 2.0** — see [LICENSE](./LICENSE).
- **Creator & Copyright Holder:** **Gabriel Gomes da Silva** (`GOMESAI`) — see [AUTHORS.md](./AUTHORS.md), [COPYRIGHT.md](./COPYRIGHT.md), [PROJECT_ORIGIN.md](./PROJECT_ORIGIN.md), [INTELLECTUAL_PROPERTY.md](./INTELLECTUAL_PROPERTY.md), and [CREATOR_GLOSSARY.md](./CREATOR_GLOSSARY.md).
- **Security Policy & Vulnerability Reporting:** See [SECURITY.md](./SECURITY.md) and [docs/SECURITY_AUDIT.md](./docs/SECURITY_AUDIT.md). All published repository files are verifiable against SHA-256 digests in [PROJECT_INTEGRITY_MANIFEST.json](./PROJECT_INTEGRITY_MANIFEST.json).
- **ECA Age-Terminology & Scientific Rigor Standard:** Under Brazil's Statute of the Child and Adolescent (ECA, Law 8,069/1990), *children* are aged `<12` and *adolescents* `12–17`; the `0–17` cohort is strictly termed **`children and adolescents aged 0–17`** (`crianças e adolescentes` / `infantojuvenil`), reserving *Pediatric* for the technical observatory/service name. Methodological benchmarks follow *Epidemiologia e Serviços de Saúde*, *Cadernos de Saúde Pública*, *Revista de Saúde Pública*, *Jornal de Pediatria*, *Revista Brasileira de Epidemiologia*, *BMC Public Health*, *PLOS ONE*, *BMJ Open*, *The Lancet Child & Adolescent Health*, and *Pediatrics*.
- **Triad Seal Status (`Ptah · Ma'at · Thoth`):** Reference seal image `media_1797967364202_2fc2e0ad.jpg` (`209,329` bytes, SHA-256 `9d2cb11f6cda5e46a035962849485fcf7da0e6036fccdb71ba93dc6a6c43890c`) is **not** embedded as `VERIFIED EVIDENCE` in the live UI yet while `Ma'at`'s veto keeps `D7 = 1/3` and `D12 = 1/3` (`IN DEVELOPMENT` / unsealed pending live browser/screen-reader/mobile verification).
- **Thoth Temporal Wave, Visual Identity & Neo-Blue Triad Seal:** Implemented via [studies/thoth_wave_engine.py](./studies/thoth_wave_engine.py), [assets/js/thoth-wave-data.js](./assets/js/thoth-wave-data.js), [assets/js/thoth-wave-ui.js](./assets/js/thoth-wave-ui.js) (Month + month-range / Year / 2015–2025 scales, indicator selector with 95% CI band, canonical age-band small multiples, privacy aggregation ladder, and 3-tier Ma'at questions), [assets/js/niche-icons.js](./assets/js/niche-icons.js) (synaptic brain, articulated scorpion tail, COVID-19 crown), and [assets/js/triad-seal.js](./assets/js/triad-seal.js) (neo-blue translucent seal with continuous GPU glow/orbit/synapse); documented in [docs/AUTHOR_DEVELOPMENT_DIARY.md](./docs/AUTHOR_DEVELOPMENT_DIARY.md) (Entries `58–62`).
