/* ==========================================================================
   Thoth Temporal Wave System & Complete Epidemiological Filter Explorer
   - Supports Month (132 competencies + month range) | Year (2015-2025) | Full Period (2015-2025)
   - Indicator selector: AIH volume, Rate/100k + 95% CI, Share %, Median LOS, SUS Cost (VAL_TOT)
   - Small multiples by canonical age band (<1, 1-4, 5-9, 10-14, 15-17)
   - Pre-declared privacy aggregation (month -> quarter -> semester -> year -> full)
   - Play/Pause wave with prefers-reduced-motion respect + 2-period comparison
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
    'Yellow (Amarela)': 'Amarela',
    Yellow: 'Amarela',
    Indigenous: 'Indígena',
    'Missing/Unknown': 'Ignorada/Sem registro',
  };
  const MONTHS = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12'];
  const INDICATORS = ['aih', 'rate', 'prop', 'los', 'val_tot'];

  let playTimer = null;

  function defaultState(studyId) {
    return {
      studyId: studyId || '',
      scale: 'year',
      year: 'ALL',
      age: 'ALL',
      monthFrom: '01',
      monthTo: '12',
      indicator: 'aih',
      cmpA: '2020',
      cmpB: '2025',
      playing: false,
      playIdx: 0,
      speedMs: 650,
    };
  }

  function getState(studyId) {
    if (!global.__thothWaveState) {
      const sp = new URLSearchParams(global.location.search);
      const sc = sp.get('scale');
      const yr = sp.get('year');
      const ag = sp.get('age');
      const mf = sp.get('mfrom');
      const mt = sp.get('mto');
      const ind = sp.get('ind');
      const normAge = ag && (STRATA.includes(ag) || ag === 'ALL') ? ag : 'ALL';
      const normInd = ind && INDICATORS.includes(ind) ? ind : 'aih';
      let normScale = (sc === 'month' || sc === 'year' || sc === 'full') ? sc : 'year';
      if ((normAge !== 'ALL' || normInd !== 'aih') && normScale === 'month') normScale = 'year';
      const normMf = mf && MONTHS.includes(mf) ? mf : '01';
      const normMt = mt && MONTHS.includes(mt) ? mt : '12';
      global.__thothWaveState = {
        ...defaultState(studyId),
        scale: normScale,
        year: yr && (/^(201[5-9]|202[0-5])$/.test(yr) || yr === 'ALL') ? yr : 'ALL',
        age: normAge,
        monthFrom: normMf <= normMt ? normMf : normMt,
        monthTo: normMt >= normMf ? normMt : normMf,
        indicator: normInd,
        cmpA: sp.get('cmpA') || '2020',
        cmpB: sp.get('cmpB') || '2025',
      };
    } else if (studyId && global.__thothWaveState.studyId && global.__thothWaveState.studyId !== studyId) {
      // P0-2: never silently persist filters across niches
      if (playTimer) { clearInterval(playTimer); playTimer = null; }
      global.__thothWaveState = defaultState(studyId);
      syncUrl(global.__thothWaveState);
    } else if (studyId && !global.__thothWaveState.studyId) {
      global.__thothWaveState.studyId = studyId;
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
      if (st.monthFrom !== '01') u.searchParams.set('mfrom', st.monthFrom);
      else u.searchParams.delete('mfrom');
      if (st.monthTo !== '12') u.searchParams.set('mto', st.monthTo);
      else u.searchParams.delete('mto');
      if (st.indicator !== 'aih') u.searchParams.set('ind', st.indicator);
      else u.searchParams.delete('ind');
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

  function quarterOverlaps(qStr, mFrom, mTo) {
    const q = Number((qStr || '').split('-Q')[1] || 0);
    if (!q) return true;
    const qStart = (q - 1) * 3 + 1;
    const qEnd = q * 3;
    return qEnd >= Number(mFrom) && qStart <= Number(mTo);
  }

  function numOrNull(v) {
    return typeof v === 'number' && Number.isFinite(v) ? v : null;
  }

  function pointFromSlice(label, ys, st, isEn) {
    if (st.indicator === 'rate') {
      const r = numOrNull(ys.rate_100k);
      return {
        label,
        count: r,
        display: r !== null ? `${fmtD(r, isEn)}${isEn ? '/100k' : '/100 mil'}` : fmtS(ys.total.display, isEn),
        ciLow: numOrNull(ys.ci95_low),
        ciHigh: numOrNull(ys.ci95_high),
        suppressed: Boolean(ys.total.suppressed),
        prePandemic: Boolean(ys.structural_zero_pre_pandemic),
      };
    }
    if (st.indicator === 'prop') {
      const p = numOrNull(ys.proportion_pct);
      return {
        label,
        count: p,
        display: p !== null ? `${fmtD(p, isEn)}%` : fmtS(ys.total.display, isEn),
        suppressed: Boolean(ys.total.suppressed),
        prePandemic: Boolean(ys.structural_zero_pre_pandemic),
      };
    }
    if (st.indicator === 'los') {
      const med = ys.los ? numOrNull(ys.los.median) : null;
      return {
        label,
        count: med,
        display: med !== null ? `${fmtD(med, isEn)}d` : '—',
        suppressed: Boolean(ys.total.suppressed),
        prePandemic: Boolean(ys.structural_zero_pre_pandemic),
      };
    }
    if (st.indicator === 'val_tot') {
      const brl = ys.val_tot ? numOrNull(ys.val_tot.total_brl) : null;
      return {
        label,
        count: brl,
        display: fmtBrl(brl, isEn),
        suppressed: Boolean(ys.total.suppressed),
        prePandemic: Boolean(ys.structural_zero_pre_pandemic),
      };
    }
    return {
      label,
      count: ys.total.count,
      display: `${fmtS(ys.total.display, isEn)} AIHs`,
      suppressed: Boolean(ys.total.suppressed),
      prePandemic: Boolean(ys.structural_zero_pre_pandemic),
    };
  }

  function buildPoints(niche, st, isEn) {
    const years = Object.keys(niche.by_year).sort();
    if (st.scale === 'month') {
      if (niche.aggregated_for_privacy && niche.privacy_aggregation_level === 'year') {
        return years
          .filter(y => st.year === 'ALL' || y === st.year)
          .map(y => pointFromSlice(y, niche.by_year[y], st, isEn));
      }
      const useQuarter = niche.aggregated_for_privacy && niche.privacy_aggregation_level === 'quarter';
      const src = useQuarter ? niche.quarterly : niche.monthly;
      return src
        .filter(item => {
          const code = item.competency || item.quarter || '';
          if (st.year !== 'ALL' && !code.startsWith(st.year)) return false;
          if (item.competency) {
            const mm = item.competency.slice(5, 7);
            return mm >= st.monthFrom && mm <= st.monthTo;
          }
          if (item.quarter) return quarterOverlaps(item.quarter, st.monthFrom, st.monthTo);
          return true;
        })
        .map(item => ({
          label: item.competency || item.quarter,
          count: item.count,
          display: `${fmtS(item.display, isEn)} AIHs`,
          suppressed: Boolean(item.suppressed),
          prePandemic: Boolean(item.pre_pandemic),
        }));
    }
    if (st.scale === 'full') {
      if (st.age !== 'ALL' && st.indicator === 'aih') {
        const fpCell = (niche.full_period.age_strata || {})[st.age] || { count: 0, display: '0', suppressed: false };
        return [{
          label: '2015–2025',
          count: fpCell.count,
          display: `${fmtS(fpCell.display, isEn)} AIHs`,
          suppressed: Boolean(fpCell.suppressed),
          prePandemic: false,
        }];
      }
      return [pointFromSlice('2015–2025', niche.full_period, st, isEn)];
    }
    const targetYears = st.year !== 'ALL' ? years.filter(y => y === st.year) : years;
    return targetYears.map(y => {
      if (st.age !== 'ALL' && st.indicator === 'aih') {
        const cell = (niche.year_x_age.cells[y] || {})[st.age] || { count: 0, display: '0', suppressed: false };
        return {
          label: y,
          count: cell.count,
          display: `${fmtS(cell.display, isEn)} AIHs`,
          suppressed: Boolean(cell.suppressed),
          prePandemic: cell.status === 'structural_zero_pre_pandemic',
        };
      }
      return pointFromSlice(y, niche.by_year[y], st, isEn);
    });
  }

  function renderWaveSvg(points, activeIdx, st, isEn, esc) {
    const W = 720;
    const H = 180;
    const padL = 38;
    const padR = 16;
    const padT = 22;
    const padB = 28;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const maxV = Math.max(
      1,
      ...points.map(p => (p.ciHigh !== null && p.ciHigh !== undefined ? Number(p.ciHigh) : (p.count !== null ? Number(p.count) : 0)))
    );
    const stepX = points.length > 1 ? plotW / (points.length - 1) : 0;

    const coords = points.map((p, i) => {
      const x = points.length > 1 ? padL + i * stepX : padL + plotW / 2;
      const val = p.count !== null ? Number(p.count) : 0;
      const y = padT + plotH - (val / maxV) * plotH;
      const yLow = p.ciLow !== null && p.ciLow !== undefined ? padT + plotH - (Number(p.ciLow) / maxV) * plotH : null;
      const yHigh = p.ciHigh !== null && p.ciHigh !== undefined ? padT + plotH - (Number(p.ciHigh) / maxV) * plotH : null;
      return { x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10, yLow, yHigh, p, i };
    });

    const linePath = coords.map((c, idx) => `${idx === 0 ? 'M' : 'L'}${c.x},${c.y}`).join(' ');
    const areaPath = coords.length > 1
      ? `${linePath} L${coords[coords.length - 1].x},${padT + plotH} L${coords[0].x},${padT + plotH} Z`
      : '';

    const ciCoords = coords.filter(c => c.yLow !== null && c.yHigh !== null);
    let ciBandPath = '';
    if (st.indicator === 'rate' && ciCoords.length > 1) {
      const upper = ciCoords.map((c, idx) => `${idx === 0 ? 'M' : 'L'}${c.x},${Math.round(c.yHigh * 10) / 10}`).join(' ');
      const lower = [...ciCoords].reverse().map(c => `L${c.x},${Math.round(c.yLow * 10) / 10}`).join(' ');
      ciBandPath = `${upper} ${lower} Z`;
    }

    const labelStep = points.length > 24 ? Math.ceil(points.length / 11) : 1;
    const markers = st.scale !== 'full'
      ? coords.filter(c => c.p.label === '2020' || c.p.label === '2020-03' || c.p.label === '2022' || c.p.label === '2022-01')
      : [];

    return `
      <svg class="ws-wave-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${isEn ? 'Temporal hospitalization wave chart' : 'Gráfico de onda temporal de internações'}">
        <line x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="var(--border-strong, #3b5384)" stroke-width="1" />
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="var(--border-strong, #3b5384)" stroke-width="1" />
        ${markers.map(m => `
          <g aria-hidden="true">
            <line x1="${m.x}" y1="${padT}" x2="${m.x}" y2="${padT + plotH}" stroke="var(--thoth-yellow, #facc15)" stroke-width="1" stroke-dasharray="3 3" opacity="0.55" />
            <text x="${m.x}" y="12" text-anchor="middle" font-size="8.5" fill="var(--thoth-yellow, #facc15)">${m.p.label.startsWith('2020') ? (isEn ? '2020 onset' : '2020 início') : (isEn ? '2022 phase' : '2022 fase')}</text>
          </g>
        `).join('')}
        ${ciBandPath ? `<path d="${ciBandPath}" fill="var(--thoth-yellow-soft, rgba(250,204,21,0.16))" />` : ''}
        ${areaPath ? `<path d="${areaPath}" fill="var(--thoth-green-soft, rgba(34,197,94,0.16))" />` : ''}
        ${coords.length > 1 ? `<path d="${linePath}" fill="none" stroke="var(--thoth-green, #22c55e)" stroke-width="2.4" stroke-linejoin="round" />` : ''}
        ${coords.map(c => {
          const isSel = c.i === activeIdx;
          const fill = c.p.suppressed ? 'var(--thoth-yellow, #facc15)' : (isSel ? 'var(--thoth-yellow, #facc15)' : 'var(--thoth-green, #22c55e)');
          const r = isSel ? 5.5 : (points.length > 30 ? 2.6 : 4);
          return `
            <g class="ws-wave-point" tabindex="0" role="button" data-wave-point="${c.i}" aria-label="${esc(c.p.label)}: ${esc(c.p.display)}">
              <circle cx="${c.x}" cy="${c.y}" r="${r}" fill="${fill}" stroke="#060b17" stroke-width="1.2" />
              ${(c.i % labelStep === 0 || isSel) ? `<text x="${c.x}" y="${H - 8}" text-anchor="middle" font-size="9.5" fill="var(--text, #f8fafc)">${esc(c.p.label)}</text>` : ''}
            </g>
          `;
        }).join('')}
      </svg>
    `;
  }

  function renderSmallMultiples(niche, st, isEn, esc) {
    const years = Object.keys(niche.by_year).sort();
    const W = 130;
    const H = 44;
    const padX = 6;
    const padY = 6;
    return `
      <div style="margin-bottom:12px;">
        <p class="muted" style="margin:0 0 6px; font-size:12px;">
          ${isEn ? 'Canonical Age Bands (Small Multiples · 2015–2025 · click to filter):' : 'Faixas Etárias Canônicas (Small Multiples · 2015–2025 · clique para filtrar):'}
        </p>
        <div class="ws-small-multiples">
          ${STRATA.map(stratum => {
            const vals = years.map(y => {
              const cell = (niche.year_x_age.cells[y] || {})[stratum] || { count: 0, display: '0', suppressed: false };
              return { y, count: cell.count, suppressed: Boolean(cell.suppressed) };
            });
            const maxV = Math.max(1, ...vals.map(v => (v.count !== null ? Number(v.count) : 0)));
            const stepX = vals.length > 1 ? (W - 2 * padX) / (vals.length - 1) : 0;
            const pts = vals.map((v, i) => {
              const x = Math.round((padX + i * stepX) * 10) / 10;
              const y = Math.round((padY + (H - 2 * padY) - ((v.count !== null ? Number(v.count) : 0) / maxV) * (H - 2 * padY)) * 10) / 10;
              return { x, y, suppressed: v.suppressed };
            });
            const path = pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x},${p.y}`).join(' ');
            const fpStratum = (niche.full_period.age_strata || {})[stratum] || { display: '—' };
            const isActive = st.age === stratum;
            const label = isEn ? stratum : (STRATA_PT[stratum] || stratum);
            return `
              <button type="button" class="ws-sm-card ${isActive ? 'active' : ''}" data-sm-age="${esc(stratum)}" aria-pressed="${isActive ? 'true' : 'false'}">
                <span style="font-size:11px; font-weight:700;">${esc(label)}</span>
                <svg viewBox="0 0 ${W} ${H}" style="width:100%; height:44px; display:block;" aria-hidden="true">
                  <path d="${path}" fill="none" stroke="var(--thoth-green, #22c55e)" stroke-width="1.8" />
                  ${pts.map(p => `<circle cx="${p.x}" cy="${p.y}" r="2" fill="${p.suppressed ? 'var(--thoth-yellow, #facc15)' : 'var(--thoth-green, #22c55e)'}" />`).join('')}
                </svg>
                <span class="mono" style="font-size:11.5px; color:var(--thoth-yellow, #facc15);">${esc(fmtS(fpStratum.display, isEn))} AIHs</span>
              </button>
            `;
          }).join('')}
        </div>
      </div>
    `;
  }

  function renderPanel(ctx, studyId) {
    const { isEn, escapeHtml: esc } = ctx;
    const waves = global.THOTH_WAVES_2015_2025;
    if (!waves || !waves.niches || !waves.niches[studyId]) return '';
    const niche = waves.niches[studyId];
    const st = getState(studyId);
    const rateUnit = isEn ? '/100k' : '/100 mil';
    const ciLbl = isEn ? '95% CI' : 'IC 95%';
    const reducedMotion = global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches;

    const points = buildPoints(niche, st, isEn);
    const activeIdx = Math.min(Math.max(0, st.playIdx), Math.max(0, points.length - 1));
    const activePt = points[activeIdx] || { label: '—', display: '0 AIHs', suppressed: false };

    const isAgeFiltered = st.age !== 'ALL';
    const isYearAggregatedMonth = st.scale === 'month' && niche.aggregated_for_privacy && niche.privacy_aggregation_level === 'year';
    if (isYearAggregatedMonth) {
      st.monthFrom = '01';
      st.monthTo = '12';
    }
    if (st.scale === 'full' && st.year !== 'ALL') {
      st.year = 'ALL';
    }
    const isMonthRangeFiltered = st.scale === 'month' && !isYearAggregatedMonth && (st.monthFrom !== '01' || st.monthTo !== '12');
    const subTablesBlocked = isAgeFiltered || isMonthRangeFiltered;
    const blockedMsg = isAgeFiltered
      ? (isEn ? 'Not available for this filter combination (age-band slice)' : 'Indisponível para esta combinação de filtros (recorte por faixa etária)')
      : (isEn ? 'Not available for this filter combination (month-range slice)' : 'Indisponível para esta combinação de filtros (recorte de intervalo mensal)');

    const slice = (st.scale === 'full' || st.year === 'ALL') ? niche.full_period : (niche.by_year[st.year] || niche.full_period);
    const isFullPeriodView = st.scale === 'full' || st.year === 'ALL';
    const isStudyC = studyId === 'study_c_covid19';
    const spanYears = isFullPeriodView ? (isStudyC ? 6 : 11) : 1;
    const popDenom = studyId === 'study_a_pediatric_mh' ? 97905 : 4517400;
    const geoLabel = studyId === 'study_a_pediatric_mh' ? 'Montes Claros/MG (314330)' : 'Minas Gerais (MG)';
    const popStr = popDenom.toLocaleString(isEn ? 'en-US' : 'pt-BR');
    const rateSubDenominator = isEn
      ? `Denom: IBGE Censo 2022 fixed (${popStr} · ${geoLabel} · 0–17y · exploratory)`
      : `Denom.: IBGE Censo 2022 fixo (${popStr} · ${geoLabel} · 0–17a · exploratório)`;
    const smallNumFlag = (slice.total.count !== null && slice.total.count >= 5 && slice.total.count < 20)
      ? (isEn ? ' · Small numerator (5–19): interpret CI with caution' : ' · Numerador pequeno (5–19): interpretar IC com cautela')
      : '';
    const headlineRateVal = isFullPeriodView ? slice.annual_mean_rate_100k : slice.rate_100k;
    const rateTitleLbl = isFullPeriodView
      ? (isEn ? 'Proportion · Mean Annual Rate' : 'Proporção · Taxa Média Anual')
      : (isEn ? `Proportion · Annual Rate (${st.year})` : `Proporção · Taxa Anual (${st.year})`);
    const cumWarning = (isFullPeriodView && slice.rate_100k !== null && slice.rate_100k !== '<5')
      ? (isEn
        ? `CUMULATIVE IN PERIOD (${spanYears}y): ${fmtD(slice.rate_100k, isEn)}/100k — NOT AN ANNUAL RATE · `
        : `ACUMULADA NO PERÍODO (${spanYears}a): ${fmtD(slice.rate_100k, isEn)}/100 mil — NÃO É TAXA ANUAL · `)
      : '';
    const racaCompStr = slice.raca_completeness_pct !== null && slice.raca_completeness_pct !== undefined
      ? `${fmtD(slice.raca_completeness_pct, isEn)}% ${isEn ? 'filled' : 'preench.'}`
      : (isEn ? 'Suppressed (<5)' : 'Suprimido (<5)');
    const flowBothSuppressed = slice.flow.same_mun.suppressed && slice.flow.diff_mun.suppressed;
    const ciLine = (!isFullPeriodView && slice.ci95_low !== null)
      ? `${ciLbl} ${fmtD(slice.ci95_low, isEn)}–${fmtD(slice.ci95_high, isEn)}${smallNumFlag} · `
      : (slice.total.suppressed ? (isEn ? 'Suppressed (<5) · ' : 'Suprimido (<5) · ') : '');
    let filteredNumeratorDisplay = fmtS(slice.total.display, isEn);
    let filteredUniverseText = isEn
      ? `Universe: ${slice.universe_0_17.toLocaleString('en-US')} AIHs`
      : `Universo: ${slice.universe_0_17.toLocaleString('pt-BR')} AIHs`;

    if (isAgeFiltered) {
      const ageCell = st.year === 'ALL'
        ? ((niche.full_period.age_strata || {})[st.age] || { display: '0', suppressed: false })
        : ((niche.year_x_age.cells[st.year] || {})[st.age] || { display: '0', suppressed: false });
      filteredNumeratorDisplay = fmtS(ageCell.display, isEn);
      filteredUniverseText = isEn
        ? `Age filter: ${st.age}`
        : `Filtro etário: ${STRATA_PT[st.age] || st.age}`;
    } else if (isMonthRangeFiltered) {
      const allSafe = points.length > 0 && points.every(p => !p.suppressed && p.count !== null);
      if (allSafe) {
        const sumM = points.reduce((acc, p) => acc + Number(p.count || 0), 0);
        filteredNumeratorDisplay = (sumM > 0 && sumM < 5) ? '<5' : String(sumM);
      } else {
        filteredNumeratorDisplay = isEn ? 'See monthly table' : 'Ver tabela mensal';
      }
      filteredUniverseText = isEn
        ? `Months ${st.monthFrom}–${st.monthTo}`
        : `Meses ${st.monthFrom}–${st.monthTo}`;
    }
    const cmpA = niche.by_year[st.cmpA];
    const cmpB = niche.by_year[st.cmpB];
    let cmpText = isEn ? 'Select two years to compare.' : 'Selecione dois anos para comparar.';
    if (isMonthRangeFiltered) {
      cmpText = blockedMsg;
    } else if (cmpA && cmpB) {
      const cellA = isAgeFiltered ? ((niche.year_x_age.cells[st.cmpA] || {})[st.age] || { count: null, display: 'supr.' }) : cmpA.total;
      const cellB = isAgeFiltered ? ((niche.year_x_age.cells[st.cmpB] || {})[st.age] || { count: null, display: 'supr.' }) : cmpB.total;
      const ca = cellA.count;
      const cb = cellB.count;
      if (ca !== null && cb !== null) {
        const diff = cb - ca;
        const pct = ca > 0 ? ((diff / ca) * 100).toFixed(1) : 'N/A';
        cmpText = `${st.cmpA} (${cellA.display}) → ${st.cmpB} (${cellB.display}): ${diff >= 0 ? '+' : ''}${diff} AIHs (${pct === 'N/A' ? 'N/A' : (diff >= 0 ? '+' : '') + fmtD(pct, isEn) + '%'})`;
      } else {
        cmpText = `${st.cmpA} (${fmtS(cellA.display, isEn)}) → ${st.cmpB} (${fmtS(cellB.display, isEn)}): ${isEn ? 'Suppressed (<5) comparison protected' : 'Comparação protegida por supressão (<5)'}`;
      }
    }

    const qList = (waves.questions || {})[studyId] || [];
    const yearsList = Object.keys(niche.by_year).sort();
    const indLabels = isEn
      ? { aih: 'AIHs (volume)', rate: 'Rate / 100k + 95% CI', prop: 'Share % of 0–17y', los: 'Median LOS (days)', val_tot: 'SUS Cost (VAL_TOT R$)' }
      : { aih: 'AIHs (volume)', rate: 'Taxa / 100 mil + IC 95%', prop: 'Participação % (0–17a)', los: 'Permanência mediana (dias)', val_tot: 'Custo SUS (VAL_TOT R$)' };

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

          ${(st.scale === 'month' && !isYearAggregatedMonth) ? `
            <label style="font-size:12px; display:inline-flex; align-items:center; gap:4px;">
              <span class="muted">${isEn ? 'Months:' : 'Meses:'}</span>
              <select id="thothWaveMonthFromSel" aria-label="${isEn ? 'Start month' : 'Mês inicial'}" style="padding:4px 6px; border-radius:6px; border:1px solid var(--border-strong); background:var(--surface); color:var(--text);">
                ${MONTHS.map(m => `<option value="${m}" ${st.monthFrom === m ? 'selected' : ''}>${m}</option>`).join('')}
              </select>
              <span>–</span>
              <select id="thothWaveMonthToSel" aria-label="${isEn ? 'End month' : 'Mês final'}" style="padding:4px 6px; border-radius:6px; border:1px solid var(--border-strong); background:var(--surface); color:var(--text);">
                ${MONTHS.map(m => `<option value="${m}" ${st.monthTo === m ? 'selected' : ''}>${m}</option>`).join('')}
              </select>
            </label>
          ` : ''}

          <label style="font-size:12px; display:inline-flex; align-items:center; gap:4px;">
            <span class="muted">${isEn ? 'Age:' : 'Faixa:'}</span>
            <select id="thothWaveAgeSel" style="padding:4px 8px; border-radius:6px; border:1px solid var(--border-strong); background:var(--surface); color:var(--text);">
              <option value="ALL" ${st.age === 'ALL' ? 'selected' : ''}>${isEn ? 'All 0–17y' : 'Todas 0–17a'}</option>
              ${STRATA.map(s => `<option value="${esc(s)}" ${st.age === s ? 'selected' : ''}>${esc(isEn ? s : STRATA_PT[s])}</option>`).join('')}
            </select>
          </label>

          <label style="font-size:12px; display:inline-flex; align-items:center; gap:4px;">
            <span class="muted">${isEn ? 'Indicator:' : 'Indicador:'}</span>
            <select id="thothWaveIndSel" style="padding:4px 8px; border-radius:6px; border:1px solid var(--border-strong); background:var(--surface); color:var(--text);">
              ${INDICATORS.map(ind => `<option value="${ind}" ${st.indicator === ind ? 'selected' : ''}>${esc(indLabels[ind])}</option>`).join('')}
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
          ${renderWaveSvg(points, activeIdx, st, isEn, esc)}
          <div id="thothWaveReadout" aria-live="polite" style="margin-top:8px; font-size:12.5px; display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px;">
            <span><strong style="color:var(--thoth-yellow, #facc15);">${esc(activePt.label)}</strong>: <strong class="mono">${esc(activePt.display)}</strong> ${activePt.ciLow !== null && activePt.ciLow !== undefined ? `(${ciLbl} ${fmtD(activePt.ciLow, isEn)}–${fmtD(activePt.ciHigh, isEn)})` : ''} ${activePt.prePandemic ? (isEn ? '(Pre-pandemic structural zero)' : '(Zero estrutural pré-pandemia)') : ''}</span>
            <span class="muted">${isEn ? 'Unit: AIH (not patient)' : 'Unidade: AIH (não paciente)'}</span>
          </div>
        </div>

        ${renderSmallMultiples(niche, st, isEn, esc)}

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
          <div class="kpi-tile"><p class="kpi-lbl">${isEn ? `Numerator (${st.year}${isAgeFiltered ? ` · ${st.age}` : ''})` : `Numerador (${st.year}${isAgeFiltered ? ` · ${STRATA_PT[st.age] || st.age}` : ''})`}</p><p class="kpi-num mono" id="thothKpiNumerator">${esc(filteredNumeratorDisplay)}</p><p class="muted">${esc(filteredUniverseText)}</p></div>
          ${subTablesBlocked ? `
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'Proportion · Rate' : 'Proporção · Taxa'}</p><p class="muted" style="margin-top:6px; font-size:12px;">${esc(blockedMsg)}</p></div>
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'ICU · Death · Median LOS' : 'UTI · Óbito · Perm.'}</p><p class="muted" style="margin-top:6px; font-size:12px;">${esc(blockedMsg)}</p></div>
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'SUS Cost (VAL_TOT)' : 'Custo SUS (VAL_TOT)'}</p><p class="muted" style="margin-top:6px; font-size:12px;">${esc(blockedMsg)}</p></div>
          ` : `
            <div class="kpi-tile"><p class="kpi-lbl">${esc(rateTitleLbl)}</p><p class="kpi-num mono" id="thothKpiRate">${slice.proportion_pct !== null ? fmtD(slice.proportion_pct, isEn) + '%' : '<5'} · ${fmtD(headlineRateVal, isEn)}${rateUnit}${isFullPeriodView ? (isEn ? '/yr' : '/ano') : ''}</p><p class="muted">${esc(cumWarning + ciLine + rateSubDenominator)}</p></div>
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'ICU · Death · Median LOS' : 'UTI · Óbito · Perm.'}</p><p class="kpi-num mono">${esc(fmtS(slice.icu.yes.display, isEn))} · ${esc(fmtS(slice.death.yes.display, isEn))} · ${fmtD(slice.los.median, isEn)}d</p><p class="muted">${isEn ? 'In-hospital AIH events' : 'Eventos intra-hospitalares AIH'}</p></div>
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'SUS Cost (VAL_TOT · Exploratory)' : 'Custo SUS (VAL_TOT · Exploratório)'}</p>${ctx.lens === 'technical' ? `<p class="kpi-num mono">${esc(fmtBrl(slice.val_tot.total_brl, isEn))}</p><p class="muted">${isEn ? `Nominal BRL (no IPCA deflation; SH/SP combined; ${fmtD(slice.val_tot.completeness_pct, isEn)}% filled — not budget evidence)` : `BRL nominal (sem deflação IPCA; SH/SP juntos; ${fmtD(slice.val_tot.completeness_pct, isEn)}% preench. — não é prova orçamentária)`}</p>` : `<p class="muted" style="margin-top:6px; font-size:12px;">${isEn ? 'Exploratory technical only (nominal billing, incomplete fields — omitted from executive budget view).' : 'Apenas técnico exploratório (faturamento nominal, campos incompletos — omitido da visão executiva).'}</p>`}</div>
          `}
        </div>

        ${subTablesBlocked ? `
          <div class="ws-thoth-guardrail" style="margin-bottom:12px;">
            <strong>${isEn ? 'Filter Contract Active:' : 'Contrato de Filtro Ativo:'}</strong> ${esc(blockedMsg)}
          </div>
        ` : `
          <div class="grid-2" style="margin-bottom:12px;">
            <div class="subcard">
              <h4 style="margin:0 0 8px; font-size:13px;">${isEn ? `Sex & Residence→Occurrence Flow (${st.year})` : `Sexo & Fluxo Residência→Ocorrência (${st.year})`}</h4>
              <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
                <tbody>
                  <tr><td style="padding:4px 6px;">${isEn ? 'Male / Female / Unknown' : 'Masculino / Feminino / Ignorado'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(slice.sex.male.display, isEn))} / ${esc(fmtS(slice.sex.female.display, isEn))} / ${esc(fmtS(slice.sex.unknown.display, isEn))}</td></tr>
                  <tr><td style="padding:4px 6px;">${isEn ? 'Same Municipality' : 'Mesmo Município'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${flowBothSuppressed ? (isEn ? 'Aggregated (>96% local; <5 protected)' : 'Agregado (>96% local; <5 protegido)') : esc(fmtS(slice.flow.same_mun.display, isEn))}</td></tr>
                  <tr><td style="padding:4px 6px;">${isEn ? 'Different Municipality' : 'Outro Município'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${flowBothSuppressed ? (isEn ? 'Suppressed (<5)' : 'Suprimido (<5)') : esc(fmtS(slice.flow.diff_mun.display, isEn))}</td></tr>
                </tbody>
              </table>
            </div>
            <div class="subcard">
              <h4 style="margin:0 0 8px; font-size:13px;">${isEn ? `Recorded Race/Color (${racaCompStr})` : `Raça/Cor Registrada (${racaCompStr})`}</h4>
              <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
                <tbody>
                  ${Object.entries(slice.raca_cor).map(([rk, rv]) => `
                    <tr><td style="padding:3px 6px;">${esc(isEn ? rk : (RACA_PT[rk] || rk))}</td><td class="mono" style="text-align:right; padding:3px 6px;">${esc(fmtS(rv.display, isEn))}</td></tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
          </div>
        `}

        <details class="subcard" style="margin-bottom:12px;">
          <summary style="cursor:pointer; font-weight:700; font-size:12.5px;">${isEn ? `Equivalent Accessible Wave Table (${points.length} periods)` : `Tabela Acessível Equivalente da Onda (${points.length} períodos)`}</summary>
          <div style="overflow-x:auto; margin-top:8px;">
            <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
              <thead><tr><th style="text-align:left; padding:4px 6px;">${isEn ? 'Period' : 'Período'}</th><th style="text-align:right; padding:4px 6px;">${esc(indLabels[st.indicator])}</th><th style="text-align:left; padding:4px 6px;">${isEn ? 'Status' : 'Estado'}</th></tr></thead>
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
    const st = getState(studyId);

    root.querySelectorAll('[data-wave-scale]').forEach(btn => {
      btn.addEventListener('click', () => {
        st.scale = btn.dataset.waveScale;
        if (st.scale === 'month') {
          st.indicator = 'aih';
          st.age = 'ALL';
        } else if (st.scale === 'full') {
          st.year = 'ALL';
          st.monthFrom = '01';
          st.monthTo = '12';
        }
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
        if (st.year !== 'ALL' && st.scale === 'full') st.scale = 'year';
        st.playIdx = 0;
        syncUrl(st);
        rerenderFn();
      });
    }

    const mfSel = document.getElementById('thothWaveMonthFromSel');
    const mtSel = document.getElementById('thothWaveMonthToSel');
    if (mfSel) {
      mfSel.addEventListener('change', () => {
        st.monthFrom = mfSel.value;
        if (st.monthFrom > st.monthTo) st.monthTo = st.monthFrom;
        st.playIdx = 0;
        syncUrl(st);
        rerenderFn();
      });
    }
    if (mtSel) {
      mtSel.addEventListener('change', () => {
        st.monthTo = mtSel.value;
        if (st.monthTo < st.monthFrom) st.monthFrom = st.monthTo;
        st.playIdx = 0;
        syncUrl(st);
        rerenderFn();
      });
    }

    const ageSel = document.getElementById('thothWaveAgeSel');
    if (ageSel) {
      ageSel.addEventListener('change', () => {
        st.age = ageSel.value;
        if (st.age !== 'ALL') {
          if (st.scale === 'month') st.scale = 'year';
          st.indicator = 'aih';
        }
        syncUrl(st);
        rerenderFn();
      });
    }

    const indSel = document.getElementById('thothWaveIndSel');
    if (indSel) {
      indSel.addEventListener('change', () => {
        st.indicator = indSel.value;
        if (st.indicator !== 'aih') {
          if (st.scale === 'month') st.scale = 'year';
          st.age = 'ALL';
        }
        st.playIdx = 0;
        syncUrl(st);
        rerenderFn();
      });
    }

    root.querySelectorAll('[data-sm-age]').forEach(btn => {
      btn.addEventListener('click', () => {
        const chosen = btn.dataset.smAge;
        st.age = st.age === chosen ? 'ALL' : chosen;
        if (st.age !== 'ALL') {
          if (st.scale === 'month') st.scale = 'year';
          st.indicator = 'aih';
        }
        syncUrl(st);
        rerenderFn();
      });
    });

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
        st.monthFrom = '01';
        st.monthTo = '12';
        st.indicator = 'aih';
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
          `# source=DATASUS/SIH-SUS; extraction_date=2026-12-21/22; niche=${studyId}; scale=${st.scale}; year=${st.year}; months=${st.monthFrom}-${st.monthTo}; age=${st.age}; indicator=${st.indicator}`,
          `# unit=AIH_not_patient; denominator=IBGE_Censo_2022_fixed_exploratory; suppression_rule=<5_and_2D_anti_differencing; version=v5.7.0`,
          `# encoding=UTF-8; delimiter=comma; decimal=dot; codes: 0=true_zero, <5_or_supr.=privacy_suppressed(never_0), N/A=missing`,
          'period,value_display,suppressed',
        ];
        pts.forEach(p => meta.push(`"${p.label}","${p.display}",${p.suppressed}`));
        const blob = new Blob([meta.join('\n') + '\n'], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${studyId}_${st.scale}_${st.year}_${st.indicator}_safe.csv`;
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
