# Parte 5 — Incrementos Científicos, Viabilidade Real & Bloqueios Comprovados

**Status:** **PROTOTIPADO & ESPECIFICADO LOCALMENTE — Nenhuma base validada dos Estudos A/B/C foi alterada e nenhum lote completo B/C (`132` meses) foi disparado sem autorização explícita.**

---

## 1. Nichos B e C para `132` meses (`2015–2025`): Viabilidade Comprovada & Custo Real

Auditoria direta do disco local realizada em `2026-12-20`:
- **`data/raw/sihsus/`:** **`132/132` arquivos `RDMG1501.dbc .. RDMG2512.dbc`** já estão presentes localmente (**`1.070,0 MB`** ≈ `1,07 GB`). **Zero downloads adicionais necessários!**
- **`data/bronze/`:** atualmente contém apenas **`RDMG2401_bronze.parquet` (`5,57 MB`)** e **`RDMG_2024_2024_pediatric_bronze.parquet` (`4,57 MB`)**.
- **Custo estimado para ingestão Bronze `2015–2025` (extrapolação linear de `2024`):** `~4,57 MB × 11 ≈ ~50 MB` em Parquet + processamento local de CPU (zero rede externa, zero impacto em `data/validated/`).
- **Por que permanece pendente:** o autor pediu explicitamente para revisar tudo antes de dar o *start* na extração completa B/C.
- **Comando seguro (executar somente após autorização explícita):**
  ```powershell
  python -m acquisition.cli bronze-ingest --scope historical --uf MG
  ```

---

## 2. Denominadores Anuais Intercensais & Padronização Etária (`src/scientific_increments.py`)

Implementado em módulo **isolado e sem dependências extras** ([src/scientific_increments.py](../src/scientific_increments.py)):
1. **Denominadores exploratórios `2015–2025` (`build_exploratory_annual_pediatric_denominators`):** escala as estimativas globais da **Tabela IBGE `6579`** pela proporção pediátrica (`0–17a`) do **Censo 2022 (`t/9514`)**.
   - **Ruptura metodológica documentada:** `2022` é contagem exata censitária; demais anos são aproximações exploratórias (assumem proporção `0–17a` constante de `2022`) e **`2023` está ausente na Tabela `6579` (`None`)**. A série antiga com Censo 2022 fixo permanece intacta para comparabilidade.
2. **Padronização direta por idade (`direct_age_standardize`):** compara taxas `0–17a` de Montes Claros usando os pesos etários padrão de **Minas Gerais (Censo 2022)**, reportando taxa bruta + taxa padronizada + IC 95% (Wald Poisson). Pequenas células `<5` permanecem sujeitas à supressão pública.

---

## 3. Protocolo de Validação Externa (`TABNET`, `SINAN`, `SIVEP-Gripe`, `SIM`)

> **Bloqueio comprovado (sem internet no ambiente de auditoria):** A consulta externa automatizada ao `TABNET`, `SINAN`, `SIVEP-Gripe` e `SIM` não pode ser executada em ambiente offline/sandbox e **nenhum número externo foi estimado ou inventado**.

| Nicho | Fonte Externa | Regra de Comparação (quando exportado manualmente) | Limitação Intrínseca |
| :--- | :--- | :--- | :--- |
| **A · Saúde Mental** | `TABNET/SIH-SUS` (Morbidade Hospitalar por residência `314330`, `0–17a`, Cap. V) + `SIM` | Conferir divergência `%` AIH a AIH ano a ano (`2015–2025`) | `TABNET` pode ter recorte/atualização mensal distinta dos `.dbc` congelados |
| **B · Escorpionismo** | `SINAN` (acidentes por animais peçonhentos, escorpião, MG `0–17a`) | Calcular razão `AIH SIH/SUS / notificação SINAN` (gravidade/hospitalização) | `SINAN` captura casos ambulatoriais leves não internados |
| **C · COVID-19** | `SIVEP-Gripe` (SRAG confirmado COVID-19, MG `0–17a`) + `SIM` | Comparar `B34.2` (`SIH/SUS`) vs. `U07.1`/`SRAG` (`SIVEP-Gripe`) | Codificação hospitalar tardia/heterogênea (`0` `U07.1/U07.2` no SIH `2024`) |

---

## 4. Especificação do Módulo Futuro Separado `ICSAP / CSAP` (`study_d_icsap`)

- **Base oficial:** *Lista Brasileira de Internações por Condições Sensíveis à Atenção Primária* (**Portaria MS nº 221/2008** — 19 grupos diagnósticos CID-10).
- **Regra arquitetural inegociável:** **NÃO** misturar `ICSAP/CSAP` aos Estudos `A` (Saúde Mental), `B` (Escorpionismo) ou `C` (COVID-19). O futuro protocolo `studies/study_d_icsap/protocol.py` consumirá exclusivamente a mesma camada **Bronze neutra (`core/bronze.py`, `0–17a`)**, com **denominador próprio**, portão `Menu Especial` independente e testes isolados em `tests/test_study_d_icsap.py`.
- **Aplicação em gestão:** Identificar internações pediátricas potencialmente evitáveis (ex.: gastroenterites, asma, infecções respiratórias baixas) como indicador descritivo de acesso à atenção primária — nunca como causalidade direta.

---

## 5. Revisão de Tendência & Sazonalidade Não Causal (Dados Reais `2015–2025`, Estudo A)

Cálculo determinístico executado via [src/scientific_increments.py](../src/scientific_increments.py) sobre a série validada de AIHs principais Cap. V (`[42, 25, 14, 44, 42, 44, 75, 95, 94, 115, 125]`) e distribuição trimestral `Q1–Q4` (`[135, 177, 181, 222]`):

| Análise | Estatística Determinística | Leitura Não Causal Permitida |
| :--- | :--- | :--- |
| **Tendência anual `2015–2025` (Mann-Kendall + Theil-Sen)** | `n = 11`, **`S = 43`**, **`Z = 3,290`**, **`p = 0,001003`**, inclinação Theil-Sen = **`+11,111` AIHs/ano** | Há sinal monotônico crescente nas **contagens de AIHs faturadas** (`2015–2025`), mas **não estabelece causalidade isolada** (pode refletir oferta de leitos, mudança de codificação como `F012`, preenchimento pós-pandemia ou demanda real). |
| **Sazonalidade trimestral `Q1–Q4` (Qui-quadrado, `df = 3`)** | Total `715`, esperado `178,75/trim.`, **`χ² = 21,218`**, **`p = 0,000095`** | Volume trimestral de faturamento difere de distribuição uniforme (maior no `Q4 = 222`, menor no `Q1 = 135`); **não implica causalidade climática ou escolar**. |

---

## 6. Correção Adicional de Privacidade (`RACA_COR`, Parte 4 → Parte 5)
Aplicada supressão complementar em **`02 Preta` (`supr.`)** em [SCIENTIFIC_REVALIDATION_P1.md](./SCIENTIFIC_REVALIDATION_P1.md), impedindo dedução residual de `04 Amarela (<5)`. *(Equação residual e valor bruto removidos na revisão P0 de privacidade — ver Entrada `37` do diário.)*
