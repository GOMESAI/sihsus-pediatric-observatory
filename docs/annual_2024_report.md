# Annual Cohort Extraction Report — MG / 2024 (12-Month Controlled Pilot)

- **Reference Scope:** `MG / 2024` (`12/12` monthly competencies validated)
- **Full Year Complete:** `True` (`12/12` months validated; full `2015–2025` series consolidated in [docs/historical_2015_2025_report.md](./historical_2015_2025_report.md))
- **Analytics Engine:** `annual_analytics v1.0.0`

## 1. Month-by-Month Consolidated Table (`2024-01` .. `2024-12`)

| Competency | Status | Raw MG AIHs | MOC `314330` | Accepted `0–17` | Cap. V (`F00–F99`) | `F32–F33` | Cap. V Mean LOS | All `0–17` Mean LOS |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2024-01` (Jan) | `VALIDATED` | 122,143 | 2,803 | 407 | 10 | supr. | 4.20 | 5.88 |
| `2024-02` (Fev) | `VALIDATED` | 122,371 | 2,825 | 508 | 11 | 5 | 6.00 | 4.93 |
| `2024-03` (Mar) | `VALIDATED` | 131,254 | 2,925 | 435 | <5 | <5 | — | 4.61 |
| `2024-04` (Abr) | `VALIDATED` | 139,135 | 3,298 | 514 | supr. | <5 | — | 5.34 |
| `2024-05` (Mai) | `VALIDATED` | 133,685 | 2,987 | 536 | 12 | 6 | 3.42 | 5.07 |
| `2024-06` (Jun) | `VALIDATED` | 128,533 | 2,957 | 449 | 9 | <5 | 3.67 | 4.87 |
| `2024-07` (Jul) | `VALIDATED` | 132,337 | 2,619 | 411 | 9 | supr. | 3.00 | 5.25 |
| `2024-08` (Ago) | `VALIDATED` | 134,161 | 2,766 | 395 | 13 | supr. | 5.23 | 4.68 |
| `2024-09` (Set) | `VALIDATED` | 131,953 | 2,378 | 325 | 9 | <5 | 8.78 | 5.70 |
| `2024-10` (Out) | `VALIDATED` | 132,844 | 2,873 | 400 | 12 | <5 | 3.50 | 5.94 |
| `2024-11` (Nov) | `VALIDATED` | 126,661 | 3,150 | 467 | supr. | <5 | — | 4.59 |
| `2024-12` (Dez) | `VALIDATED` | 123,002 | 2,873 | 434 | 13 | <5 | 5.62 | 4.58 |

> **LGPD / ECA Privacy Note:** Primary small-cell (`<5` = `0–4` incl. zero beside suppressed neighbors), complementary (`supr.` on `2024-04` and `2024-11` Cap. V and on `F32–F33` in `2024-01`, `2024-07`, `2024-08` to block `<5` `other_chapter_v` subtraction, matching `DEFAULT_HARNESS_SNAPSHOT` and `thoth-wave-data.js`), and suppressed-row Mean LOS masking (`—`) applied to prevent indirect reconstruction of protected `0–4` cells (including floating-point mean back-calculation).

## 2. Annual Reconciliation Totals (`2024`)

- **Raw MG AIHs Read:** `1,558,079`
- **Montes Claros (`MUNIC_RES = 314330`):** `34,454` (Excluded geography: `1,523,625`)
- **Accepted Pediatric AIHs (`0–17`):** `5,281` (Unique `N_AIH` across months: `5,281`, cross-month repeated `N_AIH`: `0`)
- **Target MOC Rejected:** `29,173` · **All-Stage Rejected:** `1,552,798` · **Reconciled:** `True`
- **Total Chapter V (`F00–F99` Primary):** `115`

## 3. Descriptive Hospital Volume Highlights (AIH Counts, `2024`)

> **Methodological Guardrail:** Counts reflect inpatient billing authorizations (**AIH ≠ unique patient**), restricted to residents (`MUNIC_RES = 314330 ≠ MUNIC_MOV` occurrence). Hospital AIH volume must **not** be interpreted as community incidence, prevalence, or causal risk; `X60–X84` never equates automatically to confirmed suicide attempts.

1. **Peak Month (Chapter V `F00–F99`):** `2024-08` (Agosto) — `13` AIHs (`11.3%` of annual Cap. V; ties: `['2024-08', '2024-12']`)
2. **Peak Month (All Pediatric `0–17`):** `2024-05` — `536` AIHs (`10.1%`)
3. **Dominant Age Group (Chapter V):** `15 a 17 anos` (`15 to 17 years`) — `74` AIHs (`64.3%` of Cap. V; All `0–17` dominant: `Menores de 1 ano` with `1806`)
4. **Top Pathology in Dominant Cap. V Age Group (`15 a 17 anos`):** Category `F32` (*Episódio depressivo*, `supr.` AIHs — complementary suppression applied to prevent `F33` age-band subtraction against `F32–F33` `15–17y = 37`); Specific ICD-10 `F329` (*Episódio depressivo não especificado*, `13` AIHs / `17.6%`)
5. **Top Pathology Overall (Annual Chapter V Closing):** Category `F32` (*Episódio depressivo*, `supr.` AIHs — complementary suppression applied to prevent `F320` `<5` 4-character subtraction); Specific ICD-10 `F329` (*Episódio depressivo não especificado*, `20` AIHs / `17.4%`)

## 4. Top-15 Chapter V 3-Character Category Ranking — Partial Display (`DIAG_PRINC`, `2024`)

| ICD-10 | Description | AIHs | Share of Cap. V |
| :--- | :--- | ---: | ---: |
| `F32` | Episódio depressivo (Depressive episode) | supr. | — |
| `F01` | Demência vascular (Vascular dementia) | 9 | 7.8% |
| `F20` | Esquizofrenia (Schizophrenia) | 8 | 7.0% |
| `F33` | Transtorno depressivo recorrente (Recurrent depressive disorder) | 6 | 5.2% |
| `F23` | Transtornos psicóticos agudos e transitórios (Acute and transient psychotic disorders) | <5 | — |
| `F60` | Transtornos específicos da personalidade (Specific personality disorders) | <5 | — |
| `F84` | Transtornos globais do desenvolvimento (Pervasive developmental disorders) | <5 | — |
| `F05` | Delirium não induzido pelo álcool/substâncias (Delirium, not induced by alcohol/psychoactive substances) | <5 | — |
| `F06` | Outros transtornos mentais devidos a lesão cerebral (Other mental disorders due to brain damage/dysfunction) | <5 | — |
| `F41` | Outros transtornos ansiosos (Other anxiety disorders) | <5 | — |
| `F39` | Transtorno do humor [afetivo] não especificado (Unspecified mood [affective] disorder) | <5 | — |
| `F09` | Transtorno mental orgânico não especificado (Unspecified organic mental disorder) | <5 | — |
| `F91` | Distúrbios de conduta (Conduct disorders) | <5 | — |
| `F22` | Transtornos delirantes persistentes (Persistent delusional disorders) | <5 | — |
| `F29` | Psicose não orgânica não especificada (Unspecified nonorganic psychosis) | <5 | — |

> **Partial Ranking Note:** Table displays only the **Top-15** 3-character categories; remaining rare `<5` categories outside the Top-15 are omitted so individual `<5` counts cannot be bounded from the `n = 115` residual.

## 5. Clinical-Age Plausibility & Secondary Surveillance (`analytics v1.1.0`)

- **Clinical-Age Plausibility Sensitivity (zero silent deletion):**
  - Principal Chapter V (`F00–F99`): **`115` raw accepted** → **`supr.` clinically plausible** (`<5` `AGE_CLINICAL_ANOMALY` under 5y; individual code, competency, and age details omitted from public layer — audited in [`docs/clinical_plausibility_audit_2024.md`](./clinical_plausibility_audit_2024.md)).
  - Depressive Episodes (`F32–F33`): **`55` raw accepted** → **`supr.` clinically plausible**.
  - Self-Harm (`X60–X84`): **`<5` raw accepted** → **`<5` clinically plausible** (`<5` under-5y anomaly; `<5` 5–9y review; individual code, competency, and age tuples omitted from public layer).
- **Secondary Diagnosis Completeness (`DIAGSEC1..9`) & Bidirectional `X60–X84 × F00–F99` Recheck:**
  - `DIAGSEC1` populated in **`467/5,281` (`8.8%`)** accepted AIHs (`100.0%` of `S/T` trauma/poisoning `DIAG_PRINC`, vs. **`0.0%` (`0/115`)** of Chapter V primary AIHs). `DIAGSEC2..9`, `DIAG_SECUN`, `CID_ASSO`, `CID_MORTE`, and `CID_NOTIF` are `0%` populated in `2024` Montes Claros `0–17`.
  - Bidirectional `X60–X84 × F00–F99` check (`Via 1: <5`, `Via 2: <5`, `Group B: <5`, `0–4` incl. zero) reconciled with `recheck_partition_consistent = True`.
- **Independent Surveillance Layers:**
  - **Undetermined Intent (`Y10–Y34`):** **`<5` AIHs** *(individual code pairs omitted from public layer)* monitored strictly separately as under-reporting alert.
  - **Drug & Medication Poisonings (`T36–T50`):** **`14` AIHs** (explicitly excluding `53` animal-venom `T63` encounters; rare co-coded individual age/code pair omitted from public layer).
