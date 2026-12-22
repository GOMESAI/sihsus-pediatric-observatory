# Build Journal — How I Built SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)

**Author:** Gabriel Gomes da Silva (`GOMESAI`)  
**Timeline:** `2026-11-28` (Smartphone Draft) → `2026-12-03` (Desktop Migration) → `2026-12-07` to `2026-12-21` (`v1.0` → `v5.7.0`, `40` Diary Entries in [AUTHOR_DEVELOPMENT_DIARY.md](./AUTHOR_DEVELOPMENT_DIARY.md))  
**Background:** Public Healthcare Nursing Technician (8+ yrs, HUCF/SUS) · Systems Analysis & Development (ADS) Student (`Unigranrio | Afya`) · AI Evaluator (`Outlier AI` & `OneForma`) · `Itaú + DIO — Java com IA` Bootcamp (`22%`)  
**Languages:** Portuguese (Native) · English (`Elementary A2` — remote course in progress)

---

> **English Note for International Engineering Teams & Recruiters:**  
> I am an entry-level Systems Analysis & Development student transitioning from 8+ years of frontline Brazilian public healthcare into Data Engineering, Python/AI automation, and software development for **international and Brazilian technology companies (including global teams with operations in Brazil)**. Below is the transparent, factual account—in first person—of how I designed, directed via prompt engineering, audited, and validated this system from a smartphone spreadsheet to a `132`-month DATASUS pipeline, SQLite Star Schema, and Power BI semantic package.

---

> **Additive Errata (`2026-12-19`):** Historical mentions of `Outlier AI` below document the project's state when originally written (`2026-11` to `2026-12-18`) and are preserved for provenance integrity. `Outlier AI` is permanently deactivated and has been removed from active UI bios and metadata (`v5.3.0`).

## 1. Where This Project Came From (And Why I Chose Real Public Health Data)

On **`2026-11-28`**, while starting my **Systems Analysis & Development (ADS)** studies alongside the **Itaú + DIO — Java com Inteligência Artificial** bootcamp (`22%` / `6/27` activities completed today; Module 1 *Potencializando Sua Jornada com Inteligência Artificial e Agentes — 8h* certified), I sketched the initial study plan and spreadsheet idea on my smartphone. On **`2026-12-03`**, I moved the planning to my desktop computer, and on **`2026-12-07`** I published the first repository commits (`d41e92a`, `f8a9d7d`).

Instead of building a generic toy CRUD app, I chose to solve a real problem I knew from **8+ years inside Brazil’s public hospital system (SUS / HUCF)** and from my **Fiocruz Mental Health update course**:

> **How can we transform raw, compressed government hospital microdata (`DATASUS SIH/SUS RD*.dbc`) into organized, reproducible, territorially accurate (`Montes Claros/MG, MUNIC_RES = 314330`), pediatric (`0–17` years) mental-health evidence—without leaking patient data or confusing billing authorizations (`AIHs`) with unique patients?**

Simultaneously, choosing the DIO hands-on Python lab — ***"Criando um Agente para Automatizar um Fluxo de Trabalho com Python"*** (which I am actively building locally in `agente-trello-dio/agenttaskmanager/agent.py` with `Google ADK` and `TrelloClient`, having implemented board connection, task creation, and task listing tools while finishing card status movement) — taught me how an AI agent orchestrates structured tools rather than merely answering chat questions. That mindset shaped the entire **Extraction Harness** in this repository.

---

## 2. How I Worked: Human-in-the-Loop Engineering + Prompt Engineering

Because I am a freshman developer (`Dec 2026–Jul 2029` ADS cohort), I want to be **100% transparent** with recruiters, engineering leads, and academic reviewers: I did not write 15,000+ lines of Python, SQL, CSS, and JavaScript unassisted from memory. Instead, I applied my real-world experience as an **AI Model Evaluator (`Outlier AI` & `OneForma Project Echo`)** to operate an **AI Coding Agent inside an engineering Harness**, strictly separating **human domain ownership** from **AI mechanical assistance**:

