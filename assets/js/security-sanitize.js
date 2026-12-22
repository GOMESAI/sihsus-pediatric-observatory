/* ==========================================================================
   Client-Side Security & Input Sanitization Module (Zero Dependencies)
   Extracted in Part 4 (B9) to reduce inline script attack surface in index.html:
   - Protects JSON.parse/localStorage imports from prototype pollution
   - Enforces allowlist schema & size limits on imported dashboard state
   - Blocks dangerous URL schemes (javascript:, data:, vbscript:) on dynamic links
   - Provides centralized HTML escaping helper
   ========================================================================== */
(function (global) {
  'use strict';

  const DANGEROUS_KEYS = new Set(['__proto__', 'constructor', 'prototype']);
  const ALLOWED_STATE_KEYS = new Set([
    'lang', 'theme', 'nav', 'activeTab', 'filter', 'activeNoteWeek', 'lastSavedAt',
    'pilotHomologationV1Synced', 'v240AnnualCohortSynced',
    'checks', 'customTasks', 'rigor', 'repro', 'automation', 'fields',
    'deliverables', 'customDeliverables', 'notebooks', 'logs', 'harnessImportedSnapshot'
  ]);
  const MAX_STRING_LEN = 20000;
  const MAX_ARRAY_LEN = 500;

  const PUBLIC_SNAPSHOT_ALLOWED_KEYS = new Set([
    'execution_id', 'pipeline_version', 'rules_version', 'uf', 'competency',
    'source_file', 'source_url', 'sha256', 'size_bytes', 'decompression_ok',
    'validation_status', 'records_read', 'after_munic_res', 'records_processed',
    'rejected_rows', 'errors', 'warnings', 'age_strata', 'reconciliation',
    'epidemiological_analytics', 'annual_analytics', 'historical_analytics',
    'coverage_summary', 'mode3_locked', 'privacy_governance', 'noteEn', 'notePt'
  ]);
  const PUBLIC_EPIDEMIO_ALLOWED_KEYS = new Set([
    'scope', 'period', 'uf', 'municipality_code', 'municipality_name',
    'total_accepted_aihs', 'chapter_v_by_age', 'depressive_f32_f33_by_age',
    'blocks_summary', 'top_subcodes', 'f01_audit', 'length_of_stay',
    'secondary_diagnoses', 'secondary_surveillance', 'mortality',
    'plausibility_audit', 'cooccurrence', 'unit_of_analysis',
    'clinical_plausibility_summary', 'privacy_governance', 'generated_at'
  ]);
  const PUBLIC_ANNUAL_ALLOWED_KEYS = new Set([
    'year', 'uf', 'municipality_code', 'months_validated',
    'coverage_complete_for_year', 'reconciliation_annual',
    'epidemiological_annual', 'monthly_series', 'highlights',
    'privacy_governance'
  ]);
  const PUBLIC_HISTORICAL_ALLOWED_KEYS = new Set([
    'period', 'uf', 'municipality_code', 'months_validated',
    'full_series_complete', 'reconciliation_historical',
    'epidemiological_historical', 'yearly_series',
    'pandemic_comparison', 'highlights', 'privacy_governance'
  ]);
  const NON_COUNT_NUMERIC_KEYS = new Set([
    'year', 'month', 'quarter', 'rank', 'order', 'small_cell_threshold',
    'total_years', 'months_validated', 'yearsCount', 'size_bytes',
    'mean_days', 'median_days', 'min_days', 'max_days', 'std_days',
    'mean_los_cap_v', 'pct', 'pctOfChapterV', 'pct_of_chapter_v', 'pct_of_annual_capv',
    'diagsec1_pct', 'st_primary_pct', 'capv_primary_pct', 'diagsec2_to_9_pct',
    'chapter_v_share_pct', 'chapter_v_rate_pct', 'all_pediatric_rate_pct',
    'in_munic_pct', 'chapter_v_top2_cnes_share_pct', 'chapter_v_h2_share_pct',
    'mean_annual_cap_v', 'female_pct', 'male_pct',
    'urgency_pct', 'mortality_rate_pct'
  ]);

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function safeCoerceNum(val, fallback) {
    if (val === '<5' || val === 'suppr.' || val === 'supr.') return val;
    const n = Number(val);
    return Number.isFinite(n) ? n : (fallback !== undefined ? fallback : 0);
  }

  function maskSmallCellValue(val) {
    if (val === '<5' || val === 'suppr.' || val === 'supr.' || val === null || val === undefined) return val;
    if (typeof val === 'boolean') return val;
    if (typeof val === 'number') {
      if (!Number.isFinite(val)) return 0;
      return (val > 0 && val < 5) ? '<5' : val;
    }
    if (typeof val === 'string' && /^\d+$/.test(val.trim())) {
      const n = Number(val.trim());
      return (n > 0 && n < 5) ? '<5' : n;
    }
    return val;
  }

  function sanitizeNonCountNumeric(val) {
    if (val === null || val === undefined) return null;
    if (typeof val === 'number') return Number.isFinite(val) ? val : null;
    if (typeof val === 'string' && /^-?\d+(?:\.\d+)?$/.test(val.trim())) {
      const n = Number(val.trim());
      return Number.isFinite(n) ? n : null;
    }
    return null;
  }

  function maskCountsDeep(obj, keyHint) {
    if (obj === null || obj === undefined) return obj;
    if (typeof obj === 'number' || typeof obj === 'string' || typeof obj === 'boolean') {
      if (keyHint && NON_COUNT_NUMERIC_KEYS.has(keyHint)) {
        return typeof obj === 'boolean' ? obj : sanitizeNonCountNumeric(obj);
      }
      if (typeof obj === 'number' || (typeof obj === 'string' && /^\d+$/.test(obj.trim()))) {
        return maskSmallCellValue(obj);
      }
      return obj;
    }
    if (Array.isArray(obj)) {
      return obj.slice(0, MAX_ARRAY_LEN).map(item => maskCountsDeep(item, keyHint));
    }
    if (typeof obj === 'object') {
      const out = {};
      Object.keys(obj).forEach(k => {
        if (DANGEROUS_KEYS.has(k)) return;
        const v = obj[k];
        if (k === 'ages' || k === 'public_age_cells' || k === 'age_counts' || k === 'f01_codes' || k === 'f01_by_year' || k === 'f01_procedures' || k === 'f01_sex_counts' || k === 'f01_espec_counts') {
          const mapOut = {};
          if (v && typeof v === 'object' && !Array.isArray(v)) {
            Object.keys(v).forEach(ak => {
              if (!DANGEROUS_KEYS.has(ak)) mapOut[ak] = maskSmallCellValue(v[ak]);
            });
          }
          out[k] = mapOut;
        } else if (k === 'public_total' && v && typeof v === 'object') {
          const maskedVal = v.suppressed ? null : maskSmallCellValue(v.value);
          out[k] = {
            ...v,
            value: maskedVal,
            display: v.suppressed ? '<5' : String(maskedVal ?? 0)
          };
        } else {
          out[k] = maskCountsDeep(v, k);
        }
      });
      return out;
    }
    return obj;
  }

  function verifyReconciliationArithmetic(rec) {
    if (!rec || typeof rec !== 'object') return false;
    const raw = Number(rec.raw_rows);
    const s1 = Number(rec.rejected_stage_1_geography ?? 0);
    const afterM = Number(rec.after_munic_res ?? (raw - s1));
    const s2 = Number(rec.rejected_stage_2_age ?? 0);
    const afterA = Number(rec.after_age_0_17 ?? (afterM - s2));
    const s3 = Number(rec.rejected_stage_3_dates ?? 0);
    const afterD = Number(rec.after_date_validation ?? (afterA - s3));
    const s4 = Number(rec.rejected_stage_4_quality ?? 0);
    const fin = Number(rec.final_validated);
    const uniqRej = Number(rec.unique_rejected_records ?? (raw - fin));
    const nums = [raw, s1, afterM, s2, afterA, s3, afterD, s4, fin, uniqRej];
    if (!nums.every(n => Number.isFinite(n) && n >= 0)) return false;
    return (
      raw === (fin + uniqRej) &&
      afterM === (raw - s1) &&
      afterA === (afterM - s2) &&
      afterD === (afterA - s3) &&
      fin === (afterD - s4)
    );
  }

  function pickAllowedKeys(src, allowSet) {
    if (!src || typeof src !== 'object' || Array.isArray(src)) return null;
    const out = {};
    Object.keys(src).forEach(k => {
      if (!DANGEROUS_KEYS.has(k) && allowSet.has(k)) {
        out[k] = src[k];
      }
    });
    return out;
  }

  function sanitizeEpidemioBlock(ep) {
    const picked = pickAllowedKeys(ep, PUBLIC_EPIDEMIO_ALLOWED_KEYS);
    if (!picked) return null;
    const masked = maskCountsDeep(picked, '');
    if (masked.f01_audit && typeof masked.f01_audit === 'object') {
      const f01 = { ...masked.f01_audit };
      delete f01.f01_cnes_list;
      if (f01.f01_distinct_cnes_count === '<5' || f01.f01_distinct_cnes_count === 'suppr.' || (typeof f01.f01_distinct_cnes_count === 'number' && f01.f01_distinct_cnes_count < 5)) {
        f01.f01_distinct_cnes_count = null;
      }
      if (f01.f01_single_establishment_anonymized || (typeof f01.f01_total_series === 'number' && f01.f01_total_series < 30)) {
        f01.f01_age_range_years = null;
        f01.f01_age_band_public = '10–17y (aggregated)';
        f01.f01_los_min_max = null;
        f01.f01_los_mean = null;
        f01.f01_quasi_id_mitigated = true;
      }
      masked.f01_audit = f01;
    }
    if (masked.reconciliation && typeof masked.reconciliation === 'object') {
      masked.reconciliation = sanitizeReconciliationBlock(masked.reconciliation);
    }
    return masked;
  }

  function sanitizeReconciliationBlock(recIn) {
    if (!recIn || typeof recIn !== 'object') return null;
    const rec = maskCountsDeep({ ...recIn }, '');
    const arithOk = verifyReconciliationArithmetic(recIn);
    rec.reconciliation_balanced = (recIn.reconciliation_balanced === false) ? false : arithOk;
    return rec;
  }

  function sanitizeImportedPublicSnapshot(rawSnap) {
    if (!rawSnap || typeof rawSnap !== 'object' || Array.isArray(rawSnap)) return null;
    const snap = pickAllowedKeys(stripDangerousKeys(rawSnap, 0), PUBLIC_SNAPSHOT_ALLOWED_KEYS);
    if (!snap) return null;
    snap.execution_id = String(snap.execution_id || 'unknown').slice(0, 120);
    snap.pipeline_version = String(snap.pipeline_version || '1.0.0').slice(0, 40);
    snap.rules_version = String(snap.rules_version || 'imported').slice(0, 60);
    snap.uf = String(snap.uf || 'MG').slice(0, 16);
    snap.competency = String(snap.competency || 'unknown').slice(0, 24);
    snap.source_file = String(snap.source_file || '').slice(0, 240);
    snap.sha256 = String(snap.sha256 || '').replace(/[^a-fA-F0-9]/g, '').slice(0, 64);
    snap.size_bytes = Number.isFinite(Number(snap.size_bytes)) ? Math.max(0, Number(snap.size_bytes)) : 0;
    snap.records_read = Number.isFinite(Number(snap.records_read)) ? Math.max(0, Number(snap.records_read)) : 0;
    snap.after_munic_res = Number.isFinite(Number(snap.after_munic_res)) ? Math.max(0, Number(snap.after_munic_res)) : 0;
    snap.records_processed = Number.isFinite(Number(snap.records_processed)) ? Math.max(0, Number(snap.records_processed)) : 0;
    snap.rejected_rows = Number.isFinite(Number(snap.rejected_rows)) ? Math.max(0, Number(snap.rejected_rows)) : 0;
    if (Array.isArray(snap.age_strata)) {
      snap.age_strata = snap.age_strata.map(s => ({
        ...s,
        count: maskSmallCellValue(s && s.count)
      }));
    }
    if (snap.reconciliation) {
      snap.reconciliation = sanitizeReconciliationBlock(snap.reconciliation);
    }
    if (snap.epidemiological_analytics) {
      snap.epidemiological_analytics = sanitizeEpidemioBlock(snap.epidemiological_analytics);
    }
    if (snap.annual_analytics && typeof snap.annual_analytics === 'object') {
      const ann = pickAllowedKeys(snap.annual_analytics, PUBLIC_ANNUAL_ALLOWED_KEYS);
      if (ann) {
        if (ann.reconciliation_annual) ann.reconciliation_annual = sanitizeReconciliationBlock(ann.reconciliation_annual);
        if (ann.epidemiological_annual) ann.epidemiological_annual = sanitizeEpidemioBlock(ann.epidemiological_annual);
        if (Array.isArray(ann.monthly_series)) {
          ann.monthly_series = ann.monthly_series.map(row => maskCountsDeep(row, ''));
        }
        if (ann.highlights) ann.highlights = maskCountsDeep(ann.highlights, '');
        snap.annual_analytics = ann;
      }
    }
    if (snap.historical_analytics && typeof snap.historical_analytics === 'object') {
      const hist = pickAllowedKeys(snap.historical_analytics, PUBLIC_HISTORICAL_ALLOWED_KEYS);
      if (hist) {
        if (hist.reconciliation_historical) hist.reconciliation_historical = sanitizeReconciliationBlock(hist.reconciliation_historical);
        if (hist.epidemiological_historical) hist.epidemiological_historical = sanitizeEpidemioBlock(hist.epidemiological_historical);
        if (Array.isArray(hist.yearly_series)) {
          hist.yearly_series = hist.yearly_series.map(row => maskCountsDeep(row, ''));
        }
        if (hist.highlights) hist.highlights = maskCountsDeep(hist.highlights, '');
        snap.historical_analytics = hist;
      }
    }
    snap.privacy_governance = {
      ...(snap.privacy_governance && typeof snap.privacy_governance === 'object' ? snap.privacy_governance : {}),
      client_resanitized: true,
      small_cell_threshold: 5
    };
    return snap;
  }

  function buildPublicSanitizedExport(stateObj, profileObj) {
    const out = {
      _authorship: {
        project: 'SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)',
        owner: 'Gabriel Gomes da Silva (GOMESAI)',
        license: 'Apache-2.0 (public sanitized aggregates; <5 suppressed)',
        export_kind: 'PUBLIC_SANITIZED_AGGREGATES',
        exported_at: new Date().toISOString()
      }
    };
    if (profileObj && typeof profileObj === 'object') {
      out.project_profile = stripDangerousKeys(profileObj, 0);
    }
    if (stateObj && stateObj.harnessImportedSnapshot) {
      out.imported_public_snapshot = sanitizeImportedPublicSnapshot(stateObj.harnessImportedSnapshot);
    }
    return out;
  }

  function buildPrivateWorkbenchBackup(stateObj) {
    const cleanState = sanitizeImportedState(stateObj || {});
    return {
      _backup_notice: 'PRIVATE LOCAL WORKBENCH BACKUP — Contains user-authored local browser notes and checklists; NOT a public sanitized aggregate export.',
      _export_kind: 'PRIVATE_LOCAL_WORKBENCH_BACKUP',
      exported_at: new Date().toISOString(),
      ...cleanState
    };
  }

  function stripDangerousKeys(value, depth) {
    const lvl = depth || 0;
    if (lvl > 18) return null;
    if (value === null || value === undefined) return value;
    if (typeof value === 'string') {
      return value.length > MAX_STRING_LEN ? value.slice(0, MAX_STRING_LEN) : value;
    }
    if (typeof value !== 'object') return value;
    if (Array.isArray(value)) {
      return value.slice(0, MAX_ARRAY_LEN).map(item => stripDangerousKeys(item, lvl + 1));
    }
    const clean = {};
    Object.keys(value).forEach(k => {
      if (DANGEROUS_KEYS.has(k)) return;
      clean[k] = stripDangerousKeys(value[k], lvl + 1);
    });
    return clean;
  }

  function safeJsonParse(rawText) {
    const parsed = JSON.parse(String(rawText), (key, value) => {
      if (DANGEROUS_KEYS.has(key)) return undefined;
      return value;
    });
    return stripDangerousKeys(parsed, 0);
  }

  function sanitizeImportedState(raw) {
    if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
      throw new Error('Invalid state payload: expected JSON object');
    }
    const cleaned = {};
    Object.keys(raw).forEach(k => {
      if (!ALLOWED_STATE_KEYS.has(k) || DANGEROUS_KEYS.has(k)) return;
      cleaned[k] = stripDangerousKeys(raw[k], 1);
    });
    if ('lang' in cleaned && cleaned.lang !== 'en' && cleaned.lang !== 'pt') {
      cleaned.lang = 'en';
    }
    if ('theme' in cleaned && cleaned.theme !== 'dark' && cleaned.theme !== 'light') {
      cleaned.theme = 'dark';
    }
    if ('activeNoteWeek' in cleaned && !/^w[1-4]$/.test(String(cleaned.activeNoteWeek || ''))) {
      cleaned.activeNoteWeek = 'w1';
    }
    if ('lastSavedAt' in cleaned && cleaned.lastSavedAt != null) {
      cleaned.lastSavedAt = String(cleaned.lastSavedAt).replace(/[^0-9:]/g, '').slice(0, 8);
    }
    if ('harnessImportedSnapshot' in cleaned) {
      cleaned.harnessImportedSnapshot = cleaned.harnessImportedSnapshot
        ? sanitizeImportedPublicSnapshot(cleaned.harnessImportedSnapshot)
        : null;
    }
    return cleaned;
  }

  function sanitizeUrl(url) {
    const raw = String(url == null ? '' : url).trim();
    if (!raw) return '#';
    if (raw.startsWith('#')) return raw;
    // Block control chars / whitespace-obfuscated schemes
    const compact = raw.replace(/[\u0000-\u0020]+/g, '').toLowerCase();
    if (/^(javascript|vbscript|data|file):/.test(compact)) return '#';
    if (/^https?:\/\//i.test(raw)) return raw;
    // Allow relative safe paths without protocol
    if (/^[a-zA-Z0-9._/-]+(?:[?#][^\s]*)?$/.test(raw)) return raw;
    return '#';
  }

  global.WS_SECURITY = {
    escapeHtml,
    safeCoerceNum,
    maskSmallCellValue,
    verifyReconciliationArithmetic,
    sanitizeImportedPublicSnapshot,
    buildPublicSanitizedExport,
    buildPrivateWorkbenchBackup,
    stripDangerousKeys,
    safeJsonParse,
    sanitizeImportedState,
    sanitizeUrl,
    ALLOWED_STATE_KEYS: Array.from(ALLOWED_STATE_KEYS)
  };
})(window);
