# Matriz Integral de Proveniência — Nichos A, B e C (`Parte 4`)

**Objetivo:** Permitir que qualquer auditor, gestor público, recrutador ou revisor científico rastreie cada número principal publicado até sua **fonte primária**, **extração/escopo**, **módulo de código**, **teste automatizado** e **saída pública protegida (`<5`)**.

---

## 1. Nicho A — Saúde Mental Pediátrica (`Montes Claros/MG · MUNIC_RES=314330 · 0–17 anos`)

| Número Principal | Fonte Primária | Extração / Escopo | Código Executor | Teste Automatizado | Saída Pública |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`122.143 → 2.803 → 407`** AIHs (`10` Cap. V) | DATASUS `RDMG2401.dbc` (piloto `2024-01`) | `exec-20261212T202314Z-e6bf81` (`pipeline 1.1.0`) | `src/extract_pilot.py`, `src/transform_clean.py`, `acquisition/cli.py` | `tests/test_extraction.py`, `tests/test_operational_truth_sync.py` | `README.md`, `docs/pilot_extraction_report.md`, `index.html` *(subgrupos `<5`/`supr.`)* |
| **`1.558.079 → 34.454 → 5.281`** AIHs (`115` Cap. V) | DATASUS `RDMG2401..2412.dbc` (`2024`) | `12/12` meses validados (`0` `N_AIH` repetidos) | `src/annual_analytics.py`, `src/epidemiological_analytics.py` | `tests/test_annual_analytics.py`, `tests/test_epidemiology.py` | `docs/annual_2024_report.md`, `index.html#research/annual-cohort` |
| **`14.430.324 → 298.329 → 46.134`** AIHs (`715` Cap. V; `709` plausíveis) | DATASUS `RDMG1501..2512.dbc` (`2015–2025`) | `132/132` meses validados (`Mode 3` CLI autorizado; `2024-01` reconciliado — ver Entrada `38`) | `src/historical_analytics.py`, `src/sql_warehouse.py` | `tests/test_sql_warehouse_and_bi.py`, `tests/test_cid10_semantic_and_plausibility.py`, `tests/test_part2_numbers_scope_audit.py` | `docs/historical_2015_2025_report.md`, `index.html#research/epidemiology` |
| **`F32–F33 = 282`** (`2015–2025`) · **`55`** (`2024`) | `RDMG1501..2512.dbc` (`DIAG_PRINC`) | Reconciliado `SQL == Python` (`10/10`) | `src/epidemiological_analytics.py`, `sql/views_powerbi.sql` | `tests/test_sql_warehouse_and_bi.py`, `tests/test_adversarial_privacy_audit.py` | `index.html` (filtro `F32 → n=55` em `2024`; `n=282` em `2015–2025`) |
| **`F012 = 17`** (`2023–2025`, `9` em `2024`, `1` CNES anon.) | `RDMG2301..2512.dbc` + SIGTAP | Auditoria forense sem deleção (`0303170131`/`0303170140`) | `src/cid10_semantic.py` | `tests/test_cid10_semantic_and_plausibility.py` | `docs/CID10_SEMANTIC_AND_F01_REPORT.md` *(`supr.` + `<5` no faturamento)* |
| **`X60–X84 = 28`** (`2015–2025`) · **`<5`** (`2024`) | `RDMG1501..2512.dbc` (`DIAGSEC1..9`) | Dimensão independente (Cap. XX ≠ tentativa confirmada) | `src/epidemiological_analytics.py`, `src/privacy_filter.py` | `tests/test_plausibility_and_surveillance.py`, `tests/test_privacy_filter.py` | `docs/historical_2015_2025_report.md`, `index.html` *(`<5` anual)* |
| **`97.905`** hab. `0–17a` · **`11,75/10k`** (`= 117,46/100k`; `IC95% 9,70–14,10/10k`) | IBGE SIDRA `t/9514` (Censo 2022, `3143302`) | Denominador fixo Censo 2022 (Garwood exato; escala `/10k` MOC vs `/100k` MG) | `config/ibge_censo_2022_pediatric.json`, `src/population_rates.py` | `tests/test_p1_ibge_rates_and_pages.py` | `docs/SCIENTIFIC_REVALIDATION_P1.md`, `index.html#overview/government-brief` |
| **`43,67/10k`** (`= 436,68/100k`; `15–17a`, `74 / 16.946`, `IC95% 34,29–54,82/10k`) | IBGE SIDRA `t/9514` + `RDMG2401..2412.dbc` | Taxa exploratória `AIH/10.000` (não incidência; equiv. `/100k` explícito) | `src/population_rates.py` | `tests/test_p1_ibge_rates_and_pages.py` | `docs/SCIENTIFIC_REVALIDATION_P1.md`, `index.html#overview/government-brief` |
| **`4.792` AIHs `DIAGSEC1`** (total de linhas `DIAGSEC1..9` `supr.`) | `data/warehouse/sihsus_analytics.db` (`fact_secondary_diagnoses`) | `4.792` AIHs únicas (`10,4%` de `46.134`); total de linhas `fact_secondary_diagnoses` suprimido (`supr.`) para proteger `<5` linhas em `DIAGSEC2..9` | `src/sql_warehouse.py`, `src/epidemiological_analytics.py` | `tests/test_sql_warehouse_and_bi.py`, `tests/test_part2_numbers_scope_audit.py` | `README.md`, `index.html#engineering/sql` |

