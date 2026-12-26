# P0 Correction Audit & Errata Summary (External Manager Audit — 2026-12-23)

- **Origin:** External Manager Audit guided and reviewed by the developer, **Gabriel Gomes da Silva** (`2026-12-23`). Not internal validation, not peer review, and not official endorsement.
- **Claim Freeze Status:** `v5.7.0` (`262bb14`) was frozen for management/external-validation use pending sequential P0 gates (`P0-1` → `P0-6`) and blocking P1 items (`P1-2`, `P1-5`, `P1-10`).
- **Seal State:** `IN DEVELOPMENT` (locked by **Ma'at** until all P0 gates pass).

---

## Stage P0-1 — Race/Color (`RACA_COR`) Binary Gate: **CORRECTED WITH PROOF**

### 1. Archived Official Dictionary Proof
- **Source:** Official DATASUS SIH/SUS auxiliary package `TAB_SIH.zip` (`ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Auxiliar/TAB_SIH.zip`, accessed `2026-12-23`, `SHA-256: 8a58bc287031f1f29261f79d0d0309974e4fdd497e530353f03849a559a01e7f`).
- **Extracted Dictionary File:** [`docs/dictionaries/RACACOR.CNV`](docs/dictionaries/RACACOR.CNV) (`SHA-256: 9a9a88bea4575d91f1f5a81ad8b3423e235f4ce21d3e3541825a529b131e63f7`), plus [`docs/dictionaries/IT_SIHSUS_1603.pdf`](docs/dictionaries/IT_SIHSUS_1603.pdf) (`SHA-256: 1e89d5f2cc41420385d7e30ba5541a387912ab3a0efb167d39def74502076220`).
- **Official Code List (`RACACOR.CNV`):**
  - `01` → `Branca` (`White`)
  - `02` → `Preta` (`Black`)
  - `03` → `Parda` (`Brown (Parda)`)
  - `04` → `Amarela` (`Yellow`)
  - `05` → `Indígena` (`Indigenous`)
  - `00-99` (and blank/other) → `Sem informação` (`Missing/Unknown`)
- **Cross-Year Stability (`2015–2025`):** Raw `RACA_COR` codes in `data/bronze/RDMG_2015_2025_pediatric_bronze.parquet` use the exact same code set (`01, 02, 03, 04, 05, 99`) across `2015–2023`, with `99` dropping to `0` in `2024–2025` (mandatory completion).

### 2. Root Cause & Errata (`2026-12-23`)
- **Bug Found:** `studies/thoth_wave_engine.py` (`RACA_LABELS`) had swapped codes `"03"` and `"04"` (`03` mapped to `"Yellow"` instead of `"Brown (Parda)"`, and `04` mapped to `"Brown (Parda)"` instead of `"Yellow"`).
- **Collection Path:** `RDMG1501..2512.dbc` (`RACA_COR`) → `core/bronze.py` (raw code preserved) → `studies/thoth_wave_engine.py` (`RACA_LABELS` fixed) → `scripts/sync_thoth_wave_payload.py` → `assets/js/thoth-wave-data.js` → `assets/js/thoth-wave-ui.js`.
- **Reconciled Raw vs. Mapped Distributions (2015–2025 / 2020–2025 for C):**
  - **Study A (Montes Claros F00–F99, `n = 715`):** `03 Parda = 563` · `99 Ignorada = 75` · `01 Branca = 63` · `02 Preta = supr.` · `04 Amarela = <5` · `05 Indígena = 0` (`89.51%` filled).
  - **Study B (MG Scorpionism T63.2, `n = 5,515`):** `03 Parda = 3,470` · `99 Ignorada = 1,016` · `01 Branca = 820` · `02 Preta = 125` · `04 Amarela = 73` · `05 Indígena = 11` (`81.58%` filled).
  - **Study C (MG COVID-19 B34.2, `n = 3,992`):** `03 Parda = 1,949` · `01 Branca = 1,139` · `99 Ignorada = 721` · `02 Preta = 116` · `04 Amarela = 41` · `05 Indígena = 26` (`81.94%` filled).
- **Methodological Limitation Preserved:** Race/color distributions describe AIHs with known `RACA_COR` only (non-population-based; no race-specific IBGE denominator applied).
- **Carried to Stage P0-4 (Ma'at Finding):** `raca_completeness_pct` (`2` decimal places) on small annual slices (`2016`, `2019` in Study A) where `Missing/Unknown` is `<5` can leak `Missing/Unknown` count by precision and will be suppressed/resolved in **Stage P0-4**.

---

## Stage P0-2 — Combined Filters Single Contract: **IMPLEMENTED (Pending Ma'at Audit)**

1. **Cross-Niche Isolation:** Switching between Study A, B, and C automatically resets `global.__thothWaveState` (`studyId !== st.studyId`) and clears URL query params so filters never silently leak across niches.
2. **Exact Numerator & Blocked Unsupported Surfaces (`assets/js/thoth-wave-ui.js`):**
   - When `age !== 'ALL'` (e.g., `Year = 2025` + `Age = < 1 year`), `#thothKpiNumerator` reads directly from `year_x_age.cells[year][age]` (or `full_period.age_strata[age]` when `year === 'ALL'`) — displaying `<5` or the exact age-band count instead of whole-year `125`/`581`.
   - When `age !== 'ALL'` or `scale === 'month'` with a partial `monthFrom..monthTo` range (`!= 01..12`), sub-surfaces without that breakdown (`Proporção · Taxa`, `UTI · Óbito · Perm.`, `VAL_TOT`, `Sexo & Fluxo`, `Raça/Cor`) are blocked with `"Indisponível para esta combinação de filtros"` / `"Not available for this filter combination"`.
3. **Chart = Table = Download Parity:** `buildPoints()` filters `targetYears` by `st.year` and `year_x_age` when `st.age !== 'ALL'`, guaranteeing KPI = Wave SVG = Accessible Table = CSV Export.

---

## Stage P0-3 — Annual vs. Cumulative Rates & Denominator Labels: **IMPLEMENTED (Pending Ma'at Audit)**

| Study / Niche | Period & Span | Numerator (AIHs) | Denominator (IBGE Censo 2022 Fixed Exploratory) | Mean Annual Rate (Headline) | Cumulative Rate in Period (Secondary Warning) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **A · Mental Health (MOC)** | `2015–2025` (`11y`) | `715` | `97,905` (`MUNIC_RES 314330`, `0–17y`) | **`66.39 / 100k / yr`** | `730.30 / 100k` *(CUMULATIVE IN PERIOD — NOT AN ANNUAL RATE)* |
| **B · Scorpionism (MG)** | `2015–2025` (`11y`) | `5,515` | `4,517,400` (`MG`, `0–17y`) | **`11.10 / 100k / yr`** | `122.08 / 100k` *(CUMULATIVE IN PERIOD — NOT AN ANNUAL RATE)* |
| **C · COVID-19 (MG)** | `2020–2025` (`6y` active) | `3,992` | `4,517,400` (`MG`, `0–17y`) | **`14.73 / 100k / yr`** | `88.37 / 100k` *(CUMULATIVE IN PERIOD — NOT AN ANNUAL RATE)* |

> **Additive Errata (`2026-12-26`, branch `fix/residence-occurrence-abc-hugo` — external observation by Hugo Hoffmann on `2026-12-23`):** The historical `2026-12-23` table above divided MG **occurrence** numerators (`5,515` and `3,992`) by the **resident** IBGE 2022 denominator (`4,517,400`). After implementing shared `core/residence.py` (`MUNIC_RES LIKE '31%'`, `100.00%` completeness, `0` unknown/invalid across `1,982,744` pediatric rows), **resident-aligned rates (`MG residents treated in MG ÷ 4,517,400`, excluding MG residents treated outside MG)** are:
> - **B · Scorpionism:** `5,485` resident AIHs (`-30` vs. `5,515` occurrence; `other_UF = 30`) → **`11.04 / 100k / yr`** mean (**`121.42 / 100k`** cum. 11y, `95% CI 118.23–124.68`).
> - **C · COVID-19 (`2020–2025` union):** `3,967` resident AIHs (`-25` vs. `3,992` occurrence; `other_UF = 25`) → **`14.64 / 100k / yr`** mean (**`87.82 / 100k`** cum. 6y, `95% CI 85.10–90.59`). Primary `DIAG_PRINC`: `3,798` resident vs. `3,823` occurrence (`-25`).
> - **A · Mental Health (`314330`):** `715` resident AIHs treated in MG (`66.39 / 100k / yr`; `730.30 / 100k` cum. 11y); `A_OCC` (`MUNIC_MOV = 314330`) = `851` (internal breakdown suppressed for cross-surface `<5` guard).

- **UI Surface Declarations:** Both `assets/js/thoth-wave-ui.js` and `assets/js/workspace-shell.js` now display the **mean annual hospitalization rate** as the default full-period headline, explicitly label any cumulative rate as `CUMULATIVE IN PERIOD — NOT AN ANNUAL RATE`, declare `IBGE Censo 2022 fixed` + population + geography + `0–17y` + `exploratory` on the same card, and flag small-numerator (`5–19`) annual rates for CI caution.

---

## Stage P0-4 — Anti-Differencing Suppression (`1–4` Cells): **IMPLEMENTED (Pending Ma'at Audit)**

1. **Global 2D + Forced-Sum Solver (`studies/thoth_wave_engine.py` `_harden_cross_year_privacy`):**
   - Eliminated all `10` exact-forced derivations across `age_strata`, `sex`, `raca_cor`, `flow`, `icu`, and `death` (both within-year rows and cross-year columns vs. `full_period`), including `k == 1`, `rem == k` (`1,1,...,1`), and `rem == 4*k` (`4,4,...,4`) — e.g., Study A `< 1 year` `full_period` total (`5` across five `<5` years) is now suppressed (`supr.`), Study B `death.yes` (`2024` + smallest complementary year), and Study C `10–14y` / `15–17y` / `raca_cor.Black` cross-year columns.
2. **Percentage-Precision Leak Closed:** `raca_completeness_pct` is set to `None` (`Suppressed (<5)` / `Suprimido (<5)` in UI) whenever `Missing/Unknown` is suppressed (`2016`, `2019` in Study A).
3. **Non-Informative Flow Handling:** When both `same_mun` and `diff_mun` are suppressed in Study A, `thoth-wave-ui.js` renders an honest aggregated local-retention label (`Aggregated (>96% local; <5 protected)`) instead of raw `supr. / <5`.
4. **Adversarial Test Coverage:** `tests/test_p0_4_anti_differencing.py` verifies `0` leaks across all niches, years, and dimensions.

---

## Stage P0-5 — Scope Universes Bridge & Case Definitions: **IMPLEMENTED (Pending Ma'at Audit)**

| Layer / Study | Geography (`MUNIC_RES` / `MUNIC_MOV`) | Period & Date Field | AIH Count (`0–17y`) | Age (`COD_IDADE`), `IDENT` & Case Definition |
| :--- | :--- | :--- | :---: | :--- |
| **Neutral Bronze (MG Base)** | MG statewide | `2015–2025` (`132m` competence `ANO_CMPT`/`MES_CMPT`) | `14,430,324` → `1,982,744` | `COD_IDADE` `2`=days (`413,882`), `3`=months (`245,853`), `4`=years (`1,323,009`) strictly `0–17`; `IDENT` `1` (`1,982,348`) + `5` (`396`); `12,447,580` adults/invalid excluded; deduplicated by `N_AIH`. |
| **2024 MOC Annual Slice** | Montes Claros (`MUNIC_RES = 314330`) | `2024` (`12m`) | `5,281` | Subset of Neutral Bronze for `2024` MOC `0–17` residents (reconciles `5,281` in Limitations/Annual reports). |
| **Study A · Mental Health** | Montes Claros (`MUNIC_RES = 314330`) | `2015–2025` (`132m`) | `46,134` → `715` (`Cap. V`) | `DIAG_PRINC` `F00–F99` (`715`); `X60–X84` (`28`) in separate non-additive layer. |
| **Study B · Scorpionism** | MG statewide | `2015–2025` (`132m`) | `1,982,744` → `5,515` | `DIAG_PRINC = T63.2` (`5,515`); `3,209` paired with `DIAGSEC1..9 = X22`; `256` `X22` without `T63.2`. |
| **Study C · COVID-19** | MG statewide | `2020–2025` active (`72m`) | `1,062,126` → `3,992` | Union `B34.2` (`3,823` primary + `169` secondary-only = `3,992`); `U07.1`/`U07.2` = `0`; `2015–2019 = 0` pre-pandemic control; no MIS-C/SIM-P definition. |

- **2025 Consolidation Lag:** `132/132` monthly DBCs collected (`2026-12-21/22`); `2025-10..2025-12` remain provisional pending final DATASUS annual closure.
- **UI Placement:** Published in `#research/limitations` (`#p05UniverseBridgeTable` in `assets/js/workspace-shell.js`) for 60-second manager reading.

---

## Stage P0-6 — Reproducible Methodology & 10-Minute TabNet Reconciliation: **IMPLEMENTED (Pending Ma'at Audit)**

1. **Methodology Checklist & Canonical Test Count (`index.html`, `README.md`, `project-profile.js`, `AI_DISCLOSURE_AND_PROVENANCE.md`):**
   - Replaced stale `155` / `170` test-count divergences with one canonical count (**`182` automated `pytest` checks**) matching `pytest` execution.
   - Updated `REPRO_META` default state in `index.html` to `true` (`8/8` verified pillars backed by `PROJECT_INTEGRITY_MANIFEST.json`, eliminating the stale `0/8` disabled state).
2. **"Reproduce & Check in 10 Minutes" Card (`#tabNetReproCard` / `#p06TabNetReconcileTable` in `#research/methodology` & `#engineering/reproducibility`):**
   - Declares source pattern (`RDMG1501..2512.dbc`, extracted `2026-12-21/22`), pre-declared tolerance (`0` AIHs for exact RD/Bronze `DIAG_PRINC` match), and reconciliation table:
     - **A · Mental Health:** `715` vs `715` (`diff = 0`, restricting TabNet `0–19` to `0–17`).
     - **B · Scorpionism:** `5,515` vs `5,515` (`diff = 0` on primary `T63.2`; `X22` pairing requires RD `DIAGSEC1..9`).
     - **C · COVID-19 (`2020–2025` active):** `3,992` vs `3,823` TabNet/RD primary (`diff = +169` secondary-only `DIAGSEC1..9` `B34.2` AIHs; `2015–2019 = 0`).
   - Discloses SIH billing nature, underreporting, race/color & cost completeness, coding shifts, IBGE 2022 denominator choice, late-2025 consolidation lag, and `<5` + 2D suppression.

---

## Stage P1 (`P1-1` to `P1-10`) — Management & Governance Fixes: **IMPLEMENTED (Pending Final Ma'at Audit)**

| Item | Status | Evidence & Resolution |
| :--- | :--- | :--- |
| **P1-1 Seasonality B** | **INCLUDED** | Single pre-declared window (`months >= 500 AIHs in 2015–2025`): **`Aug–Dec` (`2,680` AIHs, `48.59%`)**; conflicting `Dec–Mar` text removed from `workspace-shell.js`; AIH timing explicitly does not measure time-to-care or antivenom stock. |
| **P1-2 Cost `VAL_TOT`** | **INCLUDED** | `thoth-wave-ui.js` omits `VAL_TOT` from Executive mode and labels Technical mode strictly as `nominal BRL (no IPCA deflation; SH/SP combined; 33.71% filled in A — not budget evidence)`. |
| **P1-3 Actionable Layer & Roadmap** | **INCLUDED** | Roadmap boundaries classified: *Aggregate comparison* (CNES, macroregion, municipality flow, `UTI_MES_TO`); *Record linkage (requires lawful key + governance)* (transfers, readmissions, SINAN/SIM/SIVEP/SI-PNI); *Not feasible in RD* (time-to-care, vials, mild cases). |
| **P1-4 Terminology Residual** | **INCLUDED** | Regex scan across `workspace-shell.js`, `thoth-wave-ui.js`, `navigation-schema.js`, `index.html`, `README.md` returned `0` hits for `pediatric patients` / `pacientes pediátricos` (`tests/test_p1_closure.py`). |
| **P1-5 Seal & Triad** | **INCLUDED** | `CURRENT_SEAL_STATE = IN DEVELOPMENT`; `triad-seal.js` modal adds plain line: *"Ptah executes. Ma'at audits with veto. Thoth communicates verified evidence."* |
| **P1-6 Downloads / Export** | **INCLUDED** | `thoth-wave-ui.js` CSV header includes `extraction_date`, `denominator`, `suppression_rule`, `encoding=UTF-8`, `delimiter=comma`, `decimal=dot`, and `0=true_zero, <5_or_supr.=privacy_suppressed(never_0), N/A=missing`. |
| **P1-7 Governance** | **INCLUDED** | Technical responsible: **Gabriel Gomes da Silva (`@GOMESAI`)**; update cadence: upon DATASUS monthly/annual closure; errata channel: GitHub Issues + `P0_AUDIT_AND_ERRATA_2026_12_23.md`; license: `Apache-2.0`; `VERIFIED EVIDENCE` requires all P0 + blocking P1 closed and Ma'at final rubric clearance. |
| **P1-8 `410/410` Recount** | **INCLUDED** | Independent DuckDB SQL recount on `RDMG_2015_2025_pediatric_bronze.parquet` confirmed `10 to 14 years` (`410` raw = `410` unique `N_AIH`, `14y=74`) and `15 to 17 years` (`410` raw = `410` unique `N_AIH`, `15y=114`, `17y=155`, `18y=0`) — true coincidence, zero double-counting. |
| **P1-9 Motion / SVGs** | **INCLUDED** | Zero external `.gif` files (`0` bytes); all inline SVGs (`niche-icons.js`, `triad-seal.js`) encode zero numbers and pause under `@media (prefers-reduced-motion: reduce)`. |
| **P1-10 Presentation Freeze** | **INCLUDED** | Freeze active on `v5.7.0` (`262bb14` superseded; P0/P1 fixes staged locally pending Ma'at final verdict + explicit developer authorization before any presentation/validation use). |
