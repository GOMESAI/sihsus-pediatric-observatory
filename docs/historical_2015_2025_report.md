# Historical Multi-Year SIH/SUS Extraction Report (MG · 2015–2025)

- **Scope:** `MG` residents in Montes Claros (`MUNIC_RES = 314330`), ages `0–17`, hospital inpatient AIHs only.
- **Monthly Competencies Validated:** `132/132` (`full_series_complete = True`)
- **Engine:** `historical_analytics v1.0.0`
- **SQLite Warehouse Reconciled (`SQL == Python`):** `True` (`data/warehouse/sihsus_analytics.db`)

## 1. Year-by-Year Consolidated Table (2015–2025)

| Year | Months | Raw MG AIHs | MOC `314330` | Accepted `0–17` | Cap. V (`F00–F99`) | `F32–F33` | `X60–X84` | Cap. V Mean LOS | All `0–17` Mean LOS |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2015` | 12/12 (`VALIDATED`) | 1,219,598 | 25,472 | 3,992 | 42 (1.05%) | <5 | <5 | 1.45 | 5.93 |
| `2016` | 12/12 (`VALIDATED`) | 1,198,396 | 26,007 | 3,853 | 25 (0.65%) | <5 | <5 | 5.28 | 6.33 |
| `2017` | 12/12 (`VALIDATED`) | 1,198,560 | 23,440 | 3,496 | 14 (0.40%) | <5 | <5 | 10.86 | 6.61 |
| `2018` | 12/12 (`VALIDATED`) | 1,245,760 | 24,876 | 4,062 | 44 (1.08%) | 11 | <5 | 7.41 | 5.89 |
| `2019` | 12/12 (`VALIDATED`) | 1,292,500 | 25,495 | 3,703 | 42 (1.13%) | supr. | <5 | 7.19 | 5.99 |
| `2020` | 12/12 (`VALIDATED`) | 1,114,593 | 21,246 | 3,029 | 44 (1.45%) | 19 | <5 | 3.89 | 6.62 |
| `2021` | 12/12 (`VALIDATED`) | 1,218,746 | 25,100 | 3,834 | 75 (1.96%) | 37 | 7 | 4.49 | 6.04 |
| `2022` | 12/12 (`VALIDATED`) | 1,347,584 | 26,687 | 4,747 | 95 (2.00%) | 46 | <5 | 4.21 | 5.85 |
| `2023` | 12/12 (`VALIDATED`) | 1,437,650 | 29,270 | 4,748 | 94 (1.98%) | 44 | <5 | 4.05 | 5.38 |
| `2024` | 12/12 (`VALIDATED`) | 1,558,079 | 34,454 | 5,281 | 115 (2.18%) | 55 | <5 | 4.59 | 5.10 |
| `2025` | 12/12 (`VALIDATED`) | 1,598,858 | 36,282 | 5,389 | 125 (2.32%) | supr. | <5 | 4.03 | 4.75 |

> **LGPD / ECA Privacy Note:** Primary small-cell (`<5` = `0–4` incl. zero beside suppressed neighbors) and complementary (`supr.` on `2019` and `2025 F32–F33`) suppression applied across `F32–F33` and `X60–X84` annual counts to prevent indirect reconstruction of protected `0–4` cells; multi-year totals (`F32–F33 = 282`, `X60–X84 = 28`) remain preserved.

## 2. Cumulative Mathematical Reconciliation (2015–2025)

- **Raw MG AIHs Read:** `14,430,324`
- **Montes Claros (`MUNIC_RES = 314330`):** `298,329` (Geographic exclusions: `14,131,995`)
- **Accepted Pediatric AIHs (`0–17`):** `46,134` (Unique `N_AIH` across series: `46,134`, cross-month repeats: `0`)
- **Stage 2/3/4 Target Rejections:** `252,195` · **All-Stage Unique Rejected:** `14,384,190` · **Reconciled:** `True`

> **Errata (`2026-12-21`, Parte 2 / `P2-1`):** Revisões anteriores exibiram `14,308,588` / `295,933` (e `2024: 1,436,343` / `32,058`) porque `src/historical_analytics.py:_latest_passing_runs_by_comp` sobrescrevia o log mais recente de `2024-01` pelo registro inicial de `2026-12-09` sem `reconciliation`. Corrigida a seleção newest-first, `2024` passou a reconciliar exatamente com `annual_analytics` (`1,558,079` / `34,454`), sem alterar nenhuma contagem clínica (`46,134`, `715`, `282`, `5,281`, `115`, `55`).

## 3. Historical Highlights, Factorial Profile & Methodological Guardrails

- **Peak Year (Chapter V):** `2025` (`125` Cap. V AIHs)
- **Peak Month (Chapter V across 2015–2025):** `2025-10` (`16` Cap. V AIHs)
- **Dominant Age Group (Cap. V):** `15 to 17 years` (`440` AIHs, `61.5%`)
- **Top 3-Char Chapter V Category Overall:** `F32` — *Depressive episode* (`263` AIHs, `36.8%`)
- **Clinical-Age Plausibility Sensitivity:** Raw Cap. V `715` vs. Plausible `709` (`23` HIGH anomalies, `6` REVIEW flags preserved without deletion)
- **Secondary Surveillance (Separate Dimensions):** `X60–X84` = `28` · `Y10–Y34` = `21` · `T36–T50` = `155`
- **Factorial Care Profile (Chapter V):** Female share `63.1%` · Urgency admissions (`CAR_INT=02`) `93.8%` · In-municipality retention (`MUNIC_MOV=314330`) suppressed (`aggregated`; outside-municipality `<5` & complementary `suppr.` protected)

## 4. Descriptive Period Comparison (Pre-Pandemic vs. Pandemic vs. Post-Pandemic)

> **Non-Causal Note:** Descriptive averages summarize inpatient AIH volume across SIH/SUS billing competencies and do not establish causal effects or community-level prevalence.

| Period | Years | Accepted `0–17` | Cap. V AIHs | Mean Annual Cap. V | Cap. V Share |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Pre-Pandemic (2015–2019) | 5 | 19,106 | 167 | 33.4 | 0.87% |
| Pandemic Period (2020–2021) | 2 | 6,863 | 119 | 59.5 | 1.73% |
| Post-Pandemic (2022–2025) | 4 | 20,165 | 429 | 107.2 | 2.13% |
