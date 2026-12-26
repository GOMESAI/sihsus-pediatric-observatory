# Revalidação Científica & Epidemiológica — Etapa P1 (`v5.4.0`)

**Data:** `2026-12-19` · **Branch:** `feat/v5.4-p1-ibge-exec-public`  
**Fontes reais:** `data/validated/RDMG_2015_2025_validated.parquet` (`46.134` AIHs), `data/bronze/RDMG_2024_2024_pediatric_bronze.parquet` (`205.540` AIHs) e **IBGE SIDRA API (`t/9514` Censo Demográfico 2022 & `t/6579` Estimativas)** salvos em [`config/ibge_censo_2022_pediatric.json`](../config/ibge_censo_2022_pediatric.json).  
**Motor determinístico:** [`src/population_rates.py`](../src/population_rates.py) (IC 95% exato de Garwood para Poisson, sem dependências externas, supressão `<5`).

---

## 1. Denominadores Populacionais Oficiais (`IBGE Censo 2022`)

> **Aviso de Interpretação:** Como projeções etárias intercensitárias anuais (`2015–2025`) para `0–17a` não estão disponíveis na Tabela `6579`, as taxas abaixo usam o **denominador fixo do Censo Demográfico IBGE 2022**. Representam **taxas exploratórias de AIHs hospitalares por 10 mil ou 100 mil residentes** — **nunca** incidência de pacientes únicos, prevalência comunitária ou risco causal.

| Território | Código IBGE | Total (todas as idades) | População `0–17a` | `% 0–17a` | `<1a` | `1–4a` | `5–9a` | `10–14a` | `15–17a` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Montes Claros (MG)** | `3143302` (`DATASUS 314330`) | `414.240` | **`97.905`** | `23,63%` | `5.038` | `22.378` | `27.234` | `26.309` | `16.946` |
| **Minas Gerais** | `31` | `20.539.989` | **`4.517.400`** | `21,99%` | `223.402` | `963.622` | `1.257.588` | `1.263.307` | `809.481` |

---

## 2. Taxas Exploratórias `2024` com IC 95% Exato de Poisson (Garwood)

| Nicho | Recorte (`2024`, `0–17a`) | Eventos (AIHs) | População (`Censo 2022`) | Base | Taxa | Equiv. `/100.000` | IC 95% (na base) |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | :--- |
| **A · Saúde Mental** | Montes Claros · Cap. V (`F00–F99`) | `115` | `97.905` | `/10.000` | **`11,75`** | `117,46` | `9,70 – 14,10` |
| **A · Saúde Mental** | Montes Claros · `15–17a` Cap. V | `74` | `16.946` | `/10.000` | **`43,67`** | `436,68` | `34,29 – 54,82` |
| **A · Saúde Mental** | Montes Claros · `X60–X84` (`2024`) | `<5` | `97.905` | `/10.000` | `<5` | `<5` | suprimido (`<5`) |
| **B · Escorpionismo** | Minas Gerais · `T63.2` primário | `416` | `4.517.400` | `/100.000` | **`9,21`** | `9,21` | `8,35 – 10,14` |
| **B · Escorpionismo** | Minas Gerais · `1–4a` `T63.2` | `221` | `963.622` | `/100.000` | **`22,93`** | `22,93` | `20,01 – 26,17` |
| **C · COVID-19** | Minas Gerais · `B34.2` união | `150` | `4.517.400` | `/100.000` | **`3,32`** | `3,32` | `2,81 – 3,90` |
| **C · COVID-19** | Minas Gerais · `<1a` `B34.2` | `97` | `223.402` | `/100.000` | **`43,42`** | `43,42` | `35,21 – 52,97` |

> **Nota de escala (não comparabilidade direta):** O Nicho A utiliza escala municipal `/10.000` (Montes Claros), enquanto os Nichos B e C utilizam escala estadual `/100.000` (Minas Gerais). Nunca compare os números brutos entre `/10.000` e `/100.000` sem utilizar a coluna **Equiv. `/100.000`**.

---

## 3. Completude por Ano, Equidade (`RACA_COR` & `SEXO`) e Valor AIH (`2015–2025`, Estudo A)

| Ano | `0–17a` AIHs | Cap. V | `RACA_COR` conhecido | `DIAGSEC1` preenchido | `VAL_TOT` Cap. V (nominal BRL) | `VAL_TOT` Total `0–17a` (nominal BRL) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `2015` | `3.992` | `42` | `76,2%` | `11,0%` | `R$ 16.342,86` | `R$ 5.269.915,36` |
| `2016` | `3.853` | `25` | `72,5%` | `12,0%` | `R$ 13.026,42` | `R$ 5.660.443,48` |
| `2017` | `3.496` | `14` | `75,8%` | `11,7%` | `R$ 9.441,12` | `R$ 5.227.925,19` |
| `2018` | `4.062` | `44` | `80,5%` | `11,1%` | `R$ 4.430,02` | `R$ 4.950.062,03` |
| `2019` | `3.703` | `42` | `82,9%` | `9,9%` | `R$ 2.958,73` | `R$ 4.767.704,91` |
| `2020` | `3.029` | `44` | `80,7%` | `11,5%` | `R$ 2.237,12` | `R$ 5.690.879,97` |
| `2021` | `3.834` | `75` | `81,8%` | `12,7%` | `R$ 6.624,25` | `R$ 6.310.299,54` |
| `2022` | `4.747` | `95` | `89,6%` | `8,5%` | `R$ 7.359,18` | `R$ 7.956.969,95` |
| `2023` | `4.748` | `94` | `98,4%` | `9,2%` | `R$ 6.134,45` | `R$ 7.726.721,74` |
| `2024` | `5.281` | `115` | **`100,0%`** | `8,8%` | `R$ 11.144,82` | `R$ 8.916.092,68` |
| `2025` | `5.389` | `125` | **`100,0%`** | `9,6%` | `R$ 15.995,40` | `R$ 8.805.782,57` |

