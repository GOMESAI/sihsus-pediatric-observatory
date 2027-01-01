/* ==========================================================================
   Global Project Search Engine (Zero External Dependencies)
   Indexes destinations, live README sections, checklists, weekly notebooks,
   quick logs, SIH/SUS field dictionary, deliverables, clinical ICD-10 scope
   entries, and epidemiological stats — strictly separated by active language
   with zero leakage of internal search keywords or inactive-language text.
   ========================================================================== */
(function (global) {
  'use strict';

  function stripHtml(htmlStr) {
    return String(htmlStr || '')
      .replace(/<style[\s\S]*?<\/style>/gi, ' ')
      .replace(/<script[\s\S]*?<\/script>/gi, ' ')
      .replace(/<[^>]+>/g, ' ')
      .replace(/&amp;/g, '&')
      .replace(/&lt;/g, '<')
      .replace(/&gt;/g, '>')
      .replace(/&quot;/g, '"')
      .replace(/\s+/g, ' ')
      .trim();
  }

  let cachedIndex = null;
  let cachedKey = null;
  function buildSearchIndex(ctx) {
    const { isEn, state, snap } = ctx;
    const key = (isEn ? 'en' : 'pt');
    if (cachedIndex && cachedKey === key && cachedIndex.snapRef === snap) return cachedIndex.docs;
    const docs = [];
    const routes = global.WS_ROUTE_INDEX || {};

    // Helper keeping displayText strictly clean & language-pure while keywords stay search-only
    function addDoc(routeId, catId, catEn, catPt, titleEn, titlePt, descEn, descPt, kw) {
      docs.push({
        routeId,
        catId,
        catLabel: isEn ? catEn : catPt,
        title: isEn ? titleEn : titlePt,
        displayText: isEn ? String(descEn || '') : String(descPt || ''),
        keywords: String(kw || '')
      });
    }

    // 0. Plain-language definition the guide chip asks for ("O que é AIH?").
    // Title + category only reach the guide pop-up; displayText stays here.
    addDoc(
      'overview/executive-summary',
      'cat-overview',
      'Overview', 'Visão Geral',
      'What is an AIH? Hospital Admission Authorization',
      'O que é AIH? Autorização de Internação Hospitalar',
      'AIH is the Hospital Admission Authorization record in SIH/SUS; it counts an admission, never a unique patient.',
      'AIH é o registro de Autorização de Internação Hospitalar no SIH/SUS; conta uma internação, nunca um paciente único.',
      'aih autorizacao internacao hospitalar hospital admission authorization definicao definition'
    );

    // 1. All directory routes & descriptions (keywords NOT appended to displayText!)
    Object.values(routes).forEach(r => {
      docs.push({
        routeId: r.id,
        catId: r.catId,
        catLabel: isEn ? catEnOr(r) : r.catPt,
        title: isEn ? r.en : r.pt,
        displayText: isEn ? String(r.descEn || '') : String(r.descPt || ''),
        keywords: String(r.keywords || '')
      });
    });
    function catEnOr(r) { return r.catEn; }

    addDoc(
      'audit/validation-reports',
      'audit',
      'Audit & Integrity',
      'Auditoria e Integridade',
      'Triad of Judges Seal (IN DEVELOPMENT)',
      'Selo da Tríade de Juízes (EM DESENVOLVIMENTO)',
      'Ptah, Ma\'at, and Thoth provenance stamp and audit evidence (IN DEVELOPMENT; not peer review).',
      'Selo de proveniência da Tríade (Ptah, Ma\'at, Thoth) e evidências de auditoria (EM DESENVOLVIMENTO; não substitui revisão por pares).',
      'selo seal triad triade ptah maat thoth verified evidence in development'
    );

    // 2. README live content (split by <h2> headings when present)
    try {
      const tr = typeof global.t === 'function' ? global.t() : null;
      if (tr && typeof tr.readmeHtml === 'function') {
        const rawReadme = tr.readmeHtml();
        const parts = rawReadme.split(/<h2[^>]*>/i);
        parts.forEach((part, idx) => {
          const text = stripHtml(part);
          if (!text) return;
          const hMatch = part.match(/^([\s\S]*?)<\/h2>/i);
          const secTitle = hMatch ? stripHtml(hMatch[1]) : (isEn ? 'Complete README' : 'README Completo');
          docs.push({
            routeId: 'docs/readme',
            catId: 'cat-docs',
            catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
            title: idx === 0 ? (isEn ? 'Complete README · Header' : 'README Completo · Introdução') : `README · ${secTitle}`,
            displayText: text,
            keywords: 'readme documentation overview'
          });
        });
      }
    } catch (e) {}

    // 3. Checklists & custom tasks & automation checklist (active language ONLY in displayText!)
    if (Array.isArray(global.SECTIONS_META)) {
      global.SECTIONS_META.forEach(sec => {
        const langKey = isEn ? 'en' : 'pt';
        const itemsDisplay = sec.items.map(it => it[langKey] || it.en).join(' · ');
        const itemsKw = sec.items.map(it => `${it.en || ''} ${it.pt || ''}`).join(' ');
        const customText = (state.customTasks || []).filter(c => c.secId === sec.id).map(c => c.text).join(' · ');
        docs.push({
          routeId: 'docs/checklists',
          catId: 'cat-docs',
          catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
          title: `${isEn ? 'Checklist' : 'Checklist'} · ${sec.title[langKey] || sec.title.en}`,
          displayText: `${itemsDisplay}${customText ? ' · ' + customText : ''}`,
          keywords: `${itemsKw} ${customText}`
        });
      });
    }
    if (Array.isArray(global.AUTOMATION_META)) {
      const langKey = isEn ? 'en' : 'pt';
      docs.push({
        routeId: 'docs/checklists',
        catId: 'cat-docs',
        catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
        title: isEn ? 'Extraction Harness Checklist' : 'Checklist do Extraction Harness',
        displayText: global.AUTOMATION_META.map(a => a[langKey] || a.en).join(' · '),
        keywords: global.AUTOMATION_META.map(a => `${a.en || ''} ${a.pt || ''}`).join(' ')
      });
    }

    // 4. Weekly notebooks (W1..W4 schemas + entries, active language ONLY in displayText)
    ['w1', 'w2', 'w3', 'w4'].forEach((wk, i) => {
      const langKey = isEn ? 'en' : 'pt';
      const nb = (state.notebooks && state.notebooks[wk]) || {};
      const schema = (global.NOTEBOOK_SCHEMAS && global.NOTEBOOK_SCHEMAS[wk]) || {};
      const schemaTitle = (schema.title && (schema.title[langKey] || schema.title.en)) || '';
      const schemaSub = (schema.subtitle && (schema.subtitle[langKey] || schema.subtitle.en)) || '';
      const schemaFields = (schema.techFields || []).map(f => f[langKey] || f.en || '').join(' · ');
      const schemaFieldsKw = (schema.techFields || []).map(f => `${f.en || ''} ${f.pt || ''}`).join(' ');
      const techVals = Object.values(nb.tech || {}).filter(Boolean).join(' ');
      const dayVals = Object.values(nb.days || {}).map(d => `${d.date || ''} ${d.source || ''} ${d.done || ''} ${d.questions || ''}`).join(' ');
      const retroVals = Object.values(nb.retro || {}).filter(Boolean).join(' ');
      docs.push({
        routeId: `docs/weeks/${wk}`,
        catId: 'cat-docs',
        catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
        title: schemaTitle || (isEn ? `Week ${i + 1} Engineering Notebook` : `Semana ${i + 1} · Diário Técnico`),
        displayText: schemaSub || schemaFields,
        keywords: `${schemaTitle} ${schemaFieldsKw} ${techVals} ${dayVals} ${retroVals}`
      });
    });

    if (Array.isArray(state.logs) && state.logs.length) {
      docs.push({
        routeId: 'docs/diary',
        catId: 'cat-docs',
        catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
        title: isEn ? 'Development Diary & Quick Logs' : 'Diário de Desenvolvimento & Logs',
        displayText: isEn
          ? 'Chronological engineering decisions, pilot homologation notes, and Markdown report exporter.'
          : 'Decisões cronológicas de engenharia, notas de homologação do piloto e exportador Markdown.',
        keywords: state.logs.map(l => `${l.date} ${l.source} ${l.text}`).join(' ')
      });
    }

    // 5. SIH/SUS Fields (10 + 3) — active language ONLY in displayText
    if (Array.isArray(global.FIELDS_META)) {
      const langKey = isEn ? 'en' : 'pt';
      docs.push({
        routeId: 'engineering/cleaning',
        catId: 'cat-engineering',
        catLabel: isEn ? '03. Data Engineering' : '03. Engenharia de Dados',
        title: isEn ? 'SIH/SUS Data Dictionary (10+3 Fields)' : 'Dicionário SIH/SUS (10+3 Campos)',
        displayText: global.FIELDS_META.map(f => `${f.name}: ${f[langKey] || f.en}`).join(' · '),
        keywords: global.FIELDS_META.map(f => {
          const st = (state.fields && state.fields[f.id]) || {};
          return `${f.name} ${f.en} ${f.pt} ${st.note || ''}`;
        }).join(' ') + ' COD_IDADE DIAGSEC1 DIAGSEC9 SEQ_AIH5 DIAG_SECUN IT_SIHSUS_1603.pdf CID-10 ICD-10'
      });
    }

    // 6. Deliverables & Clinical / Epidemiological Scope Entries
    if (Array.isArray(global.DELIVERABLES_META)) {
      docs.push({
        routeId: 'docs/deliverables',
        catId: 'cat-docs',
        catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
        title: isEn ? 'Project Deliverables & Artifacts' : 'Entregáveis & Artefatos do Projeto',
        displayText: global.DELIVERABLES_META.map(d => isEn ? `${d.stepEn}: ${d.titleEn}` : `${d.stepPt}: ${d.titlePt}`).join(' · '),
        keywords: global.DELIVERABLES_META.map(d => {
          const st = (state.deliverables && state.deliverables[d.id]) || {};
          return `${d.stepEn || ''} ${d.stepPt || ''} ${d.titleEn || ''} ${d.titlePt || ''} ${st.path || ''}`;
        }).join(' ')
      });
    }

    // 7. Verified Metrics & Clinical ICD-10 Scope Entries (zero invented counts!)
    if (typeof global.getSharedVerifiedMetrics === 'function') {
      const m = global.getSharedVerifiedMetrics(snap);
      const histTot = Number((m.histRec || {}).final_validated || 46134).toLocaleString(isEn ? 'en-US' : 'pt-BR');
      const wh = m.warehouseSummary || {};
      const plaus = m.annualPlausibility || {};
      const flaggedCodes = (plaus.flagged_records || []).map(r => `${r.alertId} ${r.flag} ${r.diagPrinc} ${(r.secondaryDiagnoses || []).map(s => s.code).join(' ')} ${r.sourceFile || ''}`).join(' ');

      addDoc(
        'research/annual-cohort', 'cat-research',
        '02. Research & Epidemiology', '02. Pesquisa & Epidemiologia',
        '2015–2025 Historical Series & 2024 Cohort',
        'Série Histórica 2015–2025 & Coorte 2024',
        `Consolidated pediatric hospital time series (${m.histMonthsValidated || 0}/132 validated months, ${histTot} accepted 0–17 AIHs in Montes Claros/MG 314330) and 2024 annual closure.`,
        `Série hospitalar pediátrica consolidada (${m.histMonthsValidated || 0}/132 meses validados, ${histTot} AIHs pediátricas 0–17 aceitas em Montes Claros/MG 314330) e fechamento anual 2024.`,
        `${m.annualYear} ${m.annualAccepted} ${m.annualCapV} ${m.pilotJanAccepted} ${m.histMonthsValidated || 0}/132 ${(m.histRec || {}).final_validated || 0} F32 F329 F33 F01 F20 X60-X84 DIAS_PERM SEXO CAR_INT MUNIC_MOV ESPEC CNES MORTE factorial Q1-Q4 314330 ${m.latestExecutionId} ${m.latestSha256}`
      );

      addDoc(
        'engineering/sql', 'cat-engineering',
        '03. Data Engineering', '03. Engenharia de Dados',
        'SQLite Star Schema & Power BI Semantic Package (bi/)',
        'Star Schema SQLite & Pacote Semântico Power BI (bi/)',
        'Dimensional warehouse (5 dimensions, 2 fact tables, 7 BI views) reconciled SQL == Python, ready for Power BI (.pbip / DAX / Power Query M).',
        'Warehouse dimensional (5 dimensões, 2 tabelas fato, 7 views analíticas) reconciliado SQL == Python, pronto para Power BI (.pbip / DAX / Power Query M).',
        `SQLite Star Schema dim_calendar dim_age_stratum dim_icd10_group dim_aih_type dim_clinical_plausibility fact_aih_admissions fact_secondary_diagnoses vw_bi_fact_aih vw_bi_factorial_profile Power BI DAX Power Query M load_star_schema.pq build-warehouse ${wh.fact_rows || 0} sql_vs_python_reconciled=${Boolean(wh.sql_vs_python_reconciled)}`
      );

      addDoc(
        'research/epidemiology', 'cat-research',
        '02. Research & Epidemiology', '02. Pesquisa & Epidemiologia',
        'Plausibility Audit, Depressive Episodes (F32–F33) & Surveillance (Y10–Y34, T36–T50)',
        'Plausibilidade Clínico-Etária, Episódios Depressivos (F32–F33) & Vigilância (Y10–Y34, T36–T50)',
        'Explore Chapter V mental health admissions (including F32/F33 depressive episodes), X60–X84 self-harm, Y10–Y34 undetermined intent, T36–T50 drug poisonings, and age-diagnosis plausibility flags.',
        'Explore internações do Capítulo V (incluindo episódios depressivos F32/F33), lesões X60–X84, intenção indeterminada Y10–Y34, intoxicações medicamentosas T36–T50 e alertas de plausibilidade etária.',
        `CID-10 ICD-10 AGE_CLINICAL_ANOMALY AGE_REVIEW_REQUIRED plausibility F32 F329 F33 depression depressao depressão depressivo episodio episodios depressive episodes F40 F41 anxiety ansiedade F20 schizophrenia esquizofrenia X60-X84 self-harm autolesao Y10-Y34 T36-T50 drug poisoning intoxicacao medicamentosa DIAGSEC completeness audit-plausibility ${flaggedCodes}`
      );

      // Honest scope entry for non-Chapter-V respiratory codes (e.g. CID-10 J18 / pneumonia)
      addDoc(
        'research/epidemiology', 'cat-research',
        '02. Research & Epidemiology', '02. Pesquisa & Epidemiologia',
        'ICD-10 Scope: Non-Chapter-V Pediatric Admissions (e.g., J18 Pneumonia)',
        'Escopo CID-10: Causas Não-Capítulo V no Denominador Pediátrico (ex.: J18 Pneumonia)',
        `Respiratory codes such as ICD-10 J18 (pneumonia) and other non-Chapter-V conditions belong to the full pediatric inpatient denominator (${histTot} AIHs, 0–17y, 2015–2025) in Montes Claros/MG, not to the primary Mental Health subset (Chapter V, F00–F99). No separate J18 breakdown is published in this mental-health observatory.`,
        `Códigos respiratórios como CID-10 J18 (pneumonia) e demais capítulos não-V integram o denominador geral das internações pediátricas (${histTot} AIHs, 0–17 anos, 2015–2025) em Montes Claros/MG, fora do recorte principal de Saúde Mental (Capítulo V, F00–F99). Não há estratificação isolada de J18 publicada neste observatório.`,
        'CID-10 CID10 ICD-10 ICD10 J18 J18.9 J180 J189 pneumonia respiratory respiratoria respiratorio chapter x capitulo x denominator denominador general pediatric geral pediatrica non-chapter-v'
      );

      addDoc(
        'research/icd10', 'cat-research',
        '02. Research & Epidemiology', '02. Pesquisa & Epidemiologia',
        'Semantic ICD-10 (11 Blocks), F01 Coding Audit & Child Privacy Filter',
        'CID-10 Semântico (11 Blocos), Auditoria F01 & Privacidade Infantojuvenil',
        'Semantic audit of all 11 Chapter V blocks (F00–F99), F01/F012 dementia coding alerts in adolescents, and LGPD Art. 14 / ECA Digital <5 suppression with complementary masking.',
        'Auditoria semântica dos 11 blocos do Capítulo V (F00–F99), alertas de codificação F01/F012 (demência) em adolescentes e proteção LGPD Art. 14 / ECA Digital com supressão <5 e complementar.',
        'CID-10 ICD-10 F00-F09 F01 F012 dementia demencia F10-F19 F20-F29 schizophrenia esquizofrenia F30-F39 mood humor F40-F48 anxiety ansiedade F50-F59 F60-F69 F70-F79 F80-F89 F90-F98 F99 SIGTAP 0303170131 0303170140 COMPATIVEL ATIPICO INCONSISTENCIA_PROVAVEL LGPD Art 14 ECA Digital 15.211 15.352 CD/ANPD 1/2023 <5 complementary suppression'
      );

      addDoc(
        'docs/build-journal', 'cat-docs',
        '04. Project Documentation', '04. Documentação do Projeto',
        'Build Journal, First-Person Diary & Continuous Sync Protocol',
        'Diário de Construção, Trajetória em 1ª Pessoa & Protocolo de Sincronização',
        'Human-in-the-loop provenance, engineering decisions, version history, and the 13 continuous diary synchronization triggers.',
        'Proveniência humana no ciclo, decisões de engenharia, histórico de versões e os 13 gatilhos de sincronização contínua do diário.',
        'build journal provenance human in the loop ICMJE CRediT author diary diario retrospectiva revisoes sync protocol 13 triggers F012 LGPD ECA <5'
      );

      addDoc(
        'research/niche-mental-health', 'cat-research',
        '02. Research & Epidemiology', '02. Pesquisa & Epidemiologia',
        'Study A · Pediatric Mental Health (F00–F99, 0–17y)',
        'Estudo A · Saúde Mental Infantojuvenil (F00–F99, 0–17a)',
        'Primary validated series (132/132 months, 2015–2025) for Montes Claros/MG (MUNIC_RES 314330): 46,134 pediatric AIHs and 715 Chapter V primary AIHs.',
        'Série principal validada (132/132 meses, 2015–2025) em Montes Claros/MG (MUNIC_RES 314330): 46.134 AIHs pediátricas e 715 AIHs primárias do Capítulo V.',
        'study a saude mental mental health f00-f99 f32 x60-x84 314330 montes claros 46134 715 132/132 niche nicho'
      );

      addDoc(
        'research/niche-scorpionism', 'cat-research',
        '02. Research & Epidemiology', '02. Pesquisa & Epidemiologia',
        'Study B · Pediatric Scorpionism (T63.2 · X22, 0–17y)',
        'Estudo B · Escorpionismo Pediátrico (T63.2 · X22, 0–17a)',
        'Minas Gerais 2015–2025 cohort (0–17y, 132/132 DBCs): 5,515 T63.2 occurrence AIHs in MG; 5,485 MG residents treated in MG (11.04/100k/yr; 121.42/100k 11y cumulative; excl. outside MG).',
        'Coorte Minas Gerais 2015–2025 (0–17a, 132/132 DBCs): 5.515 AIHs T63.2 ocorridas em MG; 5.485 residentes de MG tratados em MG (11,04/100 mil/ano; 121,42/100 mil acum. 11a; exclui fora de MG).',
        'study b escorpionismo scorpionism t63.2 x22 minas gerais 5515 416 248 223 1.88 2015-2025 132/132 niche nicho'
      );

      addDoc(
        'research/niche-covid19', 'cat-research',
        '02. Research & Epidemiology', '02. Pesquisa & Epidemiologia',
        'Study C · Pediatric COVID-19 (B34.2 · U07.1/U07.2, 0–17y)',
        'Estudo C · COVID-19 Pediátrica (B34.2 · U07.1/U07.2, 0–17a)',
        'Minas Gerais 2020–2025 active cohort (0–17y, 72/72 active DBCs; 2015–2019 = 0): 3,992 B34.2 occurrence AIHs in MG; 3,967 MG residents treated in MG (14.64/100k/yr; 87.82/100k 6y cum.; U07.1/U07.2 = 0).',
        'Coorte Minas Gerais ativa 2020–2025 (0–17a, 72/72 DBCs ativos; 2015–2019 = 0): 3.992 AIHs B34.2 ocorridas em MG; 3.967 residentes de MG tratados em MG (14,64/100 mil/ano; 87,82/100 mil acum. 6a; U07.1/U07.2 = 0).',
        'study c covid covid-19 b34.2 u07.1 u07.2 coronavirus 3992 150 123 27 0 minas gerais 2020-2025 niche nicho'
      );

      addDoc(
        'audit/harness-demo', 'cat-audit',
        '05. Execution & Audit', '05. Execução & Auditoria',
        'Interactive Per-Niche Harness Sandbox (Studies A, B & C)',
        'Sandbox Interativo do Harness por Nicho (Estudos A, B e C)',
        'Static browser simulation of pipeline validation gates, protocol review decisions (Review & Proceed / Abort), and 9-stage operational manifest preview.',
        'Simulação estática no navegador das etapas de validação, revisão de protocolo (Revisar e Prosseguir / Abortar) e prévia do manifesto operacional de 9 etapas.',
        'menu especial revisar e prosseguir shared repository 2015-2025 bronze duckdb pandera pediatric 0-17 barrier barreira study a mental health study b scorpionism escorpionismo T63.2 X22 study c covid-19 B34.2 U07.1 REVIEW_AND_PROCEED ABORT_AFTER_REVIEW sandbox'
      );
    }

    cachedIndex = { docs, snapRef: snap };
    cachedKey = key;
    return docs;
  }

  function foldText(str) {
    return String(str || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  }

  function tokenizeQuery(qFold) {
    const tokens = qFold
      .split(/[\s,;/()?!]+/)
      .map(t => t.replace(/^[:.]+|[:.]+$/g, ''))
      .filter(Boolean);
    const filler = new Set(['o', 'que', 'e', 'eh', 'what', 'is', 'an', 'a', 'the', 'define', 'defina', 'significa']);
    const kept = tokens.filter(t => !filler.has(t));
    return kept.length ? kept : tokens;
  }

  function tokenMatches(hay, hayCompact, tok) {
    if (hay.includes(tok)) return true;
    const tokCompact = tok.replace(/[-_.\s]/g, '');
    if (tokCompact && tokCompact.length >= 2 && hayCompact.includes(tokCompact)) return true;
    return false;
  }

  function buildExcerpt(displayText, tokens) {
    const clean = String(displayText || '').trim();
    if (!clean) return '';
    const cleanFold = foldText(clean);
    let idx = -1;
    let matchedLen = 0;
    for (let i = 0; i < tokens.length; i++) {
      const t = tokens[i];
      const hit = cleanFold.indexOf(t);
      if (hit !== -1) {
        idx = hit;
        matchedLen = t.length;
        break;
      }
    }
    if (idx === -1) return clean.length > 155 ? clean.slice(0, 152) + '...' : clean;
    const start = Math.max(0, idx - 46);
    const end = Math.min(clean.length, idx + matchedLen + 96);
    return (start > 0 ? '...' : '') + clean.slice(start, end) + (end < clean.length ? '...' : '');
  }

  function highlightEscaped(str, query, esc) {
    const raw = String(str || '');
    const qFold = foldText(String(query || '').trim());
    if (!qFold) return esc(raw);
    const rawFold = foldText(raw);
    // Try exact full-query highlight first
    if (rawFold.length === raw.length && rawFold.includes(qFold)) {
      const out = [];
      let pos = 0;
      while (pos < raw.length) {
        const hit = rawFold.indexOf(qFold, pos);
        if (hit === -1) { out.push(esc(raw.slice(pos))); break; }
        if (hit > pos) out.push(esc(raw.slice(pos, hit)));
        out.push(`<mark>${esc(raw.slice(hit, hit + qFold.length))}</mark>`);
        pos = hit + qFold.length;
      }
      return out.join('');
    }
    // Otherwise highlight individual matching tokens cleanly
    const tokens = Array.from(new Set(tokenizeQuery(qFold).filter(t => t.length >= 2))).sort((a, b) => b.length - a.length);
    if (!tokens.length || rawFold.length !== raw.length) return esc(raw);
    const safePattern = tokens.map(t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|');
    const rx = new RegExp(safePattern, 'gi');
    let out = '';
    let last = 0;
    let m;
    while ((m = rx.exec(rawFold)) !== null) {
      if (m.index > last) out += esc(raw.slice(last, m.index));
      out += `<mark>${esc(raw.slice(m.index, m.index + m[0].length))}</mark>`;
      last = m.index + m[0].length;
    }
    if (last < raw.length) out += esc(raw.slice(last));
    return out;
  }

  function searchProject(ctx, rawQuery) {
    const q = String(rawQuery || '').trim();
    const docs = buildSearchIndex(ctx);
    if (!q) {
      const suggested = ['overview/executive-summary', 'research/annual-cohort', 'research/charts', 'engineering/architecture', 'docs/readme', 'docs/weeks/w1', 'audit/harness-demo']
        .map(id => docs.find(d => d.routeId === id))
        .filter(Boolean);
      return {
        query: '',
        groups: [{
          catLabel: ctx.isEn ? 'Suggested Destinations' : 'Destinos Sugeridos',
          items: suggested.map(d => ({
            routeId: d.routeId,
            title: d.title,
            excerpt: d.displayText.length > 115 ? d.displayText.slice(0, 112) + '...' : d.displayText
          }))
        }],
        total: suggested.length
      };
    }

    const qFold = foldText(q);
    const tokens = tokenizeQuery(qFold);
    const seenKeys = new Set();
    const seenRoutes = new Set();
    const grouped = {};

    docs.forEach(doc => {
      const hay = foldText(`${doc.title} ${doc.catLabel} ${doc.displayText} ${doc.keywords}`);
      const hayCompact = hay.replace(/[-_.\s]/g, '');
      const allMatch = tokens.every(tok => tokenMatches(hay, hayCompact, tok));
      if (!allMatch) return;
      const key = `${doc.routeId}::${doc.title}`;
      if (seenKeys.has(key) || seenRoutes.has(doc.routeId)) return;
      seenKeys.add(key);
      seenRoutes.add(doc.routeId);

      if (!grouped[doc.catId]) {
        grouped[doc.catId] = { catLabel: doc.catLabel, items: [] };
      }
      grouped[doc.catId].items.push({
        routeId: doc.routeId,
        title: doc.title,
        excerpt: buildExcerpt(doc.displayText, tokens)
      });
    });

    const groups = Object.values(grouped);
    const total = groups.reduce((acc, g) => acc + g.items.length, 0);
    return { query: q, groups, total };
  }

  global.WS_SEARCH = {
    searchProject,
    highlightEscaped
  };
})(window);
