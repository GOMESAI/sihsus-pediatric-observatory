/* ==========================================================================
   GitHub-Settings-Style Hierarchical Navigation Schema & URL Hash Router
   Maps ALL existing destinations into 5 structured categories + nested Weeks.
   ========================================================================== */
(function (global) {
  'use strict';

  const WS_CATEGORIES = [
    {
      id: 'cat-overview',
      num: '01',
      en: '01. Project Overview',
      pt: '01. Visão Geral do Projeto',
      items: [
        {
          id: 'overview/executive-summary',
          en: 'Executive Summary',
          pt: 'Resumo Executivo',
          descEn: 'Plain-language purpose, verified 2015–2025 overview (A/B/C), and public-health value.',
          descPt: 'Propósito em linguagem acessível, síntese 2015–2025 (A/B/C) e valor em saúde pública.',
          lens: 'executive',
          renderer: { type: 'custom', key: 'executive-summary' },
          keywords: 'overview summary introduction project problem health research'
        },
        {
          id: 'overview/government-brief',
          en: 'Executive Brief for Government (<60s)',
          pt: 'Resumo Executivo para Governo (<60s)',
          descEn: '8 decision questions, IBGE Censo 2022 rates (95% CI), 5-min presentation, and printable A4 view.',
          descPt: '8 perguntas de decisão, taxas IBGE Censo 2022 (IC 95%), guia de 5 min e versão imprimível A4.',
          lens: 'executive',
          renderer: { type: 'custom', key: 'government-brief' },
          keywords: 'government governo executive policy decision ibge rate 95 ci print pdf 5 minutes'
        },
        {
          id: 'overview/public-plain',
          en: 'For Families & Public',
          pt: 'Para Famílias e Público',
          descEn: 'Accessible overview of findings, limits, and free public support channels (CVV 188, CAPS, UBS, SAMU 192).',
          descPt: 'Visão acessível dos achados, limites e canais públicos gratuitos de apoio (CVV 188, CAPS, UBS, SAMU 192).',
          lens: 'executive',
          renderer: { type: 'custom', key: 'public-plain' },
          keywords: 'families public familias linguagem simples plain language help ajuda cvv 188 caps ubs'
        },
        {
          id: 'overview/objectives',
          en: 'Project Objectives',
          pt: 'Objetivos do Projeto',
          descEn: 'General objective, specific engineering goals, and strict non-clinical boundaries.',
          descPt: 'Objetivo geral, metas específicas de engenharia e escopo não clínico.',
          lens: 'executive',
          renderer: { type: 'custom', key: 'objectives' },
          keywords: 'objectives goals general specific non-clinical'
        },
        {
          id: 'overview/context',
          en: 'Research Context',
          pt: 'Contexto da Pesquisa',
          descEn: 'Why transforming raw SUS hospitalization files bridges technology, epidemiology, and society.',
          descPt: 'Por que transformar registros brutos do SUS conecta tecnologia, epidemiologia e sociedade.',
          lens: 'executive',
          renderer: { type: 'custom', key: 'context' },
          keywords: 'context problem gap datasus sus hospitals children adolescents'
        },
        {
          id: 'overview/status',
          en: 'Project Status',
          pt: 'Situação Atual do Projeto',
          descEn: 'Granular real status across engineering, 2024 cohort, 2015–2025 expansion, and reporting.',
          descPt: 'Status granular honesto da engenharia, coorte 2024, expansão 2015–2025 e publicação.',
          lens: 'both',
          renderer: { type: 'custom', key: 'project-status' },
          keywords: 'status roadmap validated 132/132 mode 3 cli-gated menu-especial barriers'
        },
        {
          id: 'overview/stack',
          en: 'Technology Stack & Workbench',
          pt: 'Stack & Painel de Engenharia',
          descEn: 'Interactive plan progress, KPIs, 5-layer architecture, 4-week journey, and live execution metrics.',
          descPt: 'Progresso do plano, KPIs, arquitetura em 5 camadas, cronograma e jornada de 4 semanas.',
          lens: 'technical',
          renderer: { type: 'tab', tab: 'overview' },
          keywords: 'python pandas sql pytest streamlit github pages power bi stack'
        }
      ]
    },
    {
      id: 'cat-research',
      num: '02',
      en: '02. Research & Epidemiology',
      pt: '02. Pesquisa & Epidemiologia',
      items: [
        {
          id: 'research/niche-mental-health',
          en: 'A · Mental Health (F00–F99)',
          pt: 'A · Saúde Mental (F00–F99)',
          descEn: 'Isolated Study A (0–17y, MUNIC_RES 314330): Chapter V mental health & X60–X84 surveillance (132/132 internally checked).',
          descPt: 'Estudo A isolado (0–17a, MUNIC_RES 314330): Capítulo V & vigilância X60–X84 (132/132 verif. interna).',
          lens: 'both',
          renderer: { type: 'custom', key: 'niche-mental-health' },
          keywords: 'study a mental health saude mental f00 f99 f32 x60 x84 nicho niche'
        },
        {
          id: 'research/niche-scorpionism',
          en: 'B · Scorpionism (T63.2)',
          pt: 'B · Escorpionismo (T63.2)',
          descEn: 'Isolated Study B (0–17y, MG statewide): T63.2 scorpion envenoming & X22 external cause (2015–2025 verified · 132 DBCs).',
          descPt: 'Estudo B isolado (0–17a, MG estadual): T63.2 escorpionismo & causa externa X22 (2015–2025 verificado · 132 DBCs).',
          lens: 'both',
          renderer: { type: 'custom', key: 'niche-scorpionism' },
          keywords: 'study b scorpionism escorpionismo t63.2 t632 x22 venom nicho niche'
        },
        {
          id: 'research/niche-covid19',
          en: 'C · COVID-19 (B34.2 · U07.1/U07.2)',
          pt: 'C · COVID-19 (B34.2 · U07.1/U07.2)',
          descEn: 'Isolated Study C (0–17y, MG statewide): B34.2 COVID-19 & WHO U07.1/U07.2 audit (2020–2025 active · 72/72m · 2015–2019=0 control).',
          descPt: 'Estudo C isolado (0–17a, MG estadual): B34.2 COVID-19 & auditoria U07.1/U07.2 (janela ativa 2020–2025 · 72/72m · 2015–2019=0 controle).',
          lens: 'both',
          renderer: { type: 'custom', key: 'niche-covid19' },
          keywords: 'study c covid covid-19 b34.2 b342 u07.1 u07.2 coronavirus nicho niche'
        },
        {
          id: 'research/scope',
          en: 'Research Scope & Population',
          pt: 'Escopo & População-Alvo',
          descEn: 'DATASUS SIH/SUS Reduced AIHs (RD), 0–17y, 2015–2025 (A: Montes Claros 314330 · B/C: Minas Gerais).',
          descPt: 'AIHs Reduzidas (RD) do SIH/SUS, 0–17 anos, 2015–2025 (A: Montes Claros 314330 · B/C: Minas Gerais).',
          lens: 'executive',
          renderer: { type: 'custom', key: 'research-scope' },
          keywords: 'scope datasus rd hospitalization montes claros 0-17'
        },
        {
          id: 'research/methodology',
          en: 'Methodology & Study Rigor',
          pt: 'Metodologia & Rigor Científico',
          descEn: 'Checklist of epidemiological safeguards, routine checks, and non-extrapolation rules.',
          descPt: 'Roteiro de rigor epidemiológico, rotina diária e regras anti-extrapolação.',
          lens: 'technical',
          renderer: { type: 'tab', tab: 'method', focusAnchor: 'rigorTitle' },
          keywords: 'methodology rigor anti-extrapolation ident cod_idade'
        },
        {
          id: 'research/icd10',
          en: 'Semantic ICD-10 (F00–F99) & F01',
          pt: 'CID-10 Semântico (F00–F99) & F01',
          descEn: '11 official Chapter V blocks, 4-band plausibility matrix (<5 suppressed), F01 vascular dementia audit & co-occurrence.',
          descPt: '11 blocos oficiais do Cap. V, matriz de plausibilidade em 4 faixas (supressão <5), auditoria F01 e coexistência.',
          lens: 'both',
          renderer: { type: 'custom', key: 'icd10-classification' },
          keywords: 'cid-10 icd-10 f00 f01 f32 f60 f70 f99 semantic plausibility privacy small cell'
        },
        {
          id: 'research/annual-cohort',
          en: 'Annual Cohort (2024)',
          pt: 'Coorte Anual (2024)',
          descEn: 'Full 12-month consolidation (RDMG2401–2412), monthly peaks, and leading pathologies.',
          descPt: 'Consolidação dos 12 meses (RDMG2401–2412), picos mensais e patologias líderes.',
          lens: 'both',
          renderer: { type: 'custom', key: 'annual-cohort' },
          keywords: 'annual cohort 2024 5281 115 peak august december f329'
        },
        {
          id: 'research/epidemiology',
          en: 'Epidemiological Analysis (Interactive)',
          pt: 'Análise Epidemiológica (Interativa)',
          descEn: 'Full interactive Chapter V × Age, DIAGSEC1..9, X60–X84 Groups A–C, and DIAS_PERM explorer.',
          descPt: 'Explorador completo Cap. V × Idade, DIAGSEC1..9, X60–X84 e permanência DIAS_PERM.',
          lens: 'technical',
          renderer: { type: 'tab', tab: 'analytics' },
          keywords: 'epidemiology cross-tabulation diagsec length of stay dias_perm'
        },
        {
          id: 'research/charts',
          en: 'Charts and Indicators',
          pt: 'Gráficos e Indicadores',
          descEn: 'Study A (Montes Claros) analytical charts plus comparative 2015–2025 series (Niches A, B & C: absolute & indexed) with explicit metadata.',
          descPt: 'Gráficos analíticos do Estudo A (Montes Claros) e série comparativa 2015–2025 (Nichos A, B e C: absolutas e indexadas) com População, Período, Unidade e Denominador explícitos.',
          lens: 'executive',
          renderer: { type: 'custom', key: 'charts-indicators' },
          keywords: 'charts bars comparative indexed 2015 2025 length of stay secondary diagnosis x60 x84 indicators'
        },
        {
          id: 'research/age-distribution',
          en: 'Age Distribution (COD_IDADE)',
          pt: 'Distribuição Etária (COD_IDADE)',
          descEn: 'Pediatric normalization across 5 strata (<1 yr to 15–17 yrs) comparing general vs. Chapter V.',
          descPt: 'Normalização pediátrica nas 5 faixas (<1 ano a 15–17 anos): perfil geral vs. Cap. V.',
          lens: 'both',
          renderer: { type: 'custom', key: 'age-distribution' },
          keywords: 'age strata cod_idade idade adolescents 15-17 <1 year'
        },
        {
          id: 'research/geography',
          en: 'Geographic Analysis (MUNIC_RES)',
          pt: 'Análise Geográfica (MUNIC_RES)',
          descEn: 'Residence (MUNIC_RES) vs. occurrence (MUNIC_MOV): Study A (Montes Claros 314330) and B/C (Minas Gerais).',
          descPt: 'Residência (MUNIC_RES) vs. ocorrência (MUNIC_MOV): Estudo A (Montes Claros 314330) e B/C (Minas Gerais).',
          lens: 'both',
          renderer: { type: 'custom', key: 'geography-analysis' },
          keywords: 'geography territorial munic_res munic_mov 314330 montes claros'
        },
        {
          id: 'research/limitations',
          en: 'Data Limitations',
          pt: 'Limitações dos Dados',
          descEn: 'AIH ≠ unique patient, readmission constraints, outpatient exclusion, and X60–X84 safeguards.',
          descPt: 'AIH ≠ paciente único, limites de reinternação, exclusão ambulatorial e cautela X60–X84.',
          lens: 'executive',
          renderer: { type: 'custom', key: 'data-limitations' },
          keywords: 'limitations readmissions unique patients ident seq_aih5 lgpd'
        }
      ]
    },
    {
      id: 'cat-engineering',
      num: '03',
      en: '03. Data Engineering',
      pt: '03. Engenharia de Dados',
      items: [
        {
          id: 'engineering/architecture',
          en: 'System Architecture',
          pt: 'Arquitetura do Sistema',
          descEn: 'Interactive 6-stage data flow: DATASUS → Harness → Python ETL → Validation → SQL → BI.',
          descPt: 'Diagrama interativo de 6 etapas: DATASUS → Harness → ETL → Validação → SQL → Visualização.',
          lens: 'both',
          renderer: { type: 'custom', key: 'system-architecture' },
          keywords: 'architecture pipeline flow datasus harness python sql power bi'
        },
        {
          id: 'engineering/acquisition',
          en: 'Data Acquisition & Modes',
          pt: 'Aquisição de Dados & Modos',
          descEn: 'Controlled acquisition rules: Mode 1 Manual, Mode 2 Pilot/Year, and CLI-gated Mode 3 (132/132 validated).',
          descPt: 'Regras de coleta controlada: Modo 1 Manual, Modo 2 Piloto/Anual e Modo 3 controlado por CLI (132/132 validadas).',
          lens: 'technical',
          renderer: { type: 'custom', key: 'data-acquisition' },
          keywords: 'acquisition ftp datasus dbc manual import mode 1 2 3'
        },
        {
          id: 'engineering/harness-overview',
          en: 'Extraction Harness Guide',
          pt: 'Extraction Harness (Conceito)',
          descEn: 'Static web vs. real local Python CLI/Streamlit boundaries + guided 6-step walkthrough.',
          descPt: 'Fronteira site estático vs. motor Python local + passo a passo guiado do Harness.',
          lens: 'executive',
          renderer: { type: 'custom', key: 'harness-overview' },
          keywords: 'extraction harness streamlit cli static demo real local'
        },
        {
          id: 'engineering/etl',
          en: 'ETL Pipeline & Funnel',
          pt: 'Pipeline ETL & Funil',
          descEn: 'Stage 0→4 transformation funnel across 2015–2025 (14.4M MG rows down to 46,134 MOC 314330 pediatric AIHs).',
          descPt: 'Funil Etapas 0→4 na série 2015–2025 (14,4M linhas MG até 46.134 AIHs pediátricas de MOC 314330).',
          lens: 'technical',
          renderer: { type: 'custom', key: 'etl-pipeline' },
          keywords: 'etl pyreaddbc parquet csv extract transform clean historical 2015 2025'
        },
        {
          id: 'engineering/cleaning',
          en: 'Data Cleaning & 10+3 Schema',
          pt: 'Limpeza & Dicionário (10+3)',
          descEn: 'Interactive audit of the 10 core SIH/SUS variables + 3 complementary fields (COD_IDADE, DIAGSEC, SEQ_AIH5).',
          descPt: 'Auditoria interativa das 10 variáveis principais + 3 estruturais (COD_IDADE, DIAGSEC, SEQ_AIH5).',
          lens: 'technical',
          renderer: { type: 'tab', tab: 'method', focusAnchor: 'fieldsTitle' },
          keywords: 'cleaning dictionary fields sexo ident dt_inter dt_saida val_tot'
        },
        {
          id: 'engineering/validation',
          en: 'Data Validation Rules',
          pt: 'Validação de Dados',
          descEn: 'Temporal integrity (DT_SAIDA >= DT_INTER), blocking errors vs. epidemiological warnings.',
          descPt: 'Consistência temporal (DT_SAIDA >= DT_INTER), erros bloqueantes e alertas de qualidade.',
          lens: 'technical',
          renderer: { type: 'custom', key: 'data-validation' },
          keywords: 'validation blocking errors warnings dt_saida dt_inter'
        },
        {
          id: 'engineering/qa',
          en: 'Quality Assurance (Pytest)',
          pt: 'Garantia de Qualidade (Pytest)',
          descEn: 'Automated regression test suite inventory across ETL, coverage, epidemiology, and security.',
          descPt: 'Inventário da suíte automatizada de testes cobrindo ETL, cobertura, epidemiologia e segurança.',
          lens: 'technical',
          renderer: { type: 'custom', key: 'qa-testing' },
          keywords: 'pytest automated tests qa verification suite edge'
        },
        {
          id: 'engineering/sql',
          en: 'SQL Star Schema & Power BI',
          pt: 'SQL Star Schema & Power BI',
          descEn: 'Verified SQLite Star Schema (5 dims, 2 facts, 7 BI views, SQL==Python reconciled) + bi/ DAX & Power Query package.',
          descPt: 'Star Schema SQLite verificado (5 dims, 2 fatos, 7 views BI, SQL==Python) + pacote Power BI em bi/.',
          lens: 'technical',
          renderer: { type: 'custom', key: 'sql-modeling' },
          keywords: 'sql sqlite star schema views_powerbi.sql epidemiological_queries.sql dax power bi m build-warehouse'
        },
        {
          id: 'engineering/integrity',
          en: 'Data Integrity & Security',
          pt: 'Integridade & Segurança (SHA-256)',
          descEn: 'Cryptographic SHA-256 manifest, defensive security_guard audit, and immutable raw DBC hashes.',
          descPt: 'Manifesto criptográfico SHA-256, scanner defensivo security_guard e DBCs originais intactos.',
          lens: 'technical',
          renderer: { type: 'custom', key: 'data-integrity' },
          keywords: 'sha-256 manifest security_guard csp apache-2.0 provenance'
        },
        {
          id: 'engineering/reproducibility',
          en: 'Reproducibility Artifacts',
          pt: 'Reprodutibilidade (8 Pilares)',
          descEn: 'Interactive reproducibility checklist: requirements, config YAML, tests, git hygiene, and clone run.',
          descPt: 'Checklist dos 8 pilares para reproduzir o projeto em qualquer máquina do zero.',
          lens: 'technical',
          renderer: { type: 'tab', tab: 'method', focusAnchor: 'reproTitle' },
          keywords: 'reproducibility requirements config yaml manifest'
        }
      ]
    },
    {
      id: 'cat-docs',
      num: '04',
      en: '04. Project Documentation',
      pt: '04. Documentação do Projeto',
      items: [
        {
          id: 'docs/readme',
          en: 'Complete README',
          pt: 'README Completo',
          descEn: 'Full bilingual technical specification with collapsible chapters and clean reading flow.',
          descPt: 'Especificação técnica bilíngue completa com capítulos colapsáveis e leitura fluida.',
          lens: 'both',
          renderer: { type: 'tab', tab: 'guide' },
          keywords: 'readme specification documentation brief full'
        },
        {
          id: 'docs/build-journal',
          en: 'Build Journal & AI Provenance',
          pt: 'Diário de Construção & Uso de IA',
          descEn: '1st-person diary (1–95), bilingual PDFs, author snapshot, ICMJE/CRediT AI disclosure, and ongoing external validation (N=11 since 2026-12-23).',
          descPt: 'Diário em 1ª pessoa (1–95), PDFs bilíngues, perfil do autor, declaração ICMJE/CRediT e validação externa em progresso (N=11 desde 23/12/2026).',
          lens: 'both',
          renderer: { type: 'custom', key: 'build-journal' },
          keywords: 'build journal provenance dio itau prompt engineering human in the loop icmje credit oneforma fiocruz a2'
        },
        {
          id: 'docs/diary',
          en: 'Development Diary & Quick Logs',
          pt: 'Diário de Desenvolvimento & Logs',
          descEn: 'Timestamped engineering decisions, human homologation notes, and Markdown exporter.',
          descPt: 'Registros rápidos de decisões, homologação humana e exportação em Markdown.',
          lens: 'technical',
          renderer: { type: 'tab', tab: 'notes', focusAnchor: 'quickLogCard' },
          keywords: 'diary logs decisions homologation markdown'
        },
        {
          id: 'docs/weeks',
          en: 'Weekly Records (W1–W4)',
          pt: 'Registros Semanais (S1–S4)',
          isSubfolder: true,
          children: [
            {
              id: 'docs/weeks/w1',
              en: 'Week 1 · Setup & Pilot',
              pt: 'Semana 1 · Setup & Piloto',
              descEn: 'Environment setup, SIH/SUS dictionary, and RDMG2401.dbc pilot notebook.',
              descPt: 'Ambiente, dicionário SIH/SUS e caderno do piloto RDMG2401.dbc.',
              lens: 'technical',
              renderer: { type: 'tab', tab: 'notes', week: 'w1' },
              keywords: 'week 1 semana 1 setup pilot rdm2401'
            },
            {
              id: 'docs/weeks/w2',
              en: 'Week 2 · ETL & SQL',
              pt: 'Semana 2 · ETL & SQL',
              descEn: 'Pandas transformations, relational SQL schema, and 2024 validation notes.',
              descPt: 'Transformações Pandas, schema SQL e validação da base 2024.',
              lens: 'technical',
              renderer: { type: 'tab', tab: 'notes', week: 'w2' },
              keywords: 'week 2 semana 2 etl sql pandas'
            },
            {
              id: 'docs/weeks/w3',
              en: 'Week 3 · Analytics & Queries',
              pt: 'Semana 3 · Analítico & Queries',
              descEn: 'Epidemiological indicators, age strata, ICD-10 aggregations, and SQL queries.',
              descPt: 'Indicadores epidemiológicos, faixas etárias, CID-10 e consultas SQL.',
              lens: 'technical',
              renderer: { type: 'tab', tab: 'notes', week: 'w3' },
              keywords: 'week 3 semana 3 analytics queries'
            },
            {
              id: 'docs/weeks/w4',
              en: 'Week 4 · BI, Audit & Report',
              pt: 'Semana 4 · BI, Auditoria & Relatório',
              descEn: 'Power BI planning, reproducibility audit, and readmission limitations documentation.',
              descPt: 'Planejamento Power BI, auditoria de reprodutibilidade e relatório final.',
              lens: 'technical',
              renderer: { type: 'tab', tab: 'notes', week: 'w4' },
              keywords: 'week 4 semana 4 power bi report audit'
            }
          ]
        },
        {
          id: 'docs/checklists',
          en: 'Checklists (Engineering & Harness)',
          pt: 'Checklists (Semanas & Automação)',
          descEn: 'Interactive 4-week study milestones + Extraction Harness verification checklist.',
          descPt: 'Marcos interativos das 4 semanas + checklist de automação do Extraction Harness.',
          lens: 'technical',
          renderer: { type: 'tab', tab: 'checklist' },
          keywords: 'checklist milestones tasks w1 w2 w3 w4 automation'
        },
        {
          id: 'docs/deliverables',
          en: 'Deliverables Matrix',
          pt: 'Entregáveis do Projeto',
          descEn: 'Tracked deliverables across Python, SQL, Pytest, Power BI, and repository artifacts.',
          descPt: 'Rastreamento de entregáveis em Python, SQL, Pytest, Power BI e artefatos.',
          lens: 'technical',
          renderer: { type: 'tab', tab: 'deliverables', focusAnchor: 'deliverablesTitle' },
          keywords: 'deliverables outputs artifacts github'
        },
        {
          id: 'docs/technical-docs',
          en: 'Technical Documentation Map',
          pt: 'Mapa de Documentação Técnica',
          descEn: 'Index of docs/*.md files: data dictionary, transformation rules, reports, and release notes.',
          descPt: 'Índice completo dos documentos em docs/: dicionário, regras, relatórios e releases.',
          lens: 'technical',
          renderer: { type: 'custom', key: 'technical-docs-map' },
          keywords: 'docs data_dictionary transformation_rules release_notes security_audit'
        },
        {
          id: 'docs/sources',
          en: 'Sources and References',
          pt: 'Fontes e Referências',
          descEn: 'Official DATASUS FTP paths, IT_SIHSUS_1603.pdf, ICD-10 tables, and quick CLI cheat sheet.',
          descPt: 'Endereços oficiais DATASUS, IT_SIHSUS_1603.pdf, tabelas CID-10 e comandos CLI.',
          lens: 'both',
          renderer: { type: 'tab', tab: 'deliverables', focusAnchor: 'sourcesAndCheatsheet' },
          keywords: 'sources references datasus ftp it_sihsus_1603 cheat sheet'
        }
      ]
    },
    {
      id: 'cat-audit',
      num: '05',
      en: '05. Execution & Audit',
      pt: '05. Execução & Auditoria',
      items: [
        {
          id: 'audit/harness-demo',
          en: 'Harness Demonstration Sandbox',
          pt: 'Sandbox do Extraction Harness',
          descEn: 'Interactive Extraction Harness simulator, real log importer (.json/.jsonl), and full charts.',
          descPt: 'Simulador interativo do Harness, importador de logs reais e gráficos completos.',
          lens: 'technical',
          renderer: { type: 'tab', tab: 'harness' },
          keywords: 'harness demo sandbox simulator import log menu especial scorpionism covid-19 bronze duckdb barriers'
        },
        {
          id: 'audit/logs',
          en: 'Execution Logs & History',
          pt: 'Logs de Execução & Histórico',
          descEn: 'Inspected JSONL history trail, execution manifests, and demo vs. imported REAL log separation.',
          descPt: 'Histórico incremental JSONL, manifestos de execução e separação DEMO vs. Log REAL.',
          lens: 'technical',
          renderer: { type: 'custom', key: 'execution-logs' },
          keywords: 'logs execution_history.jsonl manifests exec- demo real'
        },
        {
          id: 'audit/modes',
          en: 'Acquisition Modes (1–3)',
          pt: 'Modos de Aquisição (1–3)',
          descEn: 'Governance gates separating Manual Import, Controlled Pilot/Annual, and CLI-Gated Mode 3 (--confirm).',
          descPt: 'Controles que separam Modo 1 Manual, Modo 2 Controlado e Modo 3 protegido por --confirm no CLI.',
          lens: 'both',
          renderer: { type: 'custom', key: 'acquisition-modes' },
          keywords: 'modes mode 1 mode 2 mode 3 cli-gated governance confirm'
        },
        {
          id: 'audit/validation-reports',
          en: 'Validation & Coverage Matrix',
          pt: 'Relatórios de Validação & 2015–2025',
          descEn: 'Complete 132-competency coverage matrix (132/132 validated, 0 pending) and date checks.',
          descPt: 'Matriz de cobertura 2015–2025 (132/132 validadas, 0 pendentes) e checagem temporal.',
          lens: 'technical',
          renderer: { type: 'custom', key: 'validation-reports' },
          keywords: 'coverage matrix 132 132/132 2015-2025 validation reports'
        },
        {
          id: 'audit/snapshots',
          en: 'Processing Snapshots',
          pt: 'Snapshots de Processamento',
          descEn: 'Compare active snapshot metadata (SHA-256, bytes, competency) + Jan 2024 pilot vs. 2024 annual.',
          descPt: 'Inspeção do snapshot ativo (SHA-256, bytes, competência) e comparação Piloto vs. Anual.',
          lens: 'technical',
          renderer: { type: 'custom', key: 'processing-snapshots' },
          keywords: 'snapshot sha256 metadata size_bytes pilot_baseline'
        },
        {
          id: 'audit/errors',
          en: 'Error & Exclusion Reports',
          pt: 'Relatórios de Erros & Exclusões',
          descEn: 'Traceable unique exclusions across Categories A–E (Geography, Age, Dates, Quality) without double-count.',
          descPt: 'Exclusões únicas rastreáveis nas Categorias A–E (Território, Idade, Datas, Qualidade).',
          lens: 'technical',
          renderer: { type: 'custom', key: 'error-reports' },
          keywords: 'errors rejected exclusions a b c d e reconciliation'
        },
        {
          id: 'audit/exports',
          en: 'Exported Reports & Backups',
          pt: 'Relatórios Exportados & Backups',
          descEn: 'Print clean A4 PDF reports, export/import JSON progress backups, or export Markdown.',
          descPt: 'Gerar PDF A4, exportar/importar backups JSON e baixar relatórios Markdown.',
          lens: 'both',
          renderer: { type: 'custom', key: 'exported-reports' },
          keywords: 'export pdf json import markdown backup restore'
        }
      ]
    }
  ];

  const ROUTE_INDEX = {};
  const PARENT_CATEGORY = {};
  const PARENT_SUBFOLDER = {};

  WS_CATEGORIES.forEach(cat => {
    cat.items.forEach(item => {
      if (item.isSubfolder && Array.isArray(item.children)) {
        item.children.forEach(child => {
          ROUTE_INDEX[child.id] = { ...child, catId: cat.id, catEn: cat.en, catPt: cat.pt, subfolderId: item.id, subfolderEn: item.en, subfolderPt: item.pt };
          PARENT_CATEGORY[child.id] = cat.id;
          PARENT_SUBFOLDER[child.id] = item.id;
        });
      } else {
        ROUTE_INDEX[item.id] = { ...item, catId: cat.id, catEn: cat.en, catPt: cat.pt };
        PARENT_CATEGORY[item.id] = cat.id;
      }
    });
  });

  function isValidRoute(routeId) {
    return routeId === 'cover' || Boolean(ROUTE_INDEX[routeId]);
  }

  function resolveRoute(candidate, fallback) {
    if (isValidRoute(candidate)) return candidate;
    if (isValidRoute(fallback)) return fallback;
    return 'cover';
  }

  function parseHashRoute() {
    const raw = (global.location && global.location.hash) || '';
    if (!raw || raw === '#') return null;
    const cleaned = raw.replace(/^#\/?/, '').trim();
    return isValidRoute(cleaned) ? cleaned : null;
  }

  function parseRawHashRoute() {
    const raw = (global.location && global.location.hash) || '';
    if (!raw || raw === '#') return { raw: '', valid: true, route: null };
    const cleaned = raw.replace(/^#\/?/, '').trim();
    if (!cleaned) return { raw: '', valid: true, route: null };
    return { raw: cleaned, valid: isValidRoute(cleaned), route: isValidRoute(cleaned) ? cleaned : null };
  }

  function getBreadcrumbs(routeId, isEn) {
    const crumbs = [{ routeId: 'cover', label: isEn ? 'Cover' : 'Capa' }];
    if (routeId === 'not-found') {
      crumbs.push({ routeId: 'not-found', label: isEn ? '404 · Not Found' : '404 · Não Encontrada', current: true });
      return crumbs;
    }
    if (routeId === 'cover' || !ROUTE_INDEX[routeId]) return crumbs;
    const meta = ROUTE_INDEX[routeId];
    const cat = WS_CATEGORIES.find(c => c.id === meta.catId);
    let catHub = 'cover';
    if (cat && Array.isArray(cat.items) && cat.items.length) {
      const firstId = cat.items[0].children ? cat.items[0].children[0].id : cat.items[0].id;
      if (firstId !== meta.id) {
        catHub = firstId;
      } else if (cat.id === 'cat-audit') {
        catHub = 'audit/modes';
      } else if (cat.items.length > 1 && !cat.items[1].children) {
        catHub = cat.items[1].id;
      } else {
        catHub = firstId;
      }
    }
    crumbs.push({ routeId: catHub, label: isEn ? meta.catEn : meta.catPt });
    if (meta.subfolderId) {
      crumbs.push({ routeId: 'docs/weeks/w1', label: isEn ? meta.subfolderEn : meta.subfolderPt });
    }
    crumbs.push({ routeId: meta.id, label: isEn ? meta.en : meta.pt, current: true });
    return crumbs;
  }

  const LEGACY_TAB_MAP = {
    overview: 'overview/stack',
    guide: 'docs/readme',
    checklist: 'docs/checklists',
    method: 'research/methodology',
    notes: 'docs/weeks/w1',
    deliverables: 'docs/deliverables',
    analytics: 'research/epidemiology',
    harness: 'audit/harness-demo'
  };

  global.WS_CATEGORIES = WS_CATEGORIES;
  global.WS_ROUTE_INDEX = ROUTE_INDEX;
  global.WS_PARENT_CATEGORY = PARENT_CATEGORY;
  global.WS_PARENT_SUBFOLDER = PARENT_SUBFOLDER;
  global.WS_NAV_HELPERS = {
    isValidRoute,
    resolveRoute,
    parseHashRoute,
    parseRawHashRoute,
    getBreadcrumbs,
    mapLegacyTabToRoute: tabId => LEGACY_TAB_MAP[tabId] || 'overview/stack'
  };
})(window);
