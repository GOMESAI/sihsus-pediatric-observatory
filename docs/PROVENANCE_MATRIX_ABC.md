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

> **Correção Residência × Ocorrência (`2026-12-26`, branch `fix/residence-occurrence-abc-hugo`):** Os arquivos `RDMG*.dbc` capturam **internações ocorridas em hospitais de MG** (`5.515` em `2015–2025`). Todas as taxas sobre a população residente IBGE 2022 (`4.517.400`) passaram a usar **exclusivamente `resident_MG` tratados em MG (`5.485`; `30` outros estados; `0` ignorada/inválida; completude `100,00%`)** via `core/residence.py`. **Limitação:** residentes de MG internados fora de MG não constam nesta base e não são estimados.

| Número Principal | Fonte Primária | Extração / Escopo | Código Executor | Teste Automatizado | Saída Pública |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`5.515`** ocorrência em MG / **`5.485`** residentes de MG tratados em MG (`2015–2025`) | Camada Bronze neutra (`RDMG_2015_2025_pediatric_bronze.parquet`, `1.982.744` AIHs `0–17`) | `132/132` meses (`30` outros estados · `0` ign./inv.) | `core/residence.py`, `studies/series_2015_2025.py`, `studies/thoth_wave_engine.py` | `tests/test_residence_classification.py`, `tests/test_p0_3_rates_and_denominators.py` | `README.md`, `index.html#research/niche-scorpionism` |
| **`11,04/100k/ano`** · **`121,42/100k`** acum. 11a (`IC95% 118,23–124,68`) | IBGE SIDRA `t/9514` (`4.517.400`, fixo `2022`) + `resident_MG` (`5.485`) | Taxa residente-alinhada (exclui MG tratados fora de MG; `2024` ocorrência = `416`) | `core/residence.py`, `src/population_rates.py` | `tests/test_residence_classification.py`, `tests/test_p0_3_rates_and_denominators.py` | `assets/js/thoth-wave-data.js`, `assets/js/bc-series-data.js` |

---

## 3. Nicho C — COVID-19 Pediátrica (`Minas Gerais · B34.2 / U07.1 / U07.2 · 0–17 anos`)

> **Correção Residência × Ocorrência (`2026-12-26`, branch `fix/residence-occurrence-abc-hugo`):** As séries `RDMG*.dbc` refletem **ocorrência em MG** (`3.992` união / `3.823` `DIAG_PRINC` em `2020–2025`). As taxas sobre a população residente IBGE 2022 (`4.517.400`) passaram a usar **exclusivamente `resident_MG` tratados em MG (`3.967` união / `3.798` `DIAG_PRINC`; `25` outros estados; `0` ign./inv.; completude `100,00%`)** via `core/residence.py`. **Limitação:** residentes de MG internados fora de MG não constam nesta base e não são estimados.

| Número Principal | Fonte Primária | Extração / Escopo | Código Executor | Teste Automatizado | Saída Pública |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`3.992`** união / **`3.823`** `DIAG_PRINC` ocorrência MG · **`3.967`** / **`3.798`** residentes MG (`2020–2025`) | Camada Bronze neutra (`RDMG_2015_2025_pediatric_bronze.parquet`) | `72/72` meses ativos (`2015–2019 = 0`; `U07.1/U07.2 = 0`; `25` outros estados) | `core/residence.py`, `studies/series_2015_2025.py`, `studies/thoth_wave_engine.py` | `tests/test_residence_classification.py`, `tests/test_tabnetbd_reconciliation.py` | `README.md`, `index.html#research/niche-covid19` |
| **`14,64/100k/ano`** · **`87,82/100k`** acum. 6a (`IC95% 85,10–90,59`) | IBGE SIDRA `t/9514` (`4.517.400`, fixo `2022`) + `resident_MG` (`3.967`) | Taxa residente-alinhada (exclui MG tratados fora de MG; `2024` ocorrência = `150`, `resident_MG = 150`, `0` outras UFs → **`3,32/100k`**) | `core/residence.py`, `src/population_rates.py` | `tests/test_residence_classification.py`, `tests/test_p0_3_rates_and_denominators.py` | `assets/js/thoth-wave-data.js`, `assets/js/bc-series-data.js` |

---

## 4. Nota de Auditoria Honesta (`RACA_COR` em `SCIENTIFIC_REVALIDATION_P1.md`)
Na linha 52 de [SCIENTIFIC_REVALIDATION_P1.md](./SCIENTIFIC_REVALIDATION_P1.md) (`n = 715`), a categoria `04 Amarela` permanece suprimida (`<5`) e `02 Preta` recebe **supressão complementar (`supr.`)** para impedir reconstrução residual; nenhum número validado da base local foi alterado. *(Valores brutos e equações residuais removidos na revisão P0 de privacidade — ver Entrada `37` do diário.)*

## 5. Verificação Reprodutível
```powershell
pytest -q -p no:cacheprovider
python scripts/verify_release_gates.py
```
