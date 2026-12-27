# Epidemiological Expansion & Length-of-Stay Documentation (`v2.3.0`)

- **Source Module:** [src/epidemiological_analytics.py](../src/epidemiological_analytics.py)
- **Validated Input Basis:** Accepted inpatient AIHs only (`data/validated/RDMG2401_validated.parquet`, `n = 407`, `407` unique `N_AIH`, `IDENT = '1'`).

---

## 1. CID-10 Chapter V (`F00–F99`) × Normalized Age Group (`COD_IDADE`)
Cross-tabulation of all `10` accepted AIHs whose principal diagnosis (`DIAG_PRINC`) falls in Chapter V:

| Diagnostic Subgroup | `< 1 yr` | `1–4 yrs` | `5–9 yrs` | `10–14 yrs` | `15–17 yrs` | Missing/Invalid Age | Total (% of Cap. V) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Depressive episodes (`F32–F33`)** | `<5` | `<5` | `<5` | `<5` (`—`) | `<5` (`—`) | `<5` | **`supr.`** (`—`) |
| **Other mood disorders (`F30–F31, F34–F39`)** | `<5` | `<5` | `<5` | `<5` | `<5` | `<5` | **`<5`** (`—`) |
| **Other Chapter V (`F00–F29, F40–F99`)** | `<5` | `<5` | `<5` | `<5` | `<5` | `<5` | **`<5`** (`—`) |
| **Total Chapter V Primary AIHs** | **`<5`** | **`<5`** | **`<5`** | **`<5`** | **`supr.`** | **`<5`** | **`10`** (`100%`) |

*(Amendment C/D `<5` and `supr.` suppression applied under LGPD Art. 14 / ECA / CD/ANPD 1/2023: **`<5` covers integer counts `0–4` (zero included)** whenever any cell in the breakdown is suppressed, preventing reconstruction across rows/columns/totals; `supr.` marks complementary suppression preserving full `[0, 4]` feasibility. Exact totals reconcile in the restricted internal environment `data/validated/` with zero age inference.)*

## 2. Secondary Mental Health Diagnoses Among Remaining Accepted AIHs (`n = 397`)
- **Inspected Schema Positions:** `DIAGSEC1..DIAGSEC9`, `CID_ASSO`, `CID_MORTE`, `CID_NOTIF`, plus `DIAG_SECUN` (verified `'0000'` zero-filled across all rows per `IT_SIHSUS_1603.pdf`).
- **Real Pilot Findings (`RDMG2401_validated.parquet`):**
  - *AIHs with secondary mental and behavioral disorder diagnoses (`F00–F99`):* **`<5`** *(masked under `<5 = 0–4` alongside the suppressed row in Section 4; exact reconciliation verified only in the restricted local environment `data/validated/`)*
  - *AIHs with recorded non-Chapter-V secondary diagnoses (`DIAGSEC1`):* **`42`** (10.6%, e.g., `X588`, `W199`, `X220`, `Y838`, `I500`; `TPDISEC1`: `'1'=supr.`, `'2'=<5`)
  - *AIHs with no secondary diagnosis recorded:* **`supr.`** among non-Chapter-V AIHs (`supr.` across all `407` — complementary suppression blocking subtraction recovery of the `<5` secondary Chapter V row)
  - *Unavailable secondary schema:* **`0`** (`DIAGSEC1..9` present across all rows)
- **Methodological Guardrail:** When multi-year extractions yield secondary Chapter V codes, each AIH is counted once in the unique aggregate (`N_AIH`), never double-counted when multiple `DIAGSEC*` columns hold `F`-codes, and never labeled as a primary psychiatric admission.

## 3. Self-Inflicted Injuries (`X60–X84`) Independent Analytical Dimension
- Evaluated across principal (`DIAG_PRINC`), secondary (`DIAGSEC1..9`), and associated (`CID_ASSO`, `CID_MORTE`, `CID_NOTIF`) fields.
- **Real Pilot Findings (`RDMG2401_validated.parquet`, `n = 407`):** **`<5` AIHs** (`0–4`, zero included) matched `X60–X84` across Groups A (*with Chapter V association*), B (*without identified Chapter V*), and C (*insufficient diagnostic info*). *(Aligned with public `index.html` pilot mask; exact reconciliation verified only in the restricted local environment `data/validated/`.)*
- **Restriction:** `X60–X84` codes are strictly kept separate from Chapter V primary categories and never equated automatically with suicide attempts or psychiatric diagnoses.

## 4. Length of Stay (`DIAS_PERM`) Analysis
Validated `DIAS_PERM` (`count = 407`, `nulls = 0`, `zeros = 63`, `(DT_SAIDA - DT_INTER).days == DIAS_PERM` for `407/407` rows):

| Cohort / Subgroup | Valid AIHs (`n`) | Total Days | Mean Days | Median Days | Min–Max | Sample Std Dev |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Depressive episodes (`F32–F33`) | `supr.` | `—` | `—` | `—` | `—` | `—` |
| Other mood disorders (`F30–F31, F34–F39`) | `<5` | `—` | `—` | `—` | `—` | `—` |
| Other Chapter V (`F00–F29, F40–F99`) | `<5` | `—` | `—` | `—` | `—` | `—` |
| **Principal Chapter V (`F00–F99`, all)** | **`10`** | **`42`** | **`4.20`** | **`2.0`** | **`0–12`** | **`4.02`** |
| **Secondary Chapter V (non-primary)** | **`<5`** | `—` | `—` | `—` | `—` | `—` |
| **Any Chapter V (deduplicated unique AIHs)** | **`supr.`** | `—` | `—` | `—` | `—` | `—` |
| **Other accepted pediatric AIHs (`non-Cap. V`)** | **`397`** | **`2,350`** | **`5.92`** | **`3.0`** | **`0–97`** | **`9.48`** |
| **All accepted inpatient AIHs (benchmark)** | **`407`** | **`2,392`** | **`5.88`** | **`3.0`** | **`0–97`** | **`9.38`** |
