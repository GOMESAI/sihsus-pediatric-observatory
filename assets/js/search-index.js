/* ==========================================================================
   Global Project Search Engine (Zero External Dependencies)
   Indexes destinations, live README sections, checklists, weekly notebooks,
   quick logs, SIH/SUS field dictionary, deliverables & epidemiological stats.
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

  function buildSearchIndex(ctx) {
    const { isEn, state, snap } = ctx;
    const docs = [];
    const routes = global.WS_ROUTE_INDEX || {};

    // 1. All directory routes & descriptions
    Object.values(routes).forEach(r => {
      docs.push({
        routeId: r.id,
        catId: r.catId,
        catLabel: isEn ? r.catEn : r.catPt,
        title: isEn ? r.en : r.pt,
        text: isEn ? `${r.descEn || ''} ${r.keywords || ''}` : `${r.descPt || ''} ${r.keywords || ''}`
      });
    });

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
            text
          });
        });
      }
    } catch (e) {}

    // 3. Checklists & custom tasks & automation checklist
    if (Array.isArray(global.SECTIONS_META)) {
      global.SECTIONS_META.forEach(sec => {
        const itemsText = sec.items.map(it => `${it.en} ${it.pt}`).join(' · ');
        const customText = (state.customTasks || []).filter(c => c.secId === sec.id).map(c => c.text).join(' · ');
        docs.push({
          routeId: 'docs/checklists',
          catId: 'cat-docs',
          catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
          title: `${isEn ? 'Checklist' : 'Checklist'} · ${sec.title[state.lang] || sec.title.en}`,
          text: `${itemsText} ${customText}`
        });
      });
    }
    if (Array.isArray(global.AUTOMATION_META)) {
      docs.push({
        routeId: 'docs/checklists',
        catId: 'cat-docs',
        catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
        title: isEn ? 'Extraction Harness Checklist' : 'Checklist do Extraction Harness',
        text: global.AUTOMATION_META.map(a => `${a.en} ${a.pt}`).join(' · ')
      });
    }

    // 4. Weekly notebooks (W1..W4 schemas + entries) & Quick Logs
    ['w1', 'w2', 'w3', 'w4'].forEach((wk, i) => {
      const nb = (state.notebooks && state.notebooks[wk]) || {};
      const schema = (global.NOTEBOOK_SCHEMAS && global.NOTEBOOK_SCHEMAS[wk]) || {};
      const schemaTitle = (schema.title && (schema.title[state.lang] || schema.title.en)) || '';
      const schemaFields = (schema.techFields || []).map(f => `${f.en || ''} ${f.pt || ''}`).join(' ');
      const techVals = Object.values(nb.tech || {}).join(' ');
      const dayVals = Object.values(nb.days || {}).map(d => `${d.date || ''} ${d.source || ''} ${d.done || ''} ${d.questions || ''}`).join(' ');
      const retroVals = Object.values(nb.retro || {}).join(' ');
      docs.push({
        routeId: `docs/weeks/${wk}`,
        catId: 'cat-docs',
        catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
        title: schemaTitle || (isEn ? `Week ${i + 1} Engineering Notebook` : `Semana ${i + 1} · Diário Técnico`),
        text: `${schemaTitle} ${schemaFields} ${techVals} ${dayVals} ${retroVals}`
      });
    });

    if (Array.isArray(state.logs) && state.logs.length) {
      docs.push({
        routeId: 'docs/diary',
        catId: 'cat-docs',
        catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
        title: isEn ? 'Development Diary & Quick Logs' : 'Diário de Desenvolvimento & Logs',
        text: state.logs.map(l => `${l.date} ${l.source} ${l.text}`).join(' · ')
      });
    }

    // 5. SIH/SUS Fields (10 + 3) & Methodology Rigor / Reproducibility
    if (Array.isArray(global.FIELDS_META)) {
      docs.push({
        routeId: 'engineering/cleaning',
        catId: 'cat-engineering',
        catLabel: isEn ? '03. Data Engineering' : '03. Engenharia de Dados',
        title: isEn ? 'SIH/SUS Data Dictionary (10+3 Fields)' : 'Dicionário SIH/SUS (10+3 Campos)',
        text: global.FIELDS_META.map(f => {
          const st = (state.fields && state.fields[f.id]) || {};
          return `${f.name} ${f.en} ${f.pt} ${st.note || ''}`;
        }).join(' · ') + ' COD_IDADE DIAGSEC1 DIAGSEC9 SEQ_AIH5 DIAG_SECUN IT_SIHSUS_1603.pdf'
      });
    }

    // 6. Deliverables & Epidemiological Snapshot Metrics
    if (Array.isArray(global.DELIVERABLES_META)) {
      docs.push({
        routeId: 'docs/deliverables',
        catId: 'cat-docs',
        catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
        title: isEn ? 'Project Deliverables & Artifacts' : 'Entregáveis & Artefatos do Projeto',
        text: global.DELIVERABLES_META.map(d => {
          const st = (state.deliverables && state.deliverables[d.id]) || {};
          return `${d.step} ${d.title} ${st.path || ''}`;
        }).join(' · ')
      });
    }

    if (typeof global.getSharedVerifiedMetrics === 'function') {
      const m = global.getSharedVerifiedMetrics(snap);
      docs.push({
        routeId: 'research/annual-cohort',
        catId: 'cat-research',
        catLabel: isEn ? '02. Research & Epidemiology' : '02. Pesquisa & Epidemiologia',
        title: isEn ? '2015–2025 Historical Series & 2024 Cohort' : 'Série Histórica 2015–2025 & Coorte 2024',
        text: `${m.annualYear} ${m.annualAccepted} ${m.annualCapV} ${m.pilotJanAccepted} ${m.histMonthsValidated || 0}/132 ${(m.histRec || {}).final_validated || 0} F32 F329 F33 F01 F20 X60-X84 DIAS_PERM SEXO CAR_INT MUNIC_MOV ESPEC CNES MORTE factorial Q1-Q4 314330 ${m.latestExecutionId} ${m.latestSha256}`
      });
      const wh = m.warehouseSummary || {};
      docs.push({
        routeId: 'engineering/sql',
        catId: 'cat-engineering',
        catLabel: isEn ? '03. Data Engineering' : '03. Engenharia de Dados',
        title: isEn ? 'SQLite Star Schema & Power BI Semantic Package (bi/)' : 'Star Schema SQLite & Pacote Semântico Power BI (bi/)',
        text: `SQLite Star Schema dim_calendar dim_age_stratum dim_icd10_group dim_aih_type dim_clinical_plausibility fact_aih_admissions fact_secondary_diagnoses vw_bi_fact_aih vw_bi_factorial_profile Power BI DAX Power Query M load_star_schema.pq build-warehouse ${wh.fact_rows || 0} sql_vs_python_reconciled=${Boolean(wh.sql_vs_python_reconciled)}`
      });
      const plaus = m.annualPlausibility || {};
      const flaggedCodes = (plaus.flagged_records || []).map(r => `${r.alertId} ${r.flag} ${r.diagPrinc} ${(r.secondaryDiagnoses || []).map(s => s.code).join(' ')} ${r.sourceFile || ''}`).join(' ');
      docs.push({
        routeId: 'research/epidemiology',
        catId: 'cat-research',
        catLabel: isEn ? '02. Research & Epidemiology' : '02. Pesquisa & Epidemiologia',
        title: isEn ? 'Plausibility Audit, Surveillance Y10–Y34 & T36–T50 Filter' : 'Plausibilidade Clínico-Etária, Vigilância Y10–Y34 & T36–T50',
        text: `AGE_CLINICAL_ANOMALY AGE_REVIEW_REQUIRED plausibility F32 F33 depressao depressão depressivo episodio episodios depressive episodes X60-X84 Y10-Y34 T36-T50 DIAGSEC completeness audit-plausibility ${flaggedCodes}`
      });
      docs.push({
        routeId: 'research/icd10',
        catId: 'cat-research',
        catLabel: isEn ? '02. Research & Epidemiology' : '02. Pesquisa & Epidemiologia',
        title: isEn ? 'Semantic CID-10 (11 Blocks), F01 Audit & Child Privacy Filter' : 'CID-10 Semântico (11 Blocos), Auditoria F01 & Privacidade Infantojuvenil',
        text: 'F00-F09 F01 F012 F10-F19 F20-F29 F30-F39 F40-F48 F50-F59 F60-F69 F70-F79 F80-F89 F90-F98 F99 SIGTAP 0303170131 0303170140 COMPATIVEL ATIPICO INCONSISTENCIA_PROVAVEL LGPD Art 14 ECA Digital 15.211 15.352 CD/ANPD 1/2023 <5 complementary suppression'
      });
      docs.push({
        routeId: 'docs/build-journal',
        catId: 'cat-docs',
        catLabel: isEn ? '04. Project Documentation' : '04. Documentação do Projeto',
        title: isEn ? 'Build Journal, Consolidated Diary & Continuous Sync Protocol' : 'Diário de Construção, Trajetória em 1ª Pessoa & Sincronização Contínua',
        text: '28/11 smartphone 03/12 desktop DIO Itau Java com IA 22% Python Trello agent Google ADK OneForma Project Echo Fiocruz xtYnZWyVqN English A2 remote prompt engineering ICMJE CRediT author diary diario retrospectiva revisoes sync protocol 13 triggers F012 LGPD ECA <5'
      });
      docs.push({
        routeId: 'research/niche-mental-health',
        catId: 'cat-research',
        catLabel: isEn ? '02. Research & Epidemiology' : '02. Pesquisa & Epidemiologia',
        title: isEn ? 'Study A · Pediatric Mental Health (F00–F99, 0–17y)' : 'Estudo A · Saúde Mental Infantojuvenil (F00–F99, 0–17a)',
        text: 'study a saude mental mental health f00-f99 f32 x60-x84 314330 montes claros 46134 715 132/132 niche nicho'
      });
      docs.push({
        routeId: 'research/niche-scorpionism',
        catId: 'cat-research',
        catLabel: isEn ? '02. Research & Epidemiology' : '02. Pesquisa & Epidemiologia',
        title: isEn ? 'Study B · Pediatric Scorpionism (T63.2 · X22, 0–17y)' : 'Estudo B · Escorpionismo Pediátrico (T63.2 · X22, 0–17a)',
        text: 'study b escorpionismo scorpionism t63.2 x22 minas gerais 416 248 223 1.88 2024 niche nicho'
      });
      docs.push({
        routeId: 'research/niche-covid19',
        catId: 'cat-research',
        catLabel: isEn ? '02. Research & Epidemiology' : '02. Pesquisa & Epidemiologia',
        title: isEn ? 'Study C · Pediatric COVID-19 (B34.2 · U07.1/U07.2, 0–17y)' : 'Estudo C · COVID-19 Pediátrica (B34.2 · U07.1/U07.2, 0–17a)',
        text: 'study c covid covid-19 b34.2 u07.1 u07.2 coronavirus 150 123 27 0 minas gerais 2024 niche nicho'
      });
      docs.push({
        routeId: 'audit/harness-demo',
        catId: 'cat-audit',
        catLabel: isEn ? '05. Execution & Audit' : '05. Execução & Auditoria',
        title: isEn ? 'Menu Especial (Revisar e Prosseguir), Shared 2015–2025 Bronze & 0–17 Studies' : 'Menu Especial (Revisar e Prosseguir), Bronze Único 2015–2025 & Estudos 0–17',
        text: 'menu especial revisar e prosseguir shared repository 2015-2025 bronze duckdb pandera pediatric 0-17 barrier barreira study a mental health study b scorpionism escorpionismo T63.2 X22 study c covid-19 B34.2 U07.1 REVIEW_AND_PROCEED ABORT_AFTER_REVIEW'
      });
    }

    return docs;
  }

  function foldText(str) {
    return String(str || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  }

  function buildExcerpt(text, qLower) {
    const clean = String(text || '');
    const qFold = foldText(qLower);
    const idx = foldText(clean).indexOf(qFold);
    if (idx === -1) return clean.slice(0, 140);
    const start = Math.max(0, idx - 48);
    const end = Math.min(clean.length, idx + qFold.length + 88);
    return (start > 0 ? '...' : '') + clean.slice(start, end) + (end < clean.length ? '...' : '');
  }

  function highlightEscaped(str, query, esc) {
    const raw = String(str || '');
    if (!query) return esc(raw);
    const qFold = foldText(query);
    const rawFold = foldText(raw);
    if (!qFold || rawFold.length !== raw.length) {
      const idx = rawFold.indexOf(qFold);
      if (idx === -1) return esc(raw);
      return esc(raw.slice(0, idx)) + `<mark>${esc(raw.slice(idx, idx + query.length))}</mark>` + esc(raw.slice(idx + query.length));
    }
    const out = [];
    let pos = 0;
    while (pos < raw.length) {
      const hit = rawFold.indexOf(qFold, pos);
      if (hit === -1) {
        out.push(esc(raw.slice(pos)));
        break;
      }
      if (hit > pos) out.push(esc(raw.slice(pos, hit)));
      out.push(`<mark>${esc(raw.slice(hit, hit + qFold.length))}</mark>`);
      pos = hit + qFold.length;
    }
    return out.join('');
  }

  function searchProject(ctx, rawQuery) {
    const q = String(rawQuery || '').trim();
    const docs = buildSearchIndex(ctx);
    if (!q) {
      // Quick suggested destinations when input is empty
      const suggested = ['overview/executive-summary', 'research/annual-cohort', 'research/charts', 'engineering/architecture', 'docs/readme', 'docs/weeks/w1', 'audit/harness-demo']
        .map(id => docs.find(d => d.routeId === id))
        .filter(Boolean);
      return { query: '', groups: [{ catLabel: ctx.isEn ? 'Suggested Destinations' : 'Destinos Sugeridos', items: suggested.map(d => ({ ...d, excerpt: d.text.slice(0, 110) })) }], total: suggested.length };
    }

    const qFold = foldText(q);
    const seenRoutes = new Set();
    const grouped = {};

    docs.forEach(doc => {
      const hay = foldText(`${doc.title} ${doc.text}`);
      if (!hay.includes(qFold)) return;
      const key = `${doc.routeId}::${doc.title}`;
      if (seenRoutes.has(key)) return;
      seenRoutes.add(key);

      if (!grouped[doc.catId]) {
        grouped[doc.catId] = { catLabel: doc.catLabel, items: [] };
      }
      grouped[doc.catId].items.push({
        routeId: doc.routeId,
        title: doc.title,
        excerpt: buildExcerpt(doc.text, qFold)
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
