# Data Dictionary — SIH/SUS Hospital Admission Fields

> **Primary Official Reference Verified:** `IT_SIHSUS_1603.pdf` — *Ministério da Saúde / DATASUS / DIDIS: Disseminação de Informações do Sistema de Informações Hospitalares (SIH) — Informe Técnico referente ao processamento 2016-03* (`ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Doc/IT_SIHSUS_1603.pdf`), cross-checked empirically against `data/raw/sihsus/RDMG2401.dbc` (`122,143` MG records; `113` columns).

> **Field-Count Correspondence Note (`10 Core + 3 Complementary Fields`):** `config/project_config.yaml` (`expected_sih_fields`) defines **10 core analytical fields** (`#1`–`#10`). In RD microdata (`RDMG2401.dbc`) and `IT_SIHSUS_1603.pdf`, interpreting those 10 fields without methodological errors also requires **3 complementary structural fields** (`C1`–`C3`: `COD_IDADE`, `DIAGSEC1..9`, and `SEQ_AIH5`). All 13 items are enumerated individually below without merging distinct variables.

| # | Field | Layout (`IT_SIHSUS_1603.pdf`) | Pipeline Role | Observed Format / Encoding (Pilot `RDMG2401.dbc`) | Validation Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `MUNIC_RES` | `char(6)` — Município de Residência do Paciente | Primary geographic filter (Montes Claros/MG) | 6-digit IBGE string; Montes Claros = `314330` (`2,803` rows in MG pilot) | **Verified** (`RDMG2401.dbc` & `IT_SIHSUS_1603.pdf`) |
| 2 | `MUNIC_MOV` | `char(6)` — Município do Estabelecimento | Supplementary hospital-location analysis only | 6-digit IBGE string (`314330` = `4,288` rows in MG pilot) | **Verified** (`RDMG2401.dbc` & `IT_SIHSUS_1603.pdf`) |
| 3 | `DIAG_PRINC` | `char(4)` — Código do diagnóstico principal (CID10) | Mutually exclusive primary ICD-10 classification | 3–4 char uppercase ICD-10 string (`O800`, `F329`, etc.); `0` nulls/blanks across all `122,143` MG rows | **Verified** (`RDMG2401.dbc` & `IT_SIHSUS_1603.pdf`) |
| 4 | `SEXO` | `char(1)` — Sexo do paciente | Demographic stratification | String codes `'1'` (Male) and `'3'` (Female) in RD microdata (not `'2'`) | **Verified** (`RDMG2401.dbc`; numeric domain per manual) |
| 5 | `IDADE` | `numeric(2)` — Idade (paired with `COD_IDADE`) | Filter `0–17` and map 5 pediatric strata | Integer age value normalized using `COD_IDADE` (`0` nulls/blanks in `122,143` MG rows) | **Verified** (`RDMG2401.dbc` & `IT_SIHSUS_1603.pdf`) |
| 6 | `DT_INTER` | Listed as `DI_INTER` (`char(8)`, admission date) in `IT_SIHSUS_1603.pdf`; RD DBF uses `DT_INTER` | Temporal validity (`DT_SAIDA >= DT_INTER`) & admission year | `YYYYMMDD` strings (`0` missing/unparseable across all `122,143` MG rows) | **Verified** (`RDMG2401.dbc`; note layout alias) |
| 7 | `DT_SAIDA` | `char(8)` — Data de saída (`aaaammdd`) | Temporal validity (`DT_SAIDA >= DT_INTER`) | `YYYYMMDD` strings (`0` missing/unparseable and `0` rows with `DT_SAIDA < DT_INTER` across `122,143` MG rows) | **Verified** (`RDMG2401.dbc` & `IT_SIHSUS_1603.pdf`) |
| 8 | `DIAS_PERM` | `numeric(5)` — Dias de Permanência | Length of stay descriptive analysis | Non-negative integers (`0` null/negative across all `2,803` Montes Claros rows) | **Verified** (`RDMG2401.dbc` & `IT_SIHSUS_1603.pdf`) |
| 9 | `VAL_TOT` | `numeric(14,2)` — Valor total da AIH | Billing cost descriptive analysis (BRL) | Non-negative floats (`0` null/negative across all `2,803` Montes Claros rows) | **Verified** (`RDMG2401.dbc` & `IT_SIHSUS_1603.pdf`) |
| 10 | `IDENT` | `char(1)` — *"Identificação do tipo da AIH"* | Separate normal vs. continuation AIHs | Observed in `RDMG2401.dbc`: `'1'` (`121,572` MG / `2,803` MOC / `407` 0–17) and `'5'` (`571` MG / `0` MOC) | **Partially verified** (layout confirmed in `IT_SIHSUS_1603.pdf`; full code domain table **pending external *Manual Técnico Operacional do SIH/SUS* check**) |
| C1 | `COD_IDADE` *(comp.)* | `char(1)` — Unidade de medida da idade | Required to decode `IDADE` reliably | `'2'`=days (`0..30` → `<1 yr`), `'3'`=months (`1..11` → `<1 yr`), `'4'`=years (`1..99`), `'5'`=`100+` (`100 + IDADE`) | **Verified** (`RDMG2401.dbc` & `IT_SIHSUS_1603.pdf`) |
| C2 | `DIAGSEC1..9` *(comp.)* | `char(4)` + `TPDISEC1..9` (`DIAG_SECUN` zeroed from `201501`) | Supplementary secondary ICD-10 context (not mixed into primary indicators) | `DIAG_SECUN = '0000'` across all `122,143` rows; secondary codes recorded in `DIAGSEC1..DIAGSEC9` | **Verified** (`RDMG2401.dbc` & `IT_SIHSUS_1603.pdf`) |
| C3 | `SEQ_AIH5` *(comp.)* | `char(3)` — *"Sequencial de longa permanência (AIH tipo 5)"* | Tracks long-stay AIH sequence paired with `IDENT='5'` | Empirically `'000'` across all `122,143` rows in `RDMG2401.dbc` (including `571` `IDENT='5'` rows) | **Partially verified** (layout confirmed in `IT_SIHSUS_1603.pdf`; domain usage **pending external manual verification**) |
| C4 | `RACA_COR` *(comp.)* | `char(2)` — *Raça/cor do paciente* (`TAB_SIH.zip` / `CNV/RACACOR.CNV`) | Equity stratification (provenance-audited) | `'01'`=Branca, `'02'`=Preta, `'03'`=Parda, `'04'`=Amarela, `'05'`=Indígena, `'00'`/`'99'`/blank=Sem informação | **Verified** (`docs/dictionaries/RACACOR.CNV`, SHA-256 `9a9a88bea4575d91f1f5a81ad8b3423e235f4ce21d3e3541825a529b131e63f7`) |

