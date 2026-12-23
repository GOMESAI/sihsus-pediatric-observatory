/* ==========================================================================
   Thoth Temporal Wave System & Complete Epidemiological Filter Explorer
   - Supports Month (132 competencies) | Year (2015-2025) | Full Period (2015-2025)
   - Pre-declared privacy aggregation (month -> quarter -> semester -> year -> full)
   - Play/Pause wave with prefers-reduced-motion respect + 2-period comparison
   - Complete filter cuts: age, sex, RACA_COR, VAL_TOT (SUS cost), flow, ICU, death, LOS
   - Green (#22c55e) & Yellow (#facc15) dark theme + neutral white (#f8fafc)
   ========================================================================== */
(function (global) {
  'use strict';

  const STRATA = ['< 1 year', '1 to 4 years', '5 to 9 years', '10 to 14 years', '15 to 17 years'];
  const STRATA_PT = {
    '< 1 year': 'Menores de 1 ano',
    '1 to 4 years': '1 a 4 anos',
    '5 to 9 years': '5 a 9 anos',
    '10 to 14 years': '10 a 14 anos',
    '15 to 17 years': '15 a 17 anos',
  };
  const RACA_PT = {
    'Brown (Parda)': 'Parda',
    White: 'Branca',
    Black: 'Preta',
    Yellow: 'Amarela',
    Indigenous: 'Indígena',
    'Missing/Unknown': 'Ignorada/Sem registro',
  };

  let playTimer = null;

  function getState() {
    if (!global.__thothWaveState) {
      const sp = new URLSearchParams(global.location.search);
      const sc = sp.get('scale');
      const yr = sp.get('year');
      const ag = sp.get('age');
      const normAge = ag && (STRATA.includes(ag) || ag === 'ALL') ? ag : 'ALL';
      let normScale = (sc === 'month' || sc === 'year' || sc === 'full') ? sc : 'year';
      if (normAge !== 'ALL' && normScale === 'month') normScale = 'year';
      global.__thothWaveState = {
        scale: normScale,
        year: yr && (/^(201[5-9]|202[0-5])$/.test(yr) || yr === 'ALL') ? yr : 'ALL',
        age: normAge,
        cmpA: sp.get('cmpA') || '2020',
        cmpB: sp.get('cmpB') || '2025',
        playing: false,
        playIdx: 0,
        speedMs: 650,
      };
    }
    return global.__thothWaveState;
  }

  function syncUrl(st) {
    try {
      const u = new URL(global.location.href);
      if (st.scale !== 'year') u.searchParams.set('scale', st.scale);
      else u.searchParams.delete('scale');
      if (st.year !== 'ALL') u.searchParams.set('year', st.year);
      else u.searchParams.delete('year');
      if (st.age !== 'ALL') u.searchParams.set('age', st.age);
      else u.searchParams.delete('age');
      global.history.replaceState(null, '', u.toString());
    } catch (_) {}
  }

  function fmtD(v, isEn) {
    if (v === null || v === undefined) return '—';
    return isEn ? String(v) : String(v).replace('.', ',');
  }

  function fmtS(d, isEn) {
    if (isEn && d === 'supr.') return 'suppr.';
    return String(d);
  }

  function fmtBrl(v, isEn) {
    if (v === null || v === undefined) return '—';
    return 'R$ ' + Number(v).toLocaleString(isEn ? 'en-US' : 'pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function buildPoints(niche, st, isEn) {
    const years = Object.keys(niche.by_year).sort();
    if (st.scale === 'month') {
      if (niche.aggregated_for_privacy && niche.privacy_aggregation_level === 'year') {
        return years
          .filter(y => st.year === 'ALL' || y === st.year)
          .map(y => {
            const ys = niche.by_year[y];
            return {
              label: y,
              count: ys.total.count,
              display: fmtS(ys.total.display, isEn),
              suppressed: Boolean(ys.total.suppressed),
              prePandemic: Boolean(ys.structural_zero_pre_pandemic),
            };
          });
      }
      const useQuarter = niche.aggregated_for_privacy && niche.privacy_aggregation_level === 'quarter';
      const src = useQuarter ? niche.quarterly : niche.monthly;
      return src
        .filter(item => st.year === 'ALL' || (item.competency || item.quarter || '').startsWith(st.year))
        .map(item => ({
          label: item.competency || item.quarter,
          count: item.count,
          display: fmtS(item.display, isEn),
          suppressed: Boolean(item.suppressed),
          prePandemic: Boolean(item.pre_pandemic),
        }));
    }
    if (st.scale === 'full') {
      const fp = niche.full_period;
      return [{
        label: '2015–2025',
        count: fp.total.count,
        display: fmtS(fp.total.display, isEn),
        suppressed: Boolean(fp.total.suppressed),
        prePandemic: false,
      }];
    }
    // Year scale (if age !== 'ALL', pull from year_x_age 2D matrix!)
    return years.map(y => {
      if (st.age !== 'ALL') {
        const cell = (niche.year_x_age.cells[y] || {})[st.age] || { count: 0, display: '0', suppressed: false };
        return {
          label: y,
          count: cell.count,
          display: fmtS(cell.display, isEn),
          suppressed: Boolean(cell.suppressed),
          prePandemic: cell.status === 'structural_zero_pre_pandemic',
        };
      }
      const ys = niche.by_year[y];
      return {
        label: y,
        count: ys.total.count,
        display: fmtS(ys.total.display, isEn),
        suppressed: Boolean(ys.total.suppressed),
        prePandemic: Boolean(ys.structural_zero_pre_pandemic),
      };
    });
  }

  function renderWaveSvg(points, activeIdx, isEn, esc) {
    const W = 720;
    const H = 170;
    const padL = 36;
    const padR = 16;
    const padT = 18;
    const padB = 28;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const maxV = Math.max(1, ...points.map(p => (p.count !== null ? Number(p.count) : 0)));
    const stepX = points.length > 1 ? plotW / (points.length - 1) : 0;

    const coords = points.map((p, i) => {
      const x = points.length > 1 ? padL + i * stepX : padL + plotW / 2;
      const val = p.count !== null ? Number(p.count) : 0;
      const y = padT + plotH - (val / maxV) * plotH;
      return { x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10, p, i };
    });

    const linePath = coords.map((c, idx) => `${idx === 0 ? 'M' : 'L'}${c.x},${c.y}`).join(' ');
    const areaPath = coords.length > 1
      ? `${linePath} L${coords[coords.length - 1].x},${padT + plotH} L${coords[0].x},${padT + plotH} Z`
      : '';

    const labelStep = points.length > 24 ? Math.ceil(points.length / 11) : 1;

    return `
      <svg class="ws-wave-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${isEn ? 'Temporal hospitalization wave chart' : 'Gráfico de onda temporal de internações'}">
        <line x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="var(--border-strong, #3b5384)" stroke-width="1" />
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="var(--border-strong, #3b5384)" stroke-width="1" />
        ${areaPath ? `<path d="${areaPath}" fill="var(--thoth-green-soft, rgba(34,197,94,0.16))" />` : ''}
        ${coords.length > 1 ? `<path d="${linePath}" fill="none" stroke="var(--thoth-green, #22c55e)" stroke-width="2.4" stroke-linejoin="round" />` : ''}
        ${coords.map(c => {
          const isSel = c.i === activeIdx;
          const fill = c.p.suppressed ? 'var(--thoth-yellow, #facc15)' : (isSel ? 'var(--thoth-yellow, #facc15)' : 'var(--thoth-green, #22c55e)');
          const r = isSel ? 5.5 : (points.length > 30 ? 2.6 : 4);
          return `
            <g class="ws-wave-point" tabindex="0" role="button" data-wave-point="${c.i}" aria-label="${esc(c.p.label)}: ${esc(c.p.display)} AIHs">
              <circle cx="${c.x}" cy="${c.y}" r="${r}" fill="${fill}" stroke="#060b17" stroke-width="1.2" />
              ${(c.i % labelStep === 0 || isSel) ? `<text x="${c.x}" y="${H - 8}" text-anchor="middle" font-size="9.5" fill="var(--text, #f8fafc)">${esc(c.p.label)}</text>` : ''}
            </g>
          `;
        }).join('')}
      </svg>
    `;
  }

  function renderPanel(ctx, studyId) {
    const { isEn, escapeHtml: esc } = ctx;
    const waves = global.THOTH_WAVES_2015_2025;
    if (!waves || !waves.niches || !waves.niches[studyId]) return '';
    const niche = waves.niches[studyId];
    const st = getState();
    const rateUnit = isEn ? '/100k' : '/100 mil';
    const ciLbl = isEn ? '95% CI' : 'IC 95%';
    const reducedMotion = global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches;

    const points = buildPoints(niche, st, isEn);
    const activeIdx = Math.min(Math.max(0, st.playIdx), Math.max(0, points.length - 1));
    const activePt = points[activeIdx] || { label: '—', display: '0', suppressed: false };

    const slice = st.year === 'ALL' ? niche.full_period : (niche.by_year[st.year] || niche.full_period);
    const cmpA = niche.by_year[st.cmpA];
    const cmpB = niche.by_year[st.cmpB];
    let cmpText = isEn ? 'Select two years to compare.' : 'Selecione dois anos para comparar.';
    if (cmpA && cmpB) {
      const ca = cmpA.total.count;
      const cb = cmpB.total.count;
      if (ca !== null && cb !== null) {
        const diff = cb - ca;
        const pct = ca > 0 ? ((diff / ca) * 100).toFixed(1) : 'N/A';
        cmpText = `${st.cmpA} (${cmpA.total.display}) → ${st.cmpB} (${cmpB.total.display}): ${diff >= 0 ? '+' : ''}${diff} AIHs (${pct === 'N/A' ? 'N/A' : (diff >= 0 ? '+' : '') + fmtD(pct, isEn) + '%'})`;
      } else {
        cmpText = `${st.cmpA} (${fmtS(cmpA.total.display, isEn)}) → ${st.cmpB} (${fmtS(cmpB.total.display, isEn)}): ${isEn ? 'Suppressed (<5) comparison protected' : 'Comparação protegida por supressão (<5)'}`;
      }
    }

    const qList = (waves.questions || {})[studyId] || [];
    const yearsList = Object.keys(niche.by_year).sort();

    return `
      <section class="q-card" id="thothWaveExplorer" data-study-id="${esc(studyId)}">
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px; margin-bottom:10px;">
          <div>
            <p class="q-eyebrow" style="margin:0; color:var(--thoth-yellow, #facc15);">${isEn ? 'Temporal Wave System · Month / Year / 2015–2025' : 'Sistema de Ondas Temporais · Mês / Ano / 2015–2025'}</p>
            <h3 style="margin:3px 0 0;">${isEn ? 'Complete Epidemiological Analysis by Filter' : 'Análise Epidemiológica Completa por Filtro'}</h3>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:6px;">
            <button type="button" class="filter-btn" data-wave-reset="1">${isEn ? 'Reset Filters' : 'Resetar Filtros'}</button>
            <button type="button" class="filter-btn" data-wave-export="${esc(studyId)}">${isEn ? 'Download Safe CSV + Metadata' : 'Baixar CSV Seguro + Metadados'}</button>
          </div>
        </div>

        <div class="ws-wave-toolbar">
          <span class="muted" style="font-size:12px;">${isEn ? 'Scale:' : 'Escala:'}</span>
          <button type="button" class="filter-btn ${st.scale === 'month' ? 'active' : ''}" data-wave-scale="month">${isEn ? 'Month' : 'Mês'}</button>
          <button type="button" class="filter-btn ${st.scale === 'year' ? 'active' : ''}" data-wave-scale="year">${isEn ? 'Year' : 'Ano'}</button>
          <button type="button" class="filter-btn ${st.scale === 'full' ? 'active' : ''}" data-wave-scale="full">2015–2025</button>

          <label style="font-size:12px; display:inline-flex; align-items:center; gap:4px;">
            <span class="muted">${isEn ? 'Year:' : 'Ano:'}</span>
            <select id="thothWaveYearSel" style="padding:4px 8px; border-radius:6px; border:1px solid var(--border-strong); background:var(--surface); color:var(--text);">
              <option value="ALL" ${st.year === 'ALL' ? 'selected' : ''}>${isEn ? 'All (2015–2025)' : 'Todos (2015–2025)'}</option>
              ${yearsList.map(y => `<option value="${y}" ${st.year === y ? 'selected' : ''}>${y}</option>`).join('')}
            </select>
          </label>

          <label style="font-size:12px; display:inline-flex; align-items:center; gap:4px;">
            <span class="muted">${isEn ? 'Age:' : 'Faixa:'}</span>
            <select id="thothWaveAgeSel" style="padding:4px 8px; border-radius:6px; border:1px solid var(--border-strong); background:var(--surface); color:var(--text);">
              <option value="ALL" ${st.age === 'ALL' ? 'selected' : ''}>${isEn ? 'All 0–17y' : 'Todas 0–17a'}</option>
              ${STRATA.map(s => `<option value="${esc(s)}" ${st.age === s ? 'selected' : ''}>${esc(isEn ? s : STRATA_PT[s])}</option>`).join('')}
            </select>
          </label>

          <button type="button" class="filter-btn ${st.playing ? 'active' : ''}" id="thothWavePlayBtn" ${reducedMotion ? 'disabled title="Disabled by prefers-reduced-motion"' : ''}>
            ${st.playing ? (isEn ? '⏸ Pause Wave' : '⏸ Pausar Onda') : (isEn ? '▶ Play Wave' : '▶ Reproduzir Onda')}
          </button>
        </div>

        ${(st.scale === 'month' && niche.aggregated_for_privacy) ? `
          <div class="ws-thoth-guardrail" style="margin-bottom:10px;">
            ${isEn
              ? `<strong>Privacy Aggregation Active:</strong> Aggregated to protect small numbers (month → ${esc(niche.privacy_aggregation_level)}). Displaying ${niche.privacy_aggregation_level === 'year' ? 'annual' : 'quarterly'} series below.`
              : `<strong>Agregação de Privacidade Ativa:</strong> Agregado para proteger números pequenos (mês → ${esc(niche.privacy_aggregation_level)}). Exibindo série ${niche.privacy_aggregation_level === 'year' ? 'anual' : 'trimestral'} segura abaixo.`}
          </div>
        ` : ''}

        <div style="padding:10px 12px; border:1px solid var(--border); border-radius:10px; background:var(--surface-alt); margin-bottom:12px;">
          ${renderWaveSvg(points, activeIdx, isEn, esc)}
          <div id="thothWaveReadout" aria-live="polite" style="margin-top:8px; font-size:12.5px; display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px;">
            <span><strong style="color:var(--thoth-yellow, #facc15);">${esc(activePt.label)}</strong>: <strong class="mono">${esc(activePt.display)}</strong> AIHs ${activePt.prePandemic ? (isEn ? '(Pre-pandemic structural zero)' : '(Zero estrutural pré-pandemia)') : ''}</span>
            <span class="muted">${isEn ? 'Unit: AIH (not patient)' : 'Unidade: AIH (não paciente)'}</span>
          </div>
        </div>

        <div style="display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:12px; font-size:12px;">
          <span class="muted">${isEn ? 'Compare 2 years (same denominator):' : 'Comparar 2 anos (mesmo denominador):'}</span>
          <select id="thothCmpA" style="padding:3px 6px; border-radius:6px; border:1px solid var(--border); background:var(--surface); color:var(--text);">
            ${yearsList.map(y => `<option value="${y}" ${st.cmpA === y ? 'selected' : ''}>${y}</option>`).join('')}
          </select>
          <span>vs</span>
          <select id="thothCmpB" style="padding:3px 6px; border-radius:6px; border:1px solid var(--border); background:var(--surface); color:var(--text);">
            ${yearsList.map(y => `<option value="${y}" ${st.cmpB === y ? 'selected' : ''}>${y}</option>`).join('')}
          </select>
          <span class="mono" style="color:var(--thoth-green, #22c55e);"><strong>${esc(cmpText)}</strong></span>
        </div>

        <div class="ws-kpi-grid" style="margin-bottom:12px;">
          <div class="kpi-tile"><p class="kpi-lbl">${isEn ? `Numerator (${st.year})` : `Numerador (${st.year})`}</p><p class="kpi-num mono">${esc(fmtS(slice.total.display, isEn))}</p><p class="muted">${isEn ? `Universe: ${slice.universe_0_17.toLocaleString('en-US')} AIHs` : `Universo: ${slice.universe_0_17.toLocaleString('pt-BR')} AIHs`}</p></div>
          <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'Proportion · Rate' : 'Proporção · Taxa'}</p><p class="kpi-num mono">${slice.proportion_pct !== null ? fmtD(slice.proportion_pct, isEn) + '%' : '<5'} · ${fmtD(slice.rate_100k, isEn)}${rateUnit}</p><p class="muted">${slice.ci95_low !== null ? `${ciLbl} ${fmtD(slice.ci95_low, isEn)}–${fmtD(slice.ci95_high, isEn)}` : (isEn ? 'Suppressed (<5)' : 'Suprimido (<5)')}</p></div>
          <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'ICU · Death · Median LOS' : 'UTI · Óbito · Perm.'}</p><p class="kpi-num mono">${esc(fmtS(slice.icu.yes.display, isEn))} · ${esc(fmtS(slice.death.yes.display, isEn))} · ${fmtD(slice.los.median, isEn)}d</p><p class="muted">${isEn ? 'In-hospital AIH events' : 'Eventos intra-hospitalares AIH'}</p></div>
          <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'SUS Cost (VAL_TOT)' : 'Custo SUS (VAL_TOT)'}</p><p class="kpi-num mono">${esc(fmtBrl(slice.val_tot.total_brl, isEn))}</p><p class="muted">${isEn ? `Median ${fmtBrl(slice.val_tot.median_brl, isEn)} (${fmtD(slice.val_tot.completeness_pct, isEn)}% filled)` : `Mediana ${fmtBrl(slice.val_tot.median_brl, isEn)} (${fmtD(slice.val_tot.completeness_pct, isEn)}% preench.)`}</p></div>
        </div>

        <div class="grid-2" style="margin-bottom:12px;">
          <div class="subcard">
            <h4 style="margin:0 0 8px; font-size:13px;">${isEn ? `Sex & Residence→Occurrence Flow (${st.year})` : `Sexo & Fluxo Residência→Ocorrência (${st.year})`}</h4>
            <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
              <tbody>
                <tr><td style="padding:4px 6px;">${isEn ? 'Male / Female / Unknown' : 'Masculino / Feminino / Ignorado'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(slice.sex.male.display, isEn))} / ${esc(fmtS(slice.sex.female.display, isEn))} / ${esc(fmtS(slice.sex.unknown.display, isEn))}</td></tr>
                <tr><td style="padding:4px 6px;">${isEn ? 'Same Municipality' : 'Mesmo Município'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(slice.flow.same_mun.display, isEn))}</td></tr>
                <tr><td style="padding:4px 6px;">${isEn ? 'Different Municipality' : 'Outro Município'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(slice.flow.diff_mun.display, isEn))}</td></tr>
              </tbody>
            </table>
          </div>
          <div class="subcard">
            <h4 style="margin:0 0 8px; font-size:13px;">${isEn ? `Recorded Race/Color (${fmtD(slice.raca_completeness_pct, isEn)}% filled)` : `Raça/Cor Registrada (${fmtD(slice.raca_completeness_pct, isEn)}% preench.)`}</h4>
            <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
              <tbody>
                ${Object.entries(slice.raca_cor).map(([rk, rv]) => `
                  <tr><td style="padding:3px 6px;">${esc(isEn ? rk : (RACA_PT[rk] || rk))}</td><td class="mono" style="text-align:right; padding:3px 6px;">${esc(fmtS(rv.display, isEn))}</td></tr>
                `).join('')}
              </tbody>
            </table>
          </div>
        </div>

        <details class="subcard" style="margin-bottom:12px;">
          <summary style="cursor:pointer; font-weight:700; font-size:12.5px;">${isEn ? `Equivalent Accessible Wave Table (${points.length} periods)` : `Tabela Acessível Equivalente da Onda (${points.length} períodos)`}</summary>
          <div style="overflow-x:auto; margin-top:8px;">
            <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
              <thead><tr><th style="text-align:left; padding:4px 6px;">${isEn ? 'Period' : 'Período'}</th><th style="text-align:right; padding:4px 6px;">AIHs</th><th style="text-align:left; padding:4px 6px;">${isEn ? 'Status' : 'Estado'}</th></tr></thead>
              <tbody>
                ${points.map(p => `<tr><td class="mono" style="padding:4px 6px;">${esc(p.label)}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(p.display)}</td><td style="padding:4px 6px;">${p.suppressed ? (isEn ? 'Suppressed (<5/comp.)' : 'Suprimido (<5/comp.)') : (p.prePandemic ? (isEn ? 'Pre-pandemic (0)' : 'Pré-pandemia (0)') : (isEn ? 'Available' : 'Disponível'))}</td></tr>`).join('')}
              </tbody>
            </table>
          </div>
        </details>

        ${qList.length ? `
          <div class="subcard">
            <h4 style="margin:0 0 8px; font-size:13.5px;">${isEn ? 'Questions This Panel Answers — and Those It Does Not Answer' : 'Perguntas que Este Painel Responde — e as que Não Responde'}</h4>
            <div style="display:flex; flex-direction:column; gap:8px;">
              ${qList.map(q => {
                const tierCls = q.tier === 'answerable' ? 'badge-success' : (q.tier === 'partially_answerable' ? 'badge-warning' : 'badge-rose');
                const tierLbl = q.tier === 'answerable'
                  ? (isEn ? 'ANSWERABLE (SIH/SUS 0–17)' : 'RESPONDÍVEL (SIH/SUS 0–17)')
                  : (q.tier === 'partially_answerable'
                    ? (isEn ? 'PARTIAL (CAVEAT)' : 'PARCIAL (COM RESSALVA)')
                    : (isEn ? 'NOT ANSWERABLE HERE' : 'NÃO RESPONDÍVEL AQUI'));
                return `
                  <article style="padding:8px 10px; border:1px solid var(--border); border-radius:8px;">
                    <div style="display:flex; justify-content:space-between; gap:8px; align-items:center; margin-bottom:4px;">
                      <strong style="font-size:12.5px;">${esc(q.id)} · ${esc(isEn ? q.question_en : q.question_pt)}</strong>
                      <span class="badge ${tierCls}">${tierLbl}</span>
                    </div>
                    <p style="margin:0 0 4px; font-size:12px;">${esc(isEn ? q.finding_en : q.finding_pt)}</p>
                    <p class="muted" style="margin:0; font-size:11.5px;">
                      <strong>${isEn ? 'How to read:' : 'Como ler:'}</strong> ${esc(isEn ? q.how_to_read_en : q.how_to_read_pt)} ·
                      <strong>${isEn ? 'Does not prove:' : 'Não prova:'}</strong> ${esc(isEn ? q.what_not_proves_en : q.what_not_proves_pt)} ·
                      <span class="mono">${esc(isEn ? q.source_en : q.source_pt)}</span> (${isEn ? 'Triangulation:' : 'Triangulação:'} ${esc(q.triangulation)})
                    </p>
                  </article>
                `;
              }).join('')}
            </div>
          </div>
        ` : ''}
      </section>
    `;
  }

  function bindEvents(rerenderFn) {
    const root = document.getElementById('thothWaveExplorer');
    if (!root) return;
    const studyId = root.dataset.studyId;
    const st = getState();

    root.querySelectorAll('[data-wave-scale]').forEach(btn => {
      btn.addEventListener('click', () => {
        st.scale = btn.dataset.waveScale;
        st.playing = false;
        st.playIdx = 0;
        if (playTimer) { clearInterval(playTimer); playTimer = null; }
        syncUrl(st);
        rerenderFn();
      });
    });

    const yrSel = document.getElementById('thothWaveYearSel');
    if (yrSel) {
      yrSel.addEventListener('change', () => {
        st.year = yrSel.value;
        st.playIdx = 0;
        syncUrl(st);
        rerenderFn();
      });
    }

    const ageSel = document.getElementById('thothWaveAgeSel');
    if (ageSel) {
      ageSel.addEventListener('change', () => {
        st.age = ageSel.value;
        if (st.age !== 'ALL' && st.scale === 'month') st.scale = 'year';
        syncUrl(st);
        rerenderFn();
      });
    }

    const cmpA = document.getElementById('thothCmpA');
    const cmpB = document.getElementById('thothCmpB');
    if (cmpA) cmpA.addEventListener('change', () => { st.cmpA = cmpA.value; rerenderFn(); });
    if (cmpB) cmpB.addEventListener('change', () => { st.cmpB = cmpB.value; rerenderFn(); });

    const resetBtn = root.querySelector('[data-wave-reset]');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        st.scale = 'year';
        st.year = 'ALL';
        st.age = 'ALL';
        st.cmpA = '2020';
        st.cmpB = '2025';
        st.playing = false;
        st.playIdx = 0;
        if (playTimer) { clearInterval(playTimer); playTimer = null; }
        syncUrl(st);
        rerenderFn();
      });
    }

    const playBtn = document.getElementById('thothWavePlayBtn');
    if (playBtn) {
      playBtn.addEventListener('click', () => {
        st.playing = !st.playing;
        if (playTimer) { clearInterval(playTimer); playTimer = null; }
        if (st.playing) {
          const pts = buildPoints(global.THOTH_WAVES_2015_2025.niches[studyId], st, false);
          playTimer = setInterval(() => {
            if (!document.getElementById('thothWaveExplorer')) {
              clearInterval(playTimer); playTimer = null; st.playing = false; return;
            }
            st.playIdx = (st.playIdx + 1) % Math.max(1, pts.length);
            rerenderFn();
          }, st.speedMs);
        } else {
          rerenderFn();
        }
      });
    }

    root.querySelectorAll('[data-wave-point]').forEach(pt => {
      const selectPt = () => {
        st.playIdx = Number(pt.dataset.wavePoint || 0);
        st.playing = false;
        if (playTimer) { clearInterval(playTimer); playTimer = null; }
        rerenderFn();
      };
      pt.addEventListener('click', selectPt);
      pt.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectPt(); }
      });
    });

    const expBtn = root.querySelector('[data-wave-export]');
    if (expBtn) {
      expBtn.addEventListener('click', () => {
        const niche = global.THOTH_WAVES_2015_2025.niches[studyId];
        const pts = buildPoints(niche, st, true);
        const meta = [
          `# source=DATASUS/SIH-SUS; niche=${studyId}; scale=${st.scale}; year=${st.year}; age=${st.age}`,
          `# unit=AIH_not_patient; privacy=<5_and_2D_complementary_suppression; version=v5.7.0`,
          'period,aih_display,suppressed',
        ];
        pts.forEach(p => meta.push(`"${p.label}","${p.display}",${p.suppressed}`));
        const blob = new Blob([meta.join('\n') + '\n'], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${studyId}_${st.scale}_${st.year}_safe.csv`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
      });
    }
  }

  global.THOTH_WAVE_UI = {
    renderPanel,
    bindEvents,
  };
})(window);