| Layer | My Direct Contribution (Gabriel Gomes da Silva) | Mechanical AI Assistance (Under Supervision) | Deterministic Machine Verification |
| :--- | :--- | :--- | :--- |
| **Problem & Domain Scope** | Defined research question (`0–17` yrs, `Montes Claros/MG`), `ICD-10` groups, `X60–X84 ≠ suicide attempts`, and `AIH ≠ unique patient` rules. | Drafted schema/rules documentation structured around those specifications. | `config/project_config.yaml` + rule assertions in `tests/`. |
| **Prompt Engineering & Architecture** | Directed incremental multi-phase engineering prompts, rejected spreadsheet-only shortcuts in `v1.5`, demanded local automation Harness, SQL Star Schema, Power BI layer, `0–17y` universal lock, and Menu Especial multi-niche UX refinements from real mobile testing. | Generated modular Python (`src/`, `acquisition/`, `core/`, `studies/`), SQL DDL/views (`sql/`), DAX/M (`bi/`), and Observatory Workspace UI (`assets/`, `index.html`). | `pytest -q` (`130` automated checks passing cleanly). | |
| **Human Data & Clinical Audit** | Manually reviewed extracted pilot outputs, cross-checked official `IT_SIHSUS_1603.pdf` `IDENT` rules, spotted the broken dashboard shortcut, and **detected an anomalous `<1 year` depressive-episode AIH** *(specific subcode masked under LGPD/ECA)* plus secondary self-harm gap. | Built non-destructive plausibility rules (`AGE_CLINICAL_ANOMALY` / `AGE_REVIEW_REQUIRED`), `DIAGSEC1..9` scorecard, and interactive filter explorer. | `src/sql_warehouse.py` **`SQL == Python` (`10/10` checks)** across `46,134` rows. |
| **Security, Git & Governance** | Set copy-lock/LGPD requirements, approved controlled Mode 1/2/3 boundaries, configured branch rulesets, resolved Git conflicts/pushes in PowerShell, verified live pages. | Built `security_guard.py`, `PROJECT_INTEGRITY_MANIFEST.json`, Apache-2.0 files, and zero-PII pseudonymization (`aih_hash_id`). | `security-audit`: `0` Critical/High/Medium + **Edge CDP QA** (`0` console errors, `0px` overflow). |

---

## 3. Ten Major Turning Points (Anchored in Auditable Git History)