## Methodological Audit of `IDENT` & `SEQ_AIH5`

1. **Primary DATASUS Source (`IT_SIHSUS_1603.pdf`):** Directly establishes `IDENT` as *"Identificação do tipo da AIH"* (`char(1)`) and `SEQ_AIH5` as *"Sequencial de longa permanência (AIH tipo 5)"* (`char(3)`), confirming the explicit linkage between AIH subtype `5` and long-stay continuation billing.
2. **Empirical Pilot Observation (`RDMG2401.dbc`):**
   - Overall Minas Gerais (`122,143` rows): `IDENT = '1'` (`121,572` AIHs) and `IDENT = '5'` (`571` AIHs, including psychiatric/substance codes such as `F200`, `F192`, `F03`). Notably, all `571` `IDENT = '5'` rows in `RDMG2401.dbc` carried `SEQ_AIH5 = '000'` in that competency file.
   - Montes Claros (`2,803` all-age rows; `407` pediatric `0–17` rows): `100%` had `IDENT = '1'` and `SEQ_AIH5 = '000'`.
3. **Explicit Pending Validation Notice:** Because `IT_SIHSUS_1603.pdf` documents field layout names and sizes without printing the full numeric value table (`1`, `3`, `5`), complete administrative code-value confirmation remains **flagged as pending verification against the complete *Manual Técnico Operacional do SIH/SUS* / `SISAIH01` capture specification** before multi-year (`2015–2025`) consolidation. Continuation AIHs (`IDENT != '1'`) must **never** be counted automatically as new admissions or unique patient readmissions.

## Derived Analytical Columns (Generated in `src/transform_clean.py`)

| Derived Column | Source Column(s) | Transformation Purpose |
| --- | --- | --- |
| `ANO_INTER` | `DT_INTER` | Admission year (`2015–2025` subject to monthly coverage audit) |
| `IDADE_ANOS` | `COD_IDADE` + `IDADE` | Standardized completed years (`0–17`; `< 1` yr normalized to `0`) |
| `FAIXA_ETARIA` | `IDADE_ANOS` | 5 standardized pediatric strata: `< 1 year`, `1–4`, `5–9`, `10–14`, `15–17` |
| `GRUPO_CID10` | `DIAG_PRINC` | Mutually exclusive primary ICD-10 category (longest-prefix match) |
| `TIPO_AIH` | `IDENT` | Preserves raw `IDENT` code for admission-unit traceability |
| `REJECTION_STAGE` / `ALL_REJECTION_REASONS` | Stages 1–4 filters | Generated on `*_rejected.csv` so every excluded record keeps a unique stage and pipe-delimited list of all failing rules |
