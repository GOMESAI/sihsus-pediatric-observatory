/* ==========================================================================
   Triad of Judges Seal Component (Ptah · Ma'at · Thoth)
   - Neo-blue translucent emblem modeled on Gabriel's Triad reference seal
   - Continuous GPU-composited ambient glow/orbit (respects prefers-reduced-motion)
   - Enforces Ma'at state lock: IN DEVELOPMENT while external validation is open
   - Explicitly states: Internal deterministic audit — not external peer review
   ========================================================================== */
(function (global) {
  'use strict';

  const SEAL_STATES = {
    IN_DEVELOPMENT: 'IN DEVELOPMENT',
    VERIFIED_EVIDENCE: 'VERIFIED EVIDENCE',
    UNSEALED: 'UNSEALED'
  };

  // Locked by Ma'at while external validation remains open
  const CURRENT_SEAL_STATE = SEAL_STATES.IN_DEVELOPMENT;
  // Historical legacy reference hash preserved for provenance continuity (docs/TRIAD_SEAL_REFERENCE_SPEC.md)
  const REFERENCE_IMAGE_SHA256 = '9d2cb11f6cda5e46a035962849485fcf7da0e6036fccdb71ba93dc6a6c43890c';
  // Official master parameter baseline saved in repository
  const OFFICIAL_MASTER_SEAL_SHA256 = '197943ccc3336e94bc7e04e11c6d572a2209d9899c013bb58ba8daad41b30d7d';
  const OFFICIAL_MASTER_ASSET_PATH = 'assets/brand/triad-seal-official-reference.jpg';
  // Derived Option A IN DEVELOPMENT live seal (exact official center artwork; bottom-left arc updated)
  const OFFICIAL_IN_DEV_SEAL_PATH = 'assets/brand/triad-seal-in-development.png';
  const OFFICIAL_IN_DEV_SEAL_SHA256 = '50413a8ec61bcbcde4927cdf381467bfd8fbf0531d5ae59e256699fd0132bf18';
  let uidSeq = 0;

  function renderOfficialSealImg(isEn, stateLabel, sizePx) {
    const sz = sizePx || 62;
    const alt = isEn
      ? `Triad of Judges official seal (${stateLabel}): SIH/SUS, AIH not equal to Patient, Ptah, Ma'at, Thoth`
      : `Selo oficial da Tríade de Juízes (${stateLabel}): SIH/SUS, AIH diferente de Paciente, Ptah, Ma'at, Thoth`;
    return `<img class="ws-triad-seal-img" src="${OFFICIAL_IN_DEV_SEAL_PATH}" width="${sz}" height="${sz}" alt="${alt}" decoding="sync" loading="eager" />`;
  }

  function renderSealSvg(isEn, stateLabel, sizePx) {
    uidSeq += 1;
    const uid = `ts${uidSeq}`;
    const sz = sizePx || 62;
    const isVerified = stateLabel === SEAL_STATES.VERIFIED_EVIDENCE;
    const botStatus = isVerified ? 'VERIFIED EVIDENCE' : 'IN DEVELOPMENT';
    const alt = isEn
      ? `Triad of Judges Seal (${stateLabel}): SIH/SUS, AIH not equal to Patient, Ptah, Ma'at, Thoth`
      : `Selo da Tríade de Juízes (${stateLabel}): SIH/SUS, AIH diferente de Paciente, Ptah, Ma'at, Thoth`;
    return `
      <svg class="ws-triad-seal-svg" width="${sz}" height="${sz}" viewBox="0 0 160 160" role="img" aria-label="${alt}">
        <defs>
          <radialGradient id="${uid}bg" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#0ea5e9" stop-opacity="${isVerified ? '0.32' : '0.18'}" />
            <stop offset="70%" stop-color="#0284c7" stop-opacity="${isVerified ? '0.16' : '0.08'}" />
            <stop offset="100%" stop-color="#061224" stop-opacity="0" />
          </radialGradient>
          <linearGradient id="${uid}neo" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#67e8f9" />
            <stop offset="50%" stop-color="#00d4ff" />
            <stop offset="100%" stop-color="#0284c7" />
          </linearGradient>
          <path id="${uid}topArc" d="M 22,80 A 58,58 0 1,1 138,80" />
          <path id="${uid}botArc" d="M 20,82 A 60,60 0 0,0 140,82" />
        </defs>

        <circle cx="80" cy="80" r="76" fill="url(#${uid}bg)" />
        <circle cx="80" cy="80" r="74" fill="none" stroke="url(#${uid}neo)" stroke-width="2.2" stroke-opacity="${isVerified ? '0.95' : '0.72'}" />
        <circle cx="80" cy="80" r="68" fill="none" stroke="url(#${uid}neo)" stroke-width="1" stroke-opacity="0.45" />

        <text font-size="7.4" font-weight="700" fill="currentColor" letter-spacing="0.8">
          <textPath href="#${uid}topArc" startOffset="50%" text-anchor="middle">TRIAD OF JUDGES • SIH/SUS • AIH ≠ PATIENT</textPath>
        </text>
        <text font-size="6.8" font-weight="700" fill="currentColor" letter-spacing="0.7" opacity="0.92">
          <textPath href="#${uid}botArc" startOffset="50%" text-anchor="middle">${botStatus} • PTAH • MA'AT • THOTH</textPath>
        </text>

        <g class="ws-triad-orbit" stroke="url(#${uid}neo)" fill="none" stroke-width="1.3" stroke-opacity="0.58">
          <ellipse cx="80" cy="64" rx="34" ry="20" />
          <ellipse cx="66" cy="89" rx="34" ry="20" transform="rotate(60 66 89)" />
          <ellipse cx="94" cy="89" rx="34" ry="20" transform="rotate(-60 94 89)" />
        </g>
        <g class="ws-triad-synapse" stroke="#67e8f9" fill="none" stroke-width="1.5">
          <path d="M43 102 Q 62 66 80 36 Q 98 66 117 102 Q 80 112 43 102" />
        </g>

        <g transform="translate(80,36)">
          <circle r="11.5" fill="#071830" fill-opacity="0.72" stroke="url(#${uid}neo)" stroke-width="1.4" />
          <path d="M-5.5,-2 H5.5 M0,-5.5 V4.5 M-5.5,-2 L-7.5,2.5 H-3.5 Z M5.5,-2 L3.5,2.5 H7.5 Z" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round" />
        </g>
        <g transform="translate(43,102)">
          <circle r="11.5" fill="#071830" fill-opacity="0.72" stroke="url(#${uid}neo)" stroke-width="1.4" />
          <path d="M-2,-5.5 H2 V-2 H5.5 V2 H2 V5.5 H-2 V2 H-5.5 V-2 H-2 Z" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round" />
        </g>
        <g transform="translate(117,102)">
          <circle r="11.5" fill="#071830" fill-opacity="0.72" stroke="url(#${uid}neo)" stroke-width="1.4" />
          <rect x="-4.5" y="-5.5" width="9" height="11" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.1" />
          <path d="M-2.5,-2 H2.5 M-2.5,0.5 H2.5 M-2.5,3 H1" stroke="currentColor" stroke-width="1" />
        </g>

        <path d="M80 52 L102 61 V81 C102 95 80 108 80 108 C80 108 58 95 58 81 V61 Z" fill="#061428" fill-opacity="0.75" stroke="url(#${uid}neo)" stroke-width="1.8" />
        <path class="ws-triad-ecg" d="M62 74 H70 L74 65 L79 84 L84 68 L88 74 H98" fill="none" stroke="#67e8f9" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
        <g fill="currentColor" opacity="0.88">
          <circle cx="72" cy="87" r="3.2" />
          <path d="M66.5 96 C66.5 91.5 77.5 91.5 77.5 96 Z" />
          <rect x="83" y="90" width="2.4" height="6" rx="0.6" />
          <rect x="87" y="87" width="2.4" height="9" rx="0.6" />
          <rect x="91" y="84" width="2.4" height="12" rx="0.6" />
        </g>
      </svg>
    `;
  }

  function renderEvidenceModal(ctx, routeId, isOpen) {
    if (!isOpen) return '';
    const { isEn, escapeHtml: esc } = ctx;
    const cfg = global.PROJECT_PROFILE_CONFIG || {};
    const testTotal = cfg.automatedTestCount != null ? Number(cfg.automatedTestCount) : 'N/A';
    const shaTotal = cfg.manifestArtifactCount != null ? Number(cfg.manifestArtifactCount) : 'N/A';
    const ver = esc(cfg.releaseVersion || 'v5.7.1');
    return `
      <div class="ws-search-backdrop" id="wsTriadSealModal" role="dialog" aria-modal="true" aria-labelledby="wsTriadSealModalTitle">
        <div class="ws-search-modal" style="max-width:640px; padding:18px 20px;">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px;">
            <div style="display:flex; align-items:center; gap:12px;">
              ${renderOfficialSealImg(isEn, CURRENT_SEAL_STATE, 86)}
              <div>
                <p class="q-eyebrow" style="margin:0 0 4px;">TRIAD OF JUDGES • SIH/SUS • AIH ≠ PATIENT</p>
                <h2 id="wsTriadSealModalTitle" style="margin:0; font-size:17px;">${isEn ? 'Triad Provenance & Audit Status' : 'Proveniência da Tríade & Estado de Auditoria'}</h2>
              </div>
            </div>
            <button type="button" id="wsTriadSealCloseBtn" aria-label="${isEn ? 'Close' : 'Fechar'}">✕</button>
          </div>
          <div class="callout" style="margin:12px 0; padding:10px 12px;">
            <p style="margin:0; font-size:12.5px;">
              <strong>${isEn ? 'Current State:' : 'Estado Atual:'}</strong> <span class="badge badge-warning mono">${CURRENT_SEAL_STATE}</span> ·
              ${isEn ? 'Ptah executes. Ma\'at audits with veto. Thoth communicates verified evidence. Translucent neo-blue mode active while external validation is in progress (never replaces peer review).' : 'Ptah executa. Ma\'at audita com veto. Thoth comunica evidência verificada. Modo azul-neo translúcido ativo enquanto a validação externa está em curso (nunca substitui revisão por pares).'}
            </p>
          </div>
          <ul class="pub-list" style="font-size:12.5px; margin:8px 0 12px;">
            <li><strong>Ptah (Executor):</strong> ${isEn ? `Deterministic pipeline, ${testTotal} pytest checks, 7/7 release gates, ${shaTotal} SHA-256 artifacts (${ver}).` : `Pipeline determinístico, ${testTotal} testes pytest, 7/7 release gates e ${shaTotal} artefatos SHA-256 (${ver}).`}</li>
            <li><strong>Ma'at (Auditor):</strong> ${isEn ? 'Active veto on VERIFIED EVIDENCE while screen-reader & external validation checks remain open.' : 'Veto ativo sobre VERIFIED EVIDENCE enquanto checagens de leitor de tela e validação externa estiverem em aberto.'}</li>
            <li><strong>Thoth (Signature &amp; Evidence):</strong> ${isEn ? `Route "${esc(routeId || 'cover')}" · 132/132 MG DBCs (A/B/C 2015–2025) · 10 target-journal rigor benchmark · Live derived seal (${OFFICIAL_IN_DEV_SEAL_PATH}) SHA-256 ${OFFICIAL_IN_DEV_SEAL_SHA256.slice(0, 12)}… · Master baseline (${OFFICIAL_MASTER_ASSET_PATH}) SHA-256 ${OFFICIAL_MASTER_SEAL_SHA256.slice(0, 12)}… (legacy ref. ${REFERENCE_IMAGE_SHA256.slice(0, 12)}…)` : `Rota "${esc(routeId || 'cover')}" · 132/132 DBCs MG (A/B/C 2015–2025) · Régua de 10 revistas-alvo · Selo ativo derivado (${OFFICIAL_IN_DEV_SEAL_PATH}) SHA-256 ${OFFICIAL_IN_DEV_SEAL_SHA256.slice(0, 12)}… · Base mestre (${OFFICIAL_MASTER_ASSET_PATH}) SHA-256 ${OFFICIAL_MASTER_SEAL_SHA256.slice(0, 12)}… (ref. legada ${REFERENCE_IMAGE_SHA256.slice(0, 12)}…)`}</li>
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
    const isVerified = CURRENT_SEAL_STATE === SEAL_STATES.VERIFIED_EVIDENCE;
    const isPlainPublic = routeId === 'overview/public-plain';
    const stateTxt = isEn ? 'IN DEVELOPMENT · Translucent validation mode' : 'em desenvolvimento · modo translúcido em validação';
    const stateBadgeTxt = isEn ? CURRENT_SEAL_STATE : 'em desenvolvimento';
    const disclaimer = isEn ? 'Internal audit only — not peer review' : 'Auditoria interna — não substitui revisão por pares';
    host.innerHTML = `
      <aside class="ws-triad-seal-bar" aria-label="${isEn ? 'Triad provenance stamp' : 'Selo de proveniência da Tríade'}">
        <button type="button" id="wsTriadSealEvidenceBtn" class="ws-triad-seal-btn ${isVerified ? 'is-verified' : 'is-in-dev'} ${isPlainPublic ? 'is-compact' : ''}" title="${esc(disclaimer)}">
          ${renderOfficialSealImg(isEn, CURRENT_SEAL_STATE, isPlainPublic ? 46 : 68)}
          <span class="ws-triad-seal-meta">
            <strong class="mono">${esc(stateBadgeTxt)}</strong>
            ${isPlainPublic ? `<span>${esc(disclaimer)}</span>` : `<span>${esc(stateTxt)}</span><span class="muted">${esc(disclaimer)}</span>`}
          </span>
        </button>
      </aside>
      ${renderEvidenceModal(ctx, routeId, modalOpen)}
    `;

    const openBtn = document.getElementById('wsTriadSealEvidenceBtn');
    if (global.__WS_ICO_IO__ && typeof global.__WS_ICO_IO__.observe === 'function') {
      host.querySelectorAll('.ws-triad-seal-btn, .ws-triad-seal-img, .ws-triad-seal-svg').forEach(el => {
        el.dataset.perfOffscreen = 'false';
        global.__WS_ICO_IO__.observe(el);
      });
    }
    if (openBtn) {
      openBtn.addEventListener('click', () => {
        modalOpen = true;
        mount(ctx, routeId);
        document.getElementById('wsTriadSealCloseBtn')?.focus();
      });
    }
    const closeModal = () => {
      modalOpen = false;
      mount(ctx, routeId);
      document.getElementById('wsTriadSealEvidenceBtn')?.focus();
    };
    global.__wsTriadCloseModal = closeModal;
    const cBtn = document.getElementById('wsTriadSealCloseBtn');
    const dBtn = document.getElementById('wsTriadSealDoneBtn');
    const mBack = document.getElementById('wsTriadSealModal');
    if (cBtn) cBtn.addEventListener('click', closeModal);
    if (dBtn) dBtn.addEventListener('click', closeModal);
    if (mBack) {
      mBack.addEventListener('click', (e) => {
        if (e.target === mBack) closeModal();
      });
      mBack.addEventListener('keydown', (e) => {
        if (e.key !== 'Tab') return;
        const focusables = mBack.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
        if (!focusables.length) return;
        const first = focusables[0];
        const last = focusables[focusables.length - 1];
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      });
    }
  }

  global.WS_TRIAD_SEAL = {
    SEAL_STATES,
    CURRENT_SEAL_STATE,
    mount,
    closeModal: () => {
      if (typeof global.__wsTriadCloseModal === 'function') global.__wsTriadCloseModal();
    },
    renderSealSvg,
    renderOfficialSealImg
  };
})(window);