- **Equidade `RACA_COR` (`2015–2025` · Cap. V, `n = 715`, células `<5` suprimidas + supressão complementar):** `03 Parda = 563` · `99 Ignorado = 75` · `01 Branca = 63` · `02 Preta = supr.` · `04 Amarela = <5` · `05 Indígena = 0` *(supressão complementar aplicada em `02 Preta` para impedir reconstrução residual de `04 Amarela (<5)`)*. *(Melhoria aplicada em `core/bronze.py`: `RACA_COR` agora integra a camada Bronze neutra para futuras ingestões dos Estudos B e C.)*
- **Sexo (`2015–2025`):** Geral `0–17a`: `SEXO=1` (Masc.) `24.681` / `SEXO=3` (Fem.) `21.453` (`46,5%` fem.) · Cap. V: `451` fem. (**`63,1%`**) / `264` masc. · `F32–F33` (`n=282`): `228` fem. (**`80,9%`**) / `54` masc.
- **Residência vs. Ocorrência (`MUNIC_RES = MUNIC_MOV`):** `44.379 / 46.134` (**`96,20%`**) geral · **`>99%`** Cap. V *(célula fora do município `<5` e complementar `supr.` protegidas por LGPD/ECA)*.
- **Valor da AIH (`VAL_TOT` — nominal BRL, não corrigido por inflação e distinto de custo hospitalar real):** Cap. V média **`R$ 133,84`** (sobre `n = 715` AIHs; apenas **`n = 241/715 (33,71%)`** têm `VAL_TOT > 0`, média condicional `R$ 397,07`, mediana `R$ 328,34`, total `R$ 95.694,37`) vs. Geral `0–17a` média **`R$ 1.545,13`** (`total R$ 71.282.797,42`). Essa diferença de `11,5×` reflete tabela de faturamento SUS e `474` AIHs com `VAL_TOT = 0`, **jamais** devendo ser lida como menor custo assistencial real em saúde mental.

---

## 4. Plano de Validação Externa, Módulo Futuro ICSAP/CSAP & Ética

| Nicho | Fonte Externa Apropriada | O que valida | Status |
| :--- | :--- | :--- | :--- |
| **A · Saúde Mental (`314330`)** | **IBGE** (pop. `0–17a`), **SIM** (mortalidade), **RAAS/CAPS** (produção ambulatorial) | Taxas populacionais, óbitos externos e cuidado extra-hospitalar | IBGE Censo 2022 integrado; demais pendentes |
| **B · Escorpionismo (`MG`)** | **SINAN** (notificações de acidentes por animais peçonhentos) e **SIM** | Razão hospitalização / notificação ambulatorial | Planejado |
| **C · COVID-19 (`MG`)** | **SIVEP-Gripe** (SRAG) e **SIM** | Concordância `B34.2` (`SIH/SUS`) vs `U07.1`/`SRAG` | Planejado |
| **Futuro Estudo D (separado)** | **ICSAP / CSAP** (Lista Brasileira de Condições Sensíveis à Atenção Primária, Portaria `221/2008`) | Qualidade/acesso da atenção primária **sem misturar** com os Nichos A/B/C | Especificação conceitual |

### Ética, LGPD, ECA e Base de Dispensa de CEP
Os microdados `RD*.dbc` do DATASUS/SIH-SUS são públicos, secundários e desprovidos de nome, CPF ou chave longitudinal individual (`IDENT='1'`). Seguindo a **Resolução CNS nº 510/2016 (Art. 1º, parágrafo único, II/V)**, pesquisas exclusivamente com dados agregados públicos de acesso aberto podem se enquadrar em dispensa de submissão ao **CEP/CONEP**, **desde que** não haja tentativa de reidentificação. Este observatório reforça essa obrigação por meio da **LGPD (`Lei 13.709/2018`, Art. 14)**, do **ECA (`Lei 8.069/1990`)** e do **ECA Digital (`Lei 15.211/2025`)**, suprimindo células `1–4` (`<5`) e removendo `N_AIH`, `NASC`, `CEP` e `CNES` de todo artefato público.

### Interpretações Proibidas
- Não chamar contagem de AIHs de "crianças únicas", "incidência populacional", "prevalência" ou "taxa de reinternação".
- Não equiparar `X60–X84` automaticamente a tentativa de suicídio.
- Não chamar `VAL_TOT` de custo real do hospital.
- Não interpretar aumento de registros `2017 → 2025` como causalidade isolada (pode refletir leitos, codificação `F012`, demanda pós-pandemia ou preenchimento).
