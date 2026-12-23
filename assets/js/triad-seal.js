/* ==========================================================================
   Triad of Judges Seal Component (Ptah · Ma'at · Thoth)
   - Subtle, translucent, accessible provenance stamp across all observatory panels
   - Enforces Ma'at state lock: IN DEVELOPMENT while D7/D12 live checks are open
   - Never displays VERIFIED EVIDENCE without Ma'at approval & live verification
   - Explicitly states: Internal deterministic audit — not external peer review
   ========================================================================== */
(function (global) {
  'use strict';

  const SEAL_STATES = {
    IN_DEVELOPMENT: 'IN DEVELOPMENT',
    VERIFIED_EVIDENCE: 'VERIFIED EVIDENCE',
    UNSEALED: 'UNSEALED'
  };

  // Locked by Ma'at while D7 = 1/3 and D12 = 1/3 (live browser/a11y/mobile pending)
  const CURRENT_SEAL_STATE = SEAL_STATES.IN_DEVELOPMENT;
  const REFERENCE_IMAGE_SHA256 = '9d2cb11f6cda5e46a035962849485fcf7da0e6036fccdb71ba93dc6a6c43890c';

  function renderSealSvg(isEn, stateLabel) {
    const alt = isEn
      ? `Triad of Judges Seal (${stateLabel}): SIH/SUS, AIH not equal to Patient, Ptah, Ma'at, Thoth`
      : `Selo da Tríade de Juízes (${stateLabel}): SIH/SUS, AIH diferente de Paciente, Ptah, Ma'at, Thoth`;
    return `
      <svg class="ws-triad-seal-svg" width="52" height="52" viewBox="0 0 120 120" role="img" aria-label="${alt}">
        <circle cx="60" cy="60" r="55" fill="none" stroke="currentColor" stroke-width="2" stroke-opacity="0.55" />
        <circle cx="60" cy="60" r="42" fill="none" stroke="currentColor" stroke-width="1.2" stroke-dasharray="3 3" stroke-opacity="0.45" />
        <polygon points="60,24 91,78 29,78" fill="none" stroke="currentColor" stroke-width="1.4" stroke-opacity="0.45" />
        <text x="60" y="16" text-anchor="middle" font-size="6.8" font-weight="700" fill="currentColor" letter-spacing="0.6">TRIAD OF JUDGES • SIH/SUS</text>
        <text x="60" y="57" text-anchor="middle" font-size="7.2" font-weight="700" fill="currentColor">AIH ≠ PATIENT</text>
        <text x="60" y="69" text-anchor="middle" font-size="6.2" font-weight="600" fill="currentColor" opacity="0.85">IN DEV</text>
        <text x="60" y="109" text-anchor="middle" font-size="6.6" font-weight="700" fill="currentColor" letter-spacing="0.7">PTAH • MA'AT • THOTH</text>
      </svg>
    `;
  }

  function renderEvidenceModal(ctx, routeId, isOpen) {
    if (!isOpen) return '';
    const { isEn, escapeHtml: esc } = ctx;
    const cfg = global.PROJECT_PROFILE_CONFIG || {};
    const testTotal = cfg.automatedTestCount != null ? Number(cfg.automatedTestCount) : 'N/A';
    const shaTotal = cfg.manifestArtifactCount != null ? Number(cfg.manifestArtifactCount) : 'N/A';
    const ver = esc(cfg.releaseVersion || 'v5.7.0');
    return `
      <div class="ws-search-backdrop" id="wsTriadSealModal" role="dialog" aria-modal="true" aria-labelledby="wsTriadSealModalTitle">
        <div class="ws-search-modal" style="max-width:620px; padding:18px 20px;">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px;">
            <div>
              <p class="q-eyebrow" style="margin:0 0 4px;">TRIAD OF JUDGES • SIH/SUS • AIH ≠ PATIENT</p>
              <h2 id="wsTriadSealModalTitle" style="margin:0; font-size:17px;">${isEn ? 'Triad Provenance & Audit Status' : 'Proveniência da Tríade & Estado de Auditoria'}</h2>
            </div>
            <button type="button" id="wsTriadSealCloseBtn" aria-label="${isEn ? 'Close' : 'Fechar'}">✕</button>
          </div>
          <div class="callout" style="margin:12px 0; padding:10px 12px;">
            <p style="margin:0; font-size:12.5px;">
              <strong>${isEn ? 'Current State:' : 'Estado Atual:'}</strong> <span class="badge badge-warning mono">${CURRENT_SEAL_STATE}</span> ·
              ${isEn ? 'External validation in progress. Internal deterministic audit only — never replaces external peer review.' : 'Validação externa em curso. Auditoria interna determinística — nunca substitui revisão por pares (peer review).'}
            </p>
          </div>
          <ul class="pub-list" style="font-size:12.5px; margin:8px 0 12px;">
            <li><strong>Ptah (Executor):</strong> ${isEn ? `Deterministic pipeline, ${testTotal} pytest checks, 7/7 release gates, ${shaTotal} SHA-256 artifacts (${ver}).` : `Pipeline determinístico, ${testTotal} testes pytest, 7/7 release gates e ${shaTotal} artefatos SHA-256 (${ver}).`}</li>
            <li><strong>Ma'at (Auditor):</strong> ${isEn ? 'Active veto on VERIFIED EVIDENCE while live browser/screen-reader/mobile checks (D7/D12 = 1/3) remain open.' : 'Veto ativo sobre VERIFIED EVIDENCE enquanto checagens ao vivo em navegador/leitor de tela/mobile (D7/D12 = 1/3) estiverem em aberto.'}</li>
            <li><strong>Thoth (Signature &amp; Evidence):</strong> ${isEn ? `Route "${esc(routeId || 'cover')}" · 132/132 MG DBCs (A/B/C 2015–2025) · 10 target-journal rigor benchmark · Reference seal SHA-256 ${REFERENCE_IMAGE_SHA256.slice(0, 16)}…` : `Rota "${esc(routeId || 'cover')}" · 132/132 DBCs MG (A/B/C 2015–2025) · Régua de 10 revistas-alvo · Hash do selo de referência ${REFERENCE_IMAGE_SHA256.slice(0, 16)}…`}</li>
          </ul>
          <div class="btn-row" style="justify-content:flex-end;">
            <button type="button" id="wsTriadSealDoneBtn" class="btn-primary">${isEn ? 'Close' : 'Fechar'}</button>
          </div>
        </div>
      </div>
    `;
  }

  let modalOpen = false;

  function mount(ctx, routeId) {
    const host = document.getElementById('wsTriadSealHost');
    if (!host || !ctx) return;
    const { isEn, escapeHtml: esc } = ctx;
    const stateTxt = isEn ? 'IN DEVELOPMENT · External validation in progress' : 'EM DESENVOLVIMENTO · Validação externa em curso';
    const disclaimer = isEn ? 'Internal audit only — not peer review' : 'Auditoria interna — não substitui revisão por pares';
    host.innerHTML = `
      <aside class="ws-triad-seal-bar" aria-label="${isEn ? 'Triad provenance stamp' : 'Selo de proveniência da Tríade'}">
        <button type="button" id="wsTriadSealEvidenceBtn" class="ws-triad-seal-btn" title="${esc(disclaimer)}">
          ${renderSealSvg(isEn, CURRENT_SEAL_STATE)}
          <span class="ws-triad-seal-meta">
            <strong class="mono">${CURRENT_SEAL_STATE}</strong>
            <span>${esc(stateTxt)}</span>
            <span class="muted">${esc(disclaimer)}</span>
          </span>
        </button>
      </aside>
      ${renderEvidenceModal(ctx, routeId, modalOpen)}
    `;

    const openBtn = document.getElementById('wsTriadSealEvidenceBtn');
    if (openBtn) {
      openBtn.addEventListener('click', () => {
        modalOpen = true;
        mount(ctx, routeId);
        document.getElementById('wsTriadSealCloseBtn')?.focus();
      });
    }
    const closeFn = () => {
      modalOpen = false;
      mount(ctx, routeId);
      document.getElementById('wsTriadSealEvidenceBtn')?.focus();
    };
    const cBtn = document.getElementById('wsTriadSealCloseBtn');
    const dBtn = document.getElementById('wsTriadSealDoneBtn');
    const mBack = document.getElementById('wsTriadSealModal');
    if (cBtn) cBtn.addEventListener('click', closeFn);
    if (dBtn) dBtn.addEventListener('click', closeFn);
    if (mBack) {
      mBack.addEventListener('click', e => { if (e.target === mBack) closeFn(); });
      mBack.addEventListener('keydown', e => { if (e.key === 'Escape') { e.preventDefault(); closeFn(); } });
    }
  }

  global.WS_TRIAD_SEAL = {
    SEAL_STATES,
    CURRENT_SEAL_STATE,
    REFERENCE_IMAGE_SHA256,
    renderSealSvg,
    mount
  };
})(window);
