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
    'Other declared (Black/Yellow/Indigenous)': 'Outras declaradas (Preta/Amarela/Indígena)',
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
      const normInd = ind && INDICATORS.includes(ind) ? ind : 'aih';
      const normAge = (normInd === 'aih' && ag && (STRATA.includes(ag) || ag === 'ALL')) ? ag : 'ALL';
      let normScale = (sc === 'month' || sc === 'year' || sc === 'full') ? sc : 'year';
      if ((normAge !== 'ALL' || normInd !== 'aih') && normScale === 'month') normScale = 'year';
      const normMf = mf && MONTHS.includes(mf) ? mf : '01';
      const normMt = mt && MONTHS.includes(mt) ? mt : '12';
      const rawCmpA = sp.get('cmpA');
      const rawCmpB = sp.get('cmpB');
      global.__thothWaveState = {
        ...defaultState(studyId),
        scale: normScale,
        year: yr && (/^(201[5-9]|202[0-5])$/.test(yr) || yr === 'ALL') ? yr : 'ALL',
        age: normAge,
        monthFrom: normMf <= normMt ? normMf : normMt,
        monthTo: normMt >= normMf ? normMt : normMf,
        indicator: normInd,
        cmpA: rawCmpA && /^(201[5-9]|202[0-5])$/.test(rawCmpA) ? rawCmpA : '2020',
        cmpB: rawCmpB && /^(201[5-9]|202[0-5])$/.test(rawCmpB) ? rawCmpB : '2025',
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
      if (st.cmpA && st.cmpA !== '2020') u.searchParams.set('cmpA', st.cmpA);
      else u.searchParams.delete('cmpA');
      if (st.cmpB && st.cmpB !== '2025') u.searchParams.set('cmpB', st.cmpB);
      else u.searchParams.delete('cmpB');
      global.history.replaceState(null, '', u.toString());
    } catch (_) {}
  }

  function fmtD(v, isEn) {
    if (v === null || v === undefined) return '—';
    return isEn ? String(v) : String(v).replace('.', ',');
  }

  function fmtS(d, isEn) {
    if (isEn && d === 'supr.') return 'suppr.';
    const s = String(d);
    if (/^\d+$/.test(s)) return Number(s).toLocaleString(isEn ? 'en-US' : 'pt-BR');
    return s;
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
      const isSup = Boolean(ys.total.suppressed);
      const isPre = Boolean(ys.structural_zero_pre_pandemic);
      const isOmitted = r === null && !isSup && !isPre;
      return {
        label,
        count: r,
        display: r !== null
          ? `${fmtD(r, isEn)}${isEn ? '/100k' : '/100 mil'}`
          : (isSup
            ? fmtS(ys.total.display, isEn)
            : (isPre
              ? (isEn ? '0/100k' : '0/100 mil')
              : (isEn ? 'Omitted (occ.)' : 'Omitida (ocor.)'))),
        ciLow: numOrNull(ys.ci95_low),
        ciHigh: numOrNull(ys.ci95_high),
        suppressed: isSup,
        rateOmitted: isOmitted,
        prePandemic: isPre,
      };
    }
    if (st.indicator === 'prop') {
      const p = numOrNull(ys.proportion_pct);
      const isSup = Boolean(ys.total.suppressed);
      const isPre = Boolean(ys.structural_zero_pre_pandemic);
      return {
        label,
        count: p,
        display: p !== null
          ? `${fmtD(p, isEn)}%`
          : (isSup ? fmtS(ys.total.display, isEn) : (isPre ? '0%' : '—')),
        suppressed: isSup,
        prePandemic: isPre,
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

  function monthSafetyForYear(niche, yr) {
    const ms = (niche.monthly || []).filter(m => m.competency && m.competency.startsWith(yr + '-'));
    if (ms.length === 12 && ms.every(m => Boolean(m.pre_pandemic))) return 'pre_pandemic';
    if (ms.length === 12 && ms.every(m => !m.suppressed && !m.pre_pandemic)) return 'month';
    const qs = (niche.quarterly || []).filter(q => q.quarter && q.quarter.startsWith(yr + '-'));
    if (qs.length === 4 && qs.every(q => !q.suppressed && !q.pre_pandemic)) return 'quarter';
    return 'year';
  }

  function safeMonthlyYears(niche) {
    const years = Object.keys(niche.by_year || {}).sort();
    return years.filter(y => monthSafetyForYear(niche, y) === 'month');
  }

  function buildPoints(niche, st, isEn) {
    const years = Object.keys(niche.by_year).sort();
    if (st.scale === 'month') {
      if (st.year !== 'ALL') {
        const yrMode = monthSafetyForYear(niche, st.year);
        if (yrMode === 'month' || yrMode === 'pre_pandemic') {
          return (niche.monthly || [])
            .filter(item => item.competency && item.competency.startsWith(st.year + '-'))
            .filter(item => {
              const mm = item.competency.slice(5, 7);
              return mm >= st.monthFrom && mm <= st.monthTo;
            })
            .map(item => ({
              label: item.competency,
              count: item.count,
              display: `${fmtS(item.display, isEn)} AIHs`,
              suppressed: Boolean(item.suppressed),
              prePandemic: Boolean(item.pre_pandemic),
            }));
        }
        if (yrMode === 'quarter') {
          return (niche.quarterly || [])
            .filter(item => item.quarter && item.quarter.startsWith(st.year + '-') && quarterOverlaps(item.quarter, st.monthFrom, st.monthTo))
            .map(item => ({
              label: item.quarter,
              count: item.count,
              display: `${fmtS(item.display, isEn)} AIHs`,
              suppressed: Boolean(item.suppressed),
              prePandemic: Boolean(item.pre_pandemic),
            }));
        }
      }
      if (niche.aggregated_for_privacy && niche.privacy_aggregation_level === 'year') {
        const isStudyC = Boolean(years.some(y => niche.by_year[y] && niche.by_year[y].structural_zero_pre_pandemic));
        return years
          .filter(y => st.year === 'ALL' ? (!isStudyC || !niche.by_year[y].structural_zero_pre_pandemic) : y === st.year)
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
      // R6: Full-period mode displays the complete active annual series (never a collapsed 1-point stub)
      const isStudyC = Boolean(years.some(y => niche.by_year[y] && niche.by_year[y].structural_zero_pre_pandemic));
      const fullYears = isStudyC ? years.filter(y => !niche.by_year[y].structural_zero_pre_pandemic) : years;
      return fullYears.map(y => {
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
    const padR = 24;
    const laneTop = 18;
    const laneH = 14;
    const padT = 36;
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
      const isHidden = Boolean(p.suppressed || p.rateOmitted || p.count === null || p.count === undefined);
      const hasVal = !isHidden;
      const val = hasVal ? Number(p.count) : null;
      // R3: Suppressed & omitted markers sit strictly in the fixed upper non-quantitative lane (never near zero baseline!)
      const y = val !== null ? (padT + plotH - (val / maxV) * plotH) : (laneTop + laneH / 2);
      const yLow = p.ciLow !== null && p.ciLow !== undefined ? padT + plotH - (Number(p.ciLow) / maxV) * plotH : null;
      const yHigh = p.ciHigh !== null && p.ciHigh !== undefined ? padT + plotH - (Number(p.ciHigh) / maxV) * plotH : null;
      return { x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10, yLow, yHigh, hasVal, p, i };
    });

    // Break line across suppressed/null/omitted points (never plot suppressed as y=0)
    let linePath = '';
    let penDown = false;
    coords.forEach(c => {
      if (!c.hasVal) {
        penDown = false;
      } else {
        linePath += `${penDown ? ' L' : (linePath ? ' M' : 'M')}${c.x},${c.y}`;
        penDown = true;
      }
    });
    const openCoords = coords.filter(c => c.hasVal);
    const areaPath = openCoords.length > 1 && openCoords.length === coords.length
      ? `${linePath} L${openCoords[openCoords.length - 1].x},${padT + plotH} L${openCoords[0].x},${padT + plotH} Z`
      : '';

    const ciCoords = coords.filter(c => c.hasVal && c.yLow !== null && c.yHigh !== null);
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
    const hasLaneMarks = coords.some(c => c.p.suppressed || c.p.rateOmitted);
    const allRateOmitted = points.length > 0 && points.every(p => p.rateOmitted);

    return `
      <svg class="ws-wave-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${isEn ? 'Temporal hospitalization wave chart' : 'Gráfico de onda temporal de internações'}">
        ${hasLaneMarks ? `<rect x="${padL}" y="${laneTop}" width="${plotW}" height="${laneH}" rx="3" fill="rgba(250,204,21,0.06)" stroke="rgba(148,163,184,0.34)" stroke-dasharray="3 3" stroke-width="0.8" />` : ''}
        <line x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="var(--border-strong, #3b5384)" stroke-width="1" />
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="var(--border-strong, #3b5384)" stroke-width="1" />
        ${allRateOmitted ? `
          <text x="${padL - 10}" y="${laneTop + laneH / 2 + 3}" text-anchor="end" font-size="8.5" fill="var(--muted, #cbd5e1)">—</text>
          <text x="${padL + plotW / 2}" y="${padT + plotH / 2}" text-anchor="middle" font-size="11" fill="var(--muted, #cbd5e1)">${isEn ? 'No annual resident rate published (occurrence basis ≠ resident denominator)' : 'Sem taxa anual residente publicada (base ocorrência ≠ denominador residente)'}</text>
        ` : (() => {
          const isIntInd = st.indicator === 'aih';
          const midVal = isIntInd ? Math.round(maxV / 2) : (Math.round((maxV / 2) * 10) / 10);
          const midY = isIntInd ? (padT + plotH - (midVal / maxV) * plotH + 3) : (padT + plotH / 2 + 3);
          const topTxt = isIntInd ? fmtS(String(Math.round(maxV)), isEn) : String(Math.round(maxV * 10) / 10);
          const midTxt = isIntInd ? fmtS(String(midVal), isEn) : String(midVal);
          return `
          <text x="${padL - 4}" y="${padT + 4}" text-anchor="end" font-size="8.5" fill="var(--muted, #cbd5e1)">${topTxt}</text>
          <text x="${padL - 4}" y="${midY}" text-anchor="end" font-size="8.5" fill="var(--muted, #cbd5e1)">${midTxt}</text>
          <text x="${padL - 4}" y="${padT + plotH}" text-anchor="end" font-size="8.5" fill="var(--muted, #cbd5e1)">0</text>`;
        })()}
        ${markers.map(m => `
          <g aria-hidden="true">
            <line x1="${m.x}" y1="${padT}" x2="${m.x}" y2="${padT + plotH}" stroke="var(--thoth-yellow, #facc15)" stroke-width="1" stroke-dasharray="3 3" opacity="0.55" />
            <text x="${m.x}" y="12" text-anchor="middle" font-size="8.5" fill="var(--thoth-yellow, #facc15)">${m.p.label.startsWith('2020') ? (isEn ? '2020 onset' : '2020 início') : (isEn ? '2022 phase' : '2022 fase')}</text>
          </g>
        `).join('')}
        ${ciBandPath ? `<path d="${ciBandPath}" fill="var(--thoth-yellow-soft, rgba(250,204,21,0.16))" />` : ''}
        ${areaPath ? `<path d="${areaPath}" fill="var(--thoth-green-soft, rgba(34,197,94,0.16))" />` : ''}
        ${linePath && openCoords.length > 1 ? `<path d="${linePath}" fill="none" stroke="var(--thoth-green, #22c55e)" stroke-width="2.4" stroke-linejoin="round" />` : ''}
        ${coords.map(c => {
          const isSel = c.i === activeIdx;
          const r = isSel ? 5.5 : (points.length > 30 ? 2.6 : 4);
          let shape;
          if (c.p.suppressed) {
            shape = `<polygon points="${c.x},${c.y - 4.2} ${c.x + 4.2},${c.y} ${c.x},${c.y + 4.2} ${c.x - 4.2},${c.y}" fill="var(--surface, #060b17)" stroke="var(--thoth-yellow, #facc15)" stroke-width="1.6" />`;
          } else if (c.p.rateOmitted) {
            shape = `<rect x="${c.x - 3.5}" y="${c.y - 3.5}" width="7" height="7" rx="1.5" fill="var(--surface, #060b17)" stroke="#94a3b8" stroke-dasharray="2 1" stroke-width="1.3" />`;
          } else {
            const fill = isSel ? 'var(--thoth-yellow, #facc15)' : (c.p.prePandemic ? '#94a3b8' : 'var(--thoth-green, #22c55e)');
            shape = `<circle cx="${c.x}" cy="${c.y}" r="${r}" fill="${fill}" stroke="var(--surface, #060b17)" stroke-width="1.2" />`;
          }
          const a11yNote = c.p.suppressed
            ? (isEn ? ' (suppressed to protect small cells)' : ' (suprimido para proteger pequenas células)')
            : (c.p.rateOmitted ? (isEn ? ' (omitted: occurrence basis)' : ' (omitida: base ocorrência)') : '');
          return `
            <g class="ws-wave-point" tabindex="0" role="button" data-wave-point="${c.i}" aria-label="${esc(c.p.label)}: ${esc(c.p.display)}${a11yNote}">
              <title>${esc(c.p.label)}: ${esc(c.p.display)}${c.p.ciLow !== null && c.p.ciLow !== undefined ? ` (${isEn ? '95% CI' : 'IC 95%'} ${fmtD(c.p.ciLow, isEn)}–${fmtD(c.p.ciHigh, isEn)})` : ''}${c.p.suppressed ? (isEn ? ' [Suppressed <5/comp.; no magnitude shown]' : ' [Suprimido <5/comp.; sem magnitude]') : ''}${c.p.rateOmitted ? (isEn ? ' [Omitted: occurrence basis]' : ' [Omitida: base ocorrência]') : ''}</title>
              ${shape}
              ${(c.i % labelStep === 0 || (isSel && c.i % labelStep !== 0 && points.length <= 24)) ? `<text x="${c.x}" y="${H - 8}" text-anchor="middle" font-size="9.5" fill="var(--text, #f8fafc)">${esc(c.p.label)}</text>` : ''}
            </g>
          `;
        }).join('')}
      </svg>
    `;
  }

  function renderSmallMultiples(niche, st, isEn, esc, isStudyC) {
    const years = Object.keys(niche.by_year).sort();
    const W = 130;
    const H = 56;
    const laneH = 12;
    const chartTop = laneH + 5;
    const padX = 7;
    const chartBot = H - 6;
    const chartH = chartBot - chartTop;
    const periodTag = isStudyC
      ? (isEn ? '2020–2025 active · 2015–2019 = 0' : '2020–2025 ativo · 2015–2019 = 0')
      : '2015–2025';
    const mergedMap = (niche.full_period && niche.full_period.age_strata_merged) || null;
    const isMergedStudyA = Boolean(mergedMap && mergedMap['0 to 4 years']);
    const cards = isMergedStudyA
      ? [
          { key: '0 to 4 years', label: isEn ? '0 to 4 years (merged)' : '0 a 4 anos (agreg.)', merged: true, fpDisplay: mergedMap['0 to 4 years'].display },
          { key: '5 to 9 years', label: isEn ? '5 to 9 years' : (STRATA_PT['5 to 9 years'] || '5 to 9 years'), merged: false, fpDisplay: (niche.full_period.age_strata['5 to 9 years'] || {}).display || '—' },
          { key: '10 to 14 years', label: isEn ? '10 to 14 years' : (STRATA_PT['10 to 14 years'] || '10 to 14 years'), merged: false, fpDisplay: (niche.full_period.age_strata['10 to 14 years'] || {}).display || '—' },
          { key: '15 to 17 years', label: isEn ? '15 to 17 years' : (STRATA_PT['15 to 17 years'] || '15 to 17 years'), merged: false, fpDisplay: (niche.full_period.age_strata['15 to 17 years'] || {}).display || '—' }
        ]
      : STRATA.map(stratum => ({
          key: stratum,
          label: isEn ? stratum : (STRATA_PT[stratum] || stratum),
          merged: false,
          fpDisplay: ((niche.full_period.age_strata || {})[stratum] || { display: '—' }).display
        }));

    return `
      <div style="margin-bottom:12px;">
        <p class="muted" style="margin:0 0 6px; font-size:12px;">
          ${isEn ? `Canonical Age Bands (Small Multiples · ${periodTag} · click safe strata to filter${isMergedStudyA ? ' · <1y and 1–4y merged into 0–4y for R1/R5 privacy consistency' : ' · unequal bin widths: 1y, 4y, 5y, 5y, 3y'}):` : `Faixas Etárias Canônicas (Small Multiples · ${periodTag} · clique em faixas seguras para filtrar${isMergedStudyA ? ' · <1a e 1–4a agregadas em 0–4a para consistência R1/R5' : ' · larguras desiguais: 1a, 4a, 5a, 5a, 3a'}):`}
        </p>
        <div class="ws-small-multiples">
          ${cards.map(card => {
            const vals = years.map(y => {
              if (card.merged) {
                const c1 = (niche.year_x_age.cells[y] || {})['< 1 year'] || { suppressed: true };
                const c2 = (niche.year_x_age.cells[y] || {})['1 to 4 years'] || { suppressed: true };
                const anySup = Boolean(c1.suppressed || c2.suppressed);
                const sumSafe = (!anySup && c1.count !== null && c2.count !== null) ? (Number(c1.count) + Number(c2.count)) : null;
                return { y, count: sumSafe, suppressed: anySup, prePandemic: false };
              }
              const cell = (niche.year_x_age.cells[y] || {})[card.key] || { count: 0, display: '0', suppressed: false };
              return { y, count: cell.count, suppressed: Boolean(cell.suppressed), prePandemic: cell.status === 'structural_zero_pre_pandemic' };
            });
            const maxV = Math.max(1, ...vals.map(v => (!v.suppressed && v.count !== null ? Number(v.count) : 0)));
            const stepX = vals.length > 1 ? (W - 2 * padX) / (vals.length - 1) : 0;
            const pts = vals.map((v, i) => {
              const hasVal = v.count !== null && !v.suppressed;
              const x = Math.round((padX + i * stepX) * 10) / 10;
              // R3: Suppressed markers live in the fixed top annotation hatch lane (NEVER on zero baseline!)
              const yNum = hasVal ? Math.round((chartTop + chartH - (Number(v.count) / maxV) * chartH) * 10) / 10 : null;
              return { x, yNum, hasVal, suppressed: v.suppressed, prePandemic: v.prePandemic, yr: v.y };
            });
            let path = '';
            let penDown = false;
            pts.forEach(p => {
              if (!p.hasVal) { penDown = false; }
              else { path += `${penDown ? ' L' : (path ? ' M' : 'M')}${p.x},${p.yNum}`; penDown = true; }
            });
            const supCount = pts.filter(p => p.suppressed).length;
            const isActive = !card.merged && st.age === card.key;
            const covTxt = supCount > 0
              ? (isEn ? `${supCount} of ${pts.length} yrs suppressed` : `${supCount} de ${pts.length} anos supr.`)
              : '';
            const cardAria = supCount > 0
              ? (isEn
                ? `${card.label}: ${fmtS(card.fpDisplay, isEn)} AIHs; ${supCount} of ${pts.length} points suppressed to protect small cells`
                : `${card.label}: ${fmtS(card.fpDisplay, isEn)} AIHs; ${supCount} de ${pts.length} pontos suprimidos para proteger pequenas células`)
              : `${card.label}: ${fmtS(card.fpDisplay, isEn)} AIHs`;
            const svgAria = supCount > 0
              ? (isEn
                ? `${card.label} trend (${supCount} of ${pts.length} points suppressed to protect small cells)`
                : `Tendência de ${card.label} (${supCount} de ${pts.length} pontos suprimidos para proteger pequenas células)`)
              : (isEn ? `${card.label} trend` : `Tendência de ${card.label}`);
            const inner = `
                <span style="font-size:11px; font-weight:700;">${esc(card.label)}</span>
                <svg viewBox="0 0 ${W} ${H}" style="width:100%; height:56px; display:block;" role="img" aria-label="${esc(svgAria)}">
                  <rect x="${padX - 2}" y="2" width="${W - 2 * padX + 4}" height="${laneH - 2}" rx="2" fill="rgba(250, 204, 21, 0.08)" stroke="rgba(250, 204, 21, 0.28)" stroke-dasharray="2 2" stroke-width="0.7" />
                  <line x1="${padX}" y1="${chartBot}" x2="${W - padX}" y2="${chartBot}" stroke="rgba(148,163,184,0.32)" stroke-width="0.8" />
                  ${path ? `<path d="${path}" fill="none" stroke="var(--thoth-green, #22c55e)" stroke-width="1.8" />` : ''}
                  ${pts.map(p => p.suppressed
                    ? `<polygon points="${p.x},3.5 ${p.x + 2.8},6.5 ${p.x},9.5 ${p.x - 2.8},6.5" fill="none" stroke="var(--thoth-yellow, #facc15)" stroke-width="1.2"><title>${esc(p.yr)}: ${isEn ? 'suppressed to protect small cells (<5 = 0–4; no magnitude shown)' : 'suprimido para proteger pequenas células (<5 = 0–4; sem magnitude)'}</title></polygon>`
                    : `<circle cx="${p.x}" cy="${p.yNum}" r="2" fill="${p.prePandemic ? '#94a3b8' : 'var(--thoth-green, #22c55e)'}" />`).join('')}
                </svg>
                <span class="mono" style="font-size:11.5px; color:var(--thoth-yellow, #facc15);">${esc(fmtS(card.fpDisplay, isEn))} AIHs</span>
                ${covTxt ? `<span class="muted" style="font-size:9.5px; line-height:1.2;">${esc(covTxt)}</span>` : ''}
                ${card.merged ? `<span class="muted" style="font-size:9px; line-height:1.2;">${isEn ? 'Merged — not individually filterable' : 'Agregada — não filtrável isoladamente'}</span>` : ''}
            `;
            return card.merged
              ? `<div class="ws-sm-card is-merged" role="region" aria-label="${esc(cardAria)}" style="text-align:center;">${inner}</div>`
              : `<button type="button" class="ws-sm-card ${isActive ? 'active' : ''}" data-sm-age="${esc(card.key)}" aria-pressed="${isActive ? 'true' : 'false'}" aria-label="${esc(cardAria)}">${inner}</button>`;
          }).join('')}
        </div>
        <p class="muted" style="margin:6px 0 0; font-size:11px; line-height:1.4;">
          ${isEn
            ? 'Legend: Green line/dot = safe count · Hollow yellow diamond in upper lane = suppressed to protect small cells (<5 = 0–4, carries no magnitude; lines never connect across suppression) · Dashed slate square in upper lane = omitted (occurrence ≠ resident denominator) · Baseline gray dot = verified 0 / structural pre-pandemic 0.'
            : 'Legenda: Linha/ponto verde = contagem segura · Losango amarelo vazado na faixa superior = suprimido para proteger pequenas células (<5 = 0–4, sem magnitude; linhas nunca cruzam supressão) · Quadrado cinza tracejado na faixa superior = omitida (ocorrência ≠ denominador residente) · Ponto cinza na base = 0 verificado / 0 estrutural pré-pandemia.'}
        </p>
      </div>
    `;
  }

  function renderPanel(ctx, studyId) {
    const { isEn, escapeHtml: esc } = ctx;
    const waves = global.THOTH_WAVES_2015_2025;
    if (!waves || !waves.niches || !waves.niches[studyId]) return '';
    const niche = waves.niches[studyId];
    const st = getState(studyId);
    st.lastIsEn = Boolean(isEn);
    const rateUnit = isEn ? '/100k' : '/100 mil';
    const ciLbl = isEn ? '95% CI' : 'IC 95%';
    const reducedMotion = global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches;

    const points = buildPoints(niche, st, isEn);
    const activeIdx = Math.min(Math.max(0, st.playIdx), Math.max(0, points.length - 1));
    const activePt = points[activeIdx] || { label: '—', display: '0 AIHs', suppressed: false };

    const isAgeFiltered = st.age !== 'ALL';
    const isYearAggregatedMonth = st.scale === 'month' && niche.aggregated_for_privacy && niche.privacy_aggregation_level === 'year';
    const curMonthMode = (st.scale === 'month' && st.year !== 'ALL') ? monthSafetyForYear(niche, st.year) : null;
    const safeMonthYrs = safeMonthlyYears(niche);
    const hasSafeMonthlyRange = st.scale === 'month' && (curMonthMode === 'month' || curMonthMode === 'quarter' || curMonthMode === 'pre_pandemic' || !isYearAggregatedMonth);
    if (isYearAggregatedMonth && !hasSafeMonthlyRange) {
      st.monthFrom = '01';
      st.monthTo = '12';
    }
    if (st.scale === 'full' && st.year !== 'ALL') {
      st.year = 'ALL';
    }
    const isMonthRangeFiltered = st.scale === 'month' && !isYearAggregatedMonth && (st.monthFrom !== '01' || st.monthTo !== '12');
    const isSafeYearMonthRangeFiltered = st.scale === 'month' && isYearAggregatedMonth && (curMonthMode === 'month' || curMonthMode === 'quarter' || curMonthMode === 'pre_pandemic') && (st.monthFrom !== '01' || st.monthTo !== '12');
    const subTablesBlocked = isAgeFiltered || isMonthRangeFiltered || isSafeYearMonthRangeFiltered;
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
    const isMocStudy = studyId === 'study_a_pediatric_mh';
    const rateBasisShort = isMocStudy
      ? (isEn ? 'Montes Claros residents treated in MG' : 'Residentes de Montes Claros tratados em MG')
      : (isEn ? 'MG residents treated in MG (excl. outside MG)' : 'Residentes de MG tratados em MG (exclui fora de MG)');
    const rateSubDenominator = isEn
      ? `Num: ${rateBasisShort} · Denom: IBGE Censo 2022 fixed (${popStr} · ${geoLabel} · 0–17y · exploratory)`
      : `Num.: ${rateBasisShort} · Denom.: IBGE Censo 2022 fixo (${popStr} · ${geoLabel} · 0–17a · exploratório)`;
    const smallNumFlag = (slice.total.count !== null && slice.total.count >= 5 && slice.total.count < 20)
      ? (isEn ? ' · Small numerator (5–19): interpret CI with caution' : ' · Numerador pequeno (5–19): interpretar IC com cautela')
      : '';
    const headlineRateVal = isFullPeriodView ? slice.annual_mean_rate_100k : (slice.rate_100k === null ? null : slice.rate_100k);
    const rateTitleLbl = isFullPeriodView
      ? (isEn ? 'Proportion · Mean Annual Resident Rate' : 'Proporção · Taxa Média Anual Residente')
      : ((!isMocStudy && headlineRateVal === null && !slice.total.suppressed && !slice.structural_zero_pre_pandemic)
        ? (isEn ? `Proportion · Resident Rate (${st.year})` : `Proporção · Taxa Residente (${st.year})`)
        : (isEn ? `Proportion · Annual Rate (${st.year})` : `Proporção · Taxa Anual (${st.year})`));
    const cumWarning = (isFullPeriodView && slice.rate_100k !== null && slice.rate_100k !== '<5')
      ? (isEn
        ? `CUMULATIVE IN PERIOD (${spanYears}y): ${fmtD(slice.rate_100k, isEn)}/100k — NOT AN ANNUAL RATE · `
        : `ACUMULADA NO PERÍODO (${spanYears}a): ${fmtD(slice.rate_100k, isEn)}/100 mil — NÃO É TAXA ANUAL · `)
      : ((!isFullPeriodView && slice.rate_100k === null && !isMocStudy)
        ? (isEn
          ? 'Single-year resident rate omitted (occurrence series; avoids mismatch & <5 cross-commit differencing) · '
          : 'Taxa anual omitida (série de ocorrência; evita incompatibilidade e derivação <5 entre commits) · ')
        : '');
    const racaCompStr = (slice.total.count === 0 && (slice.raca_completeness_pct === null || slice.raca_completeness_pct === undefined))
      ? (isEn ? 'N/A (0 AIHs)' : 'N/A (0 AIHs)')
      : (slice.raca_completeness_pct !== null && slice.raca_completeness_pct !== undefined
        ? `${fmtD(slice.raca_completeness_pct, isEn)}% ${isEn ? 'filled' : 'preench.'}`
        : (isEn ? 'Suppressed (<5)' : 'Suprimido (<5)'));
    const flowBothSuppressed = slice.flow.same_mun.suppressed && slice.flow.diff_mun.suppressed;
    const ciIndependenceCaveat = isEn
      ? ' · Garwood Poisson 95% CI assumes independent events (repeat AIHs may narrow CIs)'
      : ' · IC Poisson Garwood 95% assume eventos independentes (AIHs repetidas podem estreitar ICs)';
    const ciLine = (slice.ci95_low !== null && slice.ci95_low !== undefined)
      ? `${ciLbl} ${fmtD(slice.ci95_low, isEn)}–${fmtD(slice.ci95_high, isEn)}${isFullPeriodView ? (isEn ? ' (cum.)' : ' (acum.)') : ''}${smallNumFlag}${ciIndependenceCaveat} · `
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
    } else if (isMonthRangeFiltered || isSafeYearMonthRangeFiltered) {
      const allSafe = points.length > 0 && points.every(p => !p.suppressed && p.count !== null);
      if (allSafe) {
        const sumM = points.reduce((acc, p) => acc + Number(p.count || 0), 0);
        filteredNumeratorDisplay = sumM < 5 ? '<5' : sumM.toLocaleString(isEn ? 'en-US' : 'pt-BR');
      } else {
        filteredNumeratorDisplay = isEn ? 'See monthly table' : 'Ver tabela mensal';
      }
      filteredUniverseText = (curMonthMode === 'quarter' || (niche.aggregated_for_privacy && niche.privacy_aggregation_level === 'quarter'))
        ? (isEn
          ? `Overlapping quarters: ${points.map(p => p.label).join(', ')} (range ${st.monthFrom}–${st.monthTo})`
          : `Trimestres sobrepostos: ${points.map(p => p.label).join(', ')} (faixa ${st.monthFrom}–${st.monthTo})`)
        : (isEn
          ? `Months ${st.monthFrom}–${st.monthTo}`
          : `Meses ${st.monthFrom}–${st.monthTo}`);
    }
    const cmpA = niche.by_year[st.cmpA];
    const cmpB = niche.by_year[st.cmpB];
    let cmpText = isEn ? 'Select two years to compare.' : 'Selecione dois anos para comparar.';
    if (isMonthRangeFiltered || isSafeYearMonthRangeFiltered) {
      cmpText = blockedMsg;
    } else if (cmpA && cmpB) {
      const cellA = isAgeFiltered ? ((niche.year_x_age.cells[st.cmpA] || {})[st.age] || { count: null, display: 'supr.' }) : cmpA.total;
      const cellB = isAgeFiltered ? ((niche.year_x_age.cells[st.cmpB] || {})[st.age] || { count: null, display: 'supr.' }) : cmpB.total;
      const ca = cellA.count;
      const cb = cellB.count;
      if (ca !== null && cb !== null) {
        const diff = cb - ca;
        const pct = ca > 0 ? ((diff / ca) * 100).toFixed(1) : 'N/A';
        const diffFmt = `${diff >= 0 ? '+' : '-'}${Math.abs(diff).toLocaleString(isEn ? 'en-US' : 'pt-BR')}`;
        cmpText = `${st.cmpA} (${fmtS(cellA.display, isEn)}) → ${st.cmpB} (${fmtS(cellB.display, isEn)}): ${diffFmt} AIHs (${pct === 'N/A' ? 'N/A' : (diff >= 0 ? '+' : '') + fmtD(pct, isEn) + '%'})`;
      } else {
        cmpText = `${st.cmpA} (${fmtS(cellA.display, isEn)}) → ${st.cmpB} (${fmtS(cellB.display, isEn)}): ${isEn ? 'Suppressed (<5) comparison protected' : 'Comparação protegida por supressão (<5)'}`;
      }
    }

    const qList = (waves.questions || {})[studyId] || [];
    const yearsList = Object.keys(niche.by_year).sort();
    const indLabels = isEn
      ? { aih: 'AIHs (volume)', rate: 'Rate / 100k + 95% CI', prop: 'Share % of 0–17y', los: 'Median LOS (days)', val_tot: 'SUS Cost (VAL_TOT R$)' }
      : { aih: 'AIHs (volume)', rate: 'Taxa / 100 mil + IC 95%', prop: 'Participação % (0–17a)', los: 'Permanência mediana (dias)', val_tot: 'Custo SUS (VAL_TOT R$)' };

    if (!ctx.isTech && st.indicator === 'val_tot') {
      st.indicator = 'aih';
      syncUrl(st);
    }
    const visibleIndicators = ctx.isTech ? INDICATORS : INDICATORS.filter(i => i !== 'val_tot');
    const fullPeriodLabel = isStudyC
      ? (isEn ? '2020–2025 (6y active; 2015–2019=0)' : '2020–2025 (6a ativos; 2015–2019=0)')
      : '2015–2025';
    const allYearsOptLabel = isStudyC
      ? (isEn ? 'All (2020–2025 active · 2015–2019=0)' : 'Todos (2020–2025 ativos · 2015–2019=0)')
      : (isEn ? 'All (2015–2025)' : 'Todos (2015–2025)');
    const racaBlocks = Array.isArray(niche.raca_cor_blocks) ? niche.raca_cor_blocks : [];
    const activeRacaBlock = (st.year !== 'ALL' && racaBlocks.length)
      ? (racaBlocks.find(b => {
          const m = /^(\d{4})-(\d{4})$/.exec(String(b.period || ''));
          const yNum = Number(st.year);
          return m && yNum >= Number(m[1]) && yNum <= Number(m[2]);
        }) || racaBlocks[0])
      : null;
    const racaMap = (slice.raca_cor && Object.keys(slice.raca_cor).length)
      ? slice.raca_cor
      : (activeRacaBlock ? activeRacaBlock.raca_cor : {});
    const racaTotForPct = (slice.raca_cor && Object.keys(slice.raca_cor).length)
      ? slice.total.count
      : (activeRacaBlock && activeRacaBlock.total ? activeRacaBlock.total.count : null);
    const racaCompVal = (slice.raca_cor && Object.keys(slice.raca_cor).length)
      ? slice.raca_completeness_pct
      : (activeRacaBlock ? activeRacaBlock.raca_completeness_pct : null);
    const racaMissingCount = (racaMap['Missing/Unknown'] || {}).count;
    const racaTotalCount = racaTotForPct;
    const racaKnownDenom = (racaTotalCount !== null && racaMissingCount !== null) ? (racaTotalCount - racaMissingCount) : null;
    const racaPeriodTag = activeRacaBlock
      ? (isEn ? `block ${activeRacaBlock.period}` : `bloco ${activeRacaBlock.period}`)
      : (isStudyC ? '2020–2025' : '2015–2025');
    const racaCompDisplay = (slice.total.count === 0 && (racaCompVal === null || racaCompVal === undefined))
      ? (isEn ? 'N/A (0 AIHs)' : 'N/A (0 AIHs)')
      : (racaCompVal !== null && racaCompVal !== undefined
        ? `${fmtD(racaCompVal, isEn)}% ${isEn ? 'filled' : 'preench.'}`
        : (isEn ? 'Suppressed (<5)' : 'Suprimido (<5)'));

    return `
      <section class="q-card" id="thothWaveExplorer" data-study-id="${esc(studyId)}">
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px; margin-bottom:10px;">
          <div>
            <p class="q-eyebrow" style="margin:0; color:var(--thoth-yellow, #facc15);">${isEn ? `Temporal Wave System · Month / Year / ${fullPeriodLabel}` : `Sistema de Ondas Temporais · Mês / Ano / ${fullPeriodLabel}`}</p>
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
          <button type="button" class="filter-btn ${st.scale === 'full' ? 'active' : ''}" data-wave-scale="full">${esc(fullPeriodLabel)}</button>

          <label style="font-size:12px; display:inline-flex; align-items:center; gap:4px;">
            <span class="muted">${isEn ? 'Year:' : 'Ano:'}</span>
            <select id="thothWaveYearSel" style="padding:4px 8px; border-radius:6px; border:1px solid var(--border-strong); background:var(--surface); color:var(--text);">
              <option value="ALL" ${st.year === 'ALL' ? 'selected' : ''}>${esc(allYearsOptLabel)}</option>
              ${yearsList.map(y => `<option value="${y}" ${st.year === y ? 'selected' : ''}>${y}</option>`).join('')}
            </select>
          </label>

          ${hasSafeMonthlyRange ? `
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
              ${visibleIndicators.map(ind => `<option value="${ind}" ${st.indicator === ind ? 'selected' : ''}>${esc(indLabels[ind])}</option>`).join('')}
            </select>
          </label>

          <button type="button" class="filter-btn ${st.playing ? 'active' : ''}" id="thothWavePlayBtn" ${(reducedMotion || st.scale === 'full') ? `disabled style="opacity:0.45; cursor:not-allowed;" title="${isEn ? (st.scale === 'full' ? 'Static full-period series (switch to Year or Month to play wave)' : 'Disabled by prefers-reduced-motion') : (st.scale === 'full' ? 'Série completa estática (selecione Ano ou Mês para reproduzir)' : 'Desativado por prefers-reduced-motion')}"` : ''}>
            ${st.playing ? (isEn ? '⏸ Pause Wave' : '⏸ Pausar Onda') : (isEn ? '▶ Play Wave' : '▶ Reproduzir Onda')}
          </button>
        </div>

        ${(st.scale === 'full' && isStudyC) ? `
          <div class="ws-thoth-guardrail" style="margin-bottom:10px;">
            ${isEn
              ? '<strong>Active Period (2020–2025):</strong> Displaying the 6 active annual points. Years 2015–2019 are structural pre-pandemic zeros (excluded from active curve; never missing data).'
              : '<strong>Período Ativo (2020–2025):</strong> Exibindo os 6 pontos anuais ativos. Os anos 2015–2019 são zeros estruturais pré-pandemia (fora da curva ativa; não representam ausência de dados).'}
          </div>
        ` : ''}

        ${(st.scale === 'month' && niche.aggregated_for_privacy) ? `
          <div class="ws-thoth-guardrail" style="margin-bottom:10px;">
            ${curMonthMode === 'month'
              ? (isEn
                ? `<strong>Safe Monthly Series Active (${esc(st.year)}):</strong> All 12 months in ${esc(st.year)} meet ≥5 privacy criteria — displaying real monthly counts (AIH ≠ patient).${st.year === '2025' ? ' <strong>Note:</strong> 2025-10..2025-12 remain provisional until final DATASUS annual closure.' : ''}`
                : `<strong>Série Mensal Segura Ativa (${esc(st.year)}):</strong> Todos os 12 meses de ${esc(st.year)} atendem ao critério ≥5 — exibindo contagens mensais reais (AIH ≠ paciente).${st.year === '2025' ? ' <strong>Nota:</strong> 2025-10..2025-12 permanecem provisórios até o fechamento anual definitivo do DATASUS.' : ''}`)
              : curMonthMode === 'quarter'
                ? (isEn
                  ? `<strong>Safe Quarterly Aggregation (${esc(st.year)}):</strong> Monthly cells in ${esc(st.year)} contain suppressed &lt;5 counts; displaying 4 safe quarters instead.${safeMonthYrs.length ? ` Full safe months available in:` : ''}`
                  : `<strong>Agregação Trimestral Segura (${esc(st.year)}):</strong> Meses de ${esc(st.year)} contêm células &lt;5 suprimidas; exibindo 4 trimestres seguros.${safeMonthYrs.length ? ` Meses completos seguros disponíveis em:` : ''}`)
                : curMonthMode === 'pre_pandemic'
                  ? (isEn
                    ? `<strong>Structural Pre-Pandemic Year (${esc(st.year)}):</strong> All 12 months are structural zero (before first COVID-19 case).${safeMonthYrs.length ? ` Active safe monthly years:` : ''}`
                    : `<strong>Ano Estrutural Pré-Pandemia (${esc(st.year)}):</strong> Todos os 12 meses são zero estrutural (antes do primeiro caso de COVID-19).${safeMonthYrs.length ? ` Anos ativos com meses seguros:` : ''}`)
                  : (st.year !== 'ALL'
                    ? (isEn
                      ? `<strong>Privacy Aggregation Active (${esc(st.year)}):</strong> ${esc(st.year)} contains suppressed monthly/quarterly cells — showing annual total instead.${safeMonthYrs.length ? ` Open real safe monthly series directly:` : ''}`
                      : `<strong>Agregação de Privacidade Ativa (${esc(st.year)}):</strong> ${esc(st.year)} contém células mensais/trimestrais suprimidas — exibindo total anual.${safeMonthYrs.length ? ` Abrir série mensal real segura:` : ''}`)
                    : (isEn
                      ? `<strong>Privacy Aggregation Active:</strong> All-year view aggregates to ${esc(niche.privacy_aggregation_level)} to protect small cells (&lt;5).${safeMonthYrs.length ? ` Open real safe monthly series directly:` : ''}`
                      : `<strong>Agregação de Privacidade Ativa:</strong> A visão geral agrega por ${niche.privacy_aggregation_level === 'year' ? 'ano' : 'trimestre'} para proteger pequenas células (&lt;5).${safeMonthYrs.length ? ` Abrir série mensal real segura:` : ''}`))}
            ${(curMonthMode !== 'month' && safeMonthYrs.length) ? ` <span style="display:inline-flex; flex-wrap:wrap; gap:4px; margin-left:4px;">${safeMonthYrs.map(y => `<button type="button" class="filter-btn" style="padding:2px 8px; min-height:26px; font-size:11px;" data-wave-safe-year="${y}">${y}</button>`).join('')}</span>` : ''}
          </div>
        ` : ''}

        <div style="padding:10px 12px; border:1px solid var(--border); border-radius:10px; background:var(--surface-alt); margin-bottom:12px;">
          <div class="table-wrap" style="overflow-x:auto;">${renderWaveSvg(points, activeIdx, st, isEn, esc)}</div>
          <div id="thothWaveReadout" aria-live="polite" style="margin-top:8px; font-size:12.5px; display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px;">
            <span><strong style="color:var(--thoth-yellow, #facc15);">${esc(activePt.label)}</strong>: <strong class="mono">${esc(activePt.display)}</strong> ${activePt.ciLow !== null && activePt.ciLow !== undefined ? `(${ciLbl} ${fmtD(activePt.ciLow, isEn)}–${fmtD(activePt.ciHigh, isEn)})` : ''} ${activePt.prePandemic ? (isEn ? '(Pre-pandemic structural zero)' : '(Zero estrutural pré-pandemia)') : ''}</span>
            <span class="muted">${esc((() => {
              const unitMap = isEn
                ? {
                    aih: 'Unit: AIH count (not patient)',
                    rate: 'Unit: Rate / 100k resident pop. (AIH ≠ patient)',
                    prop: 'Unit: Share % of 0–17y AIHs (AIH ≠ patient)',
                    los: 'Unit: Median stay days (DIAS_PERM; AIH ≠ patient)',
                    val_tot: 'Unit: Nominal SUS billing BRL (VAL_TOT; AIH ≠ patient)'
                  }
                : {
                    aih: 'Unidade: contagem de AIH (não paciente)',
                    rate: 'Unidade: Taxa / 100 mil hab. res. (AIH ≠ paciente)',
                    prop: 'Unidade: Participação % das AIHs 0–17a (AIH ≠ paciente)',
                    los: 'Unidade: Permanência mediana em dias (DIAS_PERM; AIH ≠ paciente)',
                    val_tot: 'Unidade: Faturamento nominal SUS em R$ (VAL_TOT; AIH ≠ paciente)'
                  };
              return unitMap[st.indicator] || (isEn ? 'Unit: AIH (not patient)' : 'Unidade: AIH (não paciente)');
            })())}${(st.indicator === 'rate' && !(points.length > 0 && points.every(p => p.rateOmitted))) ? ` · ${isEn ? 'Yellow band = 95% CI' : 'Faixa amarela = IC 95%'}` : ''}</span>
          </div>
          ${st.monthResetNotice ? `<p class="muted" style="margin:6px 0 0; font-size:11.5px; color:var(--thoth-yellow, #facc15);">${isEn ? 'Monthly scale displays AIH volume for all ages 0–17y (previous rate/age filter reset).' : 'A escala mensal exibe volume de AIHs para todas as idades 0–17a (filtro anterior de taxa/faixa redefinido).'}</p>` : ''}
        </div>

        ${renderSmallMultiples(niche, st, isEn, esc, isStudyC)}

        <div class="ws-wave-compare">
          <span class="muted">${isEn ? 'Compare 2 years (same denominator):' : 'Comparar 2 anos (mesmo denominador):'}</span>
          <div class="ws-wave-compare-pair">
            <select id="thothCmpA" aria-label="${isEn ? 'Comparison year A' : 'Ano de comparação A'}">
              ${yearsList.map(y => `<option value="${y}" ${st.cmpA === y ? 'selected' : ''}>${y}</option>`).join('')}
            </select>
            <span class="muted">vs</span>
            <select id="thothCmpB" aria-label="${isEn ? 'Comparison year B' : 'Ano de comparação B'}">
              ${yearsList.map(y => `<option value="${y}" ${st.cmpB === y ? 'selected' : ''}>${y}</option>`).join('')}
            </select>
          </div>
          <span class="mono ws-wave-compare-res"><strong>${esc(cmpText)}</strong></span>
        </div>

        <div class="ws-kpi-grid" style="margin-bottom:12px;">
          <div class="kpi-tile"><p class="kpi-lbl">${(() => { const yrLbl = st.year === 'ALL' ? (isStudyC ? '2020–2025' : (isEn ? 'All' : 'Todos')) : st.year; return isEn ? `Numerator (${yrLbl}${isAgeFiltered ? ` · ${st.age}` : ''})` : `Numerador (${yrLbl}${isAgeFiltered ? ` · ${STRATA_PT[st.age] || st.age}` : ''})`; })()}</p><p class="kpi-num mono" id="thothKpiNumerator">${esc(filteredNumeratorDisplay)}</p><p class="muted">${esc(filteredUniverseText)}</p></div>
          ${subTablesBlocked ? `
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'Proportion · Rate' : 'Proporção · Taxa'}</p><p class="muted" style="margin-top:6px; font-size:12px;">${esc(blockedMsg)}</p></div>
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'ICU · Death · Median LOS' : 'UTI · Óbito · Perm.'}</p><p class="muted" style="margin-top:6px; font-size:12px;">${esc(blockedMsg)}</p></div>
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'SUS Cost (VAL_TOT)' : 'Custo SUS (VAL_TOT)'}</p><p class="muted" style="margin-top:6px; font-size:12px;">${esc(blockedMsg)}</p></div>
          ` : `
            <div class="kpi-tile"><p class="kpi-lbl">${esc(rateTitleLbl)}</p><p class="kpi-num mono" id="thothKpiRate">${(() => {
              const propStr = slice.proportion_pct !== null && slice.proportion_pct !== undefined ? `${fmtD(slice.proportion_pct, isEn)}%` : '<5';
              let rateStr;
              if (headlineRateVal !== null && headlineRateVal !== undefined) {
                rateStr = `${fmtD(headlineRateVal, isEn)}${rateUnit}${isFullPeriodView ? (isEn ? '/yr' : '/ano') : ''}`;
              } else if (slice.total.suppressed) {
                rateStr = fmtS(slice.total.display, isEn);
              } else if (slice.structural_zero_pre_pandemic) {
                rateStr = `0${rateUnit}`;
              } else if (!isFullPeriodView && !isMocStudy) {
                rateStr = isEn ? 'Rate omitted (occ.)' : 'Taxa omitida (ocor.)';
              } else {
                rateStr = '—';
              }
              return esc(`${propStr} · ${rateStr}`);
            })()}</p><p class="muted">${esc(isFullPeriodView ? (isEn ? 'Fixed IBGE 2022 denominator · see note below' : 'Denominador IBGE 2022 fixo · ver nota abaixo') : (!isMocStudy && headlineRateVal === null ? (isEn ? 'Omitted (occurrence ≠ resident denominator)' : 'Omitida (ocorrência ≠ denom. residente)') : (isEn ? 'Fixed IBGE 2022 denominator' : 'Denominador IBGE 2022 fixo')))}</p></div>
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'ICU · Death · Median LOS' : 'UTI · Óbito · Perm.'}</p><p class="kpi-num mono">${esc(fmtS(slice.icu.yes.display, isEn))} · ${esc(fmtS(slice.death.yes.display, isEn))} · ${fmtD(slice.los.median, isEn)}d</p><p class="muted">${isEn ? 'In-hospital AIH events' : 'Eventos intra-hospitalares AIH'}</p></div>
            <div class="kpi-tile"><p class="kpi-lbl">${isEn ? 'SUS Cost (VAL_TOT · Exploratory)' : 'Custo SUS (VAL_TOT · Exploratório)'}</p>${ctx.isTech ? `<p class="kpi-num mono">${esc(fmtBrl(slice.val_tot.total_brl, isEn))}</p><p class="muted">${isEn ? `Nominal BRL (SH/SP; n=${esc(String(slice.val_tot.n_display || '—'))}/${esc(String(slice.total.display))} · ${fmtD(slice.val_tot.completeness_pct, isEn)}% filled${slice.val_tot.median_brl !== null && slice.val_tot.median_brl !== undefined ? ` · median ${esc(fmtBrl(slice.val_tot.median_brl, isEn))}` : ''} — not budget evidence)` : `BRL nominal (SH/SP; n=${esc(String(slice.val_tot.n_display || '—'))}/${esc(String(slice.total.display))} · ${fmtD(slice.val_tot.completeness_pct, isEn)}% preench.${slice.val_tot.median_brl !== null && slice.val_tot.median_brl !== undefined ? ` · mediana ${esc(fmtBrl(slice.val_tot.median_brl, isEn))}` : ''} — não é prova orçamentária)`}</p>` : `<p class="muted" style="margin-top:6px; font-size:12px;">${isEn ? 'Exploratory technical only (nominal billing, incomplete fields — omitted from executive budget view).' : 'Apenas técnico exploratório (faturamento nominal, campos incompletos — omitido da visão executiva).'}</p>`}</div>
          `}
        </div>
        ${!subTablesBlocked ? `<p class="muted" style="margin:-6px 0 12px; font-size:11.5px; line-height:1.5;">${esc(cumWarning + ciLine + rateSubDenominator)}</p>` : ''}

        ${subTablesBlocked ? `
          <div class="ws-thoth-guardrail" style="margin-bottom:12px;">
            <strong>${isEn ? 'Filter Contract Active:' : 'Contrato de Filtro Ativo:'}</strong> ${esc(blockedMsg)}
          </div>
        ` : `
          <div class="grid-2" style="margin-bottom:12px; align-items:start;">
            <div class="subcard">
              <h4 style="margin:0 0 8px; font-size:13px;">${(() => { const fYrLbl = st.year === 'ALL' ? (isStudyC ? '2020–2025' : (isEn ? 'All' : 'Todos')) : st.year; return isEn ? `Sex & Residence→Occurrence Flow (${fYrLbl})` : `Sexo & Fluxo Residência→Ocorrência (${fYrLbl})`; })()}</h4>
              <div class="table-wrap hscroll-scroller">
              <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
                <tbody>
                  <tr><td style="padding:4px 6px;">${isEn ? 'Male / Female / Unknown' : 'Masculino / Feminino / Ignorado'}</td><td class="mono num-nowrap" style="text-align:right; padding:4px 6px;">${esc(fmtS(slice.sex.male.display, isEn))} / ${esc(fmtS(slice.sex.female.display, isEn))} / ${esc(fmtS(slice.sex.unknown.display, isEn))}</td></tr>
                  <tr><td style="padding:4px 6px;">${isEn ? 'Same Municipality' : 'Mesmo Município'}</td><td class="mono num-nowrap" style="text-align:right; padding:4px 6px;">${flowBothSuppressed ? (isEn ? 'Aggregated (complementary suppression <5)' : 'Agregado (supressão complementar <5)') : esc(fmtS(slice.flow.same_mun.display, isEn))}</td></tr>
                  <tr><td style="padding:4px 6px;">${isEn ? 'Different Municipality' : 'Outro Município'}</td><td class="mono num-nowrap" style="text-align:right; padding:4px 6px;">${flowBothSuppressed ? (isEn ? 'Suppressed (<5)' : 'Suprimido (<5)') : esc(fmtS(slice.flow.diff_mun.display, isEn))}</td></tr>
                </tbody>
              </table>
              </div>
              <p class="muted" style="margin:10px 0 0; font-size:11.5px; line-height:1.5;">
                ${isEn
                  ? 'Reading note: same vs. different municipality compares residence against hospital location. Race/color alongside describes AIHs with recorded values only — no race-specific population denominator is applied.'
                  : 'Nota de leitura: mesmo vs. outro município compara residência com o local do hospital. Ao lado, raça/cor descreve apenas AIHs com preenchimento — sem denominador populacional por raça/cor.'}
              </p>
            </div>
            <div class="subcard">
              <h4 style="margin:0 0 8px; font-size:13px;">${isEn ? `Recorded Race/Color (${racaPeriodTag} · ${racaCompDisplay})` : `Raça/Cor Registrada (${racaPeriodTag} · ${racaCompDisplay})`}</h4>
              <div class="table-wrap hscroll-scroller">
              <table class="data-table" style="width:100%; min-width:300px; border-collapse:collapse; font-size:12px;">
                <thead><tr><th style="text-align:left; padding:3px 6px;">${isEn ? 'Category' : 'Categoria'}</th><th class="num-nowrap" style="text-align:right; padding:3px 6px;">AIHs</th><th class="num-nowrap" style="text-align:right; padding:3px 6px;">${isEn ? '% Total' : '% Total'}</th><th class="num-nowrap" style="text-align:right; padding:3px 6px;">${isEn ? '% Known' : '% Conhec.'}</th></tr></thead>
                <tbody>
                  ${Object.entries(racaMap).map(([rk, rv]) => {
                    const isMiss = rk === 'Missing/Unknown';
                    const pctTot = (!rv.suppressed && rv.count !== null && racaTotalCount > 0) ? `${fmtD(((rv.count / racaTotalCount) * 100).toFixed(1), isEn)}%` : (rv.suppressed ? fmtS(rv.display, isEn) : '—');
                    const missCell = racaMap['Missing/Unknown'];
                    const pctKnown = isMiss ? '—' : ((!rv.suppressed && rv.count !== null && racaKnownDenom > 0 && missCell && !missCell.suppressed) ? `${fmtD(((rv.count / racaKnownDenom) * 100).toFixed(1), isEn)}%` : (rv.suppressed ? fmtS(rv.display, isEn) : '—'));
                    return `<tr><td style="padding:3px 6px; white-space:nowrap;">${esc(isEn ? rk : (RACA_PT[rk] || rk))}</td><td class="mono num-nowrap" style="text-align:right; padding:3px 6px;">${esc(fmtS(rv.display, isEn))}</td><td class="mono num-nowrap" style="text-align:right; padding:3px 6px;">${esc(pctTot)}</td><td class="mono num-nowrap" style="text-align:right; padding:3px 6px;">${esc(pctKnown)}</td></tr>`;
                  }).join('')}
                </tbody>
              </table>
              </div>
              <p class="muted" style="margin:8px 0 0; font-size:11px; line-height:1.45;">
                ${isEn
                  ? 'Disjoint safe aggregation applied (RACACOR.CNV, 03=Brown/04=Yellow) so all published cells are ≥5 without annual sparsity leaks.'
                  : 'Agregação disjunta segura aplicada (RACACOR.CNV, 03=Parda/04=Amarela) para manter todas as células publicadas ≥5 sem vazamentos anuais.'}
              </p>
            </div>
          </div>
        `}

        <details class="subcard" style="margin-bottom:12px;">
          <summary style="cursor:pointer; font-weight:700; font-size:12.5px;">${isEn ? `Equivalent Accessible Wave Table (${points.length} ${points.length === 1 ? 'period' : 'periods'})` : `Tabela Acessível Equivalente da Onda (${points.length} ${points.length === 1 ? 'período' : 'períodos'})`}</summary>
          <div class="table-wrap hscroll-scroller" style="overflow-x:auto; margin-top:8px;">
            <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
              <thead><tr><th style="text-align:left; padding:4px 6px;">${isEn ? 'Period' : 'Período'}</th><th style="text-align:right; padding:4px 6px;">${esc(indLabels[st.indicator])}</th>${st.indicator === 'rate' ? `<th style="text-align:right; padding:4px 6px;">${esc(ciLbl)}</th><th style="text-align:left; padding:4px 6px;">${isEn ? 'Denominator' : 'Denominador'}</th>` : ''}<th style="text-align:left; padding:4px 6px;">${isEn ? 'Status' : 'Estado'}</th></tr></thead>
              <tbody>
                ${points.map(p => `<tr><td class="mono" style="padding:4px 6px;">${esc(p.label)}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(p.display)}</td>${st.indicator === 'rate' ? `<td class="mono" style="text-align:right; padding:4px 6px;">${p.ciLow !== null && p.ciLow !== undefined ? `${fmtD(p.ciLow, isEn)}–${fmtD(p.ciHigh, isEn)}` : '—'}</td><td style="padding:4px 6px;">IBGE 2022 (${esc(popStr)})</td>` : ''}<td style="padding:4px 6px;">${p.suppressed ? (isEn ? 'Suppressed (<5/comp.)' : 'Suprimido (<5/comp.)') : (p.rateOmitted ? (isEn ? 'Omitted (occurrence basis)' : 'Omitida (base ocorrência)') : (p.prePandemic ? (isEn ? 'Pre-pandemic (0)' : 'Pré-pandemia (0)') : (isEn ? 'Available' : 'Disponível')))}</td></tr>`).join('')}
              </tbody>
            </table>
          </div>
        </details>

        ${(() => {
          const rxo = niche.residence_x_occurrence;
          if (!rxo) return '';
          const fmtDiff = (cell) => {
            if (!cell) return '—';
            if (cell.suppressed || cell.count === null || cell.count === undefined) return fmtS(cell.display, isEn);
            return `${Number(cell.count) > 0 ? '+' : ''}${fmtS(cell.display, isEn)}`;
          };
          const fmtDiffPct = (val) => {
            if (val === null || val === undefined) return '—';
            return `${Number(val) > 0 ? '+' : ''}${fmtD(val, isEn)}%`;
          };
          const fmtUfKey = (k) => {
            const m = /^other_(\d+)_ufs_lt5_grouped$/i.exec(String(k));
            if (m) return isEn ? `other ${m[1]} UFs (<5 grouped)` : `outras ${m[1]} UFs (<5 agrupadas)`;
            return String(k).replace(/_/g, ' ');
          };
          if (studyId === 'study_a_pediatric_mh') {
            return `
              <div class="subcard" style="margin-bottom:12px;">
                <div style="display:flex; flex-wrap:wrap; justify-content:space-between; gap:6px; align-items:center; margin-bottom:6px;">
                  <h4 style="margin:0; font-size:13.5px;">${isEn ? 'Residence × Occurrence (Montes Claros · MUNIC_RES vs. MUNIC_MOV)' : 'Residência × Ocorrência (Montes Claros · MUNIC_RES vs. MUNIC_MOV)'}</h4>
                  <span class="badge badge-cyan">${isEn ? 'Completeness' : 'Completude'} ${rxo.munic_res_completeness_pct === null || rxo.munic_res_completeness_pct === undefined ? '—' : `${fmtD(rxo.munic_res_completeness_pct, isEn)}%`}</span>
                </div>
                <p class="muted" style="margin:0 0 8px; font-size:11.5px;">${esc(isEn ? rxo.cross_surface_note_en : rxo.cross_surface_note_pt)}</p>
                <div class="table-wrap hscroll-scroller" style="overflow-x:auto;">
                  <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
                    <thead><tr><th style="text-align:left; padding:4px 6px;">${isEn ? 'Definition' : 'Definição'}</th><th style="text-align:right; padding:4px 6px;">AIHs</th><th style="text-align:left; padding:4px 6px;">${isEn ? 'Note' : 'Observação'}</th></tr></thead>
                    <tbody>
                      <tr><td style="padding:4px 6px;">${isEn ? 'Montes Claros residents treated in MG (A_RES)' : 'Residentes de Montes Claros tratados em MG (A_RES)'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(rxo.resident_total.display, isEn))}</td><td style="padding:4px 6px;">${isEn ? 'Rate numerator ÷ 97,905 (IBGE 2022 fixed)' : 'Numerador da taxa ÷ 97.905 (IBGE 2022 fixo)'}</td></tr>
                      <tr><td style="padding:4px 6px;">${isEn ? 'Occurred in Montes Claros hospitals (A_OCC, MUNIC_MOV=314330)' : 'Ocorridas em hospitais de Montes Claros (A_OCC, MUNIC_MOV=314330)'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(rxo.occurrence_total.display, isEn))}</td><td style="padding:4px 6px;">${isEn ? 'Occurrence count only (no resident rate)' : 'Contagem de ocorrência (sem taxa residente)'}</td></tr>
                      <tr><td style="padding:4px 6px;">${isEn ? 'Difference (occurrence − residence)' : 'Diferença (ocorrência − residência)'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtDiff(rxo.diff_occ_minus_res))} (${esc(fmtDiffPct(rxo.diff_pct_vs_res))})</td><td style="padding:4px 6px;">${isEn ? 'A_OCC breakdown suppressed (<5 cross-surface guard)' : 'Subdivisão A_OCC suprimida (proteção cruzada <5)'}</td></tr>
                      <tr><td style="padding:4px 6px;">${isEn ? 'Other UF · Unknown/invalid MUNIC_RES' : 'Outras UFs · MUNIC_RES ignorada/inválida'}</td><td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(rxo.occurrence_other_UF.display, isEn))} · ${esc(fmtS(rxo.occurrence_unknown_or_invalid.display, isEn))}</td><td style="padding:4px 6px;">${isEn ? 'Masked as <5 (0–4, zero included beside suppressed cells)' : 'Mascarado como <5 (0–4, zero incluído junto a células suprimidas)'}</td></tr>
                    </tbody>
                  </table>
                </div>
              </div>
            `;
          }
          const bands = rxo.by_safe_period || [];
          const ufMap = rxo.other_uf_origin_safe || {};
          const ufKeys = Object.keys(ufMap);
          return `
            <div class="subcard" style="margin-bottom:12px;">
              <div style="display:flex; flex-wrap:wrap; justify-content:space-between; gap:6px; align-items:center; margin-bottom:6px;">
                <h4 style="margin:0; font-size:13.5px;">${isEn ? 'Residence × Occurrence (MG Residents Treated in MG vs. Occurrence in MG)' : 'Residência × Ocorrência (Residentes de MG Tratados em MG vs. Ocorrência em MG)'}</h4>
                <span class="badge badge-cyan">${isEn ? 'MUNIC_RES Completeness' : 'Completude MUNIC_RES'}: ${fmtD(rxo.munic_res_completeness_pct, isEn)}%</span>
              </div>
              <p class="muted" style="margin:0 0 8px; font-size:11.5px;">
                ${esc(isEn ? rxo.single_year_disclosure_note_en : rxo.single_year_disclosure_note_pt)}
                <strong>${esc(isEn ? ' Limitation:' : ' Limitação:')}</strong> ${esc(isEn ? rxo.labels.limitation_outside_mg.en : rxo.labels.limitation_outside_mg.pt)}
              </p>
              <div class="table-wrap hscroll-scroller" style="overflow-x:auto;">
                <table class="data-table" style="width:100%; border-collapse:collapse; font-size:12px;">
                  <thead>
                    <tr>
                      <th style="text-align:left; padding:4px 6px;">${isEn ? 'Period' : 'Período'}</th>
                      <th style="text-align:right; padding:4px 6px;">${isEn ? 'Occurrence in MG' : 'Ocorrência em MG'}</th>
                      <th style="text-align:right; padding:4px 6px;">${isEn ? 'MG residents treated in MG' : 'Residentes MG em MG'}</th>
                      <th style="text-align:right; padding:4px 6px;">${isEn ? 'Other UFs' : 'Outras UFs'}</th>
                      <th style="text-align:right; padding:4px 6px;">${isEn ? 'Unknown/inv.' : 'Ign./inv.'}</th>
                      <th style="text-align:right; padding:4px 6px;">${isEn ? 'Diff. (Occ − Res)' : 'Dif. (Ocor − Res)'}</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr style="font-weight:700;">
                      <td class="mono" style="padding:4px 6px;">${isEn ? 'Total' : 'Total'}</td>
                      <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(rxo.occurrence_total.display, isEn))}</td>
                      <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(rxo.resident_MG.display, isEn))}</td>
                      <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(rxo.resident_other_UF.display, isEn))}</td>
                      <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(rxo.residence_unknown_or_invalid.display, isEn))}</td>
                      <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtDiff(rxo.diff_occ_minus_res))} (${esc(fmtDiffPct(rxo.diff_pct_vs_res))})</td>
                    </tr>
                    ${bands.map(b => `
                      <tr>
                        <td class="mono" style="padding:4px 6px;">${esc(b.period)}</td>
                        <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(b.occurrence_total.display, isEn))}</td>
                        <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(b.resident_MG.display, isEn))}</td>
                        <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(b.resident_other_UF.display, isEn))}</td>
                        <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtS(b.residence_unknown_or_invalid.display, isEn))}</td>
                        <td class="mono" style="text-align:right; padding:4px 6px;">${esc(fmtDiff(b.diff_occ_minus_res))} (${esc(fmtDiffPct(b.diff_pct_vs_res))})</td>
                      </tr>
                    `).join('')}
                  </tbody>
                </table>
              </div>
              ${ufKeys.length ? `<p class="muted" style="margin:6px 0 0; font-size:11.5px;"><strong>${isEn ? 'Other-UF origin (≥5 only, <5 grouped):' : 'UF de origem (apenas ≥5; <5 agrupadas):'}</strong> ${ufKeys.map(k => `${esc(fmtUfKey(k))}=${esc(fmtS(ufMap[k].display, isEn))}`).join(' · ')}</p>` : ''}
            </div>
          `;
        })()}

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
                    <div style="display:flex; justify-content:space-between; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:4px;">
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
        const hadFilter = st.indicator !== 'aih' || st.age !== 'ALL';
        st.scale = btn.dataset.waveScale;
        if (st.scale === 'month') {
          st.indicator = 'aih';
          st.age = 'ALL';
          st.monthResetNotice = hadFilter;
        } else if (st.scale === 'full') {
          st.year = 'ALL';
          st.monthFrom = '01';
          st.monthTo = '12';
          st.monthResetNotice = false;
        } else {
          st.monthResetNotice = false;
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

    root.querySelectorAll('[data-wave-safe-year]').forEach(btn => {
      btn.addEventListener('click', () => {
        st.scale = 'month';
        st.year = btn.dataset.waveSafeYear;
        st.indicator = 'aih';
        st.age = 'ALL';
        st.monthFrom = '01';
        st.monthTo = '12';
        st.playIdx = 0;
        st.playing = false;
        if (playTimer) { clearInterval(playTimer); playTimer = null; }
        syncUrl(st);
        rerenderFn();
      });
    });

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
    if (cmpA) cmpA.addEventListener('change', () => { st.cmpA = cmpA.value; syncUrl(st); rerenderFn(); });
    if (cmpB) cmpB.addEventListener('change', () => { st.cmpB = cmpB.value; syncUrl(st); rerenderFn(); });

    const resetBtn = root.querySelector('[data-wave-reset]');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        st.scale = 'year';
        st.year = 'ALL';
        st.age = 'ALL';
        st.monthFrom = '01';
        st.monthTo = '12';
        st.indicator = 'aih';
        st.monthResetNotice = false;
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
          const pts = buildPoints(global.THOTH_WAVES_2015_2025.niches[studyId], st, Boolean(st.lastIsEn));
          playTimer = setInterval(() => {
            if (!document.getElementById('thothWaveExplorer')) {
              clearInterval(playTimer); playTimer = null; st.playing = false; return;
            }
            st.playIdx = (st.playIdx + 1) % Math.max(1, pts.length);
            const wasPlayFocused = document.activeElement && document.activeElement.id === 'thothWavePlayBtn';
            rerenderFn();
            if (wasPlayFocused) {
              const nb = document.getElementById('thothWavePlayBtn');
              if (nb) nb.focus();
            }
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
        const rows = [
          'period,indicator,basis,numeric_value,value_display,ci95_low,ci95_high,suppressed,denominator_scope,suppression_rule,extraction_ref,version',
        ];
        const denomStr = studyId === 'study_a_pediatric_mh' ? 'IBGE_2022_MOC_97905' : 'IBGE_2022_MG_4517400';
        const relVer = (global.PROJECT_PROFILE_CONFIG && global.PROJECT_PROFILE_CONFIG.releaseVersion) || 'v5.7.1';
        pts.forEach(p => {
          const basisStr = studyId === 'study_a_pediatric_mh'
            ? 'resident_MOC_treated_in_MG'
            : (p.rateOmitted ? 'omitted_occurrence_series' : 'occurrence_in_MG');
          const numVal = (!p.suppressed && p.count !== null && p.count !== undefined) ? String(p.count) : '';
          const ciL = (p.ciLow !== null && p.ciLow !== undefined) ? String(p.ciLow) : '';
          const ciH = (p.ciHigh !== null && p.ciHigh !== undefined) ? String(p.ciHigh) : '';
          rows.push(`"${p.label}","${st.indicator}","${basisStr}","${numVal}","${String(p.display).replace(/"/g, '""')}","${ciL}","${ciH}",${p.suppressed},"${denomStr}","lt5_includes_zero=true (0..4=<5_beside_suppression; supr.=complementary_protection; full_[0,4]_interval_M1_M2; N/A=missing)","2026-12-13_to_2026-12-22","${relVer}"`);
        });
        const blob = new Blob([rows.join('\n') + '\n'], { type: 'text/csv;charset=utf-8;' });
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
