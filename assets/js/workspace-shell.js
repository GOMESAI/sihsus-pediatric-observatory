/* ==========================================================================
   Unified Workspace Shell (v3.0.0)
   Orchestrates: Observatory Cover (visual tokens only), Hierarchical Directory,
   Collapsible Desktop Sidebar, Mobile Slide-In Drawer, Breadcrumbs,
   Compact Topbar + Tools Menu, Global Search Modal & Vivid Data-Viz Views
   ========================================================================== */
(function (global) {
  'use strict';

  let toolsOpen = false;
  let searchOpen = false;
  let searchQuery = '';
  let searchFocusIdx = -1;
  let lastFocusedBeforeSearch = null;
  let lastFocusedBeforeDrawer = null;
  let drawerOpen = false;
  let activePipelineIdx = 0;
  let guidedHarnessStep = 6;
  let customMonthlyMetric = 'chapter_v_aihs';
  let comparativeMode = 'absolute';
  let invalidHashAttempt = '';

  const AGE_ORDER = ['< 1 year', '1 to 4 years', '5 to 9 years', '10 to 14 years', '15 to 17 years'];
  const AGE_COLORS = ['bar-cyan', 'bar-teal', 'bar-indigo', 'bar-amber', 'bar-violet'];
  const AGE_PT = {
    '< 1 year': 'Menores de 1 ano',
    '1 to 4 years': '1 a 4 anos',
    '5 to 9 years': '5 a 9 anos',
    '10 to 14 years': '10 a 14 anos',
    '15 to 17 years': '15 a 17 anos'
  };

  function getNavState(state) {
    if (!state.nav || typeof state.nav !== 'object') {
      state.nav = {
        activeRoute: 'cover',
        expandedFolders: ['cat-overview', 'cat-research'],
        sidebarCollapsed: false,
        lens: 'executive',
        lastExecRoute: 'overview/executive-summary',
        lastTechRoute: 'engineering/architecture'
      };
    }
    if (!Array.isArray(state.nav.expandedFolders)) {
      state.nav.expandedFolders = ['cat-overview', 'cat-research'];
    }
    if (!state.nav.lastExecRoute) state.nav.lastExecRoute = 'overview/executive-summary';
    if (!state.nav.lastTechRoute) state.nav.lastTechRoute = 'engineering/architecture';
    if (!Array.isArray(state.nav.routeHistory)) state.nav.routeHistory = [];
    return state.nav;
  }

  function goBack() {
    const ctx = global.__getExperienceCtx ? global.__getExperienceCtx() : null;
    if (!ctx) return;
    const nav = getNavState(ctx.state);
    while (nav.routeHistory.length > 0) {
      const candidate = nav.routeHistory.pop();
      if (candidate && candidate !== nav.activeRoute && global.WS_ROUTE_INDEX[candidate]) {
        navigateTo(candidate, { isBack: true, preserveLens: true });
        return;
      }
      if (candidate === 'cover' && nav.activeRoute !== 'cover') {
        navigateTo('cover', { isBack: true, preserveLens: true });
        return;
      }
    }
    navigateTo('cover', { isBack: true, preserveLens: true });
  }

  function ensureParentExpanded(nav, routeId) {
    const catId = (global.WS_PARENT_CATEGORY || {})[routeId];
    const subId = (global.WS_PARENT_SUBFOLDER || {})[routeId];
    if (catId && !nav.expandedFolders.includes(catId)) nav.expandedFolders.push(catId);
    if (subId && !nav.expandedFolders.includes(subId)) nav.expandedFolders.push(subId);
  }

  function navigateTo(routeId, opts) {
    const ctx = global.__getExperienceCtx ? global.__getExperienceCtx() : null;
    if (!ctx) return;
    const nav = getNavState(ctx.state);
    const prevRoute = nav.activeRoute;
    const nextRoute = routeId === 'not-found'
      ? 'not-found'
      : global.WS_NAV_HELPERS.resolveRoute(routeId, 'cover');
    if (nextRoute !== 'not-found') invalidHashAttempt = '';

    if (global.WS_SCROLL_MANAGER && prevRoute !== nextRoute) {
      global.WS_SCROLL_MANAGER.rememberScroll(prevRoute);
    }

    if (!(opts && opts.isBack) && prevRoute && prevRoute !== nextRoute) {
      if (nav.routeHistory[nav.routeHistory.length - 1] !== prevRoute) {
        nav.routeHistory.push(prevRoute);
        if (nav.routeHistory.length > 15) nav.routeHistory.shift();
      }
    }

    nav.activeRoute = nextRoute;
    ensureParentExpanded(nav, nextRoute);

    const routeMeta = (global.WS_ROUTE_INDEX || {})[nextRoute];
    if (routeMeta) {
      if (!(opts && opts.preserveLens)) {
        if (routeMeta.lens === 'executive') {
          nav.lens = 'executive';
          nav.lastExecRoute = nextRoute;
        } else if (routeMeta.lens === 'technical') {
          nav.lens = 'technical';
          nav.lastTechRoute = nextRoute;
        }
      }
      if (routeMeta.renderer && routeMeta.renderer.type === 'tab') {
        ctx.state.activeTab = routeMeta.renderer.tab;
        if (routeMeta.renderer.week) {
          ctx.state.activeNoteWeek = routeMeta.renderer.week;
        }
      }
    }

    drawerOpen = false;
    toolsOpen = false;
    searchOpen = false;
    if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(false);

    if (!opts || !opts.skipHashUpdate) {
      const targetHash = nextRoute === 'cover' ? '#cover' : `#${nextRoute}`;
      if (global.location.hash !== targetHash && global.history && global.history.pushState) {
        try { global.history.pushState(null, '', targetHash); } catch (e) { global.location.hash = targetHash; }
      }
    }

    ctx.saveState();
    ctx.renderAll();

    const anchor = (opts && opts.focusAnchor) || (routeMeta && routeMeta.renderer && routeMeta.renderer.focusAnchor) || null;
    if (global.WS_SCROLL_MANAGER) {
      global.WS_SCROLL_MANAGER.syncScrollOnNavigate(nextRoute, anchor, false);
      global.WS_SCROLL_MANAGER.enhanceHorizontalScroll(document.getElementById('wsMain'));
    }
  }

  function renderTreeHtml(ctx, nav) {
    const { isEn, escapeHtml: esc } = ctx;
    const active = nav.activeRoute;
    const expanded = new Set(nav.expandedFolders);

    return `
      <button type="button" class="tree-home-btn ${active === 'cover' ? 'active' : ''}" data-ws-route="cover">
        🏠 ${isEn ? 'Project Cover · Home' : 'Capa do Projeto · Início'}
      </button>
      ${(global.WS_CATEGORIES || []).map(cat => {
        const isCatOpen = expanded.has(cat.id);
        const catHasActive = cat.items.some(it => it.id === active || (it.children && it.children.some(c => c.id === active)));
        return `
          <div class="tree-folder ${catHasActive ? 'has-active' : ''}">
            <button type="button" class="tree-folder-btn" data-ws-folder="${esc(cat.id)}" aria-expanded="${isCatOpen ? 'true' : 'false'}">
              <span>${esc(isEn ? cat.en : cat.pt)}</span>
              <span>${isCatOpen ? '▾' : '▸'}</span>
            </button>
            <div class="tree-children ${isCatOpen ? '' : 'hidden'}">
              ${cat.items.map(item => {
                if (item.isSubfolder && Array.isArray(item.children)) {
                  const subOpen = expanded.has(item.id);
                  return `
                    <div>
                      <button type="button" class="tree-subfolder-btn" data-ws-folder="${esc(item.id)}" aria-expanded="${subOpen ? 'true' : 'false'}">
                        <span>📁 ${esc(isEn ? item.en : item.pt)}</span>
                        <span>${subOpen ? '▾' : '▸'}</span>
                      </button>
                      <div class="tree-subchildren ${subOpen ? '' : 'hidden'}">
                        ${item.children.map(ch => `
                          <button type="button" class="tree-item ${active === ch.id ? 'active' : ''}" data-ws-route="${esc(ch.id)}" ${active === ch.id ? 'aria-current="page"' : ''}>
                            <span>${esc(isEn ? ch.en : ch.pt)}</span>
                          </button>
                        `).join('')}
                      </div>
                    </div>
                  `;
                }
                return `
                  <button type="button" class="tree-item ${active === item.id ? 'active' : ''}" data-ws-route="${esc(item.id)}" ${active === item.id ? 'aria-current="page"' : ''}>
                    <span>${esc(isEn ? item.en : item.pt)}</span>
                  </button>
                `;
              }).join('')}
            </div>
          </div>
        `;
      }).join('')}
    `;
  }

  function chartMetaBarHtml(esc, isEn, cfg) {
    return `
      <div class="chart-meta-bar">
        <span><strong>${isEn ? 'Population:' : 'População:'}</strong> ${esc(cfg.population)}</span>
        <span><strong>${isEn ? 'Period:' : 'Período:'}</strong> ${esc(cfg.period)}</span>
        <span><strong>${isEn ? 'Unit:' : 'Unidade:'}</strong> ${esc(cfg.unit)}</span>
        <span><strong>${esc(cfg.denominatorLabel || (isEn ? 'Denominator:' : 'Denominador:'))}</strong> ${esc(cfg.denominator)}</span>
      </div>
    `;
  }

  function renderComparativeAbcCard(ctx) {
    const { isEn, escapeHtml: esc } = ctx;
    const waves = global.THOTH_WAVES_2015_2025;
    if (!waves || !waves.niches) return '';
    const nA = waves.niches.study_a_pediatric_mh;
    const nB = waves.niches.study_b_scorpionism;
    const nC = waves.niches.study_c_covid19;
    if (!nA || !nB || !nC) return '';

    const years = Object.keys(nA.by_year || {}).sort();
    const isIdx = comparativeMode === 'indexed';
    const baseA = Number(((nA.by_year || {})['2015'] || {}).total?.count || 0) || 1;
    const baseB = Number(((nB.by_year || {})['2015'] || {}).total?.count || 0) || 1;
    const baseC = Number(((nC.by_year || {})['2020'] || {}).total?.count || 0) || 1;
    const fmtN = (v) => (v === null || v === undefined ? '—' : Number(v).toLocaleString(isEn ? 'en-US' : 'pt-BR'));
    const fmtI = (v) => (v === null || v === undefined ? '—' : (isEn ? Number(v).toFixed(1) : Number(v).toFixed(1).replace('.', ',')));

    const rows = years.map(y => {
      const aObj = (nA.by_year || {})[y] || {};
      const bObj = (nB.by_year || {})[y] || {};
      const cObj = (nC.by_year || {})[y] || {};
      const aVal = aObj.total && !aObj.total.suppressed ? Number(aObj.total.count) : null;
      const bVal = bObj.total && !bObj.total.suppressed ? Number(bObj.total.count) : null;
      const cPre = Boolean(cObj.structural_zero_pre_pandemic);
      const cVal = cObj.total && !cObj.total.suppressed ? Number(cObj.total.count) : null;
      return {
        year: y,
        aAbs: aVal, bAbs: bVal, cAbs: cVal, cPre,
        aIdx: aVal !== null ? (aVal / baseA) * 100 : null,
        bIdx: bVal !== null ? (bVal / baseB) * 100 : null,
        cIdx: (!cPre && cVal !== null) ? (cVal / baseC) * 100 : null
      };
    });

    const W = 760, H = 278, padL = 62, padR = 22, padT = 22, padB = 38;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const rawVals = isIdx
      ? rows.flatMap(r => [r.aIdx, r.bIdx, r.cIdx]).filter(v => v !== null)
      : rows.flatMap(r => [r.aAbs, r.bAbs, r.cAbs]).filter(v => v !== null);
    const maxRaw = Math.max(10, ...rawVals);
    const maxY = isIdx ? Math.ceil(maxRaw / 50) * 50 : Math.ceil(maxRaw / 200) * 200;
    const xOf = (i) => Math.round((padL + (rows.length > 1 ? (i / (rows.length - 1)) * plotW : plotW / 2)) * 10) / 10;
    const yOf = (v) => Math.round((padT + plotH - (v / maxY) * plotH) * 10) / 10;

    const buildLine = (getter) => {
      let d = '', pen = false;
      rows.forEach((r, i) => {
        const v = getter(r);
        if (v === null || v === undefined) { pen = false; return; }
        d += `${pen ? ' L' : (d ? ' M' : 'M')}${xOf(i)},${yOf(v)}`;
        pen = true;
      });
      return d;
    };

    const yTicks = isIdx
      ? [0, 100, Math.round(maxY / 2), maxY].filter((v, idx, arr) => v <= maxY && arr.indexOf(v) === idx).sort((a, b) => a - b)
      : [0, Math.round(maxY * 0.25), Math.round(maxY * 0.5), Math.round(maxY * 0.75), maxY];

    const dA = buildLine(r => isIdx ? r.aIdx : r.aAbs);
    const dB = buildLine(r => isIdx ? r.bIdx : r.bAbs);
    const dC = buildLine(r => isIdx ? r.cIdx : (r.cPre ? null : r.cAbs));
    const unitTag = isIdx ? (isEn ? 'Index (base = 100)' : 'Índice (base = 100)') : (isEn ? 'AIHs / year' : 'AIHs / ano');
    const cZeroNote = isEn
      ? 'Hollow gray circles on 0 baseline = C structural pre-pandemic zero (2015–2019; not missing data).'
      : 'Círculos cinza vazados na base 0 = zero estrutural pré-pandemia de C (2015–2019; não é ausência de dados).';

    return `
      <section class="q-card ws-comp-card" id="comparativeAbcCard">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:10px;">
          <div>
            <p class="q-eyebrow" style="margin:0;">${isEn ? 'Cross-Niche Overview · 2015–2025 (Single Source of Truth)' : 'Visão Comparativa Entre Nichos · 2015–2025 (Fonte Única)'}</p>
            <h3 style="margin:4px 0 2px;">${isEn ? '0. Comparative Annual Series — Niches A, B & C (0–17 Years)' : '0. Série Anual Comparativa — Nichos A, B e C (0–17 Anos)'}</h3>
            <p class="muted" style="margin:0; font-size:12.5px;">${isEn
              ? 'Toggle between annual AIH volumes and indexed trend shapes. Different shapes/dashes distinguish series without relying on color alone.'
              : 'Alterne entre volumes anuais de AIHs e tendências indexadas. Formas e traços distintos diferenciam as séries sem depender só da cor.'}</p>
          </div>
          <div class="btn-row" role="group" aria-label="${isEn ? 'Comparative chart mode' : 'Modo do gráfico comparativo'}">
            <button type="button" class="filter-btn ${!isIdx ? 'active' : ''}" data-ws-comp-mode="absolute" aria-pressed="${!isIdx ? 'true' : 'false'}">${isEn ? 'Absolute AIHs' : 'AIHs Absolutas'}</button>
            <button type="button" class="filter-btn ${isIdx ? 'active' : ''}" data-ws-comp-mode="indexed" aria-pressed="${isIdx ? 'true' : 'false'}">${isEn ? 'Indexed Trend (=100)' : 'Tendência Indexada (=100)'}</button>
          </div>
        </div>

        <p class="ws-comp-warn" role="note">
          <strong>${isEn ? 'Universe warning (do NOT sum A+B+C):' : 'Aviso de universos (NÃO somar A+B+C):'}</strong>
          ${isEn
            ? 'A = Montes Claros/MG residents (MUNIC_RES=314330; pop. 97,905) · B & C = Minas Gerais occurrence (IBGE 2022 MG pop. 4,517,400 applies only to MG residents). October–December 2025 remain provisional. AIH ≠ unique patient.'
            : 'A = residentes de Montes Claros/MG (MUNIC_RES=314330; pop. 97.905) · B e C = ocorrência em Minas Gerais (pop. IBGE 2022 MG 4.517.400 vale apenas para residentes de MG). Outubro a dezembro de 2025 seguem provisórios. AIH ≠ paciente único.'}
          ${isIdx
            ? (isEn
              ? ' <strong>Baselines differ:</strong> A & B use 2015=100; C uses 2020=100 (first pandemic year). Curves compare trajectory shape, not risk.'
              : ' <strong>Bases diferentes:</strong> A e B usam 2015=100; C usa 2020=100 (primeiro ano pandêmico). As curvas comparam formato de trajetória, não risco.')
            : ''}
        </p>

        ${chartMetaBarHtml(esc, isEn, {
          population: isEn ? 'A: MOC res. (0–17y) · B/C: MG occ. (0–17y)' : 'A: res. MOC (0–17a) · B/C: ocorr. MG (0–17a)',
          period: isEn ? '2015–2025 (11y · 2025-10..12 prov.)' : '2015–2025 (11a · 2025-10..12 prov.)',
          unit: unitTag,
          denominatorLabel: isIdx
            ? (isEn ? 'Index bases (=100):' : 'Bases do índice (=100):')
            : (isEn ? 'Total AIHs (never summed):' : 'Totais em AIHs (nunca somados):'),
          denominator: isIdx
            ? (isEn ? 'A: 2015=42 · B: 2015=349 · C: 2020=537' : 'A: 2015=42 · B: 2015=349 · C: 2020=537')
            : (isEn ? 'A=715 · B=5,515 · C=3,992' : 'A=715 · B=5.515 · C=3.992')
        })}

        <div class="ws-comp-svg-wrap">
          <svg class="ws-comp-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(isEn
            ? `Comparative 2015 to 2025 chart for Niches A, B and C (${isIdx ? 'indexed trend' : 'absolute AIHs'}). Do not sum across territories.`
            : `Gráfico comparativo 2015 a 2025 dos Nichos A, B e C (${isIdx ? 'tendência indexada' : 'AIHs absolutas'}). Não somar entre territórios.`)}">
            ${yTicks.map(tv => {
              const yy = yOf(tv);
              return `<line class="comp-grid" x1="${padL}" y1="${yy}" x2="${W - padR}" y2="${yy}" stroke="rgba(148,163,184,0.22)" stroke-width="1" ${tv === 100 && isIdx ? 'stroke-dasharray="4 3"' : ''} />
                <text class="comp-axis-txt mono" x="${padL - 8}" y="${yy + 5}" text-anchor="end" font-size="15.5" fill="var(--muted)">${esc(String(tv))}</text>`;
            }).join('')}
            <line class="comp-axis" x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="var(--border-strong)" stroke-width="1.2" />
            <line class="comp-axis" x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="var(--border-strong)" stroke-width="1.2" />
            ${dB ? `<path class="comp-line-b" d="${dB}" fill="none" stroke="#f59e0b" stroke-width="2.4" stroke-dasharray="7 4" stroke-linejoin="round" />` : ''}
            ${dC ? `<path class="comp-line-c" d="${dC}" fill="none" stroke="#10b981" stroke-width="2.4" stroke-dasharray="2.5 3" stroke-linecap="round" stroke-linejoin="round" />` : ''}
            ${dA ? `<path class="comp-line-a" d="${dA}" fill="none" stroke="#818cf8" stroke-width="2.6" stroke-linejoin="round" />` : ''}
            ${rows.map((r, i) => {
              const x = xOf(i);
              const vA = isIdx ? r.aIdx : r.aAbs;
              const vB = isIdx ? r.bIdx : r.bAbs;
              const vC = isIdx ? r.cIdx : (r.cPre ? null : r.cAbs);
              const parts = [`<text class="comp-axis-txt mono" x="${x}" y="${H - 10}" text-anchor="middle" font-size="15.5" fill="var(--text)">${esc(r.year.slice(2))}</text>`];
              if (vB !== null) {
                const yb = yOf(vB);
                parts.push(`<rect class="comp-dot-b" x="${x - 3.6}" y="${yb - 3.6}" width="7.2" height="7.2" fill="#f59e0b" stroke="var(--surface)" stroke-width="1"><title>${esc(`B ${r.year}: ${isIdx ? fmtI(vB) + ' (2015=100)' : fmtN(vB) + ' AIHs (occ. MG)'}`)}</title></rect>`);
              }
              if (r.cPre) {
                const yz = yOf(0);
                parts.push(`<circle class="comp-zero-dot" cx="${x}" cy="${yz}" r="3.6" fill="var(--surface)" stroke="#94a3b8" stroke-width="1.5"><title>${esc(`C ${r.year}: 0 (${isEn ? 'structural pre-pandemic zero' : 'zero estrutural pré-pandemia'})`)}</title></circle>`);
              } else if (vC !== null) {
                const yc = yOf(vC);
                parts.push(`<polygon class="comp-dot-c" points="${x},${yc - 4.8} ${x + 4.8},${yc} ${x},${yc + 4.8} ${x - 4.8},${yc}" fill="#10b981" stroke="var(--surface)" stroke-width="1"><title>${esc(`C ${r.year}: ${isIdx ? fmtI(vC) + ' (2020=100)' : fmtN(vC) + ' AIHs (occ. MG)'}`)}</title></polygon>`);
              }
              if (vA !== null) {
                const ya = yOf(vA);
                parts.push(`<circle class="comp-dot-a" cx="${x}" cy="${ya}" r="4" fill="#818cf8" stroke="var(--surface)" stroke-width="1"><title>${esc(`A ${r.year}: ${isIdx ? fmtI(vA) + ' (2015=100)' : fmtN(vA) + ' AIHs (res. MOC)'}`)}</title></circle>`);
              }
              return parts.join('');
            }).join('')}
          </svg>
        </div>

        <p class="r3-mini-legend" style="margin:0;">
          <span>${esc(cZeroNote)}</span>
          <span>${isEn ? 'Year ticks: ’15 = 2015 … ’25 = 2025 (2025-10..12 prov.).' : 'Eixo X: ’15 = 2015 … ’25 = 2025 (2025-10..12 prov.).'}</span>
        </p>

        <div class="ws-comp-legend">
          <button type="button" class="ws-comp-chip" data-ws-route="research/niche-mental-health">
            <svg class="ws-comp-swatch-svg" width="28" height="12" viewBox="0 0 28 12" aria-hidden="true"><line x1="0" y1="6" x2="28" y2="6" stroke="#818cf8" stroke-width="2.6"/><circle cx="14" cy="6" r="3.5" fill="#818cf8"/></svg>
            <span><strong>A · ${isEn ? 'Mental Health' : 'Saúde Mental'}</strong><br/><span class="muted">${isEn ? 'Montes Claros res. (314330) · 715 AIHs' : 'Res. Montes Claros (314330) · 715 AIHs'}${isIdx ? ' · base 2015=100' : ''}</span></span>
          </button>
          <button type="button" class="ws-comp-chip" data-ws-route="research/niche-scorpionism">
            <svg class="ws-comp-swatch-svg" width="28" height="12" viewBox="0 0 28 12" aria-hidden="true"><line x1="0" y1="6" x2="28" y2="6" stroke="#f59e0b" stroke-width="2.4" stroke-dasharray="6 3"/><rect x="10.5" y="2.5" width="7" height="7" fill="#f59e0b"/></svg>
            <span><strong>B · ${isEn ? 'Scorpionism' : 'Escorpionismo'}</strong><br/><span class="muted">${isEn ? 'MG occ. (T63.2) · 5,515 AIHs' : 'Ocorr. MG (T63.2) · 5.515 AIHs'}${isIdx ? ' · base 2015=100' : ''}</span></span>
          </button>
          <button type="button" class="ws-comp-chip" data-ws-route="research/niche-covid19">
            <svg class="ws-comp-swatch-svg" width="28" height="12" viewBox="0 0 28 12" aria-hidden="true"><line x1="0" y1="6" x2="28" y2="6" stroke="#10b981" stroke-width="2.4" stroke-dasharray="2.5 2.5"/><polygon points="14,1.5 18.5,6 14,10.5 9.5,6" fill="#10b981"/></svg>
            <span><strong>C · COVID-19</strong><br/><span class="muted">${isEn ? 'MG occ. (B34.2) · 3,992 AIHs' : 'Ocorr. MG (B34.2) · 3.992 AIHs'}${isIdx ? ' · base 2020=100' : ''}</span></span>
          </button>
        </div>

        <details class="subcard">
          <summary style="cursor:pointer; font-weight:700; font-size:12.5px;">${isEn ? 'Equivalent Accessible Comparative Table (2015–2025 · 11 years · A/B/C)' : 'Tabela Acessível Equivalente Comparativa (2015–2025 · 11 anos · A/B/C)'}</summary>
          <div class="table-wrap" style="margin-top:8px; overflow-x:auto;">
            <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
              <thead>
                <tr>
                  <th style="text-align:left; padding:4px 6px;">${isEn ? 'Year' : 'Ano'}</th>
                  <th style="text-align:right; padding:4px 6px;">${isEn ? 'A (res. MOC)' : 'A (res. MOC)'}</th>
                  <th style="text-align:right; padding:4px 6px;">${isEn ? 'A idx (2015=100)' : 'A índ. (2015=100)'}</th>
                  <th style="text-align:right; padding:4px 6px;">${isEn ? 'B (occ. MG)' : 'B (ocor. MG)'}</th>
                  <th style="text-align:right; padding:4px 6px;">${isEn ? 'B idx (2015=100)' : 'B índ. (2015=100)'}</th>
                  <th style="text-align:right; padding:4px 6px;">${isEn ? 'C (occ. MG)' : 'C (ocor. MG)'}</th>
                  <th style="text-align:right; padding:4px 6px;">${isEn ? 'C idx (2020=100)' : 'C índ. (2020=100)'}</th>
                  <th style="text-align:left; padding:4px 6px;">${isEn ? 'Note' : 'Nota'}</th>
                </tr>
              </thead>
              <tbody>
                ${rows.map(r => `
                  <tr>
                    <td class="mono" style="padding:4px 6px;">${esc(r.year)}</td>
                    <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtN(r.aAbs))}</td>
                    <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtI(r.aIdx))}</td>
                    <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtN(r.bAbs))}</td>
                    <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtI(r.bIdx))}</td>
                    <td class="mono" style="text-align:right; padding:4px 6px;">${r.cPre ? '0' : esc(fmtN(r.cAbs))}</td>
                    <td class="mono" style="text-align:right; padding:4px 6px;">${r.cPre ? '—' : esc(fmtI(r.cIdx))}</td>
                    <td style="padding:4px 6px;">${r.cPre
                      ? (isEn ? 'C: pre-pandemic structural 0' : 'C: 0 estrutural pré-pandemia')
                      : (r.year === '2025' ? (isEn ? '2025-10..12 prov.' : '2025-10..12 prov.') : (isEn ? 'Reconciled' : 'Reconciliado'))}</td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>
        </details>
      </section>
    `;
  }

  function renderChartsGalleryHtml(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    const series = m.annualMonthlySeries || [];
    const safeNum = x => {
      if (x === '<5' || x === 'suppr.' || x === 'supr.' || x == null || x === '') return 0;
      const n = Number(x);
      return Number.isFinite(n) ? n : 0;
    };
    const vals = series.filter(r => r.status === 'VALIDATED').map(r => safeNum(r[customMonthlyMetric]));
    const maxM = Math.max(1, ...vals);
    const maxAllAge = Math.max(1, ...AGE_ORDER.map(a => safeNum(m.annualAgeTotalsAll[a])));
    const maxCapVAge = Math.max(1, ...AGE_ORDER.map(a => safeNum((m.annualAgeTotalsCapV || {})[a])));
    const subgroups = m.annualSubgroups || [];
    const depSub = subgroups.find(s => s.subgroupKey === 'depressive_episodes');
    const annualDep = (depSub && typeof depSub.total === 'number') ? depSub.total : 55;
    const loc = isEn ? 'en-US' : 'pt-BR';
    const topCats = (((m.highlights || {}).overall_chapter_v_ranking || {}).categories_3char || []).slice(0, 6);
    const maxCat = Math.max(1, ...topCats.map(c => safeNum(c.count)));
    const sec = m.annualSecondary || {};
    const secNonPrin = Math.max(1, Number(sec.total_non_chapter_v_primary_aihs || 5166));
    const xh = m.annualSelfHarm || {};
    const losCohorts = m.annualLosCohorts || {};
    const losSubs = m.annualLosSubgroups || [];
    const losRows = [
      { ...losCohorts.all_accepted_aihs, barCls: 'bar-indigo' },
      { ...losCohorts.principal_chapter_v, barCls: 'bar-cyan' },
      { ...(losSubs.find(s => s.subgroupKey === 'depressive_episodes') || {}), barCls: 'bar-violet' },
      { ...(losSubs.find(s => s.subgroupKey === 'mental_behavioral_disorders') || {}), barCls: 'bar-teal' },
      { ...losCohorts.self_harm_without_chapter_v, barCls: 'bar-rose' }
    ].filter(c => c && c.mean_days !== null && c.mean_days !== undefined);
    const maxLos = Math.max(1, ...losRows.map(r => Number(r.mean_days || 0)));
    const metricLabels = {
      chapter_v_aihs: isEn ? 'Chapter V (F00–F99)' : 'Capítulo V (F00–F99)',
      depressive_episodes: isEn ? 'Depressive (F32–F33)' : 'Depressivos (F32–F33)',
      accepted_aihs: isEn ? 'All Pediatric (0–17)' : 'Total Pediátrico (0–17)'
    };

    return `
      <div style="display:flex; flex-direction:column; gap:14px;">
        ${renderComparativeAbcCard(ctx)}
        <div class="q-card">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
            <div>
              <h3>${isEn ? '1. Monthly Evolution & Annual Closure (2024)' : '1. Evolução Mensal & Fechamento Anual (2024)'}</h3>
              <p class="muted">${isEn ? 'Peak Chapter V months: Aug & Dec tied (13 AIHs each, emerald). Overall pediatric peak: May (536).' : 'Picos do Capítulo V: Ago e Dez empatados (13 AIHs cada, em verde). Pico geral 0–17: Mai (536).'}</p>
            </div>
            <div class="btn-row">
              ${['chapter_v_aihs', 'depressive_episodes', 'accepted_aihs'].map(k => `<button type="button" class="filter-btn ${customMonthlyMetric === k ? 'active' : ''}" data-ws-monthly="${k}">${esc(metricLabels[k])}</button>`).join('')}
            </div>
          </div>
          ${chartMetaBarHtml(esc, isEn, {
            population: isEn ? 'Montes Claros/MG residents treated in MG (314330) · 0–17y' : 'Residentes de Montes Claros/MG tratados em MG (314330) · 0–17 anos',
            period: isEn ? `${m.annualYear}-01 .. ${m.annualYear}-12 (12/12 validated)` : `${m.annualYear}-01 .. ${m.annualYear}-12 (12/12 validadas)`,
            unit: isEn ? 'AIHs (unique N_AIH)' : 'AIHs (N_AIH único)',
            denominator: customMonthlyMetric === 'accepted_aihs'
              ? `${m.annualAccepted.toLocaleString(loc)} AIHs (0–17)`
              : (customMonthlyMetric === 'depressive_episodes'
                ? `${annualDep.toLocaleString(loc)} F32–F33 AIHs`
                : `${m.annualCapV.toLocaleString(loc)} Cap. V AIHs`)
          })}
          <div class="month-chart-mini" role="img" aria-label="${isEn ? 'Monthly pediatric 2024 cohort chart' : 'Gráfico mensal da coorte pediátrica 2024'}">
            ${series.map((row, _i, arr) => {
              const rawVal = row[customMonthlyMetric];
              const isSupprLabel = rawVal === 'suppr.' || rawVal === 'supr.';
              const isLt5Label = rawVal === '<5';
              const v = safeNum(rawVal);
              const anyRowSup = arr.some(r => {
                const rv = r[customMonthlyMetric];
                return rv === 'suppr.' || rv === 'supr.' || rv === '<5' || (safeNum(rv) > 0 && safeNum(rv) < 5);
              });
              const isSup = isSupprLabel || isLt5Label || (v > 0 && v < 5) || (anyRowSup && v === 0);
              const vDisp = isSupprLabel ? (isEn ? 'suppr.' : 'supr.') : (isSup ? '<5' : String(v));
              const h = isSup ? 0 : (row.status === 'VALIDATED' ? Math.max(8, Math.round((v / maxM) * 100)) : 6);
              const isPeak = !isSup && row.status === 'VALIDATED' && v === maxM;
              return `
                <div class="month-mini-col" title="${esc(row.competency)}: ${esc(vDisp)} AIHs">
                  <span class="mono" style="font-size:10.5px; font-weight:700; color:${isPeak ? 'var(--viz-emerald)' : (isSup ? 'var(--muted)' : 'var(--text)')};">${esc(vDisp)}</span>
                  <div class="month-mini-track">${isSup ? `<div class="r3-suppressed-col" role="img" aria-label="${isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)'}"></div>` : `<div class="month-mini-bar ${isPeak ? 'peak' : ''}" style="height:${h}%;"></div>`}</div>
                  <span class="month-mini-lbl mono">${esc(isEn ? row.shortEn : row.shortPt)}</span>
                </div>
              `;
            }).join('')}
          </div>
          <p class="r3-mini-legend"><span><span class="r3-mini-swatch" aria-hidden="true"></span>${isEn ? 'Hatched band = suppressed to protect small cells (<5 = 0–4; no magnitude shown).' : 'Faixa hachurada = suprimido para proteger pequenas células (<5 = 0–4; sem magnitude).'}</span><span>${isEn ? 'Emerald bar = peak month.' : 'Barra verde = mês de pico.'}</span></p>
        </div>

        <div class="grid-2">
          <div class="q-card">
            <h3>${isEn ? '2. Age Spectrum: General 0–17 vs. Chapter V' : '2. Espectro Etário: Geral 0–17 vs. Capítulo V'}</h3>
            <p class="muted">${isEn ? 'Infants (<1y) lead overall hospital admissions (34.2%), while ages 15–17 represent 64.3% of principal Chapter V records.' : 'Menores de 1 ano lideram internações gerais (34,2%), mas adolescentes de 15–17 concentram 64,3% do Cap. V.'}</p>
            ${chartMetaBarHtml(esc, isEn, {
              population: isEn ? 'Montes Claros/MG (314330) · 0–17y' : 'Montes Claros/MG (314330) · 0–17a',
              period: '2024 (12m)',
              unit: 'AIHs',
              denominator: `n=${m.annualAccepted.toLocaleString(loc)} / n=${m.annualCapV}`
            })}
            <div style="display:flex; flex-direction:column; gap:8px;">
              ${AGE_ORDER.map((a, idx, arr) => {
                const allC = safeNum(m.annualAgeTotalsAll[a]);
                const rawCv = (m.annualAgeTotalsCapV || {})[a];
                const isSupprLabel = rawCv === 'suppr.' || rawCv === 'supr.';
                const isLt5Label = rawCv === '<5';
                const cvC = safeNum(rawCv);
                const anyAgeSup = arr.some(ak => {
                  const rv = (m.annualAgeTotalsCapV || {})[ak];
                  return rv === 'suppr.' || rv === 'supr.' || rv === '<5' || (safeNum(rv) > 0 && safeNum(rv) < 5);
                });
                const cvSup = isSupprLabel || isLt5Label || (cvC > 0 && cvC < 5) || (anyAgeSup && cvC === 0);
                const cvDisp = isSupprLabel ? (isEn ? 'suppr.' : 'supr.') : '&lt;5';
                const cvBarW = cvSup ? 0 : Math.round((cvC / maxCapVAge) * 100);
                return `
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:3px;">
                      <strong>${esc(isEn ? a : AGE_PT[a])}</strong>
                      <span class="mono">${allC.toLocaleString(isEn ? 'en-US' : 'pt-BR')} · Cap.V: ${cvSup ? `<span class="privacy-cell-suppressed">${cvDisp}</span>` : `<strong>${cvC}</strong> (${((cvC / Math.max(1, m.annualCapV)) * 100).toFixed(1)}%)`}</span>
                    </div>
                    <div class="bar-bg sm" style="margin-bottom:3px;"><div class="hbar-fill ${AGE_COLORS[idx]}" style="width:${Math.round((allC / maxAllAge) * 100)}%; opacity:0.55;"></div></div>
                    ${cvSup
                      ? `<div class="r3-suppressed-lane" role="img" aria-label="${isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)'}"><span>${isEn ? 'Suppressed — no magnitude bar shown' : 'Suprimido — sem barra de magnitude'}</span></div>`
                      : `<div class="bar-bg sm"><div class="hbar-fill ${AGE_COLORS[idx]}" style="width:${cvBarW}%;"></div></div>`}
                  </div>
                `;
              }).join('')}
            </div>
          </div>

          <div class="q-card">
            <h3>${isEn ? '3. Chapter V Subgroups & Top Categories' : '3. Subgrupos do Cap. V & Principais CID-10'}</h3>
            <p class="muted">${isEn ? 'Depressive episodes (F32–F33 = 55 AIHs, 47.8%) and F329 (20 AIHs) lead inpatient mental-health records.' : 'Episódios depressivos (F32–F33 = 55 AIHs, 47,8%) e F329 (20 AIHs) lideram as internações.'}</p>
            ${chartMetaBarHtml(esc, isEn, {
              population: isEn ? 'Montes Claros/MG (314330) · Cap. V' : 'Montes Claros/MG (314330) · Cap. V',
              period: '2024 (12m)',
              unit: 'AIHs',
              denominator: `n=${m.annualCapV}`
            })}
            <div style="display:flex; flex-direction:column; gap:7px; margin-bottom:10px;">
              ${subgroups.map((sg, _i, arr) => {
                const isSuppr = sg.total === 'suppr.' || sg.total === 'supr.';
                const isLt5 = sg.total === '<5';
                const sgNum = safeNum(sg.total);
                const anySgSup = arr.some(s => s.total === 'suppr.' || s.total === 'supr.' || s.total === '<5' || (safeNum(s.total) > 0 && safeNum(s.total) < 5));
                const sgSup = isSuppr || isLt5 || (sgNum > 0 && sgNum < 5) || (anySgSup && sgNum === 0);
                const sgDisp = isSuppr ? (isEn ? 'suppr.' : 'supr.') : (sgSup ? '<5' : String(sgNum));
                const pctTxt = (!sgSup && sg.pctOfChapterV !== null && sg.pctOfChapterV !== undefined)
                  ? ` (${isEn ? sg.pctOfChapterV : String(sg.pctOfChapterV).replace('.', ',')}%)`
                  : '';
                const barW = sgSup ? 0 : Math.round((sgNum / Math.max(1, m.annualCapV)) * 100);
                return `
                <div>
                  <div style="display:flex; justify-content:space-between; font-size:12px;">
                    <span>${esc(isEn ? sg.labelEn : sg.labelPt)}</span>
                    <strong class="mono">${esc(sgDisp)}${esc(pctTxt)}</strong>
                  </div>
                  ${sgSup
                    ? `<div class="r3-suppressed-lane" role="img" aria-label="${isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)'}"><span>${isEn ? 'Suppressed — no magnitude bar shown' : 'Suprimido — sem barra de magnitude'}</span></div>`
                    : `<div class="bar-bg sm"><div class="hbar-fill ${sg.subgroupKey === 'depressive_episodes' ? 'bar-indigo' : sg.subgroupKey === 'mood_disorders' ? 'bar-amber' : 'bar-teal'}" style="width:${barW}%;"></div></div>`}
                </div>
              `; }).join('')}
            </div>
            <div style="border-top:1px dashed var(--border); padding-top:8px; display:flex; flex-direction:column; gap:6px;">
              ${topCats.slice(0, 4).map((c, _i, arr) => {
                const isSuppr = c.count === 'suppr.' || c.count === 'supr.';
                const isLt5 = c.count === '<5';
                const cNum = safeNum(c.count);
                const anyCatSup = arr.some(cc => cc.count === 'suppr.' || cc.count === 'supr.' || cc.count === '<5' || (safeNum(cc.count) > 0 && safeNum(cc.count) < 5));
                const cSup = isSuppr || isLt5 || (cNum > 0 && cNum < 5) || (anyCatSup && cNum === 0);
                const cDisp = isSuppr ? (isEn ? 'suppr.' : 'supr.') : (cSup ? '<5' : String(cNum));
                const cPct = (!cSup && c.pct !== null && c.pct !== undefined)
                  ? ` (${isEn ? c.pct : String(c.pct).replace('.', ',')}%)`
                  : '';
                const cW = cSup ? 0 : Math.round((cNum / maxCat) * 100);
                const isF01Alert = /^F0[0-3]/i.test(String(c.code || ''));
                const alertHtml = isF01Alert
                  ? ` <span class="badge badge-warning" style="font-size:10px; padding:1px 6px;" title="${esc(isEn ? 'Age-diagnosis coding alert: F012 dementia billed in adolescents' : 'Alerta de codificação etária: demência F012 em adolescentes')}">⚠ ${isEn ? 'Coding alert (INCONSISTENCIA_PROVAVEL)' : 'Alerta codificação (INCONSISTENCIA_PROVAVEL)'}</span>`
                  : '';
                return `
                <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; font-size:12px;">
                  <span><strong class="mono" style="color:var(--viz-cyan);">${esc(c.code)}</strong> · ${esc(isEn ? c.descEn : c.descPt)}${alertHtml}</span>
                  <span class="mono" style="white-space:nowrap;">${esc(cDisp)}${esc(cPct)}</span>
                </div>
                ${cSup
                  ? `<div class="r3-suppressed-lane" role="img" aria-label="${isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)'}"><span>${isEn ? 'Suppressed — no magnitude bar shown' : 'Suprimido — sem barra de magnitude'}</span></div>`
                  : `<div class="bar-bg sm"><div class="hbar-fill bar-cyan" style="width:${cW}%;"></div></div>`}
              `; }).join('')}
            </div>
          </div>
        </div>

        <div class="grid-2">
          <div class="q-card">
            <h3>${isEn ? '4. Secondary Cap. V & Independent X60–X84' : '4. Cap. V Secundário & Dimensão X60–X84'}</h3>
            <p class="muted">${isEn ? 'Two independent layers (never summed): (a) in the 2024 slice, secondary Chapter V across DIAGSEC1..9 is masked as <5 (0–4, zero included) with complementary suppression on its neighbor (0 verified across the 2015–2025 full period); (b) pediatric X60–X84 secondary layer is masked as <5 (0–4, zero included) for child privacy and never equated to suicide attempt.' : 'Duas camadas independentes (não somáveis): (a) no recorte de 2024, o Cap. V secundário em DIAGSEC1..9 aparece como <5 (0–4, zero incluído) com supressão complementar no vizinho (0 verificado no período completo 2015–2025); (b) a camada pediátrica X60–X84 secundária aparece como <5 (0–4, zero incluído) para proteção infantil e nunca é equiparada a tentativa de suicídio.'}</p>
            ${chartMetaBarHtml(esc, isEn, {
              population: isEn ? 'Montes Claros/MG (314330) · Non-Cap.V & 0–17y' : 'Montes Claros/MG (314330) · Não-Cap.V e 0–17 anos',
              period: '2024',
              unit: isEn ? 'Unique AIHs' : 'AIHs únicas',
              denominator: `n=${secNonPrin.toLocaleString(loc)} / n=${m.annualAccepted.toLocaleString(loc)}`
            })}
            ${(() => {
              const supAria = isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)';
              const supTxt = isEn ? 'Suppressed — no magnitude bar shown' : 'Suprimido — sem barra de magnitude';
              const laneHtml = `<div class="r3-suppressed-lane" role="img" aria-label="${supAria}"><span>${supTxt}</span></div>`;
              const isSupCell = raw => {
                const n = safeNum(raw);
                return raw === '<5' || raw === 'suppr.' || raw === 'supr.' || (n > 0 && n < 5);
              };
              const fmtSupBadge = raw => `<span class="privacy-cell-suppressed">${raw === 'suppr.' || raw === 'supr.' ? (isEn ? 'suppr.' : 'supr.') : '&lt;5'}</span>`;
              const rawS = sec.secondary_chapter_v_aih_count;
              const supS = isSupCell(rawS);
              const rawO = sec.secondary_non_chapter_v_count;
              const supO = isSupCell(rawO);
              const rawX = xh.total_self_harm_aihs;
              const supX = isSupCell(rawX);
              const nS = safeNum(rawS);
              const nO = safeNum(rawO);
              const nX = safeNum(rawX);
              return `
            <div style="display:flex; flex-direction:column; gap:8px;">
              <div>
                <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Secondary Cap. V (F00–F99)' : 'Cap. V Secundário'}</span>${supS ? fmtSupBadge(rawS) : `<strong class="mono">${nS}</strong>`}</div>
                ${supS ? laneHtml : `<div class="bar-bg sm"><div class="hbar-fill bar-violet" style="width:${Math.round((nS / secNonPrin) * 100)}%;"></div></div>`}
              </div>
              <div>
                <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Other non-Cap. V secondary' : 'Outros diagn. secundários'}</span>${supO ? fmtSupBadge(rawO) : `<strong class="mono">${nO}</strong>`}</div>
                ${supO ? laneHtml : `<div class="bar-bg sm"><div class="hbar-fill bar-teal" style="width:${Math.round((nO / secNonPrin) * 100)}%;"></div></div>`}
              </div>
              <div>
                <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Independent X60–X84 (Group B)' : 'X60–X84 Separado (Grupo B)'}</span>${supX ? fmtSupBadge(rawX) : `<strong class="mono" style="color:var(--viz-rose);">${nX}</strong>`}</div>
                ${supX ? laneHtml : `<div class="bar-bg sm"><div class="hbar-fill bar-rose" style="width:${Math.min(100, Math.round((nX / Math.max(1, m.annualAccepted)) * 100))}%;"></div></div>`}
              </div>
            </div>
            <p class="r3-mini-legend"><span><span class="r3-mini-swatch" aria-hidden="true"></span>${isEn ? 'Hatched lane = suppressed (<5 = 0–4; no magnitude shown).' : 'Faixa hachurada = suprimido (<5 = 0–4; sem magnitude).'}</span></p>`;
            })()}
          </div>

          <div class="q-card">
            <h3>${isEn ? '5. Length of Hospital Stay (DIAS_PERM)' : '5. Tempo de Permanência (DIAS_PERM)'}</h3>
            <p class="muted">${isEn ? '100% populated across 5,281 accepted AIHs (0 missing; 961 same-day 0-day stays preserved cleanly).' : '100% preenchido nas 5.281 AIHs aceitas (0 ausentes; 961 altas de 0 dia preservadas).'}</p>
            ${chartMetaBarHtml(esc, isEn, {
              population: isEn ? 'Montes Claros/MG (314330) · 0–17y' : 'Montes Claros/MG (314330) · 0–17 anos',
              period: isEn ? '2024 (12m)' : '2024 (12 meses)',
              unit: isEn ? 'Stay days (DIAS_PERM)' : 'Dias de permanência (DIAS_PERM)',
              denominator: isEn
                ? `${m.annualAccepted.toLocaleString(loc)} / ${m.annualAccepted.toLocaleString(loc)} valid`
                : `${m.annualAccepted.toLocaleString(loc)} / ${m.annualAccepted.toLocaleString(loc)} válidas`
            })}
            <div style="display:flex; flex-direction:column; gap:8px;">
              ${losRows.map(c => {
                const fmtLosD = v => (v === null || v === undefined ? 'N/A' : (isEn ? String(v) : String(v).replace('.', ',')));
                const nValidLos = Number(c.valid_los_count ?? 0).toLocaleString(loc);
                return `
                <div>
                  <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:2px;">
                    <span>${esc(isEn ? c.labelEn : c.labelPt)} (n=${esc(nValidLos)})</span>
                    <span class="mono"><strong>${esc(fmtLosD(c.mean_days))}d</strong> (${isEn ? 'med' : 'med'} ${esc(fmtLosD(c.median_days))}d)</span>
                  </div>
                  <div class="bar-bg sm"><div class="hbar-fill ${c.barCls}" style="width:${Math.round((Number(c.mean_days || 0) / maxLos) * 100)}%;"></div></div>
                </div>`;
              }).join('')}
            </div>
          </div>
        </div>

        ${(() => {
          const plaus = m.annualPlausibility || {};
          const surv = m.annualSurveillance || {};
          const comp = surv.diagsec_completeness || {};
          const dispMaskedCount = (raw, hasSupNeighbor) => {
            if (raw === 'suppr.' || raw === 'supr.') return isEn ? 'suppr.' : 'supr.';
            if (raw === '<5') return '<5';
            const n = safeNum(raw);
            return ((n > 0 && n < 5) || (hasSupNeighbor && n === 0)) ? '<5' : n.toLocaleString(loc);
          };
          const rawUiY = (surv.undetermined_intent_y10_y34 || {}).total_aihs;
          const uiY = safeNum(rawUiY);
          const rawDpT = (surv.drug_poisoning_t36_t50 || {}).total_aihs;
          const dpT = safeNum(rawDpT);
          const t63Excl = safeNum((surv.drug_poisoning_t36_t50 || {}).excluded_animal_venom_t63_count);
          const rawFlagged = plaus.total_flagged_count;
          const rawAnom = plaus.anomaly_count;
          const rawRev = plaus.review_required_count;
          const flaggedN = safeNum(rawFlagged);
          const fmtCompPct = v => (v === null || v === undefined || Number.isNaN(Number(v)))
            ? (isEn ? 'suppr.' : 'supr.')
            : `${isEn ? Number(v).toFixed(1) : Number(v).toFixed(1).replace('.', ',')}%`;
          const isSupVal = raw => {
            if (raw === '<5' || raw === 'suppr.' || raw === 'supr.') return true;
            const n = safeNum(raw);
            return n > 0 && n < 5;
          };
          const supAria6 = isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)';
          const supTxt6 = isEn ? 'Suppressed — no magnitude bar shown' : 'Suprimido — sem barra de magnitude';
          const supDpT = isSupVal(rawDpT);
          const supUiY = isSupVal(rawUiY);
          const supFlagged = isSupVal(rawFlagged);
          const bars = [
            {
              lbl: isEn ? 'DIAGSEC1 Completeness (all 0–17)' : 'Completude DIAGSEC1 (geral 0–17)',
              valTxt: `${dispMaskedCount(comp.diagsec1_filled)}/${dispMaskedCount(comp.total_aihs ?? 5281)} (${fmtCompPct(comp.diagsec1_pct)})`,
              sup: isSupVal(comp.diagsec1_filled) || comp.diagsec1_pct === null || comp.diagsec1_pct === undefined,
              pct: Math.min(100, Math.max(4, Number(comp.diagsec1_pct ?? 0))),
              cls: 'bar-cyan'
            },
            {
              lbl: isEn ? 'DIAGSEC1 in Trauma/Poisoning (S/T)' : 'DIAGSEC1 em Traumas/Intoxicações (S/T)',
              valTxt: `${dispMaskedCount(comp.st_primary_with_diagsec1)}/${dispMaskedCount(comp.st_primary_total ?? 420)} (${fmtCompPct(comp.st_primary_pct)})`,
              sup: isSupVal(comp.st_primary_with_diagsec1) || comp.st_primary_pct === null || comp.st_primary_pct === undefined,
              pct: Math.min(100, Math.max(4, Number(comp.st_primary_pct ?? 0))),
              cls: 'bar-teal'
            },
            {
              lbl: isEn ? `Drug Poisonings T36–T50 (excl. ${t63Excl} T63 venom)` : `Intoxicações Medicamentosas T36–T50 (excl. ${t63Excl} T63 peçonha)`,
              valTxt: `${dispMaskedCount(rawDpT)} AIHs`,
              sup: supDpT,
              pct: supDpT ? 0 : Math.min(100, Math.max(8, Math.round((dpT / 20) * 100))),
              cls: 'bar-indigo'
            },
            {
              lbl: isEn ? 'Undetermined Intent Y10–Y34' : 'Intenção Indeterminada Y10–Y34',
              valTxt: `${dispMaskedCount(rawUiY)} AIHs`,
              sup: supUiY,
              pct: supUiY ? 0 : Math.min(100, Math.max(6, Math.round((uiY / 20) * 100))),
              cls: 'bar-violet'
            },
            {
              lbl: isEn ? 'Clinical-Age Plausibility Alerts' : 'Alertas de Plausibilidade Clínico-Etária',
              valTxt: `${dispMaskedCount(rawFlagged)} (${dispMaskedCount(rawAnom)} HIGH · ${dispMaskedCount(rawRev)} REV)`,
              sup: supFlagged,
              pct: supFlagged ? 0 : Math.min(100, Math.max(6, Math.round((flaggedN / 20) * 100))),
              cls: 'bar-amber'
            }
          ];
          return `
            <div class="q-card">
              <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
                <div>
                  <h3>${isEn ? '6. Secondary Surveillance, DIAGSEC Completeness & Plausibility' : '6. Vigilância Secundária, Completude DIAGSEC & Plausibilidade'}</h3>
                  <p class="muted">${isEn ? 'Hospital coding limits (DIAGSEC2..9 = 0%) plus separate Y10–Y34, T36–T50, and clinical-age anomaly flags without deleting raw records.' : 'Limites de preenchimento (DIAGSEC2..9 = 0%) somados às camadas separadas Y10–Y34, T36–T50 e alertas etários sem remoção silenciosa.'}</p>
                </div>
                <button type="button" class="btn-primary" data-ws-route="research/epidemiology">${isEn ? 'Open Research Filter & Evidence →' : 'Abrir Filtro & Auditoria →'}</button>
              </div>
              ${chartMetaBarHtml(esc, isEn, {
                population: isEn ? 'Montes Claros/MG (314330) · 0–17y' : 'Montes Claros/MG (314330) · 0–17 anos',
                period: isEn ? `${m.annualYear} (12m)` : `${m.annualYear} (12 meses)`,
                unit: isEn ? 'Unique AIHs / Completeness %' : 'AIHs únicas / Completude %',
                denominator: `n=${m.annualAccepted.toLocaleString(loc)}`
              })}
              <div style="display:flex; flex-direction:column; gap:8px;">
                ${bars.map(b => `
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:2px;">
                      <span>${esc(b.lbl)}</span>
                      <strong class="mono">${esc(b.valTxt)}</strong>
                    </div>
                    ${b.sup
                      ? `<div class="r3-suppressed-lane" role="img" aria-label="${supAria6}"><span>${supTxt6}</span></div>`
                      : `<div class="bar-bg sm"><div class="hbar-fill ${b.cls}" style="width:${b.pct}%;"></div></div>`}
                  </div>
                `).join('')}
              </div>
              <p class="r3-mini-legend"><span><span class="r3-mini-swatch" aria-hidden="true"></span>${isEn ? 'Hatched lane = suppressed (<5 = 0–4; no magnitude shown).' : 'Faixa hachurada = suprimido (<5 = 0–4; sem magnitude).'}</span></p>
            </div>
          `;
        })()}

        ${m.hasHistorical && (m.histYears || []).length ? (() => {
          const histYears = m.histYears || [];
          const maxYearCapV = Math.max(1, ...histYears.map(y => (typeof y.chapter_v_aihs === 'number' ? y.chapter_v_aihs : 0)));
          const histHl = m.histHighlights || {};
          const peakYr = histHl.peak_year_chapter_v || {};
          const pandList = m.histPandemic || [];
          const fact = m.histFactorial || {};
          const sexD = fact.sex_distribution || {};
          const urgD = (fact.care_urgency || {}).chapter_v || {};
          const flowD = (fact.territorial_flow || {}).chapter_v || {};
          const mortD = fact.mortality || {};
          const losBkts = (fact.los_buckets || {}).chapter_v || [];
          const maxLosBkt = Math.max(1, ...losBkts.map(b => (typeof b.count === 'number' ? b.count : 0)));
          const totHistAcc = Number((m.histRec || {}).final_validated || 46134);
          const totHistCapV = Number((m.histEpidemio && m.histEpidemio.chapter_v_by_age ? m.histEpidemio.chapter_v_by_age.total_chapter_v_primary_aihs : 715));

          return `
            <div class="grid-2">
              <div class="q-card">
                <h3>${isEn ? `7. Historical Evolution (2015–2025 · ${m.histMonthsValidated}/132 Months)` : `7. Evolução Histórica (2015–2025 · ${m.histMonthsValidated}/132 Meses)`}</h3>
                <p class="muted">${isEn ? `11-year consolidated Chapter V hospital series (n=${totHistCapV.toLocaleString(isEn ? 'en-US' : 'pt-BR')} out of ${totHistAcc.toLocaleString(isEn ? 'en-US' : 'pt-BR')} 0–17 AIHs). Peak year: ${peakYr.year || 2025} (${peakYr.chapter_v_aihs || 125} AIHs).` : `Série histórica consolidada de 11 anos do Cap. V (n=${totHistCapV.toLocaleString(isEn ? 'en-US' : 'pt-BR')} de ${totHistAcc.toLocaleString(isEn ? 'en-US' : 'pt-BR')} AIHs 0–17). Ano de pico: ${peakYr.year || 2025} (${peakYr.chapter_v_aihs || 125} AIHs).`}</p>
                ${chartMetaBarHtml(esc, isEn, {
                  population: isEn ? 'Montes Claros/MG (314330) · 0–17y' : 'Montes Claros/MG (314330) · 0–17 anos',
                  period: isEn ? '2015–2025 (132m)' : '2015–2025 (132 meses)',
                  unit: isEn ? 'Chapter V AIHs / yr' : 'AIHs Cap. V / ano',
                  denominator: `n=${totHistCapV.toLocaleString(loc)} Cap.V`
                })}
                <div class="table-wrap" style="overflow-x:auto;">
                <div class="month-chart-wrap" style="grid-template-columns:repeat(11,minmax(32px,1fr)); gap:4px; min-width:390px;">
                  ${histYears.map(yr => {
                    const rawV = yr.chapter_v_aihs;
                    const vNum = typeof rawV === 'number' ? rawV : Number(rawV);
                    const vIsLabel = typeof rawV === 'string' && (rawV === '<5' || rawV === 'suppr.' || rawV === 'supr.');
                    const vSup = vIsLabel || (Number.isFinite(vNum) && vNum > 0 && vNum < 5);
                    const vTxt = vSup ? (rawV === 'suppr.' || rawV === 'supr.' ? (isEn ? 'suppr.' : 'supr.') : '<5') : String(Number.isFinite(vNum) ? vNum : 0);
                    const hPct = vSup ? 0 : Math.max(8, Math.round(((Number.isFinite(vNum) ? vNum : 0) / maxYearCapV) * 100));
                    const isPeak = !vSup && Number.isFinite(vNum) && vNum === maxYearCapV;
                    return `
                      <div class="month-col" title="${yr.year}: ${vTxt} Cap. V (${yr.accepted_aihs} 0–17)">
                        <span class="month-val mono" style="font-size:10px; color:${isPeak ? 'var(--viz-emerald)' : 'var(--text)'};">${vTxt === '<5' ? '&lt;5' : esc(vTxt)}</span>
                        <div class="month-bar-area">${vSup ? `<div class="r3-suppressed-col" role="img" aria-label="${isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)'}"></div>` : `<div class="month-bar ${isPeak ? 'peak' : ''}" style="height:${hPct}%;"></div>`}</div>
                        <span class="month-lbl mono" style="font-size:10px;">${String(yr.year).slice(-2)}</span>
                      </div>
                    `;
                  }).join('')}
                </div>
                </div>
                <p class="r3-mini-legend"><span><span class="r3-mini-swatch" aria-hidden="true"></span>${isEn ? 'Hatched band = suppressed (<5 = 0–4; no magnitude shown).' : 'Faixa hachurada = suprimido (<5 = 0–4; sem magnitude).'}</span><span>${isEn ? 'Emerald bar = peak year.' : 'Barra verde = ano de pico.'}</span></p>
                ${pandList.length ? `
                  <div class="grid-3" style="margin-top:10px;">
                    ${pandList.map(p => `
                      <div class="subcard" style="padding:8px 10px;">
                        <p class="kpi-lbl" style="font-size:10.5px;">${esc(isEn ? p.labelEn : p.labelPt)}</p>
                        <p class="mono" style="margin:2px 0; font-weight:700; font-size:14px;">${(() => { const rawP = p.chapter_v_aihs; if (rawP === 'suppr.' || rawP === 'supr.') return `<span class="privacy-cell-suppressed">${isEn ? 'suppr.' : 'supr.'}</span>`; if (rawP === '<5') return '<span class="privacy-cell-suppressed">&lt;5</span>'; const n = safeNum(rawP); return (n > 0 && n < 5) ? '<span class="privacy-cell-suppressed">&lt;5</span>' : `${n} AIHs`; })()}</p>
                        <p class="muted mono" style="font-size:11px;">${isEn ? Number(p.mean_annual_cap_v || 0) : String(Number(p.mean_annual_cap_v || 0)).replace('.', ',')}/${isEn ? 'yr' : 'ano'} · ${p.chapter_v_share_pct == null ? (isEn ? 'suppr.' : 'supr.') : `${isEn ? Number(p.chapter_v_share_pct) : String(Number(p.chapter_v_share_pct)).replace('.', ',')}%`}</p>
                      </div>
                    `).join('')}
                  </div>
                ` : ''}
              </div>

              <div class="q-card">
                <h3>${isEn ? '8. Factorial Care Profile: Sex Inversion, Urgency & LOS' : '8. Perfil Fatorial: Inversão Sexual, Urgência & Permanência'}</h3>
                <p class="muted">${isEn ? 'Female share shifts from 46.5% overall to 63.1% in Chapter V and 80.9% in Depressive Episodes (F32–F33). Zero Cap. V deaths recorded.' : 'Participação feminina salta de 46,5% no geral para 63,1% no Cap. V e 80,9% em F32–F33. Zero óbitos hospitalares no Cap. V.'}</p>
                ${chartMetaBarHtml(esc, isEn, {
                  population: isEn ? 'Montes Claros/MG (314330) · 2015–2025' : 'Montes Claros/MG (314330) · 2015–2025',
                  period: isEn ? '132m Validated' : '132 meses validados',
                  unit: isEn ? '% Share & AIH counts' : '% participação e contagens AIH',
                  denominator: `n=${totHistCapV.toLocaleString(loc)} Cap.V`
                })}
                ${(() => {
                  const fmtFPct = v => (v === null || v === undefined || Number.isNaN(Number(v)))
                    ? (isEn ? 'suppr.' : 'supr.')
                    : `${isEn ? Number(v).toFixed(1) : Number(v).toFixed(1).replace('.', ',')}%`;
                  const isRetSup = (flowD.in_munic_pct === null || flowD.in_munic_pct === undefined) && (flowD.in_munic_count === 'suppr.' || flowD.in_munic_count === 'supr.' || flowD.outside_munic_count === '<5');
                  const retTxt = isRetSup ? (isEn ? 'Aggregated (suppr.)' : 'Agregada (supr.)') : fmtFPct(flowD.in_munic_pct);
                  const retW = isRetSup ? 0 : Math.max(0, Number(flowD.in_munic_pct || 0));
                  return `
                <div style="display:flex; flex-direction:column; gap:7px; margin-bottom:10px;">
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Female share · All Pediatric (0–17)' : 'Sexo Feminino · Geral Pediátrico'}</span><strong class="mono">${fmtFPct((sexD.all_pediatric || {}).female_pct)}</strong></div>
                    <div class="bar-bg sm"><div class="hbar-fill bar-cyan" style="width:${Number((sexD.all_pediatric || {}).female_pct || 0)}%;"></div></div>
                  </div>
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Female share · Chapter V (F00–F99)' : 'Sexo Feminino · Capítulo V'}</span><strong class="mono">${fmtFPct((sexD.chapter_v || {}).female_pct)}</strong></div>
                    <div class="bar-bg sm"><div class="hbar-fill bar-indigo" style="width:${Number((sexD.chapter_v || {}).female_pct || 0)}%;"></div></div>
                  </div>
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Female share · Depressive (F32–F33)' : 'Sexo Feminino · Depressivos (F32–F33)'}</span><strong class="mono">${fmtFPct((sexD.depressive_f32_f33 || {}).female_pct)}</strong></div>
                    <div class="bar-bg sm"><div class="hbar-fill bar-rose" style="width:${Number((sexD.depressive_f32_f33 || {}).female_pct || 0)}%;"></div></div>
                  </div>
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Urgency Care (CAR_INT=02) · Cap. V' : 'Atendimento de Urgência (CAR_INT=02)'}</span><strong class="mono">${fmtFPct(urgD.urgency_pct)}</strong></div>
                    <div class="bar-bg sm"><div class="hbar-fill bar-amber" style="width:${Number(urgD.urgency_pct || 0)}%;"></div></div>
                  </div>
                  <div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;"><span>${isEn ? 'Local Hospital Retention (MUNIC_MOV=314330)' : 'Retenção Local em Montes Claros (314330)'}</span><strong class="mono">${esc(retTxt)}</strong></div>
                    ${isRetSup
                      ? `<div class="r3-suppressed-lane" role="img" aria-label="${isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)'}"><span>${isEn ? 'Suppressed — no magnitude bar shown' : 'Suprimido — sem barra de magnitude'}</span></div>`
                      : `<div class="bar-bg sm"><div class="hbar-fill bar-emerald" style="width:${retW}%;"></div></div>`}
                  </div>
                </div>
                <div style="border-top:1px dashed var(--border); padding-top:8px; display:flex; flex-wrap:wrap; gap:6px;">
                  ${losBkts.map(b => {
                    const bCnt = (b.count === '<5' || b.count === 'suppr.' || b.count === 'supr.') ? (b.count === '<5' ? '<5' : (isEn ? 'suppr.' : 'supr.')) : b.count;
                    const bPct = b.pct == null ? (isEn ? 'suppr.' : 'supr.') : `${isEn ? Number(b.pct).toFixed(1) : Number(b.pct).toFixed(1).replace('.', ',')}%`;
                    return `<span class="badge badge-muted mono">${esc(b.bucket)}: ${esc(String(bCnt))} (${esc(bPct)})</span>`;
                  }).join('')}
                  <span class="badge badge-success mono">${isEn ? 'Cap. V Deaths' : 'Óbitos Cap.V'}: ${Number(mortD.chapter_v_deaths || 0)} (${fmtFPct(mortD.chapter_v_rate_pct)})</span>
                </div>`;
                })()}
              </div>
            </div>
          `;
        })() : ''}
      </div>
    `;
  }

  function renderExecutiveSixQSummary(ctx, modeKey) {
    const { isEn, escapeHtml: esc } = ctx;
    const isCid = modeKey === 'icd10-classification';
    const cards = isCid ? [
      [isEn ? 'What is it?' : 'O que é?', isEn ? 'Complete 11-block ICD-10 Chapter V (F00–F99) semantic inventory across 2015–2025 with 4-band clinical age plausibility and F01 forensic auditing.' : 'Inventário semântico completo dos 11 blocos do Capítulo V da CID-10 (F00–F99) em 2015–2025, com plausibilidade etária em 4 faixas e auditoria forense F01.'],
      [isEn ? 'What is it for?' : 'Para que serve?', isEn ? 'Prevents misinterpretation of billing anomalies (such as F012 dementia in teenagers) as real clinical prevalence while protecting children and adolescents (0–17) under LGPD Art. 14.' : 'Evita que anomalias de faturamento (como demência vascular F012 em adolescentes) sejam lidas como prevalência clínica real, protegendo crianças e adolescentes (0–17) sob a LGPD Art. 14.'],
      [isEn ? 'Why does it exist?' : 'Por que existe?', isEn ? 'Administrative SIH/SUS coding combines authentic clinical admissions with hospital ICD-10/SIGTAP mismatches that must be flagged, not deleted silently.' : 'A codificação administrativa do SIH/SUS mistura internações clínicas reais com divergências CID-10/SIGTAP que exigem triagem rastreável, sem exclusão silenciosa.'],
      [isEn ? 'Who executes it?' : 'Quem executa?', isEn ? 'Python modules src/cid10_semantic.py and src/privacy_filter.py automatically inside every Extraction Harness sync and QA suite run.' : 'Módulos Python src/cid10_semantic.py e src/privacy_filter.py executados automaticamente a cada sincronização do Extraction Harness e suíte Pytest.'],
      [isEn ? 'How does it work?' : 'Como funciona?', isEn ? 'Normalizes DIAG_PRINC/DIAGSEC1–9, maps 11 WHO blocks × 4 pediatric bands, tags COMPATIVEL/ATIPICO/INCONSISTENCIA_PROVAVEL, and suppresses cells 0–4 (<5, zero included beside suppressed neighbors).' : 'Normaliza DIAG_PRINC/DIAGSEC1–9, cruza 11 blocos OMS × 4 faixas etárias, classifica a plausibilidade e suprime células de 0 a 4 (<5, incluindo zero junto a vizinho suprimido) na camada pública.'],
      [isEn ? 'What output is produced?' : 'Qual é o produto gerado?', isEn ? 'Privacy-safe aggregated matrices, F01–SIGTAP cross-audit tables, unit-of-analysis reconciliation (AIH vs. IDENT), and auditable Markdown/JSON reports.' : 'Matrizes agregadas seguras, auditoria F01–SIGTAP, separação explícita da unidade de análise (AIH vs. IDENT) e relatórios Markdown/JSON auditáveis.']
    ] : [
      [isEn ? 'What is it?' : 'O que é?', isEn ? 'An open Healthcare Data Engineering & Epidemiology platform turning Brazilian SUS hospital microdata (RD*.dbc) into reconciled analytical evidence.' : 'Plataforma aberta de Engenharia de Dados e Epidemiologia que converte microdados hospitalares públicos do SUS (RD*.dbc) em evidência analítica reconciliada.'],
      [isEn ? 'What is it for?' : 'Para que serve?', isEn ? 'Supports public health researchers, students, and managers exploring pediatric mental health hospital admissions (ages 0–17) in Montes Claros, MG.' : 'Apoia pesquisadores, estudantes e gestores na leitura transparente de internações por saúde mental infantojuvenil (0 a 17 anos) em Montes Claros, MG.'],
      [isEn ? 'Why does it exist?' : 'Por que existe?', isEn ? 'Raw DATASUS DBC files lack direct statistical readiness, mix territorial/age encodings, and risk re-identification without child and adolescent (0–17) privacy controls.' : 'Arquivos DBC brutos do DATASUS exigem engenharia prévia (COD_IDADE, MUNIC_RES, SQLite) e blindagem rigorosa da privacidade infantojuvenil (0–17) antes da leitura.'],
      [isEn ? 'Who executes it?' : 'Quem executa?', isEn ? 'Independent project engineered by Gabriel Gomes da Silva (Nursing Technician & Systems Analysis Student) via Python, SQL, and Pytest.' : 'Projeto independente desenvolvido por Gabriel Gomes da Silva (Técnico em Enfermagem e graduando em ADS) via Python, SQL e suíte Pytest.'],
      [isEn ? 'How does it work?' : 'Como funciona?', isEn ? 'Controlled Extraction Harness validates SHA-256, filters Montes Claros 0–17 AIHs, loads the SQLite Star Schema, and runs semantic + privacy filters.' : 'O Extraction Harness valida SHA-256, filtra AIHs de Montes Claros (0 a 17 anos), alimenta o Star Schema SQLite e aplica filtros semânticos e de privacidade.'],
      [isEn ? 'What output is produced?' : 'Qual é o produto gerado?', isEn ? 'Verified 2015–2025 series (46,134 AIHs), privacy-shielded public dashboard, Power BI semantic specs (bi/), and SHA-256 integrity manifests.' : 'Série verificada de 2015–2025 (46.134 AIHs), painel público anonimizado com supressão <5, pacote semântico Power BI (bi/) e manifestos SHA-256.']
    ];
    return `
      <div class="exec-sixq-grid" style="margin:14px 0;">
        ${cards.map(([lbl, body], i) => `
          <article class="exec-sixq-item">
            <div class="ws-num-head">
              <span class="ws-num-badge">${String(i + 1).padStart(2, '0')}</span>
              <span class="exec-sixq-label">${esc(lbl)}</span>
            </div>
            <p class="exec-sixq-body">${esc(body)}</p>
          </article>
        `).join('')}
      </div>
    `;
  }

  function renderSemanticCid10Html(ctx, m) {
    const { isEn, escapeHtml: esc } = ctx;
    const sem = (m.hasHistorical && Object.keys(m.histSemantic || {}).length) ? m.histSemantic : (m.annualSemantic || {});
    const pg = m.privacyGov || {};
    const blocks = Array.isArray(sem.blocks_summary) ? sem.blocks_summary : [];
    const plausMap = sem.plausibility_levels_summary || {};
    const xPlaus = sem.x60_x84_plausibility_summary || {};
    const rulesCatalog = Array.isArray(sem.rules_catalog) ? sem.rules_catalog : [];
    const f01 = sem.f01_audit || {};
    const cooc = sem.cooccurrence || {};
    const unit = sem.unit_of_analysis || {};
    const bands = ['0-4', '5-9', '10-14', '15-17'];
    const totalCapV = Number(sem.chapter_v_total || 0);
    const invalidCount = Object.keys(sem.invalid_f_codes || {}).length;
    const scopeLabel = m.hasHistorical ? `2015–2025 (${m.histMonthsValidated || 132}/132m)` : `${m.annualYear || 2024} (12m)`;

    function fmtCell(cellOrNum) {
      if (cellOrNum && typeof cellOrNum === 'object') {
        if (cellOrNum.suppressed) {
          const rawD = cellOrNum.display || '<5';
          const locD = (rawD === 'suppr.' || rawD === 'supr.') ? (isEn ? 'suppr.' : 'supr.') : rawD;
          return `<span class="privacy-cell-suppressed" title="${esc(cellOrNum.suppressionReason || 'small_cell')}">${esc(locD)}</span>`;
        }
        const disp = String(cellOrNum.display ?? cellOrNum.count ?? 0);
        return disp === '0' ? '<span class="muted mono">0</span>' : `<strong class="mono">${esc(disp)}</strong>`;
      }
      if (cellOrNum === 'suppr.' || cellOrNum === 'supr.') return `<span class="privacy-cell-suppressed">${isEn ? 'suppr.' : 'supr.'}</span>`;
      if (cellOrNum === '<5') return '<span class="privacy-cell-suppressed">&lt;5</span>';
      if (cellOrNum === 0 || cellOrNum === '0' || cellOrNum == null) return '<span class="muted mono">0</span>';
      return `<strong class="mono">${esc(String(cellOrNum))}</strong>`;
    }

    const plausClassList = [
      ['COMPATIVEL', isEn ? 'Compatible' : 'Compatível', 'badge-success'],
      ['ATIPICO', isEn ? 'Atypical (Clinical Review)' : 'Atípico (Revisão Clínica)', 'badge-warning'],
      ['INCONSISTENCIA_PROVAVEL', isEn ? 'Probable Inconsistency' : 'Inconsistência Provável', 'badge-warning']
    ];
    const ageRange = f01.f01_age_band_public || (Array.isArray(f01.f01_age_range_years) ? `${f01.f01_age_range_years[0]}–${f01.f01_age_range_years[1]}y` : '10–17y (aggregated)');
    const f00Display = f01.public_f00_f03_total || f01.f00_f03_total || 0;
    const capVSecCell = cooc.public_cap_v_with_any_secondary || cooc.cap_v_with_any_secondary || 0;

    return `
      <div class="q-card glow">
        <div class="sec-head">
          <div>
            <p class="q-eyebrow">${isEn ? 'Clinical Semantics & Child Privacy' : 'Semântica Clínica & Privacidade Infantil'}</p>
            <h2 style="font-size:19px;">${isEn ? 'ICD-10 Chapter V (F00–F99) Semantic Matrix & F01 Forensic Audit' : 'Matriz Semântica CID-10 Cap. V (F00–F99) & Auditoria Forense F01'}</h2>
            <p class="muted">${isEn ? `Scope: ${esc(scopeLabel)} · ${totalCapV.toLocaleString(isEn ? 'en-US' : 'pt-BR')} Cap. V AIHs analyzed · Invalid F-codes: ${invalidCount}` : `Escopo: ${esc(scopeLabel)} · ${totalCapV.toLocaleString(isEn ? 'en-US' : 'pt-BR')} AIHs Cap. V analisadas · Códigos F inválidos: ${invalidCount}`}</p>
          </div>
          <span class="badge badge-success mono">${pg.small_cell_threshold ? `LGPD Art.14 · <${pg.small_cell_threshold} SUPPRESSED` : 'PUBLIC PRIVACY SHIELD'}</span>
        </div>

        ${renderExecutiveSixQSummary(ctx, 'icd10-classification')}

        <div class="subcard" style="margin:12px 0;">
          <p class="kpi-lbl" style="margin-bottom:6px;">${isEn ? 'Semantic Status Color Standard (Strict Visual Governance)' : 'Padrão Semântico de Cores (Governança Visual Estrita)'}</p>
          <div style="display:flex; flex-wrap:wrap; gap:8px;">
            <span class="badge badge-success">${isEn ? 'Green · Validated / Compatible' : 'Verde · Validado / Compatível'}</span>
            <span class="badge badge-warning">${isEn ? 'Amber · Clinical Review / Atypical' : 'Âmbar · Revisão / Atípico'}</span>
            <span class="badge badge-rose">${isEn ? 'Red · Real Failure / Corruption Only' : 'Vermelho · Apenas Falha Real'}</span>
            <span class="privacy-cell-suppressed">${isEn ? 'Gray (<5) · Protected Small Cell' : 'Cinza (<5) · Célula Protegida'}</span>
            <span class="badge badge-cyan">${isEn ? 'Blue · Contextual Information' : 'Azul · Informação Contextual'}</span>
          </div>
        </div>
      </div>

      <div class="q-card" style="margin-top:14px;">
        <div class="sec-head">
          <div>
            <h3>${isEn ? '11 Official WHO Chapter V Blocks × 4 Pediatric Age Bands' : '11 Blocos Oficiais OMS (F00–F99) × 4 Faixas Etárias Pediátricas'}</h3>
            <p class="muted">${isEn ? 'Primary small cells (0–4, zero included beside suppressed neighbors) and complementary totals (suppr.) are suppressed automatically in the public layer to block child re-identification (ECA Digital & LGPD Art. 14).' : 'Células primárias (0–4, incluindo zero junto a vizinho suprimido) e supressões complementares (supr.) são ocultadas automaticamente na camada pública contra reidentificação indireta (ECA Digital & LGPD Art. 14).'}</p>
          </div>
          <span class="badge badge-cyan mono">n=${totalCapV.toLocaleString(isEn ? 'en-US' : 'pt-BR')}</span>
        </div>
        <div class="table-wrap hscroll-scroller">
          <table class="data-table" style="min-width:580px;">
            <thead>
              <tr>
                <th>${isEn ? 'Block' : 'Bloco'}</th>
                <th>${isEn ? 'Official Description' : 'Descrição Oficial'}</th>
                <th>${isEn ? 'Total AIHs' : 'Total AIHs'}</th>
                <th>%</th>
                ${bands.map(b => `<th>${b}y</th>`).join('')}
              </tr>
            </thead>
            <tbody>
              ${blocks.map(b => {
                const cells = b.public_age_cells || b.ages || {};
                const totSup = Boolean(b.public_total && typeof b.public_total === 'object' && b.public_total.suppressed);
                const pctHtml = (totSup || b.pctOfChapterV === null || b.pctOfChapterV === undefined)
                  ? `<span class="privacy-cell-suppressed">${isEn ? 'suppr.' : 'supr.'}</span>`
                  : `${isEn ? Number(b.pctOfChapterV).toFixed(1) : Number(b.pctOfChapterV).toFixed(1).replace('.', ',')}%`;
                return `
                  <tr>
                    <td class="mono"><strong>${esc(b.block)}</strong></td>
                    <td>${esc(isEn ? b.labelEn : b.labelPt)}</td>
                    <td class="mono">${fmtCell(b.public_total !== undefined ? b.public_total : b.total)}</td>
                    <td class="mono muted">${pctHtml}</td>
                    ${bands.map(bd => `<td>${fmtCell(cells[bd] !== undefined ? cells[bd] : 0)}</td>`).join('')}
                  </tr>
                `;
              }).join('')}
            </tbody>
          </table>
        </div>
      </div>

      <div class="grid-2" style="margin-top:14px;">
        <div class="q-card">
          <h3>${isEn ? '4-Band Clinical-Age Plausibility Audit' : 'Auditoria de Plausibilidade Clínico-Etária (4 Faixas)'}</h3>
          <p class="muted">${isEn ? 'Non-destructive review flags preserved for clinical governance; zero AIHs excluded solely for diagnostic atypicality.' : 'Sinalizadores não destrutivos preservados para governança clínica; nenhuma AIH é excluída silenciosamente.'}</p>
          <div style="display:flex; flex-direction:column; gap:10px; margin-top:10px;">
            ${plausClassList.map(([ckey, clbl, badgeCls]) => {
              const rawCnt = plausMap[ckey] ?? 0;
              const rawXCnt = xPlaus[ckey] ?? 0;
              const xShow = rawXCnt !== 0 && rawXCnt !== null && rawXCnt !== undefined;
              const rules = rulesCatalog.filter(r => r.level === ckey);
              return `
                <div class="subcard" style="padding:10px 12px;">
                  <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
                    <span class="badge ${badgeCls}">${esc(clbl)}</span>
                    <span class="mono">${fmtCell(rawCnt)} AIHs Cap.V ${xShow ? `· ${fmtCell(rawXCnt)} X60–X84` : ''}</span>
                  </div>
                  ${rules.length ? `<p class="muted" style="margin-top:6px; font-size:11.5px;">${rules.map(r => `${esc(r.rule_id)}: ${esc(isEn ? r.justification_en : r.justification_pt)}`).join(' · ')}</p>` : ''}
                </div>
              `;
            }).join('')}
          </div>
        </div>

        <div class="q-card">
          <h3>${isEn ? 'Forensic F01 Investigation & Organic Anomalies' : 'Investigação Forense F01 & Anomalias Orgânicas'}</h3>
          <p class="muted">${isEn ? `All F01 records are coded as F012 (vascular dementia) in aggregated ${esc(ageRange)} (${f01.f01_single_establishment_anonymized ? 'anonymized establishment group' : 'multi-unit'}) and billed with psychiatric suicide-risk / crisis procedures.` : `Todos os registros F01 usam F012 (demência vascular) na faixa agregada ${esc(ageRange)} (${f01.f01_single_establishment_anonymized ? 'grupo de estabelecimento anonimizado' : 'múltiplas unidades'}) e faturam procedimentos psiquiátricos de crise.`}</p>
          <div class="grid-2" style="margin:10px 0;">
            <div class="kpi-tile accent-amber"><p class="kpi-lbl">F01 (2015–2025 · ${esc(ageRange)})</p><p class="kpi-num mono">${fmtCell(f01.f01_total_series ?? 0)}</p><p class="muted">2024: ${fmtCell(f01.f01_2024_count ?? 0)} · ${esc(f01.f01_classification || 'INCONSISTENCIA_PROVAVEL')}</p></div>
            <div class="kpi-tile accent-cyan"><p class="kpi-lbl">SIGTAP &amp; Establishment Audit</p><p class="kpi-num mono" style="font-size:16px;">${f01.f01_single_establishment_anonymized ? '100% · 1 Unit' : `${fmtCell(f01.f01_distinct_cnes_count ?? 0)} Units`}</p><p class="muted">0303170131 / 0303170140 · VAL_TOT=0: ${fmtCell(f01.f01_zero_val_tot_count ?? 0)}</p></div>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:8px; margin-top:8px;">
            <span class="badge badge-muted">F00/F03 Dementia: ${fmtCell(f00Display)}</span>
            <span class="badge badge-warning">F068 Special Dental (0414020413): ${fmtCell(f01.f068_odonto_0414020413_count ?? 0)} / ${fmtCell(f01.f068_total ?? 0)}</span>
            <span class="badge badge-success">IDENT=1: ${f01.f01_all_ident_1 !== false ? '100%' : 'Mixed'} · SEQ_AIH5=000: ${f01.f01_seq_aih5_all_zero !== false ? '100%' : 'Mixed'}</span>
          </div>
        </div>
      </div>

      <div class="grid-2" style="margin-top:14px;">
        <div class="q-card">
          <h3>${isEn ? 'Diagnostic Co-occurrence & Chapter Separation' : 'Coexistência Diagnóstica & Separação de Capítulos'}</h3>
          <p class="muted">${isEn ? 'Chapter XX intentional self-harm codes (X60–X84) are strictly tracked as a separate external-cause dimension, never merged into Chapter V prevalence.' : 'Códigos de causa externa X60–X84 (Capítulo XX) são rastreados em dimensão separada e jamais somados como prevalência do Cap. V.'}</p>
          <div class="grid-2" style="margin-top:10px;">
            <div class="subcard"><p class="kpi-lbl">${isEn ? 'Cap. V with Secondary Codes' : 'Cap. V com Secundário'}</p><p class="mono" style="font-weight:700; font-size:15px;">${fmtCell(capVSecCell)}</p></div>
            <div class="subcard"><p class="kpi-lbl">Non-Cap.V with X60–X84</p><p class="mono" style="font-weight:700; font-size:15px;">${fmtCell(cooc.non_cap_v_with_x60_x84 ?? 0)}</p></div>
          </div>
        </div>
        <div class="q-card">
          <h3>${isEn ? 'Unit of Analysis Separation (IDENT Rigor)' : 'Unidade de Análise Explícita (Rigor IDENT)'}</h3>
          <p class="muted">${esc(isEn ? (unit.noteEn || '') : (unit.notePt || ''))}</p>
          <div style="display:flex; flex-wrap:wrap; gap:8px; margin-top:10px;">
            <span class="badge badge-cyan mono">Total AIHs: ${Number(unit.total_aih_records || 0).toLocaleString(isEn ? 'en-US' : 'pt-BR')}</span>
            <span class="badge badge-success mono">IDENT=1 Initial: ${Number(unit.initial_aih_ident_1 || 0).toLocaleString(isEn ? 'en-US' : 'pt-BR')}</span>
            <span class="badge badge-muted mono">IDENT=5 Continuation: ${Number(unit.continuation_aih_ident_5 || 0)}</span>
            <span class="badge badge-warning">${isEn ? `Unique Patients Identifiable: ${unit.unique_patients_identifiable ? 'YES' : 'NO'}` : `Pacientes Únicos: ${unit.unique_patients_identifiable ? 'SIM' : 'NÃO'}`}</span>
          </div>
        </div>
      </div>
    `;
  }

  function renderModeSummaryPanel(ctx, m, opts) {
    const { isEn, escapeHtml: esc, state } = ctx;
    const nav = getNavState(state);
    const isTech = nav.lens === 'technical';
    const options = opts || {};
    const cfg = global.PROJECT_PROFILE_CONFIG || {};
    const icons = global.NICHE_ICONS || {};
    const verLabel = esc(cfg.releaseVersion || 'v5.7.1');
    const testTotal = cfg.automatedTestCount != null ? Number(cfg.automatedTestCount) : 227;
    const shaTotal = cfg.manifestArtifactCount != null ? Number(cfg.manifestArtifactCount) : 249;
    const panelId = options.idAttr ? esc(options.idAttr) : 'unifiedNicheSection';
    const shellCls = isTech ? 'is-tech' : 'is-exec';
    const neonCls = options.useNeon ? ` ws-neon-panel ${isTech ? 'is-tech-tone' : ''}` : '';
    const delayStyle = options.useNeon ? ' style="--neon-delay:-2.2s;"' : '';
    const iconHtml = (name, size) => (typeof icons[name] === 'function' ? icons[name](size) : name.charAt(0).toUpperCase());

    const niches = [
      {
        key: 'A',
        cls: 'is-a',
        neonCls: 'ws-neon-panel is-niche-a',
        delay: '-0.9s',
        icon: 'mentalHealth',
        route: 'research/niche-mental-health',
        badge: isEn ? 'Niche A · F00–F99' : 'Nicho A · F00–F99',
        status: isEn ? 'IN DEVELOPMENT' : 'em desenvolvimento',
        checkNote: isEn ? '132/132 checked competencies · 2015–2025' : '132/132 competências conferidas · 2015–2025',
        title: isEn ? 'Child & adolescent mental health' : 'Saúde mental infantojuvenil',
        ariaExec: isEn ? 'Explore Niche A — Child & adolescent mental health, Montes Claros' : 'Explorar Nicho A — Saúde mental infantojuvenil em Montes Claros',
        ariaTech: isEn ? 'Open Niche A audit — Child & adolescent mental health, Montes Claros' : 'Abrir auditoria do Nicho A — Saúde mental infantojuvenil em Montes Claros',
        ctaExec: isEn ? 'Explore Niche A' : 'Explorar Nicho A',
        ctaTech: isEn ? 'Open Niche A audit' : 'Abrir auditoria do Nicho A',
        kpiNum: '715',
        kpiUnit: isEn ? 'AIHs (res.)' : 'AIHs (res.)',
        kpiSub: isEn ? '66.39 / 100k / yr · cum. 11y: 730.30' : '66,39 / 100 mil / ano · acum. 11a: 730,30',
        kpiBasis: isEn ? 'MOC residents (314330) · DIAG_PRINC F00–F99' : 'Residentes MOC (314330) · DIAG_PRINC F00–F99',
        q: isEn
          ? 'How many AIHs of Montes Claros residents hospitalized in Minas Gerais had a primary diagnosis of mental and behavioral disorders?'
          : 'Quantas AIHs de residentes de Montes Claros, internados em Minas Gerais, tiveram diagnóstico principal de transtornos mentais e comportamentais?',
        terr: isEn
          ? 'Montes Claros/MG, by residence (MUNIC_RES = 314330), 2015–2025 (11 years), ages 0–17, primary diagnosis F00–F99.'
          : 'Montes Claros/MG, por residência (MUNIC_RES = 314330), 2015–2025 (11 anos), 0 a 17 anos, diagnóstico principal F00–F99.',
        find: isEn
          ? '715 resident AIHs (66.39 per 100,000/yr; 11-year cumulative: 730.30/100k; 95% CI: 677.74–785.85). Separate occurrence measure: 851 AIHs in Montes Claros hospitals.'
          : '715 AIHs de residentes (66,39 por 100 mil/ano; acumulado 11 anos: 730,30/100 mil; IC 95%: 677,74–785,85). Medida distinta por ocorrência: 851 AIHs em hospitais de Montes Claros.',
        caveat: isEn
          ? 'October–December 2025 remain provisional; F01.2 coding is under review; X60–X84 are isolated (not summed here); MOC residents treated outside MG are excluded.'
          : 'Outubro a dezembro de 2025 seguem provisórios; codificação F01.2 em revisão; X60–X84 isolados (não somados aqui); residentes de MOC internados fora de MG não entram.',
        tIcd: 'DIAG_PRINC F00–F99',
        tIcdSub: isEn ? '11-block matrix; F01.2 (DIAG_PRINC: F012) under SIGTAP review; X60–X84 layer isolated.' : 'Matriz 11 blocos; F01.2 (DIAG_PRINC: F012) em revisão SIGTAP; camada X60–X84 isolada.',
        tTerr: 'Montes Claros/MG (314330) · 2015–2025',
        tTerrSub: isEn ? '132/132 RD*.dbc internally checked · AIH ≠ patient.' : '132/132 RD*.dbc conferidas internamente · AIH ≠ paciente.',
        tRes: isEn ? '715 res. in MG · 851 A_OCC (MUNIC_MOV=314330)' : '715 res. em MG · 851 A_OCC (MUNIC_MOV=314330)',
        tResSub: isEn ? 'RACA_COR completeness: 89.51% (no pop. denom.).' : 'RACA_COR completude: 89,51% (sem denom. pop.).',
        tDen: isEn ? '97,905 → 66.39/100k/yr' : '97.905 → 66,39/100 mil/ano',
        tDenSub: isEn ? 'Cum. 11y: 730.30 (95% CI: 677.74–785.85). Num.: MOC res.' : 'Acum. 11a: 730,30 (IC 95%: 677,74–785,85). Numerador: res. MOC.',
        tCav: isEn
          ? 'Provisional 2025-10..12 · F01.2 (F012) under review · X60–X84 excluded · MOC res. treated outside MG absent.'
          : 'Provisório 2025-10..12 · F01.2 (F012) em revisão · X60–X84 não somados · res. de MOC internados fora de MG ausentes.'
      },
      {
        key: 'B',
        cls: 'is-b',
        neonCls: 'ws-neon-panel is-niche-b',
        delay: '-3.9s',
        icon: 'scorpionism',
        route: 'research/niche-scorpionism',
        badge: isEn ? 'Niche B · T63.2 · X22' : 'Nicho B · T63.2 · X22',
        status: isEn ? 'IN DEVELOPMENT' : 'em desenvolvimento',
        checkNote: isEn ? '132/132 checked competencies · 2015–2025' : '132/132 competências conferidas · 2015–2025',
        title: isEn ? 'Pediatric scorpionism' : 'Escorpionismo pediátrico',
        ariaExec: isEn ? 'Explore Niche B — Pediatric scorpionism, Minas Gerais' : 'Explorar Nicho B — Escorpionismo pediátrico em Minas Gerais',
        ariaTech: isEn ? 'Open Niche B audit — Pediatric scorpionism, Minas Gerais' : 'Abrir auditoria do Nicho B — Escorpionismo pediátrico em Minas Gerais',
        ctaExec: isEn ? 'Explore Niche B' : 'Explorar Nicho B',
        ctaTech: isEn ? 'Open Niche B audit' : 'Abrir auditoria do Nicho B',
        kpiNum: isEn ? '5,515' : '5.515',
        kpiUnit: isEn ? 'AIHs (occ.)' : 'AIHs (ocorr.)',
        kpiSub: isEn ? '11.04 / 100k / yr · 5,485 MG res.' : '11,04 / 100 mil / ano · 5.485 res. MG',
        kpiBasis: isEn ? 'MG hospitals · DIAG_PRINC T63.2 · X22 sec.' : 'Hospitais MG · DIAG_PRINC T63.2 · X22 sec.',
        q: isEn
          ? 'How many AIHs with primary diagnosis T63.2 were recorded in Minas Gerais hospitals?'
          : 'Quantas AIHs com diagnóstico principal T63.2 foram registradas em hospitais de Minas Gerais?',
        terr: isEn
          ? 'Minas Gerais (state-level), 2015–2025 (11 years), ages 0–17, primary diagnosis T63.2, with X22 secondary when present (3,209 paired; 416 AIHs in 2024).'
          : 'Minas Gerais (estadual), 2015–2025 (11 anos), 0 a 17 anos, diagnóstico principal T63.2, com X22 secundário quando registrado (3.209 pareadas; 416 AIHs em 2024).',
        find: isEn
          ? '5,515 AIHs by occurrence in MG; 5,485 MG residents hospitalized in MG (rate: 11.04/100k/yr; 11-year cumulative: 121.42/100k; 95% CI: 118.23–124.68).'
          : '5.515 AIHs por ocorrência em MG; 5.485 de residentes mineiros internados em MG (taxa: 11,04/100 mil/ano; acumulado 11 anos: 121,42/100 mil; IC 95%: 118,23–124,68).',
        caveat: isEn
          ? 'October–December 2025 provisional; MG residents hospitalized outside MG are excluded from rates; does not cover all stings or replace SINAN notifications.'
          : 'Outubro a dezembro de 2025 provisórios; residentes mineiros internados fora de MG estão fora da taxa; não cobre todas as picadas nem substitui notificações do SINAN.',
        tIcd: 'DIAG_PRINC T63.2',
        tIcdSub: isEn ? 'X22 in DIAGSEC1..9 (3,209 paired; 416 AIHs in 2024).' : 'X22 em DIAGSEC1..9 (3.209 pareadas; 416 AIHs em 2024).',
        tTerr: isEn ? 'Minas Gerais (state-level) · 2015–2025' : 'Minas Gerais (estadual) · 2015–2025',
        tTerrSub: isEn ? '132/132 RD*.dbc internally checked · AIH ≠ patient.' : '132/132 RD*.dbc conferidas internamente · AIH ≠ paciente.',
        tRes: isEn ? '5,515 occ. MG · 5,485 res. MG · 30 other UF · 0 unk.' : '5.515 ocorr. MG · 5.485 res. MG · 30 outras UFs · 0 ign.',
        tResSub: isEn ? 'RACA_COR completeness: 81.58% (no pop. denom.).' : 'RACA_COR completude: 81,58% (sem denom. pop.).',
        tDen: isEn ? '4,517,400 → 11.04/100k/yr' : '4.517.400 → 11,04/100 mil/ano',
        tDenSub: isEn ? 'Cum. 11y: 121.42 (95% CI: 118.23–124.68). Num.: MG res.' : 'Acum. 11a: 121,42 (IC 95%: 118,23–124,68). Numerador: res. MG.',
        tCav: isEn
          ? 'Provisional 2025-10..12 · MG res. treated outside MG absent · does not replace SINAN.'
          : 'Provisório 2025-10..12 · res. de MG internados fora de MG ausentes · não substitui SINAN.'
      },
      {
        key: 'C',
        cls: 'is-c',
        neonCls: 'ws-neon-panel is-niche-c',
        delay: '-6.9s',
        icon: 'covid19',
        route: 'research/niche-covid19',
        badge: isEn ? 'Niche C · B34.2' : 'Nicho C · B34.2',
        status: isEn ? 'IN DEVELOPMENT' : 'em desenvolvimento',
        checkNote: isEn ? '132/132 checked competencies · records in 2020–2025' : '132/132 competências conferidas · registros em 2020–2025',
        title: isEn ? 'COVID-19 / Coronavirus (B34.2)' : 'Infecções por coronavírus (B34.2)',
        ariaExec: isEn ? 'Explore Niche C — COVID-19 / Coronavirus (B34.2), Minas Gerais' : 'Explorar Nicho C — Infecções por coronavírus (B34.2) em Minas Gerais',
        ariaTech: isEn ? 'Open Niche C audit — COVID-19 / Coronavirus (B34.2), Minas Gerais' : 'Abrir auditoria do Nicho C — Infecções por coronavírus (B34.2) em Minas Gerais',
        ctaExec: isEn ? 'Explore Niche C' : 'Explorar Nicho C',
        ctaTech: isEn ? 'Open Niche C audit' : 'Abrir auditoria do Nicho C',
        kpiNum: isEn ? '3,992' : '3.992',
        kpiUnit: isEn ? 'AIHs (occ.)' : 'AIHs (ocorr.)',
        kpiSub: isEn ? '14.64 / 100k / yr · 3,967 res. · 3,823 prim.' : '14,64 / 100 mil / ano · 3.967 res. · 3.823 prim.',
        kpiBasis: isEn ? 'MG 2020–2025 (72 months) · B34.2 union' : 'MG 2020–2025 (72 meses) · união B34.2',
        q: isEn
          ? 'How many AIHs with B34.2 as primary or secondary diagnosis were recorded in Minas Gerais hospitals between 2020 and 2025?'
          : 'Quantas AIHs com B34.2 como diagnóstico principal ou secundário foram registradas em hospitais de Minas Gerais entre 2020 e 2025?',
        terr: isEn
          ? 'Minas Gerais (state-level), 2020–2025 (72 months; 2015–2019 = 0 structural), ages 0–17, B34.2 union (150 AIHs in 2024; U07.1/U07.2 = 0).'
          : 'Minas Gerais (estadual), 2020–2025 (72 meses; 2015–2019 = 0 estrutural), 0 a 17 anos, união B34.2 (150 AIHs em 2024; U07.1/U07.2 = 0).',
        find: isEn
          ? '3,992 AIHs by occurrence (3,823 primary and 169 secondary only). MG residents in MG: 3,967 (14.64/100k/yr; 6-year cumulative: 87.82/100k; 95% CI: 85.10–90.59).'
          : '3.992 AIHs por ocorrência (3.823 principal e 169 apenas secundário). Residentes de MG em MG: 3.967 (14,64/100 mil/ano; acumulado 6 anos: 87,82/100 mil; IC 95%: 85,10–90,59).',
        caveat: isEn
          ? 'October–December 2025 provisional; union total is not directly comparable to TabNetBD (primary-only); no U07.1/U07.2 records found; MG residents treated outside MG are absent.'
          : 'Outubro a dezembro de 2025 provisórios; total união não é diretamente comparável ao TabNetBD (restrito ao principal); sem registros U07.1/U07.2; res. de MG internados fora de MG estão ausentes.',
        tIcd: isEn ? 'Union B34.2 (prim. + sec.)' : 'União B34.2 (prim. + sec.)',
        tIcdSub: isEn ? '3,823 prim. + 169 sec.-only · 150 in 2024 · U07.1/U07.2 = 0.' : '3.823 prim. + 169 sec.-apenas · 150 em 2024 · U07.1/U07.2 = 0.',
        tTerr: isEn ? 'Minas Gerais · 2020–2025 (72 mo)' : 'Minas Gerais · 2020–2025 (72 m)',
        tTerrSub: isEn ? '2015–2019 = 0 (pre-pandemic) · AIH ≠ patient.' : '2015–2019 = 0 (pré-pandemia) · AIH ≠ paciente.',
        tRes: isEn ? '3,992 occ. · 3,967 res. MG · 25 other UF · 0 unk.' : '3.992 ocorr. · 3.967 res. MG · 25 outras UFs · 0 ign.',
        tResSub: isEn ? 'RACA_COR completeness: 81.94% (no pop. denom.).' : 'RACA_COR completude: 81,94% (sem denom. pop.).',
        tDen: isEn ? '4,517,400 → 14.64/100k/yr' : '4.517.400 → 14,64/100 mil/ano',
        tDenSub: isEn ? 'Cum. 6y: 87.82 (95% CI: 85.10–90.59). Num.: MG res.' : 'Acum. 6a: 87,82 (IC 95%: 85,10–90,59). Numerador: res. MG.',
        tCav: isEn
          ? 'Provisional 2025-10..12 · TabNetBD ≠ union (see box below) · MG res. treated outside MG absent.'
          : 'Provisório 2025-10..12 · TabNetBD ≠ união (ver box abaixo) · res. de MG internados fora de MG ausentes.'
      }
    ];

    if (isTech) {
      const cols = isEn
        ? ['Niche & Action', 'ICD-10 Definition', 'Territory & Period (0–17y)', 'Residence vs. Occurrence', 'Denominator & Rates (IBGE 2022 fixed)']
        : ['Nicho e Ação', 'Definição CID-10', 'Território e Período (0–17a)', 'Residência × Ocorrência', 'Denominador e Taxas (IBGE 2022 fixo)'];

      return `
        <section class="uc-section ${shellCls}${neonCls}" id="${panelId}"${delayStyle} aria-label="${isEn ? 'Technical and Audit Summary' : 'Resumo Técnico e de Auditoria'}">
          <div class="uc-section-head">
            <p class="uc-eyebrow">${isEn ? 'Technical Mode · Single Source of Truth · Audit' : 'Modo Técnico · Fonte Única de Verdade · Auditoria'}</p>
            <h2 class="uc-section-title">${isEn ? 'Technical & Audit Summary: Niches A, B and C (0–17y)' : 'Resumo Técnico & Auditoria: Nichos A, B e C (0–17 anos)'}</h2>
            <div class="uc-state-row">
              <span class="uc-badge is-tech mono">${isEn ? 'IN DEVELOPMENT' : 'em desenvolvimento'}</span>
              <span class="uc-badge mono">${verLabel}</span>
              <span class="uc-badge is-tech">${isEn ? 'TECHNICAL MODE ACROSS PANEL' : 'MODO TÉCNICO ATIVO EM TODO O PAINEL'}</span>
              <span class="uc-badge is-muted mono">${isEn ? 'Shared data/raw/sihsus/ · isolated namespaces' : 'Mesmo data/raw/sihsus/ · namespaces isolados'}</span>
            </div>
          </div>

          <p class="uc-lead">
            ${isEn
              ? '<strong>Source &amp; Pipeline:</strong> DATASUS/SIH-SUS (<code>RDMG1501..2512.dbc</code>, <code>132/132</code> months; runs <code>exec-20261213T162921Z-971b73</code> → <code>exec-20261213T230256Z-dc0d4b</code>; <code>14,430,324</code> raw rows → <code>1,982,744</code> strict <span class="uc-nowrap">0–17</span> rows in Neutral Bronze <code>DuckDB 1.5.6 + Pandera 0.37.1</code>) → <code>core/residence.py</code> → <code>studies/*</code> → SQLite Star Schema (<code>SQL == Python</code>) → static panel. Unit: <strong>AIH</strong> (never unique patient).'
              : '<strong>Fonte e Pipeline:</strong> DATASUS/SIH-SUS (<code>RDMG1501..2512.dbc</code>, <code>132/132</code> meses; execuções <code>exec-20261213T162921Z-971b73</code> → <code>exec-20261213T230256Z-dc0d4b</code>; <code>14.430.324</code> linhas brutas → <code>1.982.744</code> linhas estritas <span class="uc-nowrap">0–17</span> em Bronze neutro <code>DuckDB 1.5.6 + Pandera 0.37.1</code>) → <code>core/residence.py</code> → <code>studies/*</code> → Star Schema SQLite (<code>SQL == Python</code>) → painel estático. Unidade: <strong>AIH</strong> (nunca paciente único).'}
          </p>

          <div class="uc-table-wrap">
            <table class="uc-audit-table">
              <thead>
                <tr>
                  ${cols.map(c => `<th scope="col">${esc(c)}</th>`).join('')}
                </tr>
              </thead>
              <tbody>
                ${niches.map(n => `
                  <tr class="${n.cls}">
                    <td data-label="${esc(cols[0])}">
                      <div class="uc-row-head">
                        <span class="uc-row-icon" aria-hidden="true">${iconHtml(n.icon, 22)}</span>
                        <span>
                          <span class="uc-row-title">${n.key} · ${esc(n.title)}</span>
                          <span class="uc-row-meta">${esc(n.status)} · AIH ≠ ${isEn ? 'patient' : 'paciente'}</span>
                        </span>
                      </div>
                      <a class="uc-row-link ws-niche-cta-btn" href="#${n.route}" data-uc-nav="${n.route}" aria-label="${esc(n.ariaTech)}">
                        <span>${esc(n.ctaTech)}</span>
                        <span class="uc-cta-arrow" aria-hidden="true">→</span>
                      </a>
                    </td>
                    <td data-label="${esc(cols[1])}">
                      <span class="uc-mono">${esc(n.tIcd)}</span>
                      <span class="uc-cell-sub">${esc(n.tIcdSub)}</span>
                    </td>
                    <td data-label="${esc(cols[2])}">
                      <strong>${esc(n.tTerr)}</strong>
                      <span class="uc-cell-sub">${esc(n.tTerrSub)}</span>
                      <span class="uc-cell-caveat">${esc(n.tCav)}</span>
                    </td>
                    <td data-label="${esc(cols[3])}">
                      <span class="uc-mono">${esc(n.tRes)}</span>
                      <span class="uc-cell-sub">${esc(n.tResSub)}</span>
                    </td>
                    <td data-label="${esc(cols[4])}">
                      <span class="uc-mono"><strong>${esc(n.tDen)}</strong></span>
                      <span class="uc-cell-sub">${esc(n.tDenSub)}</span>
                    </td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>

          <div class="uc-tech-boxes">
            <div class="uc-tech-box">
              <h3>${isEn ? 'Privacy, Suppression &amp; Reproducibility' : 'Privacidade, Supressão e Reprodutibilidade'}</h3>
              <p style="margin:0;">${isEn
                ? `Rule <code>&lt;5</code> covers integer counts <code>0–4</code> (zero included whenever a neighbor is suppressed; <code>lt5_includes_zero = true</code>). Standalone <code>0</code> appears only for structural pre-pandemic boundaries (C: <code>2015–2019</code>), QA, or breakdowns with zero suppressed neighbors. Full <code>[0, 4]</code> interval verified under <code>M1</code> (<code>suppr. ≥ 0</code>) and <code>M2</code> (<code>suppr. ≥ 5</code>) (<code>test_p0_4_anti_differencing.py</code>). Current checks: <strong>${testTotal} pytest</strong>, <strong>7/7 release gates</strong>, <strong>${shaTotal} SHA-256 artifacts</strong>.`
                : `Regra <code>&lt;5</code> cobre contagens inteiras <code>0–4</code> (zero incluído quando houver vizinho suprimido; <code>lt5_includes_zero = true</code>). O <code>0</code> isolado só aparece em limites estruturais pré-pandêmicos (C: <code>2015–2019</code>), QA ou recortes sem vizinho suprimido. Intervalo completo <code>[0, 4]</code> verificado sob <code>M1</code> (<code>supr. ≥ 0</code>) e <code>M2</code> (<code>supr. ≥ 5</code>) (<code>test_p0_4_anti_differencing.py</code>). Checagens atuais: <strong>${testTotal} pytest</strong>, <strong>7/7 release gates</strong>, <strong>${shaTotal} artefatos SHA-256</strong>.`}</p>
            </div>
            <div class="uc-tech-box">
              <h3>${isEn ? 'Audit Findings &amp; Open Limits' : 'Achados de Auditoria e Limites Abertos'}</h3>
              <p style="margin:0;">${isEn
                ? '<strong>TabNetBD C (2023–2025):</strong> root cause proven (Entry 71) — diagnostic position only (<code>DIAG_PRINC = 154/123/84</code> vs. 0–19 ceiling <code>155/125/86</code>; union <code>177/150/95</code> adds <code>23/27/11</code> secondary-only). <strong>A · F01.2 (<code>DIAG_PRINC: F012</code>):</strong> forensic review (excludes <code>X60–X84</code>). <strong>RACA_COR:</strong> <code>RACACOR.CNV</code> fixed (03/04 swap; A=89.51%, B=81.58%, C=81.94%; no pop. denom.). <strong>2025-10..12:</strong> provisional. <strong>MG outside MG:</strong> absent from <code>RDMG*.dbc</code>.'
                : '<strong>TabNetBD C (2023–2025):</strong> causa provada (Entrada 71) — posição diagnóstica apenas (<code>DIAG_PRINC = 154/123/84</code> vs. teto 0–19 <code>155/125/86</code>; união <code>177/150/95</code> soma <code>23/27/11</code> secundárias-apenas). <strong>A · F01.2 (<code>DIAG_PRINC: F012</code>):</strong> revisão forense (não soma <code>X60–X84</code>). <strong>RACA_COR:</strong> <code>RACACOR.CNV</code> corrigido (troca 03/04; A=89,51%, B=81,58%, C=81,94%; sem denom. pop.). <strong>2025-10..12:</strong> provisório. <strong>MG fora de MG:</strong> ausente em <code>RDMG*.dbc</code>.'}</p>
            </div>
          </div>

          <p class="uc-closing">
            <strong>${isEn ? 'Triad Governance:' : 'Governança da Tríade:'}</strong>
            ${isEn
              ? 'Ptah executes · Ma’at audits with veto · Thoth communicates checked evidence. External validation started 2026-12-23 (ongoing). Never sum A+B+C or rank niches. Mode switching alters prose depth only — counts and limits remain identical. <strong>Seal: IN DEVELOPMENT.</strong>'
              : 'Ptah executa · Ma’at audita com veto · Thoth comunica evidência checada. Validação externa iniciada em 23/12/2026 (em progresso). Nunca somar A+B+C nem ranquear nichos. A troca de modo altera só a profundidade textual — contagens e limites são idênticos. <strong>Selo: IN DEVELOPMENT.</strong>'}
          </p>
        </section>
      `;
    }

    return `
      <section class="uc-section ${shellCls}${neonCls}" id="${panelId}"${delayStyle} aria-label="${isEn ? 'Unified pediatric research niches' : 'Nichos pediátricos unificados'}">
        <div class="uc-section-head">
          <p class="uc-eyebrow">${isEn ? 'Executive Mode · Single Source · Three Parallel Studies' : 'Modo Executivo · Fonte Única · Três Estudos Paralelos'}</p>
          <h2 class="uc-section-title">${isEn ? 'Explore the three pediatric niches (ages 0–17)' : 'Explore os três nichos pediátricos (0 a 17 anos)'}</h2>
          <div class="uc-state-row">
            <span class="uc-badge is-cyan mono">${isEn ? 'IN DEVELOPMENT' : 'em desenvolvimento'}</span>
            <span class="uc-badge mono">${verLabel}</span>
            <span class="uc-badge is-muted">${isEn ? '132/132 MG competencies (2015–2025)' : '132/132 competências MG (2015–2025)'}</span>
            <span class="uc-badge is-muted">${isEn ? 'Same official source · zero mixed populations' : 'Mesma base oficial · zero mistura de populações'}</span>
          </div>
        </div>

        <p class="uc-lead">
          ${isEn
            ? 'Descriptive, exploratory platform organizing public <strong>SIH/SUS (DATASUS)</strong> hospital microdata into three independent studies of <strong>children and adolescents aged <span class="uc-nowrap">0–17</span></strong>. The counting unit is the <strong>AIH</strong> (hospital admission authorization) — <strong>not a unique patient</strong>. Readmissions and continuation AIHs may generate multiple records for one person. Figures do not measure incidence, community prevalence, or causality.'
            : 'Plataforma descritiva e exploratória sobre microdados hospitalares públicos do <strong>SIH/SUS (DATASUS)</strong> em três estudos independentes de <strong>crianças e adolescentes de <span class="uc-nowrap">0 a 17 anos</span></strong>. A unidade contada é a <strong>AIH</strong> (autorização de internação hospitalar) — <strong>não é paciente único</strong>. Reinternações e AIHs de continuidade podem gerar mais de um registro para a mesma pessoa. Os números não medem incidência, prevalência comunitária nem causalidade.'}
        </p>

        <div class="uc-grid ws-niche-grid">
          ${niches.map(n => `
            <article class="uc-card ${n.cls} ${options.useNeon ? n.neonCls : ''}" data-uc-card="${n.key}" style="--neon-delay:${n.delay};" aria-labelledby="uc-title-${panelId}-${n.key}">
              <header class="uc-zone-hit uc-header" data-uc-hit="true" data-uc-route="${n.route}">
                <div class="ws-niche-orb uc-orb" aria-hidden="true">${iconHtml(n.icon, 36)}</div>
                <div class="uc-badges">
                  <span class="uc-badge ${n.cls} mono">${esc(n.badge)}</span>
                  <span class="uc-badge is-muted mono">${esc(n.status)}</span>
                </div>
                <h3 class="uc-title" id="uc-title-${panelId}-${n.key}">${esc(n.title)}</h3>
              </header>

              <div class="uc-zone-hit uc-kpi" data-uc-hit="true" data-uc-route="${n.route}">
                <div class="uc-kpi-line">
                  <span class="uc-kpi-num">${esc(n.kpiNum)}</span>
                  <span class="uc-kpi-unit">${esc(n.kpiUnit)}</span>
                </div>
                <p class="uc-kpi-sub">${esc(n.kpiSub)}</p>
                <p class="uc-kpi-basis">${esc(n.kpiBasis)}</p>
              </div>

              <div class="uc-body">
                <dl class="uc-dl">
                  <div class="uc-row"><dt>${isEn ? 'Question' : 'Pergunta'}</dt><dd>${esc(n.q)}</dd></div>
                  <div class="uc-row"><dt>${isEn ? 'Territory and scope' : 'Território e escopo'}</dt><dd>${esc(n.terr)}</dd></div>
                  <div class="uc-row"><dt>${isEn ? 'Main finding' : 'Achado principal'}</dt><dd>${esc(n.find)}</dd></div>
                  <div class="uc-row uc-caveat-box"><dt>${isEn ? 'Caveats affecting interpretation' : 'Ressalvas que afetam a leitura'}</dt><dd>${esc(n.caveat)}</dd></div>
                </dl>
              </div>

              <footer class="uc-zone-hit uc-footer" data-uc-hit="true" data-uc-route="${n.route}">
                <div class="uc-unit-group">
                  <span class="uc-unit-note">AIH ≠ ${isEn ? 'patient' : 'paciente'}</span>
                  <span class="uc-check-note">${esc(n.checkNote)}</span>
                </div>
                <a class="uc-cta ws-niche-cta-btn" href="#${n.route}" data-uc-nav="${n.route}" aria-label="${esc(n.ariaExec)}">
                  <span>${esc(n.ctaExec)}</span>
                  <span class="uc-cta-arrow" aria-hidden="true">→</span>
                </a>
              </footer>
            </article>
          `).join('')}
        </div>

        <p class="uc-closing">
          <strong>${isEn ? 'Common limits:' : 'Limites comuns:'}</strong>
          ${isEn
            ? 'never sum A + B + C or rank niches against each other (territories, definitions, and criteria differ). Counts 0–4 display as “&lt;5” whenever any cell in the breakdown is suppressed (zero included); standalone “0” appears only for structural boundaries (2015–2019 in C), QA checks, or breakdowns with zero suppressed neighbors, with complementary anti-differencing suppression. Fixed <strong>IBGE 2022 Census</strong> denominators (ages <span class="uc-nowrap">0–17</span>): Montes Claros 97,905; Minas Gerais 4,517,400. Rates include only MG residents hospitalized in MG (MG residents treated in other states are absent). <strong>Seal: IN DEVELOPMENT.</strong> External validation ongoing since 2026-12-23.'
            : 'não somar A + B + C nem criar ranking entre nichos (territórios, definições e critérios diferem). Contagens de 0 a 4 aparecem como “&lt;5” sempre que houver vizinho suprimido (zero incluído); “0” isolado só em fronteiras estruturais (2015–2019 em C), QA ou recortes sem vizinhos suprimidos, com supressão complementar anti-derivação. Denominadores fixos do <strong>Censo IBGE 2022</strong> (<span class="uc-nowrap">0 a 17 anos</span>): Montes Claros 97.905; Minas Gerais 4.517.400. Taxas consideram somente AIHs de residentes internados em MG (residentes mineiros internados em outras UFs estão ausentes). <strong>Selo: IN DEVELOPMENT.</strong> Validação externa em andamento desde 23/12/2026.'}
        </p>
      </section>
    `;
  }

  function renderCoverSection(ctx, m) {
    const { isEn, escapeHtml: esc, state } = ctx;
    const nav = getNavState(state);
    const isTech = nav.lens === 'technical';
    const cfg = global.PROJECT_PROFILE_CONFIG || {};
    const fmtDec = (v) => (v === null || v === undefined ? '' : (isEn ? String(v) : String(v).replace('.', ',')));
    const fmtRateUnit = isEn ? '/100k' : '/100 mil';
    const fmtSup = (d) => (isEn && d === 'supr.' ? 'suppr.' : d);
    const icons = global.NICHE_ICONS || {};
    const pg = m.privacyGov || {};
    const originText = cfg.projectOriginConception
      ? esc(cfg.projectOriginConception)
      : (isEn ? `Pending confirmation · Earliest Git commit: ${cfg.firstGitCommitDate}` : `Concepção pendente · Primeiro commit Git: ${cfg.firstGitCommitDate}`);
    const testTotal = cfg.automatedTestCount != null ? Number(cfg.automatedTestCount) : 'N/A';
    const shaTotal = cfg.manifestArtifactCount != null ? Number(cfg.manifestArtifactCount) : 'N/A';
    const verLabel = esc(cfg.releaseVersion || 'v5.7.1');
    const titleHtml = isEn
      ? '<span class="ws-title-accent">SIH/SUS</span> Pediatric Hospitalization Observatory'
      : 'Observatório Pediátrico de Internações <span class="ws-title-accent">SIH/SUS</span>';

    return `
      <section class="ws-cover-hero ws-neon-panel" style="--neon-delay:0s;" aria-label="${isEn ? 'Project Cover' : 'Capa do Projeto'}">
        <div class="ws-cover-aurora" aria-hidden="true"></div>

        <div class="ws-telemetry-bar">
          <span class="badge badge-cyan mono">${verLabel}</span>
          <span class="badge badge-indigo mono">${isEn ? 'DATASUS · 132 DBCs (2015–2025)' : 'DATASUS · 132 DBCs (2015–2025)'}</span>
          <span class="badge badge-success">${pg.small_cell_threshold ? (isEn ? 'LGPD/ECA Shield (<5)' : 'Escudo LGPD/ECA (<5)') : 'LGPD Art. 14'}</span>
          <span class="badge ${isTech ? 'badge-indigo' : 'badge-cyan'}">${isTech ? (isEn ? 'ACTIVE: TECHNICAL' : 'ATIVO: TÉCNICO') : (isEn ? 'ACTIVE: EXECUTIVE' : 'ATIVO: EXECUTIVO')}</span>
        </div>

        <div class="ws-cover-desktop-grid">
          <div class="ws-cover-primary">
            <h1 class="ws-cover-title">${titleHtml}</h1>
            <p class="ws-cover-sub">${esc(isTech
              ? (isEn ? cfg.subtitleEn : cfg.subtitlePt)
              : (isEn
                ? 'Clear, verified public data in pediatric public health on hospital admissions of children and adolescents in Brazil’s SUS — strict ages 0–17, with rigorous child-privacy protection and transparent methodological limits.'
                : 'Dados públicos verificados e claros em saúde pediátrica sobre internações hospitalares de crianças e adolescentes no SUS — faixa estrita de 0 a 17 anos, com proteção rigorosa da privacidade infantil e limites metodológicos transparentes.'))}</p>

            <nav class="ws-niche-chip-group" aria-label="${isEn ? 'Research niches and geographic scopes' : 'Nichos de pesquisa e escopos geográficos'}">
              <div class="ws-niche-chips">
                <a class="ws-niche-chip is-a" href="#unifiedNicheSection" data-chip-focus="A">
                  <span class="ws-chip-letter" aria-hidden="true">A</span>
                  <span class="ws-chip-text">${isEn ? 'Mental Health' : 'Saúde Mental'}</span>
                  <span class="ws-chip-scope">${isEn ? 'Montes Claros/MG' : 'Montes Claros/MG'}</span>
                </a>
                <a class="ws-niche-chip is-b" href="#unifiedNicheSection" data-chip-focus="B">
                  <span class="ws-chip-letter" aria-hidden="true">B</span>
                  <span class="ws-chip-text">${isEn ? 'Scorpionism' : 'Escorpionismo'}</span>
                  <span class="ws-chip-scope">Minas Gerais</span>
                </a>
                <a class="ws-niche-chip is-c" href="#unifiedNicheSection" data-chip-focus="C">
                  <span class="ws-chip-letter" aria-hidden="true">C</span>
                  <span class="ws-chip-text">COVID-19</span>
                  <span class="ws-chip-scope">Minas Gerais</span>
                </a>
              </div>
              <p class="ws-niche-shared-note">
                ${isEn
                  ? '2015–2025 · strict 0–17 age band · same official DATASUS/SIH-SUS repository · denominators never mixed'
                  : '2015–2025 · faixa estrita de 0 a 17 anos · mesmo repositório oficial DATASUS/SIH-SUS · denominadores nunca misturados'}
              </p>
            </nav>

            <nav class="ws-cover-quick-actions" aria-label="${isEn ? 'Quick audience shortcuts' : 'Atalhos rápidos por público'}">
              <button type="button" class="ws-quick-pill is-cyan" data-ws-route="overview/executive-summary">📘 ${isEn ? 'Executive Summary' : 'Resumo Executivo'}</button>
              <button type="button" class="ws-quick-pill is-indigo" data-ws-route="overview/government-brief">🏛 ${isEn ? 'Government Brief (<60s)' : 'Resumo para Governo (<60s)'}</button>
              <button type="button" class="ws-quick-pill is-emerald" data-ws-route="overview/public-plain">👨‍👩‍👧 ${isEn ? 'For Families & Public' : 'Para Famílias e Público'}</button>
              <button type="button" class="ws-quick-pill is-cyan" data-scroll-target="unifiedNicheSection">🧭 ${isEn ? 'Explore Niches A · B · C ↓' : 'Explorar Nichos A · B · C ↓'}</button>
            </nav>
          </div>

          <aside class="ws-cover-rail" aria-label="${isEn ? 'Observatory status and data scope' : 'Estado e escopo do observatório'}">
            <div class="ws-rail-stat">
              <span class="ws-rail-k">${isEn ? 'Processed Files' : 'Competências Processadas'}</span>
              <strong class="mono">132 / 132</strong>
              <span class="ws-rail-s">DATASUS · RDMG 2015–2025</span>
            </div>
            <div class="ws-rail-stat">
              <span class="ws-rail-k">${isEn ? 'Strict Age Band' : 'Faixa Etária Estrita'}</span>
              <strong class="mono">0–17 ${isEn ? 'yrs' : 'anos'}</strong>
              <span class="ws-rail-s">${isEn ? 'Children & adolescents · AIH ≠ patient' : 'Crianças e adolescentes · AIH ≠ paciente'}</span>
            </div>
            <div class="ws-rail-stat">
              <span class="ws-rail-k">${isEn ? 'Seal & Privacy' : 'Selo & Privacidade'}</span>
              <strong class="mono">${isEn ? 'IN DEVELOPMENT' : 'em desenvolvimento'}</strong>
              <span class="ws-rail-s">${isEn ? 'Small cells <5 (0–4) · M1+M2 shield' : 'Pequenas células <5 (0–4) · escudo M1+M2'}</span>
            </div>
          </aside>
        </div>

        <div class="ws-flow-strip" role="region" aria-label="${isEn ? 'Shared Repository Flow' : 'Fluxo do Repositório Único'}">
          <span class="ws-flow-node">${icons.bronzeRepo ? icons.bronzeRepo(18, 'ico-inline') : ''} <span>${isEn ? '132 Raw DBCs' : '132 arquivos DBC'}</span></span>
          <span class="ws-flow-arrow" aria-hidden="true">→</span>
          <span class="ws-flow-node">${isTech ? (isEn ? 'Neutral Bronze' : 'Bronze Neutro') : (isEn ? 'Unified Base' : 'Base Única')}</span>
          <span class="ws-flow-arrow" aria-hidden="true">→</span>
          <span class="ws-flow-node" style="border-color:rgba(16,185,129,0.45);">${icons.shieldPediatric ? icons.shieldPediatric(18, 'ico-inline') : ''} <span>${isEn ? 'Barrier 0–17y' : 'Barreira 0–17a'}</span></span>
          <span class="ws-flow-arrow" aria-hidden="true">→</span>
          <span class="ws-flow-node" style="border-color:rgba(34,211,238,0.45);">${icons.menuGate ? icons.menuGate(18, 'ico-inline') : ''} <span>${isEn ? 'Protocol Review Gate' : 'Menu Especial'}</span></span>
          <span class="ws-flow-arrow" aria-hidden="true">→</span>
          <span class="ws-flow-node mono" style="color:var(--viz-cyan);">A · B · C</span>
        </div>
      </section>

      <section aria-label="${isEn ? 'Reading Lens Selector' : 'Seletor de Modo de Leitura'}">
        <div class="ws-lens-portal-bar" role="group" aria-label="${isEn ? 'Choose Executive or Technical view' : 'Escolher visão Executiva ou Técnica'}">
          <button type="button" class="ws-lens-portal-btn ws-neon-panel ${!isTech ? 'active-exec' : ''}" style="--neon-delay:-1.2s;" data-cover-lens="executive" aria-pressed="${!isTech ? 'true' : 'false'}">
            <div style="display:flex; justify-content:space-between; width:100%; align-items:center; gap:8px;">
              <span class="badge badge-cyan">01 · ${isEn ? 'EXECUTIVE ANALYSIS' : 'ANÁLISE EXECUTIVA'}</span>
              ${!isTech ? `<span class="badge badge-success">${isEn ? 'Selected' : 'Ativo'}</span>` : ''}
            </div>
            <strong style="font-size:15.5px;">${isEn ? 'Managers, Students, Teachers & Public' : 'Gestores, Estudantes, Professores & Público'}</strong>
            <span class="muted" style="font-size:12.5px; line-height:1.45;">${isEn ? 'Plain-language explanations, visual summaries, and clear health context without raw file paths or code jargon.' : 'Linguagem clara e acessível, sínteses visuais e contexto de saúde pública sem jargões de código ou caminhos de pastas.'}</span>
          </button>
          <button type="button" class="ws-lens-portal-btn ws-neon-panel is-tech-tone ${isTech ? 'active-tech' : ''}" style="--neon-delay:-2.4s;" data-cover-lens="technical" aria-pressed="${isTech ? 'true' : 'false'}">
            <div style="display:flex; justify-content:space-between; width:100%; align-items:center; gap:8px;">
              <span class="badge badge-indigo">02 · ${isEn ? 'TECHNICAL ANALYSIS' : 'ANÁLISE TÉCNICA'}</span>
              ${isTech ? `<span class="badge badge-success">${isEn ? 'Selected' : 'Ativo'}</span>` : ''}
            </div>
            <strong style="font-size:15.5px;">${isEn ? 'Engineers, Analysts & Researchers' : 'Engenheiros, Analistas & Pesquisadores'}</strong>
            <span class="muted" style="font-size:12.5px; line-height:1.45;">${isEn ? 'Full ICD-10 coding rules, Bronze/DuckDB pipelines, SQL queries, CLI commands, and audit provenance.' : 'Regras CID-10 completas, pipelines Bronze/DuckDB, consultas SQL, comandos CLI e rastreabilidade de auditoria.'}</span>
          </button>
        </div>
      </section>

      ${renderModeSummaryPanel(ctx, m, { idAttr: 'unifiedNicheSection', useNeon: true })}

      <section class="ws-portal-grid" style="margin-top:16px;" aria-label="${isEn ? 'Evidence and Governance Paths' : 'Aprofundamento e Governança'}">
        ${isTech ? `
        <div class="ws-portal-card tech ws-neon-panel is-tech-tone" style="--neon-delay:-5.2s;">
          <div>
            <h3 style="font-size:16px; margin:0 0 4px;">${isEn ? 'Technical Architecture & Audit' : 'Arquitetura Técnica & Auditoria'}</h3>
            <p class="muted" style="margin:0; font-size:12.5px; line-height:1.5;">${isEn ? 'Inspect the 7 barriers, DuckDB/Pandera, SQLite Star Schema, PBIP, and JSONL logs.' : 'Inspecione as 7 barreiras, DuckDB/Pandera, Star Schema SQLite, PBIP e logs reais JSONL.'}</p>
          </div>
          <button type="button" style="min-height:40px; justify-content:center; border-color:var(--viz-indigo); color:var(--text);" data-ws-route="engineering/architecture">
            ${isEn ? 'Open Technical Workbench →' : 'Abrir Workbench Técnico →'}
          </button>
        </div>
        <div class="ws-portal-card exec ws-neon-panel is-emerald-tone" style="--neon-delay:-6.4s;">
          <div>
            <h3 style="font-size:16px; margin:0 0 4px;">${isEn ? 'Build Journal, PDFs & External Validation' : 'Diário de Construção, PDFs & Validação Externa'}</h3>
            <p class="muted" style="margin:0; font-size:12.5px; line-height:1.5;">${isEn ? 'First-person audit chronology, bilingual PDFs, and ongoing external validation (started 2026-12-23).' : 'Cronologia de auditoria em 1ª pessoa, PDFs bilíngues e validação externa em progresso (desde 23/12/2026).'}</p>
          </div>
          <button type="button" style="min-height:40px; justify-content:center;" data-ws-route="docs/build-journal">
            ${isEn ? 'Open Build Journal & Validation →' : 'Abrir Diário & Validação →'}
          </button>
        </div>
        ` : `
        <div class="ws-portal-card exec ws-neon-panel" style="--neon-delay:-5.2s;">
          <div>
            <h3 style="font-size:16px; margin:0 0 4px;">${isEn ? 'Evidence charts and limitations' : 'Gráficos de evidências e limitações'}</h3>
            <p class="muted" style="margin:0; font-size:12.5px; line-height:1.55;">${isEn ? 'Simplified reading of the main findings, age bands, and the limits of what AIHs can measure.' : 'Leitura simplificada dos principais achados, das faixas etárias e dos limites do que as AIHs permitem medir.'}</p>
          </div>
          <button type="button" style="min-height:44px; justify-content:center;" data-ws-route="research/charts">
            ${isEn ? 'Explore charts and indicators →' : 'Explorar gráficos e indicadores →'}
          </button>
          <p class="muted" style="margin:2px 0 0; font-size:11.5px;">${isEn ? 'Need SQL, pipeline barriers, or logs? Switch to Technical mode above.' : 'Precisa de SQL, barreiras do pipeline ou registros técnicos? Alterne para o modo Técnico acima.'}</p>
        </div>
        <div class="ws-portal-card exec ws-neon-panel is-emerald-tone" style="--neon-delay:-6.4s;">
          <div>
            <h3 style="font-size:16px; margin:0 0 4px;">${isEn ? 'Development diary and external validation' : 'Diário de desenvolvimento e validação externa'}</h3>
            <p class="muted" style="margin:0; font-size:12.5px; line-height:1.55;">${isEn ? 'Transparent development history, bilingual PDF diary editions, and external validation in progress since 2026-12-23 (N=11 anonymized responses, 2A: 9 · 2B: 2 · 2C: 0).' : 'Histórico transparente do desenvolvimento, versões bilíngues do diário em PDF e validação externa em andamento desde 23/12/2026 (N=11 respostas anonimizadas, 2A: 9 · 2B: 2 · 2C: 0).'}</p>
          </div>
          <button type="button" style="min-height:44px; justify-content:center;" data-ws-route="docs/build-journal">
            ${isEn ? 'Open diary and validation →' : 'Abrir diário e validação →'}
          </button>
        </div>
        `}
      </section>

      <footer class="q-card ws-neon-panel" style="margin-top:16px; padding:14px 20px; --neon-delay:-7.2s;">
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px;">
          <div>
            <span style="font-weight:700;">${esc(cfg.creatorName)}</span>
            <span class="muted mono" style="font-size:12px;"> (@${esc(cfg.creatorHandle)})</span>
            <span class="muted" style="font-size:12.5px;"> · ${esc(isEn ? cfg.backgroundEn : cfg.backgroundPt)} · ${esc(isEn ? cfg.academicStatusEn : cfg.academicStatusPt)}</span>
          </div>
          <div class="badges">
            <span class="badge badge-muted mono">Apache-2.0</span>
            <span class="badge badge-muted mono">${shaTotal} SHA-256</span>
            <span class="badge badge-muted mono">${testTotal} Pytest</span>
            <span class="badge badge-violet">${isEn ? 'Publication: In Preparation' : 'Publicação: Em preparação'}</span>
          </div>
        </div>
        <div class="ws-cover-meta-line">
          <span>${isEn ? 'Stack:' : 'Stack:'} Python 3.12 · Pandas · DuckDB · Pandera · SQLite Star Schema · Streamlit · Power BI (.pbip)</span>
          <span>${originText}</span>
        </div>
        <p class="muted" style="margin:6px 0 0; font-size:11.5px;">
          ${isEn
            ? 'Status: Studies A/B/C 2015–2025 internally checked (132/132 MG DBCs) · External validation in progress (since 2026-12-23) · Seal: IN DEVELOPMENT.'
            : 'Status: Estudos A/B/C 2015–2025 verificados internamente (132/132 DBCs MG) · Validação externa em progresso (desde 23/12/2026) · Selo: IN DEVELOPMENT.'}
        </p>
      </footer>
    `;
  }

  function renderNicheHubPage(ctx, m, nicheKey) {
    const { isEn, escapeHtml: esc, state } = ctx;
    const nav = getNavState(state);
    const isTech = nav.lens === 'technical';
    const fmtDec = (v) => (v === null || v === undefined ? '' : (isEn ? String(v) : String(v).replace('.', ',')));
    const fmtRateUnit = isEn ? '/100k' : '/100 mil';
    const fmtSup = (d) => (isEn && d === 'supr.' ? 'suppr.' : d);
    const icons = global.NICHE_ICONS || {};
    const nd = global.PEDIATRIC_NICHES_DATA || {};
    const isA = nicheKey === 'niche-mental-health';
    const isB = nicheKey === 'niche-scorpionism';
    const studyId = isA ? 'study_a_pediatric_mh' : (isB ? 'study_b_scorpionism' : 'study_c_covid19');
    const histRec = m.histRec || {};
    const histCapV = Number(((m.histEpidemio || {}).chapter_v_by_age || {}).total_chapter_v_primary_aihs || 0);
    const histSecCapV = Number(((m.histEpidemio || {}).secondary_chapter_v || {}).secondary_chapter_v_aih_count ?? ((m.histEpidemio || {}).secondary_chapter_v || {}).total_secondary_chapter_v_aihs ?? 0);
    const histSelfHarm = Number(((m.histEpidemio || {}).self_harm_x60_x84 || {}).total_self_harm_aihs || 0);
    const aAgeTotals = ((m.histEpidemio || {}).chapter_v_by_age || {}).age_totals || {};

    let spec;
    if (isA) {
      spec = {
        accent: 'niche-indigo',
        badgeCls: 'badge-indigo',
        statusCls: 'badge-success',
        statusTxt: isEn ? '132/132 Validated (2015–2025)' : '132/132 Validadas (2015–2025)',
        iconHtml: icons.mentalHealth ? icons.mentalHealth(42) : 'A',
        codeLabel: isEn ? 'Niche A · Mental Health' : 'Nicho A · Saúde Mental',
        icdPill: 'F00–F99 · X60–X84',
        title: isEn ? 'Pediatric Mental Health & Self-Harm Surveillance' : 'Saúde Mental Infantojuvenil & Vigilância X60–X84',
        territory: isEn ? 'Montes Claros/MG · 0–17y strictly' : 'Montes Claros/MG · 0–17 anos (recorte estrito)',
        methodHighlightTitle: isEn ? 'Essential Methodological Note · Unit of Analysis' : 'Nota Metodológica Essencial · Unidade de Análise',
        methodHighlightBody: isTech
          ? (isEn ? 'Each row represents a unique inpatient billing authorization (N_AIH), not a longitudinal patient key. Self-harm (X60–X84) is tracked in a separate non-additive layer, and F012 coding anomalies are flagged non-destructively.' : 'Cada linha corresponde a uma autorização de internação (N_AIH único), sem chave longitudinal de paciente. Autolesão (X60–X84) permanece em camada independente não aditiva e casos atípicos F012 são sinalizados sem exclusão.')
          : (isEn ? 'Numbers count hospital admission records (AIHs), not unique children and adolescents—one person may appear more than once. Self-harm records are analyzed separately and never labeled automatically as suicide attempts.' : 'Os números contam internações hospitalares registradas (AIHs), e não crianças e adolescentes únicos — a mesma pessoa pode ter mais de uma internação. Registros de autolesão ficam em camada separada e nunca são classificados automaticamente como tentativa de suicídio.'),
        q6: isTech ? [
          [isEn ? 'What is it?' : 'O que é?', isEn ? 'Inpatient RD AIHs coded in ICD-10 Chapter V (F00–F99) plus independent X60–X84 surveillance.' : 'AIHs RD hospitalares no Capítulo V da CID-10 (F00–F99), acompanhadas de camada independente para X60–X84.'],
          [isEn ? 'Why does it matter?' : 'Por que importa?', isEn ? 'Enables auditable epidemiological monitoring, separating clinical anomalies (F012 and <1y depressive-episode flag) from aggregate trends.' : 'Viabiliza monitoramento epidemiológico auditável, separando anomalias clínicas (F012 e alerta <1 ano para episódio depressivo) das tendências agregadas.'],
          [isEn ? 'Who is the target population?' : 'Qual é a população-alvo?', isEn ? 'Residents of Montes Claros (MUNIC_RES = 314330), strictly aged 0–17 years (COD_IDADE normalized).' : 'Residentes em Montes Claros (MUNIC_RES = 314330), exclusivamente de 0 a 17 anos (COD_IDADE normalizado).'],
          [isEn ? 'What is the data source?' : 'Qual é a fonte dos dados?', isEn ? 'data/raw/sihsus/ · 132 RDMG1501..2512.dbc files (2015–2025).' : 'data/raw/sihsus/ · 132 arquivos RDMG1501..2512.dbc (2015–2025).'],
          [isEn ? 'Which method is used?' : 'Qual é o método utilizado?', isEn ? 'Stage reconciliation, SIGTAP F012 cross-audit, SQLite Star Schema (SQL == Python), and <5 suppression.' : 'Reconciliação por etapas, auditoria SIGTAP F012, Star Schema SQLite (SQL == Python) e supressão <5.'],
          [isEn ? 'What is the current status?' : 'Qual é a situação atual?', isEn ? '132/132 competencies validated and reconciled (46,134 facts; 715 in Chapter V).' : '132 de 132 competências validadas e reconciliadas (46.134 fatos; 715 no Capítulo V).']
        ] : [
          [isEn ? 'What is it?' : 'O que é?', isEn ? 'Public hospital admissions related to mental and behavioral health in children and adolescents.' : 'Internações na rede pública relacionadas à saúde mental e ao comportamento de crianças e adolescentes.'],
          [isEn ? 'Why does it matter?' : 'Por que importa?', isEn ? 'Helps managers, teachers, and families understand youth mental health patterns with clarity and rigor.' : 'Auxilia gestores, educadores e famílias a compreender padrões de saúde mental infantojuvenil com clareza e rigor.'],
          [isEn ? 'Who is the target population?' : 'Qual é a população-alvo?', isEn ? 'Residents of Montes Claros (MG) aged 0 to 17 years — adults are completely excluded.' : 'Residentes de Montes Claros (MG) de 0 a 17 anos — registros de adultos são integralmente excluídos.'],
          [isEn ? 'What is the data source?' : 'Qual é a fonte dos dados?', isEn ? 'Official Brazilian Ministry of Health public records (DATASUS / SIH/SUS), covering 2015 to 2025.' : 'Base pública oficial do Ministério da Saúde (DATASUS / SIH/SUS), cobrindo o período de 2015 a 2025.'],
          [isEn ? 'Which method is used?' : 'Qual é o método utilizado?', isEn ? 'Strict age verification, automatic removal of identifying details, clinical review alerts, and gated human approval.' : 'Conferência rigorosa da faixa etária, remoção de dados identificáveis, alertas clínicos e validação humana por etapas.'],
          [isEn ? 'What is the current status?' : 'Qual é a situação atual?', isEn ? 'Full 11-year historical series (2015–2025) reviewed and verified.' : 'Série histórica completa de 11 anos (2015–2025) revisada e verificada.']
        ],
        kpis: [
          { lbl: isEn ? 'Accepted 0–17 AIHs' : 'AIHs 0–17 Aceitas', val: Number(histRec.final_validated || 46134).toLocaleString(isEn ? 'en-US' : 'pt-BR'), sub: isEn ? '2015–2025 · 132/132m' : '2015–2025 · 132/132m', cls: 'accent-indigo' },
          { lbl: isEn ? 'Primary Chapter V' : 'Cap. V Principal', val: (histCapV || 715).toLocaleString(isEn ? 'en-US' : 'pt-BR'), sub: 'F00–F99', cls: 'accent-cyan' },
          { lbl: isEn ? 'Secondary Cap. V' : 'Cap. V Secundário', val: String(histSecCapV), sub: isEn ? '2015–2025 · DIAGSEC1..9 · 0 verified' : '2015–2025 · DIAGSEC1..9 · 0 verif.', cls: 'accent-violet' },
          { lbl: isEn ? 'Self-Harm X60–X84' : 'Autolesão X60–X84', val: String(histSelfHarm), sub: isEn ? 'Independent layer' : 'Camada separada', cls: 'accent-rose' }
        ],
        ageTitle: isEn ? 'Chapter V Primary AIHs by Pediatric Age Stratum (2015–2025 · unequal widths: 1y, 4y, 5y, 5y, 3y)' : 'Internações de Saúde Mental por Faixa Etária (2015–2025 · larguras desiguais: 1a, 4a, 5a, 5a, 3a)',
        ageRows: AGE_ORDER.map((k, _i, arr) => {
          const raw = aAgeTotals[k];
          if (raw === 'suppr.' || raw === 'supr.' || raw === '<5' || raw === null || raw === undefined) {
            return { lbl: isEn ? k : AGE_PT[k], count: 0, display: raw === '<5' ? '<5' : (isEn ? 'suppr.' : 'supr.'), suppressed: true };
          }
          const anySup = arr.some(ak => {
            const rv = aAgeTotals[ak];
            return rv === 'suppr.' || rv === 'supr.' || rv === '<5' || rv === null || rv === undefined || (Number(rv) > 0 && Number(rv) < 5);
          });
          const rawVal = Number(raw || 0);
          const sup = (rawVal > 0 && rawVal < 5) || (anySup && rawVal === 0);
          return { lbl: isEn ? k : AGE_PT[k], count: rawVal, display: sup ? '<5' : rawVal.toLocaleString(isEn ? 'en-US' : 'pt-BR'), suppressed: sup };
        }),
        barCls: 'bar-indigo',
        coverageExec: isEn ? 'All 12 months of every year from 2015 through 2025 (132 months total) are already analyzed and verified for Montes Claros (MG).' : 'Todos os 12 meses de cada ano entre 2015 e 2025 (132 meses no total) já estão analisados e verificados para Montes Claros (MG).',
        coverageTech: isEn ? 'All 132 monthly competencies (Jan 2015 – Dec 2025) are locally validated and reconciled with SQLite Star Schema (46,134 facts).' : 'Todas as 132 competências mensais (jan/2015 – dez/2025) estão validadas e reconciliadas no Star Schema SQLite (46.134 fatos).',
        cliCmd: 'python -m acquisition.cli gate-review --bronze data/bronze/RDMG_2024_2024_pediatric_bronze.parquet --study study_a_pediatric_mh --action REVIEW_AND_PROCEED',
        limits: [
          isEn ? 'Admission counts do not represent unique patients or readmissions (no persistent patient ID in public data).' : 'Contagens de internação não representam pacientes únicos nem reinternações (sem chave fixa de paciente nos dados públicos).',
          isEn ? 'X60–X84 records are kept independent and never labeled automatically as suicide attempts.' : 'Registros X60–X84 ficam independentes e nunca são rotulados automaticamente como tentativa de suicídio.',
          isEn ? 'Counts from 0 to 4 are masked as <5 (zero included beside suppressed neighbors) to protect children and adolescents (LGPD Art. 14 / ECA Digital).' : 'Contagens de 0 a 4 aparecem como <5 (zero incluído junto a vizinho suprimido) para proteger crianças e adolescentes (LGPD Art. 14 / ECA Digital).'
        ],
        extraLinks: `
          <button type="button" data-ws-route="research/charts">${isEn ? '2015–2025 Charts & Indicators →' : 'Gráficos 2015–2025 →'}</button>
          <button type="button" data-ws-route="research/icd10">${isEn ? 'ICD-10 Semantic Matrix & F01 →' : 'Matriz Semântica CID-10 & F01 →'}</button>
        `
      };
    } else if (isB) {
      const b = nd.study_b_scorpionism;
      const bFull = (global.BC_SERIES_2015_2025 || {}).study_b_scorpionism;
      const urlPeriod = new URLSearchParams(global.location.search).get('period');
      if (urlPeriod === '2024' || urlPeriod === '2015-2025') global.__bcPeriodFilter = urlPeriod;
      const periodMode = (global.__bcPeriodFilter || '2015-2025');
      const use2024 = periodMode === '2024';
      const activeTotal = use2024 ? b.primaryAihs : (bFull ? bFull.totalAih : b.primaryAihs);
      const activeRows = (!use2024 && bFull) ? bFull.ageStrata : b.ageRows;
      spec = {
        accent: 'niche-amber',
        badgeCls: 'badge-warning',
        statusCls: 'badge-cyan',
        statusTxt: isEn ? '2015–2025 Verified (132/132 months)' : '2015–2025 Verificado (132/132 meses)',
        iconHtml: icons.scorpionism ? icons.scorpionism(42) : 'B',
        codeLabel: isEn ? 'Niche B · Envenoming Surveillance' : 'Nicho B · Vigilância de Acidentes Escorpiônicos',
        icdPill: b.icdPill,
        title: isEn ? 'Pediatric Scorpionism (Minas Gerais)' : 'Escorpionismo Pediátrico (Minas Gerais)',
        territory: isEn ? 'Minas Gerais · 0–17y strictly · IBGE 2022 = 4,517,400' : 'Minas Gerais · Faixa Estrita de 0 a 17 Anos · IBGE 2022 = 4.517.400',
        methodHighlightTitle: isEn ? 'Essential Methodological Note · Hospital vs. Mild Cases' : 'Nota Metodológica Essencial · Internação vs. Casos Leves',
        methodHighlightBody: isTech
          ? (isEn ? 'Tracks inpatient DIAG_PRINC=T63.2 admissions cross-checked against DIAGSEC1..9=X22 across 132 DBCs (2015–2025: 5,515 T63.2 AIHs; 3,209 paired with X22; 256 X22 without T63.2; 416 in 2024). Mild outpatient stings belong to SINAN.' : 'Monitora internações DIAG_PRINC=T63.2 cruzadas com DIAGSEC1..9=X22 em 132 DBCs (2015–2025: 5.515 AIHs T63.2; 3.209 pareadas com X22; 256 X22 sem T63.2; 416 em 2024). Casos leves pertencem ao SINAN.')
          : (isEn ? 'These numbers show children and adolescents who needed hospital admission (5,515 AIHs in 2015–2025; 73.87% aged <=7 years)—mild stings treated only at emergency rooms (SINAN) are not included.' : 'Estes números retratam apenas crianças e adolescentes internados (5.515 AIHs em 2015–2025; 73,87% com <=7 anos) — picadas leves atendidas em pronto-socorro (SINAN) não entram nesta base.'),
        q6: isTech ? [
          [isEn ? 'What is it?' : 'O que é?', isEn ? 'Inpatient DIAG_PRINC=T63.2 admissions paired with DIAGSEC1..9=X22 external-cause audit (2015–2025).' : 'Internações hospitalares com DIAG_PRINC=T63.2 pareadas à auditoria de causa externa DIAGSEC1..9=X22 (2015–2025).'],
          [isEn ? 'Why does it matter?' : 'Por que importa?', isEn ? 'Proves one Neutral Bronze layer (14.43M raw rows -> 1.98M 0–17 AIHs) serves distinct pathologies without data duplication.' : 'Comprova que uma única camada Bronze Neutra (14,43 milhões de linhas -> 1,98 milhão de AIHs 0–17) atende a múltiplas patologias sem duplicar DBCs.'],
          [isEn ? 'Who is the target population?' : 'Qual é a população-alvo?', isEn ? 'MG statewide pediatric population aged 0–17y (IBGE Censo 2022 fixed denominator: 4,517,400; 12,447,580 adults/invalid excluded).' : 'População infantojuvenil de Minas Gerais, de 0 a 17 anos (denominador fixo IBGE Censo 2022: 4.517.400; 12.447.580 adultos/inválidos excluídos).'],
          [isEn ? 'What is the data source?' : 'Qual é a fonte dos dados?', isEn ? 'data/raw/sihsus/ · 132 MG DBCs (2015–2025) reconciled with zero extra downloads.' : 'data/raw/sihsus/ · 132 DBCs mensais de MG (2015–2025) reconciliados sem downloads extras.'],
          [isEn ? 'Which method is used?' : 'Qual é o método utilizado?', isEn ? 'Neutral Bronze -> Barrier 1 (0–17) -> N_AIH deduplication -> 2D complementary suppression (<5) -> Garwood 95% CI.' : 'Bronze Neutro -> Barreira 1 (0–17) -> deduplicação por N_AIH -> supressão complementar 2D (<5) -> IC 95% de Garwood.'],
          [isEn ? 'What is the current status?' : 'Qual é a situação atual?', isEn ? '132/132 months (2015–2025) reconciled: 5,515 occurrence AIHs in MG (5,485 MG residents treated in MG; resident rate mean 11.04/100k/yr; cum. 121.42/100k, 95% CI 118.23–124.68).' : '132 de 132 meses (2015–2025) reconciliados: 5.515 AIHs ocorridas em MG (5.485 residentes de MG tratados em MG; taxa média 11,04/100 mil/ano; acum. 121,42/100 mil, IC 95% 118,23–124,68).']
        ] : [
          [isEn ? 'What is it?' : 'O que é?', isEn ? 'Hospitalizations occurring in MG of children and adolescents with scorpion stings across 11 calendar years (2015–2025).' : 'Internações ocorridas em MG de crianças e adolescentes por picadas de escorpião em 11 anos-calendário (2015–2025).'],
          [isEn ? 'Why does it matter?' : 'Por que importa?', isEn ? 'Highlights the vulnerability of young children (73.87% aged 7 or younger) and the Aug–Dec peak window (2,680 AIHs; 48.59%) for hospital planning.' : 'Evidencia a maior vulnerabilidade de crianças menores (73,87% até 7 anos) e a janela de pico ago–dez (2.680 AIHs; 48,59%) para planejamento hospitalar.'],
          [isEn ? 'Who is the target population?' : 'Qual é a população-alvo?', isEn ? 'Children and adolescents (0–17y) hospitalized in MG (5,515 occurrence; rates use 5,485 MG residents treated in MG, excl. outside MG).' : 'Crianças e adolescentes (0–17 anos) internados em MG (5.515 ocorrência; taxas usam 5.485 residentes de MG tratados em MG, exclui fora de MG).'],
          [isEn ? 'What is the data source?' : 'Qual é a fonte dos dados?', isEn ? 'Official DATASUS / SIH/SUS hospital records covering all 132 months from 2015 to 2025.' : 'Registros hospitalares oficiais do DATASUS / SIH/SUS, cobrindo integralmente as 132 competências mensais de 2015 a 2025.'],
          [isEn ? 'Which method is used?' : 'Qual é o método utilizado?', isEn ? 'Strict 0–17 selection, N_AIH deduplication, privacy protection (<5), and IBGE Censo 2022 rates.' : 'Recorte estrito de 0–17 anos, deduplicação por AIH, proteção de privacidade (<5) e taxas calculadas sobre o Censo IBGE 2022.'],
          [isEn ? 'What is the current status?' : 'Qual é a situação atual?', isEn ? 'Full 2015–2025 series verified (5,515 admissions; 416 in 2024).' : 'Série completa de 2015–2025 verificada (5.515 internações; 416 em 2024).']
        ],
        kpis: use2024 ? [
          { lbl: isEn ? 'Pediatric Universe (2024)' : 'Base Pediátrica 0–17 (2024)', val: b.denominatorAihs.toLocaleString(isEn ? 'en-US' : 'pt-BR'), sub: isEn ? 'Zero adults 18+' : 'Zero adultos 18+', cls: 'accent-cyan' },
          { lbl: isEn ? 'Scorpionism AIHs (T63.2)' : 'Internações T63.2', val: String(b.primaryAihs), sub: isEn ? 'MG · 2024 slice' : 'MG · recorte 2024', cls: 'accent-amber' },
          { lbl: isEn ? 'X22 Cause / Confirmed' : 'Causa X22 / Confirmadas', val: `${b.secondaryX22} / ${b.pairedT632X22}`, sub: isEn ? '2024 cross-checked' : '2024 cruzadas', cls: 'accent-rose' },
          { lbl: isEn ? 'Mean Stay · Deaths' : 'Média Permanência · Óbitos', val: `${fmtDec(b.meanLosDays)}d · ${b.deathsPublicDisplay}`, sub: isEn ? 'Deaths <5 protected' : 'Óbitos <5 protegidos', cls: 'accent-emerald' }
        ] : [
          { lbl: isEn ? 'Pediatric Universe (2015–2025)' : 'Base Pediátrica 0–17 (2015–2025)', val: (bFull ? bFull.bronzePediatricUniverse : b.denominatorAihs).toLocaleString(isEn ? 'en-US' : 'pt-BR'), sub: isEn ? '132 DBCs · Zero adults 18+' : '132 DBCs · Zero adultos 18+', cls: 'accent-cyan' },
          { lbl: isEn ? 'Scorpionism AIHs (T63.2 · MG occ.)' : 'Internações T63.2 (ocorr. MG)', val: activeTotal.toLocaleString(isEn ? 'en-US' : 'pt-BR'), sub: isEn ? '416 AIHs in 2024 · Peak 2020 (647)' : '416 AIHs em 2024 · Pico 2020 (647)', cls: 'accent-amber' },
          { lbl: isEn ? 'Mean Annual Resident Rate / 100k' : 'Taxa Média Anual Residente / 100 mil', val: isEn ? '11.04/yr' : '11,04/ano', sub: bFull ? `${isEn ? 'MG res. treated in MG = 5,485 · Cum. 11y:' : 'Res. MG em MG = 5.485 · Acum. 11a:'} ${fmtDec(bFull.rate100k.cumulative_rate_per_100k)}/100k (${isEn ? 'IBGE 2022 fixed' : 'IBGE 2022 fixo'})` : 'IBGE 2022 MG 0–17 (4.517.400)', cls: 'accent-rose' },
          { lbl: isEn ? 'ICU · Hospital Deaths · LOS' : 'UTI · Óbitos Hosp. · Perm.', val: bFull ? `${bFull.icuYesDisplay} · ${bFull.deathYesDisplay} · ${fmtDec(bFull.los.median)}d` : (isEn ? '405 · 70 · 2.0d' : '405 · 70 · 2,0d'), sub: isEn ? 'Median LOS 2.0d (IQR 1–2)' : 'Mediana 2,0d (IIQ 1–2)', cls: 'accent-emerald' }
        ],
        ageTitle: use2024
          ? (isEn ? 'Scorpionism Pediatric Admissions by Age Group (MG, 2024)' : 'Internações Pediátricas por Escorpionismo por Faixa Etária (MG, 2024)')
          : (isEn ? 'Scorpionism Pediatric Admissions by Age Group (MG, 2015–2025)' : 'Internações Pediátricas por Escorpionismo por Faixa Etária (MG, 2015–2025)'),
        ageRows: activeRows.map(r => ({ lbl: isEn ? r.stratumEn : r.stratumPt, count: r.count, display: r.display, suppressed: r.suppressed, pct: r.pct, rate100k: r.rate100k, ciLow: r.ciLow, ciHigh: r.ciHigh })),
        barCls: 'bar-amber',
        coverageExec: isEn ? 'All 132 months (2015–2025) across Minas Gerais are reconciled (14.43 million admissions scanned, 1,982,744 pediatric records retained).' : 'Todos os 132 meses (2015–2025) em Minas Gerais estão reconciliados (14,43 milhões de internações lidas, 1.982.744 registros pediátricos retidos).',
        coverageTech: isEn ? 'Verified across all 132 MG monthly DBCs (RDMG1501..2512.dbc, 14,430,324 raw rows scanned; 5,515 T63.2 AIHs deduplicated by N_AIH; <=7y = 4,074 [73.87%]; <=10y = 4,869 [88.29%]).' : 'Verificado nos 132 DBCs mensais de MG (RDMG1501..2512.dbc, 14.430.324 registros varridos; 5.515 AIHs T63.2 deduplicadas por N_AIH; <=7a = 4.074 [73,87%]; <=10a = 4.869 [88,29%]).',
        cliCmd: b.cliCmd,
        bcFull: bFull || null,
        periodMode,
        limits: [
          isEn ? 'Hospitalized SUS cases only (mild outpatient stings, time-to-antivenom, vial counts, and pre-hospital deaths require SINAN/SIM).' : 'Apenas internações SUS (casos leves/ambulatoriais, tempo até soro, ampolas e óbitos pré-hospitalares exigem SINAN/SIM).',
          isEn ? 'External-cause pairing depends on hospital recording completeness (3,209 of 5,515 T63.2 AIHs carried X22 in 2015–2025; 223 of 416 in 2024).' : 'O pareamento da causa externa depende do preenchimento hospitalar (3.209 de 5.515 AIHs T63.2 trouxeram X22 em 2015–2025; 223 de 416 em 2024).',
          isEn ? 'Rates use IBGE Censo 2022 (4,517,400) as a fixed denominator; small cells <5 are protected by 2D complementary suppression.' : 'Taxas usam o IBGE Censo 2022 (4.517.400) como denominador fixo; células <5 recebem supressão complementar 2D.'
        ],
        extraLinks: ''
      };
    } else {
      const c = nd.study_c_covid19;
      const cFull = (global.BC_SERIES_2015_2025 || {}).study_c_covid19;
      const urlPeriod = new URLSearchParams(global.location.search).get('period');
      if (urlPeriod === '2024' || urlPeriod === '2015-2025') global.__bcPeriodFilter = urlPeriod;
      const periodMode = (global.__bcPeriodFilter || '2015-2025');
      const use2024 = periodMode === '2024';
      const activeTotal = use2024 ? c.unionTotal : (cFull ? cFull.totalAih : c.unionTotal);
      const activeRows = (!use2024 && cFull) ? cFull.ageStrata : c.ageRows;
      spec = {
        accent: 'niche-emerald',
        badgeCls: 'badge-teal',
        statusCls: 'badge-cyan',
        statusTxt: isEn ? '2020–2025 Active (72/72m · 2015–2019 = 0 control)' : '2020–2025 Ativo (72/72m · 2015–2019 = 0 controle)',
        iconHtml: icons.covid19 ? icons.covid19(42) : 'C',
        codeLabel: isEn ? 'Niche C · COVID-19 Surveillance' : 'Nicho C · Vigilância COVID-19',
        icdPill: c.icdPill,
        title: isEn ? 'Pediatric COVID-19 (Minas Gerais)' : 'COVID-19 Pediátrica (Minas Gerais)',
        territory: isEn ? 'Minas Gerais · 0–17y strictly · IBGE 2022 = 4,517,400' : 'Minas Gerais · Faixa Estrita de 0 a 17 Anos · IBGE 2022 = 4.517.400',
        methodHighlightTitle: isEn ? 'Essential Methodological Finding · B34.2 vs. U07.1 / U07.2 & 2015–2019' : 'Achado Metodológico Essencial · B34.2 vs. U07.1/U07.2 & 2015–2019',
        methodHighlightBody: isTech
          ? (isEn ? 'Across 2015–2025 (1,982,744 pediatric AIHs), 2015–2019 is structurally zero (pre-pandemic). In 2020–2025, all 3,992 AIHs (150 in 2024) are coded under B34.2 while WHO U07.1/U07.2 remained empirically 0 due to SIH/SUS billing rules.' : 'Em 2015–2025 (1.982.744 AIHs pediátricas), 2015–2019 é zero estrutural (pré-pandemia). Em 2020–2025, todas as 3.992 AIHs (150 em 2024) usam B34.2, enquanto U07.1/U07.2 ficaram em 0 por regra de faturamento do SIH/SUS.')
          : (isEn ? 'Key finding: 2015–2019 had 0 COVID-19 AIH records (pre-pandemic). Between 2020 and 2025, all 3,992 MG occurrence AIHs (150 AIHs in 2024) appear under B34.2—not U07.1/U07.2—with infants <1 year representing 37.05% (1,479 AIHs).' : 'Descoberta essencial: 2015–2019 teve 0 registros de AIH (pré-pandemia). Entre 2020 e 2025, todas as 3.992 AIHs de ocorrência em MG (150 AIHs em 2024) estão em B34.2 — e não em U07.1/U07.2 — com bebês <1 ano somando 37,05% (1.479 AIHs).'),
        q6: isTech ? [
          [isEn ? 'What is it?' : 'O que é?', isEn ? 'Deduplicated union of B34.2/U07.1/U07.2 in DIAG_PRINC/DIAGSEC1..9 across the active 2020–2025 pandemic window (with 2015–2019 scanned only as a pre-pandemic negative control).' : 'União deduplicada de B34.2, U07.1 e U07.2 em DIAG_PRINC/DIAGSEC1..9 na janela ativa de 2020–2025 (usando 2015–2019 apenas como controle negativo pré-pandêmico).'],
          [isEn ? 'Why does it matter?' : 'Por que importa?', isEn ? 'Documents 100% B34.2 billing concentration and contrasts infant volume (<1y: 1,479 AIHs) vs. adolescent hospital severity (15–17y: 18.29% ICU, 5.12% death).' : 'Documenta a concentração integral em B34.2 e contrasta o volume em lactentes (<1 ano: 1.479 AIHs) com a gravidade hospitalar em adolescentes (15–17 anos: 18,29% UTI e 5,12% óbito).'],
          [isEn ? 'Who is the target population?' : 'Qual é a população-alvo?', isEn ? 'MG statewide pediatric population aged 0–17y (IBGE Censo 2022 = 4,517,400; 12,447,580 adults/invalid excluded).' : 'População infantojuvenil de Minas Gerais, de 0 a 17 anos (IBGE Censo 2022 = 4.517.400; 12.447.580 adultos/inválidos excluídos).'],
          [isEn ? 'What is the data source?' : 'Qual é a fonte dos dados?', isEn ? 'data/raw/sihsus/ · 72 active MG DBCs (2020–2025, from first recorded AIH entries) over the shared 132-DBC Neutral Bronze.' : 'data/raw/sihsus/ · 72 DBCs mensais ativos de MG (2020–2025, a partir dos primeiros registros de AIH) sobre a camada Bronze Neutra de 132 DBCs.'],
          [isEn ? 'Which method is used?' : 'Qual é o método utilizado?', isEn ? 'Neutral Bronze -> Barrier 1 (0–17) -> N_AIH deduplication -> 2D suppression (<5) -> Garwood 95% CI.' : 'Bronze Neutro -> Barreira 1 (0–17) -> deduplicação por N_AIH -> supressão 2D (<5) -> IC 95% de Garwood.'],
          [isEn ? 'What is the current status?' : 'Qual é a situação atual?', isEn ? 'Active 2020–2025 window reconciled (72/72m: 3,992 occurrence AIHs in MG; 3,967 MG residents treated in MG; mean 14.64/100k/yr; cum. 87.82/100k, 95% CI 85.10–90.59); 2015–2019 confirmed 0.' : 'Janela ativa 2020–2025 reconciliada (72/72m: 3.992 AIHs ocorridas em MG; 3.967 residentes de MG tratados em MG; média 14,64/100 mil/ano; acum. 87,82/100 mil, IC 95% 85,10–90,59); 2015–2019 confirmado em 0.']
        ] : [
          [isEn ? 'What is it?' : 'O que é?', isEn ? 'Hospital admissions of children and adolescents with COVID-19 coding in the active 2020–2025 window (from the first recorded AIH entries in 2020; 2015–2019 checked as 0 baseline).' : 'Internações hospitalares de crianças e adolescentes por COVID-19 na janela ativa de 2020–2025 (a partir dos primeiros registros de AIH em 2020; 2015–2019 verificado como base zero).'],
          [isEn ? 'Why does it matter?' : 'Por que importa?', isEn ? 'Shows how hospital volume peaked in 2021 (1,738 AIHs) and concentrated heavily in infants (<1y) while avoiding U07.1 coding traps.' : 'Evidencia o pico de internações em 2021 (1.738 AIHs) e a concentração em lactentes (<1 ano), evitando erros de leitura pelo código U07.1.'],
          [isEn ? 'Who is the target population?' : 'Qual é a população-alvo?', isEn ? 'Children and adolescents (0–17y) hospitalized in MG (3,992 occurrence; rates use 3,967 MG residents treated in MG, excl. outside MG).' : 'Crianças e adolescentes (0–17 anos) internados em MG (3.992 ocorrência; taxas usam 3.967 residentes de MG tratados em MG, exclui fora de MG).'],
          [isEn ? 'What is the data source?' : 'Qual é a fonte dos dados?', isEn ? 'Official DATASUS / SIH/SUS hospital records for the 72 active months (2020–2025), backed by 2015–2019 negative-control verification.' : 'Registros hospitalares oficiais do DATASUS / SIH/SUS nos 72 meses ativos (2020–2025), com controle negativo verificado em 2015–2019.'],
          [isEn ? 'Which method is used?' : 'Qual é o método utilizado?', isEn ? 'Strict 0–17 selection, N_AIH deduplication, privacy protection (<5), and IBGE Censo 2022 rates.' : 'Recorte estrito de 0–17 anos, deduplicação por AIH, proteção de privacidade (<5) e taxas calculadas sobre o Censo IBGE 2022.'],
          [isEn ? 'What is the current status?' : 'Qual é a situação atual?', isEn ? 'Active 2020–2025 series verified (72/72 months; 3,992 AIHs; 150 in 2024).' : 'Série ativa 2020–2025 verificada (72/72 meses; 3.992 internações; 150 em 2024).']
        ],
        kpis: use2024 ? [
          { lbl: isEn ? 'Pediatric Universe (2024)' : 'Base Pediátrica 0–17 (2024)', val: c.denominatorAihs.toLocaleString(isEn ? 'en-US' : 'pt-BR'), sub: isEn ? 'Zero adults 18+' : 'Zero adultos 18+', cls: 'accent-cyan' },
          { lbl: isEn ? 'Primary Diagnosis (B34.2)' : 'Diagnóstico Principal (B34.2)', val: String(c.b342Primary), sub: isEn ? '2024 slice' : 'Recorte 2024', cls: 'accent-emerald' },
          { lbl: isEn ? 'Secondary Only (B34.2)' : 'Apenas Secundário (B34.2)', val: String(c.b342Secondary), sub: isEn ? `Total union = ${c.unionTotal}` : `Total único = ${c.unionTotal}`, cls: 'accent-teal' },
          { lbl: isEn ? 'Codes U07.1 / U07.2' : 'Códigos U07.1 / U07.2', val: String(c.u071u072Count), sub: isEn ? 'Confirmed absent in SIH' : 'Ausentes no SIH/SUS', cls: 'accent-amber' }
        ] : [
          { lbl: isEn ? 'Pediatric Universe (2015–2025)' : 'Base Pediátrica 0–17 (2015–2025)', val: (cFull ? cFull.bronzePediatricUniverse : c.denominatorAihs).toLocaleString(isEn ? 'en-US' : 'pt-BR'), sub: isEn ? '2015–2019 = 0 pre-pandemic' : '2015–2019 = 0 pré-pandemia', cls: 'accent-cyan' },
          { lbl: isEn ? 'COVID-19 AIHs (2020–2025 · MG occ.)' : 'Internações B34.2 (ocorr. MG)', val: activeTotal.toLocaleString(isEn ? 'en-US' : 'pt-BR'), sub: isEn ? '150 AIHs in 2024 · Peak 2021 (1,738)' : '150 AIHs em 2024 · Pico 2021 (1.738)', cls: 'accent-emerald' },
          { lbl: isEn ? 'Mean Annual Resident Rate / 100k' : 'Taxa Média Anual Residente / 100 mil', val: isEn ? '14.64/yr' : '14,64/ano', sub: cFull ? `${isEn ? 'MG res. treated in MG = 3,967 · Cum. 6y:' : 'Res. MG em MG = 3.967 · Acum. 6a:'} ${fmtDec(cFull.rate100k.cumulative_rate_per_100k)}/100k (${isEn ? 'IBGE 2022 fixed' : 'IBGE 2022 fixo'})` : 'IBGE 2022 MG 0–17 (4.517.400)', cls: 'accent-teal' },
          { lbl: isEn ? 'ICU · Hospital Deaths · LOS' : 'UTI · Óbitos Hosp. · Perm.', val: cFull ? `${cFull.icuYesDisplay} · ${cFull.deathYesDisplay} · ${fmtDec(cFull.los.median)}d` : (isEn ? '527 · 97 · 4.0d' : '527 · 97 · 4,0d'), sub: isEn ? 'Median LOS 4.0d (IQR 2–6)' : 'Mediana 4,0d (IIQ 2–6)', cls: 'accent-amber' }
        ],
        ageTitle: use2024
          ? (isEn ? 'Pediatric COVID-19 Admissions (B34.2) by Age Group (MG, 2024)' : 'Internações Pediátricas por COVID-19 (B34.2) por Faixa Etária (MG, 2024)')
          : (isEn ? 'Pediatric COVID-19 Admissions (B34.2) by Age Group (MG, 2020–2025)' : 'Internações Pediátricas por COVID-19 (B34.2) por Faixa Etária (MG, 2020–2025)'),
        ageRows: activeRows.map(r => ({ lbl: isEn ? r.stratumEn : r.stratumPt, count: r.count, display: r.display, suppressed: r.suppressed, pct: r.pct, rate100k: r.rate100k, ciLow: r.ciLow, ciHigh: r.ciHigh })),
        barCls: 'bar-emerald',
        coverageExec: isEn ? 'All 72 active months (2020–2025, from the first recorded COVID-19 AIH entries) across Minas Gerais are reconciled (3,992 MG occurrence B34.2 AIHs); 2015–2019 on the shared Bronze layer was verified as 0 pre-pandemic negative control.' : 'Todos os 72 meses ativos (2020–2025, a partir dos primeiros registros de AIH de COVID-19) em Minas Gerais estão reconciliados (3.992 AIHs B34.2 de ocorrência em MG); 2015–2019 na base Bronze compartilhada foi verificado em 0 como controle negativo pré-pandemia.',
        coverageTech: isEn ? 'Active COVID-19 extraction spans 72 MG monthly DBCs (2020–2025: 3,992 deduplicated B34.2 AIHs; U07.1/U07.2 = 0); 2015–2019 (60 DBCs) confirmed 0 false-positive records across the 132-DBC Neutral Bronze.' : 'A extração ativa de COVID-19 cobre 72 DBCs mensais de MG (2020–2025: 3.992 AIHs B34.2 deduplicadas; U07.1/U07.2 = 0); 2015–2019 (60 DBCs) confirmou 0 falsos positivos na camada Bronze Neutra de 132 DBCs.',
        cliCmd: c.cliCmd,
        bcFull: cFull || null,
        periodMode,
        limits: [
          isEn ? 'SIH/SUS uses B34.2 (100% of MG 0–17 records) rather than U07.1/U07.2; SIVEP-Gripe is required for lab-confirmed SRAG.' : 'O SIH/SUS usa B34.2 (100% dos registros MG 0–17) e não U07.1/U07.2; o SIVEP-Gripe é necessário para SRAG laboratorial.',
          isEn ? 'Cannot measure population incidence, overall fatality, vaccine effectiveness, or variants without SIVEP-Gripe, e-SUS Notifica, SIM, and SI-PNI linkage.' : 'Não mede incidência populacional, letalidade geral, efeito vacinal ou variantes sem vínculo com SIVEP-Gripe, e-SUS, SIM e SI-PNI.',
          isEn ? 'Strict 0–17 separation ensures adults never mix with Mental Health or Scorpionism populations.' : 'A separação estrita 0–17 impede mistura de adultos ou de populações com Saúde Mental e Escorpionismo.'
        ],
        extraLinks: ''
      };
    }

    const maxAge = Math.max(1, ...spec.ageRows.map(r => r.count));
    return `
      <div style="display:flex; flex-direction:column; gap:14px;">
        <section class="ws-niche-hero ${spec.accent}">
          <div class="ws-niche-hero-row">
            <div class="ws-niche-hero-main">
              <div class="ws-niche-orb" style="width:68px; height:68px;" aria-hidden="true">${spec.iconHtml}</div>
              <div class="ws-niche-hero-meta">
                <div class="badges" style="margin-bottom:6px;">
                  <span class="badge ${isTech ? 'badge-indigo' : 'badge-cyan'}">${isTech ? (isEn ? 'TECHNICAL MODE' : 'MODO TÉCNICO') : (isEn ? 'EXECUTIVE MODE' : 'MODO EXECUTIVO')}</span>
                  <span class="badge ${spec.badgeCls} mono">${esc(spec.icdPill)}</span>
                  <span class="badge ${spec.statusCls}">${esc(spec.statusTxt)}</span>
                  <span class="badge badge-success">${isEn ? '0–17y Only' : '0–17a Estrito'}</span>
                </div>
                <h2 style="margin:0 0 4px; font-size:clamp(20px, 2.4vw, 26px);">${esc(spec.title)}</h2>
                <p class="muted" style="margin:0; font-size:13px;">${esc(spec.codeLabel)} · ${esc(spec.territory)}</p>
              </div>
            </div>
            <div class="ws-niche-hero-actions">
              <button type="button" class="ws-lens-inline-toggle" data-niche-lens-toggle="${isTech ? 'executive' : 'technical'}">
                ${isTech ? (isEn ? 'Switch to Executive View' : 'Ver Modo Executivo') : (isEn ? 'Switch to Technical View' : 'Ver Modo Técnico')}
              </button>
              <button type="button" data-ws-route="cover">${isEn ? '← All Niches' : '← Todos os Nichos'}</button>
            </div>
          </div>
        </section>

        <section class="q-card">
          <p class="q-eyebrow">${isEn ? 'Overview · Scope & Evidence' : 'Visão Geral · Escopo e Evidências'}</p>
          <div class="exec-sixq-grid">
            ${spec.q6.map(([q, a], i) => `<article class="exec-sixq-card"><div class="ws-num-head"><span class="ws-num-badge">${String(i + 1).padStart(2, '0')}</span><span class="exec-sixq-label">${esc(q)}</span></div><p class="exec-sixq-body">${esc(a)}</p></article>`).join('')}
          </div>
          <div class="ws-method-highlight ${spec.accent}" style="margin-top:14px;">
            <p class="q-eyebrow" style="margin:0;">${esc(spec.methodHighlightTitle)}</p>
            <p style="margin:0; font-size:13.5px; line-height:1.6;">${esc(spec.methodHighlightBody)}</p>
          </div>
        </section>

        <section class="q-card">
          <p class="q-eyebrow">${isEn ? 'Verified Indicators · 0–17y (<5 Safe)' : 'Indicadores Verificados · 0–17a (<5 Protegidos)'}</p>
          <div class="ws-kpi-grid">
            ${spec.kpis.map(k => `<div class="kpi-tile ${k.cls}"><p class="kpi-lbl">${esc(k.lbl)}</p><p class="kpi-num mono">${esc(k.val)}</p><p class="muted">${esc(k.sub)}</p></div>`).join('')}
          </div>
          <p class="muted" style="margin:10px 0 0; font-size:11.5px;">${esc((() => {
            if (isA) {
              return isEn
                ? 'Rate note: CUMULATIVE IN PERIOD (11y): 2015–2025 — cumulative rates are NOT annual rates. Population rates use Montes Claros residents treated in MG (MUNIC_RES=314330; excl. treated outside MG) ÷ fixed IBGE Censo 2022 (97,905); mean annual 66.39/100k/yr; cum. 11y 730.30/100k (95% CI 677.74–785.85). Garwood Poisson 95% CI assumes independent events (repeat AIHs may narrow CIs).'
                : 'Nota de taxa: ACUMULADA NO PERÍODO (11a): 2015–2025 — taxas acumuladas NÃO são taxas anuais. As taxas populacionais usam residentes de Montes Claros tratados em MG (MUNIC_RES=314330; exclui fora de MG) ÷ IBGE Censo 2022 fixo (97.905); média anual 66,39/100 mil/ano; acum. 11a 730,30/100 mil (IC 95% 677,74–785,85). O IC Poisson Garwood 95% assume eventos independentes (AIHs repetidas podem estreitar ICs).';
            }
            if (spec.periodMode === '2024') {
              return isB
                ? (isEn
                  ? 'Rate note: single-year 2024 MG occurrence slice displays counts only (416 T63.2 AIHs; no resident rate division to prevent mismatch and cross-commit <5 differencing). Switch to 2015–2025 (11y) for MG resident rates.'
                  : 'Nota de taxa: o recorte anual de ocorrência em MG (2024) exibe apenas contagens (416 AIHs T63.2; sem divisão por população residente para evitar incompatibilidade e derivação <5 entre commits). Alterne para 2015–2025 (11 anos) para taxas residentes de MG.')
                : (isEn
                  ? 'Rate note: single-year 2024 MG occurrence slice displays counts only (150 B34.2 AIHs; no resident rate division to prevent mismatch and cross-commit <5 differencing). Switch to 2020–2025 (6y active) for MG resident rates.'
                  : 'Nota de taxa: o recorte anual de ocorrência em MG (2024) exibe apenas contagens (150 AIHs B34.2; sem divisão por população residente para evitar incompatibilidade e derivação <5 entre commits). Alterne para 2020–2025 (6 anos ativos) para taxas residentes de MG.');
            }
            return isB
              ? (isEn
                ? 'Rate note: CUMULATIVE IN PERIOD (11y): 2015–2025 — cumulative rates are NOT annual rates. Population rates use MG residents treated in MG (5,485 AIHs; excl. outside MG) ÷ fixed IBGE Censo 2022 (4,517,400); mean annual 11.04/100k/yr; cum. 11y 121.42/100k (95% CI 118.23–124.68). Garwood Poisson 95% CI assumes independent events (repeat AIHs may narrow CIs).'
                : 'Nota de taxa: ACUMULADA NO PERÍODO (11a): 2015–2025 — taxas acumuladas NÃO são taxas anuais. As taxas populacionais usam residentes de MG tratados em MG (5.485 AIHs; exclui fora de MG) ÷ IBGE Censo 2022 fixo (4.517.400); média anual 11,04/100 mil/ano; acum. 11a 121,42/100 mil (IC 95% 118,23–124,68). O IC Poisson Garwood 95% assume eventos independentes (AIHs repetidas podem estreitar ICs).')
              : (isEn
                ? 'Rate note: CUMULATIVE IN PERIOD (6y): 2020–2025 active (2015–2019 = 0 pre-pandemic) — cumulative rates are NOT annual rates. Population rates use MG residents treated in MG (3,967 AIHs; excl. outside MG) ÷ fixed IBGE Censo 2022 (4,517,400); mean annual 14.64/100k/yr; cum. 6y 87.82/100k (95% CI 85.10–90.59). Garwood Poisson 95% CI assumes independent events (repeat AIHs may narrow CIs).'
                : 'Nota de taxa: ACUMULADA NO PERÍODO (6a): 2020–2025 ativos (2015–2019 = 0 pré-pandemia) — taxas acumuladas NÃO são taxas anuais. As taxas populacionais usam residentes de MG tratados em MG (3.967 AIHs; exclui fora de MG) ÷ IBGE Censo 2022 fixo (4.517.400); média anual 14,64/100 mil/ano; acum. 6a 87,82/100 mil (IC 95% 85,10–90,59). O IC Poisson Garwood 95% assume eventos independentes (AIHs repetidas podem estreitar ICs).');
          })())}</p>
        </section>

        <section class="q-card">
          <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; margin-bottom:10px;">
            <div>
              <p class="q-eyebrow" style="margin:0;">${isEn ? 'Age Distribution · AIH ≠ Patient' : 'Distribuição Etária · AIH ≠ Paciente'}</p>
              <h3 style="margin:4px 0 0;">${esc(spec.ageTitle)}</h3>
            </div>
            ${spec.bcFull ? `
              <div style="display:flex; flex-wrap:wrap; gap:6px; align-items:center;">
                <button type="button" class="filter-btn ${spec.periodMode === '2015-2025' ? 'active' : ''}" data-bc-period="2015-2025">${studyId === 'study_c_covid19' ? (isEn ? '2020–2025 (6y active)' : '2020–2025 (6a ativos)') : (isEn ? '2015–2025 (11y)' : '2015–2025 (11a)')}</button>
                <button type="button" class="filter-btn ${spec.periodMode === '2024' ? 'active' : ''}" data-bc-period="2024">2024</button>
                <button type="button" class="filter-btn" data-bc-reset="1">${isEn ? 'Reset' : 'Resetar'}</button>
                <button type="button" class="filter-btn" data-bc-export="${esc(studyId)}">${isEn ? 'Export Safe CSV' : 'Exportar CSV Seguro'}</button>
              </div>
            ` : ''}
          </div>
          ${isB && spec.bcFull && spec.periodMode === '2015-2025' ? `
            <p class="muted" style="margin:0 0 10px; font-size:12.5px;">
              ${isEn
                ? `Supplementary clinical vulnerability (without breaking canonical strata): <strong><=7 years = ${esc(spec.bcFull.le7Display)} AIHs (73.87%)</strong> · <strong><=10 years = ${esc(spec.bcFull.le10Display)} AIHs (88.29%)</strong>.`
                : `Vulnerabilidade clínica suplementar (sem quebrar as 5 faixas canônicas): <strong><=7 anos = ${esc(spec.bcFull.le7Display)} AIHs (73,87%)</strong> · <strong><=10 anos = ${esc(spec.bcFull.le10Display)} AIHs (88,29%)</strong>.`}
            </p>
          ` : ''}
          <div style="display:flex; flex-direction:column; gap:9px;">
            ${spec.ageRows.map(r => {
              const pct = r.suppressed ? 0 : (r.count > 0 ? Math.max(4, Math.round((r.count / maxAge) * 100)) : 0);
              const hasPct = r.pct !== null && r.pct !== undefined;
              const hasRate = r.rate100k !== null && r.rate100k !== undefined;
              const hasCi = r.ciLow !== null && r.ciLow !== undefined && r.ciHigh !== null && r.ciHigh !== undefined;
              const ciTxt = isEn ? '95% CI' : 'IC 95%';
              const extraMeta = (!r.suppressed && hasPct)
                ? (hasRate
                  ? ` · ${fmtDec(r.pct)}% · ${fmtDec(r.rate100k)}${fmtRateUnit}${hasCi ? ` (${ciTxt} ${fmtDec(r.ciLow)}–${fmtDec(r.ciHigh)})` : ''} ${isEn ? '(cum. period) · IBGE 2022' : '(acum. período) · IBGE 2022'}`
                  : ` · ${fmtDec(r.pct)}% · ${isEn ? '(res. rate suppressed <5/comp.)' : '(taxa res. supr. <5/comp.)'}`)
                : '';
              return `
                <div>
                  <div style="display:flex; justify-content:space-between; font-size:12.5px; margin-bottom:3px;">
                    <span>${esc(r.lbl)}</span>
                    <span class="mono">${r.suppressed ? `<span class="privacy-cell-suppressed">${esc(fmtSup(r.display))}</span>` : `<strong>${esc(r.display)}</strong> AIHs${esc(extraMeta)}`}</span>
                  </div>
                  ${r.suppressed
                    ? `<div class="r3-suppressed-lane" role="img" aria-label="${isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)'}"><span>${isEn ? 'Suppressed to protect small cells — no magnitude bar shown' : 'Suprimido para proteger pequenas células — sem barra de magnitude'}</span></div>`
                    : `<div class="bar-bg"><div class="hbar-fill ${spec.barCls}" style="width:${pct}%;"></div></div>`}
                </div>
              `;
            }).join('')}
          </div>
        </section>

        ${global.THOTH_WAVE_UI ? global.THOTH_WAVE_UI.renderPanel({ ...ctx, isTech }, studyId) : ''}

        ${spec.bcFull ? `
          <section class="q-card">
            <p class="q-eyebrow">${isEn ? 'Annual Time Series & Coding · 2015–2025 (Accessible Table)' : 'Série Temporal Anual & Codificação · 2015–2025 (Tabela Acessível)'}</p>
            <div class="table-wrap hscroll-scroller" style="overflow-x:auto;">
              <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12.5px;">
                <thead>
                  <tr>
                    <th style="text-align:left; padding:6px 8px;">${isEn ? 'Year' : 'Ano'}</th>
                    <th style="text-align:right; padding:6px 8px;">${isB ? (isEn ? 'AIHs (0–17 · MG occ.)' : 'AIHs (0–17 · ocorr. MG)') : (isEn ? 'Union (0–17 · MG occ.)' : 'União (0–17 · ocorr. MG)')}</th>
                    ${isB ? '' : `<th style="text-align:right; padding:6px 8px;">${isEn ? 'Primary (DIAG_PRINC)' : 'Principal (DIAG_PRINC)'}</th><th style="text-align:right; padding:6px 8px;">${isEn ? 'Sec.-only (DIAGSEC1..9)' : 'Sec.-apenas (DIAGSEC1..9)'}</th>`}
                    <th style="text-align:left; padding:6px 8px;">${isB ? (isEn ? 'Scope' : 'Escopo') : (isEn ? 'Coding (B34.2 / U07.1 / U07.2)' : 'Codificação (B34.2 / U07.1 / U07.2)')}</th>
                  </tr>
                </thead>
                <tbody>
                  ${spec.bcFull.byYear.map(y => `
                    <tr>
                      <td style="padding:5px 8px;" class="mono">${esc(y.year)}</td>
                      <td style="padding:5px 8px; text-align:right;" class="mono"><strong>${esc(y.display)}</strong></td>
                      ${isB ? '' : `<td style="padding:5px 8px; text-align:right;" class="mono">${y.prePandemic ? '0' : esc(y.primaryDisplay || '—')}</td><td style="padding:5px 8px; text-align:right;" class="mono">${y.prePandemic ? '0' : esc(y.secondaryOnlyDisplay || '—')}</td>`}
                      <td style="padding:5px 8px;">${isB
                        ? (isEn ? 'MG occurrence (T63.2)' : 'Ocorrência em MG (T63.2)')
                        : (y.prePandemic
                          ? (isEn ? 'Pre-pandemic structural zero (0)' : 'Zero estrutural pré-pandemia (0)')
                          : `B34.2: ${esc(y.b342Display)} · U07.1: ${esc(y.u071Display)} · U07.2: ${esc(y.u072Display)}`)}</td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
            ${!isB ? `
              <p class="muted" style="margin:10px 0 0; font-size:12px;">
                ${isEn
                  ? `TabNetBD reconciliation (12/12/2026 DB, DIAG_PRINC primary only): 2020–2025 Primary = <strong>${esc(String(spec.bcFull.primaryTotal || 3823))}</strong> (11/11 years inside TabNetBD [0–14, 0–19] bounds, incl. 2023=154 [149–155], 2024=123 [120–125], 2025=84 [84–86]) + Secondary-only (DIAGSEC1..9) = <strong>+${esc(String(spec.bcFull.secondaryOnlyTotal || 169))}</strong> = Union <strong>${esc(String(spec.bcFull.totalAih))}</strong>.`
                  : `Reconciliação TabNetBD (banco 12/12/2026, apenas DIAG_PRINC principal): 2020–2025 Principal = <strong>${esc(String(spec.bcFull.primaryTotal || 3823))}</strong> (11/11 anos dentro de [0–14, 0–19] no TabNetBD, incl. 2023=154 [149–155], 2024=123 [120–125], 2025=84 [84–86]) + Secundário-apenas (DIAGSEC1..9) = <strong>+${esc(String(spec.bcFull.secondaryOnlyTotal || 169))}</strong> = União <strong>${esc(String(spec.bcFull.totalAih))}</strong>.`}
              </p>
            ` : ''}
            ${isB && spec.bcFull.byMonth ? `
              <p class="muted" style="margin:10px 0 0; font-size:12px;">
                ${isEn
                  ? `Peak operational window (Aug–Dec = 2,680 AIHs, 48.59%; months >=500 AIHs; AIH timing does not measure time-to-care or antivenom stock): `
                  : `Janela operacional de pico (Ago–Dez = 2.680 AIHs, 48,59%; meses >=500 AIHs; AIH não mede tempo até soro nem estoque): `}
                <span class="mono">${spec.bcFull.byMonth.map(m => `${esc(m.month)}:${esc(m.display)}`).join(' · ')}</span>
              </p>
            ` : ''}
          </section>

          <section class="q-card">
            <p class="q-eyebrow">${isEn ? 'Clinical Severity by Age & Territorial Flow (<5 2D Safe)' : 'Gravidade Clínica por Idade & Fluxo Territorial (<5 Seguro 2D)'}</p>
            <div class="table-wrap hscroll-scroller" style="overflow-x:auto;">
              <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12.5px;">
                <thead>
                  <tr>
                    <th style="text-align:left; padding:6px 8px;">${isEn ? 'Age Stratum' : 'Faixa Etária'}</th>
                    <th style="text-align:right; padding:6px 8px;">${isEn ? 'ICU (AIHs)' : 'UTI (AIHs)'}</th>
                    <th style="text-align:right; padding:6px 8px;">${isEn ? 'In-Hospital Death' : 'Óbito Hospitalar'}</th>
                    <th style="text-align:right; padding:6px 8px;">${isEn ? 'Median LOS (d)' : 'Mediana Perm. (d)'}</th>
                  </tr>
                </thead>
                <tbody>
                  ${spec.bcFull.outcomesByAge.map(o => `
                    <tr>
                      <td style="padding:5px 8px;">${esc(isEn ? o.stratumEn : o.stratumPt)}</td>
                      <td style="padding:5px 8px; text-align:right;" class="mono">${esc(fmtSup(o.icuDisplay))}</td>
                      <td style="padding:5px 8px; text-align:right;" class="mono">${o.deathSuppressed ? `<span class="privacy-cell-suppressed">${esc(fmtSup(o.deathDisplay))}</span>` : esc(fmtSup(o.deathDisplay))}</td>
                      <td style="padding:5px 8px; text-align:right;" class="mono">${esc(fmtDec(o.losMedian))}</td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
            <p class="muted" style="margin:10px 0 6px; font-size:12.5px;">
              ${isEn
                ? `Residence vs. Occurrence: Same municipality = <strong>${esc(spec.bcFull.flow.same_municipality)}</strong> · Different municipality = <strong>${esc(spec.bcFull.flow.different_municipality)}</strong>.`
                : `Residência vs. Ocorrência: Mesmo município = <strong>${esc(spec.bcFull.flow.same_municipality)}</strong> · Outro município = <strong>${esc(spec.bcFull.flow.different_municipality)}</strong>.`}
            </p>
            <p class="muted" style="margin:0; font-size:12px;">
              ${isEn ? 'Top residence municipalities (>=5 AIHs, tail grouped): ' : 'Principais municípios de residência (>=5 AIHs, cauda agrupada): '}
              <span class="mono">${spec.bcFull.topMunicipalitiesRes.slice(0, 6).map(t => `${esc(isEn ? (t.nameEn || t.name) : (t.namePt || t.name))} (${esc(fmtSup(t.display))})`).join(' · ')}</span>
            </p>
          </section>

          <section class="q-card">
            <p class="q-eyebrow">${isEn ? 'Cross-Niche Denominator Notice & Period Controls' : 'Aviso Entre Nichos & Controles de Período'}</p>
            <p class="muted" style="margin:0 0 8px; font-size:12px;">
              ${isEn
                ? 'Scientific Q&A (answered vs. non-answerable) is consolidated inside the Temporal Wave Explorer above to avoid duplication. Niches A (Montes Claros pop. 97,905), B (Minas Gerais pop. 4,517,400), and C (Minas Gerais pop. 4,517,400) may be compared only for pipeline structure and data quality—never ranked clinically without denominator adjustment.'
                : 'As perguntas científicas (respondíveis vs. não respondíveis) estão consolidadas no Explorador de Ondas acima para evitar duplicação. Os nichos A (Montes Claros pop. 97.905), B (Minas Gerais pop. 4.517.400) e C (Minas Gerais pop. 4.517.400) só são comparáveis em estrutura e qualidade — nunca em ranking clínico sem ajuste de denominador.'}
            </p>
            <p class="muted" style="margin:0; font-size:11.5px;">${isEn ? 'Need the quick 2015–2025 vs. 2024 slice CSV? Use the safe export button inside the Wave Explorer above (includes basis column).' : 'Precisa do CSV seguro de 2015–2025 ou 2024? Use o botão de exportação segura no Explorador de Ondas acima (inclui coluna de base ocorrência/residência).'}</p>
          </section>
        ` : ''}

        <section class="q-card">
          <p class="q-eyebrow">${isTech ? (isEn ? 'Single Raw Repository & CLI' : 'Repositório Único & CLI') : (isEn ? 'Data Source & Time Coverage' : 'Origem dos Dados & Cobertura')}</p>
          <p class="muted" style="margin:0 0 ${isTech ? '10px' : '0'}; line-height:1.6;">${esc(isTech ? spec.coverageTech : spec.coverageExec)}</p>
          ${isTech
            ? `<div class="terminal-box"><pre style="margin:0; white-space:pre-wrap; font-size:11.5px;">${esc(spec.cliCmd)}</pre></div>`
            : `<p class="muted" style="margin:8px 0 0; font-size:12px;">${isEn ? 'Need exact file names, SQL queries, and terminal commands? Switch to Technical Mode above.' : 'Precisa dos nomes exatos de arquivos, consultas SQL e comandos de terminal? Alterne para o Modo Técnico acima.'}</p>`}
        </section>

        <section class="q-card">
          <p class="q-eyebrow">${isEn ? 'Limits & Child Privacy' : 'Limites & Privacidade Infantil'}</p>
          <ul style="margin:0 0 10px; padding-left:18px; line-height:1.65; font-size:13px;">
            ${spec.limits.map(l => `<li>${esc(l)}</li>`).join('')}
          </ul>
          <div class="ws-thoth-guardrail">
            ${isEn
              ? '<strong>Methodological Guardrail:</strong> AIH ≠ patient · SUS admission ≠ population incidence · Association ≠ causality · Residence ≠ occurrence · Missing record ≠ absence of event.'
              : '<strong>Salvaguarda Metodológica:</strong> AIH ≠ paciente · Internação SUS ≠ incidência populacional · Associação ≠ causalidade · Residência ≠ ocorrência · Ausência de registro ≠ ausência do evento.'}
          </div>
        </section>

        <section class="q-card">
          <p class="q-eyebrow">${isEn ? 'Explore & Audit This Number' : 'Explorar & Auditar Este Número'}</p>
          <div class="btn-row">
            <button type="button" class="btn-primary" data-open-niche-sandbox="${esc(studyId)}">${isEn ? `Simulate ${isA ? 'Mental Health' : (isB ? 'Scorpionism' : 'COVID-19')} Harness →` : `Simular Harness de ${isA ? 'Saúde Mental' : (isB ? 'Escorpionismo' : 'COVID-19')} →`}</button>
            ${spec.extraLinks}
            <button type="button" data-ws-route="research/methodology">${isEn ? 'Methodology' : 'Metodologia'}</button>
            <button type="button" data-ws-route="audit/validation-reports">${isEn ? 'Validation & Integrity' : 'Validação & Integridade'}</button>
            <button type="button" data-ws-route="docs/readme">${isEn ? 'Complete README' : 'README Completo'}</button>
            <button type="button" data-ws-route="cover">${isEn ? 'Back to Cover & Niches' : 'Voltar à Capa & Nichos'}</button>
          </div>
        </section>
      </div>
    `;
  }

  function renderNotFoundSection(ctx, rawHash) {
    const { isEn, escapeHtml: esc } = ctx;
    const safeHash = esc(String(rawHash || '').slice(0, 120));
    return `
      <div class="pub-shell">
        <section class="pub-hero ws-neon-panel" id="wsNotFoundPage" role="alert" aria-live="assertive">
          <p class="pub-kicker">${isEn ? 'Route Error · 404 Not Found' : 'Erro de Rota · 404 Não Encontrada'}</p>
          <h2 class="pub-title">${isEn ? 'Page route not found' : 'Rota não encontrada'}</h2>
          <p class="pub-lead">
            ${isEn
              ? `No observatory route matches <code style="background:var(--surface-alt); padding:2px 6px; border-radius:4px; overflow-wrap:anywhere;">#${safeHash}</code>. Instead of redirecting silently, this page reports the invalid address explicitly.`
              : `Nenhuma rota do observatório corresponde a <code style="background:var(--surface-alt); padding:2px 6px; border-radius:4px; overflow-wrap:anywhere;">#${safeHash}</code>. Em vez de redirecionar silenciosamente, esta tela sinaliza o endereço inválido de forma explícita.`}
          </p>
          <div class="btn-row" style="margin-top:16px; justify-content:center;">
            <button type="button" class="btn-primary" data-ws-route="cover">${isEn ? 'Back to Official Cover' : 'Voltar à Capa Oficial'}</button>
            <button type="button" data-ws-route="overview/executive-summary">${isEn ? 'Executive Summary' : 'Resumo Executivo'}</button>
            <button type="button" data-ws-route="research/niche-mental-health">${isEn ? 'Niche A · Mental Health' : 'Nicho A · Saúde Mental'}</button>
            <button type="button" data-ws-route="research/niche-scorpionism">${isEn ? 'Niche B · Scorpionism' : 'Nicho B · Escorpionismo'}</button>
            <button type="button" data-ws-route="research/niche-covid19">${isEn ? 'Niche C · COVID-19' : 'Nicho C · COVID-19'}</button>
          </div>
        </section>
      </div>
    `;
  }

  function renderCustomDestination(ctx, routeId, mountEl) {
    const { isEn, escapeHtml: esc, snap } = ctx;
    const m = global.getSharedVerifiedMetrics(snap);
    const key = ((global.WS_ROUTE_INDEX[routeId] || {}).renderer || {}).key;

    if (routeId === 'not-found') {
      mountEl.innerHTML = renderNotFoundSection(ctx, invalidHashAttempt);
      return;
    }

    if (routeId === 'cover') {
      mountEl.innerHTML = renderCoverSection(ctx, m);
      return;
    }

    if (key === 'niche-mental-health' || key === 'niche-scorpionism' || key === 'niche-covid19') {
      mountEl.innerHTML = renderNicheHubPage(ctx, m, key);
      return;
    }

    if (key === 'government-brief') {
      const cfgGov = global.PROJECT_PROFILE_CONFIG || {};
      const tCnt = cfgGov.automatedTestCount != null ? Number(cfgGov.automatedTestCount) : 'N/A';
      const dCnt = cfgGov.diaryEntryCount != null ? Number(cfgGov.diaryEntryCount) : 'N/A';
      const q8 = [
        [isEn ? 'What is the problem?' : 'Qual é o problema?', isEn ? 'Pediatric SUS hospitalization data are public yet hard to verify, reconcile, and translate safely into planning signals.' : 'Dados de internações pediátricas do SUS são públicos, mas difíceis de conferir, reconciliar e traduzir com segurança para gestão.'],
        [isEn ? 'Where and who?' : 'Onde e em quem?', isEn ? 'Residents aged 0–17 strictly: Montes Claros/MG (Niche A, mental health) and Minas Gerais statewide (Niches B & C, scorpionism & COVID-19).' : 'Exclusivamente 0–17 anos: Montes Claros/MG (Nicho A, saúde mental) e Minas Gerais estadual (Nichos B e C, escorpionismo e COVID-19).'],
        [isEn ? 'Magnitude and uncertainty (IBGE 2022)?' : 'Magnitude e incerteza (IBGE 2022)?', isEn ? 'Audited resident rates (fixed Censo 2022 pop., Garwood Poisson 95% CI): Cap. V MOC 2024 = 11.75/10k (=117.46/100k; CI95: 9.70–14.10/10k); 15–17y MOC = 43.67/10k (=436.68/100k; CI95: 34.29–54.82/10k); Scorpionism MG residents 2015–2025 (n=5,485) = 11.04/100k/yr (11y cum.: 121.42/100k; CI95: 118.23–124.68); COVID-19 MG residents 2020–2025 (n=3,967) = 14.64/100k/yr (6y cum.: 87.82/100k; CI95: 85.10–90.59). Single-year 2024 B/C occurrence slices show counts only (416 / 150) — no resident rate division.' : 'Taxas residentes auditadas (pop. fixa Censo 2022, IC 95% Poisson): Cap. V MOC 2024 = 11,75/10 mil (=117,46/100 mil; IC95: 9,70–14,10/10 mil); 15–17a MOC = 43,67/10 mil (=436,68/100 mil; IC95: 34,29–54,82/10 mil); Escorpionismo residentes MG 2015–2025 (n=5.485) = 11,04/100 mil/ano (acum. 11a: 121,42/100 mil; IC95: 118,23–124,68); COVID-19 residentes MG 2020–2025 (n=3.967) = 14,64/100 mil/ano (acum. 6a: 87,82/100 mil; IC95: 85,10–90,59). Recortes anuais de ocorrência 2024 (B/C) exibem apenas contagens (416 / 150), sem dividir por população residente.'],
        [isEn ? 'What changed over time?' : 'O que mudou no tempo?', isEn ? 'MOC Cap. V AIHs rose from 42 (2015) and 14 (2017) to 115 (2024) and 125 (2025). RACA_COR completeness reached 100% in 2024–2025; DIAGSEC1 remains low (8.8%–9.6%).' : 'AIHs Cap. V em MOC passaram de 42 (2015) e 14 (2017) para 115 (2024) e 125 (2025). Completude de RACA_COR atingiu 100% em 2024–2025; DIAGSEC1 segue baixa (8,8%–9,6%).'],
        [isEn ? 'What this does not prove' : 'O que isso não prova', isEn ? 'Does not measure unique children and adolescents, community prevalence, readmissions, outpatient CAPS care, private hospitals, real hospital cost (VAL_TOT is nominal billing), or policy impact.' : 'Não mede crianças e adolescentes únicos, prevalência comunitária, reinternações, atendimento em CAPS, rede privada, custo hospitalar real (VAL_TOT é valor faturado nominal) nem causalidade.'],
        [isEn ? 'Recommended management action' : 'Ação recomendada à gestão', isEn ? 'Audit F012/F32–F33 coding with the local hospital network, cross-check MG scorpionism with SINAN, and monitor DIAGSEC1 completeness & prolonged youth stays.' : 'Revisar a codificação F012/F32–F33 junto à rede hospitalar, cruzar escorpionismo com SINAN e monitorar preenchimento de DIAGSEC1 e permanência em saúde mental.'],
        [isEn ? 'Owner, timeline and indicator' : 'Responsável, prazo e indicador', isEn ? 'Municipal Surveillance / CAPS / Hospital Audit (90–180 days): % DIAGSEC1 filled in S/T admissions; F012 audit review; monthly SINAN vs SIH ratio.' : 'Vigilância Municipal / RAPS-CAPS / Auditoria Hospitalar (90–180 dias): % DIAGSEC1 em S/T; revisão técnica de F012; razão mensal SINAN vs. SIH.'],
        [isEn ? 'How to audit everything' : 'Como auditar fonte, método e código', isEn ? `Every metric traces to official DATASUS DBCs, IBGE SIDRA API, reproducible Python/SQLite/DuckDB code, ${tCnt} pytest checks, SHA-256 manifest, and ${dCnt} diary entries.` : `Cada número é rastreável aos DBCs oficiais DATASUS, API SIDRA IBGE, código Python/SQLite/DuckDB, ${tCnt} testes pytest, manifesto SHA-256 e ${dCnt} entradas do diário em 1ª pessoa.`]
      ];
      mountEl.innerHTML = `
        <div class="pub-shell">
          <section class="pub-hero">
            <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-start; gap:12px;">
              <div style="flex:1; min-width:260px;">
                <p class="pub-kicker">${isEn ? 'Government & Decision Makers · <60-Second Read' : 'Gestão Pública & Decisão · Leitura em <60 Segundos'}</p>
                <h2 class="pub-title">${isEn ? 'Executive brief for public-health management' : 'Resumo executivo para gestão em saúde pública'}</h2>
                <p class="pub-lead">${isEn ? 'Reproducible pediatric SUS hospitalization observatory turning public SIH data into auditable planning signals — with explicit limits and open code.' : 'Observatório reproduzível de internações pediátricas do SUS que transforma dados públicos do SIH em sinais auditáveis para gestão municipal e estadual — com limites explícitos e código aberto.'}</p>
              </div>
              <button type="button" class="btn-primary" id="govPrintBtn">${isEn ? '🖨 Print / PDF (A4)' : '🖨 Imprimir / PDF (A4)'}</button>
            </div>
            <div class="ws-kpi-grid" style="margin-top:16px; position:relative;">
              <div class="kpi-tile accent-indigo"><p class="kpi-lbl">${isEn ? 'Finding 1 · Mental Health (MOC 2024)' : 'Achado 1 · Saúde Mental (MOC 2024)'}</p><span class="badge badge-indigo mono" style="font-size:10px; margin-bottom:4px;">${isEn ? 'Scale: /100k (ref. /10k MOC)' : 'Base: /100 mil (ref. /10 mil MOC)'}</span><p class="kpi-num mono" style="font-size:21px;">${isEn ? '117.46 / 100k' : '117,46 / 100 mil'}</p><p class="muted">${isEn ? 'MOC res. treated in MG · =11.75/10k (CI95: 9.70–14.10/10k) · 15–17y: 43.67/10k (=436.68/100k)' : 'Res. MOC em MG · =11,75/10 mil (IC95: 9,70–14,10/10 mil) · 15–17a: 43,67/10 mil (=436,68/100 mil)'}</p></div>
              <div class="kpi-tile accent-amber"><p class="kpi-lbl">${isEn ? 'Finding 2 · Scorpionism (MG 2015–2025)' : 'Achado 2 · Escorpionismo (MG 2015–2025)'}</p><span class="badge badge-warning mono" style="font-size:10px; margin-bottom:4px;">${isEn ? 'Scale: /100k/yr (MG res.)' : 'Base: /100 mil/ano (res. MG)'}</span><p class="kpi-num mono" style="font-size:21px;">${isEn ? '11.04 / 100k/yr' : '11,04 / 100 mil/ano'}</p><p class="muted">${isEn ? 'MG res. treated in MG (n=5,485) · 11y cum. 121.42/100k (CI95: 118.23–124.68) · 2024 occ.: 416 AIHs' : 'Res. MG em MG (n=5.485) · acum. 11a: 121,42/100 mil (IC95: 118,23–124,68) · ocorr. 2024: 416 AIHs'}</p></div>
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Finding 3 · COVID-19 (MG 2020–2025)' : 'Achado 3 · COVID-19 (MG 2020–2025)'}</p><span class="badge badge-teal mono" style="font-size:10px; margin-bottom:4px;">${isEn ? 'Scale: /100k/yr (MG res.)' : 'Base: /100 mil/ano (res. MG)'}</span><p class="kpi-num mono" style="font-size:21px;">${isEn ? '14.64 / 100k/yr' : '14,64 / 100 mil/ano'}</p><p class="muted">${isEn ? 'MG res. treated in MG (n=3,967) · 6y cum. 87.82/100k (CI95: 85.10–90.59) · 2024 occ.: 150 AIHs' : 'Res. MG em MG (n=3.967) · acum. 6a: 87,82/100 mil (IC95: 85,10–90,59) · ocorr. 2024: 150 AIHs'}</p></div>
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">${isEn ? 'Denominator Source' : 'Fonte do Denominador'}</p><p class="kpi-num mono" style="font-size:18px;">IBGE 2022</p><p class="muted">${isEn ? 'MOC 97,905 · MG 4,517,400 (0–17y)' : 'MOC 97.905 · MG 4.517.400 (0–17a)'}</p></div>
            </div>
            <p class="muted" style="margin:8px 0 0; font-size:11.5px;">${isEn ? 'Scale note: all 3 headlines are unified on /100k; Finding 1 also preserves the municipal /10k reference (Montes Claros) so /10k and /100k are never compared raw.' : 'Nota de escala: os 3 destaques estão unificados em /100 mil; o Achado 1 preserva também a referência municipal /10 mil (Montes Claros) para evitar comparação direta entre escalas distintas.'}</p>
          </section>
          <article class="pub-card is-cyan">
            <div class="pub-sec-head">
              <span class="pub-num">01</span>
              <div>
                <h3 class="pub-sec-title">${isEn ? 'Eight decision questions in one screen' : 'Oito perguntas de decisão em uma tela'}</h3>
                <p class="pub-sec-sub">${isEn ? 'Problem, magnitude, uncertainty, limits, ownership, and audit trail' : 'Problema, magnitude, incerteza, limites, responsável e auditoria'}</p>
              </div>
            </div>
            <div class="exec-sixq-grid is-cols-2" style="margin-top:6px;">
              ${q8.map(([q, a], i) => `<article class="exec-sixq-card"><div class="ws-num-head"><span class="ws-num-badge">${String(i + 1).padStart(2, '0')}</span><span class="exec-sixq-label">${esc(q)}</span></div><p class="exec-sixq-body">${esc(a)}</p></article>`).join('')}
            </div>
          </article>
          <article class="pub-card is-emerald">
            <div class="pub-sec-head">
              <span class="pub-num">02</span>
              <div>
                <h3 class="pub-sec-title">${isEn ? 'Five-minute briefing script & audit trail' : 'Roteiro de apresentação de 5 minutos'}</h3>
                <p class="pub-sec-sub">${isEn ? 'Ready for Municipal Health Surveillance, CAPS/RAPS, and executive meetings' : 'Pronto para Vigilância em Saúde, CAPS/RAPS e reuniões executivas'}</p>
              </div>
            </div>
            <ul class="pub-list" style="margin-bottom:14px;">
              <li><strong>0:00–1:00 · ${isEn ? 'Human problem & scope' : 'Problema humano e escopo'}:</strong> ${isEn ? 'Public pediatric hospital data (0–17y only, LGPD/ECA <5 shield).' : 'Internações pediátricas do SUS (0–17 anos, recorte estrito; proteção LGPD/ECA <5).'}</li>
              <li><strong>1:00–2:30 · ${isEn ? 'Three verified signals' : 'Três sinais verificados'}:</strong> ${isEn ? '15–17y youth mental health (43.67/10k = 436.68/100k MOC 2024), scorpionism (11.04/100k/yr MG residents 2015–2025; 416 occ. AIHs in 2024), COVID-19 coded B34.2 (14.64/100k/yr MG residents 2020–2025; 150 occ. AIHs in 2024).' : 'Saúde mental 15–17a (43,67/10 mil = 436,68/100 mil MOC 2024), escorpionismo (11,04/100 mil/ano res. MG 2015–2025; 416 AIHs ocorr. em 2024) e COVID-19 codificada como B34.2 (14,64/100 mil/ano res. MG 2020–2025; 150 AIHs ocorr. em 2024).'}</li>
              <li><strong>2:30–4:00 · ${isEn ? 'What data cannot claim' : 'O que os dados não afirmam'}:</strong> ${isEn ? 'Fixed Censo 2022 denominator, AIH ≠ patient, VAL_TOT ≠ real cost, DIAGSEC1 ~9% filled.' : 'Censo 2022 fixo, AIH ≠ paciente, VAL_TOT ≠ custo real, DIAGSEC1 ~9% preenchido.'}</li>
              <li><strong>4:00–5:00 · ${isEn ? 'Actionable next steps' : 'Próximos passos acionáveis'}:</strong> ${isEn ? 'Cross-check SINAN/SIVEP/CAPS and improve hospital coding quality.' : 'Cruzar SINAN/SIVEP/CAPS e qualificar preenchimento hospitalar.'}</li>
            </ul>
            <div class="btn-row">
              <button type="button" class="btn-primary" data-ws-route="research/niche-mental-health">${isEn ? 'Niche A · Mental Health' : 'Nicho A · Saúde Mental'}</button>
              <button type="button" data-ws-route="docs/build-journal">${isEn ? '1st-Person Diary & Provenance' : 'Diário em 1ª Pessoa & Proveniência'}</button>
              <button type="button" data-ws-route="overview/public-plain">${isEn ? 'For Families & Public' : 'Para Famílias e Público'}</button>
            </div>
          </article>
        </div>
      `;
      const govPrintEl = mountEl.querySelector('#govPrintBtn');
      if (govPrintEl) govPrintEl.addEventListener('click', () => window.print());
      return;
    }

    if (key === 'public-plain') {
      mountEl.innerHTML = `
        <div class="pub-shell">
          <section class="pub-hero" aria-label="${isEn ? 'For Families and Public' : 'Para Famílias e Público'}">
            <p class="pub-kicker">${isEn ? 'For Families, Educators & Community' : 'Para Famílias, Educadores e Comunidade'}</p>
            <h2 class="pub-title">${isEn ? 'Understanding hospital care for children and adolescents' : 'Entendendo as internações de crianças e adolescentes no SUS'}</h2>
            <p class="pub-lead">
              ${isEn
                ? 'We organized open public records from Brazil’s public health system (SUS) to understand how often children and adolescents (ages 0 to 17) needed hospital stays — without ever naming or identifying any person.'
                : 'Organizamos registros públicos abertos do SUS para compreender quando crianças e adolescentes (de 0 a 17 anos) precisaram de internação hospitalar — sem jamais mostrar nome, endereço ou qualquer dado que identifique uma pessoa.'}
            </p>
          </section>

          <div class="grid-2">
            <article class="pub-card is-cyan">
              <div class="pub-sec-head">
                <span class="pub-num">01</span>
                <div>
                  <h3 class="pub-sec-title">${isEn ? 'Key findings from 2024' : 'Principais achados de 2024'}</h3>
                  <p class="pub-sec-sub">${isEn ? 'Verified public hospital admissions (ages 0–17)' : 'Internações públicas verificadas (0 a 17 anos)'}</p>
                </div>
              </div>
              <ul class="pub-list">
                <li>${isEn ? 'In Montes Claros (MG), <strong>115 public hospital admissions</strong> of children and adolescents had mental or behavioral health as the main reason — concentrated among ages 15 to 17.' : 'Em Montes Claros (MG), <strong>115 internações</strong> de crianças e adolescentes pelo SUS tiveram saúde mental ou comportamento como motivo principal — concentradas entre 15 e 17 anos.'}</li>
                <li>${isEn ? 'Registered in hospitals in Minas Gerais (occurrence), there were <strong>416 pediatric hospitalizations</strong> from scorpion stings — most frequent in ages 1 to 4.' : 'Registradas em hospitais de Minas Gerais (ocorrência), foram <strong>416 internações de crianças e adolescentes</strong> por picada de escorpião — mais frequentes entre 1 e 4 anos.'}</li>
                <li>${isEn ? 'Also registered in hospitals in Minas Gerais (occurrence), <strong>150 pediatric hospital stays</strong> involved COVID-19 — mostly babies under 1 year old.' : 'Também registradas em hospitais de Minas Gerais (ocorrência), <strong>150 internações pediátricas</strong> tiveram registro de COVID-19 — principalmente em bebês menores de 1 ano.'}</li>
              </ul>
            </article>

            <article class="pub-card is-amber">
              <div class="pub-sec-head">
                <span class="pub-num">02</span>
                <div>
                  <h3 class="pub-sec-title">${isEn ? 'Limits and proper interpretation' : 'Limites e interpretação correta'}</h3>
                  <p class="pub-sec-sub">${isEn ? 'What these records do not represent' : 'O que estes números não significam'}</p>
                </div>
              </div>
              <ul class="pub-list">
                <li>${isEn ? 'They do <strong>not</strong> count outpatient clinic visits, health posts, emergency rooms without admission, or private hospitals.' : 'Não contam atendimentos em postos de saúde, ambulatórios, pronto-socorro sem internação nem hospitais particulares.'}</li>
                <li>${isEn ? 'One child or adolescent may have more than one hospital stay, so <strong>115 admissions</strong> do not necessarily mean 115 different children and adolescents.' : 'Uma mesma criança ou adolescente pode precisar de mais de uma internação; portanto, <strong>115 internações</strong> não significam necessariamente 115 crianças e adolescentes diferentes.'}</li>
                <li>${isEn ? 'Very small counts (0 to 4, including zero beside protected cells) are masked as <strong>&lt;5</strong> to safeguard the privacy of families, children, and adolescents.' : 'Contagens muito pequenas (de 0 a 4, incluindo zero junto a células protegidas) aparecem como <strong>&lt;5</strong> para resguardar a privacidade das famílias, das crianças e dos adolescentes.'}</li>
              </ul>
            </article>
          </div>

          <article class="pub-card is-emerald">
            <div class="pub-sec-head">
              <span class="pub-num">03</span>
              <div>
                <h3 class="pub-sec-title">${isEn ? 'Community impact and support network' : 'Impacto social e rede de apoio'}</h3>
                <p class="pub-sec-sub">${isEn ? 'Why public data matter and free services in Brazil' : 'Por que isso importa e serviços públicos gratuitos'}</p>
              </div>
            </div>
            <p class="pub-lead" style="font-size:14.4px;">
              ${isEn
                ? 'Clear public information helps families prevent accidents at home, supports schools and communities in responsible conversations about youth well-being, and helps public services plan care before situations escalate.'
                : 'Informação pública clara ajuda famílias a prevenir acidentes domésticos, apoia escolas no cuidado responsável com o bem-estar juvenil e contribui para que o poder público planeje atendimento antes que situações se agravem.'}
            </p>
            <div class="pub-help-grid">
              <div class="pub-help-tile">
                <span class="pub-help-code">188 · CVV</span>
                <p>${isEn ? 'Free, confidential 24h emotional support — call 188 or visit cvv.org.br.' : 'Apoio emocional gratuito e sigiloso 24h — ligue 188 ou acesse cvv.org.br.'}</p>
              </div>
              <div class="pub-help-tile">
                <span class="pub-help-code">UBS / CAPS</span>
                <p>${isEn ? 'Ongoing mental-health care for children and adolescents at your nearest UBS or CAPS / CAPSi.' : 'Acompanhamento contínuo em saúde mental na UBS ou no CAPS / CAPSi mais próximo.'}</p>
              </div>
              <div class="pub-help-tile">
                <span class="pub-help-code">192 · SAMU</span>
                <p>${isEn ? 'Medical emergencies (including scorpion stings or breathing difficulty) — call 192 or go to a UPA/hospital.' : 'Urgência médica (picada de escorpião ou falta de ar) — ligue 192 ou procure uma UPA/hospital.'}</p>
              </div>
            </div>
            <div class="btn-row">
              <button type="button" class="btn-primary" data-ws-route="overview/government-brief">${isEn ? 'View Government Brief' : 'Ver Resumo para Governo'}</button>
              <button type="button" data-ws-route="docs/sources">${isEn ? 'Check Official Sources' : 'Conferir Fontes Oficiais'}</button>
              <button type="button" data-ws-route="cover">${isEn ? 'Back to Cover' : 'Voltar à Capa'}</button>
            </div>
          </article>
        </div>
      `;
      return;
    }

    if (key === 'executive-summary' || key === 'objectives' || key === 'context' || key === 'research-scope') {
      const histRec = m.histRec || {};
      const histTotal = Number(histRec.final_validated || m.annualAccepted || 0);
      if (key === 'objectives') {
        mountEl.innerHTML = `
          <div class="q-card glow">
            <p class="q-eyebrow">${isEn ? '01. Project Overview · Objectives' : '01. Visão Geral · Objetivos'}</p>
            <h2 style="font-size:19px;">${isEn ? 'Project Objectives & Non-Clinical Boundary' : 'Objetivos do Projeto & Fronteira Não Clínica'}</h2>
            <p class="muted" style="margin:6px 0 12px;">${isEn ? 'General objective: build a reproducible, privacy-safe analytical pipeline converting public DATASUS SIH/SUS hospital microdata into transparent evidence for children and adolescents (0–17y).' : 'Objetivo geral: construir um pipeline analítico reproduzível e seguro que converte microdados hospitalares públicos do DATASUS SIH/SUS em evidência transparente para crianças e adolescentes (0–17 anos).'}</p>
            <div class="grid-3">
              <div class="subcard"><p class="kpi-lbl">${isEn ? 'Data Engineering' : 'Engenharia de Dados'}</p><p class="muted" style="font-size:12.5px;">${isEn ? 'Neutral Bronze ingestion (132/132 MG DBCs), SHA-256 verification, SQLite Star Schema (SQL==Python), and automated pytest gates.' : 'Ingestão Bronze neutra (132/132 DBCs MG), verificação SHA-256, Star Schema SQLite (SQL==Python) e portões pytest.'}</p></div>
              <div class="subcard"><p class="kpi-lbl">${isEn ? 'Epidemiological Rigor' : 'Rigor Epidemiológico'}</p><p class="muted" style="font-size:12.5px;">${isEn ? 'Separate AIH billing records from unique patients, separate residence vs. occurrence, preserve non-additive ICD-10 layers, and publish honest caveats.' : 'Separar AIH de paciente único, separar residência vs. ocorrência, preservar camadas CID-10 não aditivas e declarar limitações.'}</p></div>
              <div class="subcard"><p class="kpi-lbl">${isEn ? 'Non-Clinical Boundary' : 'Escopo Não Clínico'}</p><p class="muted" style="font-size:12.5px;">${isEn ? 'Not a diagnosis, triage, or clinical decision system; protects small counts (<5) under LGPD Art. 14 and ECA.' : 'Não é sistema de diagnóstico, triagem ou decisão clínica; protege células <5 sob LGPD Art. 14 e ECA.'}</p></div>
            </div>
          </div>`;
        return;
      }
      if (key === 'context') {
        mountEl.innerHTML = `
          <div class="q-card glow">
            <p class="q-eyebrow">${isEn ? '01. Project Overview · Context' : '01. Visão Geral · Contexto'}</p>
            <h2 style="font-size:19px;">${isEn ? 'Why Raw SUS Hospital Records Need Structured Engineering' : 'Por que Registros Públicos do SUS Precisam de Engenharia Estruturada'}</h2>
            <p class="muted" style="margin:6px 0 12px; line-height:1.6;">${isEn ? 'Public SIH/SUS files (RD*.dbc) are rich yet technically fragmented across 132 monthly binaries, mixed age units (COD_IDADE days/months/years), administrative billing codes (IDENT continuations, B34.2 vs. U07.1), and privacy risks in small municipalities. Bridging technology, epidemiology, and frontline nursing experience makes these records auditable without exposing individuals.' : 'Arquivos públicos do SIH/SUS (RD*.dbc) são ricos, mas fragmentados em 132 binários mensais, unidades etárias mistas (COD_IDADE dias/meses/anos), regras de faturamento (continuações IDENT, B34.2 vs. U07.1) e risco de reidentificação em municípios pequenos. Unir tecnologia, epidemiologia e vivência em enfermagem torna esses dados auditáveis sem expor pessoas.'}</p>
            <div class="btn-row"><button type="button" data-ws-route="docs/build-journal">${isEn ? 'Read First-Person Origin & Diary →' : 'Ler Origem em 1ª Pessoa & Diário →'}</button><button type="button" data-ws-route="research/scope">${isEn ? 'See A/B/C Scope →' : 'Ver Escopo A/B/C →'}</button></div>
          </div>`;
        return;
      }
      if (key === 'research-scope') {
        mountEl.innerHTML = `
          <div class="q-card glow">
            <p class="q-eyebrow">${isEn ? '02. Research & Epidemiology · Scope' : '02. Pesquisa & Epidemiologia · Escopo'}</p>
            <h2 style="font-size:19px;">${isEn ? 'Isolated Scope Across Studies A, B & C (0–17y · 2015–2025)' : 'Escopo Isolado dos Estudos A, B e C (0–17a · 2015–2025)'}</h2>
            <p class="muted" style="margin:4px 0 12px;">${isEn ? 'Same 132-DBC Neutral Bronze repository (14,430,324 raw MG rows → 1,982,744 pediatric 0–17y rows) with strictly isolated denominators.' : 'Mesmo repositório Bronze Neutro de 132 DBCs (14.430.324 linhas brutas MG → 1.982.744 linhas 0–17a) com denominadores estritamente isolados.'}</p>
            <div class="grid-3">
              <div class="kpi-tile accent-indigo"><p class="kpi-lbl">${isEn ? 'Study A · Mental Health' : 'Estudo A · Saúde Mental'}</p><p class="kpi-num mono">715 AIHs</p><p class="muted">${isEn ? 'Montes Claros (314330) · pop. 97,905 · F00–F99 · 2015–2025' : 'Montes Claros (314330) · pop. 97.905 · F00–F99 · 2015–2025'}</p></div>
              <div class="kpi-tile accent-amber"><p class="kpi-lbl">${isEn ? 'Study B · Scorpionism' : 'Estudo B · Escorpionismo'}</p><p class="kpi-num mono">5,515 / 5,485</p><p class="muted">${isEn ? 'MG occ. / MG res. in MG · pop. 4,517,400 · T63.2 · 2015–2025' : 'Ocorr. MG / Res. MG em MG · pop. 4.517.400 · T63.2 · 2015–2025'}</p></div>
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Study C · COVID-19' : 'Estudo C · COVID-19'}</p><p class="kpi-num mono">3,992 / 3,967</p><p class="muted">${isEn ? 'MG occ. / MG res. in MG · pop. 4,517,400 · B34.2 · 2020–2025 (2015–19=0)' : 'Ocorr. MG / Res. MG em MG · pop. 4.517.400 · B34.2 · 2020–2025 (2015–19=0)'}</p></div>
            </div>
            <div class="btn-row" style="margin-top:12px;">
              <button type="button" data-ws-route="research/niche-mental-health">${isEn ? 'Study A →' : 'Estudo A →'}</button>
              <button type="button" data-ws-route="research/niche-scorpionism">${isEn ? 'Study B →' : 'Estudo B →'}</button>
              <button type="button" data-ws-route="research/niche-covid19">${isEn ? 'Study C →' : 'Estudo C →'}</button>
            </div>
          </div>`;
        return;
      }
      mountEl.innerHTML = `
        ${renderModeSummaryPanel(ctx, m, { idAttr: 'execSummaryModePanel', useNeon: true })}
        <div class="q-card" style="margin-top:14px;">
          <div class="btn-row">
            <button type="button" class="btn-primary" data-ws-route="audit/harness-demo">${isEn ? '1. Operational Harness Sandbox' : '1. Simular Harness (Sandbox Operacional)'}</button>
            <button type="button" data-ws-route="research/charts">${isEn ? '2. 2015–2025 Charts & Indicators' : '2. Gráficos 2015–2025'}</button>
            <button type="button" data-ws-route="research/icd10">${isEn ? '3. ICD-10 Semantic Matrix & F01' : '3. Matriz Semântica CID-10 & F01'}</button>
            <button type="button" data-ws-route="docs/readme">${isEn ? '4. Read Complete README' : '4. Ler README Completo'}</button>
            <button type="button" data-ws-route="cover">${isEn ? '5. Back to Cover' : '5. Voltar à Capa'}</button>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'project-status' || key === 'validation-reports' || key === 'acquisition-modes' || key === 'data-acquisition') {
      const cov = snap.coverage_summary || {};
      const wh = m.warehouseSummary || {};
      if (key === 'validation-reports') {
        mountEl.innerHTML = `
          <div class="q-card glow">
            <p class="q-eyebrow">${isEn ? '05. Execution & Audit · Coverage & Reconciliation' : '05. Execução & Auditoria · Cobertura & Reconciliação'}</p>
            <h2>${isEn ? '2015–2025 Validation, Coverage Matrix (132/132) & TabNetBD Cross-Check' : 'Validação 2015–2025, Matriz de Cobertura (132/132) & TabNetBD'}</h2>
            <p class="muted" style="margin:6px 0 12px;">${isEn ? 'All 132 monthly competencies (2015-01..2025-12) are reconciled internally; TabNetBD cross-checks confirm Niches A & B in 11/11 years and Study C DIAG_PRINC primary (3,823) in 11/11 years (union 3,992 includes +169 secondary-only). Seal stays IN DEVELOPMENT.' : 'Todas as 132 competências (2015-01..2025-12) reconciliadas internamente; checagem TabNetBD confirma A e B em 11/11 anos e C primário DIAG_PRINC (3.823) em 11/11 anos (união 3.992 inclui +169 só secundário). Selo permanece IN DEVELOPMENT.'}</p>
            <div class="ws-kpi-grid" style="margin-bottom:12px;">
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Validated Competencies' : 'Competências Validadas'}</p><p class="kpi-num mono">${m.covValidated}/${m.covTotal}</p><p class="muted">${isEn ? 'Zero monthly gaps (2015–2025)' : 'Zero lacunas mensais (2015–2025)'}</p></div>
              <div class="kpi-tile accent-teal"><p class="kpi-lbl">TabNetBD (A / B / C)</p><p class="kpi-num mono">11/11 yrs</p><p class="muted">${isEn ? 'Primary DIAG_PRINC inside [0–14, 0–19]' : 'DIAG_PRINC dentro de [0–14, 0–19]'}</p></div>
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">SQLite Warehouse</p><p class="kpi-num mono" style="font-size:17px;">${wh.sql_vs_python_reconciled ? 'SQL == Python' : 'Star Schema'}</p><p class="muted">${wh.queries_verified || 10} queries</p></div>
              <div class="kpi-tile accent-amber"><p class="kpi-lbl">${isEn ? 'External Validation' : 'Validação Externa'}</p><p class="kpi-num mono" style="font-size:17px;">IN DEV</p><p class="muted">${isEn ? 'In progress since 2026-12-23' : 'Em progresso desde 23/12/2026'}</p></div>
            </div>
            <div class="btn-row"><button type="button" class="btn-primary" data-ws-route="audit/harness-demo">${isEn ? 'Inspect Full Matrix in Harness →' : 'Inspecionar Matriz no Harness →'}</button><button type="button" data-ws-route="docs/build-journal">${isEn ? 'Read Validation History →' : 'Ver Histórico de Validação →'}</button></div>
          </div>`;
        return;
      }
      if (key === 'acquisition-modes' || key === 'data-acquisition') {
        mountEl.innerHTML = `
          <div class="q-card glow">
            <p class="q-eyebrow">${isEn ? 'Acquisition Governance · Modes 1–3' : 'Governança de Aquisição · Modos 1–3'}</p>
            <h2>${isEn ? 'Controlled DATASUS Acquisition Rules (CLI Only)' : 'Regras Controladas de Coleta DATASUS (Somente CLI)'}</h2>
            <div class="table-wrap" style="margin:12px 0;">
              <table class="responsive-cards">
                <thead><tr><th>${isEn ? 'Mode' : 'Modo'}</th><th>${isEn ? 'Scope' : 'Escopo'}</th><th>${isEn ? 'Safety Gate' : 'Trava de Segurança'}</th></tr></thead>
                <tbody>
                  <tr><td data-label="Mode"><strong>Mode 1 · Manual</strong></td><td data-label="Scope">${isEn ? 'Local .dbc import + SHA-256 verification' : 'Importação local .dbc + SHA-256'}</td><td data-label="Gate">${isEn ? 'No network download' : 'Sem download em rede'}</td></tr>
                  <tr><td data-label="Mode"><strong>Mode 2 · Controlled</strong></td><td data-label="Scope">${isEn ? 'Single pilot month or 12-month annual cohort' : 'Mês piloto ou coorte anual de 12 meses'}</td><td data-label="Gate">${isEn ? 'Manifest + stage reconciliation' : 'Manifesto + reconciliação'}</td></tr>
                  <tr><td data-label="Mode"><strong>Mode 3 · Full Series</strong></td><td data-label="Scope">${isEn ? '132/132 MG months (2015–2025)' : '132/132 meses MG (2015–2025)'}</td><td data-label="Gate"><code>--confirm &lt;CLI_CONFIRM_TOKEN&gt;</code> (${isEn ? 'blocked on static web' : 'bloqueado no site estático'})</td></tr>
                </tbody>
              </table>
            </div>
            <pre class="mono" style="font-size:11.5px; margin:0;">python -m acquisition.cli run-annual --uf MG --year 2024 --download-missing</pre>
          </div>`;
        return;
      }
      mountEl.innerHTML = `
        <div class="q-card glow">
          <div class="sec-head">
            <div>
              <h2>${isEn ? 'Project Status & External Validation Progress' : 'Situação Atual, Modos (1–3) & Cobertura 2015–2025'}</h2>
              <p class="muted">${isEn ? 'Honest separation between internal deterministic checks (227 pytest, 7/7 gates), ongoing external validation (since 2026-12-23), and Power BI .pbix visual authoring.' : 'Separação honesta entre checagens internas (227 pytest, 7/7 gates), validação externa em progresso (desde 23/12/2026) e diagramação do .pbix.'}</p>
            </div>
            <span class="badge ${m.mode3Locked ? 'badge-warning' : 'badge-success'} mono">MODE 3: ${m.mode3Locked ? 'YAML LOCKED' : 'CLI GATED'}</span>
          </div>
          <div class="ws-kpi-grid" style="margin-bottom:14px;">
            <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Internal Coverage' : 'Cobertura Interna'}</p><p class="kpi-num mono">${m.covValidated}/${m.covTotal}</p><p class="muted">${m.covComplete ? (isEn ? 'Full 2015–2025 series' : 'Série completa 2015–2025') : esc((cov.validated_competencies || []).slice(0, 4).join(', '))}</p></div>
            <div class="kpi-tile accent-teal"><p class="kpi-lbl">SQLite Warehouse</p><p class="kpi-num mono" style="font-size:17px;">${wh.sql_vs_python_reconciled ? 'SQL == Python' : 'Star Schema'}</p><p class="muted">${wh.fact_rows ? `${Number(wh.fact_rows).toLocaleString(isEn ? 'en-US' : 'pt-BR')} facts · ${wh.queries_verified || 10} queries` : '5 dims · 2 facts · 7 views'}</p></div>
            <div class="kpi-tile accent-amber"><p class="kpi-lbl">${isEn ? 'Seal State' : 'Estado do Selo'}</p><p class="kpi-num mono" style="font-size:17px;">IN DEV</p><p class="muted">${isEn ? 'External validation ongoing' : 'Validação externa em curso'}</p></div>
            <div class="kpi-tile accent-indigo"><p class="kpi-lbl">Power BI (.pbix)</p><p class="kpi-num" style="font-size:17px;">.pbip ${isEn ? 'ready' : 'pronto'}</p><p class="muted">${isEn ? 'Desktop GUI authoring pending' : 'Autoria visual Desktop pendente'}</p></div>
          </div>
          <div class="btn-row">
            <button type="button" class="btn-primary" data-ws-route="audit/validation-reports">${isEn ? 'Validation & TabNetBD →' : 'Validação & TabNetBD →'}</button>
            <button type="button" data-ws-route="audit/modes">${isEn ? 'Acquisition Modes (1–3) →' : 'Modos de Aquisição (1–3) →'}</button>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'icd10-classification') {
      mountEl.innerHTML = renderSemanticCid10Html(ctx, m);
      return;
    }

    if (key === 'charts-indicators') {
      mountEl.innerHTML = renderChartsGalleryHtml(ctx, m);
      return;
    }

    if (key === 'annual-cohort') {
      const series = m.annualMonthlySeries || [];
      const locA = isEn ? 'en-US' : 'pt-BR';
      const safeNumA = x => (x === '<5' || x === 'suppr.' || x === 'supr.' || x == null || x === '') ? 0 : (Number.isFinite(Number(x)) ? Number(x) : 0);
      const valsA = series.filter(r => r.status === 'VALIDATED').map(r => safeNumA(r[customMonthlyMetric]));
      const maxMA = Math.max(1, ...valsA);
      const pandComp = ((m.histHighlights && m.histHighlights.pandemic_period_comparison) || []);
      const metricLabelsA = {
        chapter_v_aihs: isEn ? 'Chapter V (F00–F99)' : 'Capítulo V (F00–F99)',
        depressive_episodes: isEn ? 'Depressive (F32–F33)' : 'Depressivos (F32–F33)',
        accepted_aihs: isEn ? 'All Pediatric (0–17)' : 'Total Pediátrico (0–17)'
      };
      const dispMask = v => {
        if (v === 'suppr.' || v === 'supr.') return isEn ? 'suppr.' : 'supr.';
        if (v === '<5') return '<5';
        const n = Number(v);
        if (Number.isFinite(n) && n > 0 && n < 5) return '<5';
        return Number.isFinite(n) ? n.toLocaleString(locA) : String(v ?? '—');
      };
      mountEl.innerHTML = `
        <div id="annualCohortDedicatedPage" style="display:flex; flex-direction:column; gap:14px;">
          <div class="q-card glow">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
              <div>
                <p class="q-eyebrow">${isEn ? 'Dedicated View · 2024 Annual Cohort (12/12 Months)' : 'Visão Dedicada · Coorte Anual 2024 (12/12 Meses)'}</p>
                <h2>${isEn ? `Annual Cohort Closure — Montes Claros/MG (314330 · ${m.annualYear})` : `Fechamento da Coorte Anual — Montes Claros/MG (314330 · ${m.annualYear})`}</h2>
                <p class="muted">${isEn ? 'Consolidated 12-month hospital table with monthly evolution and pandemic-period context (2015–2025). Cells <5 and complementary totals are masked.' : 'Tabela consolidada dos 12 meses com evolução mensal e contexto pré/durante/pós-pandemia (2015–2025). Células <5 e totais complementares protegidos.'}</p>
              </div>
              <div class="btn-row">
                ${['chapter_v_aihs', 'depressive_episodes', 'accepted_aihs'].map(k => `<button type="button" class="filter-btn ${customMonthlyMetric === k ? 'active' : ''}" data-ws-monthly="${k}">${esc(metricLabelsA[k])}</button>`).join('')}
              </div>
            </div>
            <div class="ws-kpi-grid" style="margin:12px 0;">
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">${isEn ? 'Raw MG AIHs (2024)' : 'AIHs Brutas MG (2024)'}</p><p class="kpi-num mono">${m.annualRaw.toLocaleString(locA)}</p></div>
              <div class="kpi-tile accent-indigo"><p class="kpi-lbl">${isEn ? 'MOC Residents (All Ages)' : 'Residentes MOC (Todas Idades)'}</p><p class="kpi-num mono">${m.annualMoc.toLocaleString(locA)}</p></div>
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Accepted 0–17 AIHs' : 'AIHs Aceitas 0–17'}</p><p class="kpi-num mono">${m.annualAccepted.toLocaleString(locA)}</p></div>
              <div class="kpi-tile accent-violet"><p class="kpi-lbl">${isEn ? 'Chapter V Primary' : 'Cap. V Principal'}</p><p class="kpi-num mono">${m.annualCapV.toLocaleString(locA)}</p></div>
            </div>
            <div class="month-chart-mini" role="img" aria-label="${isEn ? 'Monthly 2024 cohort chart' : 'Gráfico mensal da coorte 2024'}">
              ${series.map(row => {
                const rawVal = row[customMonthlyMetric];
                const isSuppr = rawVal === 'suppr.' || rawVal === 'supr.';
                const v = safeNumA(rawVal);
                const isSup = isSuppr || rawVal === '<5' || (v > 0 && v < 5);
                const vDisp = isSuppr ? (isEn ? 'suppr.' : 'supr.') : (isSup ? '<5' : String(v));
                const h = isSup ? 0 : Math.max(8, Math.round((v / maxMA) * 100));
                const isPk = !isSup && v === maxMA;
                return `<div class="month-mini-col" title="${esc(row.competency)}: ${esc(vDisp)} AIHs"><span class="mono" style="font-size:10.5px; font-weight:700; color:${isPk ? 'var(--viz-emerald)' : 'var(--text)'};">${esc(vDisp)}</span><div class="month-mini-track">${isSup ? `<div class="r3-suppressed-col" role="img" aria-label="${isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)'}"></div>` : `<div class="month-mini-bar ${isPk ? 'peak' : ''}" style="height:${h}%;"></div>`}</div><span class="month-mini-lbl mono">${esc(isEn ? row.shortEn : row.shortPt)}</span></div>`;
              }).join('')}
            </div>
            <p class="r3-mini-legend"><span><span class="r3-mini-swatch" aria-hidden="true"></span>${isEn ? 'Hatched band = suppressed to protect small cells (<5 = 0–4; no magnitude shown).' : 'Faixa hachurada = suprimido para proteger pequenas células (<5 = 0–4; sem magnitude).'}</span><span>${isEn ? 'Emerald bar = peak month.' : 'Barra verde = mês de pico.'}</span></p>
          </div>

          <div class="q-card">
            <h3>${isEn ? 'Month-by-Month Consolidated Table (2024-01 .. 2024-12)' : 'Tabela Consolidada Mês a Mês (2024-01 .. 2024-12)'}</h3>
            <div class="table-wrap" style="margin-top:8px;">
              <table class="responsive-cards">
                <thead><tr><th>${isEn ? 'Competency' : 'Competência'}</th><th>${isEn ? 'Accepted 0–17' : 'Aceitas 0–17'}</th><th>Cap. V</th><th>F32–F33</th><th>${isEn ? 'Mean LOS Cap. V' : 'Média DIAS_PERM'}</th></tr></thead>
                <tbody>
                  ${series.map(r => `<tr><td data-label="${isEn ? 'Comp.' : 'Comp.'}" class="mono"><strong>${esc(r.competency)}</strong> (${esc(isEn ? r.shortEn : r.shortPt)})</td><td data-label="0–17" class="mono">${esc(dispMask(r.accepted_aihs))}</td><td data-label="Cap. V" class="mono">${esc(dispMask(r.chapter_v_aihs))}</td><td data-label="F32–F33" class="mono">${esc(dispMask(r.depressive_episodes))}</td><td data-label="${isEn ? 'LOS' : 'Perm.'}" class="mono">${r.mean_los_cap_v != null ? (isEn ? Number(r.mean_los_cap_v).toFixed(2) : Number(r.mean_los_cap_v).toFixed(2).replace('.', ',')) + 'd' : '—'}</td></tr>`).join('')}
                </tbody>
              </table>
            </div>
            ${pandComp.length ? `<div class="grid-3" style="margin-top:12px;">${pandComp.map(p => `<div class="subcard"><p class="muted">${esc(isEn ? p.labelEn : p.labelPt)}</p><p class="kpi-value mono">${esc(dispMask(p.chapter_v_aihs))} AIHs</p><p class="muted mono">${esc(dispMask(p.accepted_aihs))} (0–17)</p></div>`).join('')}</div>` : ''}
          </div>
        </div>
      `;
      return;
    }

    if (key === 'age-distribution') {
      const locD = isEn ? 'en-US' : 'pt-BR';
      const safeNumD = x => (x === '<5' || x === 'suppr.' || x === 'supr.' || x == null || x === '') ? 0 : (Number.isFinite(Number(x)) ? Number(x) : 0);
      const maxAllA = Math.max(1, ...AGE_ORDER.map(a => safeNumD(m.annualAgeTotalsAll[a])));
      const maxCvA = Math.max(1, ...AGE_ORDER.map(a => safeNumD((m.annualAgeTotalsCapV || {})[a])));
      const histAgeAll = ((m.histEpidemio || {}).chapter_v_by_age || {}).age_totals || {};
      const histMerged04 = (((m.histEpidemio || {}).chapter_v_by_age || {}).merged_bands || {})['0 to 4 years'];
      const semBlocks = (((m.histEpidemio || {}).cid10_semantic || {}).blocks_summary) || [];
      const dispCellD = c => {
        if (c && typeof c === 'object') {
          const d = c.display || '<5';
          return c.suppressed ? `<span class="privacy-cell-suppressed">${esc((d === 'suppr.' || d === 'supr.') ? (isEn ? 'suppr.' : 'supr.') : d)}</span>` : `<strong class="mono">${esc(String(c.display ?? c.count ?? 0))}</strong>`;
        }
        if (c === 'suppr.' || c === 'supr.') return `<span class="privacy-cell-suppressed">${isEn ? 'suppr.' : 'supr.'}</span>`;
        if (c === '<5' || c == null) return '<span class="privacy-cell-suppressed">&lt;5</span>';
        const n = Number(c);
        return Number.isFinite(n) && n > 0 && n < 5 ? '<span class="privacy-cell-suppressed">&lt;5</span>' : `<strong class="mono">${esc(n.toLocaleString(locD))}</strong>`;
      };
      mountEl.innerHTML = `
        <div id="ageDistributionDedicatedPage" style="display:flex; flex-direction:column; gap:14px;">
          <div class="q-card glow">
            <p class="q-eyebrow">${isEn ? 'Dedicated View · COD_IDADE Normalization & Age Strata' : 'Visão Dedicada · Normalização COD_IDADE & Faixas Etárias'}</p>
            <h2>${isEn ? 'Pediatric Age Distribution: Infants (<1y) vs. Adolescents (15–17y)' : 'Distribuição Etária Pediátrica: Lactentes (<1a) vs. Adolescentes (15–17a)'}</h2>
            <p class="muted" style="margin-top:4px;">${isEn ? 'SIH/SUS encodes pediatric ages using COD_IDADE (2=days, 3=months, 4=years). Without normalizing days/months first, infants are misclassified as older children. General hospital volume is led by <1y, whereas Chapter V mental health admissions concentrate in 15–17y.' : 'O SIH/SUS codifica idades via COD_IDADE (2=dias, 3=meses, 4=anos). Sem normalizar dias e meses antes do filtro, lactentes são classificados incorretamente. O volume hospitalar geral é liderado por <1a, enquanto o Capítulo V concentra-se em 15–17a.'}</p>
            <div class="grid-3" style="margin-top:12px;">
              <div class="subcard"><p class="kpi-lbl">COD_IDADE = 2</p><p class="kpi-value mono">${isEn ? 'Days' : 'Dias'}</p><p class="muted">${isEn ? 'Mapped strictly to < 1 year' : 'Mapeado para < 1 ano'}</p></div>
              <div class="subcard"><p class="kpi-lbl">COD_IDADE = 3</p><p class="kpi-value mono">${isEn ? 'Months' : 'Meses'}</p><p class="muted">${isEn ? 'Mapped strictly to < 1 year' : 'Mapeado para < 1 ano'}</p></div>
              <div class="subcard"><p class="kpi-lbl">COD_IDADE = 4</p><p class="kpi-value mono">${isEn ? 'Years (1–17)' : 'Anos (1–17)'}</p><p class="muted">${isEn ? 'Adults (18+) excluded' : 'Adultos (18+) excluídos'}</p></div>
            </div>
          </div>

          <div class="q-card">
            <h3>${isEn ? '5-Band Age Matrix (2024 Cohort vs. 2015–2025 Cap. V)' : 'Matriz das 5 Faixas Etárias (Coorte 2024 vs. Cap. V 2015–2025)'}</h3>
            <div class="table-wrap" style="margin-top:8px;">
              <table class="responsive-cards">
                <thead><tr><th>${isEn ? 'Age Band' : 'Faixa Etária'}</th><th>${isEn ? '2024 All 0–17' : '2024 Geral 0–17'}</th><th>${isEn ? '2024 Cap. V' : '2024 Cap. V'}</th><th>${isEn ? '2015–2025 Cap. V' : '2015–2025 Cap. V'}</th></tr></thead>
                <tbody>
                  ${AGE_ORDER.map(a => `<tr><td data-label="${isEn ? 'Age Band' : 'Faixa Etária'}"><strong>${esc(isEn ? a : AGE_PT[a])}</strong></td><td data-label="${isEn ? '2024 All 0–17' : '2024 Geral 0–17'}" class="mono">${dispCellD(m.annualAgeTotalsAll[a])}</td><td data-label="2024 Cap. V" class="mono">${dispCellD((m.annualAgeTotalsCapV || {})[a])}</td><td data-label="2015–2025 Cap. V" class="mono">${dispCellD(histAgeAll[a])}</td></tr>`).join('')}
                </tbody>
              </table>
            </div>
            <p class="muted" style="margin:12px 0 6px; font-size:11.5px;">${isEn ? 'Bar scale note: Top faded bar scales to 2024 All 0–17 maximum; bottom solid bar scales independently to 2024 Chapter V maximum. Compare exact counts in the table above.' : 'Nota de escala das barras: Barra superior translúcida usa o máximo de 2024 Geral 0–17; barra inferior sólida usa o máximo de 2024 Cap. V (escalas independentes). Compare valores exatos na tabela acima.'}</p>
            <div style="display:flex; flex-direction:column; gap:8px;">
              ${AGE_ORDER.map((a, idx) => {
                const allN = safeNumD(m.annualAgeTotalsAll[a]);
                const rawCv = (m.annualAgeTotalsCapV || {})[a];
                const cvN = safeNumD(rawCv);
                const cvSup = rawCv === '<5' || rawCv === 'suppr.' || rawCv === 'supr.' || (cvN > 0 && cvN < 5);
                return `<div><div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:2px;"><span>${esc(isEn ? a : AGE_PT[a])}</span><span class="mono">${allN.toLocaleString(locD)} / Cap.V: ${cvSup ? (isEn ? 'suppr.' : 'supr.') : cvN.toLocaleString(locD)}</span></div><div class="bar-bg sm" style="margin-bottom:2px;"><div class="hbar-fill ${AGE_COLORS[idx]}" style="width:${Math.round((allN / maxAllA) * 100)}%; opacity:0.5;"></div></div>${cvSup ? `<div class="r3-suppressed-lane" role="img" aria-label="${isEn ? 'suppressed to protect small cells (no magnitude shown)' : 'suprimido para proteger pequenas células (sem magnitude)'}"><span>${isEn ? 'Suppressed to protect small cells — no magnitude bar shown' : 'Suprimido para proteger pequenas células — sem barra de magnitude'}</span></div>` : `<div class="bar-bg sm"><div class="hbar-fill ${AGE_COLORS[idx]}" style="width:${Math.round((cvN / maxCvA) * 100)}%;"></div></div>`}</div>`;
              }).join('')}
            </div>
            ${histMerged04 != null ? `<p class="muted" style="margin:10px 0 0; font-size:11.5px;">${isEn ? `Safe merged band (2015–2025 Cap. V · R1/R5): <strong>0 to 4 years = ${esc(String(histMerged04))} AIHs</strong> (reconciles with 29 + 227 + 440 = 715; individual &lt;1y and 1–4y bands stay merged across all surfaces).` : `Faixa agregada segura (2015–2025 Cap. V · R1/R5): <strong>0 a 4 anos = ${esc(String(histMerged04))} AIHs</strong> (reconcilia com 29 + 227 + 440 = 715; &lt;1a e 1–4a permanecem agregadas em todas as superfícies).`}</p>` : ''}
          </div>

          ${semBlocks.length ? `
          <div class="q-card">
            <h3>${isEn ? '4-Band Plausibility Matrix (Canonical View)' : 'Matriz de Plausibilidade em 4 Faixas (Visão Canônica)'}</h3>
            <p class="muted" style="margin:4px 0 10px; font-size:12.5px;">${isEn ? 'To avoid duplicating the full 11-block × 4-band WHO table across three pages, the complete privacy-protected matrix lives in Semantic ICD-10 (F00–F99) & F01.' : 'Para evitar duplicar a tabela completa de 11 blocos OMS × 4 faixas em três páginas, a matriz integral protegida (<5) está centralizada em CID-10 Semântico (F00–F99) & F01.'}</p>
            <button type="button" class="btn-primary" data-ws-route="research/icd10">${isEn ? 'Open Canonical 11-Block Matrix →' : 'Abrir Matriz Canônica de 11 Blocos →'}</button>
          </div>` : ''}
        </div>
      `;
      return;
    }

    if (key === 'geography-analysis') {
      const wn = ((global.THOTH_WAVES_2015_2025 || {}).niches) || {};
      const aRxo = (wn.study_a_pediatric_mh || {}).residence_x_occurrence;
      const bRxo = (wn.study_b_scorpionism || {}).residence_x_occurrence;
      const cRxo = (wn.study_c_covid19 || {}).residence_x_occurrence;
      const fmtG = (cell) => (!cell ? '—' : (isEn && cell.display === 'supr.' ? 'suppr.' : esc(String(cell.display))));
      mountEl.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:14px;">
          <div class="q-card glow">
            <h2>${isEn ? 'Geographic Delimitation: MUNIC_RES vs. MUNIC_MOV (A, B & C)' : 'Análise Geográfica: MUNIC_RES vs. MUNIC_MOV (A, B e C)'}</h2>
            <p class="muted" style="margin:6px 0 14px;">${isEn ? 'Study A separates Montes Claros residents (314330) from hospital occurrence (MUNIC_MOV=314330). Studies B & C separate MG residents treated in MG (rate numerator) from occurrence in MG. Limitation: MG residents hospitalized outside MG are absent from RDMG*.dbc.' : 'O Estudo A separa residentes de Montes Claros (314330) da ocorrência hospitalar (MUNIC_MOV=314330). Os Estudos B e C separam residentes de MG tratados em MG (numerador da taxa) da ocorrência em MG. Limitação: residentes de MG internados fora de MG não constam em RDMG*.dbc.'}</p>
            <div class="ws-kpi-grid">
              <div class="kpi-tile accent-indigo"><p class="kpi-lbl">${isEn ? 'Raw MG (2024 · 12m)' : 'Brutos MG (2024 · 12 meses)'}</p><p class="kpi-num mono">${m.annualRaw.toLocaleString(isEn ? 'en-US' : 'pt-BR')}</p><p class="muted">${isEn ? '100% MG RD files' : '100% arquivos RD MG'}</p></div>
              <div class="kpi-tile accent-rose"><p class="kpi-lbl">${isEn ? 'Excluded Stage 1 (A)' : 'Excluídas Etapa 1 (A)'}</p><p class="kpi-num mono">${Number(m.reconciliationAnnual.rejected_stage_1_geography || 1523625).toLocaleString(isEn ? 'en-US' : 'pt-BR')}</p><p class="muted">MUNIC_RES != 314330</p></div>
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">${isEn ? 'MOC Residents (2024)' : 'Residentes MOC (2024)'}</p><p class="kpi-num mono">${m.annualMoc.toLocaleString(isEn ? 'en-US' : 'pt-BR')}</p><p class="muted">MUNIC_RES = "314330"</p></div>
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'MOC Pediatric (0–17 · 2024)' : 'MOC Pediátrico (0–17 · 2024)'}</p><p class="kpi-num mono">${m.annualAccepted.toLocaleString(isEn ? 'en-US' : 'pt-BR')}</p><p class="muted">${isEn ? `${((m.annualAccepted / Math.max(1, m.annualMoc)) * 100).toFixed(1)}% of MOC AIHs` : `${((m.annualAccepted / Math.max(1, m.annualMoc)) * 100).toFixed(1).replace('.', ',')}% das AIHs de MOC`}</p></div>
            </div>
          </div>
          <div class="q-card">
            <h3>${isEn ? 'Residence × Occurrence Summary (2015–2025 · 100% MUNIC_RES Completeness)' : 'Resumo Residência × Ocorrência (2015–2025 · Completude MUNIC_RES: 100%)'}</h3>
            <div class="table-wrap" style="margin-top:8px;">
              <table class="responsive-cards">
                <thead><tr><th>${isEn ? 'Study' : 'Estudo'}</th><th>${isEn ? 'Occurrence' : 'Ocorrência'}</th><th>${isEn ? 'Residents (treated in MG)' : 'Residentes (tratados em MG)'}</th><th>${isEn ? 'Other UF' : 'Outras UFs'}</th><th>${isEn ? 'Unknown/Inv.' : 'Ign./Inv.'}</th></tr></thead>
                <tbody>
                  ${aRxo ? `<tr><td data-label="${isEn ? 'Study' : 'Estudo'}"><strong>A · Montes Claros (F00–F99)</strong></td><td data-label="${isEn ? 'Occ.' : 'Ocor.'}" class="mono">${fmtG(aRxo.occurrence_total)} (MUNIC_MOV=314330)</td><td data-label="${isEn ? 'Res.' : 'Res.'}" class="mono">${fmtG(aRxo.resident_total)} (MUNIC_RES=314330)</td><td data-label="${isEn ? 'Other UF' : 'Outra UF'}" class="mono">${fmtG(aRxo.occurrence_other_UF)}</td><td data-label="${isEn ? 'Unk.' : 'Ign.'}" class="mono">${fmtG(aRxo.occurrence_unknown_or_invalid)}</td></tr>` : ''}
                  ${bRxo ? `<tr><td data-label="${isEn ? 'Study' : 'Estudo'}"><strong>B · Minas Gerais (T63.2)</strong></td><td data-label="${isEn ? 'Occ.' : 'Ocor.'}" class="mono">${fmtG(bRxo.occurrence_total)}</td><td data-label="${isEn ? 'Res.' : 'Res.'}" class="mono">${fmtG(bRxo.resident_MG)}</td><td data-label="${isEn ? 'Other UF' : 'Outra UF'}" class="mono">${fmtG(bRxo.resident_other_UF)}</td><td data-label="${isEn ? 'Unk.' : 'Ign.'}" class="mono">${fmtG(bRxo.residence_unknown_or_invalid)}</td></tr>` : ''}
                  ${cRxo ? `<tr><td data-label="${isEn ? 'Study' : 'Estudo'}"><strong>C · Minas Gerais (B34.2, 2020–2025)</strong></td><td data-label="${isEn ? 'Occ.' : 'Ocor.'}" class="mono">${fmtG(cRxo.occurrence_total)}</td><td data-label="${isEn ? 'Res.' : 'Res.'}" class="mono">${fmtG(cRxo.resident_MG)}</td><td data-label="${isEn ? 'Other UF' : 'Outra UF'}" class="mono">${fmtG(cRxo.resident_other_UF)}</td><td data-label="${isEn ? 'Unk.' : 'Ign.'}" class="mono">${fmtG(cRxo.residence_unknown_or_invalid)}</td></tr>` : ''}
                </tbody>
              </table>
            </div>
            <div class="btn-row" style="margin-top:10px;">
              <button type="button" data-ws-route="research/niche-mental-health">${isEn ? 'Study A →' : 'Estudo A →'}</button>
              <button type="button" data-ws-route="research/niche-scorpionism">${isEn ? 'Study B Details →' : 'Detalhes Estudo B →'}</button>
              <button type="button" data-ws-route="research/niche-covid19">${isEn ? 'Study C Details →' : 'Detalhes Estudo C →'}</button>
            </div>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'data-limitations') {
      const items = [
        [isEn ? 'AIH ≠ Unique Patient' : 'AIH ≠ Paciente Único', isEn ? `${m.annualAccepted.toLocaleString('en-US')} AIHs in 2024 Montes Claros (${Number((m.histRec && m.histRec.final_validated) || 46134).toLocaleString('en-US')} in 2015–2025) are hospital billing authorizations; a single prolonged stay may produce continuation AIHs.` : `${m.annualAccepted.toLocaleString('pt-BR')} AIHs em Montes Claros em 2024 (${Number((m.histRec && m.histRec.final_validated) || 46134).toLocaleString('pt-BR')} em 2015–2025) são autorizações de faturamento hospitalar; internações longas podem gerar AIHs de continuação.`],
        [isEn ? 'Readmission Constraints' : 'Limites para Reinternação', isEn ? 'Public RD microdata lack a persistent patient key across visits, so individual readmission rates are not calculated.' : 'Microdados públicos (RD) não possuem chave longitudinal de paciente; portanto taxas de reinternação não são calculadas.'],
        [isEn ? 'Inpatient Setting Only' : 'Apenas Rede Hospitalar SUS', isEn ? 'Outpatient clinics, CAPS, ER visits without admission, and private care are outside SIH/SUS.' : 'CAPS, ambulatórios, pronto-socorro sem internação e saúde suplementar não integram o SIH/SUS.'],
        [isEn ? '2025 Consolidation Lag' : 'Defasagem de Consolidação 2025', isEn ? 'All 132/132 monthly DBCs (2015-01..2025-12) are collected, but late-2025 competencies (2025-10..2025-12) remain provisional until final DATASUS annual closure.' : 'Todos os 132/132 DBCs mensais (2015-01..2025-12) foram coletados, mas competências finais de 2025 (2025-10..2025-12) são provisórias até o fechamento anual definitivo do DATASUS.']
      ];
      const bridgeRows = [
        [isEn ? 'Neutral Bronze (MG Base)' : 'Bronze Neutro (Base MG)', isEn ? 'MG statewide (MUNIC_RES / MUNIC_MOV)' : 'MG estadual (MUNIC_RES / MUNIC_MOV)', '2015–2025 (132m)', '14,430,324 → 1,982,744', isEn ? 'COD_IDADE 2(d)/3(m)/4(y) 0–17; IDENT 1 (1,982,348) + 5 (396); 12,447,580 adults/invalid excluded' : 'COD_IDADE 2(d)/3(m)/4(a) 0–17; IDENT 1 (1.982.348) + 5 (396); 12.447.580 adultos/inválidos excluídos'],
        [isEn ? '2024 MOC Annual Slice' : 'Coorte Anual MOC 2024', 'Montes Claros (MUNIC_RES=314330)', '2024 (12m)', '5,281', isEn ? 'Subset of Neutral Bronze for 2024 MOC residents aged 0–17 (explains 5,281)' : 'Subconjunto do Bronze Neutro para residentes 0–17 de MOC em 2024 (explica 5.281)'],
        [isEn ? 'Study A · Mental Health' : 'Estudo A · Saúde Mental', 'Montes Claros (MUNIC_RES=314330)', '2015–2025 (132m)', '46,134 → 715 (Cap. V)', isEn ? 'DIAG_PRINC F00–F99 (715); X60–X84 (28) in separate non-additive layer' : 'DIAG_PRINC F00–F99 (715); X60–X84 (28) em camada separada não aditiva'],
        [isEn ? 'Study B · Scorpionism' : 'Estudo B · Escorpionismo', isEn ? 'Minas Gerais statewide' : 'Minas Gerais estadual', '2015–2025 (132m)', '1,982,744 / 1,982,381 → 5,515', isEn ? 'DIAG_PRINC T63.2 (5,515; 1,982,744 Bronze rows / 1,982,381 dedup N_AIH, Δ=363); 3,209 paired with DIAGSEC1..9=X22; 256 X22 without T63.2' : 'DIAG_PRINC T63.2 (5.515; 1.982.744 linhas Bronze / 1.982.381 N_AIH únicos, Δ=363); 3.209 pareadas com DIAGSEC1..9=X22; 256 X22 sem T63.2'],
        [isEn ? 'Study C · COVID-19' : 'Estudo C · COVID-19', isEn ? 'Minas Gerais statewide' : 'Minas Gerais estadual', isEn ? '2020–2025 active (72m)' : '2020–2025 ativo (72m)', '1,062,133 → 3,992', isEn ? 'Union B34.2 (3,823 primary + 169 secondary-only = 3,992; U07.1/U07.2=0; 2015–2019=0 control; no MIS-C)' : 'União B34.2 (3.823 principal + 169 só secundário = 3.992; U07.1/U07.2=0; 2015–2019=0 controle; sem SIM-P)']
      ];
      mountEl.innerHTML = `
        <div class="q-card glow">
          <p class="q-eyebrow">${isEn ? 'Methodological Safeguards · 60-Second Manager Bridge' : 'Salvaguardas Metodológicas · Ponte de Universos (60s)'}</p>
          <h2 style="margin-bottom:12px;">${isEn ? 'Universes, Case Definitions & Data Limitations' : 'Universos, Definições de Caso & Limitações dos Dados'}</h2>
          <div class="table-wrap hscroll-scroller" style="overflow-x:auto; margin-bottom:14px;">
            <table class="data-table" id="p05UniverseBridgeTable" style="width:100%; border-collapse:collapse; font-size:12px;">
              <thead>
                <tr>
                  <th style="text-align:left; padding:6px;">${isEn ? 'Layer / Study' : 'Camada / Estudo'}</th>
                  <th style="text-align:left; padding:6px;">${isEn ? 'Geography' : 'Geografia'}</th>
                  <th style="text-align:left; padding:6px;">${isEn ? 'Competence Window' : 'Janela de Competência'}</th>
                  <th style="text-align:right; padding:6px;">${isEn ? 'AIHs (0–17y)' : 'AIHs (0–17a)'}</th>
                  <th style="text-align:left; padding:6px;">${isEn ? 'Case Definition & Technical Rule' : 'Definição de Caso & Regra Técnica'}</th>
                </tr>
              </thead>
              <tbody>
                ${bridgeRows.map(r => `<tr><td style="padding:5px 6px;"><strong>${esc(r[0])}</strong></td><td style="padding:5px 6px;">${esc(r[1])}</td><td class="mono" style="padding:5px 6px;">${esc(r[2])}</td><td class="mono" style="text-align:right; padding:5px 6px;">${esc(r[3])}</td><td style="padding:5px 6px;">${esc(r[4])}</td></tr>`).join('')}
              </tbody>
            </table>
          </div>
          <div class="grid-2">
            ${items.map(([t, b]) => `<div class="kpi-tile accent-amber"><h3 style="margin-bottom:4px; color:var(--viz-amber);">${esc(t)}</h3><p class="muted" style="color:var(--text);">${esc(b)}</p></div>`).join('')}
          </div>
        </div>
      `;
      return;
    }

    if (key === 'system-architecture') {
      const nodes = [
        ['01', 'DATASUS FTP', isEn ? 'RD*.dbc state microdata' : 'Arquivos RD*.dbc por UF', {
          in: isEn ? 'Official public FTP (2015-01..2025-12)' : 'FTP público oficial (2015-01..2025-12)',
          out: isEn ? '132 raw RDMG*.dbc files (untouched)' : '132 arquivos RDMG*.dbc brutos (intactos)',
          mods: 'manifests/datasus_132_dbc_hashes.json',
          gate: isEn ? 'Immutable raw inputs; SHA-256 recorded per competency; late-2025 provisional lag disclosed.' : 'Brutos imutáveis; SHA-256 registrado por competência; defasagem provisória de fim de 2025 declarada.'
        }],
        ['02', 'Extraction Harness', isEn ? 'SHA-256 + Mode 1–3 gates' : 'SHA-256 + Travas Modos 1–3', {
          in: isEn ? 'Local .dbc import or controlled FTP download' : 'Importação local .dbc ou download FTP controlado',
          out: isEn ? 'Verified .meta.json + JSONL execution logs' : 'Metadados .meta.json + logs JSONL verificados',
          mods: 'acquisition/cli.py · acquisition/app.py',
          gate: isEn ? 'Mode 3 requires explicit CLI confirmation token; static browser UI never downloads live data.' : 'Modo 3 exige token explícito no CLI; interface estática no navegador nunca dispara downloads.'
        }],
        ['03', 'Python ETL & Bronze', isEn ? 'pyreaddbc + COD_IDADE + Residence' : 'pyreaddbc + COD_IDADE + Residência', {
          in: isEn ? '14,430,324 raw MG rows (132 competencies)' : '14.430.324 linhas brutas de MG (132 competências)',
          out: isEn ? '1,982,744 strict 0–17y Neutral Bronze rows' : '1.982.744 linhas estritas 0–17 anos em Bronze Neutro',
          mods: 'core/bronze.py · core/contracts.py · core/residence.py',
          gate: isEn ? 'Zero adults 18+; DuckDB 1.5.6 + Pandera 0.37.1 schema check; MUNIC_RES 100.00% valid 6-digit IBGE.' : 'Zero adultos 18+; contrato DuckDB 1.5.6 + Pandera 0.37.1; MUNIC_RES 100,00% válido (6 dígitos IBGE).'
        }],
        ['04', 'Data Validation', isEn ? 'Dates + Reconciliation Funnel' : 'Datas + Funil de Reconciliação', {
          in: isEn ? 'Bronze & study-scoped dataframes (A, B, C)' : 'Camada Bronze e dataframes isolados (A, B e C)',
          out: isEn ? 'Balanced stage logs + <5 anti-differencing tables' : 'Reconciliação equilibrada + tabelas <5 protegidas',
          mods: 'src/validate_data.py · tests/test_p0_4_anti_differencing.py',
          gate: isEn ? 'Rule <5 covers integers 0–4 (zero included beside suppressed neighbors); 2D + coupled M1/M2 interval solver blocks subtraction leaks.' : 'Regra <5 cobre inteiros 0–4 (zero incluído junto a vizinho suprimido); solver 2D + intervalo acoplado M1/M2 bloqueia vazamento por subtração.'
        }],
        ['05', 'SQL Modeling (sql/)', isEn ? 'Star Schema + AIH-unit Queries' : 'Star Schema + Queries por AIH', {
          in: isEn ? 'Validated Study A historical cohort (46,134 AIHs)' : 'Coorte histórica validada Estudo A (46.134 AIHs)',
          out: isEn ? '5 dims + 2 facts + 7 BI views + 14 Power BI exports' : '5 dimensões + 2 fatos + 7 views BI + 14 exportações',
          mods: 'src/sql_warehouse.py · sql/schema.sql · bi/',
          gate: isEn ? 'SQL == Python reconciled across 10/10 queries; unit strictly AIH, never unique patient.' : 'SQL == Python reconciliado em 10/10 consultas; unidade estritamente AIH, nunca paciente único.'
        }],
        ['06', 'Web Observatory & BI', isEn ? 'Static Panel + Power BI (.pbip)' : 'Painel Estático + Power BI (.pbip)', {
          in: isEn ? 'Privacy-safe aggregated JSON/JS payloads' : 'Payloads JSON/JS agregados e protegidos (<5)',
          out: isEn ? 'Bilingual EN/PT observatory + 7/7 CI release gates' : 'Observatório bilíngue EN/PT + 7/7 release gates',
          mods: 'index.html · assets/js/ · scripts/verify_release_gates.py',
          gate: isEn ? 'Seal locked IN DEVELOPMENT while external validation (started 2026-12-23) is ongoing.' : 'Selo travado em desenvolvimento enquanto a validação externa (23/12/2026) está em andamento.'
        }]
      ];
      const sel = nodes[activePipelineIdx] || nodes[0];
      const det = sel[3];
      mountEl.innerHTML = `
        <div class="q-card glow">
          <h2>${isEn ? 'Interactive 6-Stage System Architecture' : 'Arquitetura Interativa em 6 Camadas'}</h2>
          <p class="muted" style="max-width:72ch; line-height:1.55;">${isEn ? 'Click any stage to inspect its input, output, modules, and integrity guarantee.' : 'Clique em qualquer etapa para inspecionar entrada, saída, módulos e garantia de integridade.'}</p>
          <div class="pipeline-flow">
            ${nodes.map((n, idx) => `
              <button type="button" class="pipeline-node ${idx === activePipelineIdx ? 'active' : ''}" data-ws-pipe="${idx}">
                <span class="pipeline-step-num">${n[0]}</span>
                <strong style="font-size:12px;">${esc(n[1])}</strong>
                <span class="muted" style="font-size:11px;">${esc(n[2])}</span>
              </button>
            `).join('')}
          </div>
          <div class="kpi-tile accent-cyan" style="margin-top:12px;">
            <h3 style="margin:0 0 8px;">${sel[0]} · ${esc(sel[1])} — <span class="muted" style="font-weight:500;">${esc(sel[2])}</span></h3>
            <div class="ws-tech-def-grid" style="margin-top:0;">
              <div class="ws-tech-def-box">
                <p style="margin:0 0 4px;"><strong>${isEn ? 'Input:' : 'Entrada:'}</strong> ${esc(det.in)}</p>
                <p style="margin:0;"><strong>${isEn ? 'Output:' : 'Saída:'}</strong> ${esc(det.out)}</p>
              </div>
              <div class="ws-tech-def-box">
                <p style="margin:0 0 4px;"><strong>${isEn ? 'Modules:' : 'Módulos:'}</strong> <span class="mono">${esc(det.mods)}</span></p>
                <p style="margin:0;"><strong>${isEn ? 'Guarantee / Gate:' : 'Garantia / Portão:'}</strong> ${esc(det.gate)}</p>
              </div>
            </div>
          </div>
          <div class="btn-row" style="margin-top:12px;">
            <button type="button" class="btn-primary" data-ws-route="overview/stack">${isEn ? 'Open Technical Workbench Overview' : 'Abrir Painel Geral de Engenharia'}</button>
            <button type="button" data-ws-route="engineering/etl">${isEn ? 'Inspect Stage 0–4 ETL Funnel' : 'Inspecionar Funil ETL Etapas 0–4'}</button>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'sql-modeling') {
      const wh = m.warehouseSummary || {};
      const checks = Array.isArray(wh.reconciliation_checks) ? wh.reconciliation_checks : [];
      const tblCounts = wh.table_counts || {};
      const repoBlob = 'https://github.com/GOMESAI/sihsus-pediatric-observatory/blob/main';
      const fmtTblCnt = v => {
        if (v === null || v === undefined) return '—';
        if (typeof v === 'string' && (v === 'suppr.' || v === 'supr.' || v.startsWith('<'))) {
          return (v === 'suppr.' || v === 'supr.') ? (isEn ? 'suppr.' : 'supr.') : v;
        }
        const n = Number(v);
        return Number.isFinite(n) ? n.toLocaleString(isEn ? 'en-US' : 'pt-BR') : String(v);
      };
      const starTables = [
        ['dim_calendar', isEn ? 'Monthly/quarterly calendar (2015–2025) & pandemic phase' : 'Calendário mensal/trimestral e fase pandêmica', tblCounts.dim_calendar],
        ['dim_age_stratum', isEn ? '5 normalized pediatric age strata (COD_IDADE)' : '5 faixas etárias pediátricas normalizadas', tblCounts.dim_age_stratum],
        ['dim_icd10_group', isEn ? 'Mutually exclusive Chapter V subgroups & X60–X84' : 'Subgrupos Cap. V mutuamente exclusivos e X60–X84', tblCounts.dim_icd10_group],
        ['dim_aih_type', isEn ? 'Administrative IDENT domain (1 = Normal, 5 = Long-Stay)' : 'Domínio IDENT oficial (1 = Normal, 5 = Longa Perm.)', tblCounts.dim_aih_type],
        ['dim_clinical_plausibility', isEn ? 'Plausibility flags (PLAUSIBLE, ANOMALY, REVIEW)' : 'Sinalizadores clínico-etários sem deleção bruta', tblCounts.dim_clinical_plausibility],
        ['fact_aih_admissions', isEn ? 'LGPD-pseudonymized AIH grain (HMAC-SHA256 key, zero PII)' : 'Tabela fato AIH pseudonimizada (HMAC-SHA256 local, zero PII)', tblCounts.fact_aih_admissions],
        ['fact_secondary_diagnoses', isEn ? 'Normalized DIAGSEC1..9 & TPDISEC rows (4,792 unique AIHs with DIAGSEC1; row total suppr. to protect <5 in DIAGSEC2..9)' : 'Linhas normalizadas DIAGSEC1..9 e TPDISEC (4.792 AIHs únicas com DIAGSEC1; total de linhas supr. para proteger <5 em DIAGSEC2..9)', tblCounts.fact_secondary_diagnoses]
      ];
      mountEl.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:14px;">
          <div class="q-card glow">
            <div class="sec-head">
              <div>
                <p class="q-eyebrow">${isEn ? 'Data Warehouse & BI Layer' : 'Armazenamento Analítico & BI'}</p>
                <h2>${isEn ? 'SQLite Star Schema & Power BI Semantic Package' : 'Star Schema SQLite & Pacote Semântico Power BI'}</h2>
                <p class="muted">${isEn ? 'Built directly by Python ETL via src/sql_warehouse.py with LGPD-pseudonymized keys (no raw 13-digit N_AIH, full NASC, CEP, or CPF_AUT) and 14 Parquet/CSV exports for Power BI.' : 'Construído pelo Python via src/sql_warehouse.py com chaves pseudonimizadas LGPD (zero N_AIH, NASC, CEP ou CPF_AUT) e 14 arquivos Parquet/CSV para Power BI.'}</p>
              </div>
              <span class="badge ${wh.sql_vs_python_reconciled ? 'badge-success' : 'badge-warning'} mono">${wh.sql_vs_python_reconciled ? 'SQL == PYTHON: RECONCILED' : 'SCHEMA IMPLEMENTED'}</span>
            </div>
            <div class="ws-kpi-grid" style="margin-bottom:14px;">
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">Star Schema</p><p class="kpi-num mono">5 + 2</p><p class="muted">${isEn ? '5 Dimensions + 2 Fact tables' : '5 Dimensões + 2 Fatos'}</p></div>
              <div class="kpi-tile accent-indigo"><p class="kpi-lbl">fact_aih_admissions</p><p class="kpi-num mono">${fmtTblCnt(tblCounts.fact_aih_admissions || 0)}</p><p class="muted">${esc(fmtTblCnt(tblCounts.fact_secondary_diagnoses))} ${isEn ? 'secondary diag rows (DIAGSEC1..9; 4,792 unique AIHs)' : 'linhas diag. sec. (DIAGSEC1..9; 4.792 AIHs únicas)'}</p></div>
              <div class="kpi-tile accent-teal"><p class="kpi-lbl">Power BI Views</p><p class="kpi-num mono">${(wh.bi_views || []).length || 7}</p><p class="muted">${wh.exported_file_count || 14} Parquet/CSV artifacts</p></div>
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'SQL Queries Verified' : 'Queries Validadas'}</p><p class="kpi-num mono">${wh.queries_verified || 10}/10</p><p class="muted">LGPD: ${String(wh.lgpd_pseudonymized !== false)}</p></div>
            </div>
            <div class="table-wrap">
              <table class="responsive-cards">
                <thead><tr><th>Table</th><th>Role</th><th>Rows</th></tr></thead>
                <tbody>
                  ${starTables.map(([tName, tDesc, tCnt]) => `<tr><td data-label="Table" class="mono"><strong>${esc(tName)}</strong></td><td data-label="Role">${esc(tDesc)}</td><td data-label="Rows" class="mono">${esc(fmtTblCnt(tCnt))}</td></tr>`).join('')}
                </tbody>
              </table>
            </div>
          </div>

          ${checks.length ? `
            <div class="q-card">
              <h3>${isEn ? 'SQL == Python Mathematical Reconciliation Matrix (Live Warehouse Output)' : 'Matriz de Reconciliação SQL == Python (Execução Real)'}</h3>
              <div class="table-wrap" style="margin-top:8px;">
                <table class="responsive-cards">
                  <thead><tr><th>Metric</th><th>SQL (SQLite)</th><th>Python (Pandas)</th><th>Status</th></tr></thead>
                  <tbody>
                    ${checks.map(c => `<tr><td data-label="Metric" class="mono">${esc(c.metric)}</td><td data-label="SQL" class="mono">${esc(String(c.sql))}</td><td data-label="Python" class="mono">${esc(String(c.python))}</td><td data-label="Status"><span class="badge ${c.match ? 'badge-success' : 'badge-danger'} mono">${c.match ? 'MATCH ✓' : 'MISMATCH'}</span></td></tr>`).join('')}
                  </tbody>
                </table>
              </div>
            </div>
          ` : ''}

          <div class="q-card">
            <h3>${isEn ? 'Versioned SQL & Power BI Repository Artifacts' : 'Artefatos Versionados (SQL & Power BI)'}</h3>
            <p class="muted">${isEn ? 'Inspect all DDL, analytical SQL queries, DAX measures, Power Query M ingestion, and visual JSON theme files directly on GitHub.' : 'Inspecione DDL, queries analíticas SQL, medidas DAX, scripts Power Query M e o tema Quantum JSON diretamente no GitHub.'}</p>
            <div class="btn-row" style="margin-top:10px;">
              <a class="btn-primary" style="text-decoration:none; padding:7px 12px; border-radius:8px;" href="${repoBlob}/sql/schema.sql" target="_blank" rel="noopener noreferrer">sql/schema.sql ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/sql/views_powerbi.sql" target="_blank" rel="noopener noreferrer">sql/views_powerbi.sql ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/sql/epidemiological_queries.sql" target="_blank" rel="noopener noreferrer">sql/epidemiological_queries.sql ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/bi/dax_measures.dax" target="_blank" rel="noopener noreferrer">bi/dax_measures.dax ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/bi/power_query_m/load_star_schema.pq" target="_blank" rel="noopener noreferrer">bi/load_star_schema.pq ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/bi/theme_quantum_sihsus.json" target="_blank" rel="noopener noreferrer">bi/theme_quantum_sihsus.json ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBlob}/bi/POWERBI_INTEGRATION_GUIDE.md" target="_blank" rel="noopener noreferrer">bi/POWERBI_INTEGRATION_GUIDE.md ↗</a>
            </div>
            <pre class="mono" style="margin-top:12px;">python -m acquisition.cli build-warehouse --uf MG --historical</pre>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'build-journal') {
      const repoBlob = 'https://github.com/GOMESAI/sihsus-pediatric-observatory/blob/main';
      const cfg = global.PROJECT_PROFILE_CONFIG || {};
      const testTotal = cfg.automatedTestCount != null ? Number(cfg.automatedTestCount) : 'N/A';
      const verTag = esc(cfg.releaseVersion || 'v5.7.1');
      const milestones = [
        ['1 · 2026-11-28 → 12-07', isEn ? 'Pre-Git Author Record · Retrospective' : 'Pré-Git (Autor) · Retrospectivo', 'badge-muted', isEn ? 'Smartphone Draft → Desktop & GitHub' : 'Rascunho no Celular → PC & GitHub', isEn ? 'Initial study spreadsheet started on smartphone (Nov 28), migrated to desktop (Dec 3), published to GitHub (Dec 7) alongside DIO/Itaú Java+IA (22%).' : 'Planilha inicial no smartphone (28/11), migração ao PC (03/12) e primeiros commits no GitHub (07/12), conectado ao bootcamp Itaú + DIO (22%).', 'overview/executive-summary'],
        ['2 · 2026-12-08 → 12-09', isEn ? 'Git-Verified Historical' : 'Histórico Verificado (Git)', 'badge-cyan', isEn ? 'Extraction Harness & 407-AIH Pilot' : 'Extraction Harness & Piloto (407 AIHs)', isEn ? 'Replaced manual Excel workflow with modular Python ETL + controlled DATASUS FTP pilot (RDMG2401.dbc: 122,143 -> 407 AIHs) and human review.' : 'Substituição de planilhas por pipeline Python modular + coleta controlada do piloto (RDMG2401.dbc: 122.143 -> 407 AIHs) com homologação humana.', 'audit/harness-demo'],
        ['3 · 2026-12-10', isEn ? 'Git-Verified Historical' : 'Histórico Verificado (Git)', 'badge-cyan', isEn ? 'Reconciliation & IT_SIHSUS_1603 Rigor' : 'Reconciliação & Rigor IT_SIHSUS_1603', isEn ? 'Fixed stage exclusion formulas, cross-checked IDENT/SEQ_AIH5 against official DATASUS layout docs, and added mobile cards + A4 PDF print.' : 'Correção matemática das exclusões por etapa, conferência oficial de IDENT/SEQ_AIH5 no layout DATASUS e responsividade A4/mobile.', 'engineering/architecture'],
        ['4 · 2026-12-12', isEn ? 'Git-Verified Historical' : 'Histórico Verificado (Git)', 'badge-cyan', isEn ? '2024 Annual Cohort (5,281 AIHs)' : 'Coorte Anual 2024 (5.281 AIHs)', isEn ? 'Consolidated 12/12 monthly competencies of MG/2024 with Chapter V x Age, DIAGSEC1..9, DIAS_PERM, and Apache-2.0/security governance.' : 'Consolidação dos 12 meses de 2024 (115 Cap. V) com cruzamentos CID-10 × Idade, DIAGSEC1..9, DIAS_PERM e governança Apache-2.0.', 'research/annual-cohort'],
        ['5 · 2026-12-13 (v3.0)', isEn ? 'Git-Verified Historical' : 'Histórico Verificado (Git)', 'badge-cyan', isEn ? 'Observatory Workspace (v3.0 UI)' : 'Workspace do Observatório & Busca Global', isEn ? 'Unified navigation into a 5-folder hierarchical directory with Executive/Technical lenses, global Ctrl+K search, and color-coded visualizations.' : 'Navegação unificada em diretório de 5 pastas estilo GitHub Settings, jornadas Executiva/Técnica, busca Ctrl+K e gráficos comparativos.', 'overview/executive-summary'],
        ['6 · 2026-12-13 (v3.1)', isEn ? 'Git-Verified Historical' : 'Histórico Verificado (Git)', 'badge-cyan', isEn ? 'Human Clinical Audit Catch (<1y anomaly)' : 'Auditoria Humana (anomalia <1a & Vigilância)', isEn ? 'Manual testing caught a broken analytics shortcut and an implausible <1y depressive-episode record, driving non-destructive plausibility rules & Y10–Y34/T36–T50 layers.' : 'Auditoria manual própria identificou falha no atalho e AIH anômala de <1 ano (episódio depressivo), originando regras não destrutivas e camadas Y10–Y34/T36–T50.', 'research/epidemiology'],
        ['7 · 2026-12-13 (v4.0)', isEn ? 'Git-Verified Historical' : 'Histórico Verificado (Git)', 'badge-cyan', isEn ? 'English Repo, SQLite Star Schema, BI & 2015–2025' : 'SQLite Star Schema, Power BI & Série 2015–2025', isEn ? '100% English repo structure (bilingual UI preserved), verified SQL==Python Star Schema, Power BI bi/ package, factorial profile, and 132/132 months (46,134 AIHs).' : 'Estrutura em inglês para recrutadores, Star Schema SQL==Python, pacote Power BI (bi/), análise fatorial e série completa 2015–2025 (46.134 AIHs).', 'engineering/sql'],
        ['8 · 2026-12-14 (v4.1)', isEn ? 'Git-Verified Historical' : 'Histórico Verificado (Git)', 'badge-cyan', isEn ? 'Semantic CID-10 (F012), Child Privacy (<5), Harness Sandbox & Diary Sync' : 'Semântica CID-10 (F012), Privacidade <5, Sandbox & Diário Contínuo', isEn ? 'Added 11-block WHO semantic matrix & forensic F012 SIGTAP audit, Two-Environment LGPD/ECA <5 child protection (zero public CNES/row PII), 6Q Executive UX, 9-stage synthetic Harness sandbox, and mandatory post-verification diary sync.' : 'Matriz semântica de 11 blocos e auditoria forense F012 SIGTAP, proteção infantil LGPD/ECA (<5 sem CNES ou linhas públicas), UX em 6 perguntas, Sandbox de 9 etapas e regra permanente de sincronização do diário.', 'research/icd10'],
        ['9 · 2026-12-18 (v5.0–v5.1)', isEn ? 'Git-Verified Historical · PR #6/#7' : 'Histórico Verificado · PR #6/#7', 'badge-cyan', isEn ? '7 Preventive Barriers, Shared 2015–2025 Bronze, Menu Especial, PBIP & Niche Hub' : '7 Barreiras Preventivas, Bronze Único, Menu Especial, PBIP & Hub de Nichos', isEn ? 'Shipped 7 deterministic barriers, DuckDB/Pandera Layer A Bronze reusing 132 raw DBCs, Menu Especial (0–17y), pre-wired Power BI PBIP (26 DAX, 20 visuals), gzip preview server, and luminous Cover + symmetric Study A/B/C pages with international SVG symbols.' : 'Entregues 7 barreiras determinísticas, Bronze Neutro DuckDB/Pandera reutilizando os 132 DBCs, Menu Especial (0–17a), Power BI PBIP pré-conectado (26 DAX, 20 visuais), servidor gzip e Capa iluminada com páginas simétricas A/B/C e símbolos SVG internacionais.', 'research/niche-mental-health'],
        ['10 · 2026-12-18 (v5.2)', isEn ? 'Git-Verified Historical (v5.2)' : 'Histórico Verificado (v5.2)', 'badge-cyan', isEn ? 'Mobile UX Review: Lens Portal, Clean Exec Prose, Per-Niche Sandbox & Diary Sync' : 'Revisão Mobile: Seletor de Lente, Texto Executivo Limpo, Sandbox por Nicho & Diário', isEn ? 'Placed Executive/Technical switcher above the 3 Niche Cards, hid raw paths/CLI in Executive Mode with upfront methodological callouts, fixed per-niche Menu Especial Sandbox (preserveLens: true + hidden legacy MH charts), added ?v=5.2.0 cache-busting, and synced README, Build Journal, Diary (19 entries at v5.2), inventory & 96 pytest checks at that milestone.' : 'Seletor Executivo/Técnico posicionado acima dos 3 cards na Capa, texto executivo sem caminhos/CLI com nota metodológica no topo, correção do Sandbox Menu Especial por nicho (preserveLens: true e legado de Saúde Mental oculto), cache-busting ?v=5.2.0 e sincronização de README, Build Journal, Diário (19 entradas na v5.2), inventário e 96 testes pytest naquele marco.', 'audit/harness-demo']
      ];
      const revisions = [
        ['2026-11-28 → 12-08', isEn ? 'Manual spreadsheet planning -> Integrated Python Extraction Harness' : 'Planilhas manuais -> Extraction Harness integrado em Python', isEn ? 'Ensured SHA-256 verification, duplicate blocking & reproducibility.' : 'Garantiu SHA-256, idempotência anti-duplicidade e reprodutibilidade.'],
        ['2026-12-10', isEn ? 'Single 121,736 rejected sum -> Stage-by-stage territory vs. age reconciliation' : 'Soma única de 121.736 rejeitados -> Reconciliação por etapa', isEn ? 'Prevented confusing non-resident AIHs with resident exclusions.' : 'Evitou misturar AIHs de outros municípios com exclusões etárias de Montes Claros.'],
        ['2026-12-13 (v4.0)', isEn ? 'Mixed PT/EN filenames -> English repository structure (bilingual UI intact)' : 'Arquivos mistos PT/EN -> Repositório em inglês (painel bilíngue)', isEn ? 'Improved readability for global engineering reviewers without losing PT-BR.' : 'Facilitou avaliação internacional preservando integralmente o painel em português.'],
        ['2026-12-14 (v4.1)', isEn ? 'Public sanitized alert rows -> Strict 2-Environment Isolation & <5 suppression' : 'Linhas sanitizadas no HTML/MD -> Isolamento em 2 Ambientes & supressão <5', isEn ? 'Eliminated indirect re-identification risk (LGPD Art. 14, ECA Digital Lei 15.211/2025).' : 'Eliminou risco de reidentificação indireta infantojuvenil (LGPD Art. 14 / ECA Digital).'],
        ['2026-12-18 (v5.0–v5.1)', isEn ? 'Separate single-study ETL -> Shared 132-DBC Neutral Bronze + Menu Especial (0–17y)' : 'ETL único de estudo -> Bronze Neutro 132 DBCs + Menu Especial (0–17a)', isEn ? 'Reused the same raw repository for A/B/C without mixing denominators or adults 18+.' : 'Reutilizou o mesmo repositório bruto nos nichos A/B/C sem misturar denominadores nem adultos 18+.'],
        ['2026-12-18 (v5.2)', isEn ? 'Tech paths in Exec view & shared MH Sandbox -> Clean Exec prose & Per-Niche Sandbox' : 'Caminhos técnicos no Executivo e Sandbox legado -> Linguagem limpa e Sandbox por Nicho', isEn ? 'Born from real smartphone QA; preserves Executive/Technical lens inside the Harness.' : 'Nascido de revisão real no celular; preserva a lente Executivo/Técnico ao entrar no Sandbox.']
      ];
      mountEl.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:14px;">
          <div class="q-card glow">
            <div class="sec-head">
              <div>
                <p class="q-eyebrow">${isEn ? 'Project Origins · First-Person Journal' : 'Origem do Projeto · Diário em 1ª Pessoa'}</p>
                <h2>${isEn ? 'Build Journal, Consolidated History & ICMJE/CRediT Provenance' : 'Diário de Construção, Memória Histórica & Proveniência Científica'}</h2>
                <p class="muted">${isEn ? 'Gabriel Gomes da Silva (Montes Claros/MG) — Public Healthcare Nursing Technician (UNIMONTES, Mar 2020–Present; nursing since 2016), ADS student (Unigranrio | Afya EAD, Dec 2026–Jul 2029, classes Feb 2027), and active PT-BR AI evaluator/translator (OneForma, Oct 2026–Present). LinkedIn snapshot: 2026-12-26 (13 certs · 3 courses · 8 roles · 25 skills).' : 'Gabriel Gomes da Silva (Montes Claros/MG) — Técnico em Enfermagem servidor público (UNIMONTES, mar/2020–atual; Enfermagem desde 2016), graduando em ADS (Unigranrio | Afya EAD, dez/2026–jul/2029, aulas fev/2027) e avaliador/tradutor PT-BR de IA (OneForma, ativo out/2026–atual). Snapshot LinkedIn: 26/12/2026 (13 cert. · 3 cursos · 8 exp. · 25 competências).'}</p>
              </div>
              <span class="badge badge-cyan mono">2026-11-28 → ${verTag}</span>
            </div>
            <div class="ws-kpi-grid" style="margin-bottom:14px;">
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">${isEn ? 'Project Origin' : 'Início Real'}</p><p class="kpi-num mono" style="font-size:17px;">28/11 → 03/12</p><p class="muted">${isEn ? 'Pre-Git Smartphone/PC → Git history' : 'Pré-Git Celular/PC → histórico Git'}</p></div>
              <div class="kpi-tile accent-indigo"><p class="kpi-lbl">${isEn ? 'Author Snapshot (26/12/2026)' : 'Perfil do Autor (26/12/2026)'}</p><p class="kpi-num mono" style="font-size:17px;">13 Cert · 8 Exp</p><p class="muted">${isEn ? '3 courses · 2 degrees · 2 projects · 25 skills' : '3 cursos · 2 formações · 2 projetos · 25 competências'}</p></div>
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">${isEn ? 'Deterministic Proof' : 'Prova Determinística'}</p><p class="kpi-num mono">SQL == Python</p><p class="muted">${isEn ? `0% LLM numbers · ${testTotal} pytest · <5 privacy` : `0% números de LLM · ${testTotal} testes · privacidade <5`}</p></div>
              <div class="kpi-tile accent-amber"><p class="kpi-lbl">${isEn ? 'English Level' : 'Idioma Inglês'}</p><p class="kpi-num mono" style="font-size:17px;">A2 (In Progress)</p><p class="muted">${isEn ? 'Remote course · Targeting global & BR firms' : 'Curso remoto A2 · Empresas globais/BR'}</p></div>
            </div>
            <div class="callout info">
              <p class="callout-title">${isEn ? 'Honest First-Person Principle & Documentary Limits' : 'Princípio de Transparência em 1ª Pessoa & Limites Documentais'}</p>
              <p style="margin:0; font-size:13px; line-height:1.55;">
                ${isEn
                  ? 'As an early-stage ADS student, I directed an AI coding agent via structured prompts while keeping 100% human ownership over public-health domain rules, clinical catches (<1y depressive-episode anomaly, 17 F012 cases), child privacy boundaries (<5 suppression), and deterministic verification (Pytest + SQLite). Pre-Git dates (Nov 28 – Dec 6) rely on author records and are labeled as retrospective reconstructions rather than automated Git logs.'
                  : 'Como graduando recém-ingresso em ADS, dirigi o agente de IA por engenharia de prompt mantendo 100% das decisões de saúde pública, auditorias clínicas (anomalia <1a de episódio depressivo, 17 casos F012), blindagem infantojuvenil (<5) e validação determinística (Pytest + SQLite). Registros pré-Git (28/11 a 06/12) vêm das anotações do autor e são identificados explicitamente como reconstrução retrospectiva, nunca inventando metadados ausentes.'}
              </p>
            </div>
          </div>

          <div class="q-card">
            <h3>${isEn ? `Ten Auditable Turning Points (Pre-Git → ${esc((global.PROJECT_PROFILE_CONFIG || {}).releaseVersion || 'v5.7.1')})` : `Dez Marcos Decisórios em Ordem Cronológica (Pré-Git → ${esc((global.PROJECT_PROFILE_CONFIG || {}).releaseVersion || 'v5.7.1')})`}</h3>
            <div style="display:flex; flex-direction:column; gap:8px; margin-top:10px;">
              ${milestones.map(([dt, provLbl, provCls, tt, desc, targetRoute]) => `
                <div class="subcard" style="padding:10px 12px;">
                  <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; margin-bottom:4px; align-items:center;">
                    <strong>${esc(tt)}</strong>
                    <div style="display:flex; gap:6px; flex-wrap:wrap;">
                      <span class="badge ${provCls}">${esc(provLbl)}</span>
                      <span class="badge badge-muted mono">${esc(dt)}</span>
                    </div>
                  </div>
                  <p class="muted" style="margin:0 0 6px; color:var(--text); font-size:12.5px;">${esc(desc)}</p>
                  <button type="button" style="font-size:11.5px; padding:3px 9px;" data-ws-route="${esc(targetRoute)}">${isEn ? 'Open Related Module →' : 'Abrir Módulo Relacionado →'}</button>
                </div>
              `).join('')}
            </div>
          </div>

          <div class="q-card">
            <h3>${isEn ? 'Historical Memory & Permanent Synchronization Protocol' : 'Memória de Decisões & Protocolo Permanente de Sincronização'}</h3>
            <details class="subcard" style="margin-top:8px; padding:9px 12px;">
              <summary style="cursor:pointer; font-weight:700; font-size:13px;">${isEn ? 'Methodological & Architectural Decision Revisions (Preserving Prior History)' : 'Revisões Metodológicas & Arquiteturais (Decisões Anteriores Preservadas)'}</summary>
              <div style="display:flex; flex-direction:column; gap:8px; margin-top:8px;">
                ${revisions.map(([p, chg, why]) => `
                  <div style="border-top:1px dashed var(--border); padding-top:6px;">
                    <span class="badge badge-muted mono">${esc(p)}</span> <strong>${esc(chg)}</strong>
                    <p class="muted" style="margin:3px 0 0; font-size:12px;">${esc(why)}</p>
                  </div>
                `).join('')}
              </div>
            </details>
            <details class="subcard" style="margin-top:8px; padding:9px 12px;">
              <summary style="cursor:pointer; font-weight:700; font-size:13px;">${isEn ? 'Permanent Continuous Diary Sync Rule (13 Triggers · 10 Post-Verification Steps)' : 'Regra Permanente de Sincronização Contínua do Diário (13 Gatilhos · 10 Etapas Pós-Validação)'}</summary>
              <p class="muted" style="margin:8px 0 0; font-size:12.5px; line-height:1.55;">
                ${isEn
                  ? 'Enforced via .agent/rules/diary-sync-protocol.md and .github/pull_request_template.md: every relevant code, validation, privacy, UI, or scientific update must update docs/AUTHOR_DEVELOPMENT_DIARY.md in first person AFTER tests pass (never marking planned work as complete), verify zero PII via audit_public_artifact_privacy, and regenerate both bilingual PDFs via export-diary-pdf --lang both.'
                  : 'Instituída em .agent/rules/diary-sync-protocol.md e .github/pull_request_template.md: toda alteração relevante de código, validação, privacidade, interface ou investigação clínica exige atualizar docs/AUTHOR_DEVELOPMENT_DIARY.md em 1ª pessoa APÓS os testes passarem (proibido marcar trabalho planejado como concluído), confirmar zero PII e regenerar os PDFs bilíngues via export-diary-pdf --lang both.'}
              </p>
            </details>
          </div>

          <div class="q-card">
            <h3>${isEn ? 'Author Technical Profile, Verified Certifications & Diary Files' : 'Perfil Técnico do Autor, Certificações & Documentos do Diário'}</h3>
            <p class="muted">${isEn ? 'LinkedIn snapshot (2026-12-26): 13 certificates (4 Sovrano AI, 6 DIO, 1 OneForma Project Echo, 1 Fiocruz Mental Health, +1 prior Jul 2026 freelance cert detailed in the full diary), 3 courses, 8 roles, 2 degrees, 2 GitHub projects & 25 skills. Personal email and recruiter-only fields are intentionally omitted (LGPD minimization).' : 'Snapshot LinkedIn (26/12/2026): 13 certificados (4 Sovrano AI, 6 DIO, 1 OneForma Project Echo, 1 Fiocruz Saúde Mental e +1 certificação concluída em jul/2026 detalhada no diário completo), 3 cursos, 8 experiências, 2 formações, 2 projetos GitHub e 25 competências. E-mail pessoal e preferências privadas de recrutador foram omitidos (minimização LGPD).'}</p>
            <details class="subcard" style="margin-top:10px; padding:10px 12px;">
              <summary style="cursor:pointer; font-weight:700; font-size:13px; color:var(--link-accent, #34d399);">${isEn ? 'Expand Full Author Profile (Education, Experience, 13 Certs, Courses & Projects)' : 'Abrir Perfil Técnico Completo do Autor (Formação, Experiências, 13 Certificados, Cursos & Projetos)'}</summary>
              <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(min(240px, 100%), 1fr)); gap:10px; margin-top:10px; font-size:12.5px; line-height:1.5;">
                <div>
                  <strong>${isEn ? 'Education (2)' : 'Formação Acadêmica (2)'}</strong>
                  <ul style="margin:4px 0 0; padding-left:18px;">
                    <li>Unigranrio | Afya — ${isEn ? 'Systems Analysis & Dev. (ADS, EAD)' : 'ADS (tecnólogo EAD)'} · ${isEn ? 'Dec 2026–Jul 2029 (classes Feb 2027)' : 'dez/2026–jul/2029 (aulas fev/2027)'}</li>
                    <li>${isEn ? 'Unimontes Technical Health School — Nursing Tech (2015–2017)' : 'Escola Técnica de Saúde da Unimontes — Técnico em Enfermagem (2015–2017)'}</li>
                  </ul>
                  <strong style="display:block; margin-top:8px;">${isEn ? 'Projects (2)' : 'Projetos (2)'}</strong>
                  <ul style="margin:4px 0 0; padding-left:18px;">
                    <li><a style="color:var(--link-accent, #34d399); text-decoration:none;" href="https://github.com/GOMESAI/sihsus-pediatric-observatory" target="_blank" rel="noopener noreferrer">SIH/SUS Pediatric Observatory ↗</a> (${isEn ? 'Nov 2026–Present' : 'nov/2026–atual'})</li>
                    <li><a style="color:var(--link-accent, #34d399); text-decoration:none;" href="https://github.com/GOMESAI/agente-organizador-tarefas-trello-dio" target="_blank" rel="noopener noreferrer">Python AI Agent — Trello Workflow Automation ↗</a> (${isEn ? 'Dec 2026–Present' : 'dez/2026–atual'})</li>
                  </ul>
                  <strong style="display:block; margin-top:8px;">${isEn ? 'Languages & Public Links' : 'Idiomas & Links Públicos'}</strong>
                  <p class="muted" style="margin:4px 0 0; font-size:12px;">${isEn ? 'Portuguese (Native) · English (Basic A2)' : 'Português (nativo) · Inglês (A2, básico)'} · <a style="color:var(--link-accent, #34d399); text-decoration:none;" href="https://www.linkedin.com/in/gabriel-gomes-599030142" target="_blank" rel="noopener noreferrer">LinkedIn ↗</a> · <a style="color:var(--link-accent, #34d399); text-decoration:none;" href="https://github.com/GOMESAI" target="_blank" rel="noopener noreferrer">GitHub ↗</a></p>
                </div>
                <div>
                  <strong>${isEn ? 'Experience Summary (8)' : 'Experiências Profissionais (8)'}</strong>
                  <ul style="margin:4px 0 0; padding-left:18px;">
                    <li><strong>OneForma</strong> (${isEn ? 'Oct 2026–Present, active' : 'out/2026–atual, ativo'}) — ${isEn ? 'PT-BR AI annotation/evaluation & translation' : 'Anotação/avaliação PT-BR & tradução'}</li>
                    <li><strong>UNIMONTES</strong> (${isEn ? 'Mar 2020–Present' : 'mar/2020–atual'}) — ${isEn ? 'Public servant Nursing Tech (ICU & Surgical)' : 'Servidor público · CTI e Bloco Cirúrgico'}</li>
                    <li><strong>Home Care</strong> (${isEn ? 'Jul 2016–Present' : 'jul/2016–atual'}) — ${isEn ? 'Home nursing care' : 'Atendimentos domiciliares'}</li>
                    <li>${isEn ? 'Prior AI Evaluator role (Jul–Dec 2026, concluded — details in Diary Entry 73)' : 'Avaliador de Modelos de IA anterior (jul–dez/2026, concluído — detalhe na Entrada 73)'}</li>
                    <li>Irmandade N. Sra. das Mercês (${isEn ? 'Jan 2018–Nov 2023 · Hemodynamics' : 'jan/2018–nov/2023 · Hemodinâmica'}) · Hosp. Aroldo Tourinho (2019–2020) · VGX (2017) · Hosp. Dilson Godinho (2016–2017)</li>
                  </ul>
                </div>
                <div>
                  <strong>${isEn ? 'Certificates (13) & Courses (3)' : 'Certificados (13) & Cursos (3)'}</strong>
                  <ul style="margin:4px 0 0; padding-left:18px;">
                    <li><strong>Sovrano AI (4, ${isEn ? 'Dec 2026' : 'dez/2026'}):</strong> AI Agents, Spot AI Writing, Evaluating AI Answers, AI Training &amp; Evaluation</li>
                    <li><strong>DIO (6, ${isEn ? 'Nov–Dec 2026' : 'nov–dez/2026'}):</strong> DIO Agent, Prompt Eng., AI &amp; Agents, Studies w/ AI (2h), Modern AI (2h), Itaú Java+IA (1h)</li>
                    <li><strong>OneForma (1, ${isEn ? 'Nov 2026' : 'nov/2026'}):</strong> Project Echo – Audio Quality Evaluation</li>
                    <li><strong>Fiocruz (1, ${isEn ? 'Nov 2017' : 'nov/2017'}):</strong> ${isEn ? 'Mental Health, Alcohol & Other Drugs' : 'Saúde Mental, Álcool e outras Drogas'} · <strong>+1</strong> ${isEn ? 'Jul 2026 cert (Diary Entry 73)' : 'cert. jul/2026 (Entrada 73)'}</li>
                    <li><strong>${isEn ? 'Courses (3):' : 'Cursos (3):'}</strong> ${isEn ? 'Surgical Instrumentation (Unimontes #707), Intro to Prompt Engineering, Intro to Rubrics' : 'Instrumentação cirúrgica (Unimontes nº 707), Intro to Prompt Engineering, Intro to Rubrics'}</li>
                  </ul>
                </div>
              </div>
              <p class="muted" style="margin:8px 0 0; font-size:11.5px;"><strong>${isEn ? 'Skills (25):' : 'Competências (25):'}</strong> ${isEn ? 'Analytical skills, Prompt Engineering, Git, Pytest, Power BI, Pandas, SQL, Python, Text/Audio Transcription, AI Prompt Analysis, Proofreading, Nursing/ICU/Surgical/Emergency/Home Care, Customer Service, Leadership, Sales & Strategic Planning.' : 'Habilidades analíticas, Engenharia de prompts, Git, Pytest, Power BI, Pandas, SQL, Python, Transcrição de texto/áudio, Análise de prompts, Revisão, Enfermagem/CTI/Bloco/Pronto-socorro/Home care, Atendimento, Liderança, Vendas e Planejamento estratégico.'}</p>
            </details>
            <div class="callout" style="margin-top:12px;">
              <p class="callout-title">${isEn ? 'External Validation — In Progress (Started 2026-12-23 · N=11 as of 2026-12-29 · Weekly Updates)' : 'Validação Externa — Em Progresso (Início: 23/12/2026 · N=11 em 29/12/2026 · Atualização Semanal)'}</p>
              <p style="margin:0; font-size:12.5px; line-height:1.5;">
                ${isEn
                  ? 'Ongoing since 2026-12-23 with weekly anonymized updates from Google Forms (N=11 responses 2026-12-23–28: 2A: 9 · 2B: 2 · 2C: 0 data-science gap; 1 open Track 2B <5/privacy clarification flag). Raw spreadsheet stays private; not peer review or institutional endorsement. '
                  : 'Em andamento desde 23/12/2026, com atualização semanal anonimizada via Google Forms (N=11 respostas de 23–28/12/2026: 2A: 9 · 2B: 2 · 2C: 0 lacuna em ciência de dados; 1 sinal aberto na trilha 2B sobre <5/privacidade). Planilha bruta privada; não constitui revisão por pares ou endosso institucional. '}
                <a style="color:var(--link-accent, #34d399); font-weight:600; text-decoration:none;" href="https://docs.google.com/forms/d/e/1FAIpQLSdxMTLv3DZppzmZZSYXt80HifvO1scMXPoePrMcpS7bWxoyUg/viewform" target="_blank" rel="noopener noreferrer">${isEn ? 'Open Google Form (Respondents) ↗' : 'Abrir Google Forms (Validador) ↗'}</a>
                ·
                <a style="color:var(--link-accent, #34d399); font-weight:600; text-decoration:none;" href="${repoBlob}/docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md" target="_blank" rel="noopener noreferrer">${isEn ? 'Anonymized Results (N=11) ↗' : 'Síntese Anonimizada (N=11) ↗'}</a>
                ·
                <a style="color:var(--link-accent, #34d399); font-weight:600; text-decoration:none;" href="${repoBlob}/docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md" target="_blank" rel="noopener noreferrer">${isEn ? 'Validation History ↗' : 'Histórico de Validação ↗'}</a>
              </p>
              <p style="margin:6px 0 0; font-size:12px; line-height:1.45; color:var(--muted);">
                ${isEn
                  ? 'Correction note (Entry 92): v5.7.1 dark-mode print & CID-10/competency search issues reported by Alexandre da Silva Macedo (Stringhini Varejo Inteligente — authorized technical acknowledgment, not peer review/endorsement) were fixed in b8d238e/99b8163 and re-verified live on 2026-12-29. '
                  : 'Nota de correção (Entrada 92): os ajustes de impressão em modo escuro e filtro CID-10/competência (v5.7.1), apontados por Alexandre da Silva Macedo (Stringhini Varejo Inteligente — agradecimento técnico autorizado, ≠ revisão por pares/endosso), foram corrigidos em b8d238e/99b8163 e reconferidos ao vivo em 29/12/2026. '}
                <a style="color:var(--link-accent, #34d399); font-weight:600; text-decoration:none;" href="${repoBlob}/docs/AUTHOR_DEVELOPMENT_DIARY.md" target="_blank" rel="noopener noreferrer">${isEn ? 'Details in Entry 92 ↗' : 'Detalhes na Entrada 92 ↗'}</a>
              </p>
            </div>
            <div class="thoth-diary-bar">
              <a class="btn-primary" style="text-decoration:none; padding:7px 12px; border-radius:8px;" href="${repoBlob}/docs/AUTHOR_DEVELOPMENT_DIARY.md" target="_blank" rel="noopener noreferrer">${isEn ? 'Read docs/AUTHOR_DEVELOPMENT_DIARY.md (Consolidated) ↗' : 'Ler docs/AUTHOR_DEVELOPMENT_DIARY.md (Diário Completo) ↗'}</a>
              <a class="thoth-pill-link thoth-pdf-pt" href="docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf" download="AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf" target="_blank" rel="noopener noreferrer">${isEn ? 'PDF · Português (PT-BR) ⬇' : 'PDF · Português (PT-BR) ⬇'}</a>
              <a class="thoth-pill-link thoth-pdf-en" href="docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf" download="AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf" target="_blank" rel="noopener noreferrer">${isEn ? 'PDF · English (EN Companion) ⬇' : 'PDF · English (Guia EN + Original) ⬇'}</a>
              <a class="thoth-pill-link" href="${repoBlob}/docs/BUILD_JOURNAL.md" target="_blank" rel="noopener noreferrer">${isEn ? 'Read docs/BUILD_JOURNAL.md ↗' : 'Ler docs/BUILD_JOURNAL.md ↗'}</a>
              <a class="thoth-pill-link" href="${repoBlob}/docs/DIARY_SYNC_PROTOCOL.md" target="_blank" rel="noopener noreferrer">${isEn ? 'Continuous Sync Protocol ↗' : 'Protocolo de Sincronização ↗'}</a>
              <a class="thoth-pill-link" href="${repoBlob}/docs/AI_DISCLOSURE_AND_PROVENANCE.md" target="_blank" rel="noopener noreferrer">${isEn ? 'ICMJE/CRediT Statement ↗' : 'Declaração ICMJE/CRediT ↗'}</a>
            </div>
          </div>
        </div>
      `;
      return;
    }

    if (key === 'harness-overview' || key === 'etl-pipeline' || key === 'error-reports' || key === 'processing-snapshots' || key === 'execution-logs') {
      const rec = m.hasHistorical ? m.histRec : (m.reconciliationAnnual || {});
      const rawN = Number(rec.raw_rows || m.annualRaw || 0);
      const mocN = Number(rec.after_munic_res || m.annualMoc || 0);
      const accN = Number(rec.final_validated || m.annualAccepted || 0);
      const rejGeo = Number(rec.rejected_stage_1_geography || Math.max(0, rawN - mocN));
      const rejAge = Number(rec.rejected_stage_2_age || Math.max(0, mocN - accN));
      const capVN = m.hasHistorical
        ? Number(((m.histEpidemio || {}).chapter_v_by_age || {}).total_chapter_v_primary_aihs || 0)
        : m.annualCapV;
      const scopeTag = m.hasHistorical ? `Montes Claros/MG (314330) · 2015–2025 (${m.histMonthsValidated}/${m.histMonthsExpected}m)` : `Montes Claros/MG (314330) · ${m.annualYear} (${m.monthsValidated}/12)`;
      if (key === 'error-reports') {
        mountEl.innerHTML = `
          <div class="q-card glow">
            <p class="q-eyebrow">${isEn ? '05. Execution & Audit · Exclusions (A–E)' : '05. Execução & Auditoria · Exclusões (A–E)'}</p>
            <h2>${isEn ? 'Traceable Unique Exclusions (No Double-Counting)' : 'Exclusões Únicas Rastreáveis (Sem Dupla Contagem)'}</h2>
            <p class="muted" style="margin:4px 0 12px;">${esc(scopeTag)} · ${isEn ? 'Balanced:' : 'Balanceado:'} <strong>${Boolean(rec.reconciliation_balanced)}</strong></p>
            <div class="table-wrap">
              <table class="responsive-cards">
                <thead><tr><th>${isEn ? 'Stage' : 'Etapa'}</th><th>${isEn ? 'Excluded AIHs' : 'AIHs Excluídas'}</th><th>${isEn ? 'Rule' : 'Regra'}</th></tr></thead>
                <tbody>
                  <tr><td data-label="Stage"><strong>A · Geography</strong></td><td data-label="Excluded" class="mono">${rejGeo.toLocaleString(isEn ? 'en-US' : 'pt-BR')}</td><td data-label="Rule">MUNIC_RES != 314330</td></tr>
                  <tr><td data-label="Stage"><strong>B · Pediatric Age</strong></td><td data-label="Excluded" class="mono">${rejAge.toLocaleString(isEn ? 'en-US' : 'pt-BR')}</td><td data-label="Rule">${isEn ? 'Adults 18+ / invalid COD_IDADE' : 'Adultos 18+ / COD_IDADE inválido'}</td></tr>
                  <tr><td data-label="Stage"><strong>C–E · Dates / Quality / Dup</strong></td><td data-label="Excluded" class="mono">0</td><td data-label="Rule">${isEn ? 'DT_SAIDA >= DT_INTER; unique N_AIH' : 'DT_SAIDA >= DT_INTER; N_AIH único'}</td></tr>
                </tbody>
              </table>
            </div>
            <div class="btn-row" style="margin-top:12px;"><button type="button" data-ws-route="audit/harness-demo">${isEn ? 'Open Full Harness →' : 'Abrir Harness Completo →'}</button></div>
          </div>`;
        return;
      }
      if (key === 'processing-snapshots') {
        mountEl.innerHTML = `
          <div class="q-card glow">
            <p class="q-eyebrow">${isEn ? '05. Execution & Audit · Snapshots' : '05. Execução & Auditoria · Snapshots'}</p>
            <h2>${isEn ? 'Active Snapshot & Cohort Comparison (Pilot vs. 2024 vs. 2015–2025)' : 'Snapshot Ativo & Comparação (Piloto vs. 2024 vs. 2015–2025)'}</h2>
            <p class="muted" style="margin:4px 0 12px;">ID: <code class="mono">${esc(m.latestExecutionId)}</code> · SHA-256: <code class="mono">${esc(m.latestSha256.slice(0, 24))}…</code></p>
            <div class="grid-3">
              <div class="kpi-tile accent-muted"><p class="kpi-lbl">Jan 2024 Pilot</p><p class="kpi-num mono">407 AIHs</p><p class="muted">RDMG2401.dbc (1m)</p></div>
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">2024 Annual Cohort</p><p class="kpi-num mono">${m.annualAccepted.toLocaleString(isEn ? 'en-US' : 'pt-BR')} AIHs</p><p class="muted">RDMG2401..2412 (12m)</p></div>
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">2015–2025 MOC (A)</p><p class="kpi-num mono">${accN.toLocaleString(isEn ? 'en-US' : 'pt-BR')} AIHs</p><p class="muted">132/132 months</p></div>
            </div>
          </div>`;
        return;
      }
      if (key === 'execution-logs') {
        mountEl.innerHTML = `
          <div class="q-card glow">
            <p class="q-eyebrow">${isEn ? '05. Execution & Audit · Logs' : '05. Execução & Auditoria · Logs'}</p>
            <h2>${isEn ? 'Execution Logs & Local JSONL Importer' : 'Logs de Execução & Importador JSONL Local'}</h2>
            <p class="muted" style="margin:4px 0 12px;">${isEn ? 'Static GitHub Pages never executes Python or stores raw server logs. Use the Harness Sandbox importer to inspect real execution_history.jsonl files locally in your browser.' : 'O GitHub Pages estático não executa Python nem armazena logs brutos do servidor. Use o importador do Sandbox para inspecionar arquivos execution_history.jsonl localmente no navegador.'}</p>
            <p class="muted mono" style="font-size:12px;">Latest audited snapshot: ${esc(m.latestExecutionId)} · status=${esc(ctx.snap.validation_status)}</p>
            <div class="btn-row" style="margin-top:10px;"><button type="button" class="btn-primary" data-ws-route="audit/harness-demo">${isEn ? 'Open Log Importer (.json/.jsonl) →' : 'Abrir Importador de Logs (.json/.jsonl) →'}</button></div>
          </div>`;
        return;
      }
      const lines = [
        { cls: 'term-info', txt: `[1/6] DATASUS FTP verified: ${m.annualUf} ${scopeTag}` },
        { cls: 'term-ok', txt: `[2/6] SHA-256 & pyreaddbc verified across ${m.hasHistorical ? m.histMonthsValidated : 12} DBCs · latest: ${m.latestSha256.slice(0, 16)}...` },
        { cls: 'term-info', txt: `[3/6] Stage 1 Geography (MUNIC_RES=314330): ${rawN.toLocaleString(isEn ? 'en-US' : 'pt-BR')} -> ${mocN.toLocaleString(isEn ? 'en-US' : 'pt-BR')} MOC` },
        { cls: 'term-ok', txt: `[4/6] Stage 2 Pediatric Age (0–17 COD_IDADE): ${mocN.toLocaleString(isEn ? 'en-US' : 'pt-BR')} -> ${accN.toLocaleString(isEn ? 'en-US' : 'pt-BR')} accepted` },
        { cls: 'term-ok', txt: `[5/6] Stage 3–4 Dates, SQL & Cap. V: 0 invalid dates · ${capVN.toLocaleString(isEn ? 'en-US' : 'pt-BR')} Cap. V · balanced=${Boolean(rec.reconciliation_balanced)}` },
        { cls: 'term-lock', txt: `[6/6] Static GitHub Pages never executes Python · Mode 3 CLI enforces explicit confirmation` }
      ].slice(0, guidedHarnessStep);

      const funnel = [
        { lbl: isEn ? `Stage 0 · Raw MG Input (${scopeTag})` : `Etapa 0 · Bruto MG (${scopeTag})`, val: rawN, pct: 100, cls: 'bar-indigo' },
        { lbl: isEn ? 'Stage 1 · MOC Residence (314330)' : 'Etapa 1 · Residentes MOC', val: mocN, pct: Math.max(4, Math.round((mocN / Math.max(1, rawN)) * 100)), cls: 'bar-cyan' },
        { lbl: isEn ? 'Stage 2 · Ages 0–17 Accepted' : 'Etapa 2 · Faixa 0–17 Aceita', val: accN, pct: Math.max(3, Math.round((accN / Math.max(1, rawN)) * 100)), cls: 'bar-emerald' },
        { lbl: isEn ? 'Stage 3–4 · Principal Cap. V' : 'Etapa 3–4 · Cap. V Principal', val: capVN, pct: 2, cls: 'bar-violet' }
      ];

      mountEl.innerHTML = `
        <div class="q-card glow" style="margin-bottom:14px;">
          <div class="sec-head">
            <div>
              <h2>${esc(isEn ? global.WS_ROUTE_INDEX[routeId].en : global.WS_ROUTE_INDEX[routeId].pt)}</h2>
              <p class="muted">${isEn ? 'Reproduced directly from verified Python Execution Harness outputs (2024 cohort & latest execution snapshot).' : 'Reproduzido diretamente das saídas verificadas do Extraction Harness Python.'}</p>
            </div>
            <span class="badge ${ctx.snap.validation_status === 'PASSED' ? 'badge-success' : 'badge-warning'} mono">${esc(ctx.snap.validation_status)} · ${esc(m.latestExecutionId)}</span>
          </div>
          <div style="display:flex; flex-direction:column; gap:8px; margin-bottom:14px;">
            ${funnel.map(f => `
              <div>
                <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:2px;">
                  <strong>${esc(f.lbl)}</strong>
                  <span class="mono">${f.val.toLocaleString(isEn ? 'en-US' : 'pt-BR')} AIHs</span>
                </div>
                <div class="bar-bg"><div class="hbar-fill ${f.cls}" style="width:${f.pct}%;"></div></div>
              </div>
            `).join('')}
          </div>
          <div class="btn-row" style="margin-bottom:8px; align-items:center;">
            <button type="button" id="wsGuidedStepBtn" class="btn-primary">${isEn ? 'Step Walkthrough' : 'Avançar Passo'}</button>
            <button type="button" id="wsGuidedResetBtn">${isEn ? 'Reset' : 'Reiniciar'}</button>
            <span id="wsGuidedStepBadge" class="badge badge-cyan mono">${isEn ? 'Step' : 'Passo'} ${guidedHarnessStep}/6</span>
            <button type="button" data-ws-route="audit/harness-demo">${isEn ? 'Open Full Harness & Log Importer →' : 'Abrir Harness Completo & Logs →'}</button>
          </div>
          <div class="terminal-box">
            ${lines.map(l => `<div class="term-line ${l.cls}">${esc(l.txt)}</div>`).join('')}
          </div>
        </div>
      `;
      return;
    }

    // Dedicated evidence-rich pages (replacing old generic fallback card with stale 136/102 counts)
    const cfgP = global.PROJECT_PROFILE_CONFIG || {};
    const repoBase = 'https://github.com/GOMESAI/sihsus-pediatric-observatory/blob/main';
    const artCount = cfgP.manifestArtifactCount != null ? Number(cfgP.manifestArtifactCount) : 'N/A';
    const qaCount = cfgP.automatedTestCount != null ? Number(cfgP.automatedTestCount) : 'N/A';
    const whFb = m.warehouseSummary || {};

    if (key === 'data-validation') {
      mountEl.innerHTML = `
        <div class="pub-shell">
          <section class="pub-hero">
            <p class="pub-kicker">${isEn ? '03. Data Engineering · Automated Gates' : '03. Engenharia de Dados · Barreiras Ativas'}</p>
            <h2 class="pub-title">${isEn ? 'Deterministic data validation & 7 barriers' : 'Validação determinística e as 7 barreiras'}</h2>
            <p class="pub-lead">${isEn ? 'Every raw SIH/SUS file passes through schema, territory, pediatric age (0–17), date integrity, and reconciliation gates before entering analytical tables.' : 'Todo arquivo bruto do SIH/SUS atravessa barreiras de esquema, território, idade pediátrica (0–17), datas e reconciliação antes de entrar nas tabelas analíticas.'}</p>
          </section>
          <div class="grid-2">
            <article class="pub-card is-cyan">
              <div class="pub-sec-head"><span class="pub-num">01</span><div><h3 class="pub-sec-title">${isEn ? 'Core validation rules' : 'Regras principais de validação'}</h3><p class="pub-sec-sub">core/protocol_gate.py · src/validate_data.py</p></div></div>
              <ul class="pub-list">
                <li><strong>PEDIATRIC_ENVELOPE_0_17:</strong> ${isEn ? 'Zero adults (18+) accepted across Studies A, B, and C using COD_IDADE normalization.' : 'Zero adultos (18+) aceitos nos Estudos A, B e C via normalização COD_IDADE.'}</li>
                <li><strong>SQL_CARDINALITY_GATE:</strong> ${isEn ? 'Reconciles Python/Pandas row counts directly against SQLite Star Schema (SQL == Python).' : 'Reconcilia contagens Python/Pandas diretamente contra o Star Schema SQLite (SQL == Python).'}</li>
                <li><strong>Pandera 0.37.1:</strong> ${isEn ? 'Strict column presence, date ordering (DT_SAIDA ≥ DT_INTER), and non-blank DIAG_PRINC checks.' : 'Checagem estrita de colunas, datas (DT_SAIDA ≥ DT_INTER) e DIAG_PRINC preenchido.'}</li>
              </ul>
            </article>
            <article class="pub-card is-emerald">
              <div class="pub-sec-head"><span class="pub-num">02</span><div><h3 class="pub-sec-title">${isEn ? 'Verified outputs & links' : 'Evidências e links verificáveis'}</h3><p class="pub-sec-sub">${isEn ? 'Zero silent row deletions' : 'Nenhuma exclusão silenciosa'}</p></div></div>
              <ul class="pub-list" style="margin-bottom:14px;">
                <li>${isEn ? 'Rejected records are logged with explicit stage reason (`*_rejected.csv` locally, never published with child PII).' : 'Registros rejeitados recebem motivo explícito por etapa (`*_rejected.csv` local, jamais publicados com dados de menores).'}</li>
                <li>${isEn ? 'Plausibility anomalies (e.g., F012, <5y mood coding) remain flagged without altering source records.' : 'Anomalias de plausibilidade (ex.: F012, humor <5a) seguem sinalizadas sem adulterar os dados originais.'}</li>
              </ul>
              <div class="btn-row">
                <a class="btn-primary" style="text-decoration:none; padding:7px 12px; border-radius:8px;" href="${repoBase}/core/protocol_gate.py" target="_blank" rel="noopener noreferrer">core/protocol_gate.py ↗</a>
                <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBase}/src/validate_data.py" target="_blank" rel="noopener noreferrer">src/validate_data.py ↗</a>
              </div>
            </article>
          </div>
        </div>`;
      return;
    }

    if (key === 'qa-testing') {
      mountEl.innerHTML = `
        <div class="pub-shell">
          <section class="pub-hero">
            <p class="pub-kicker">${isEn ? '03. Data Engineering · Quality Assurance' : '03. Engenharia de Dados · Garantia de Qualidade'}</p>
            <h2 class="pub-title">${isEn ? 'Automated Pytest suite, CI & release gates' : 'Suíte Pytest, CI e portões de qualidade'}</h2>
            <p class="pub-lead">${isEn ? `Every pull request runs ${qaCount} automated Pytest checks, 7 deterministic release gates, and GitHub Default CodeQL analysis before reaching main.` : `Cada pull request executa ${qaCount} testes automatizados Pytest, 7 portões determinísticos de release e análise CodeQL nativa antes de entrar em main.`}</p>
            <div class="ws-kpi-grid" style="margin-top:14px; position:relative;">
              <div class="kpi-tile accent-emerald"><p class="kpi-lbl">Pytest QA</p><p class="kpi-num mono">${qaCount}</p><p class="muted">${isEn ? 'Passing checks' : 'Testes aprovados'}</p></div>
              <div class="kpi-tile accent-cyan"><p class="kpi-lbl">Release Gates</p><p class="kpi-num mono">7/7</p><p class="muted">verify_release_gates.py</p></div>
              <div class="kpi-tile accent-indigo"><p class="kpi-lbl">CodeQL</p><p class="kpi-num mono">Active</p><p class="muted">Python &amp; Actions</p></div>
              <div class="kpi-tile accent-violet"><p class="kpi-lbl">SQL == Python</p><p class="kpi-num mono">${whFb.sql_vs_python_reconciled ? 'PASS' : 'Check'}</p><p class="muted">10 queries · 7 views</p></div>
            </div>
          </section>
          <article class="pub-card is-emerald">
            <div class="pub-sec-head"><span class="pub-num">01</span><div><h3 class="pub-sec-title">${isEn ? 'Seven deterministic release gates' : 'Sete portões determinísticos no CI'}</h3><p class="pub-sec-sub">scripts/verify_release_gates.py</p></div></div>
            <ul class="pub-list" style="margin-bottom:14px;">
              <li><strong>SSOT, Lockfile &amp; Active UI Hygiene:</strong> ${isEn ? 'Blocks stale versions, outdated references, and internal meta-labels.' : 'Bloqueia versões antigas, referências obsoletas e rótulos internos.'}</li>
              <li><strong>LGPD/ECA Child Privacy &amp; Adversarial Audit:</strong> ${isEn ? 'Verifies zero raw 0–4 counts beside suppressed cells, complementary suppression, and zero child PII in public HTML/MD.' : 'Garante zero contagens 0–4 expostas junto a células suprimidas, supressão complementar e zero PII infantil no HTML/MD público.'}</li>
              <li><strong>Security Guard, Links &amp; SHA-256 Manifest:</strong> ${isEn ? `Validates relative Markdown links and checksums across ${artCount} tracked repository artifacts.` : `Valida links relativos Markdown e hashes SHA-256 nos ${artCount} artefatos rastreados.`}</li>
            </ul>
            <div class="btn-row">
              <a class="btn-primary" style="text-decoration:none; padding:7px 12px; border-radius:8px;" href="${repoBase}/scripts/verify_release_gates.py" target="_blank" rel="noopener noreferrer">verify_release_gates.py ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBase}/.github/workflows/ci.yml" target="_blank" rel="noopener noreferrer">.github/workflows/ci.yml ↗</a>
              <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBase}/tests/test_adversarial_privacy_audit.py" target="_blank" rel="noopener noreferrer">test_adversarial_privacy_audit.py ↗</a>
            </div>
          </article>
        </div>`;
      return;
    }

    if (key === 'data-integrity') {
      mountEl.innerHTML = `
        <div class="pub-shell">
          <section class="pub-hero">
            <p class="pub-kicker">${isEn ? '03. Data Engineering · Security & Provenance' : '03. Engenharia de Dados · Segurança e Proveniência'}</p>
            <h2 class="pub-title">${isEn ? 'SHA-256 integrity, privacy shield & risk register' : 'Integridade SHA-256, privacidade e riscos'}</h2>
            <p class="pub-lead">${isEn ? `Every tracked source file, doc, test, and dashboard asset (${artCount} artifacts) is cryptographically checksummed in PROJECT_INTEGRITY_MANIFEST.json.` : `Cada arquivo de código, documentação, teste e painel (${artCount} artefatos) possui checksum criptográfico SHA-256 em PROJECT_INTEGRITY_MANIFEST.json.`}</p>
          </section>
          <div class="grid-2">
            <article class="pub-card is-cyan">
              <div class="pub-sec-head"><span class="pub-num">01</span><div><h3 class="pub-sec-title">${isEn ? 'Supply chain & runtime lock' : 'Dependências e segurança'}</h3><p class="pub-sec-sub">requirements.lock · SECURITY.md</p></div></div>
              <ul class="pub-list">
                <li><strong>pyyaml==6.0.5:</strong> ${isEn ? 'Updated to address CVE-2026-142207 (base60 int parsing limit).' : 'Atualizado para corrigir CVE-2026-142207 (limite de parsing base60).'}</li>
                <li><strong>duckdb 1.5.6 pinned:</strong> ${isEn ? 'Kept on >=1.4.4,<2.0.0 until isolated major 2.x compatibility audit.' : 'Travado em >=1.4.4,<2.0.0 até validação isolada da série major 2.x.'}</li>
                <li><strong>Static CSP &amp; Zero Telemetry:</strong> ${isEn ? 'GitHub Pages runs strictly client-side with zero external CDN scripts.' : 'GitHub Pages opera 100% client-side, sem scripts de CDN externos.'}</li>
              </ul>
            </article>
            <article class="pub-card is-amber">
              <div class="pub-sec-head"><span class="pub-num">02</span><div><h3 class="pub-sec-title">${isEn ? 'Auditable governance files' : 'Arquivos de governança auditáveis'}</h3><p class="pub-sec-sub">${isEn ? 'Click to inspect directly on GitHub' : 'Inspecione diretamente no GitHub'}</p></div></div>
              <ul class="pub-list" style="margin-bottom:14px;">
                <li>${isEn ? 'Public artifacts strip N_AIH, NASC, CEP, CNES, and apply <5 + complementary suppression.' : 'Artefatos públicos removem N_AIH, NASC, CEP e CNES e aplicam supressão <5 + complementar.'}</li>
                <li>${isEn ? 'Residual risks (R7 fixed Censo 2022, R10 external 3-2-1 backup) are openly tracked.' : 'Riscos residuais (R7 Censo 2022 fixo, R10 backup externo 3-2-1) seguem registrados honestamente.'}</li>
              </ul>
              <div class="btn-row">
                <a class="btn-primary" style="text-decoration:none; padding:7px 12px; border-radius:8px;" href="${repoBase}/PROJECT_INTEGRITY_MANIFEST.json" target="_blank" rel="noopener noreferrer">Manifesto SHA-256 ↗</a>
                <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBase}/docs/RISK_REGISTER_AND_MITIGATIONS.md" target="_blank" rel="noopener noreferrer">Risk Register ↗</a>
                <a style="text-decoration:none; padding:7px 12px; border-radius:8px; border:1px solid var(--border-strong); color:var(--text);" href="${repoBase}/SECURITY.md" target="_blank" rel="noopener noreferrer">SECURITY.md ↗</a>
              </div>
            </article>
          </div>
        </div>`;
      return;
    }

    if (key === 'technical-docs-map') {
      const docsList = [
        ['docs/AUTHOR_DEVELOPMENT_DIARY.md', isEn ? `First-person chronological diary (${cfgP.diaryEntryCount != null ? Number(cfgP.diaryEntryCount) : 'N/A'} entries)` : `Diário cronológico em 1ª pessoa (${cfgP.diaryEntryCount != null ? Number(cfgP.diaryEntryCount) : 'N/A'} entradas)`],
        ['docs/SCIENTIFIC_REVALIDATION_P1.md', isEn ? 'IBGE 2022 rates, completeness & ethics' : 'Taxas IBGE 2022, completude e ética'],
        ['docs/CID10_SEMANTIC_AND_F01_REPORT.md', isEn ? '11-block ICD-10 semantics & F01 SIGTAP audit' : 'Matriz CID-10 em 11 blocos e auditoria F01'],
        ['docs/PRIVACY_POLICY_AND_NORMATIVE_MATRIX.md', isEn ? 'LGPD Art. 14, ECA Digital & ANPD mapping' : 'Mapeamento LGPD Art. 14, ECA Digital e ANPD'],
        ['docs/READMISSION_METHODOLOGICAL_BOUNDARY.md', isEn ? 'Why individual readmissions are blocked' : 'Por que reinternação individual está bloqueada'],
        ['docs/RISK_REGISTER_AND_MITIGATIONS.md', isEn ? 'Risk register R1–R10 & residual limits' : 'Registro de riscos R1–R10 e limites residuais'],
        ['docs/historical_2015_2025_report.md', isEn ? 'Full 132-month series (46,134 AIHs)' : 'Série completa de 132 meses (46.134 AIHs)'],
        ['bi/POWERBI_INTEGRATION_GUIDE.md', isEn ? 'Power BI .pbip & DAX setup guide' : 'Guia de integração Power BI .pbip e DAX']
      ];
      mountEl.innerHTML = `
        <div class="pub-shell">
          <section class="pub-hero">
            <p class="pub-kicker">${isEn ? '04. Project Documentation · Canonical Index' : '04. Documentação · Índice Canônico'}</p>
            <h2 class="pub-title">${isEn ? 'Technical documentation map' : 'Mapa de documentação técnica'}</h2>
            <p class="pub-lead">${isEn ? 'Direct links to every audited scientific, methodological, privacy, and engineering report preserved in the repository.' : 'Acesso direto a todos os relatórios científicos, metodológicos, de privacidade e de engenharia preservados no repositório.'}</p>
          </section>
          <article class="pub-card is-indigo">
            <div class="pub-sec-head"><span class="pub-num">01</span><div><h3 class="pub-sec-title">${isEn ? 'Canonical repository documents' : 'Documentos canônicos no GitHub'}</h3><p class="pub-sec-sub">${isEn ? 'All links checked automatically by verify_release_gates.py' : 'Links verificados automaticamente por verify_release_gates.py'}</p></div></div>
            <div class="exec-sixq-grid" style="grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));">
              ${docsList.map(([path, desc], idx) => `<a class="exec-sixq-card" href="${repoBase}/${path}" target="_blank" rel="noopener noreferrer" style="text-decoration:none; color:inherit;"><div class="ws-num-head"><span class="ws-num-badge">${String(idx + 1).padStart(2, '0')}</span><span class="exec-sixq-label mono" style="text-transform:none; font-size:11px;">${esc(path)} ↗</span></div><p class="exec-sixq-body">${esc(desc)}</p></a>`).join('')}
            </div>
          </article>
        </div>`;
      return;
    }

    // exported-reports (and any future unlisted route)
    mountEl.innerHTML = `
      <div class="pub-shell">
        <section class="pub-hero">
          <p class="pub-kicker">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].catEn : global.WS_ROUTE_INDEX[routeId].catPt)}</p>
          <h2 class="pub-title">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].en : global.WS_ROUTE_INDEX[routeId].pt)}</h2>
          <p class="pub-lead">${esc(isEn ? global.WS_ROUTE_INDEX[routeId].descEn : global.WS_ROUTE_INDEX[routeId].descPt)}</p>
          <div class="ws-kpi-grid" style="margin-top:14px; position:relative;">
            <div class="kpi-tile accent-cyan"><p class="kpi-lbl">SHA-256</p><p class="kpi-num mono">${artCount}</p><p class="muted">${isEn ? 'Tracked artifacts in manifest' : 'Artefatos no manifesto'}</p></div>
            <div class="kpi-tile accent-emerald"><p class="kpi-lbl">Pytest QA</p><p class="kpi-num mono">${qaCount}</p><p class="muted">${isEn ? 'Passing automated checks' : 'Checagens automatizadas'}</p></div>
            <div class="kpi-tile accent-indigo"><p class="kpi-lbl">SQL Star Schema</p><p class="kpi-num" style="font-size:16px;">${whFb.sql_vs_python_reconciled ? 'SQL == Python' : (isEn ? 'Implemented' : 'Implementado')}</p><p class="muted">SQLite + bi/ DAX &amp; Power Query M</p></div>
            <div class="kpi-tile accent-teal"><p class="kpi-lbl">Mode 3 · 2015–2025</p><p class="kpi-num" style="font-size:16px;">${m.covComplete ? (isEn ? '132/132 VALID' : '132/132 VÁLIDAS') : (m.mode3Locked ? (isEn ? 'LOCKED' : 'BLOQUEADO') : (isEn ? 'CLI GATED' : 'TRAVA CLI'))}</p><p class="muted">${isEn ? 'YAML + CLI confirmation gate' : 'Trava YAML + confirmação CLI'}</p></div>
          </div>
        </section>
        <article class="pub-card is-cyan">
          <div class="pub-sec-head"><span class="pub-num">01</span><div><h3 class="pub-sec-title">${isEn ? 'Backup & export flows' : 'Fluxos de exportação e backup'}</h3><p class="pub-sec-sub">${isEn ? 'Local browser workspace vs. versioned public artifacts' : 'Bancada local do navegador vs. artefatos públicos versionados'}</p></div></div>
          <ul class="pub-list" style="margin-bottom:14px;">
            <li>${isEn ? 'Use <strong>Tools → Export Local Backup JSON</strong> in the topbar to download your local checklists and diary notes, or <strong>Import JSON</strong> to restore them.' : 'Use <strong>Ferramentas → Exportar Backup Local JSON</strong> na barra superior para salvar seus checklists e anotações locais, ou <strong>Importar JSON</strong> para restaurá-los.'}</li>
            <li>${isEn ? 'Analytical Parquet/CSV exports for Power BI stay locally inside gitignored <code>data/warehouse/powerbi_export/</code>.' : 'Exportações analíticas Parquet/CSV para Power BI permanecem locais em <code>data/warehouse/powerbi_export/</code> (fora do Git).'}</li>
          </ul>
          <div class="btn-row">
            <button type="button" class="btn-primary" data-ws-route="audit/harness-demo">${isEn ? 'Harness Sandbox & Logs' : 'Harness & Logs'}</button>
            <button type="button" data-ws-route="research/charts">${isEn ? '2015–2025 Charts' : 'Gráficos 2015–2025'}</button>
            <button type="button" data-ws-route="research/icd10">${isEn ? 'ICD-10 Semantic Matrix' : 'Matriz Semântica CID-10'}</button>
            <button type="button" data-ws-route="docs/readme">${isEn ? 'Complete README' : 'README Completo'}</button>
            <button type="button" data-ws-route="cover">${isEn ? 'Back to Cover' : 'Voltar à Capa'}</button>
          </div>
        </article>
      </div>
    `;
  }

  function enhanceReadmeCollapsible(ctx) {
    const readmeBox = document.getElementById('readmeContainer');
    const article = readmeBox && readmeBox.querySelector('.readme-document');
    if (!article || article.dataset.wsCollapsible === '1') return;

    const { isEn } = ctx;
    const nodes = Array.from(article.children);
    const introNodes = [];
    const groups = [];
    let currentGroup = null;

    nodes.forEach(node => {
      if (node.tagName === 'H2') {
        currentGroup = { title: node.innerHTML, items: [] };
        groups.push(currentGroup);
      } else if (currentGroup) {
        currentGroup.items.push(node);
      } else {
        introNodes.push(node);
      }
    });

    if (groups.length < 2) return;
    article.dataset.wsCollapsible = '1';

    const toolbar = document.createElement('div');
    toolbar.className = 'readme-toolbar';
    toolbar.innerHTML = `
      <span class="muted"><strong>${groups.length}</strong> ${isEn ? 'collapsible technical chapters' : 'capítulos técnicos colapsáveis'}</span>
      <div class="btn-row">
        <button type="button" id="wsReadmeExpandAll">${isEn ? 'Expand All' : 'Expandir Tudo'}</button>
        <button type="button" id="wsReadmeCollapseAll">${isEn ? 'Collapse All' : 'Recolher Tudo'}</button>
      </div>
    `;

    article.innerHTML = '';
    introNodes.forEach(n => article.appendChild(n));
    article.appendChild(toolbar);

    groups.forEach((g, idx) => {
      const det = document.createElement('details');
      det.className = 'readme-section-details';
      if (idx < 3) det.open = true;
      const sum = document.createElement('summary');
      sum.innerHTML = g.title;
      det.appendChild(sum);
      const body = document.createElement('div');
      body.style.marginTop = '10px';
      g.items.forEach(el => body.appendChild(el));
      det.appendChild(body);
      article.appendChild(det);
    });

    const expBtn = document.getElementById('wsReadmeExpandAll');
    const colBtn = document.getElementById('wsReadmeCollapseAll');
    if (expBtn) expBtn.addEventListener('click', () => article.querySelectorAll('details.readme-section-details').forEach(d => { d.open = true; }));
    if (colBtn) colBtn.addEventListener('click', () => article.querySelectorAll('details.readme-section-details').forEach(d => { d.open = false; }));
  }

  function renderSearchModalHtml(ctx) {
    if (!searchOpen || !global.WS_SEARCH) return '';
    const { isEn, escapeHtml: esc } = ctx;
    const res = global.WS_SEARCH.searchProject(ctx, searchQuery);
    let flatIdx = -1;
    const activeDescId = searchFocusIdx >= 0 ? `wsSearchOpt-${searchFocusIdx}` : '';

    return `
      <div class="ws-search-backdrop" id="wsSearchBackdrop" role="dialog" aria-modal="true" aria-label="${isEn ? 'Global Project Search' : 'Busca Global do Projeto'}">
        <div class="ws-search-modal">
          <div class="ws-search-head">
            <span aria-hidden="true">🔍</span>
            <input id="wsSearchInput" type="text" role="combobox" aria-autocomplete="list" aria-expanded="true" aria-controls="wsSearchResultsList" aria-activedescendant="${esc(activeDescId)}" aria-label="${isEn ? 'Search query' : 'Termo de busca'}" value="${esc(searchQuery)}" placeholder="${isEn ? 'Search destinations, README, weeks, fields, CID-10, metrics...' : 'Buscar destinos, README, semanas, campos, CID-10, métricas...'}" autocomplete="off" />
            <button type="button" id="wsSearchCloseBtn" aria-label="${isEn ? 'Close search' : 'Fechar busca'}">Esc</button>
          </div>
          <p id="wsSearchStatus" class="muted" role="status" aria-live="polite" style="margin:0; padding:6px 14px 0; font-size:11.5px;">${isEn ? `${res.total} result(s)` : `${res.total} resultado(s)`}</p>
          <div class="ws-search-results" id="wsSearchResultsList" role="listbox" aria-label="${isEn ? 'Search results' : 'Resultados da busca'}">
            ${res.total === 0
              ? `<p class="muted" style="padding:18px; text-align:center;">${isEn ? `No matches found for "${esc(searchQuery)}". Try COD_IDADE, F329, Mode 3, Week 2, or SHA-256.` : `Nenhum resultado para "${esc(searchQuery)}". Tente COD_IDADE, F329, Modo 3, Semana 2 ou SHA-256.`}</p>`
              : res.groups.map(g => `
                <div>
                  <p class="q-eyebrow" style="margin:4px 0 6px;">${esc(g.catLabel)}</p>
                  <div style="display:flex; flex-direction:column; gap:6px;">
                    ${g.items.map(hit => {
                      flatIdx += 1;
                      const isFocused = flatIdx === searchFocusIdx;
                      return `
                        <button type="button" id="wsSearchOpt-${flatIdx}" role="option" aria-selected="${isFocused ? 'true' : 'false'}" class="ws-search-hit ${isFocused ? 'focused' : ''}" data-search-route="${esc(hit.routeId)}" data-search-idx="${flatIdx}">
                          <strong>${global.WS_SEARCH.highlightEscaped(hit.title, res.query, esc)}</strong>
                          <span class="muted" style="font-size:12px;">${global.WS_SEARCH.highlightEscaped(hit.excerpt, res.query, esc)}</span>
                        </button>
                      `;
                    }).join('')}
                  </div>
                </div>
              `).join('')}
          </div>
        </div>
      </div>
    `;
  }

  function renderWorkspaceShell() {
    const ctx = global.__getExperienceCtx ? global.__getExperienceCtx() : null;
    if (!ctx) return;
    const { isEn, escapeHtml: esc, state } = ctx;
    const nav = getNavState(state);
    if (nav.activeRoute !== 'not-found') {
      nav.activeRoute = global.WS_NAV_HELPERS.resolveRoute(nav.activeRoute, 'cover');
    }

    const appEl = document.getElementById('wsAppShell');
    if (appEl) appEl.classList.toggle('sidebar-collapsed', Boolean(nav.sidebarCollapsed));

    // 1. Topbar
    const topbarEl = document.getElementById('wsTopbar');
    if (topbarEl) {
      const cfg = global.PROJECT_PROFILE_CONFIG || {};
      const safeTs = state.lastSavedAt ? String(state.lastSavedAt).replace(/[^0-9:]/g, '').slice(0, 8) : '';
      topbarEl.innerHTML = `
        <div class="ws-topbar-inner">
          <div class="ws-brand-group">
            <button type="button" id="wsMobileMenuBtn" class="ws-mobile-menu-btn" aria-label="${isEn ? 'Open directory' : 'Abrir diretório'}">☰</button>
            <button type="button" id="wsSidebarToggleBtn" aria-label="${isEn ? 'Toggle sidebar' : 'Alternar barra lateral'}" title="${isEn ? 'Toggle sidebar' : 'Recolher/expandir menu'}">${nav.sidebarCollapsed ? '☰' : '◧'}</button>
            <button type="button" class="ws-brand-btn" data-ws-route="cover" title="${esc(isEn ? cfg.officialTitle : cfg.officialTitlePt)}">
              <span style="color:var(--viz-cyan);">◆</span> <span>${isEn ? 'SIH/SUS Pediatric Observatory' : 'Observatório SIH/SUS'}</span> <span class="badge badge-cyan mono" style="margin-left:4px; flex-shrink:0;">${esc(cfg.releaseVersion)}</span>
            </button>
          </div>
          <div class="ws-top-actions">
            <button type="button" id="wsSearchTriggerBtn" class="ws-search-trigger" aria-label="${isEn ? 'Search project (Ctrl+K)' : 'Buscar no projeto (Ctrl+K)'}">
              <span><span aria-hidden="true">🔍</span> <span class="ws-search-label">${isEn ? 'Search project...' : 'Buscar no projeto...'}</span></span>
              <span class="ws-kbd" aria-hidden="true">Ctrl K</span>
            </button>
            <div class="ws-lens-switch" role="group" aria-label="${isEn ? 'Reading lens' : 'Modo de leitura'}">
              <button type="button" id="wsLensExecBtn" class="${nav.lens === 'executive' ? 'active' : ''}">${isEn ? 'Executive' : 'Executivo'}</button>
              <button type="button" id="wsLensTechBtn" class="${nav.lens === 'technical' ? 'active' : ''}">${isEn ? 'Technical' : 'Técnico'}</button>
            </div>
            <div class="lang-switch" role="group" aria-label="${isEn ? 'Language' : 'Idioma'}">
              <button type="button" id="wsLangEnBtn" class="${state.lang === 'en' ? 'active' : ''}">EN</button>
              <button type="button" id="wsLangPtBtn" class="${state.lang === 'pt' ? 'active' : ''}">PT</button>
            </div>
            <button type="button" id="wsThemeBtn" aria-label="${isEn ? 'Switch theme' : 'Alternar tema'}" title="${isEn ? 'Switch light/dark theme' : 'Alternar tema claro/escuro'}">${state.theme === 'dark' ? '☀️' : '🌙'}</button>
            <span class="badge badge-success mono ws-save-pill" role="status" aria-label="${isEn ? (safeTs ? 'Saved locally at ' + safeTs : 'Saved locally in browser') : (safeTs ? 'Salvo localmente às ' + safeTs : 'Salvo localmente no navegador')}" title="${isEn ? (safeTs ? 'Saved locally in browser at ' + safeTs : 'Saved locally in browser') : (safeTs ? 'Salvo localmente no navegador às ' + safeTs : 'Salvo localmente no navegador')}">●<span class="ws-save-label">${safeTs ? ` ${isEn ? 'Saved' : 'Salvo'} ${safeTs}` : ''}</span></span>
            <div class="ws-tools-anchor">
              <button type="button" id="wsToolsBtn" aria-expanded="${toolsOpen ? 'true' : 'false'}" aria-label="${isEn ? 'Tools menu' : 'Menu de ferramentas'}">⚙<span class="ws-tools-label"> ${isEn ? 'Tools' : 'Ferramentas'} ▾</span></button>
              <div id="wsToolsMenu" class="ws-tools-menu ${toolsOpen ? '' : 'hidden'}">
                <button type="button" class="ws-tools-item" data-ws-proxy="wsLensExecBtn">📘 ${isEn ? 'Mode: Executive' : 'Modo: Executivo'}</button>
                <button type="button" class="ws-tools-item" data-ws-proxy="wsLensTechBtn">🛠 ${isEn ? 'Mode: Technical' : 'Modo: Técnico'}</button>
                <div class="ws-tools-sep"></div>
                <button type="button" class="ws-tools-item" data-ws-proxy="printPdfBtn">🖨️ ${isEn ? 'Print / Export PDF (active theme)' : 'Imprimir / Exportar PDF (tema atual)'}</button>
                <button type="button" class="ws-tools-item" data-ws-proxy="exportJsonBtn">⬇ ${isEn ? 'Export Public JSON Aggregates' : 'Exportar Agregados Públicos JSON'}</button>
                <button type="button" class="ws-tools-item" data-ws-proxy="exportBackupBtn">💾 ${isEn ? 'Export Local Backup JSON' : 'Exportar Backup Local JSON'}</button>
                <button type="button" class="ws-tools-item" data-ws-proxy="importJsonBtn">⬆ ${isEn ? 'Import Backup JSON' : 'Importar Backup JSON'}</button>
                <div class="ws-tools-sep"></div>
                <button type="button" class="ws-tools-item" style="color:var(--viz-rose);" data-ws-proxy="resetBtn">↺ ${isEn ? 'Restore Defaults (Click 2×)' : 'Restaurar Padrão (2× cliques)'}</button>
              </div>
            </div>
          </div>
        </div>
      `;
    }

    // 2. Desktop Sidebar & Mobile Drawer
    const treeHtml = renderTreeHtml(ctx, nav);
    const sidebarEl = document.getElementById('wsSidebar');
    if (sidebarEl) sidebarEl.innerHTML = treeHtml;

    const drawerWrap = document.getElementById('wsMobileDrawerWrap');
    if (drawerWrap) {
      drawerWrap.innerHTML = drawerOpen ? `
        <div class="ws-drawer-backdrop" id="wsDrawerBackdrop"></div>
        <aside class="ws-drawer" id="wsMobileDrawer" role="dialog" aria-modal="true" aria-label="${isEn ? 'Mobile navigation directory' : 'Diretório móvel'}">
          <div style="display:flex; justify-content:space-between; align-items:center; padding-bottom:8px; border-bottom:1px solid var(--border);">
            <strong style="color:var(--viz-cyan);">${isEn ? 'Project Directory' : 'Diretório do Projeto'}</strong>
            <button type="button" id="wsDrawerCloseBtn" aria-label="${isEn ? 'Close directory' : 'Fechar diretório'}">✕</button>
          </div>
          ${treeHtml}
        </aside>
      ` : '';
    }

    // 3. Breadcrumbs & Page Header & Main Workspace Switching
    const crumbs = global.WS_NAV_HELPERS.getBreadcrumbs(nav.activeRoute, isEn);
    const bcEl = document.getElementById('wsBreadcrumbs');
    if (bcEl) {
      bcEl.classList.toggle('hidden', nav.activeRoute === 'cover');
      bcEl.innerHTML = crumbs.map((c, i) => `
        ${i > 0 ? '<span>/</span>' : ''}
        ${c.current
          ? `<span class="ws-crumb-current">${esc(c.label)}</span>`
          : `<button type="button" class="ws-crumb-btn" data-ws-route="${esc(c.routeId)}">${esc(c.label)}</button>`}
      `).join('');
    }

    const routeMeta = global.WS_ROUTE_INDEX[nav.activeRoute];
    const headerEl = document.getElementById('wsPageHeader');
    if (headerEl) {
      if (!routeMeta) {
        headerEl.classList.add('hidden');
        headerEl.innerHTML = '';
      } else {
        headerEl.classList.remove('hidden');
        const nicheTone = nav.activeRoute.includes('mental-health')
          ? ' is-niche-a'
          : nav.activeRoute.includes('scorpionism')
            ? ' is-niche-b'
            : nav.activeRoute.includes('covid19')
              ? ' is-niche-c'
              : nav.activeRoute.startsWith('engineering/')
                ? ' is-tech-tone'
                : nav.activeRoute.startsWith('docs/')
                  ? ' is-emerald-tone'
                  : '';
        headerEl.className = `ws-page-header ws-neon-panel${nicheTone}`;
        headerEl.style.setProperty('--neon-delay', '-0.8s');
        headerEl.innerHTML = `
          <div class="ws-page-header-block">
            <p class="q-eyebrow">${esc(isEn ? routeMeta.catEn : routeMeta.catPt)}</p>
            <h1>${esc(isEn ? routeMeta.en : routeMeta.pt)}</h1>
            <div class="ws-header-controls">
              <button type="button" id="wsBackArrowBtn" class="ws-back-arrow-btn" aria-label="${isEn ? 'Back to previous page' : 'Voltar à página anterior'}" title="${isEn ? 'Back to previous page' : 'Voltar à página anterior'}">←</button>
              <span class="badge ${routeMeta.lens === 'executive' ? 'badge-cyan' : routeMeta.lens === 'technical' ? 'badge-indigo' : 'badge-teal'} mono">${esc(routeMeta.lens === 'executive' ? (isEn ? 'EXECUTIVE' : 'EXECUTIVO') : routeMeta.lens === 'technical' ? (isEn ? 'TECHNICAL' : 'TÉCNICO') : (isEn ? 'EXEC · TECH' : 'EXEC · TÉC'))}</span>
              <span class="badge badge-muted mono">${isEn ? 'IN DEVELOPMENT' : 'em desenvolvimento'}</span>
            </div>
            <p class="ws-page-header-desc">${esc(isEn ? routeMeta.descEn : routeMeta.descPt)}</p>
          </div>
          <aside class="ws-page-header-aside" aria-label="${isEn ? 'Scope guardrail' : 'Parâmetro de escopo'}">
            <span class="ws-pha-k">${isEn ? 'Strict scope' : 'Escopo estrito'}</span>
            <strong class="mono">${isEn ? '0–17y · AIH ≠ patient' : '0–17a · AIH ≠ paciente'}</strong>
            <span class="ws-pha-s mono">DATASUS 2015–2025 · &lt;5</span>
          </aside>
        `;
      }
    }

    // 4. Mount either Custom Focused Slice OR Preserved Legacy Technical Tab
    const customStage = document.getElementById('wsCustomStage');
    const legacyPanelsWrap = document.getElementById('wsLegacyPanels');
    const useTab = routeMeta && routeMeta.renderer && routeMeta.renderer.type === 'tab';

    if (useTab) {
      if (customStage) {
        customStage.classList.add('hidden');
        customStage.innerHTML = '';
      }
      if (legacyPanelsWrap) legacyPanelsWrap.classList.remove('hidden');
      const targetTab = routeMeta.renderer.tab;
      document.querySelectorAll('.tab-panel').forEach(p => {
        p.classList.toggle('hidden', p.id !== 'tab-' + targetTab);
      });
      if (targetTab === 'guide') enhanceReadmeCollapsible(ctx);
    } else {
      if (legacyPanelsWrap) {
        legacyPanelsWrap.classList.remove('hidden');
        document.querySelectorAll('.tab-panel').forEach(p => p.classList.add('hidden'));
      }
      if (customStage) {
        customStage.classList.remove('hidden');
        renderCustomDestination(ctx, nav.activeRoute, customStage);
      }
    }

    // 5. Search Modal
    const searchWrap = document.getElementById('wsSearchModalWrap');
    if (searchWrap) searchWrap.innerHTML = renderSearchModalHtml(ctx);

    if (global.WS_TRIAD_SEAL && typeof global.WS_TRIAD_SEAL.mount === 'function') {
      global.WS_TRIAD_SEAL.mount(ctx, nav.activeRoute);
    }

    bindWorkspaceEvents(ctx);
    if (global.WS_SCROLL_MANAGER) {
      global.WS_SCROLL_MANAGER.enhanceHorizontalScroll(document.getElementById('wsMain'));
    }
  }

  function bindWorkspaceEvents(ctx) {
    const { state } = ctx;
    const nav = getNavState(state);

    /* Cover A/B/C niche chips: scroll smoothly to #unifiedNicheSection and focus the target niche CTA/row link */
    document.querySelectorAll('[data-chip-focus]').forEach(chip => {
      chip.addEventListener('click', e => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button === 1) return;
        const key = chip.dataset.chipFocus;
        const section = document.getElementById('unifiedNicheSection');
        if (!section) return;
        e.preventDefault();
        const target = section.querySelector(`[data-uc-card="${key}"] .uc-cta`) ||
          section.querySelector(`tr.is-${key.toLowerCase()} .uc-row-link`) ||
          section;
        const reduced = global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches;
        target.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'center' });
        try { target.focus({ preventScroll: true }); } catch (_) {}
      });
    });

    /* Pause SVG icon rotations off-screen & when tab is hidden (GPU/battery-friendly mobile parity) */
    if (!global.__WS_VIS_BOUND__) {
      global.__WS_VIS_BOUND__ = true;
      document.documentElement.dataset.tabHidden = document.hidden ? 'true' : 'false';
      document.addEventListener('visibilitychange', () => {
        document.documentElement.dataset.tabHidden = document.hidden ? 'true' : 'false';
      });
    }
    if (typeof global.IntersectionObserver === 'function') {
      if (global.__WS_ICO_IO__) global.__WS_ICO_IO__.disconnect();
      const io = new global.IntersectionObserver(entries => {
        entries.forEach(en => {
          const off = en.isIntersecting ? 'false' : 'true';
          en.target.dataset.perfOffscreen = off;
          if (en.target.tagName && en.target.tagName.toLowerCase() === 'svg') {
            en.target.dataset.icoOffscreen = off;
          }
        });
      }, { rootMargin: '60px 0px' });
      const icoHosts = new Set();
      document.querySelectorAll('.ico-slow-spin, .ico-scorpion-tail, .ico-synapse-flow, .ico-shield-glow, .ico-pulse-node, .ico-pulse-stroke, .ico-amber-sweep').forEach(el => {
        icoHosts.add(el.closest('svg') || el);
      });
      icoHosts.forEach(host => {
        host.dataset.icoOffscreen = 'false';
        host.dataset.perfOffscreen = 'false';
        io.observe(host);
      });
      document.querySelectorAll('.ws-neon-panel, .pub-hero, .pub-card, .ws-triad-seal-btn, .ws-triad-seal-img, .ws-triad-seal-svg, .ws-flow-arrow, .thoth-diary-bar').forEach(el => {
        if (icoHosts.has(el)) return;
        el.dataset.perfOffscreen = 'false';
        io.observe(el);
      });
      global.__WS_ICO_IO__ = io;
    }

    /* Unified Niche Component (Stage 1): 1 semantic <a> per niche, AT-safe selection/drag guards */
    document.querySelectorAll('[data-uc-nav]').forEach(link => {
      let hasPointerDown = false, downX = 0, downY = 0;
      const card = link.closest('.uc-card');
      link.addEventListener('pointerdown', e => {
        hasPointerDown = true; downX = e.clientX; downY = e.clientY;
        if (card) card.classList.add('is-pressed');
      });
      const clearPress = () => { if (card) card.classList.remove('is-pressed'); };
      link.addEventListener('pointerup', clearPress);
      link.addEventListener('pointercancel', () => { hasPointerDown = false; clearPress(); });
      link.addEventListener('pointerleave', clearPress);
      link.addEventListener('click', e => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button === 1) return;
        e.preventDefault();
        const isSynthetic = (e.detail === 0 || !hasPointerDown);
        const dist = isSynthetic ? 0 : Math.hypot(e.clientX - downX, e.clientY - downY);
        hasPointerDown = false;
        clearPress();
        if (!isSynthetic && dist > 6) {
          const selObj = global.getSelection ? global.getSelection() : null;
          const selTxt = selObj ? selObj.toString().trim() : '';
          if (selTxt.length > 0 && selObj.containsNode && selObj.containsNode(link, true)) return;
        }
        navigateTo(link.dataset.ucNav);
      });
    });

    document.querySelectorAll('[data-uc-hit="true"]').forEach(zone => {
      let hasPointerDown = false, downX = 0, downY = 0, downTime = 0;
      const card = zone.closest('.uc-card');
      zone.addEventListener('pointerdown', e => {
        if (e.target.closest('a, button')) return;
        hasPointerDown = true; downX = e.clientX; downY = e.clientY; downTime = Date.now();
        if (card) card.classList.add('is-pressed');
      });
      const release = () => { if (card) card.classList.remove('is-pressed'); };
      zone.addEventListener('pointerup', release);
      zone.addEventListener('pointercancel', () => { hasPointerDown = false; release(); });
      zone.addEventListener('pointerleave', release);
      zone.addEventListener('click', e => {
        if (e.target.closest('a, button, input, select, textarea')) return;
        const sel = global.getSelection ? global.getSelection().toString().trim() : '';
        const isSynthetic = (e.detail === 0 || !hasPointerDown);
        const dist = isSynthetic ? 0 : Math.hypot(e.clientX - downX, e.clientY - downY);
        const elapsed = isSynthetic ? 0 : (Date.now() - downTime);
        hasPointerDown = false;
        release();
        if (sel.length > 0) return;
        if (!isSynthetic && dist > 6) return;
        if (!isSynthetic && elapsed > 600) return;
        navigateTo(zone.dataset.ucRoute);
      });
    });

    if (!global.CSS || !global.CSS.supports || !global.CSS.supports('selector(:has(*))')) {
      document.querySelectorAll('.uc-cta').forEach(el => {
        const card = el.closest('.uc-card');
        el.addEventListener('focus', () => card && card.classList.add('is-focus-visible'));
        el.addEventListener('blur', () => card && card.classList.remove('is-focus-visible'));
      });
      document.querySelectorAll('.uc-row-link').forEach(el => {
        const tr = el.closest('tr');
        el.addEventListener('focus', () => tr && tr.classList.add('is-row-focus'));
        el.addEventListener('blur', () => tr && tr.classList.remove('is-row-focus'));
      });
    }

    document.querySelectorAll('[data-ws-route]').forEach(btn => {
      btn.addEventListener('click', () => navigateTo(btn.dataset.wsRoute));
      if (btn.getAttribute('role') === 'button') {
        btn.addEventListener('keydown', e => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            navigateTo(btn.dataset.wsRoute);
          }
        });
      }
    });

    document.querySelectorAll('[data-scroll-target]').forEach(btn => {
      btn.addEventListener('click', () => {
        const el = document.getElementById(btn.dataset.scrollTarget);
        if (!el) return;
        const reduced = global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches;
        el.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
        if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1');
        try { el.focus({ preventScroll: true }); } catch (_) {}
      });
    });

    document.querySelectorAll('[data-cover-lens]').forEach(btn => {
      btn.addEventListener('click', () => {
        nav.lens = btn.dataset.coverLens === 'technical' ? 'technical' : 'executive';
        ctx.saveState();
        renderWorkspaceShell();
      });
    });

    document.querySelectorAll('[data-niche-lens-toggle]').forEach(btn => {
      btn.addEventListener('click', () => {
        nav.lens = btn.dataset.nicheLensToggle === 'technical' ? 'technical' : 'executive';
        ctx.saveState();
        renderWorkspaceShell();
      });
    });

    document.querySelectorAll('[data-open-niche-sandbox]').forEach(btn => {
      btn.addEventListener('click', () => {
        const sid = btn.dataset.openNicheSandbox;
        if (typeof global.__openNicheSandbox === 'function') {
          global.__openNicheSandbox(sid);
        } else {
          navigateTo('audit/harness-demo');
        }
      });
    });

    if (global.THOTH_WAVE_UI && typeof global.THOTH_WAVE_UI.bindEvents === 'function') {
      global.THOTH_WAVE_UI.bindEvents(renderWorkspaceShell);
    }

    document.querySelectorAll('[data-bc-period]').forEach(btn => {
      btn.addEventListener('click', () => {
        const nextP = btn.dataset.bcPeriod === '2024' ? '2024' : '2015-2025';
        global.__bcPeriodFilter = nextP;
        try {
          const u = new URL(global.location.href);
          if (nextP === '2024') u.searchParams.set('period', '2024');
          else u.searchParams.delete('period');
          global.history.replaceState(null, '', u.toString());
        } catch (_) {}
        renderWorkspaceShell();
      });
    });

    document.querySelectorAll('[data-bc-reset]').forEach(btn => {
      btn.addEventListener('click', () => {
        global.__bcPeriodFilter = '2015-2025';
        try {
          const u = new URL(global.location.href);
          u.searchParams.delete('period');
          global.history.replaceState(null, '', u.toString());
        } catch (_) {}
        renderWorkspaceShell();
      });
    });

    document.querySelectorAll('[data-bc-export]').forEach(btn => {
      btn.addEventListener('click', () => {
        const sid = btn.dataset.bcExport;
        const payload = (global.BC_SERIES_2015_2025 || {})[sid];
        if (!payload) return;
        const lines = ['age_stratum,aih_display,pct_share,rate_per_100k'];
        (payload.ageStrata || []).forEach(r => {
          lines.push(`"${r.stratumEn}","${r.display}",${r.pct ?? ''},${r.rate100k ?? ''}`);
        });
        const blob = new Blob([lines.join('\n') + '\n'], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${sid}_2015_2025_public_safe.csv`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
      });
    });

    document.querySelectorAll('[data-ws-folder]').forEach(btn => {
      btn.addEventListener('click', () => {
        const fid = btn.dataset.wsFolder;
        const idx = nav.expandedFolders.indexOf(fid);
        if (idx >= 0) nav.expandedFolders.splice(idx, 1);
        else nav.expandedFolders.push(fid);
        ctx.saveState();
        renderWorkspaceShell();
      });
    });

    const backArrowBtn = document.getElementById('wsBackArrowBtn');
    if (backArrowBtn) {
      backArrowBtn.addEventListener('click', () => goBack());
    }

    const sbToggle = document.getElementById('wsSidebarToggleBtn');
    if (sbToggle) {
      sbToggle.addEventListener('click', () => {
        nav.sidebarCollapsed = !nav.sidebarCollapsed;
        ctx.saveState();
        renderWorkspaceShell();
      });
    }

    const mobBtn = document.getElementById('wsMobileMenuBtn');
    if (mobBtn) {
      mobBtn.addEventListener('click', () => {
        lastFocusedBeforeDrawer = 'wsMobileMenuBtn';
        drawerOpen = true;
        if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(true);
        renderWorkspaceShell();
        setTimeout(() => document.getElementById('wsDrawerCloseBtn')?.focus(), 20);
      });
    }

    const closeDrawer = () => {
      drawerOpen = false;
      if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(false);
      renderWorkspaceShell();
      if (lastFocusedBeforeDrawer) {
        setTimeout(() => document.getElementById(lastFocusedBeforeDrawer)?.focus(), 20);
      }
    };
    const drClose = document.getElementById('wsDrawerCloseBtn');
    const drBack = document.getElementById('wsDrawerBackdrop');
    if (drClose) drClose.addEventListener('click', closeDrawer);
    if (drBack) drBack.addEventListener('click', closeDrawer);

    const langEn = document.getElementById('wsLangEnBtn');
    const langPt = document.getElementById('wsLangPtBtn');
    if (langEn) langEn.addEventListener('click', () => { searchQuery = ''; searchFocusIdx = -1; document.getElementById('langEnBtn')?.click(); });
    if (langPt) langPt.addEventListener('click', () => { searchQuery = ''; searchFocusIdx = -1; document.getElementById('langPtBtn')?.click(); });

    const themeBtn = document.getElementById('wsThemeBtn');
    if (themeBtn) themeBtn.addEventListener('click', () => { document.getElementById('themeBtn')?.click(); });

    const lensExec = document.getElementById('wsLensExecBtn');
    const lensTech = document.getElementById('wsLensTechBtn');
    if (lensExec) lensExec.addEventListener('click', () => {
      nav.lens = 'executive';
      ctx.saveState();
      renderWorkspaceShell();
    });
    if (lensTech) lensTech.addEventListener('click', () => {
      nav.lens = 'technical';
      ctx.saveState();
      renderWorkspaceShell();
    });

    const toolsBtn = document.getElementById('wsToolsBtn');
    if (toolsBtn) {
      toolsBtn.addEventListener('click', e => {
        e.stopPropagation();
        toolsOpen = !toolsOpen;
        document.getElementById('wsToolsMenu')?.classList.toggle('hidden', !toolsOpen);
        toolsBtn.setAttribute('aria-expanded', toolsOpen ? 'true' : 'false');
      });
    }

    document.querySelectorAll('[data-ws-proxy]').forEach(btn => {
      btn.addEventListener('click', () => {
        const targetId = btn.dataset.wsProxy;
        const targetEl = document.getElementById(targetId);
        if (targetEl) targetEl.click();
        if (targetId === 'resetBtn') {
          btn.textContent = targetEl.textContent;
          return;
        }
        toolsOpen = false;
        document.getElementById('wsToolsMenu')?.classList.add('hidden');
      });
    });

    // Search trigger & modal controls
    const srBtn = document.getElementById('wsSearchTriggerBtn');
    if (srBtn) {
      srBtn.addEventListener('click', () => openSearchModal());
    }
    const srBack = document.getElementById('wsSearchBackdrop');
    if (srBack) {
      srBack.addEventListener('click', e => {
        if (e.target === srBack) closeSearchModal();
      });
    }
    const srClose = document.getElementById('wsSearchCloseBtn');
    if (srClose) srClose.addEventListener('click', closeSearchModal);

    const srInp = document.getElementById('wsSearchInput');
    if (srInp) {
      srInp.addEventListener('input', () => {
        const nextVal = srInp.value;
        if (global.__wsSearchDebounce) clearTimeout(global.__wsSearchDebounce);
        global.__wsSearchDebounce = setTimeout(() => {
          searchQuery = nextVal;
          searchFocusIdx = -1;
          renderWorkspaceShell();
          const fresh = document.getElementById('wsSearchInput');
          if (fresh) {
            fresh.focus();
            fresh.setSelectionRange(fresh.value.length, fresh.value.length);
          }
        }, 140);
      });
      srInp.addEventListener('keydown', e => {
        const hits = document.querySelectorAll('.ws-search-hit');
        if (e.key === 'ArrowDown') {
          e.preventDefault();
          searchFocusIdx = Math.min(hits.length - 1, searchFocusIdx + 1);
          hits.forEach((h, i) => {
            const sel = i === searchFocusIdx;
            h.classList.toggle('focused', sel);
            h.setAttribute('aria-selected', sel ? 'true' : 'false');
          });
          srInp.setAttribute('aria-activedescendant', searchFocusIdx >= 0 ? `wsSearchOpt-${searchFocusIdx}` : '');
        } else if (e.key === 'ArrowUp') {
          e.preventDefault();
          searchFocusIdx = Math.max(0, searchFocusIdx - 1);
          hits.forEach((h, i) => {
            const sel = i === searchFocusIdx;
            h.classList.toggle('focused', sel);
            h.setAttribute('aria-selected', sel ? 'true' : 'false');
          });
          srInp.setAttribute('aria-activedescendant', searchFocusIdx >= 0 ? `wsSearchOpt-${searchFocusIdx}` : '');
        } else if (e.key === 'Enter') {
          const picked = hits[Math.max(0, searchFocusIdx)];
          if (picked && picked.dataset.searchRoute) {
            e.preventDefault();
            navigateTo(picked.dataset.searchRoute);
          }
        } else if (e.key === 'Escape') {
          e.preventDefault();
          closeSearchModal();
        }
      });
    }

    document.querySelectorAll('[data-search-route]').forEach(btn => {
      btn.addEventListener('click', () => navigateTo(btn.dataset.searchRoute));
    });

    // Interactive chart metric / comparative mode / pipeline / walkthrough buttons inside customStage
    document.querySelectorAll('[data-ws-comp-mode]').forEach(btn => {
      btn.addEventListener('click', () => {
        comparativeMode = btn.dataset.wsCompMode === 'indexed' ? 'indexed' : 'absolute';
        renderWorkspaceShell();
      });
    });
    document.querySelectorAll('[data-ws-monthly]').forEach(btn => {
      btn.addEventListener('click', () => {
        customMonthlyMetric = btn.dataset.wsMonthly;
        renderWorkspaceShell();
      });
    });
    document.querySelectorAll('[data-ws-pipe]').forEach(btn => {
      btn.addEventListener('click', () => {
        activePipelineIdx = Number(btn.dataset.wsPipe) || 0;
        renderWorkspaceShell();
      });
    });
    const stBtn = document.getElementById('wsGuidedStepBtn');
    if (stBtn) stBtn.addEventListener('click', () => { guidedHarnessStep = guidedHarnessStep >= 6 ? 1 : guidedHarnessStep + 1; renderWorkspaceShell(); });
    const rsBtn = document.getElementById('wsGuidedResetBtn');
    if (rsBtn) rsBtn.addEventListener('click', () => { guidedHarnessStep = 1; renderWorkspaceShell(); });
  }

  function openSearchModal() {
    const active = document.activeElement;
    lastFocusedBeforeSearch = (active && active.id) ? active.id : 'wsSearchTriggerBtn';
    searchOpen = true;
    searchFocusIdx = -1;
    if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(true);
    renderWorkspaceShell();
    const inp = document.getElementById('wsSearchInput');
    if (inp) setTimeout(() => inp.focus(), 20);
  }

  function closeSearchModal() {
    searchOpen = false;
    if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(false);
    renderWorkspaceShell();
    const targetId = lastFocusedBeforeSearch || 'wsSearchTriggerBtn';
    setTimeout(() => document.getElementById(targetId)?.focus(), 20);
  }

  function trapFocusInDialog(e, rootEl) {
    if (!rootEl || e.key !== 'Tab') return;
    const focusables = Array.from(rootEl.querySelectorAll('button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'))
      .filter(el => el.offsetParent !== null);
    if (!focusables.length) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (e.shiftKey && (document.activeElement === first || !rootEl.contains(document.activeElement))) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && (document.activeElement === last || !rootEl.contains(document.activeElement))) {
      e.preventDefault();
      first.focus();
    }
  }

  document.addEventListener('click', e => {
    if (toolsOpen && !e.target.closest('.ws-tools-anchor')) {
      toolsOpen = false;
      document.getElementById('wsToolsMenu')?.classList.add('hidden');
    }
  });

  document.addEventListener('keydown', e => {
    const tag = (e.target && e.target.tagName) || '';
    const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(tag);
    if (e.key === 'Tab') {
      if (searchOpen) trapFocusInDialog(e, document.getElementById('wsSearchBackdrop'));
      else if (drawerOpen) trapFocusInDialog(e, document.getElementById('wsMobileDrawer'));
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (searchOpen) closeSearchModal();
      else openSearchModal();
    } else if (!typing && e.key === '/') {
      e.preventDefault();
      openSearchModal();
    } else if (e.key === 'Escape') {
      const sealModal = document.getElementById('wsTriadSealModal');
      if (sealModal && !sealModal.classList.contains('hidden')) {
        if (global.WS_TRIAD_SEAL && typeof global.WS_TRIAD_SEAL.closeModal === 'function') {
          global.WS_TRIAD_SEAL.closeModal();
        } else {
          sealModal.classList.add('hidden');
          document.getElementById('wsTriadSealEvidenceBtn')?.focus();
        }
      } else if (searchOpen) closeSearchModal();
      else if (drawerOpen) {
        drawerOpen = false;
        if (global.WS_SCROLL_MANAGER) global.WS_SCROLL_MANAGER.setDrawerScrollLock(false);
        renderWorkspaceShell();
        if (lastFocusedBeforeDrawer) {
          setTimeout(() => document.getElementById(lastFocusedBeforeDrawer)?.focus(), 20);
        }
      } else if (toolsOpen) {
        toolsOpen = false;
        document.getElementById('wsToolsMenu')?.classList.add('hidden');
      }
    }
  });

  global.addEventListener('hashchange', () => {
    const parsed = global.WS_NAV_HELPERS.parseRawHashRoute
      ? global.WS_NAV_HELPERS.parseRawHashRoute()
      : { raw: '', valid: true, route: global.WS_NAV_HELPERS.parseHashRoute() };
    if (parsed.route) {
      invalidHashAttempt = '';
      navigateTo(parsed.route, { skipHashUpdate: true });
    } else if (parsed.raw && !parsed.valid) {
      invalidHashAttempt = parsed.raw;
      navigateTo('not-found', { skipHashUpdate: true });
    } else {
      invalidHashAttempt = '';
      navigateTo('cover', { skipHashUpdate: true });
    }
  });

  global.addEventListener('popstate', () => {
    const parsed = global.WS_NAV_HELPERS.parseRawHashRoute
      ? global.WS_NAV_HELPERS.parseRawHashRoute()
      : { raw: '', valid: true, route: global.WS_NAV_HELPERS.parseHashRoute() };
    if (parsed.route) {
      invalidHashAttempt = '';
      navigateTo(parsed.route, { skipHashUpdate: true });
    } else if (parsed.raw && !parsed.valid) {
      invalidHashAttempt = parsed.raw;
      navigateTo('not-found', { skipHashUpdate: true });
    } else {
      invalidHashAttempt = '';
      navigateTo('cover', { skipHashUpdate: true });
    }
  });

  function initWorkspaceFromUrlOrState() {
    const ctx = global.__getExperienceCtx ? global.__getExperienceCtx() : null;
    if (!ctx) return;
    const nav = getNavState(ctx.state);
    const parsed = global.WS_NAV_HELPERS.parseRawHashRoute
      ? global.WS_NAV_HELPERS.parseRawHashRoute()
      : { raw: '', valid: true, route: global.WS_NAV_HELPERS.parseHashRoute() };
    // Root URL without explicit #hash always opens official Cover; invalid #hash shows explicit Not-Found (R10)
    if (parsed.raw && !parsed.valid) {
      invalidHashAttempt = parsed.raw;
      navigateTo('not-found', { skipHashUpdate: true });
      return;
    }
    invalidHashAttempt = '';
    const startRoute = parsed.route || 'cover';
    navigateTo(startRoute, { skipHashUpdate: !parsed.route });
  }

  global.WS_NAV = {
    navigateTo,
    openSearchModal,
    closeSearchModal
  };
  global.__clearWorkspaceSearch = function () { searchQuery = ''; searchFocusIdx = -1; };
  global.__renderWorkspaceShell = renderWorkspaceShell;
  global.__initWorkspace = initWorkspaceFromUrlOrState;
  global.__goTab = function (tabId) {
    const targetRoute = global.WS_NAV_HELPERS.mapLegacyTabToRoute(tabId);
    navigateTo(targetRoute);
  };
})(window);
