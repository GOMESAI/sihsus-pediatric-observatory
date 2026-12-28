/* ==========================================================================
   International Health & Pathology SVG Symbols + Verified Niche Metadata
   CSP-safe inline SVG (zero external URLs/GIFs), Dark/Light adaptive, Apache-2.0
   Respects prefers-reduced-motion: reduce via CSS keyframes in workspace.css
   ========================================================================== */
(function (global) {
  'use strict';

  function svgWrap(inner, size, cls, label) {
    const px = Number(size) || 40;
    const extraCls = cls ? ` ${cls}` : '';
    const safeLabel = String(label || 'icon').replace(/"/g, '&quot;');
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="${px}" height="${px}" class="niche-svg${extraCls}" role="img" aria-label="${safeLabel}" fill="none" stroke-linecap="round" stroke-linejoin="round">${inner}</svg>`;
  }

  let _covSeq = 0;

  const NICHE_ICONS = {
    mentalHealth(size, cls) {
      return svgWrap(
        `<circle cx="24" cy="24" r="21" stroke="currentColor" stroke-opacity="0.16" stroke-width="1.2"/>` +
        /* Anatomical left & right cerebral hemispheres with gyri/sulci folds */
        `<path d="M23.2 10.5c-4.2 0-7.5 2.2-8.4 5.2-1.8.8-2.8 2.6-2.4 4.7-.9 1.3-.8 3.2.3 4.4.4 2.8 2.7 4.9 5.6 5.1 1.1 1.1 2.9 1.4 4.9 1.1V10.5z" stroke="currentColor" stroke-width="1.7"/>` +
        `<path d="M24.8 10.5c4.2 0 7.5 2.2 8.4 5.2 1.8.8 2.8 2.6 2.4 4.7.9 1.3.8 3.2-.3 4.4-.4 2.8-2.7 4.9-5.6 5.1-1.1 1.1-2.9 1.4-4.9 1.1V10.5z" stroke="currentColor" stroke-width="1.7"/>` +
        /* Cortical sulci & cerebellum/brainstem */
        `<path d="M16.5 16.5c1.8.4 2.8 1.6 2.5 3.1M15 22.5c2-.5 3.5.4 4 2M31.5 16.5c-1.8.4-2.8 1.6-2.5 3.1M33 22.5c-2-.5-3.5.4-4 2" stroke="currentColor" stroke-opacity="0.55" stroke-width="1.2"/>` +
        `<path d="M20.5 31.2c1 2.4 2 4.3 3.5 4.3s2.5-1.9 3.5-4.3" stroke="currentColor" stroke-opacity="0.7" stroke-width="1.5"/>` +
        /* Traveling synaptic electrical impulses across hemispheres */
        `<path d="M15.5 19.5c3.5-2.5 6.5 1.5 8.5 1.5s5-4 8.5-1.5" stroke="currentColor" stroke-width="1.8" class="ico-synapse-flow"/>` +
        `<path d="M16.5 26.5c3 1.8 5.5-2 7.5-2s4.5 3.8 7.5 2" stroke="currentColor" stroke-width="1.6" class="ico-synapse-flow delay-1"/>` +
        `<circle cx="17" cy="18.5" r="1.6" fill="currentColor" class="ico-pulse-node"/>` +
        `<circle cx="24" cy="21" r="1.8" fill="currentColor" class="ico-pulse-node delay-1"/>` +
        `<circle cx="31" cy="18.5" r="1.6" fill="currentColor" class="ico-pulse-node delay-2"/>` +
        `<circle cx="29.5" cy="26.5" r="1.5" fill="currentColor" class="ico-pulse-node delay-1"/>`,
        size, cls, 'Mental Health ICD-10 Chapter V'
      );
    },

    scorpionism(size, cls) {
      return svgWrap(
        `<path d="M24 5L42 38H6L24 5z" stroke="currentColor" stroke-opacity="0.2" stroke-width="1.3" class="ico-amber-sweep"/>` +
        /* Articulated curved metasoma tail + telson/stinger animated as one unit */
        `<g class="ico-scorpion-tail">` +
          `<path d="M24 31c1.2-3.5 4.8-5.5 7.4-8.2 2.4-2.5 3.5-5.8 2.4-9-1-2.5-3.6-3.6-5.8-2.4-1.3.7-1.8 2.1-1.1 3.4" stroke="currentColor" stroke-width="2.2"/>` +
          `<path d="M26.9 14.8l-1.9 2.1" stroke="currentColor" stroke-width="1.9"/>` +
          `<circle cx="25" cy="16.9" r="1.4" fill="currentColor" class="ico-pulse-node"/>` +
        `</g>` +
        /* Cephalothorax & segmented mesosoma body */
        `<ellipse cx="23.5" cy="30.5" rx="3.8" ry="6.2" stroke="currentColor" stroke-width="1.9"/>` +
        `<path d="M20.4 27.5h6.2M20.1 30.5h6.8M20.6 33.5h5.8" stroke="currentColor" stroke-opacity="0.65" stroke-width="1.2"/>` +
        /* Pedipalps (pincers) */
        `<path d="M20.2 26.2l-4.6-2.4-2.4-3.6M26.8 26.2l4.6-2.4 2.4-3.6" stroke="currentColor" stroke-width="1.8"/>` +
        `<path d="M11.6 18.8c-.4-1.7.9-2.8 2.2-1.8M14.2 19.6c.8-1.4-.2-2.6-1.5-2M36.4 18.8c.4-1.7-.9-2.8-2.2-1.8M33.8 19.6c-.8-1.4.2-2.6 1.5-2" stroke="currentColor" stroke-width="1.5"/>` +
        /* Four pairs of walking legs */
        `<path d="M19.8 28.5l-4.5.6-2.1 1.6M19.8 31l-4.8 1.5-1.8 1.8M20.2 33.4l-4.2 2.4-1.4 2" stroke="currentColor" stroke-width="1.4"/>` +
        `<path d="M27.2 28.5l4.5.6 2.1 1.6M27.2 31l4.8 1.5 1.8 1.8M26.8 33.4l4.2 2.4 1.4 2" stroke="currentColor" stroke-width="1.4"/>`,
        size, cls, 'Scorpionism ICD-10 T63.2 and X22'
      );
    },

    covid19(size, cls) {
      const uid = `cov-${++_covSeq}`;
      return svgWrap(
        `<defs>` +
          `<radialGradient id="${uid}-body" cx="38%" cy="34%" r="64%">` +
            `<stop offset="0%" stop-color="currentColor" stop-opacity="0.58"/>` +
            `<stop offset="55%" stop-color="currentColor" stop-opacity="0.24"/>` +
            `<stop offset="100%" stop-color="currentColor" stop-opacity="0.06"/>` +
          `</radialGradient>` +
          `<radialGradient id="${uid}-knob" cx="35%" cy="35%" r="70%">` +
            `<stop offset="0%" stop-color="currentColor" stop-opacity="1"/>` +
            `<stop offset="100%" stop-color="currentColor" stop-opacity="0.72"/>` +
          `</radialGradient>` +
          `<radialGradient id="${uid}-spec" cx="35%" cy="30%" r="48%">` +
            `<stop offset="0%" stop-color="#ffffff" stop-opacity="0.34"/>` +
            `<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>` +
          `</radialGradient>` +
        `</defs>` +
        `<g class="ico-slow-spin">` +
          /* 8 primary glycoprotein spike proteins with tapered stalks + bulb trimer crowns */
          `<path d="M24 13.5V8.6M24 34.5v4.9M13.5 24H8.6M34.5 24h4.9M16.58 16.58l-3.46-3.46M31.42 31.42l3.46 3.46M31.42 16.58l3.46-3.46M16.58 31.42l-3.46 3.46" stroke="currentColor" stroke-width="1.6"/>` +
          `<ellipse cx="24" cy="7.2" rx="2.7" ry="1.8" fill="url(#${uid}-knob)"/>` +
          `<ellipse cx="24" cy="40.8" rx="2.7" ry="1.8" fill="url(#${uid}-knob)"/>` +
          `<ellipse cx="7.2" cy="24" rx="1.8" ry="2.7" fill="url(#${uid}-knob)"/>` +
          `<ellipse cx="40.8" cy="24" rx="1.8" ry="2.7" fill="url(#${uid}-knob)"/>` +
          `<circle cx="11.9" cy="11.9" r="2.1" fill="url(#${uid}-knob)"/>` +
          `<circle cx="36.1" cy="36.1" r="2.1" fill="url(#${uid}-knob)"/>` +
          `<circle cx="36.1" cy="11.9" r="2.1" fill="url(#${uid}-knob)"/>` +
          `<circle cx="11.9" cy="36.1" r="2.1" fill="url(#${uid}-knob)"/>` +
          /* 4 secondary depth spikes for scientific 3D silhouette at 24/48/96px */
          `<path d="M20.2 14.3l-1.5-3.3M27.8 14.3l1.5-3.3M20.2 33.7l-1.5 3.3M27.8 33.7l1.5 3.3" stroke="currentColor" stroke-opacity="0.58" stroke-width="1.2"/>` +
          `<circle cx="18.2" cy="10.2" r="1.45" fill="currentColor" fill-opacity="0.68"/>` +
          `<circle cx="29.8" cy="10.2" r="1.45" fill="currentColor" fill-opacity="0.68"/>` +
          `<circle cx="18.2" cy="37.8" r="1.45" fill="currentColor" fill-opacity="0.68"/>` +
          `<circle cx="29.8" cy="37.8" r="1.45" fill="currentColor" fill-opacity="0.68"/>` +
          /* Spherical lipid-bilayer envelope with radial shading & specular highlight */
          `<circle cx="24" cy="24" r="11" fill="url(#${uid}-body)" stroke="currentColor" stroke-width="1.8"/>` +
          `<circle cx="24" cy="24" r="8.6" stroke="currentColor" stroke-opacity="0.4" stroke-dasharray="2.4 2.2" stroke-width="0.95"/>` +
          `<circle cx="24" cy="24" r="10.2" fill="url(#${uid}-spec)"/>` +
          /* Subtle interior nucleocapsid / membrane surface nodes */
          `<circle cx="20.4" cy="21.4" r="1.6" fill="currentColor" fill-opacity="0.62"/>` +
          `<circle cx="27.3" cy="22.1" r="1.2" fill="currentColor" fill-opacity="0.48"/>` +
          `<circle cx="25.8" cy="27.6" r="1.9" fill="currentColor" fill-opacity="0.52"/>` +
          `<circle cx="19.8" cy="27.2" r="1.1" fill="currentColor" fill-opacity="0.42"/>` +
          `<circle cx="23.5" cy="17.8" r="0.95" fill="currentColor" fill-opacity="0.44"/>` +
        `</g>`,
        size, cls, 'COVID-19 ICD-10 B34.2 and U07.1'
      );
    },

    shieldPediatric(size, cls) {
      return svgWrap(
        `<path d="M24 6l14 5.5v11.5c0 9.2-5.9 16.8-14 19.5C15.9 39.8 10 32.2 10 23V11.5L24 6z" stroke="currentColor" stroke-width="2" class="ico-shield-glow"/>` +
        `<path d="M18 24.5l4 4 8.5-9" stroke="currentColor" stroke-width="2.4"/>`,
        size, cls, 'Pediatric 0-17 Privacy Shield'
      );
    },

    bronzeRepo(size, cls) {
      return svgWrap(
        `<path d="M24 8l15 7.5L24 23 9 15.5 24 8z" stroke="currentColor" stroke-width="2"/>` +
        `<path d="M9 24l15 7.5L39 24" stroke="currentColor" stroke-width="2"/>` +
        `<path d="M9 32.5L24 40l15-7.5" stroke="currentColor" stroke-width="2" stroke-opacity="0.65"/>`,
        size, cls, 'Shared Neutral Bronze Repository'
      );
    },

    menuGate(size, cls) {
      return svgWrap(
        `<circle cx="11" cy="24" r="3.5" stroke="currentColor" stroke-width="2"/>` +
        `<path d="M14.5 24H23l6-11h6M23 24h12M23 24l6 11h6" stroke="currentColor" stroke-width="2"/>` +
        `<circle cx="38" cy="13" r="3" fill="currentColor" class="ico-pulse-node"/>` +
        `<circle cx="38" cy="24" r="3" fill="currentColor" class="ico-pulse-node delay-1"/>` +
        `<circle cx="38" cy="35" r="3" fill="currentColor" class="ico-pulse-node delay-2"/>`,
        size, cls, 'Menu Especial Multi-Study Gate'
      );
    },

    statusOk(size) {
      return svgWrap(`<circle cx="24" cy="24" r="17" stroke="currentColor" stroke-width="2.4"/><path d="M16 24.5l5.5 5.5 11-12" stroke="currentColor" stroke-width="2.8"/>`, size || 18, 'ico-inline', 'Compatible');
    },
    statusWarn(size) {
      return svgWrap(`<path d="M24 8L42 39H6L24 8z" stroke="currentColor" stroke-width="2.4"/><path d="M24 19v10" stroke="currentColor" stroke-width="2.8"/><circle cx="24" cy="33.5" r="1.8" fill="currentColor"/>`, size || 18, 'ico-inline', 'Review required');
    },
    statusAlert(size) {
      return svgWrap(`<circle cx="24" cy="24" r="17" stroke="currentColor" stroke-width="2.4"/><path d="M25.5 12L17 26h7l-1.5 10L31 22h-7l1.5-10z" stroke="currentColor" stroke-width="2.2"/>`, size || 18, 'ico-inline', 'Probable inconsistency');
    }
  };

  /* Authoritative verified data for Studies B and C (from RDMG_2024_2024_pediatric_bronze.parquet, 12 DBCs MG).
     Study A reads live metrics dynamically from getSharedVerifiedMetrics(snap). */
  const PEDIATRIC_NICHES_DATA = {
    study_b_scorpionism: {
      studyId: 'study_b_scorpionism',
      routeId: 'research/niche-scorpionism',
      iconKey: 'scorpionism',
      accentClass: 'niche-amber',
      icdPill: 'T63.2 · X22',
      scopeEn: 'Minas Gerais (statewide) · Ages 0–17 strictly',
      scopePt: 'Minas Gerais (estadual) · 0–17 anos estrito',
      sourceLabel: 'data/raw/sihsus/ · 2024 baseline (12 DBCs) · 2015–2025 full (132 DBCs)',
      denominatorAihs: 205540,
      rawRowsScanned: 1558079,
      rejectedAdults: 1352539,
      primaryAihs: 416,
      secondaryX22: 248,
      pairedT632X22: 223,
      meanLosDays: 1.88,
      deathsPublicDisplay: '<5',
      deathsSuppressed: true,
      ageRows: [
        { stratumEn: '< 1 year', stratumPt: 'Menores de 1 ano', count: 21, display: '21', suppressed: false },
        { stratumEn: '1 to 4 years', stratumPt: '1 a 4 anos', count: 221, display: '221', suppressed: false },
        { stratumEn: '5 to 9 years', stratumPt: '5 a 9 anos', count: 122, display: '122', suppressed: false },
        { stratumEn: '10 to 14 years', stratumPt: '10 a 14 anos', count: 43, display: '43', suppressed: false },
        { stratumEn: '15 to 17 years', stratumPt: '15 a 17 anos', count: 9, display: '9', suppressed: false }
      ],
      cliCmd: 'python -m acquisition.cli bronze-ingest --scope historical --uf MG --start-year 2015 --end-year 2025\npython -m acquisition.cli gate-review --bronze data/bronze/RDMG_2015_2025_pediatric_bronze.parquet --study study_b_scorpionism --action REVIEW_AND_PROCEED'
    },
    study_c_covid19: {
      studyId: 'study_c_covid19',
      routeId: 'research/niche-covid19',
      iconKey: 'covid19',
      accentClass: 'niche-emerald',
      icdPill: 'B34.2 · U07.1/U07.2',
      scopeEn: 'Minas Gerais (statewide) · Ages 0–17 strictly',
      scopePt: 'Minas Gerais (estadual) · 0–17 anos estrito',
      sourceLabel: 'data/raw/sihsus/ · 2024 baseline (12 DBCs) · 2015–2025 full (132 DBCs)',
      denominatorAihs: 205540,
      rawRowsScanned: 1558079,
      rejectedAdults: 1352539,
      b342Primary: 123,
      b342Secondary: 27,
      u071u072Count: 0,
      unionTotal: 150,
      ageRows: [
        { stratumEn: '< 1 year', stratumPt: 'Menores de 1 ano', count: 97, display: '97', suppressed: false },
        { stratumEn: '1 to 4 years', stratumPt: '1 a 4 anos', count: 27, display: '27', suppressed: false },
        { stratumEn: '5 to 9 years', stratumPt: '5 a 9 anos', count: null, display: 'supr.', suppressed: true },
        { stratumEn: '10 to 14 years', stratumPt: '10 a 14 anos', count: null, display: 'supr.', suppressed: true },
        { stratumEn: '15 to 17 years', stratumPt: '15 a 17 anos', count: 7, display: '7', suppressed: false }
      ],
      cliCmd: 'python -m acquisition.cli bronze-ingest --scope historical --uf MG --start-year 2015 --end-year 2025\npython -m acquisition.cli gate-review --bronze data/bronze/RDMG_2015_2025_pediatric_bronze.parquet --study study_c_covid19 --action REVIEW_AND_PROCEED'
    }
  };

  global.NICHE_ICONS = NICHE_ICONS;
  global.PEDIATRIC_NICHES_DATA = PEDIATRIC_NICHES_DATA;
})(window);
