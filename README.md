# SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)

*Observatório Pediátrico de Internações SIH/SUS (0–17 anos, 2015–2025)* · **Author:** Gabriel Gomes da Silva (`GOMESAI`) · **Release:** `v5.7.0`

> A descriptive, exploratory, privacy-preserving data engineering pipeline and epidemiological observatory organizing public **DATASUS / SIH-SUS** hospitalization microdata for **children and adolescents aged 0–17** (`2015–2025`, `132/132` monthly files collected) into **three isolated studies**: **A — Mental Health (Montes Claros/MG)**, **B — Scorpionism (Minas Gerais)**, and **C — COVID-19 (Minas Gerais, active 2020–2025)**.

[![Live Interactive Panel](https://img.shields.io/badge/Live_Panel-GitHub_Pages-2563eb?style=for-the-badge&logo=github)](https://gomesai.github.io/sihsus-pediatric-observatory/)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-0ea5e9?style=for-the-badge)](./LICENSE)
[![Stack](https://img.shields.io/badge/Stack-Python_%7C_DuckDB_%7C_SQLite_%7C_Power_BI-16a34a?style=for-the-badge)](#8-architecture-reproducibility--execution)
[![Data Source](https://img.shields.io/badge/Source-DATASUS_SIH%2FSUS-0f172a?style=for-the-badge)](#7-bibliographic-review--verified-official-sources)
[![Seal](https://img.shields.io/badge/Seal-IN_DEVELOPMENT-f59e0b?style=for-the-badge)](#9-governance-security-attribution--history)

> **Seal & Claim Freeze Status (`IN DEVELOPMENT`):** The **Triad of Judges** seal (`Ptah · Ma'at · Thoth`) remains strictly locked in **`IN DEVELOPMENT`** while external validation (started `2026-12-23`) is in progress (Diary Entries `1–81` reviewed & approved by author on `2026-12-27`). See [`P0_AUDIT_AND_ERRATA_2026_12_23.md`](./P0_AUDIT_AND_ERRATA_2026_12_23.md). Editorial reorganization does **not** constitute peer review, external validation, or institutional endorsement.

---

## Table of Contents

- [1. Overview of the Three Niches (`A → B → C`)](#1-overview-of-the-three-niches-a--b--c)
  - [Historical Origin & Integration Timeline](#historical-origin--integration-timeline)
- [2. Comparative Scope Table (`A / B / C`)](#2-comparative-scope-table-a--b--c)
- [3. Objectives by Niche](#3-objectives-by-niche)
  - [3.1. Niche A — Child & Adolescent Mental Health (`Montes Claros/MG`)](#31-niche-a--child--adolescent-mental-health-montes-clarosmg)
  - [3.2. Niche B — Pediatric Scorpionism (`Minas Gerais`)](#32-niche-b--pediatric-scorpionism-minas-gerais)
  - [3.3. Niche C — Pediatric COVID-19 (`Minas Gerais`, `2020–2025`)](#33-niche-c--pediatric-covid-19-minas-gerais-20202025)
- [4. Methods: Common Infrastructure & Per-Niche Specifics](#4-methods-common-infrastructure--per-niche-specifics)
- [5. Results by Niche (Internally Checked · `IN DEVELOPMENT`)](#5-results-by-niche-internally-checked--in-development)
  - [5.1. Niche A — Mental Health (`F00–F99`, Montes Claros/MG)](#51-niche-a--mental-health-f00f99-montes-clarosmg)
  - [5.2. Niche B — Scorpionism (`T63.2 · X22`, Minas Gerais)](#52-niche-b--scorpionism-t632--x22-minas-gerais)
  - [5.3. Niche C — COVID-19 (`B34.2`, Minas Gerais, `2020–2025`)](#53-niche-c--covid-19-b342-minas-gerais-20202025)
- [6. Limitations, Readmissions & Scientific Guardrails](#6-limitations-readmissions--scientific-guardrails)
- [7. Bibliographic Review & Verified Official Sources](#7-bibliographic-review--verified-official-sources)
- [8. Architecture, Reproducibility & Execution](#8-architecture-reproducibility--execution)
  - [8.1. Data Dictionary Highlights (`10 Core + 3 Structural Fields`)](#81-data-dictionary-highlights-10-core--3-structural-fields)
  - [8.2. Execution Instructions (Windows PowerShell)](#82-execution-instructions-windows-powershell)
- [9. Governance, Security, Attribution & History](#9-governance-security-attribution--history)

---

## 1. Overview of the Three Niches (`A → B → C`)

> **Interactive Observatory:** [**Open the Live Bilingual Panel (EN / PT-BR)**](https://gomesai.github.io/sihsus-pediatric-observatory/) — switch **Executive** / **Technical** modes to change analytical depth while keeping counts, scopes, and caveats identical.

### English (EN)
The **SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)** converts raw Brazilian public hospitalization files (`DATASUS / SIH-SUS`, `RDMG1501..2512.dbc`) into **one Neutral Bronze repository (`DuckDB 1.5.6` + `Pandera 0.37.1`)** feeding **three isolated epidemiological studies** with zero mixed denominators: **Niche A** (child & adolescent mental health in Montes Claros/MG), **Niche B** (pediatric scorpionism in Minas Gerais), and **Niche C** (pediatric COVID-19 in Minas Gerais, active `2020–2025`). Every count represents an **AIH** (hospital admission authorization), **never a unique patient**.

### Português (PT-BR)
O **Observatório Pediátrico de Internações SIH/SUS (0–17 anos, 2015–2025)** converte arquivos hospitalares públicos do Brasil (`DATASUS / SIH-SUS`, `RDMG1501..2512.dbc`) em **um único repositório Bronze Neutro (`DuckDB 1.5.6` + `Pandera 0.37.1`)** que alimenta **três estudos epidemiológicos isolados**, sem misturar denominadores: **Nicho A** (saúde mental infantojuvenil em Montes Claros/MG), **Nicho B** (escorpionismo pediátrico em Minas Gerais) e **Nicho C** (COVID-19 pediátrica em Minas Gerais, janela ativa `2020–2025`). Cada contagem representa uma **AIH** (autorização de internação hospitalar), **nunca um paciente único**.

> **Institutional Scope Note:** Strictly an **analytical and methodological data infrastructure** — not a clinical diagnosis, triage, or treatment decision tool.

### Historical Origin & Integration Timeline
- **`2026-11-28` → `2026-12-03` → `2026-12-07` (Origin in Niche A):** Conceived as a smartphone draft (`2026-11-28`), moved to desktop (`2026-12-03`), and committed to GitHub (`2026-12-07`) strictly for **Niche A — Mental Health (Montes Claros/MG, `MUNIC_RES = 314330`)**.
- **`2026-12-18` (`v5.0.0`, commit `7e1b7ec` — Multi-Niche Integration):** Added shared **Neutral Bronze (`core/`)**, 7 preventive barriers, and integrated **Niche B (Scorpionism, `studies/study_b_scorpionism/`)** and **Niche C (COVID-19, `studies/study_c_covid19/`)** reusing the exact same `132` `RDMG*.dbc` files without duplicating raw downloads.
- **`2026-12-26` (commit `01faa3e` — Residence × Occurrence Alignment):** Added shared `core/residence.py` across A, B, and C after an external public comment by **Hugo Hoffmann** (`2026-12-23`), separating MG occurrence from MG residents treated in MG (`MUNIC_RES LIKE '31%'`) for IBGE 2022 denominators.

- **Current Real State (`v5.7.0`):** `132/132` monthly MG competencies collected (`exec-20261213T162921Z-971b73` → `exec-20261213T230256Z-dc0d4b`; `14,430,324` raw MG rows → `1,982,744` strict `0–17y` rows), **`194` automated `pytest` checks**, **`7/7` CI release gates**, **`214` SHA-256 artifacts**, SQLite Star Schema (`SQL == Python` across `10` queries & `7` BI views), and pre-wired Power BI `.pbip` (`8` M partitions, `30` DAX measures, `20` `visualContainers`). External validation started `2026-12-23` remains in progress; seal stays **`IN DEVELOPMENT`**.

---

## 2. Comparative Scope Table (`A / B / C`)

> **Guardrail:** Never sum `A + B + C` into a "pediatric total" and never rank or directly compare the niches — territories, case definitions, and active windows differ.

| Dimension | **Niche A · Mental Health** | **Niche B · Scorpionism** | **Niche C · COVID-19** |
| :--- | :--- | :--- | :--- |
| **Target population** | Children and adolescents aged `0–17` (`COD_IDADE` + `IDADE`) | Children and adolescents aged `0–17` (`COD_IDADE` + `IDADE`) | Children and adolescents aged `0–17` (`COD_IDADE` + `IDADE`) |
| **Territory & filter** | Montes Claros/MG (`MUNIC_RES = '314330'`) | Minas Gerais (`RDMG*.dbc`; `MUNIC_RES LIKE '31%'` for rates) | Minas Gerais (`RDMG*.dbc`; `MUNIC_RES LIKE '31%'` for rates) |
| **Period & coverage** | `2015–2025` (`132/132` months; `2025-10..12` provisional) | `2015–2025` (`132/132` months; `2025-10..12` provisional) | `2020–2025` active (`72/72m`; `2015–2019 = 0` control; `2025-10..12` prov.) |
| **ICD-10 definition** | `DIAG_PRINC` `F00–F99` (11 WHO blocks); `X60–X84` isolated layer | `DIAG_PRINC = T63.2`; `X22` paired in `DIAGSEC1..9` | Union `B34.2` (`DIAG_PRINC ∪ DIAGSEC1..9`); `U07.1/U07.2 = 0` audited |
| **Counting unit** | **AIH** (`N_AIH`, never unique patient) | **AIH** (`N_AIH`, never unique patient) | **AIH** (`N_AIH`, never unique patient) |
| **Residence × occurrence** | `715` residents in MG; `851` `A_OCC` (`MUNIC_MOV = 314330`) | `5,515` occ. MG; `5,485` res. MG; `30` other UF; `0` unk. | `3,992` occ. union (`3,823` prim.); `3,967` res. MG; `25` other UF; `0` unk. |
| **Fixed IBGE 2022 denom.** | `97,905` (`0–17y`, `t/9514`) | `4,517,400` (`0–17y`, `t/9514`) | `4,517,400` (`0–17y`, `t/9514`) |
| **Primary caveats** | `F012` coding audit; outpatient CAPS/private excluded | Excludes MG treated outside MG; mild ER cases (`SINAN`) excluded | `+169` secondary-only vs. TabNetBD `DIAG_PRINC`; no SIM-P/MIS-C |
| **Seal status** | `IN DEVELOPMENT` | `IN DEVELOPMENT` | `IN DEVELOPMENT` |

---

## 3. Objectives by Niche

### 3.1. Niche A — Child & Adolescent Mental Health (`Montes Claros/MG`)
1. Build a reproducible `2015–2025` ETL, SQLite Star Schema, and privacy-safe view of Chapter V (`F00–F99`) hospital AIHs among Montes Claros residents aged `0–17`.
2. Preserve clinical coding transparency via the 11-block WHO inventory, age-plausibility flags, and forensic `F01` SIGTAP review (`docs/CID10_SEMANTIC_AND_F01_REPORT.md`).
3. Keep `X60–X84` (intentional self-harm) in an isolated, non-additive layer — **`X60–X84 ≠ confirmed suicide attempt`**.

### 3.2. Niche B — Pediatric Scorpionism (`Minas Gerais`)
1. Quantify inpatient hospital AIHs coded with `T63.2` (*toxic effect of contact with scorpion*) occurring in Minas Gerais hospitals (`2015–2025`, `0–17y`) without duplicating raw `RDMG*.dbc` downloads.
2. Separate overlapping definitions cleanly (`T63.2` with `X22`, `T63.2` without `X22`, `X22` without `T63.2`, and other `T63`) and track ICU, in-hospital death, length of stay, and seasonality (`Aug–Dec` window).
3. Align resident rates strictly to `resident_MG` treated in MG (`5,485 ÷ 4,517,400`), explicitly flagging that mild ER stings (`SINAN`) and MG residents treated outside MG are outside `RDMG*.dbc`.

### 3.3. Niche C — Pediatric COVID-19 (`Minas Gerais`, `2020–2025`)
1. Track inpatient pediatric/adolescent (`0–17y`) AIHs coded with `B34.2` during the active pandemic window (`2020–2025`, `72/72` months), retaining `2015–2019 = 0` as a negative control and explicitly auditing `U07.1`/`U07.2` (`0` rows).
2. Publish the exact split between **`DIAG_PRINC` primary (`3,823`)** and **secondary-only `DIAGSEC1..9` (`169`)** to reconcile transparently against TabNetBD.
3. Align resident rates strictly to `resident_MG` treated in MG (`3,967 ÷ 4,517,400`), documenting infant (`<1y`) share, ICU, in-hospital deaths, and absence of MIS-C/SIM-P (`U10.9`) or outpatient surveillance (`SIVEP-Gripe`).

---

## 4. Methods: Common Infrastructure & Per-Niche Specifics

- **Common Neutral Bronze & Quality Pipeline:** All three niches share `data/raw/sihsus/RDMG1501..2512.dbc` (`14,430,324` raw MG rows; `SHA-256` manifest in `manifests/datasus_132_dbc_hashes.json`), normalized via `core/bronze.py`, `core/contracts.py` (`PEDIATRIC_ENVELOPE_0_17`), and `DuckDB 1.5.6 + Pandera 0.37.1` (`1,982,744` strict `0–17y` rows; `COD_IDADE` `2`=days, `3`=months, `4`=years, `5`=100+ excluded).
- **Shared Residence × Occurrence Module (`core/residence.py`):** Classifies `MUNIC_RES` (`100.00%` completeness, `0` unknown/invalid across `1,982,744` pediatric rows) into mutually exclusive classes (`resident_MG`, `resident_other_UF`, `residence_unknown_or_invalid`). **Rule:** **`MUNIC_RES ≠ MUNIC_MOV`** — population rates use only resident numerators treated in MG over fixed IBGE Censo 2022 (`t/9514`); occurrence-only wave series omit resident rates.
- **Rates & Uncertainty:** Exploratory rates per `100,000` (with `/10,000` municipal reference shown alongside for Montes Claros) use exact Garwood Poisson `95% CI` assuming independent events (caveat: repeat AIHs may narrow CIs).
- **Privacy & Anti-Differencing (`<5` Rule):** **`lt5_includes_zero = false`** — `<5` covers strictly integer counts `1–4`; true `0` is displayed explicitly only when no small-cell complement is exposed. A 2D + interval-feasibility solver (`hi − lo ≥ 2`, `tests/test_p0_4_anti_differencing.py`) protects rows, columns, totals, percentages, rates, and cross-year sums (`LGPD Art. 14` / `ECA`).
- **Per-Niche Specifics:**
  - **Niche A (`src/historical_analytics.py`, `studies/study_a_pediatric_mh/`):** `MUNIC_RES = '314330'`, primary `F00–F99` vs. isolated `X60–X84`, `DIAGSEC1..9`, `SQLite Star Schema` (`src/sql_warehouse.py`, `sql/`).
  - **Niche B (`studies/study_b_scorpionism/`, `studies/series_2015_2025.py`):** `DIAG_PRINC = 'T632'` paired against `DIAGSEC1..9 = 'X22'`; pre-declared seasonality window (`>=500` AIHs across `2015–2025` → `Aug–Dec`).
  - **Niche C (`studies/study_c_covid19/`, `studies/series_2015_2025.py`):** Deduplicated `N_AIH` union of `B34.2` (`DIAG_PRINC` + `DIAGSEC1..9`), separate audit of `U07.1`/`U07.2` (`0` rows), and `2015–2019` negative-control verification (`0` rows).

---

## 5. Results by Niche (Internally Checked · `IN DEVELOPMENT`)

> **Important:** Counts are **AIH billing authorizations (`AIH ≠ unique patient`)** — never community incidence, prevalence, or causal proof. Competencies `2025-10..2025-12` remain provisional pending final DATASUS closure.

### 5.1. Niche A — Mental Health (`F00–F99`, Montes Claros/MG)
- **Full `2015–2025` Series (`132/132m`):** `14,430,324` raw MG rows → `298,329` Montes Claros (`MUNIC_RES = 314330`) → **`46,134`** accepted `0–17y` AIHs (`46,134` unique `N_AIH`, `0` cross-month duplicates) → **`715`** Chapter V (`F00–F99`) principal AIHs (`709` plausible after flagging `6` under-5 anomalies). **Resident-aligned rate (IBGE 2022 `97,905`):** **`66.39/100k/yr`** mean; cumulative `11y` **`730.30/100k`** (`95% CI 677.74–785.85`; **not an annual rate**).
- **Yearly Evolution & Highlights:** `2015: 42` · `2016: 25` · `2017: 14` · `2018: 44` · `2019: 42` · `2020: 44` · `2021: 75` · `2022: 95` · `2023: 94` · `2024: 115` · **`2025: 125`** (peak year). Depressive episodes (`F32–F33`): `282` (`supr.` plausible count); female share `63.1%` in Cap. V (`80.9%` in `F32–F33`); urgency `93.8%`; local retention `>99%`; in-hospital deaths `0`; `X60–X84`: `28` (`11` plausible, separate layer); `F012`: `17` records in forensic review (`0303170131`/`0303170140`). `DIAGSEC1` filled in `4,792` unique AIHs (`fact_secondary_diagnoses` row total `suppr.` protecting `<5` rows in `DIAGSEC2..9`).
- **2024 Annual Cohort (`12/12m`):** `1,558,079` raw MG → `34,454` MOC → **`5,281`** accepted `0–17y` → **`115`** Cap. V (peaks `2024-08` & `2024-12`, `13` AIHs each; `15–17y`: `74` AIHs, `64.3%`; leading category **`F32`** (*Depressive episode*, `suppr.` protecting `F320`/`F33` `<5` splits), code `F329`: `20` AIHs).
- **Audited Pilot Baseline (`RDMG2401.dbc`, `exec-20261210T081424Z-ede190`):** `122,143` raw → `2,803` MOC → **`407`** `0–17y` (`IDENT = '1'`; `<1y: 153`, `1–4y: 69`, `5–9y: 96`, `10–14y: 44`, `15–17y: 45`; Cap. V = `10` [`F32–F33: supr.`, `Other Cap. V: <5`, `Other mood: 0`], `X60–X84: 0`, mean Cap. V LOS `4.20d`).
- **Caveats:** `A_OCC` (`MUNIC_MOV = 314330`) = `851` (internal split suppressed against subtraction); excludes outpatient CAPS, private care, and `18+` years. Full details: [`docs/historical_2015_2025_report.md`](./docs/historical_2015_2025_report.md), [`docs/annual_2024_report.md`](./docs/annual_2024_report.md), [`docs/CID10_SEMANTIC_AND_F01_REPORT.md`](./docs/CID10_SEMANTIC_AND_F01_REPORT.md).

### 5.2. Niche B — Scorpionism (`T63.2 · X22`, Minas Gerais)
- **Full `2015–2025` Series (`132/132m`):** **`5,515`** `DIAG_PRINC = T63.2` AIHs **occurring in MG** (`416` in `2024`; peak `2020: 647`; `2025: 581`). Residence breakdown (`core/residence.py`, `100.00%` complete): **`5,485` MG residents treated in MG**, `30` other-UF residents, `0` unknown/invalid.
- **Resident-Aligned Rate (IBGE 2022 `4,517,400`):** **`11.04/100k/yr`** mean; cumulative `11y` **`121.42/100k`** (`95% CI 118.23–124.68`; **not an annual rate**).
- **Clinical/Operational Profile & Sensitivity:** `3,209` paired `T63.2 + X22`; `2,306` `T63.2` without `X22`; `256` `X22` without `T63.2`; `3,004` other `T63` primary. Age `<=7y`: **`4,074` (`73.87%`)**; `<=10y`: **`4,869` (`88.29%`)**. `Aug–Dec` window: `2,680` AIHs (`48.59%`). ICU: `405`; in-hospital deaths: `70`; median LOS: `2.0d` (IQR `1–2`); nominal `VAL_TOT`: `R$ 2,171,497.18` (`100%` filled; not budget evidence).
- **Caveats:** Excludes MG residents treated outside MG; omits mild ER stings treated without admission (`SINAN`); AIH timing does not measure time-to-care or antivenom stock.

### 5.3. Niche C — COVID-19 (`B34.2`, Minas Gerais, `2020–2025`)
- **Active `2020–2025` Series (`72/72m`; `2015–2019 = 0` control):** **`3,992`** deduplicated `B34.2` AIHs **occurring in MG** (`2020: 537`, `2021: 1,738`, `2022: 1,295`, `2023: 177`, `2024: 150`, `2025: 95`). Residence breakdown (`core/residence.py`, `100.00%` complete): **`3,967` MG residents treated in MG** union (`3,798` primary), `25` other-UF residents, `0` unknown/invalid.
- **Resident-Aligned Rate (IBGE 2022 `4,517,400`):** **`14.64/100k/yr`** mean; cumulative `6y` **`87.82/100k`** (`95% CI 85.10–90.59`; **not an annual rate**).
- **TabNetBD Cross-Check (Root Cause Proven — Diary Entry `71`):** TabNetBD (`DIAG_PRINC` only) matched **`3,823`** primary AIHs (`2020: 521`, `2021: 1,707`, `2022: 1,234`, `2023: 154`, `2024: 123`, `2025: 84` — **11/11 years inside `[0–14, 0–19]`**). The `+22 / +25 / +9` exceedance above `2023–2025` ceilings (`155 / 125 / 86`) arises **exclusively from diagnostic position**: our union adds **`169` secondary-only `DIAGSEC1..9` `B34.2` AIHs** (`+16, +31, +61, +23, +27, +11` across `2020–2025`). `U07.1 / U07.2 = 0`.
- **Clinical/Operational Profile:** Infants `<1y`: **`1,479` (`37.05%`)**; ICU: `527`; in-hospital deaths: `97`; median LOS: `4.0d` (IQR `2–6`); nominal `VAL_TOT`: `R$ 9,903,941.97` (`100%` filled; not budget evidence).
- **Caveats:** Excludes MG residents treated outside MG; no MIS-C/SIM-P (`U10.9`) case definition; `2025-10..12` provisional; **do not interpret `B34.2` as synonymous with laboratory-confirmed COVID-19 (`SIVEP-Gripe`)**.

---

## 6. Limitations, Readmissions & Scientific Guardrails

- **AIH ≠ unique patient:** Public SIH/SUS (`RD`) microdata contain no persistent longitudinal patient identifier. Prolonged stays can emit continuation AIHs (`IDENT`/`SEQ_AIH5`); **individual readmission rates are not computed**. Full `IDENT` numeric code table remains flagged pending complete *Manual Técnico Operacional do SIH/SUS* check (see [`docs/READMISSION_METHODOLOGICAL_BOUNDARY.md`](./docs/READMISSION_METHODOLOGICAL_BOUNDARY.md)).
- **No incidence, prevalence, risk, or causality:** Counts measure inpatient SUS billing records only — never outpatient demand, private hospitals, community prevalence, or policy impact. **`X60–X84 ≠ confirmed suicide attempt`**.
- **Residence × occurrence boundary:** MG residents hospitalized in other states do not appear in `RDMG*.dbc` and are not estimated. **`MUNIC_RES ≠ MUNIC_MOV`**.
- **Race/color (`RACA_COR`):** Official `RACACOR.CNV` archived (`SHA-256: 9a9a88bea4575d91f1f5a81ad8b3423e235f4ce21d3e3541825a529b131e63f7`); `03`/`04` code swap fixed (`P0_AUDIT_AND_ERRATA_2026_12_23.md`). Completeness: `A = 89.51%`, `B = 81.58%`, `C = 81.94%` (`raca_completeness_pct` suppressed whenever `<5`). **No race-specific IBGE denominator is applied — zero population disparity conclusions.**
- **2025 consolidation lag:** All `132/132` monthly DBCs are collected; `2025-10..2025-12` remain provisional until final DATASUS annual closure.
- **Privacy rule (`<5`):** `lt5_includes_zero = false`. Integer counts `1–4` are never published verbatim and are protected by complementary suppression across tables, charts, tooltips, CSV exports, and documentation.
- **Cost (`VAL_TOT`):** Nominal billed BRL (no IPCA deflation; SH/SP combined; `33.71%` filled in A) — **not real hospital cost or budget evidence**.
- **ECA Age Terminology:** Under Brazil's Statute of the Child and Adolescent (Law `8.069/1990`), *children* are `<12` and *adolescents* `12–17`; the `0–17` cohort is strictly termed **`children and adolescents aged 0–17`** (`crianças e adolescentes` / `infantojuvenil`).

---

## 7. Bibliographic Review & Verified Official Sources

*Only sources verified directly in repository archives or SciELO/official portals are listed below. Unverified citations are explicitly excluded rather than invented.*

- **Common Official Sources & Legal Framework:**
  - DATASUS / Ministério da Saúde. *Layout `IT_SIHSUS_1603.pdf`* (`ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Doc/IT_SIHSUS_1603.pdf`) and `TAB_SIH.zip` (`RACACOR.CNV`), archived in [`docs/dictionaries/`](./docs/dictionaries/).
  - IBGE. *Censo Demográfico 2022 — SIDRA Tables `t/9514` and `t/6579`* (`config/ibge_censo_2022_pediatric.json`).
  - Brasil. *Lei nº 8.069/1990* (ECA) and *Lei nº 13.709/2018* (LGPD, Art. 14).
- **Niche A — Child & Adolescent Mental Health:**
  - Rodrigues LS, Deca Junior A, Lisboa LAS, Castro LCA, Campos MRMV, Costa LC, Rêgo AS. *Internação hospitalar por transtornos mentais e comportamentais em adolescentes no Brasil, 2008-2017*. **Cadernos Saúde Coletiva**, 2023; 31(1). DOI: `10.1590/1414-462X202331010324`.
- **Niche B — Pediatric Scorpionism (`Minas Gerais`):**
  - Guerra CMN, Carvalho LFA. *Análise de variáveis relacionadas à evolução letal do escorpionismo em crianças e adolescentes no estado de Minas Gerais no período de 2001 a 2005*. **Jornal de Pediatria**, 2008. URL: `https://www.scielo.br/j/jped/a/FcJk6S4Z3DyhxGKdxDWPgkC/`.
  - Horta FMB, Caldeira AP, Sares JAS. *Escorpionismo em crianças e adolescentes: aspectos clínicos e epidemiológicos de pacientes hospitalizados*. **Revista da Sociedade Brasileira de Medicina Tropical**, 2007 *(Montes Claros/MG)*. URL: `https://www.scielo.br/j/rsbmt/a/Q3klMJ9IC1OmhHgGTURaYIGA2/`.
  - Brasil. Ministério da Saúde. *Manual de Controle de Escorpiões* (2009) and *Guia de Vigilância em Saúde*, 6th ed. (2023 / rev. 2024).
- **Niche C — Pediatric COVID-19:**
  - Hillesheim D, Tomasi YT, Figueiró TH, Paiva KM. *Síndrome respiratória aguda grave por COVID-19 em crianças e adolescentes no Brasil: perfil dos óbitos e letalidade hospitalar até a 38ᵃ Semana Epidemiológica de 2020*. **Epidemiologia e Serviços de Saúde**, 2020; 29(5):e2020644. DOI: `10.1590/S1679-49742020000500021`.
- **Explicitly Omitted Pending Full Verification:** *Exact Ministry of Health Technical Note number/URL for `B34.2`/`U07.1`/`U10.9` coding in SIH/SUS* and the *2012 Belo Horizonte `Cadernos de Saúde Pública` scorpionism article* (full author/DOI metadata not confirmed in this pass).

---

## 8. Architecture, Reproducibility & Execution

```text
[1] DATASUS / SIH-SUS (RDMG1501..2512.dbc · 132/132 months · SHA-256 verified)
      ↓
[2] Extraction Harness (acquisition/: Mode 1 manual · Mode 2 pilot/annual · Mode 3 CLI-gated)
      ↓
[3] Neutral Bronze (core/: DuckDB 1.5.6 + Pandera 0.37.1 · 0–17y envelope · core/residence.py)
      ↓
[4] Isolated Studies (studies/: A Mental Health · B Scorpionism · C COVID-19) + SQLite Star Schema (sql/)
      ↓
[5] BI, QA & Static Observatory (bi/ .pbip · tests/ 194 pytest · 7/7 gates · index.html EN/PT-BR)
```

- **Repository Layout:** `acquisition/` (Streamlit + CLI harness) · `core/` (`bronze.py`, `contracts.py`, `residence.py`, `duckdb_engine.py`, `protocol_gate.py`) · `studies/` (`study_a_pediatric_mh/`, `study_b_scorpionism/`, `study_c_covid19/`, `series_2015_2025.py`, `thoth_wave_engine.py`) · `src/` (ETL, epidemiology, warehouse) · `sql/` (`schema.sql`, `views_powerbi.sql`, `epidemiological_queries.sql`) · `bi/` (`sihsus_analytics.pbip`, `.pbix` Desktop refresh pending) · `assets/` (CSS/JS with `?v=5.7.0`) · `tests/` · `docs/`.
- **Reproducibility Artifacts:** [`docs/METHODOLOGY.md`](./docs/METHODOLOGY.md) · [`docs/PROVENANCE_MATRIX_ABC.md`](./docs/PROVENANCE_MATRIX_ABC.md) · [`manifests/datasus_132_dbc_hashes.json`](./manifests/datasus_132_dbc_hashes.json) · [`PROJECT_INTEGRITY_MANIFEST.json`](./PROJECT_INTEGRITY_MANIFEST.json) · [`requirements.lock`](./requirements.lock) · [`scripts/verify_release_gates.py`](./scripts/verify_release_gates.py).

### 8.1. Data Dictionary Highlights (`10 Core + 3 Structural Fields`)
Full breakdown in [`docs/data_dictionary.md`](./docs/data_dictionary.md):
- **Core (`#1–#10`):** `MUNIC_RES` (6-digit IBGE), `MUNIC_MOV` (hospital municipality), `DIAG_PRINC` (ICD-10 principal), `SEXO` (`'1'` M / `'3'` F), `IDADE`, `DT_INTER`, `DT_SAIDA`, `DIAS_PERM`, `VAL_TOT` (nominal BRL), `IDENT` (`'1'`/`'5'`, complete table pending manual check).
- **Structural (`C1–C3`):** `COD_IDADE` (`2`=days, `3`=months, `4`=years, `5`=100+), `DIAGSEC1..DIAGSEC9` (`DIAG_SECUN` zeroed `'0000'` since `201501`), `SEQ_AIH5` (long-stay sequence).

### 8.2. Execution Instructions (Windows PowerShell)
```powershell
pip install -r requirements.txt
pytest -q --tb=short
python scripts/verify_release_gates.py
python -m streamlit run acquisition/app.py
python -m acquisition.cli coverage-matrix --uf MG
python -m acquisition.cli build-warehouse --uf MG --historical
python -m acquisition.cli export-diary-pdf --lang both
python -m acquisition.cli serve-dashboard --port 8080
```

---

## 9. Governance, Security, Attribution & History

- **Triad of Judges:** **Ptah** (Executor) · **Ma'at** (Auditor with veto power) · **Thoth** (Signature, Expansion & Public Evidence).
- **Reference Seal Image & Status:** Official master reference baseline saved at [`assets/brand/triad-seal-official-reference.jpg`](./assets/brand/triad-seal-official-reference.jpg) (`331,425` bytes, SHA-256 `197943ccc3336e94bc7e04e11c6d572a2209d9899c013bb58ba8daad41b30d7d`, see [`docs/TRIAD_SEAL_REFERENCE_SPEC.md`](./docs/TRIAD_SEAL_REFERENCE_SPEC.md)); legacy lower-resolution reference `media_1797967364202_2fc2e0ad.jpg` (`209,329` bytes, SHA-256 `9d2cb11f6cda5e46a035962849485fcf7da0e6036fccdb71ba93dc6a6c43890c`) retained strictly as historical provenance. Neither raw image is displayed as `VERIFIED EVIDENCE` while external validation is ongoing; the live centered neo-blue seal ([`assets/js/triad-seal.js`](./assets/js/triad-seal.js)) stays strictly **`IN DEVELOPMENT`** (`em desenvolvimento` in PT).
- **Scientific Rigor Benchmark Journals** *(reference bar only — not a publication promise; confirm scope with developer):* *Epidemiologia e Serviços de Saúde*; *Cadernos de Saúde Pública*; *Revista de Saúde Pública*; *Jornal de Pediatria*; *Revista Brasileira de Epidemiologia*; *BMC Public Health*; *PLOS ONE*; *BMJ Open*; *The Lancet Child & Adolescent Health*; *Pediatrics*.
- **License, Security & Authorship:** **Apache-2.0** ([`LICENSE`](./LICENSE)) · [`SECURITY.md`](./SECURITY.md) · [`AUTHORS.md`](./AUTHORS.md) · [`COPYRIGHT.md`](./COPYRIGHT.md) · [`PROJECT_ORIGIN.md`](./PROJECT_ORIGIN.md) · [`INTELLECTUAL_PROPERTY.md`](./INTELLECTUAL_PROPERTY.md) · [`CREATOR_GLOSSARY.md`](./CREATOR_GLOSSARY.md).
- **First-Person Development Diary & Build History:** [`docs/AUTHOR_DEVELOPMENT_DIARY.md`](./docs/AUTHOR_DEVELOPMENT_DIARY.md) (Entries `1–81` reviewed & approved by author; Triad seal `IN DEVELOPMENT` · [PT PDF](./docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf) · [EN PDF](./docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf)) · [`docs/BUILD_JOURNAL.md`](./docs/BUILD_JOURNAL.md) · [`docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md`](./docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md) · [`docs/AI_DISCLOSURE_AND_PROVENANCE.md`](./docs/AI_DISCLOSURE_AND_PROVENANCE.md).