1. **`2026-11-28 → 2026-12-07` (`d41e92a`..`94eea59`) — From Smartphone Plan to Study Workspace:** Moved the 4-week study roadmap (`29` milestones) from smartphone spreadsheets to Git/GitHub Pages with a bilingual (`EN`/`PT-BR`) panel.
2. **`2026-12-08 → 2026-12-09` (`879e26c`..`1f0c6b2`) — Replacing Excel with Python + Building the Extraction Harness:** Decided to replace manual spreadsheets with an automated **Extraction Harness (`acquisition/`)**, executing the first controlled single-month pilot (`RDMG2401.dbc`: `122,143` → `407` `0–17` AIHs) with SHA-256 duplicate prevention and human homologation.
3. **`2026-12-10` (`5f339e6`..`70075a5`) — Mathematical Reconciliation, `IT_SIHSUS_1603.pdf` & Mobile/PDF QA:** Fixed stage-by-stage reconciliation (`122,143 − 119,340 = 2,803`; `2,803 − 2,396 = 407`), verified official `IDENT` / `SEQ_AIH5` rules against DATASUS `IT_SIHSUS_1603.pdf`, and fixed mobile table overflow and A4 PDF export.
4. **`2026-12-12` (`fd7eb03`..`56af5b7`) — Epidemiological Expansion & 2024 12-Month Cohort:** Scaled from 1 month (`407` AIHs) to 12 months (`RDMG2401..RDMG2412`: `1,558,079` raw → `5,281` accepted `0–17` AIHs, `115` Cap. V) with Apache-2.0 governance, security scanner, and automated `annual_analytics.py`.
5. **`2026-12-13` (`3bcff25`, `d432940`) — Observatory Workspace (`v3.0.0`, originally styled "Quantum Research Workspace"):** Replaced sequential tab navigation with a GitHub-Settings-style 5-folder hierarchical directory, executive/technical entry journeys, global `Ctrl+K` search, and 6+ interactive charts.
6. **`2026-12-13` (`1aa50c4`) — My Clinical Audit Catch (`v3.1.0`):** While testing the live dashboard myself, I found a broken shortcut (`Open Epidemiological Analytics`) AND caught an implausible **`<1 year` infant depressive-episode AIH** *(specific subcode/month omitted under LGPD/ECA)* plus gaps in secondary self-harm tracking. That triggered non-destructive plausibility sensitivity (`115` raw vs `supr.` plausible in 2024), `Y10–Y34` / `T36–T50` surveillance, and sanitized drill-down evidence cards.
7. **`2026-12-13` (`9786cc7` → `v4.0.1`) — English Repo Standardization, SQLite Star Schema, Power BI & Full `2015–2025` Series:** Standardized all repository files/SQL identifiers to English (keeping the dashboard strictly bilingual `EN`/`PT-BR`), built `src/sql_warehouse.py` (**`10/10` `SQL == Python` reconciled**, LGPD zero-PII, `14` Parquet/CSV exports), added the `bi/` Power BI semantic package (DAX, Power Query M, theme), added 6-dimension factorial profiling (`SEXO`, `CAR_INT`, `MUNIC_MOV`, `ESPEC`, `CNES`, `MORTE`, `LOS` buckets, `Q1–Q4`), and executed controlled Mode 3 across all **`132/132` months (`2015–2025`: `14,430,324` → `46,134` accepted `0–17` AIHs → `715` Cap. V)** *(reconciled in Parte 2 after fixing newest-first selection on `2024-01`)*.
8. **`2026-12-14` (`cd2fa3f` → `v4.1.0`) — Semantic ICD-10 (`F012` Forensic Audit), Child Privacy Shield (`<5`), 9-Stage Harness Sandbox & Continuous Diary Sync:** Expanded Chapter V into all 11 official blocks (`src/cid10_semantic.py`), solved the `F01` (`n=17`, `2024: n=9`) pattern (`100%` `F012` at `14–17y` inside `1` establishment under suicide-risk/crisis SIGTAP codes `0303170131`/`0303170140`), enforced **Two-Environment Child Privacy Isolation** (`src/privacy_filter.py`: `<5` suppression + zero public `nascYm`/`CNES`/row arrays), added the 6Q Executive Summary & 9-Stage Synthetic Harness Sandbox, built `manifests/auditable_files_inventory.json`, and established the permanent [AUTHOR_DEVELOPMENT_DIARY.md](./AUTHOR_DEVELOPMENT_DIARY.md) + [DIARY_SYNC_PROTOCOL.md](./DIARY_SYNC_PROTOCOL.md) post-verification synchronization loop.
9. **`2026-12-18` (`c932bc8`, `ce5865b` → `v5.0.0–v5.1.0`) — 7 Preventive Barriers, Shared 2015–2025 Bronze, Menu Especial (`0–17y`), PBIP & Observatory Niche Hub:** Shipped the 7 deterministic barriers (`PEDIATRIC_ENVELOPE_0_17`, `SQL_CARDINALITY_GATE`, `UTF8_IO_BARRIER`, `PRIVACY_SHIELD_BARRIER`, `MENU_ESPECIAL_GATE_BARRIER`, `DOC_TRUTH_BARRIER`, `ADAPTER_&_CODE_PROBE_BARRIER`), built `core/` (Neutral Bronze, `DuckDB 1.5.6`, `Pandera 0.37.1`) reusing the single `132`-DBC repository across **3 isolated `0–17y` studies** (`A` Mental Health `314330`; `B` Scorpionism `T63.2 + X22`; `C` COVID-19 `B34.2`), completed `bi/sihsus_analytics.pbip` (`8` M partitions, `26` DAX, `20` visuals), added gzip local preview server, and launched the luminous observatory Cover with CSP-safe international SVG symbols and symmetric 6-section niche pages (`PR #6` & `PR #7` merged into `main`).
10. **`2026-12-18` (`v5.2.0`) — Mobile UX Review, Lens Portal Above Niches, Clean Executive Prose & Per-Niche Sandbox:** From my real smartphone review of `v5.1.0`, placed the **Executive / Technical** lens switcher right above the 3 Niche Cards on the Cover, added a persistent lens badge & toggle inside each niche page with upfront `.ws-method-highlight` callouts, removed raw file paths/CLI blocks from Executive Mode, fixed *"Abrir Sandbox Menu Especial"* so Scorpionism and COVID-19 open their own interactive 5-stage Harness (hiding legacy Mental Health charts and preserving the active lens via `preserveLens: true`), added `?v=5.2.0` mobile cache-busting, and synced `README.md`, `BUILD_JOURNAL.md`, `AUTHOR_DEVELOPMENT_DIARY.md` (`18` entries), `auditable_files_inventory.json`, and `96` passing `pytest` checks.

---

## 4. Verified Learning & Certification Inventory (Factual Baseline)