---

## 2. Nicho B — Escorpionismo Pediátrico (`Minas Gerais · T63.2 + X22 · 0–17 anos`)

| Número Principal | Fonte Primária | Extração / Escopo | Código Executor | Teste Automatizado | Saída Pública |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`416`** AIHs primárias `T63.2` (`2024`) | Camada Bronze neutra (`data/bronze/RDMG_2024_2024_pediatric_bronze.parquet`, `205.540` AIHs) | `2024` validado (`132` meses `B/C` **pendente**) | `core/bronze.py`, `studies/study_b_scorpionism/protocol.py` | `tests/test_menu_especial_and_studies.py`, `tests/test_architecture_boundaries.py` | `README.md`, `index.html#research/niche-scorpionism` |
| **`4.517.400`** hab. `0–17a` · **`9,21/100k`** (`IC95% 8,35–10,14`) | IBGE SIDRA `t/9514` (Censo 2022, UF `31`) | Denominador fixo Censo 2022 (Garwood exato) | `config/ibge_censo_2022_pediatric.json`, `src/population_rates.py` | `tests/test_p1_ibge_rates_and_pages.py` | `docs/SCIENTIFIC_REVALIDATION_P1.md`, `index.html#research/niche-scorpionism` |
| **`221`** AIHs `1–4a` · **`22,93/100k`** (`221 / 963.622`, `IC95% 20,01–26,17`) | IBGE SIDRA `t/9514` + Bronze `2024` MG | Estrato etário pediátrico (`T63.2 ≠ SINAN`) | `src/population_rates.py`, `studies/study_b_scorpionism/protocol.py` | `tests/test_p1_ibge_rates_and_pages.py` | `docs/SCIENTIFIC_REVALIDATION_P1.md` |

---

## 3. Nicho C — COVID-19 Pediátrica (`Minas Gerais · B34.2 / U07.1 / U07.2 · 0–17 anos`)

| Número Principal | Fonte Primária | Extração / Escopo | Código Executor | Teste Automatizado | Saída Pública |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`150`** AIHs união `B34.2` (`2024`; `0` `U07.1/U07.2`) | Camada Bronze neutra (`data/bronze/RDMG_2024_2024_pediatric_bronze.parquet`) | `2024` validado (`132` meses `B/C` **pendente**) | `core/bronze.py`, `studies/study_c_covid19/protocol.py` | `tests/test_menu_especial_and_studies.py`, `tests/test_architecture_boundaries.py` | `README.md`, `index.html#research/niche-covid19` |
| **`3,32/100k`** (`150 / 4.517.400`, `IC95% 2,81–3,90`) | IBGE SIDRA `t/9514` (Censo 2022, UF `31`) | Denominador fixo Censo 2022 (não substitui `SIVEP-Gripe`) | `src/population_rates.py` | `tests/test_p1_ibge_rates_and_pages.py` | `docs/SCIENTIFIC_REVALIDATION_P1.md`, `index.html#research/niche-covid19` |
| **`97`** AIHs `<1a` · **`43,42/100k`** (`97 / 223.402`, `IC95% 35,21–52,97`) | IBGE SIDRA `t/9514` + Bronze `2024` MG | Estrato `<1a` (`B34.2 ≠ incidência laboratorial`) | `src/population_rates.py` | `tests/test_p1_ibge_rates_and_pages.py` | `docs/SCIENTIFIC_REVALIDATION_P1.md` |

---

## 4. Nota de Auditoria Honesta (`RACA_COR` em `SCIENTIFIC_REVALIDATION_P1.md`)
Na linha 52 de [SCIENTIFIC_REVALIDATION_P1.md](./SCIENTIFIC_REVALIDATION_P1.md) (`n = 715`), a categoria `04 Amarela` permanece suprimida (`<5`) e `02 Preta` recebe **supressão complementar (`supr.`)** para impedir reconstrução residual; nenhum número validado da base local foi alterado. *(Valores brutos e equações residuais removidos na revisão P0 de privacidade — ver Entrada `37` do diário.)*

## 5. Verificação Reprodutível
```powershell
pytest -q -p no:cacheprovider
python scripts/verify_release_gates.py
```
