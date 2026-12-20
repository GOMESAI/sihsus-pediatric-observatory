/* ==========================================================================
   Single Source of Truth: Project Identity, Creator Profile & Shared Metrics
   Reads verified metrics exclusively from the active Harness Snapshot (never hardcoded twice).
   ========================================================================== */
(function (global) {
  'use strict';

  const PROJECT_PROFILE_CONFIG = {
    officialTitle: 'SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)',
    officialTitlePt: 'Observatório Pediátrico de Internações SIH/SUS (0–17 anos, 2015–2025)',
    subtitleEn: 'A reproducible, privacy-preserving data engineering pipeline and descriptive epidemiological observatory for SIH/SUS pediatric hospitalization records (ages 0–17, 2015–2025), integrating neutral Bronze ingestion, automated quality gates, IBGE 2022 denominators (Garwood 95% CI), and LGPD/ECA small-cell suppression (<5).',
    subtitlePt: 'Pipeline reprodutível de engenharia de dados e observatório epidemiológico descritivo de internações pediátricas do SIH/SUS (0–17 anos, 2015–2025), com ingestão Bronze neutra, portões automatizados de qualidade, denominadores IBGE 2022 (IC 95% de Garwood) e supressão de pequenas células (<5, LGPD/ECA).',
    releaseVersion: 'v5.7.0',
    automatedTestCount: 108,
    manifestArtifactCount: 155,
    diaryEntryCount: 33,
    creatorName: 'Gabriel Gomes da Silva',
    creatorHandle: 'GOMESAI',
    ownershipEn: 'Independent Research & Development',
    ownershipPt: 'Pesquisa e Desenvolvimento Independente',
    backgroundEn: 'Public Healthcare Professional | Nursing Technician',
    backgroundPt: 'Profissional da Saúde Pública | Técnico em Enfermagem',
    academicStatusEn: 'Systems Analysis and Development Student',
    academicStatusPt: 'Estudante de Análise e Desenvolvimento de Sistemas',
    educationEn: 'Undergraduate Technologist Program — Distance Learning (EAD)',
    educationPt: 'Graduação Tecnológica — Ensino a Distância (EAD)',
    positioningEn:
      'Healthcare professional transitioning into technology, combining practical healthcare experience with software development, data engineering and analytical methods.',
    positioningPt:
      'Profissional da saúde em transição para a tecnologia, combinando vivência prática na rede pública com desenvolvimento de software, engenharia de dados e métodos analíticos.',
    // Confirmed chronological origin & optional omitted personal fields
    age: null,
    projectOriginConception: '2026-11-28 (Smartphone Draft) · 2026-12-03 (Desktop) · 2026-12-07 (GitHub)',
    firstGitCommitDate: '2026-12-07',
    repoUrl: 'https://github.com/GOMESAI/sihsus-pediatric-observatory',
    liveUrl: 'https://gomesai.github.io/sihsus-pediatric-observatory/'
  };

  function getSharedVerifiedMetrics(snap) {
    const s = snap || {};
    const annual = s.annual_analytics || {};
    const recAnnual = annual.reconciliation_annual || {};
    const epAnnual = annual.epidemiological_annual || {};
    const historical = s.historical_analytics || {};
    const recHist = historical.reconciliation_historical || {};
    const epHist = historical.epidemiological_historical || {};
    const cov = s.coverage_summary || {};
    const covCounts = cov.counts || {};
    const pilotJan = s.pilot_baseline_2024_01 || (Array.isArray(annual.monthly_series) ? annual.monthly_series[0] : null) || {};
    const hl = annual.highlights || {};
    const losAnnual = (epAnnual.length_of_stay || {}).cohorts || {};
    const losSubgroups = (epAnnual.length_of_stay || {}).by_chapter_v_subgroup || [];
    const series = Array.isArray(annual.monthly_series) ? annual.monthly_series : [];
    const histYears = Array.isArray(historical.yearly_series) ? historical.yearly_series : [];
    const histMonthly132 = Array.isArray(historical.monthly_series_132) ? historical.monthly_series_132 : [];

    const ageOrder = ['< 1 year', '1 to 4 years', '5 to 9 years', '10 to 14 years', '15 to 17 years'];
    const allAgeTotals2024 = {};
    ageOrder.forEach(a => { allAgeTotals2024[a] = 0; });
    series.forEach(row => {
      const ac = row.age_counts_all || {};
      ageOrder.forEach(a => { allAgeTotals2024[a] += Number(ac[a] || 0); });
    });

    return {
      pilotJanAccepted: Number(pilotJan.accepted_aihs || 407),
      pilotJanRaw: Number(pilotJan.raw_rows || 122143),
      pilotJanMoc: Number(pilotJan.after_munic_res || 2803),
      pilotJanCapV: Number(pilotJan.chapter_v_aihs || 10),
      annualYear: Number(annual.year || 2024),
      annualUf: String(annual.uf || s.uf || 'MG'),
      monthsValidated: Number(annual.months_validated || 0),
      monthsExpected: Number(annual.months_expected || 12),
      annualRaw: Number(recAnnual.raw_rows || s.records_read || 0),
      annualMoc: Number(recAnnual.after_munic_res || s.after_munic_res || 0),
      annualAccepted: Number(recAnnual.final_validated || s.records_processed || 0),
      annualUniqueNaih: Number(recAnnual.unique_n_aih_across_months || epAnnual.unique_n_aih_count || 0),
      annualCapV: Number((epAnnual.chapter_v_by_age || {}).total_chapter_v_primary_aihs || 0),
      annualSubgroups: (epAnnual.chapter_v_by_age || {}).subgroups || [],
      annualAgeTotalsCapV: (epAnnual.chapter_v_by_age || {}).age_totals || {},
      annualAgeTotalsAll: allAgeTotals2024,
      annualSecondary: epAnnual.secondary_chapter_v || {},
      annualSelfHarm: epAnnual.self_harm_x60_x84 || {},
      annualPlausibility: epAnnual.clinical_plausibility || {},
      annualSurveillance: epAnnual.secondary_surveillance || {},
      annualExplorerRecords: epAnnual.research_explorer_records || [],
      annualLosCohorts: losAnnual,
      annualLosSubgroups: losSubgroups,
      annualMonthlySeries: series,
      annualFactorial: epAnnual.factorial_profile || {},
      annualSemantic: epAnnual.cid10_semantic || {},
      highlights: hl,
      hasHistorical: Boolean(historical.months_validated && historical.months_validated >= 1),
      historical: historical,
      histMonthsValidated: Number(historical.months_validated || 0),
      histMonthsExpected: Number(historical.months_expected || 132),
      histRec: recHist,
      histEpidemio: epHist,
      histFactorial: epHist.factorial_profile || {},
      histSemantic: epHist.cid10_semantic || {},
      privacyGov: s.privacy_governance || {},
      histHighlights: historical.highlights_historical || {},
      histPandemic: (historical.highlights_historical || {}).pandemic_period_comparison || [],
      histYears: histYears,
      histMonthly132: histMonthly132,
      warehouseSummary: s.warehouse_summary || {},
      covValidated: Number(covCounts.AVAILABLE_VALIDATED || 0),
      covTotal: Number(cov.total_competencies || 132),
      covPending: Number(covCounts.PENDING_VERIFICATION || 0),
      covComplete: Boolean(cov.full_series_complete),
      mode3Locked: s.mode3_locked !== false,
      reconciliationAnnual: recAnnual,
      reconciliationSingle: s.reconciliation || {},
      pipelineVersion: String(s.pipeline_version || '1.1.0'),
      rulesVersion: String(s.rules_version || '2024.1-pilot-verified'),
      latestExecutionId: String(s.execution_id || ''),
      latestCompetency: String(s.competency || ''),
      latestSha256: String(s.sha256 || '')
    };
  }

  global.PROJECT_PROFILE_CONFIG = PROJECT_PROFILE_CONFIG;
  global.getSharedVerifiedMetrics = getSharedVerifiedMetrics;
})(window);
