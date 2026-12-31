<div align="center">

[**English (EN)**](./README.md) · [**Português (PT-BR)**](./README.pt-BR.md)

<img src="./assets/brand/triad-seal-in-development.png" width="150" height="150" alt="Triad of Judges official seal (IN DEVELOPMENT): SIH/SUS, AIH not equal to Patient, Ptah, Ma'at, Thoth" />

# SIH/SUS Pediatric Hospitalization Observatory

*Descriptive, exploratory, privacy-preserving data engineering & epidemiological observatory — children and adolescents aged 0–17 (`2015–2025`, `132/132` DATASUS/SIH-SUS files).*  
**Author:** Gabriel Gomes da Silva (`GOMESAI`) · **Release:** `v5.7.1`

[![Live Interactive Panel](https://img.shields.io/badge/Live_Panel-GitHub_Pages-0ea5e9?style=for-the-badge&logo=github)](https://gomesai.github.io/sihsus-pediatric-observatory/)
[![Version](./assets/brand/badge-version-en.svg)](#8-architecture-reproducibility--execution)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-2563eb?style=for-the-badge)](./LICENSE)
[![DATASUS](https://img.shields.io/badge/DATASUS-2015--2025_(132%2F132)-16a34a?style=for-the-badge)](#7-bibliographic-review--verified-official-sources)
[![Seal](https://img.shields.io/badge/Seal-IN_DEVELOPMENT-d97706?style=for-the-badge)](#9-governance-security-attribution--history)

**Map & history:** [Architecture map — complete bilingual project tree (PDF, 33 pp.)](docs/architecture/project-tree-bilingual.pdf) — structure at a glance · [Development diary (Entries 1–96)](docs/AUTHOR_DEVELOPMENT_DIARY.md) — dated decisions & build history.

<br />

<img src="./assets/brand/panel-cover-v2-neon.png" width="100%" alt="Live Observatory cover showing centered framing, layered dark background, continuous 360-degree neon borders across hero, lens cards, and unified A/B/C niche cards" />

<sub>*Real Observatory capture (`v5.7.1`, `main`): unified single-card-per-niche layout (Executive clickable cards ↔ Technical 5-column audit table with explicit first-cell links; duplicate Personalized Niche Menu removed), continuous 360° CSS-only neon framing, and `AIH ≠ unique patient`.*</sub>

</div>

> **Seal & Claim Freeze Status (`IN DEVELOPMENT`):** The **Triad of Judges** seal (`Ptah · Ma'at · Thoth`) stays strictly locked in **`IN DEVELOPMENT`** while external validation (started `2026-12-23`; `N = 11` anonymized responses as of `2026-12-29` — `2A: 9 · 2B: 2 · 2C: 0`) is in progress. [Diary Entries `1–93`](./docs/AUTHOR_DEVELOPMENT_DIARY.md) are reviewed and approved by the author (`1–81` on `2026-12-27`; `82–93` on `2026-12-29`); Entries `94–95` are pending review. See [`P0_AUDIT_AND_ERRATA_2026_12_23.md`](./P0_AUDIT_AND_ERRATA_2026_12_23.md) and [`docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md`](./docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md). Nothing here constitutes peer review, external validation, or institutional endorsement.

---

## Table of Contents

- [1. Overview of the Three Niches (`A · B · C` at Equal Visual Weight)](#1-overview-of-the-three-niches-a--b--c-at-equal-visual-weight)
- [2. Comparative Scope Table (`A / B / C`)](#2-comparative-scope-table-a--b--c)
- [3. Objectives by Niche](#3-objectives-by-niche)
- [4. Methods, Definitions & Privacy (`<5`)](#4-methods-definitions--privacy-5)
- [5. Results by Niche (Internally Checked · `IN DEVELOPMENT`)](#5-results-by-niche-internally-checked--in-development)
- [6. Limitations, Readmissions & Scientific Guardrails](#6-limitations-readmissions--scientific-guardrails)
- [7. Bibliographic Review & Verified Official Sources](#7-bibliographic-review--verified-official-sources)
- [8. Architecture, Reproducibility & Execution](#8-architecture-reproducibility--execution)
- [9. Governance, Security, Attribution & History](#9-governance-security-attribution--history)

---

## 1. Overview of the Three Niches (`A · B · C` at Equal Visual Weight)

> **Guardrail:** Never sum `A + B + C` into a single "pediatric total" and never rank niches against each other — territories, definitions, and active windows differ. Every count is an **AIH** (hospital admission authorization), **never a unique patient**.

| | **🟣 Niche A · Mental Health (`F00–F99`)** | **🟠 Niche B · Scorpionism (`T63.2 · X22`)** | **🟢 Niche C · COVID-19 (`B34.2`)** |
| :--- | :--- | :--- | :--- |
| **Question** | How many AIHs of Montes Claros residents hospitalized in MG had primary `F00–F99`? | How many AIHs with primary `T63.2` occurred in MG hospitals (`X22` secondary)? | How many AIHs with `B34.2` (primary or secondary) occurred in MG hospitals (`2020–2025`)? |
| **Territory & Period** | Montes Claros/MG (`MUNIC_RES = 314330`) · `2015–2025` (`132/132m`) · `0–17y` | Minas Gerais (`RDMG*.dbc`) · `2015–2025` (`132/132m`) · `0–17y` | Minas Gerais (`RDMG*.dbc`) · `2020–2025` (`72/72m`; `2015–2019 = 0`) · `0–17y` |
| **Key Finding** | **`715` AIHs**<br />**`66.39` / 100k / yr** · cum. 11y: `730.30` (`95% CI 677.74–785.85`) | **`5,515` AIHs (occ.)**<br />**`11.04` / 100k / yr** · `5,485` MG res. · cum. 11y: `121.42` (`118.23–124.68`) | **`3,992` AIHs (occ.)**<br />**`14.64` / 100k / yr** · `3,967` MG res. · `3,823` prim. + `169` sec.-only |
| **Caveats** | `2025-10..12` provisional; `F01.2` under review; excludes `X60–X84`, CAPS, and private care. | `2025-10..12` provisional; excludes MG res. treated outside MG and mild ER cases (`SINAN`). | `2025-10..12` provisional; union ≠ TabNetBD `DIAG_PRINC`; `U07.1/U07.2 = 0`; no MIS-C/SIM-P. |
| **Status / Link** | `IN DEVELOPMENT` · [Explore A](./docs/historical_2015_2025_report.md) | `IN DEVELOPMENT` · [Live Panel](https://gomesai.github.io/sihsus-pediatric-observatory/#research/niche-scorpionism) | `IN DEVELOPMENT` · [Live Panel](https://gomesai.github.io/sihsus-pediatric-observatory/#research/niche-covid19) |

<p align="center">
  <img src="./assets/brand/panel-niche-b-v2-neon.png" width="94%" alt="Real capture of Niche B (Pediatric Scorpionism, Minas Gerais) showing continuous amber 360-degree neon framing and centered header" />
  <br />
  <sub>*Real Observatory capture — Niche B (`T63.2 · X22`, Minas Gerais): continuous amber neon frame and centered editorial header.*</sub>
</p>

---

### Historical Origin & Integration Timeline

The **SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)** converts raw public Brazilian hospitalization files (`DATASUS / SIH-SUS`, `RDMG1501..2512.dbc`) into **one Neutral Bronze repository (`DuckDB 1.5.6` + `Pandera 0.37.1`)** serving **three isolated epidemiological studies** with zero mixed denominators. Strictly an **analytical and methodological data infrastructure** — not a clinical diagnosis, triage, or treatment system.

- **`2026-11-28` → `2026-12-03` → `2026-12-07` (Origin in Niche A):** Conceived as a smartphone draft (`2026-11-28`), migrated to desktop (`2026-12-03`), and published on GitHub (`2026-12-07`) strictly for **Niche A — Mental Health (Montes Claros/MG, `MUNIC_RES = 314330`)**.
- **`2026-12-18` (`v5.0.0`, commit `7e1b7ec` — Multi-Niche Integration):** Added shared **Neutral Bronze (`core/`)**, 7 preventive barriers, and integrated **Niche B (`studies/study_b_scorpionism/`)** and **Niche C (`studies/study_c_covid19/`)** reusing the exact same `132` `RDMG*.dbc` files.
- **`2026-12-26` (commit `01faa3e` — Residence × Occurrence Alignment):** Added shared `core/residence.py` across A, B, and C after an external public comment by **Hugo Hoffmann** (`2026-12-23`), separating MG occurrence from MG residents treated in MG (`MUNIC_RES LIKE '31%'`) for fixed IBGE 2022 denominators.
- **`2026-12-27` (Unified Niche Card — merged into `main`, `v5.7.1`):** Consolidated the duplicate Executive/Technical summary panel and Personalized Niche Menu into **one unified component per niche** (`#unifiedNicheSection`, reused on `overview/executive-summary`): Executive mode shows 3 copy-safe clickable cards (single semantic `<a>` CTA per niche, WCAG 2.5.3 Label in Name, AT-safe guards, solid AA hover in light mode), and Technical mode shows a 5-column audit table with explicit first-cell `Open Niche A/B/C audit →` links (zero clickable `<tr>`, stacked blocks on `≤900px`), plus dead CSS/cache cleanup (`379` duplicate lines removed, `12/12` local caches cleaned).
- **`2026-12-27` (Real Desktop Layout, A/B/C Chips, Mobile Rotating Virion & Permanent Ma'at Protocol):** Resolved the `961–1024px` sidebar collapse clash and topbar badge clipping (`≤1080px`), implemented a true asymmetric desktop layout (`≥1025px` / `>1440px` with sticky sidebar, left-aligned prose, right status rail, and compact inner headers with scope aside), replaced the run-on niche description with 3 semantic clickable `<nav>` chips (`≥44px` on `≤480px`, Dark/Light AA incl. `:hover`), rebuilt the COVID-19 inline SVG with GPU rotation active on mobile (`IntersectionObserver` + `visibilitychange` pause + `prefers-reduced-motion` stop), and codified the permanent 5-gate Ma'at prevention protocol ([`.agent/rules/maat-permanent-prevention-protocol.md`](.agent/rules/maat-permanent-prevention-protocol.md) and [`docs/MAAT_PERMANENT_PROTOCOL.md`](docs/MAAT_PERMANENT_PROTOCOL.md)).
- **Current Real State (`v5.7.1`):** `132/132` monthly MG files (`14,430,324` raw rows → `1,982,744` strict `0–17y` rows), **`246` automated `pytest` checks**, **`7/7` CI release gates**, **`251` SHA-256 artifacts**, SQLite Star Schema (`SQL == Python`), and Power BI `.pbip`. External validation started `2026-12-23` remains ongoing (`N = 11` anonymized responses as of `2026-12-29`: `2A: 9 · 2B: 2 · 2C: 0`).

## 2. Comparative Scope Table (`A / B / C`)

<details>
<summary><strong>Comparative Scope Matrix (A / B / C · IBGE 2022 Denominators & Residence Breakdown)</strong></summary>

| Dimension | **Niche A · Mental Health** | **Niche B · Scorpionism** | **Niche C · COVID-19** |
| :--- | :--- | :--- | :--- |
| **Target population** | Children and adolescents aged `0–17` (`COD_IDADE` + `IDADE`) | Children and adolescents aged `0–17` (`COD_IDADE` + `IDADE`) | Children and adolescents aged `0–17` (`COD_IDADE` + `IDADE`) |
| **Territory & filter** | Montes Claros/MG (`MUNIC_RES = '314330'`) | Minas Gerais (`RDMG*.dbc`; `MUNIC_RES LIKE '31%'` for rates) | Minas Gerais (`RDMG*.dbc`; `MUNIC_RES LIKE '31%'` for rates) |
| **Period & coverage** | `2015–2025` (`132/132m`; `2025-10..12` provisional) | `2015–2025` (`132/132m`; `2025-10..12` provisional) | `2020–2025` (`72/72m`; `2015–2019 = 0` control) |
| **ICD-10 definition** | `DIAG_PRINC` `F00–F99`; `X60–X84` isolated layer | `DIAG_PRINC = T63.2`; `X22` paired in `DIAGSEC1..9` | Union `B34.2` (`DIAG_PRINC ∪ DIAGSEC1..9`); `U07.1/U07.2 = 0` |
| **Counting unit** | **AIH** (`N_AIH`, never unique patient) | **AIH** (`N_AIH`, never unique patient) | **AIH** (`N_AIH`, never unique patient) |
| **Residence × occurrence** | `715` res. in MG; `851` `A_OCC` (`MUNIC_MOV = 314330`) | `5,515` occ. MG; `5,485` res. MG; `30` other UF; `0` unk. | `3,992` occ. union (`3,823` prim.); `3,967` res. MG; `25` other UF; `0` unk. |
| **Fixed IBGE 2022 denom.** | `97,905` (`0–17y`, `t/9514`) | `4,517,400` (`0–17y`, `t/9514`) | `4,517,400` (`0–17y`, `t/9514`) |
| **Seal status** | `IN DEVELOPMENT` | `IN DEVELOPMENT` | `IN DEVELOPMENT` |

</details>

---

## 3. Objectives by Niche

### 3.1. Niche A — Child & Adolescent Mental Health (`Montes Claros/MG`)
Build a reproducible `2015–2025` ETL, SQLite Star Schema, and privacy-safe view of `F00–F99` hospital AIHs; audit `F01` SIGTAP semantics; isolate `X60–X84` (`X60–X84 ≠ confirmed suicide attempt`).

### 3.2. Niche B — Pediatric Scorpionism (`Minas Gerais`)
Quantify `T63.2` hospital AIHs in MG (`2015–2025`, `0–17y`) reusing shared `RDMG*.dbc` files; separate `T63.2+X22`, `T63.2` alone, `X22` alone, and other `T63`; align resident rates to `5,485 ÷ 4,517,400`.

### 3.3. Niche C — Pediatric COVID-19 (`Minas Gerais`, `2020–2025`)
Track `B34.2` AIHs (`72/72m`, `2015–2019 = 0` control, `U07.1/U07.2 = 0`); publish exact `DIAG_PRINC` (`3,823`) vs. secondary-only `DIAGSEC1..9` (`169`) split for TabNetBD parity; align resident rates to `3,967 ÷ 4,517,400`.

---

## 4. Methods, Definitions & Privacy (`<5`)

- **Shared Neutral Bronze:** `data/raw/sihsus/RDMG1501..2512.dbc` (`14,430,324` raw rows; SHA-256 manifest in `manifests/datasus_132_dbc_hashes.json`) normalized via `core/bronze.py`, `core/contracts.py` (`PEDIATRIC_ENVELOPE_0_17`), and `DuckDB 1.5.6 + Pandera 0.37.1` (`1,982,744` strict `0–17y` rows; `COD_IDADE` `2`=days, `3`=months, `4`=years, `5`=100+ excluded).
- **Residence × Occurrence (`core/residence.py`):** `100.00%` `MUNIC_RES` completeness across the MG Bronze (`0` unknown across `1,982,744` pre-dedup rows / `1,982,381` deduplicated `N_AIH` occurrence MG; masked as `<5` beside suppressed cells inside Study A `A_OCC`). **`MUNIC_RES ≠ MUNIC_MOV`** — population rates use only MG residents treated in MG over fixed IBGE Censo 2022 (`t/9514`).
- **Rates & Uncertainty:** Rates per `100,000` (plus `/10,000` municipal reference in MOC) use exact Garwood Poisson `95% CI` assuming independent events (caveat: repeat AIHs may narrow CIs).
- **Privacy & Anti-Differencing (`<5`):** **`lt5_includes_zero = true`** — `<5` indicates integer counts **`0–4` (zero included)** whenever any cell in the breakdown is suppressed; `suppr.` marks complementary suppression to preserve the full `[0, 4]` feasible interval under both `M1` (`suppr. ≥ 0`) and `M2` (`suppr. ≥ 5`) across tables, charts, tooltips, percentages, rates, and exports (`LGPD Art. 14` / `ECA`). Standalone `0` appears only for structural pre-pandemic boundaries (`2015–2019` in C), QA metrics, or breakdowns with zero suppressed neighbors.

---

## 5. Results by Niche (Internally Checked · `IN DEVELOPMENT`)

> **Important:** Counts represent **AIH billing authorizations (`AIH ≠ unique patient`)** — never community incidence, prevalence, or causality. Competencies `2025-10..2025-12` remain provisional.

<details open>
<summary><strong>🟣 5.1. Niche A — Mental Health (<code>F00–F99</code>, Montes Claros/MG)</strong></summary>

- **Full `2015–2025` Series (`132/132m`):** `14,430,324` raw MG → `298,329` MOC → **`46,134`** accepted `0–17y` AIHs (`0` cross-month dupes) → **`715`** Cap. V principal (`709` plausible after flagging `6` under-5 anomalies). **Rate (IBGE `97,905`):** `66.39/100k/yr` mean; `11y` cumulative `730.30/100k` (`95% CI 677.74–785.85`).
- **Yearly:** `2015: 42` · `2016: 25` · `2017: 14` · `2018: 44` · `2019: 42` · `2020: 44` · `2021: 75` · `2022: 95` · `2023: 94` · `2024: 115` · **`2025: 125`**. Depressive episodes (`F32–F33`): `282` (`supr.` plausible); female `63.1%` (`80.9%` in `F32–F33`); urgency `93.8%`; local retention suppressed (aggregated); in-hospital deaths `0`; `X60–X84: 28` (`11` plausible, separate layer); `F012: 17` records in forensic audit.
- **2024 Cohort:** `5,281` accepted `0–17y` → `115` Cap. V (`15–17y: 74`, `64.3%`; leading category **`F32`** (*Depressive episode*, `suppr.` protecting `F320`/`F33` `<5` splits); `F329: 20`).
- **Pilot (`RDMG2401.dbc`):** `122,143` raw → `2,803` MOC → `407` `0–17y` (`Cap. V = 10`, `X60–X84 = <5`, mean LOS `4.20d`).
- **Reports:** [`docs/historical_2015_2025_report.md`](./docs/historical_2015_2025_report.md) · [`docs/annual_2024_report.md`](./docs/annual_2024_report.md) · [`docs/CID10_SEMANTIC_AND_F01_REPORT.md`](./docs/CID10_SEMANTIC_AND_F01_REPORT.md).

</details>

### 5.2. Niche B — Scorpionism (`T63.2 · X22`, Minas Gerais)

<details open>
<summary><strong>🟠 Detailed Results — Niche B</strong></summary>

- **Full `2015–2025` Series (`132/132m`):** **`5,515`** `DIAG_PRINC = T63.2` AIHs occurring in MG (`416` in `2024`; peak `2020: 647`; `2025: 581`). Residence: **`5,485` MG residents**, `30` other UF, `0` unknown.
- **Rate (IBGE `4,517,400`):** `11.04/100k/yr` mean; `11y` cumulative `121.42/100k` (`95% CI 118.23–124.68`).
- **Profile & Sensitivity:** `3,209` `T63.2+X22`; `2,306` `T63.2` alone; `256` `X22` alone; `3,004` other `T63` primary. Age `<=7y`: `4,074` (`73.87%`); `<=10y`: `4,869` (`88.29%`); `Aug–Dec`: `2,680` (`48.59%`). ICU: `405`; deaths: `70`; median LOS: `2.0d` (`IQR 1–2`); nominal `VAL_TOT`: `R$ 2,171,497.18` (not budget evidence).

</details>

### 5.3. Niche C — COVID-19 (`B34.2`, Minas Gerais, `2020–2025`)

<details open>
<summary><strong>🟢 Detailed Results — Niche C</strong></summary>

- **Active `2020–2025` Series (`72/72m`; `2015–2019 = 0`):** **`3,992`** deduplicated `B34.2` AIHs occurring in MG (`2020: 537`, `2021: 1,738`, `2022: 1,295`, `2023: 177`, `2024: 150`, `2025: 95`). Residence: **`3,967` MG residents** union (`3,798` primary), `25` other UF, `0` unknown.
- **Rate (IBGE `4,517,400`):** `14.64/100k/yr` mean; `6y` cumulative `87.82/100k` (`95% CI 85.10–90.59`).
- **TabNetBD Cross-Check (Diary Entry `71`):** TabNetBD (`DIAG_PRINC` only) matched **`3,823`** primary AIHs (`521, 1,707, 1,234, 154, 123, 84` — **11/11y inside `[0–14, 0–19]`**). Divergence above `2023–2025` ceilings (`155 / 125 / 86`) arises **exclusively from diagnostic position**: our union adds **`169` secondary-only `DIAGSEC1..9` AIHs** (`+16, +31, +61, +23, +27, +11`). `U07.1 / U07.2 = 0`.
- **Profile:** Infants `<1y`: `1,479` (`37.05%`); ICU: `527`; deaths: `97`; median LOS: `4.0d` (`IQR 2–6`); nominal `VAL_TOT`: `R$ 9,903,941.97` (not budget evidence).

</details>

---

## 6. Limitations, Readmissions & Scientific Guardrails

- **AIH ≠ unique patient:** No persistent patient ID exists in public `RD` microdata; continuation AIHs (`IDENT`/`SEQ_AIH5`) may occur. Individual readmission rates are not computed ([`docs/READMISSION_METHODOLOGICAL_BOUNDARY.md`](./docs/READMISSION_METHODOLOGICAL_BOUNDARY.md)).
- **No incidence, prevalence, risk, or causality:** Inpatient SUS billing only; **`X60–X84 ≠ confirmed suicide attempt`**; **`B34.2`** is not synonymous with laboratory-confirmed COVID-19 (`SIVEP-Gripe`).
- **Residence × occurrence boundary:** MG residents hospitalized outside MG are absent from `RDMG*.dbc` and not estimated.
- **Race/color (`RACA_COR`):** Official `RACACOR.CNV` archived (`SHA-256: 9a9a88bea4575d91f1f5a81ad8b3423e235f4ce21d3e3541825a529b131e63f7`); `03`/`04` swap fixed. Completeness: `A = 89.51%`, `B = 81.58%`, `C = 81.94%`. No race-specific IBGE denominator is applied.
- **2025 lag, privacy & cost:** `2025-10..12` provisional; `<5` protects **`0–4`** (`lt5_includes_zero = true`, zero included beside suppression; full `[0, 4]` protection interval); `VAL_TOT` is nominal billed BRL (`33.71%` filled in A). See [Historical Exposure Scope](./docs/HISTORICAL_EXPOSURE_SCOPE.md).
- **ECA Terminology (`Law 8.069/1990`):** Cohort `0–17` is strictly termed **`children and adolescents aged 0–17`** (`crianças e adolescentes` / `infantojuvenil`).

---

## 7. Bibliographic Review & Verified Official Sources

*Only sources verified in repository archives or SciELO/official portals are listed.*

- **Common Official Sources & Legal Framework:** DATASUS `IT_SIHSUS_1603.pdf` & `TAB_SIH.zip` (`RACACOR.CNV`, [`docs/dictionaries/`](./docs/dictionaries/)); IBGE Censo Demográfico 2022 (`t/9514`, `t/6579`); Lei nº `8.069/1990` (ECA); Lei nº `13.709/2018` (LGPD, Art. 14).
- **Niche A:** Rodrigues LS et al. *Cadernos Saúde Coletiva*, 2023; 31(1). DOI: `10.1590/1414-462X202331010324`.
- **Niche B:** Guerra CMN, Carvalho LFA. *Jornal de Pediatria*, 2008 (`scielo.br/j/jped/a/FcJk6S4Z3DyhxGKdxDWPgkC/`); Horta FMB, Caldeira AP, Sares JAS. *Rev. Soc. Bras. Med. Trop.*, 2007 (`scielo.br/j/rsbmt/a/Q3klMJ9IC1OmhHgGTURaYIGA2/`); MS *Manual de Controle de Escorpiões* (2009) & *Guia de Vigilância em Saúde*, 6th ed. (2023/2024).
- **Niche C:** Hillesheim D et al. *Epidemiologia e Serviços de Saúde*, 2020; 29(5):e2020644. DOI: `10.1590/S1679-49742020000500021`.
- **Omitted pending verification:** exact MS Technical Note URL for `B34.2`/`U07.1`/`U10.9` in SIH/SUS and 2012 BH *CSP* scorpionism article metadata.

---

## 8. Architecture, Reproducibility & Execution

<details>
<summary><strong>Pipeline Diagram, Data Dictionary & PowerShell Commands (click to expand)</strong></summary>

```text
[1] DATASUS / SIH-SUS (RDMG1501..2512.dbc · 132/132 months · SHA-256 verified)
      ↓
[2] Extraction Harness (acquisition/: Mode 1 manual · Mode 2 pilot/annual · Mode 3 CLI-gated)
      ↓
[3] Neutral Bronze (core/: DuckDB 1.5.6 + Pandera 0.37.1 · 0–17y envelope · core/residence.py)
      ↓
[4] Isolated Studies (studies/: A Mental Health · B Scorpionism · C COVID-19) + SQLite Star Schema (sql/)
      ↓
[5] BI, QA & Static Observatory (bi/ .pbip · tests/ 246 pytest · 7/7 gates · index.html EN/PT-BR)
```

- **Data Dictionary (`10 Core + 3 Structural`, [`docs/data_dictionary.md`](./docs/data_dictionary.md)):** `MUNIC_RES`, `MUNIC_MOV`, `DIAG_PRINC`, `SEXO`, `IDADE`, `DT_INTER`, `DT_SAIDA`, `DIAS_PERM`, `VAL_TOT`, `IDENT`, `COD_IDADE`, `DIAGSEC1..9`, `SEQ_AIH5`.
- **Artifacts:** [`docs/METHODOLOGY.md`](./docs/METHODOLOGY.md) · [`docs/PROVENANCE_MATRIX_ABC.md`](./docs/PROVENANCE_MATRIX_ABC.md) · [`manifests/datasus_132_dbc_hashes.json`](./manifests/datasus_132_dbc_hashes.json) · [`PROJECT_INTEGRITY_MANIFEST.json`](./PROJECT_INTEGRITY_MANIFEST.json) · [`requirements.lock`](./requirements.lock) · [`scripts/verify_release_gates.py`](./scripts/verify_release_gates.py).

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

</details>

---

## 9. Governance, Security, Attribution & History

- **Triad of Judges:** **Ptah** (Executor) · **Ma'at** (Auditor with veto power) · **Thoth** (Signature, Expansion & Public Evidence).
- **Official Seal Lineage (`IN DEVELOPMENT`):**
  - **Active Derived `IN DEVELOPMENT` Seal (Option A):** [`assets/brand/triad-seal-in-development.png`](./assets/brand/triad-seal-in-development.png) (`512×512`, `433,562` B, SHA-256 `50413a8ec61bcbcde4927cdf381467bfd8fbf0531d5ae59e256699fd0132bf18`).
  - **Official Master Reference Baseline:** [`assets/brand/triad-seal-official-reference.jpg`](./assets/brand/triad-seal-official-reference.jpg) (`331,425` B, SHA-256 `197943ccc3336e94bc7e04e11c6d572a2209d9899c013bb58ba8daad41b30d7d`, [`docs/TRIAD_SEAL_REFERENCE_SPEC.md`](./docs/TRIAD_SEAL_REFERENCE_SPEC.md)).
  - **Legacy Provenance Reference:** `media_1797967364202_2fc2e0ad.jpg` (`209,329` B, SHA-256 `9d2cb11f6cda5e46a035962849485fcf7da0e6036fccdb71ba93dc6a6c43890c`).
- **Scientific Rigor Benchmark Journals** *(reference bar only — not a publication promise):* *Epidemiologia e Serviços de Saúde*; *Cadernos de Saúde Pública*; *Revista de Saúde Pública*; *Jornal de Pediatria*; *Revista Brasileira de Epidemiologia*; *BMC Public Health*; *PLOS ONE*; *BMJ Open*; *The Lancet Child & Adolescent Health*; *Pediatrics*.
- **License, Security & Authorship:** **Apache-2.0** ([`LICENSE`](./LICENSE)) · [`SECURITY.md`](./SECURITY.md) · [`AUTHORS.md`](./AUTHORS.md) · [`COPYRIGHT.md`](./COPYRIGHT.md) · [`PROJECT_ORIGIN.md`](./PROJECT_ORIGIN.md) · [`INTELLECTUAL_PROPERTY.md`](./INTELLECTUAL_PROPERTY.md) · [`CREATOR_GLOSSARY.md`](./CREATOR_GLOSSARY.md).
- **First-Person Development Diary & Build History:** [`docs/AUTHOR_DEVELOPMENT_DIARY.md`](./docs/AUTHOR_DEVELOPMENT_DIARY.md) (Entries `1–93` approved by author: `1–81` on `2026-12-27`, `82–93` on `2026-12-29`; Entries `94–95` pending · [PT PDF](./docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf) · [EN PDF](./docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf)) · [`docs/BUILD_JOURNAL.md`](./docs/BUILD_JOURNAL.md) · [`docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md`](./docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md) · [`docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md`](./docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md) · [`docs/AI_DISCLOSURE_AND_PROVENANCE.md`](./docs/AI_DISCLOSURE_AND_PROVENANCE.md).
  - **Architecture map (complementary to the diary):** The [bilingual project-tree PDF](docs/architecture/project-tree-bilingual.pdf) is a dated snapshot derived from the code and this diary (snapshot: `v5.7.1`, `main` `6f605af`, 2026-12-29) — structure, paths and milestones at a glance. The diary remains the living source of dated decisions. The map is regenerated on major structure, version or validation-status changes.
