/**
 * Safe Aggregated ICD-10 / Competency Search for Niche A (LGPD Art. 14 · ECA · R1–R5).
 * Searches ONLY pre-masked public aggregates (categories_3char, specific_codes,
 * blocks_summary, yearly_series, monthly_series, and isolated surveillance totals).
 * Never touches row-level records, never leaks 1–4 cells, and never classifies
 * X60–X84 / Y10–Y34 / T36–T50 under Chapter V.
 */
(function (global) {
  'use strict';

  function matchIcdRange(prefix, lo, hi, qStr) {
    const up = String(qStr || '').toUpperCase();
    const escPref = String(prefix).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const rngRe = new RegExp(`\\b${escPref}(\\d{2})(?:\\.\\d)?\\s*[-–—]\\s*(?:${escPref})?(\\d{2})(?:\\.\\d)?\\b`, 'g');
    let rm;
    while ((rm = rngRe.exec(up)) !== null) {
      const a = Number(rm[1]);
      const b = Number(rm[2]);
      const qLo = Math.min(a, b);
      const qHi = Math.max(a, b);
      if (Math.max(qLo, lo) <= Math.min(qHi, hi)) return true;
    }
    const tokRe = new RegExp(`\\b${escPref}(\\d{1,2})(?:\\.?\\d)?\\b`, 'g');
    let tm;
    while ((tm = tokRe.exec(up)) !== null) {
      if (tm[1].length === 1) {
        const pLo = Number(tm[1]) * 10;
        const pHi = pLo + 9;
        if (Math.max(pLo, lo) <= Math.min(pHi, hi)) return true;
      } else {
        const n = Number(tm[1]);
        if (n >= lo && n <= hi) return true;
      }
    }
    return false;
  }

  function cidMatchesSubgroup(sgKey, q) {
    if (!q) return true;
    // X60–X84, Y10–Y34 and T36–T50 belong to Chapters XX/XIX, NEVER Chapter V mental_behavioral_disorders
    if (matchIcdRange('F', 32, 33, q) || /depressiv/i.test(q)) {
      if (sgKey === 'depressive_episodes') return true;
    }
    if (matchIcdRange('F', 30, 31, q) || matchIcdRange('F', 34, 39, q) || /mood|humor|afect|afetiv/i.test(q)) {
      if (sgKey === 'mood_disorders') return true;
    }
    if (/\bf3\b/i.test(q) && (sgKey === 'depressive_episodes' || sgKey === 'mood_disorders')) return true;
    if (matchIcdRange('F', 0, 29, q) || matchIcdRange('F', 40, 99, q)) {
      if (sgKey === 'mental_behavioral_disorders') return true;
    }
    return false;
  }

  function cidMatchesBlock(blockCode, q, foldStr) {
    if (!q) return true;
    const b = String(blockCode || '').toUpperCase();
    if (foldStr(b).includes(q)) return true;
    if (/depressiv/i.test(q) && b === 'F30-F39') return true;
    const rng = b.match(/^F(\d{2})(?:-F(\d{2}))?$/);
    if (!rng) return false;
    const lo = Number(rng[1]);
    const hi = rng[2] ? Number(rng[2]) : lo;
    return matchIcdRange('F', lo, hi, q);
  }

  function buildSafeAggSearchHtml(opts) {
    const rawQuery = opts.query;
    const snap = opts.snap || {};
    const isEn = Boolean(opts.isEn);
    const esc = opts.escapeHtml;
    const foldStr = opts.foldStr;
    const isSupVal = opts.isSupVal;
    const fmtPct = opts.fmtPct;

    const qt = String(rawQuery || '').trim();
    if (!qt) return '';
    const ql = foldStr(qt);
    const qUp = ql.toUpperCase();

    const histObj = (snap.historical_analytics && typeof snap.historical_analytics === 'object') ? snap.historical_analytics : {};
    const hhObj = histObj.highlights_historical || {};
    const rankObj = hhObj.overall_chapter_v_ranking || {};
    const cats3 = Array.isArray(rankObj.categories_3char) ? rankObj.categories_3char : [];
    const specs4 = Array.isArray(rankObj.specific_codes) ? rankObj.specific_codes : [];
    const yrList = Array.isArray(histObj.yearly_series) ? histObj.yearly_series : [];
    const annObj = (snap.annual_analytics && typeof snap.annual_analytics === 'object') ? snap.annual_analytics : {};
    const moList = Array.isArray(annObj.monthly_series) ? annObj.monthly_series : [];
    const semBlocks = ((histObj.epidemiological_historical || {}).cid10_semantic || {}).blocks_summary || [];

    const fmtAgg = (v) => {
      if (isSupVal(v)) return isEn ? 'suppr.' : 'supr.';
      if (typeof v === 'number') return v.toLocaleString(isEn ? 'en-US' : 'pt-BR');
      return esc(String(v ?? '—'));
    };

    const cards = [];
    const isYearTok = /^\d{4}$/.test(ql);
    const isCompTok = /^\d{4}-\d{2}$/.test(ql);
    const annYr = esc(String(annObj.year || ''));
    if (isYearTok || isCompTok) {
      moList.filter(m => String(m.competency || '').startsWith(ql)).forEach(m => {
        const mYr = annYr || esc(String(m.competency || '').slice(0, 4));
        cards.push(
          `<div class="epi-agg-chip"><strong class="mono">${esc(m.competency)}</strong> · ${isEn ? `${mYr} monthly cohort (MOC)` : `Coorte mensal ${mYr} (MOC)`}`
          + `<br><span class="muted">${isEn ? 'Accepted' : 'Aceitas'}: <strong>${fmtAgg(m.accepted_aihs)}</strong> · Cap. V: <strong>${fmtAgg(m.chapter_v_aihs)}</strong> · F32–F33: <strong>${fmtAgg(m.depressive_episodes)}</strong> · X60–X84: <strong>${fmtAgg(m.self_harm_x60_x84)}</strong></span></div>`
        );
      });
      yrList.filter(y => String(y.year) === ql || (isCompTok && String(y.year) === ql.slice(0, 4))).forEach(y => {
        cards.push(
          `<div class="epi-agg-chip"><strong class="mono">${esc(String(y.year))}</strong> · ${isEn ? 'Annual series (2015–2025, MOC)' : 'Série anual (2015–2025, MOC)'}`
          + `<br><span class="muted">${isEn ? 'Accepted' : 'Aceitas'}: <strong>${fmtAgg(y.accepted_aihs)}</strong> · Cap. V: <strong>${fmtAgg(y.chapter_v_aihs)}</strong> · F32–F33: <strong>${fmtAgg(y.depressive_episodes)}</strong> · X60–X84: <strong>${fmtAgg(y.self_harm_x60_x84)}</strong></span></div>`
        );
      });
    }

    if (matchIcdRange('X', 60, 84, qUp) || /autoprov|self.?harm|les[aã]o/i.test(ql)) {
      const xhTot = ((histObj.epidemiological_historical || {}).self_harm_x60_x84 || {}).total_self_harm_aihs;
      cards.push(
        `<div class="epi-agg-chip"><strong class="mono">X60–X84</strong> · ${isEn ? 'Chapter XX (ISOLATED from Cap. V)' : 'Capítulo XX (ISOLADO do Cap. V)'}`
        + `<br><span class="muted">2015–2025 (MOC): <strong>${fmtAgg(xhTot)} AIHs</strong> (${isEn ? 'Group B — never equated to suicide attempts' : 'Grupo B — ≠ tentativa de suicídio'}).</span></div>`
      );
    }
    if (matchIcdRange('Y', 10, 34, qUp) || /indetermin/i.test(ql)) {
      const yTot = (((histObj.epidemiological_historical || {}).secondary_surveillance || {}).undetermined_intent_y10_y34 || {}).total_aihs;
      cards.push(
        `<div class="epi-agg-chip"><strong class="mono">Y10–Y34</strong> · ${isEn ? 'Undetermined intent (ISOLATED)' : 'Intenção indeterminada (ISOLADO)'}`
        + `<br><span class="muted">2015–2025 (MOC): <strong>${fmtAgg(yTot)} AIHs</strong>.</span></div>`
      );
    }
    if (matchIcdRange('T', 36, 50, qUp) || /intoxic|poison/i.test(ql)) {
      const tTot = (((histObj.epidemiological_historical || {}).secondary_surveillance || {}).drug_poisoning_t36_t50 || {}).total_aihs;
      cards.push(
        `<div class="epi-agg-chip"><strong class="mono">T36–T50</strong> · ${isEn ? 'Drug poisoning (Chapter XIX, ISOLATED)' : 'Intoxicação medicamentosa (Cap. XIX, ISOLADO)'}`
        + `<br><span class="muted">2015–2025 (MOC): <strong>${fmtAgg(tTot)} AIHs</strong>.</span></div>`
      );
    }
    if (/\b(t63\.?\d?|x22\.?\d?)\b|escorp|scorp/i.test(ql)) {
      cards.push(
        `<div class="epi-agg-chip"><strong class="mono">T63.2 / X22</strong> · ${isEn ? 'Niche B Scope (MG)' : 'Escopo Nicho B (MG)'}`
        + `<br><span class="muted">${isEn ? 'This view covers Niche A (Montes Claros Cap. V). ' : 'Esta tela cobre o Nicho A (Montes Claros Cap. V). '}<a href="#research/niche-scorpionism" style="color:var(--link-accent);">${isEn ? 'Open Niche B — Scorpionism →' : 'Abrir Nicho B — Escorpionismo →'}</a></span></div>`
      );
    }
    if (/\b(b34\.?\d?|u07\.?\d?)\b|covid/i.test(ql)) {
      cards.push(
        `<div class="epi-agg-chip"><strong class="mono">B34.2 / U07</strong> · ${isEn ? 'Niche C Scope (MG)' : 'Escopo Nicho C (MG)'}`
        + `<br><span class="muted">${isEn ? 'This view covers Niche A (Montes Claros Cap. V). ' : 'Esta tela cobre o Nicho A (Montes Claros Cap. V). '}<a href="#research/niche-covid19" style="color:var(--link-accent);">${isEn ? 'Open Niche C — COVID-19 →' : 'Abrir Nicho C — COVID-19 →'}</a></span></div>`
      );
    }

    const qlNoDot = ql.replace(/\./g, '');
    cats3.filter(c => foldStr(`${c.code} ${c.descEn} ${c.descPt}`).includes(ql) || foldStr(c.code).includes(qlNoDot)).slice(0, 8).forEach(c => {
      cards.push(
        `<div class="epi-agg-chip"><strong class="mono">${esc(c.code)}</strong> · ${esc(isEn ? c.descEn : c.descPt)}`
        + `<br><span class="muted">2015–2025: <strong>${fmtAgg(c.count)} AIHs</strong> (${esc(isSupVal(c.count) ? (isEn ? 'suppr.' : 'supr.') : fmtPct(c.pct))})</span></div>`
      );
    });
    specs4.filter(c => foldStr(`${c.code} ${c.descEn} ${c.descPt}`).includes(ql) || foldStr(c.code).includes(qlNoDot)).slice(0, 8).forEach(c => {
      cards.push(
        `<div class="epi-agg-chip"><strong class="mono">${esc(c.code)}</strong> · ${esc(isEn ? c.descEn : c.descPt)}`
        + `<br><span class="muted">2015–2025: <strong>${fmtAgg(c.count)} AIHs</strong> (${esc(isSupVal(c.count) ? (isEn ? 'suppr.' : 'supr.') : fmtPct(c.pct))})</span></div>`
      );
    });
    semBlocks.filter(b => cidMatchesBlock(b.block, ql, foldStr) || foldStr(`${b.labelEn} ${b.labelPt}`).includes(ql)).slice(0, 4).forEach(b => {
      const bTot = (b.public_total && typeof b.public_total === 'object') ? b.public_total.display : b.total;
      cards.push(
        `<div class="epi-agg-chip"><strong class="mono">${esc(b.block)}</strong> · ${esc(isEn ? b.labelEn : b.labelPt)}`
        + `<br><span class="muted">2015–2025: <strong>${fmtAgg(bTot)} AIHs</strong></span></div>`
      );
    });

    const heading = isEn
      ? `Safe Aggregated Summary for "${esc(qt)}" (${cards.length} ${cards.length === 1 ? 'hit' : 'hits'})`
      : `Resumo Agregado Seguro para "${esc(qt)}" (${cards.length} ${cards.length === 1 ? 'resultado' : 'resultados'})`;
    const body = cards.length
      ? `<div class="epi-agg-grid">${cards.join('')}</div>`
      : `<p class="muted" style="margin:6px 0 0; font-size:12px;">${isEn ? `No safe public aggregate matched "${esc(qt)}" in Niche A (try F32, F20, F33, X60–X84, Y10–Y34, T36–T50, 2024, 2024-01, T63 or B34).` : `Nenhum agregado público seguro correspondeu a "${esc(qt)}" no Nicho A (tente F32, F20, F33, X60–X84, Y10–Y34, T36–T50, 2024, 2024-01, T63 ou B34).`}</p>`;

    return `
      <div class="epi-agg-results" role="region" aria-label="${isEn ? 'Safe aggregated search results' : 'Resultados agregados seguros da busca'}">
        <div style="display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; align-items:center;">
          <strong style="font-size:12.5px;">${heading}</strong>
          <span class="badge badge-success mono">&lt;5 ${isEn ? 'PROTECTED' : 'PROTEGIDO'}</span>
        </div>
        ${body}
      </div>`;
  }

  global.EPI_SAFE_SEARCH = {
    matchIcdRange,
    cidMatchesSubgroup,
    cidMatchesBlock,
    buildSafeAggSearchHtml
  };
})(window);