- **Formal Education:** Technologist in **Systems Analysis & Development (ADS)** — `Unigranrio | Afya` (`Dec 2026 – Jul 2029`, in progress); **Technical Nursing Qualification** — `Unimontes` (`2015 – 2017`).
- **AI Evaluation & Applied Experience:** `Outlier AI — Aether Generalist` (`Jul 2026+`); `OneForma — Project Echo` (`Audio Transcription pt_BR 93.52%`, `Audio Quality Evaluation 93.33%`, passed `Nov 2026`).
- **Bootcamp & DIO Certificates (Verified on `web.dio.me`, currently `Itaú - Java com IA` at `22%`):**
  1. *Potencializando Sua Jornada com Inteligência Artificial e Agentes* (`8h`, `11/12/2026`, Code `ZKOVRE3L`)
  2. *Fundamentos da IA Moderna: Machine Learning, LLMs, IA Generativa e Agentes* (`2h`, `30/11/2026`, Code `RARJAT92`)
  3. *Potencializando Seus Estudos e Carreira com IA (Chatbots, Copilotos e Agentes)* (`2h`, `01/12/2026`, Code `2TU5VDU1`)
  4. *Introdução à Engenharia de Prompts* (`1h`, `06/12/2026`, Code `UL0IJ8EE`)
  5. *DIO Agent: Nunca Mais Estude Sozinho* (`1h`, `10/12/2026`, Code `Y10HSKHB`)
  6. *Live de Abertura da Experiência Itaú* (`1h`, `11/12/2026`, Code `PVHXXVNE`)
  7. *Boas vindas ao Bootcamp Itaú - Java com Inteligência Artificial* (`1h`, `30/11/2026`, Code `Q8QPOY2O`)
  - *Note on Data Engineering skills:* Currently DIO hosts my **AI, Prompt Engineering, and Java (`25%` of Module 2)** progression, whereas **Python, Pandas, SQLite, Pytest, and Power BI** were learned hands-on through the **SIH/SUS Engineering Pipeline** and the **DIO Python/Trello Agent Lab**.
- **Public Health Certification:** *Atualização em Saúde Mental, Álcool e outras Drogas* — **Fiocruz** (`Nov 2017`, Code `xtYnZWyVqN`).
- **Languages:** **Portuguese** (Native) · **English** (`Elementary A2` — structured remote course in progress).

---

## 5. Resumo em Português (1ª Pessoa — Síntese Executiva)

Comecei este projeto no dia **28/11** em um rascunho de planilha no celular, migrei para o computador em **03/12/2026** e publiquei os primeiros commits em **07/12/2026**. Sou Técnico em Enfermagem servidor público no **HUCF/Unimontes** (8+ anos em saúde pública), estudante recém-ingresso em **Análise e Desenvolvimento de Sistemas (Afya)**, avaliador de modelos de IA (**Outlier AI** e **OneForma**) e aluno do **Bootcamp Itaú + DIO — Java com IA (`22%`)**, onde também estou desenvolvendo na prática o agente em **Python (`Google ADK` + `Trello`)**.

Não escondo que utilizei um agente de IA como apoio mecânico para acelerar código, testes e refatoração — exatamente aplicando a disciplina de **Engenharia de Prompt** e **Avaliação Baseada em Rubricas** que pratico diariamente. A definição do problema no SUS, as salvaguardas epidemiológicas (`AIH ≠ paciente único`, `X60–X84 ≠ tentativa de suicídio`), a auditoria humana que detectou o registro anômalo de `<1 ano` com episódio depressivo *(subcódigo omitido na camada pública conforme LGPD/ECA)*, a investigação forense dos `17` casos `F012`, a blindagem de privacidade infantojuvenil com supressão `<5` (`src/privacy_filter.py`), a modelagem **SQLite Star Schema (`SQL == Python`)**, o fechamento dos **`132/132` meses (`2015–2025`, `46.134` AIHs)**, as **7 barreiras preventivas + Camada Bronze neutra compartilhada (`core/` / `studies/` A, B e C `0–17a`)**, a **Capa observatório iluminada (`v5.1.0`)**, os **refinamentos da minha revisão real no celular (`v5.2.0`)**, a **blindagem documental `<5` + supressão complementar (Parte 1)** e o **alinhamento SSOT/semântico (`v5.7.0`, Parte 2)** foram dirigidos e validados com rigor determinístico (`130` testes `pytest`). Meu objetivo é consolidar um portfólio técnico honesto e verificável para atuar em **empresas de tecnologia internacionais e nacionais (incluindo filiais no Brasil)**, enquanto sigo evoluindo meu **Inglês (A2 em curso remoto)** e minha base em engenharia de software e dados. Veja o diário cronológico completo em 1ª pessoa (`38` entradas) e o protocolo permanente de sincronização em [AUTHOR_DEVELOPMENT_DIARY.md](./AUTHOR_DEVELOPMENT_DIARY.md) e [DIARY_SYNC_PROTOCOL.md](./DIARY_SYNC_PROTOCOL.md).
