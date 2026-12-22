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

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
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
    stripDangerousKeys,
    safeJsonParse,
    sanitizeImportedState,
    sanitizeUrl,
    ALLOWED_STATE_KEYS: Array.from(ALLOWED_STATE_KEYS)
  };
})(window);
