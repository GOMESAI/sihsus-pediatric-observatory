<div align="center">

[**English (EN)**](./README.md) · [**Português (PT-BR)**](./README.pt-BR.md)

<img src="./assets/brand/triad-seal-in-development.png" width="150" height="150" alt="Selo oficial da Tríade de Juízes (IN DEVELOPMENT): SIH/SUS, AIH diferente de Paciente, Ptah, Ma'at, Thoth" />

# Observatório Pediátrico de Internações SIH/SUS

*Observatório epidemiológico e pipeline de engenharia de dados descritivo, exploratório e com proteção de privacidade — crianças e adolescentes de 0 a 17 anos (`2015–2025`, `132/132` arquivos DATASUS/SIH-SUS).*  
**Autor:** Gabriel Gomes da Silva (`GOMESAI`) · **Versão:** `v5.7.1`

[![Painel ao Vivo](https://img.shields.io/badge/Painel_ao_Vivo-GitHub_Pages-0ea5e9?style=for-the-badge&logo=github)](https://gomesai.github.io/sihsus-pediatric-observatory/)
[![Versão](./assets/brand/badge-version-pt.svg)](#8-arquitetura-reprodutibilidade-e-execução)
[![Licença: Apache-2.0](https://img.shields.io/badge/Licen%C3%A7a-Apache_2.0-2563eb?style=for-the-badge)](./LICENSE)
[![DATASUS](https://img.shields.io/badge/DATASUS-2015--2025_(132%2F132)-16a34a?style=for-the-badge)](#7-revisão-bibliográfica-e-fontes-oficiais-verificadas)
[![Selo](https://img.shields.io/badge/Selo-em_desenvolvimento-d97706?style=for-the-badge)](#9-governança-segurança-autoria-e-histórico)

**Mapa e histórico:** [Mapa de arquitetura — árvore completa bilíngue do projeto (PDF, 33 págs.)](docs/architecture/project-tree-bilingual.pdf) — estrutura num olhar · [Diário de desenvolvimento (Entradas 1–96)](docs/AUTHOR_DEVELOPMENT_DIARY.md) — decisões datadas e histórico de construção.

<br />

<img src="./assets/brand/panel-cover-v2-neon.png" width="100%" alt="Captura real da capa do Observatório com enquadramento centralizado, fundo escuro em camadas e linha neon contínua em 360 graus nos painéis e cards unificados A, B e C" />

<sub>*Captura real do Observatório (`v5.7.1`, `main`): layout unificado com 1 componente por nicho (cards clicáveis no modo Executivo ↔ tabela de auditoria de 5 colunas com links explícitos na 1ª célula no modo Técnico; Menu Personalizado duplicado removido), moldura neon contínua em 360° (CSS puro) e `AIH ≠ paciente único`.*</sub>

</div>

> **Estado do Selo e Congelamento (`em desenvolvimento` / `IN DEVELOPMENT`):** O selo da **Tríade de Juízes** (`Ptah · Ma'at · Thoth`) permanece travado em **`IN DEVELOPMENT`** (`em desenvolvimento`) enquanto a validação externa (iniciada em `23/12/2026`; `N = 11` respostas anonimizadas até `29/12/2026` — `2A: 9 · 2B: 2 · 2C: 0`) segue em progresso. As [Entradas `1–93`](./docs/AUTHOR_DEVELOPMENT_DIARY.md) do diário foram revisadas e aprovadas pelo autor (`1–81` em `27/12/2026`; `82–93` em `29/12/2026`); as Entradas `94–96` estão pendentes de revisão. Ver [`P0_AUDIT_AND_ERRATA_2026_12_23.md`](./P0_AUDIT_AND_ERRATA_2026_12_23.md) e [`docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md`](./docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md). Nada aqui constitui revisão por pares, validação externa concluída ou endosso institucional.

---

## Sumário

- [1. Visão Geral dos Três Nichos (`A · B · C` em Peso Visual Igual)](#1-visão-geral-dos-três-nichos-a--b--c-em-peso-visual-igual)
- [2. Matriz Comparativa de Escopo (`A / B / C`)](#2-matriz-comparativa-de-escopo-a--b--c)
- [3. Objetivos por Nicho](#3-objetivos-por-nicho)
- [4. Métodos, Definições e Privacidade (`<5`)](#4-métodos-definições-e-privacidade-5)
- [5. Resultados por Nicho (Verificação Interna · `em desenvolvimento`)](#5-resultados-por-nicho-verificação-interna--em-desenvolvimento)
- [6. Limitações, Reinternações e Guardrails Científicos](#6-limitações-reinternações-e-guardrails-científicos)
- [7. Revisão Bibliográfica e Fontes Oficiais Verificadas](#7-revisão-bibliográfica-e-fontes-oficiais-verificadas)
- [8. Arquitetura, Reprodutibilidade e Execução](#8-arquitetura-reprodutibilidade-e-execução)
- [9. Governança, Segurança, Autoria e Histórico](#9-governança-segurança-autoria-e-histórico)

---

## 1. Visão Geral dos Três Nichos (`A · B · C` em Peso Visual Igual)

> **Guardrail:** Nunca somar `A + B + C` como "total pediátrico" nem ranquear os nichos entre si — territórios, definições e janelas ativas diferem. Cada contagem é uma **AIH** (autorização de internação hospitalar), **nunca um paciente único**.

| | **🟣 Nicho A · Saúde Mental (`F00–F99`)** | **🟠 Nicho B · Escorpionismo (`T63.2 · X22`)** | **🟢 Nicho C · COVID-19 (`B34.2`)** |
| :--- | :--- | :--- | :--- |
| **Pergunta** | Quantas AIHs de residentes de Montes Claros internados em MG tiveram `F00–F99` principal? | Quantas AIHs com `T63.2` principal ocorreram em hospitais de MG (`X22` secundário)? | Quantas AIHs com `B34.2` (principal ou secundário) ocorreram em hospitais de MG (`2020–2025`)? |
| **Território e Período** | Montes Claros/MG (`MUNIC_RES = 314330`) · `2015–2025` (`132/132m`) · `0–17a` | Minas Gerais (`RDMG*.dbc`) · `2015–2025` (`132/132m`) · `0–17a` | Minas Gerais (`RDMG*.dbc`) · `2020–2025` (`72/72m`; `2015–2019 = 0`) · `0–17a` |
| **Achado Principal** | **`715` AIHs**<br />**`66,39` / 100 mil / ano** · acum. 11a: `730,30` (`IC 95%: 677,74–785,85`) | **`5.515` AIHs (ocorr.)**<br />**`11,04` / 100 mil / ano** · `5.485` res. MG · acum. 11a: `121,42` (`118,23–124,68`) | **`3.992` AIHs (ocorr.)**<br />**`14,64` / 100 mil / ano** · `3.967` res. MG · `3.823` prim. + `169` sec.-apenas |
| **Ressalvas** | `2025-10..12` provisório; `F01.2` em revisão; exclui `X60–X84`, CAPS e rede privada. | `2025-10..12` provisório; exclui res. MG fora do estado e casos leves de PA (`SINAN`). | `2025-10..12` provisório; união ≠ TabNetBD `DIAG_PRINC`; `U07.1/U07.2 = 0`; sem SIM-P. |
| **Estado / Link** | `em desenvolvimento` · [Explorar A](./docs/historical_2015_2025_report.md) | `em desenvolvimento` · [Painel ao Vivo](https://gomesai.github.io/sihsus-pediatric-observatory/#research/niche-scorpionism) | `em desenvolvimento` · [Painel ao Vivo](https://gomesai.github.io/sihsus-pediatric-observatory/#research/niche-covid19) |

<p align="center">
  <img src="./assets/brand/panel-niche-b-v2-neon.png" width="94%" alt="Captura real do Nicho B (Escorpionismo Pediátrico em Minas Gerais) mostrando linha neon contínua âmbar em 360 graus e cabeçalho centralizado" />
  <br />
  <sub>*Captura real do Observatório — Nicho B (`T63.2 · X22`, Minas Gerais): moldura neon âmbar contínua e cabeçalho editorial centralizado.*</sub>
</p>

---

### Origem Histórica e Linha do Tempo de Integração

O **Observatório Pediátrico de Internações SIH/SUS (0–17 anos, 2015–2025)** converte arquivos públicos do Brasil (`DATASUS / SIH-SUS`, `RDMG1501..2512.dbc`) em **um único repositório Bronze Neutro (`DuckDB 1.5.6` + `Pandera 0.37.1`)** que alimenta **três estudos epidemiológicos isolados**, sem misturar denominadores. Trata-se estritamente de uma **infraestrutura analítica e metodológica de dados** — não de sistema de diagnóstico clínico, triagem ou decisão terapêutica.

- **`2026-11-28` → `2026-12-03` → `2026-12-07` (Origem no Nicho A):** Iniciado como rascunho no celular (`28/11/2026`), migrado para desktop (`03/12/2026`) e publicado no GitHub (`07/12/2026`) exclusivamente para o **Nicho A — Saúde Mental (Montes Claros/MG, `MUNIC_RES = 314330`)**.
- **`2026-12-18` (`v5.0.0`, commit `7e1b7ec` — Integração Multinicho):** Adicionada camada **Bronze Neutro (`core/`)**, 7 barreiras preventivas e integrados **Nicho B (`studies/study_b_scorpionism/`)** e **Nicho C (`studies/study_c_covid19/`)**, reaproveitando os mesmos `132` arquivos `RDMG*.dbc`.
- **`2026-12-26` (commit `01faa3e` — Alinhamento Residência × Ocorrência):** Adicionado módulo compartilhado `core/residence.py` em A, B e C após observação pública externa de **Hugo Hoffmann** (`23/12/2026`), separando ocorrência em MG de residentes de MG internados em MG (`MUNIC_RES LIKE '31%'`) para denominadores fixos IBGE 2022.
- **`2026-12-27` (Card Unificado por Nicho — integrado em `main`, `v5.7.1`):** Consolidado o painel de Resumo Executivo/Técnico com o antigo Menu Personalizado de Nichos em **1 único componente por nicho** (`#unifiedNicheSection`, reutilizado também em `overview/executive-summary`): modo Executivo com 3 cards clicáveis e corpo selecionável (1 único `<a>` semântico por nicho, WCAG 2.5.3 Label in Name, guardas AT-safe, hover sólido AA no modo claro); modo Técnico com tabela de auditoria de 5 colunas e links explícitos na 1ª célula (`Abrir auditoria do Nicho A/B/C →`, sem `<tr>` clicável, blocos empilhados em `≤900px`); limpeza de `379` linhas de CSS/handlers duplicados e `12/12` caches locais.
- **`2026-12-27` (Layout Real de Desktop, Chips A/B/C, Vírus Girando no Mobile & Protocolo Permanente de Ma'at):** Corrigido o colapso da sidebar em `961–1024px` e o recorte do badge na topbar (`≤1080px`), entregue layout real assimétrico de desktop (`≥1025px` / `>1440px` com sidebar fixa, prosa à esquerda, rail direito de status e cabeçalhos internos compactos com selo de escopo), substituída a frase corrida por 3 chips `<nav>` clicáveis (`≥44px` em `≤480px`, AA claro/escuro incluindo `:hover`), reconstruído o SVG COVID-19 com rotação GPU ativa no mobile (`IntersectionObserver` + `visibilitychange` + parada em `prefers-reduced-motion`) e instituído o protocolo permanente de 5 portões de Ma'at ([`.agent/rules/maat-permanent-prevention-protocol.md`](.agent/rules/maat-permanent-prevention-protocol.md) e [`docs/MAAT_PERMANENT_PROTOCOL.md`](docs/MAAT_PERMANENT_PROTOCOL.md)).
- **Estado Real Atual (`v5.7.1`):** `132/132` competências mensais MG (`14.430.324` linhas brutas → `1.982.744` linhas estritas `0–17a`), **`246` testes automatizados `pytest`**, **`7/7` release gates CI**, **`251` artefatos SHA-256**, Star Schema SQLite (`SQL == Python`) e Power BI `.pbip`. Validação externa iniciada em `23/12/2026` segue em andamento (`N = 11` respostas anonimizadas até `29/12/2026`: `2A: 9 · 2B: 2 · 2C: 0`).

## 2. Matriz Comparativa de Escopo (`A / B / C`)

<details>
<summary><strong>Matriz Comparativa de Escopo (A / B / C · Denominadores IBGE 2022 e Residência)</strong></summary>

| Dimensão | **Nicho A · Saúde Mental** | **Nicho B · Escorpionismo** | **Nicho C · COVID-19** |
| :--- | :--- | :--- | :--- |
| **População-alvo** | Crianças e adolescentes `0–17a` (`COD_IDADE` + `IDADE`) | Crianças e adolescentes `0–17a` (`COD_IDADE` + `IDADE`) | Crianças e adolescentes `0–17a` (`COD_IDADE` + `IDADE`) |
| **Território e filtro** | Montes Claros/MG (`MUNIC_RES = '314330'`) | Minas Gerais (`RDMG*.dbc`; `MUNIC_RES LIKE '31%'` p/ taxas) | Minas Gerais (`RDMG*.dbc`; `MUNIC_RES LIKE '31%'` p/ taxas) |
| **Período e cobertura** | `2015–2025` (`132/132m`; `2025-10..12` provisório) | `2015–2025` (`132/132m`; `2025-10..12` provisório) | `2020–2025` (`72/72m`; `2015–2019 = 0` controle) |
| **Definição CID-10** | `DIAG_PRINC` `F00–F99`; `X60–X84` em camada isolada | `DIAG_PRINC = T63.2`; `X22` pareado em `DIAGSEC1..9` | União `B34.2` (`DIAG_PRINC ∪ DIAGSEC1..9`); `U07.1/U07.2 = 0` |
| **Unidade contada** | **AIH** (`N_AIH`, nunca paciente único) | **AIH** (`N_AIH`, nunca paciente único) | **AIH** (`N_AIH`, nunca paciente único) |
| **Residência × ocorrência** | `715` res. em MG; `851` `A_OCC` (`MUNIC_MOV = 314330`) | `5.515` ocorr. MG; `5.485` res. MG; `30` outra UF; `0` ign. | `3.992` ocorr. união (`3.823` prim.); `3.967` res. MG; `25` outra UF; `0` ign. |
| **Denom. IBGE 2022 fixo** | `97.905` (`0–17a`, `t/9514`) | `4.517.400` (`0–17a`, `t/9514`) | `4.517.400` (`0–17a`, `t/9514`) |
| **Estado do selo** | `em desenvolvimento` | `em desenvolvimento` | `em desenvolvimento` |

</details>

---

## 3. Objetivos por Nicho

### 3.1. Nicho A — Saúde Mental Infantojuvenil (`Montes Claros/MG`)
Construir ETL `2015–2025` reprodutível, Star Schema SQLite e visão segura das AIHs `F00–F99`; auditar semântica SIGTAP de `F01`; manter `X60–X84` isolado (`X60–X84 ≠ tentativa confirmada de suicídio`).

### 3.2. Nicho B — Escorpionismo Pediátrico (`Minas Gerais`)
Quantificar AIHs hospitalares `T63.2` ocorridas em MG (`2015–2025`, `0–17a`) reaproveitando `RDMG*.dbc`; separar `T63.2+X22`, `T63.2` isolado, `X22` isolado e outros `T63`; alinhar taxas de residentes (`5.485 ÷ 4.517.400`).

### 3.3. Nicho C — COVID-19 Pediátrica (`Minas Gerais`, `2020–2025`)
Acompanhar AIHs `B34.2` (`72/72m`, controle `2015–2019 = 0`, `U07.1/U07.2 = 0`); expor a partição exata `DIAG_PRINC` (`3.823`) vs. secundário-apenas `DIAGSEC1..9` (`169`) para conciliação com o TabNetBD; alinhar taxas de residentes (`3.967 ÷ 4.517.400`).

---

## 4. Métodos, Definições e Privacidade (`<5`)

- **Bronze Neutro Compartilhado:** `data/raw/sihsus/RDMG1501..2512.dbc` (`14.430.324` linhas brutas; manifesto SHA-256 em `manifests/datasus_132_dbc_hashes.json`), normalizado via `core/bronze.py`, `core/contracts.py` (`PEDIATRIC_ENVELOPE_0_17`) e `DuckDB 1.5.6 + Pandera 0.37.1` (`1.982.744` linhas estritas `0–17a`; `COD_IDADE` `2`=dias, `3`=meses, `4`=anos, `5`=100+ excluído).
- **Residência × Ocorrência (`core/residence.py`):** `100,00%` de completude em `MUNIC_RES` no Bronze MG (`0` desconhecidos em `1.982.744` linhas pré-dedup / `1.982.381` `N_AIH` únicos ocorr. MG; mascarado como `<5` junto a células suprimidas em `A_OCC` do Estudo A). **`MUNIC_RES ≠ MUNIC_MOV`** — taxas populacionais usam exclusivamente numeradores de residentes internados em MG sobre o Censo IBGE 2022 fixo (`t/9514`).
- **Taxas e Incerteza:** Taxas por `100.000` (com referência `/10.000` municipal para MOC) usam `IC 95%` de Poisson exato de Garwood sob premissa de eventos independentes (ressalva: AIHs repetidas podem estreitar os intervalos).
- **Privacidade e Anti-Diferenciação (`<5`):** **`lt5_includes_zero = true`** — `<5` indica contagens inteiras **`0–4` (zero incluído)** sempre que houver qualquer célula suprimida no recorte; `supr.` indica supressão complementar garantindo o intervalo viável completo `[0, 4]` sob `M1` (`supr. ≥ 0`) e `M2` (`supr. ≥ 5`) em tabelas, gráficos, tooltips, percentuais, taxas e exportações (`LGPD Art. 14` / `ECA`). O valor `0` isolado aparece apenas em limites estruturais pré-pandêmicos (`2015–2019` em C), métricas técnicas de QA ou recortes sem nenhum vizinho suprimido.

---

## 5. Resultados por Nicho (Verificação Interna · `em desenvolvimento`)

> **Importante:** As contagens representam **autorizações de internação hospitalar (`AIH ≠ paciente único`)** — nunca incidência na comunidade, prevalência ou causalidade. Competências `2025-10..2025-12` são provisórias.

<details open>
<summary><strong>🟣 5.1. Nicho A — Saúde Mental (<code>F00–F99</code>, Montes Claros/MG)</strong></summary>

- **Série `2015–2025` (`132/132m`):** `14.430.324` brutas MG → `298.329` MOC → **`46.134`** AIHs aceitas `0–17a` (`0` duplicatas entre meses) → **`715`** Cap. V principal (`709` plausíveis após sinalizar `6` anomalias `<5` anos). **Taxa (IBGE `97.905`):** média `66,39/100 mil/ano`; acum. 11a `730,30/100 mil` (`IC 95%: 677,74–785,85`).
- **Anual:** `2015: 42` · `2016: 25` · `2017: 14` · `2018: 44` · `2019: 42` · `2020: 44` · `2021: 75` · `2022: 95` · `2023: 94` · `2024: 115` · **`2025: 125`**. Episódios depressivos (`F32–F33`): `282` (`supr.` plausível); sexo feminino `63,1%` (`80,9%` em `F32–F33`); urgência `93,8%`; retenção local suprimida (agregada); óbitos hospitalares `0`; `X60–X84: 28` (`11` plausíveis, camada isolada); `F012: 17` registros em auditoria forense.
- **Coorte 2024:** `5.281` AIHs aceitas `0–17a` → `115` Cap. V (`15–17a: 74`, `64,3%`; categoria líder `F32` suprimida protegendo quebras `<5`; `F329: 20`).
- **Piloto (`RDMG2401.dbc`):** `122.143` brutas → `2.803` MOC → `407` `0–17a` (`Cap. V = 10`, `X60–X84 = <5`, permanência média `4,20d`).
- **Relatórios:** [`docs/historical_2015_2025_report.md`](./docs/historical_2015_2025_report.md) · [`docs/annual_2024_report.md`](./docs/annual_2024_report.md) · [`docs/CID10_SEMANTIC_AND_F01_REPORT.md`](./docs/CID10_SEMANTIC_AND_F01_REPORT.md).

</details>

### 5.2. Nicho B — Escorpionismo (`T63.2 · X22`, Minas Gerais)

<details open>
<summary><strong>🟠 Resultados Detalhados — Nicho B</strong></summary>

- **Série `2015–2025` (`132/132m`):** **`5.515`** AIHs `DIAG_PRINC = T63.2` ocorridas em MG (`416` em `2024`; pico `2020: 647`; `2025: 581`). Residência: **`5.485` residentes de MG**, `30` outra UF, `0` ignorado.
- **Taxa (IBGE `4.517.400`):** média `11,04/100 mil/ano`; acum. 11a `121,42/100 mil` (`IC 95%: 118,23–124,68`).
- **Perfil e Sensibilidade:** `3.209` `T63.2+X22`; `2.306` `T63.2` sem `X22`; `256` `X22` sem `T63.2`; `3.004` outros `T63` principal. Idade `<=7a`: `4.074` (`73,87%`); `<=10a`: `4.869` (`88,29%`); `ago–dez`: `2.680` (`48,59%`). UTI: `405`; óbitos: `70`; mediana perm.: `2,0d` (`IIQ 1–2`); `VAL_TOT` nominal: `R$ 2.171.497,18` (não é prova orçamentária).

</details>

### 5.3. Nicho C — COVID-19 (`B34.2`, Minas Gerais, `2020–2025`)

<details open>
<summary><strong>🟢 Resultados Detalhados — Nicho C</strong></summary>

- **Série Ativa `2020–2025` (`72/72m`; `2015–2019 = 0`):** **`3.992`** AIHs deduplicadas `B34.2` ocorridas em MG (`2020: 537`, `2021: 1.738`, `2022: 1.295`, `2023: 177`, `2024: 150`, `2025: 95`). Residência: **`3.967` residentes de MG** na união (`3.798` primário), `25` outra UF, `0` ignorado.
- **Taxa (IBGE `4.517.400`):** média `14,64/100 mil/ano`; acum. 6a `87,82/100 mil` (`IC 95%: 85,10–90,59`).
- **Conciliação TabNetBD (Entrada `71` do Diário):** TabNetBD (`DIAG_PRINC` apenas) bateu com **`3.823`** AIHs primárias (`521, 1.707, 1.234, 154, 123, 84` — **11/11 anos dentro de `[0–14, 0–19]`**). A divergência acima dos tetos `2023–2025` (`155 / 125 / 86`) decorre **exclusivamente da posição diagnóstica**: nossa união inclui **`169` AIHs secundário-apenas `DIAGSEC1..9`** (`+16, +31, +61, +23, +27, +11`). `U07.1 / U07.2 = 0`.
- **Perfil:** Menores de `1` ano: `1.479` (`37,05%`); UTI: `527`; óbitos: `97`; mediana perm.: `4,0d` (`IIQ 2–6`); `VAL_TOT` nominal: `R$ 9.903.941,97` (não é prova orçamentária).

</details>

---

## 6. Limitações, Reinternações e Guardrails Científicos

- **AIH ≠ paciente único:** microdados públicos `RD` não têm identificador longitudinal persistente; AIHs de continuidade (`IDENT`/`SEQ_AIH5`) podem ocorrer. Taxas individuais de reinternação não são calculadas ([`docs/READMISSION_METHODOLOGICAL_BOUNDARY.md`](./docs/READMISSION_METHODOLOGICAL_BOUNDARY.md)).
- **Sem incidência, prevalência, risco ou causalidade:** apenas produção hospitalar do SUS; **`X60–X84 ≠ tentativa confirmada de suicídio`**; **`B34.2`** não equivale a confirmação laboratorial de COVID-19 (`SIVEP-Gripe`).
- **Fronteira residência × ocorrência:** residentes mineiros internados em outros estados não constam em `RDMG*.dbc` e não são estimados.
- **Raça/cor (`RACA_COR`):** `RACACOR.CNV` oficial arquivado (`SHA-256: 9a9a88bea4575d91f1f5a81ad8b3423e235f4ce21d3e3541825a529b131e63f7`); troca `03`/`04` corrigida. Completude: `A = 89,51%`, `B = 81,58%`, `C = 81,94%`. Nenhum denominador IBGE por raça/cor é aplicado.
- **Defasagem 2025, privacidade e custo:** `2025-10..12` provisório; `<5` protege **`0–4`** (`lt5_includes_zero = true`, zero incluído junto a vizinho suprimido; intervalo completo `[0, 4]`); `VAL_TOT` é valor nominal faturado (`33,71%` preenchido em A). Ver [Escopo de Exposição Histórica](./docs/HISTORICAL_EXPOSURE_SCOPE.md).
- **Terminologia ECA (`Lei 8.069/1990`):** o recorte `0–17` é chamado estritamente de **`crianças e adolescentes de 0 a 17 anos`** (`infantojuvenil`).

---

## 7. Revisão Bibliográfica e Fontes Oficiais Verificadas

*Apenas fontes verificadas em arquivos do repositório ou portais SciELO/oficiais são listadas.*

- **Fontes Oficiais e Marco Legal:** DATASUS `IT_SIHSUS_1603.pdf` & `TAB_SIH.zip` (`RACACOR.CNV`, [`docs/dictionaries/`](./docs/dictionaries/)); IBGE Censo Demográfico 2022 (`t/9514`, `t/6579`); Lei nº `8.069/1990` (ECA); Lei nº `13.709/2018` (LGPD, Art. 14).
- **Nicho A:** Rodrigues LS et al. *Cadernos Saúde Coletiva*, 2023; 31(1). DOI: `10.1590/1414-462X202331010324`.
- **Nicho B:** Guerra CMN, Carvalho LFA. *Jornal de Pediatria*, 2008 (`scielo.br/j/jped/a/FcJk6S4Z3DyhxGKdxDWPgkC/`); Horta FMB, Caldeira AP, Sares JAS. *Rev. Soc. Bras. Med. Trop.*, 2007 (`scielo.br/j/rsbmt/a/Q3klMJ9IC1OmhHgGTURaYIGA2/`); MS *Manual de Controle de Escorpiões* (2009) e *Guia de Vigilância em Saúde*, 6ª ed. (2023/2024).
- **Nicho C:** Hillesheim D et al. *Epidemiologia e Serviços de Saúde*, 2020; 29(5):e2020644. DOI: `10.1590/S1679-49742020000500021`.
- **Omitidos por verificação pendente:** URL exata da Nota Técnica MS sobre `B34.2`/`U07.1`/`U10.9` no SIH/SUS e metadados completos do artigo BH 2012 (*CSP*).

---

## 8. Arquitetura, Reprodutibilidade e Execução

<details>
<summary><strong>Diagrama do Pipeline, Dicionário e Comandos PowerShell (clique para expandir)</strong></summary>

```text
[1] DATASUS / SIH-SUS (RDMG1501..2512.dbc · 132/132 meses · SHA-256 verificado)
      ↓
[2] Extraction Harness (acquisition/: Modo 1 manual · Modo 2 piloto/anual · Modo 3 CLI)
      ↓
[3] Bronze Neutro (core/: DuckDB 1.5.6 + Pandera 0.37.1 · envelope 0–17a · core/residence.py)
      ↓
[4] Estudos Isolados (studies/: A Saúde Mental · B Escorpionismo · C COVID-19) + Star Schema SQLite (sql/)
      ↓
[5] BI, QA & Observatório Estático (bi/ .pbip · tests/ 246 pytest · 7/7 gates · index.html EN/PT-BR)
```

- **Dicionário (`10 Core + 3 Estruturais`, [`docs/data_dictionary.md`](./docs/data_dictionary.md)):** `MUNIC_RES`, `MUNIC_MOV`, `DIAG_PRINC`, `SEXO`, `IDADE`, `DT_INTER`, `DT_SAIDA`, `DIAS_PERM`, `VAL_TOT`, `IDENT`, `COD_IDADE`, `DIAGSEC1..9`, `SEQ_AIH5`.
- **Artefatos:** [`docs/METHODOLOGY.md`](./docs/METHODOLOGY.md) · [`docs/PROVENANCE_MATRIX_ABC.md`](./docs/PROVENANCE_MATRIX_ABC.md) · [`manifests/datasus_132_dbc_hashes.json`](./manifests/datasus_132_dbc_hashes.json) · [`PROJECT_INTEGRITY_MANIFEST.json`](./PROJECT_INTEGRITY_MANIFEST.json) · [`requirements.lock`](./requirements.lock) · [`scripts/verify_release_gates.py`](./scripts/verify_release_gates.py).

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

## 9. Governança, Segurança, Autoria e Histórico

- **Tríade de Juízes:** **Ptah** (Executor) · **Ma'at** (Auditora com veto) · **Thoth** (Assinatura, Expansão e Evidência Pública).
- **Linhagem Oficial do Selo (`em desenvolvimento`):**
  - **Selo Ativo Derivado `IN DEVELOPMENT` (Opção A):** [`assets/brand/triad-seal-in-development.png`](./assets/brand/triad-seal-in-development.png) (`512×512`, `433.562` B, SHA-256 `50413a8ec61bcbcde4927cdf381467bfd8fbf0531d5ae59e256699fd0132bf18`).
  - **Referência Mestre Oficial:** [`assets/brand/triad-seal-official-reference.jpg`](./assets/brand/triad-seal-official-reference.jpg) (`331.425` B, SHA-256 `197943ccc3336e94bc7e04e11c6d572a2209d9899c013bb58ba8daad41b30d7d`, [`docs/TRIAD_SEAL_REFERENCE_SPEC.md`](./docs/TRIAD_SEAL_REFERENCE_SPEC.md)).
  - **Referência Legada (proveniência):** `media_1797967364202_2fc2e0ad.jpg` (`209.329` B, SHA-256 `9d2cb11f6cda5e46a035962849485fcf7da0e6036fccdb71ba93dc6a6c43890c`).
- **Revistas-Alvo como Régua de Rigor** *(parâmetro de qualidade, não promessa de publicação):* *Epidemiologia e Serviços de Saúde*; *Cadernos de Saúde Pública*; *Revista de Saúde Pública*; *Jornal de Pediatria*; *Revista Brasileira de Epidemiologia*; *BMC Public Health*; *PLOS ONE*; *BMJ Open*; *The Lancet Child & Adolescent Health*; *Pediatrics*.
- **Licença, Segurança e Autoria:** **Apache-2.0** ([`LICENSE`](./LICENSE)) · [`SECURITY.md`](./SECURITY.md) · [`AUTHORS.md`](./AUTHORS.md) · [`COPYRIGHT.md`](./COPYRIGHT.md) · [`PROJECT_ORIGIN.md`](./PROJECT_ORIGIN.md) · [`INTELLECTUAL_PROPERTY.md`](./INTELLECTUAL_PROPERTY.md) · [`CREATOR_GLOSSARY.md`](./CREATOR_GLOSSARY.md).
- **Diário em 1ª Pessoa e Histórico:** [`docs/AUTHOR_DEVELOPMENT_DIARY.md`](./docs/AUTHOR_DEVELOPMENT_DIARY.md) (Entradas `1–93` revisadas e aprovadas pelo autor: `1–81` em `27/12/2026`, `82–93` em `29/12/2026`; Entradas `94–96` pendentes · [PDF PT](./docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf) · [PDF EN](./docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf)) · [`docs/BUILD_JOURNAL.md`](./docs/BUILD_JOURNAL.md) · [`docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md`](./docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md) · [`docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md`](./docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md) · [`docs/AI_DISCLOSURE_AND_PROVENANCE.md`](./docs/AI_DISCLOSURE_AND_PROVENANCE.md).
  - **Mapa de arquitetura (complementar ao diário):** O [PDF bilíngue da árvore do projeto](docs/architecture/project-tree-bilingual.pdf) é um retrato datado derivado do código e deste diário (retrato: `v5.7.1`, `main` `6f605af`, 29/12/2026) — estrutura, caminhos e marcos num olhar. O diário continua sendo a fonte viva das decisões datadas. O mapa é regenerado quando houver mudança relevante de estrutura, versão ou estado de validação.
