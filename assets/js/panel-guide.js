/* ==========================================================================
   Guia do painel — floating Triad guide (deterministic search + welcome +
   mode tour). NO free-form AI: search reuses window.WS_SEARCH only, the
   epidemiological CID-10 search stays in Analytics, and result rows show
   title + category only (never excerpt/displayText/keywords, so README or
   snapshot text cannot leak through the pop-up).
   Mounted ONCE in #wsPanelGuideWrap, a sibling of the drawer wrap, outside
   every node renderWorkspaceShell() rewrites.
   ========================================================================== */
(function (global) {
  'use strict';

  const TOUR_VERSION = 1;
  const PREFS_KEY = 'sih_sus_panel_guide_v1';
  const BTN_SIZE = 56;
  const EDGE = 12;
  const DRAG_THRESHOLD = 8;

  /* ---------------- pure logic (unit-testable in Node) ---------------- */

  function validateLens(lens) {
    return lens === 'technical' ? 'technical' : 'executive';
  }

  function screenBucket(width) {
    return Number(width) <= 640 ? 'small' : 'large';
  }

  /* Safe-area insets (notch / home indicator): every bound below keeps the
     button EDGE px inside the safe area, never under a notch or indicator. */
  function normalizeInsets(insets) {
    const src = (insets && typeof insets === 'object') ? insets : {};
    const clean = (v) => {
      const n = Number(v);
      return Number.isFinite(n) && n > 0 ? n : 0;
    };
    return { top: clean(src.top), right: clean(src.right), bottom: clean(src.bottom), left: clean(src.left) };
  }

  function clampPosition(pos, vw, vh, size, insets) {
    const s = size || BTN_SIZE;
    const ins = normalizeInsets(insets);
    const minX = EDGE + ins.left;
    const minY = EDGE + ins.top;
    const maxX = Math.max(minX, vw - s - EDGE - ins.right);
    const maxY = Math.max(minY, vh - s - EDGE - ins.bottom);
    const x = Number(pos && pos.x);
    const y = Number(pos && pos.y);
    return {
      x: Math.min(maxX, Math.max(minX, Number.isFinite(x) ? x : maxX)),
      y: Math.min(maxY, Math.max(minY, Number.isFinite(y) ? y : minY))
    };
  }

  function snapPosition(pos, vw, vh, size, insets) {
    const s = size || BTN_SIZE;
    const ins = normalizeInsets(insets);
    const clamped = clampPosition(pos, vw, vh, s, ins);
    const centerX = clamped.x + s / 2;
    return {
      x: centerX <= vw / 2 ? EDGE + ins.left : Math.max(EDGE + ins.left, vw - s - EDGE - ins.right),
      y: clamped.y
    };
  }

  function initialPosition(vw, vh, topbarHeight, size, insets) {
    const s = size || BTN_SIZE;
    const ins = normalizeInsets(insets);
    const top = Number.isFinite(Number(topbarHeight)) && Number(topbarHeight) > 0
      ? Number(topbarHeight) + EDGE
      : 76;
    return clampPosition({ x: vw - s - EDGE - ins.right, y: Math.max(top, EDGE + ins.top) }, vw, vh, s, ins);
  }

  function keyboardMove(pos, key, shiftKey, vw, vh, size, insets) {
    const step = shiftKey ? 48 : 16;
    const next = { x: pos.x, y: pos.y };
    if (key === 'ArrowLeft') next.x -= step;
    else if (key === 'ArrowRight') next.x += step;
    else if (key === 'ArrowUp') next.y -= step;
    else if (key === 'ArrowDown') next.y += step;
    else return null;
    return clampPosition(next, vw, vh, size, insets);
  }

  function isDragMovement(dx, dy) {
    return Math.hypot(Number(dx) || 0, Number(dy) || 0) >= DRAG_THRESHOLD;
  }

  /* Pop-up placement: adjacent to the button, flipped/clamped in viewport. */
  function popupPlacement(btn, popW, popH, vw, vh, insets) {
    const ins = normalizeInsets(insets);
    const minX = EDGE + ins.left;
    const minY = EDGE + ins.top;
    const maxRight = vw - EDGE - ins.right;
    const maxBottom = vh - EDGE - ins.bottom;
    const w = Math.min(popW, Math.max(280, maxRight - minX));
    const h = Math.min(popH, Math.max(200, maxBottom - minY));
    let x = btn.x + BTN_SIZE - w; /* right-aligned with the button */
    let y = btn.y + BTN_SIZE + 8; /* below the button */
    if (y + h > maxBottom) y = btn.y - h - 8; /* flip above */
    x = Math.min(Math.max(minX, x), Math.max(minX, maxRight - w));
    y = Math.min(Math.max(minY, y), Math.max(minY, maxBottom - h));
    return { x, y, width: w };
  }

  function resultCountText(total, isEn) {
    const n = Number(total) || 0;
    if (isEn) return n === 1 ? '1 result found' : `${n} results found`;
    return n === 1 ? '1 resultado encontrado' : `${n} resultados encontrados`;
  }

  function sanitizePrefs(raw) {
    const p = (raw && typeof raw === 'object') ? raw : {};
    const tour = (p.tour && typeof p.tour === 'object') ? p.tour : {};
    const pos = (p.pos && typeof p.pos === 'object') ? p.pos : {};
    const cleanPos = (v) => (v && Number.isFinite(Number(v.x)) && Number.isFinite(Number(v.y)))
      ? { x: Number(v.x), y: Number(v.y) } : null;
    const cleanTour = (v) => (v === 'completed' || v === 'skipped') ? v : null;
    return {
      lastMode: (p.lastMode === 'executive' || p.lastMode === 'technical') ? p.lastMode : null,
      tourVersionSeen: Number.isFinite(Number(p.tourVersionSeen)) ? Number(p.tourVersionSeen) : 0,
      tour: { executive: cleanTour(tour.executive), technical: cleanTour(tour.technical) },
      pos: { small: cleanPos(pos.small), large: cleanPos(pos.large) }
    };
  }

  /* Full welcome on first visit / version bump; compact one-tap after. */
  function welcomeKind(prefs) {
    const p = sanitizePrefs(prefs);
    if (p.tourVersionSeen !== TOUR_VERSION) return 'full';
    if (!p.tour.executive && !p.tour.technical) return 'full';
    return 'compact';
  }

  /* Compact welcome derives from the validated state.nav.lens (the lens the
     panel is actually in), never from a possibly divergent prefs.lastMode. */
  function compactWelcomeLens(stateLens) {
    return validateLens(stateLens);
  }

  /* Skipping the welcome must not overwrite a divergent saved lastMode with
     the current lens; it only records the skip for the current lens. */
  function applySkipWelcome(prefs, stateLens) {
    const p = sanitizePrefs(prefs);
    const lens = validateLens(stateLens);
    if (!p.tour[lens]) p.tour[lens] = 'skipped';
    p.tourVersionSeen = TOUR_VERSION;
    if (!p.lastMode) p.lastMode = lens;
    return p;
  }

  /* Real mode-exclusive filter: the Thoth wave indicator 'val_tot' (SUS cost)
     exists only in Technical; thoth-wave-ui resets it to 'aih' when the panel
     renders in Executive. No other filter is adjusted by a lens switch.
     Accepts one indicator or every source that may carry it (wave state,
     select, URL ?ind=): any source saying 'val_tot' means the switch to
     Executive will adjust it, even if another source has not caught up. */
  function filtersWouldAdjustFor(nextLens, waveIndicator) {
    const indicators = Array.isArray(waveIndicator) ? waveIndicator : [waveIndicator];
    return validateLens(nextLens) === 'executive' && indicators.includes('val_tot');
  }

  /* Tour card placement: a target in the lower half gets a top sheet so the
     card never covers the highlighted element. */
  function tourCardPlacement(targetRect, vh) {
    if (!targetRect || !Number.isFinite(Number(vh)) || Number(vh) <= 0) return 'bottom';
    const center = (Number(targetRect.top) + Number(targetRect.bottom)) / 2;
    return center > Number(vh) * 0.55 ? 'top' : 'bottom';
  }

  /* Combobox ARIA is only expanded/controlled while a listbox actually
     exists in the DOM (no results / unavailable search = collapsed). */
  function comboboxAttrs(hasListbox, focusIdx) {
    const idx = Number(focusIdx);
    return {
      expanded: Boolean(hasListbox),
      controls: hasListbox ? 'wsGuideResults' : null,
      activeDescendant: hasListbox && Number.isFinite(idx) && idx >= 0 ? `wsGuideOpt-${idx}` : ''
    };
  }

  /* Defense in depth: a pop-up row is title + category ONLY. Excerpt,
     displayText and keywords from the index are dropped here, always. */
  function searchHitView(hit) {
    if (!hit || typeof hit !== 'object') return null;
    return {
      routeId: String(hit.routeId || ''),
      title: String(hit.title || ''),
      catLabel: String(hit.catLabel || '')
    };
  }

  /* Deterministic question normalization: chips ask in plain language
     ("O que é AIH?"), the index stores terms ("AIH"). Strip accents,
     punctuation and interrogative filler only; never invent synonyms. */
  function normalizeSearchQuery(raw) {
    const folded = String(raw || '').normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '').toLowerCase()
      .replace(/[?!.,;:()\"']/g, ' ');
    const filler = new Set(['o', 'que', 'e', 'eh', 'what', 'is', 'an', 'a', 'the', 'define', 'defina', 'significa']);
    const tokens = folded.split(/\s+/).filter(Boolean);
    const kept = tokens.filter((t) => !filler.has(t));
    return (kept.length ? kept : tokens).join(' ');
  }

  function suggestionsForLens(lens, isEn) {
    if (validateLens(lens) === 'technical') {
      return isEn
        ? ['Provenance', 'Denominator', 'Small cells', 'Reproducibility']
        : ['Procedência', 'Denominador', 'Células pequenas', 'Reprodutibilidade'];
    }
    return isEn
      ? ['Mental health', 'Scorpionism', 'COVID-19', 'What is an AIH?']
      : ['Saúde mental', 'Escorpionismo', 'COVID-19', 'O que é AIH?'];
  }

  /* ---------------- copy (pt-BR literals; EN = exact translation) ---------------- */

  const COPY = {
    pt: {
      openLabel: 'Abrir busca e tour guiado da Tríade',
      tooltip: 'Guia do painel — busca e tour',
      title: 'Guia do painel',
      close: 'Fechar',
      shortLine: 'Encontre seções e termos ou reveja o passo a passo.',
      searchLabel: 'Buscar seção, tema ou termo',
      tabSearch: 'Buscar',
      searchButton: 'Buscar',
      tabTour: 'Tour',
      exec: 'Executivo',
      tech: 'Técnico',
      modeGroup: 'Modo atual',
      noResult: (term) => `Nada encontrado para "${term}". Tente um tema, uma seção ou um termo como "AIH".`,
      clearSearch: 'Limpar busca',
      seeThemes: 'Ver os três temas',
      searchUnavailable: 'A busca não está disponível agora. Você ainda pode navegar pelos temas do painel.',
      tourTitle: 'Tour guiado',
      tourText: 'Reveja o passo a passo do modo atual ou troque de modo para ver o outro tour.',
      reviewTour: (mode) => `Rever tour do modo ${mode}`,
      switchAndTour: (mode) => `Trocar para ${mode} e ver o tour`,
      reposition: 'Reposicionar o símbolo da Tríade',
      modeAdjusted: 'Modo alterado. Alguns filtros foram ajustados para esta visualização.',
      welcomeTitle: 'Bem-vindo ao Observatório Pediátrico SIH/SUS',
      welcomeSupport: 'Internações de crianças e adolescentes de 0 a 17 anos, organizadas para leitura pública e análise técnica.',
      welcomeQuestion: 'Como você quer começar?',
      execCard: 'Leitura direta, em linguagem simples, para famílias, público e gestores.',
      execStart: 'Começar pelo Executivo',
      techCard: 'Método, dados e checagens para quem trabalha com sistemas, engenharia e ciência de dados.',
      techStart: 'Começar pelo Técnico',
      welcomeNotice: 'Os dados contam AIH de internação, não crianças únicas. A leitura é exploratória e não prova causa.',
      skipNow: 'Pular por agora',
      welcomeHelper: 'Você poderá buscar e rever o tour pelo símbolo da Tríade.',
      welcomeBack: 'Bem-vindo de volta',
      youWereIn: (mode) => `Você estava no modo ${mode}.`,
      enterMode: (mode) => `Entrar no modo ${mode}`,
      switchToMode: (mode) => `Trocar para o modo ${mode}`,
      reviewTourShort: 'Rever o tour',
      stepOf: (x, y) => `Passo ${x} de ${y}`,
      back: 'Voltar',
      next: 'Próximo',
      skipTour: 'Pular tour',
      startExploring: 'Começar a explorar',
      switchMidTour: (mode) => `Trocar para o modo ${mode}`,
      confirmSwitch: (mode) => `Trocar para o modo ${mode} e recomeçar o tour nesse modo? O tema e os filtros atuais serão mantidos.`,
      confirmSwitchAdjusted: ' Alguns filtros serão ajustados para esta visualização.',
      confirmYes: 'Trocar e recomeçar',
      confirmNo: 'Continuar neste tour',
      check: 'Confira:',
      tryIt: 'Experimente:'
    },
    en: {
      openLabel: 'Open Triad search and guided tour',
      tooltip: 'Panel guide — search and tour',
      title: 'Panel guide',
      close: 'Close',
      shortLine: 'Find sections and terms or review the step by step.',
      searchLabel: 'Search section, topic or term',
      tabSearch: 'Search',
      searchButton: 'Search',
      tabTour: 'Tour',
      exec: 'Executive',
      tech: 'Technical',
      modeGroup: 'Current mode',
      noResult: (term) => `Nothing found for "${term}". Try a topic, a section or a term such as "AIH".`,
      clearSearch: 'Clear search',
      seeThemes: 'See the three topics',
      searchUnavailable: 'Search is not available right now. You can still browse the panel topics.',
      tourTitle: 'Guided tour',
      tourText: 'Review the step by step for the current mode or switch modes to see the other tour.',
      reviewTour: (mode) => `Review the ${mode} mode tour`,
      switchAndTour: (mode) => `Switch to ${mode} and see the tour`,
      reposition: 'Reposition the Triad symbol',
      modeAdjusted: 'Mode changed. Some filters were adjusted for this view.',
      welcomeTitle: 'Welcome to the SIH/SUS Pediatric Observatory',
      welcomeSupport: 'Hospital admissions of children and adolescents aged 0 to 17, organized for public reading and technical analysis.',
      welcomeQuestion: 'How do you want to start?',
      execCard: 'Direct reading, in plain language, for families, the public and managers.',
      execStart: 'Start with Executive',
      techCard: 'Method, data and checks for people who work with systems, engineering and data science.',
      techStart: 'Start with Technical',
      welcomeNotice: 'The data count admission AIHs, not unique children. The reading is exploratory and does not prove cause.',
      skipNow: 'Skip for now',
      welcomeHelper: 'You can search and review the tour through the Triad symbol.',
      welcomeBack: 'Welcome back',
      youWereIn: (mode) => `You were in ${mode} mode.`,
      enterMode: (mode) => `Enter ${mode} mode`,
      switchToMode: (mode) => `Switch to ${mode} mode`,
      reviewTourShort: 'Review the tour',
      stepOf: (x, y) => `Step ${x} of ${y}`,
      back: 'Back',
      next: 'Next',
      skipTour: 'Skip tour',
      startExploring: 'Start exploring',
      switchMidTour: (mode) => `Switch to ${mode} mode`,
      confirmSwitch: (mode) => `Switch to ${mode} mode and restart the tour in that mode? The current topic and filters will be kept.`,
      confirmSwitchAdjusted: ' Some filters will be adjusted for this view.',
      confirmYes: 'Switch and restart',
      confirmNo: 'Continue this tour',
      check: 'Check:',
      tryIt: 'Try it:'
    }
  };

  /* Tour steps: literal copy + real target selector chains (first visible
     match is highlighted; no match = step shown without highlight). */
  const TOURS = {
    executive: [
      {
        targets: ['#unifiedNicheSection', '.ws-niche-chip-group'],
        pt: { title: 'Escolha um tema', body: 'Comece por um dos três temas: saúde mental em Montes Claros, escorpionismo em Minas Gerais ou COVID-19 em Minas Gerais.', tryIt: 'toque em um tema para ver os números dele.' },
        en: { title: 'Choose a topic', body: 'Start with one of the three topics: mental health in Montes Claros, scorpionism in Minas Gerais or COVID-19 in Minas Gerais.', tryIt: 'tap a topic to see its numbers.' }
      },
      {
        targets: ['#unifiedNicheSection .uc-card', '.ws-kpi-grid .kpi-tile', '.kpi-tile'],
        pt: { title: 'Leia o número principal', body: 'O número principal conta internações registradas em AIH. Uma mesma criança pode ter mais de uma internação.', check: 'antes de comparar, veja o tema e o período mostrados na tela.' },
        en: { title: 'Read the headline number', body: 'The headline number counts admissions recorded in AIHs. The same child may have more than one admission.', check: 'before comparing, look at the topic and period shown on screen.' }
      },
      {
        targets: ['[data-bc-period]', '.ws-wave-toolbar', '.epi-filter-bar'],
        pt: { title: 'Ajuste e compare com cuidado', body: 'Use os filtros da tela para mudar o recorte e observe o que muda nos gráficos.', check: 'compare períodos e grupos semelhantes; recortes diferentes podem contar histórias diferentes.' },
        en: { title: 'Adjust and compare with care', body: 'Use the on-screen filters to change the slice and watch what changes in the charts.', check: 'compare similar periods and groups; different slices can tell different stories.' }
      },
      {
        targets: ['.ws-thoth-guardrail', '.ws-page-header-aside', '.ws-cover-rail'],
        pt: { title: 'Veja o que o dado não diz', body: 'Uma subida ou queda mostra um sinal para investigar. Ela não prova, sozinha, o motivo da mudança.', check: 'leia o aviso de limitações antes de tirar uma conclusão ou compartilhar um número.' },
        en: { title: 'See what the data does not say', body: 'A rise or fall shows a signal to investigate. On its own, it does not prove the reason for the change.', check: 'read the limitations notice before drawing a conclusion or sharing a number.' }
      },
      {
        targets: ['#wsPanelGuideBtn'],
        pt: { title: 'Encontre algo rápido', body: 'Toque no símbolo da Tríade para buscar um tema, uma seção ou um termo e para rever este tour quando quiser.' },
        en: { title: 'Find something fast', body: 'Tap the Triad symbol to search for a topic, a section or a term and to review this tour whenever you want.' }
      }
    ],
    technical: [
      {
        targets: ['.chart-meta-bar', '.ws-page-header-aside', '.ws-cover-rail'],
        pt: { title: 'Comece pela unidade de análise', body: 'A unidade contada é a AIH de internação de crianças e adolescentes de 0 a 17 anos, não a pessoa única.', check: 'qualquer leitura de incidência, prevalência ou risco precisa de denominador e desenho próprios; não derive isso da contagem de AIH.' },
        en: { title: 'Start with the unit of analysis', body: 'The counted unit is the admission AIH of children and adolescents aged 0 to 17, not the unique person.', check: 'any reading of incidence, prevalence or risk needs its own denominator and design; do not derive that from the AIH count.' }
      },
      {
        targets: ['.chart-meta-bar', '.ws-telemetry-bar', '.ws-triad-seal-bar'],
        pt: { title: 'Confira procedência e recorte', body: 'Antes de analisar, identifique fonte, período, nicho e filtros ativos exibidos no painel.', check: 'registre esse recorte junto de qualquer número que for reutilizar fora daqui.' },
        en: { title: 'Check provenance and slice', body: 'Before analyzing, identify the source, period, niche and active filters shown in the panel.', check: 'record that slice alongside any number you reuse elsewhere.' }
      },
      {
        targets: ['.chart-meta-bar', '.ws-kpi-grid'],
        pt: { title: 'Valide numerador e denominador', body: 'Numerador, denominador e filtros precisam descrever o mesmo universo, período e território.', check: 'se um filtro muda só parte da tela, trate a comparação como inválida até confirmar a coerência do recorte.' },
        en: { title: 'Validate numerator and denominator', body: 'Numerator, denominator and filters must describe the same universe, period and territory.', check: 'if a filter changes only part of the screen, treat the comparison as invalid until you confirm the slice is coherent.' }
      },
      {
        targets: ['.r3-mini-legend', '.ws-page-header-aside'],
        pt: { title: 'Trate células pequenas', body: 'Valores suprimidos protegem recortes muito pequenos e não significam zero.', check: 'não tente recuperar célula suprimida por subtração de totais ou cruzamento de filtros.' },
        en: { title: 'Handle small cells', body: 'Suppressed values protect very small slices and do not mean zero.', check: 'do not try to recover a suppressed cell by subtracting totals or crossing filters.' }
      },
      {
        targets: ['[data-wave-export]', '[data-bc-export]', '#wsToolsBtn'],
        pt: { title: 'Reproduza antes de concluir', body: 'Anote nicho, período, filtros, data de acesso e qualquer exportação usada na análise.', check: 'outra pessoa deve conseguir chegar ao mesmo recorte a partir dessas informações.' },
        en: { title: 'Reproduce before concluding', body: 'Write down the niche, period, filters, access date and any export used in the analysis.', check: 'another person should be able to reach the same slice from that information.' }
      },
      {
        targets: ['.ws-thoth-guardrail', '.ws-page-header-aside'],
        pt: { title: 'Separe sinal de causa', body: 'Variações podem refletir demanda, acesso, registro, codificação ou organização do cuidado, além de mudança real do fenômeno.', check: 'trate achados como hipóteses exploratórias até validação com fonte, método e contexto adequados.' },
        en: { title: 'Separate signal from cause', body: 'Variations may reflect demand, access, recording, coding or care organization, besides real change in the phenomenon.', check: 'treat findings as exploratory hypotheses until validation with adequate source, method and context.' }
      }
    ]
  };

  const pure = {
    TOUR_VERSION, PREFS_KEY, validateLens, screenBucket, clampPosition,
    snapPosition, initialPosition, keyboardMove, isDragMovement,
    popupPlacement, resultCountText, sanitizePrefs, welcomeKind,
    normalizeInsets, compactWelcomeLens, applySkipWelcome,
    filtersWouldAdjustFor, tourCardPlacement, comboboxAttrs,
    searchHitView, suggestionsForLens, normalizeSearchQuery, COPY, TOURS
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = pure;
  if (!global || !global.document) return;

  /* ---------------- DOM implementation ---------------- */

  const doc = global.document;
  let ctxRef = null;
  let wrapEl = null;
  let btnEl = null;
  let dialogWrapEl = null;
  let view = null; /* null | 'welcome' | 'panel' | 'tour' */
  let tab = 'search';
  let query = '';
  let focusIdx = -1;
  let tourLens = 'executive';
  let tourIdx = 0;
  let tourConfirmSwitch = false;
  let notice = '';
  let entryWelcomeShown = false;
  let lastLang = null;
  let prefs = loadPrefs();
  let pos = null;
  let suppressClick = false;
  let saveTimer = null;
  let highlightedEl = null;
  let lastBucket = null;
  let cachedInsets = null;
  let dragRaf = 0;
  let pendingPos = null;

  function loadPrefs() {
    try {
      const raw = global.localStorage && global.localStorage.getItem(PREFS_KEY);
      return sanitizePrefs(raw ? JSON.parse(raw) : null);
    } catch (e) { return sanitizePrefs(null); }
  }

  function savePrefs() {
    try {
      if (global.localStorage) global.localStorage.setItem(PREFS_KEY, JSON.stringify(prefs));
    } catch (e) { /* session-only, silently */ }
  }

  function isEn() { return Boolean(ctxRef && ctxRef.isEn); }
  function copy() { return isEn() ? COPY.en : COPY.pt; }
  function esc(s) {
    return ctxRef && ctxRef.escapeHtml ? ctxRef.escapeHtml(s)
      : String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
        .replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function stateLens() {
    const nav = ctxRef && ctxRef.state && ctxRef.state.nav;
    return nav && nav.lens;
  }
  function currentLens() {
    return validateLens(stateLens());
  }
  function modeName(lens) { return lens === 'technical' ? copy().tech : copy().exec; }
  function reducedMotion() {
    return Boolean(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }
  function sealImg(size) {
    if (global.WS_TRIAD_SEAL && typeof global.WS_TRIAD_SEAL.renderOfficialSealImg === 'function') {
      return global.WS_TRIAD_SEAL.renderOfficialSealImg(isEn(), 'IN DEVELOPMENT', size)
        .replace(/alt="[^"]*"/, 'alt=""');
    }
    return `<img class="ws-triad-seal-img" src="assets/brand/triad-seal-in-development.png" width="${size}" height="${size}" alt="" decoding="sync" loading="eager" />`;
  }
  function bindSealFallback(scope) {
    scope.querySelectorAll('img.ws-triad-seal-img').forEach((img) => {
      img.addEventListener('error', () => {
        const span = doc.createElement('span');
        span.className = 'ws-guide-seal-fallback';
        span.textContent = 'Tríade';
        img.replaceWith(span);
      }, { once: true });
    });
  }

  function setLens(lens) {
    const next = validateLens(lens);
    if (ctxRef && ctxRef.state) {
      if (!ctxRef.state.nav || typeof ctxRef.state.nav !== 'object') ctxRef.state.nav = {};
      ctxRef.state.nav.lens = next;
      if (typeof ctxRef.saveState === 'function') ctxRef.saveState();
    }
    prefs.lastMode = next;
    savePrefs();
    return next;
  }

  function filtersWouldAdjust(nextLens) {
    const wave = global.__thothWaveState;
    const sel = doc.getElementById('thothWaveIndSel');
    /* Third source: a deep link (?ind=val_tot) can reach a route where the
       wave state/select do not exist yet; rendering in Executive would
       still reset the indicator, so the notice must fire from the URL too. */
    let urlIndicator = null;
    try {
      urlIndicator = new URLSearchParams(global.location.search).get('ind');
    } catch (e) { urlIndicator = null; }
    return filtersWouldAdjustFor(nextLens, [
      wave && wave.indicator,
      sel && sel.value,
      urlIndicator
    ]);
  }

  function setScrollLock(locked) {
    if (!global.WS_SCROLL_MANAGER) return;
    if (!locked && doc.getElementById('wsMobileDrawer')) return; /* drawer owns the lock */
    global.WS_SCROLL_MANAGER.setDrawerScrollLock(locked);
  }

  /* ----- floating button position ----- */

  /* Read env(safe-area-inset-*) through a probe element (custom properties
     do not reliably resolve env() when read back). */
  function safeInsets() {
    if (cachedInsets) return cachedInsets;
    if (!doc.body) return normalizeInsets(null);
    const probe = doc.createElement('div');
    probe.style.cssText = 'position:fixed;visibility:hidden;pointer-events:none;'
      + 'padding-top:env(safe-area-inset-top,0px);padding-right:env(safe-area-inset-right,0px);'
      + 'padding-bottom:env(safe-area-inset-bottom,0px);padding-left:env(safe-area-inset-left,0px);';
    doc.body.appendChild(probe);
    const cs = global.getComputedStyle(probe);
    const insets = normalizeInsets({
      top: parseFloat(cs.paddingTop), right: parseFloat(cs.paddingRight),
      bottom: parseFloat(cs.paddingBottom), left: parseFloat(cs.paddingLeft)
    });
    probe.remove();
    cachedInsets = insets;
    return insets;
  }

  function applyPos() {
    if (!btnEl || !pos) return;
    btnEl.style.transform = `translate3d(${Math.round(pos.x)}px, ${Math.round(pos.y)}px, 0)`;
  }

  function persistPosBucket(bucket) {
    prefs.pos[bucket] = { x: pos.x, y: pos.y };
    savePrefs();
  }

  function persistPos() {
    persistPosBucket(screenBucket(global.innerWidth));
  }

  function resolvePos() {
    const bucket = screenBucket(global.innerWidth);
    lastBucket = bucket;
    const saved = prefs.pos[bucket];
    if (saved) {
      pos = clampPosition(saved, global.innerWidth, global.innerHeight, BTN_SIZE, safeInsets());
    } else {
      const topbar = doc.getElementById('wsTopbar');
      const h = topbar ? topbar.getBoundingClientRect().height : 0;
      pos = initialPosition(global.innerWidth, global.innerHeight, h, BTN_SIZE, safeInsets());
    }
    applyPos();
  }

  function reposition() {
    const topbar = doc.getElementById('wsTopbar');
    const h = topbar ? topbar.getBoundingClientRect().height : 0;
    pos = initialPosition(global.innerWidth, global.innerHeight, h, BTN_SIZE, safeInsets());
    applyPos();
    persistPos();
    if (btnEl) btnEl.focus();
  }

  function bindButton() {
    let drag = null;
    btnEl.addEventListener('pointerdown', (e) => {
      if (drag || e.isPrimary === false) return;
      if (e.button !== undefined && e.button !== 0) return;
      btnEl.classList.remove('is-snapping');
      try { btnEl.setPointerCapture(e.pointerId); } catch (err) {}
      drag = { id: e.pointerId, startX: e.clientX, startY: e.clientY, origX: pos.x, origY: pos.y, moved: false, insets: safeInsets() };
    });
    btnEl.addEventListener('pointermove', (e) => {
      if (e.getCoalescedEvents) { const c = e.getCoalescedEvents(); if (c.length) e = c[c.length - 1]; }
      if (!drag || e.pointerId !== drag.id) return;
      const dx = e.clientX - drag.startX;
      const dy = e.clientY - drag.startY;
      if (!drag.moved && isDragMovement(dx, dy)) {
        drag.moved = true;
        btnEl.classList.add('is-dragging');
        try { btnEl.setPointerCapture(e.pointerId); } catch (err) {}
      }
      if (drag.moved) {
        pendingPos = clampPosition({ x: drag.origX + dx, y: drag.origY + dy }, global.innerWidth, global.innerHeight, BTN_SIZE, drag.insets);
        if (!dragRaf) {
          dragRaf = global.requestAnimationFrame(() => {
            dragRaf = 0;
            if (pendingPos) { pos = pendingPos; pendingPos = null; applyPos(); }
          });
        }
      }
    });
    const endDrag = (e) => {
      if (!drag || e.pointerId !== drag.id) return;
      const wasDrag = drag.moved;
      const dragInsets = drag.insets;
      drag = null;
      if (dragRaf) { global.cancelAnimationFrame(dragRaf); dragRaf = 0; }
      if (pendingPos) { pos = pendingPos; pendingPos = null; }
      btnEl.classList.remove('is-dragging');
      if (wasDrag) {
        pos = snapPosition(pos, global.innerWidth, global.innerHeight, BTN_SIZE, dragInsets);
        if (!reducedMotion()) btnEl.classList.add('is-snapping');
        applyPos();
        setTimeout(() => btnEl.classList.remove('is-snapping'), 190);
        persistPos();
        suppressClick = true;
        setTimeout(() => { suppressClick = false; }, 350);
      }
    };
    btnEl.addEventListener('pointerup', endDrag);
    btnEl.addEventListener('pointercancel', endDrag);

    btnEl.addEventListener('click', () => {
      if (suppressClick) return;
      if (view === 'panel') closeAll(true);
      else if (!view) openPanel('search');
    });

    btnEl.addEventListener('keydown', (e) => {
      const next = keyboardMove(pos, e.key, e.shiftKey, global.innerWidth, global.innerHeight, BTN_SIZE, safeInsets());
      if (next) {
        e.preventDefault();
        pos = next;
        applyPos();
        if (saveTimer) clearTimeout(saveTimer);
        saveTimer = setTimeout(persistPos, 400);
      }
    });
    btnEl.addEventListener('blur', () => { if (pos) persistPos(); });

    global.addEventListener('resize', () => {
      cachedInsets = null;
      if (!pos) return;
      const bucket = screenBucket(global.innerWidth);
      if (lastBucket && bucket !== lastBucket) {
        persistPosBucket(lastBucket);
        lastBucket = bucket;
        resolvePos();
      } else {
        pos = clampPosition(pos, global.innerWidth, global.innerHeight, BTN_SIZE, safeInsets());
        applyPos();
      }
      if (view === 'panel') positionPanel();
      if (view === 'tour') positionTourCard();
    }, { passive: true });
  }

  /* ----- dialog rendering ----- */

  function headerHtml() {
    const c = copy();
    return `
      <div class="ws-guide-head">
        <span class="ws-guide-head-seal" aria-hidden="true">${sealImg(34)}</span>
        <h2 id="wsGuideTitle" class="ws-guide-title" tabindex="-1">${esc(c.title)}</h2>
        <button type="button" class="ws-guide-close" data-guide-action="close" aria-label="${esc(c.close)}">✕</button>
      </div>`;
  }

  function computeSearch() {
    if (!global.WS_SEARCH || typeof global.WS_SEARCH.searchProject !== 'function') {
      return { status: 'unavailable', groups: [], total: 0, res: null };
    }
    let res;
    try {
      res = global.WS_SEARCH.searchProject(ctxRef, normalizeSearchQuery(query));
    } catch (e) {
      return { status: 'unavailable', groups: [], total: 0, res: null };
    }
    const groups = (res.groups || []).map((g) => ({
      catLabel: g.catLabel,
      items: (g.items || []).map(searchHitView).filter(Boolean)
    })).filter((g) => g.items.length);
    const total = groups.reduce((acc, g) => acc + g.items.length, 0);
    return { status: total > 0 ? 'results' : 'empty', groups, total, res };
  }

  function searchResultsHtml(search) {
    const c = copy();
    const { status, groups, total, res } = search || computeSearch();
    if (status === 'unavailable') {
      return `<p class="ws-guide-empty" id="wsGuideStatus" role="status">${esc(c.searchUnavailable)}</p>`;
    }
    if (query.trim() && total === 0) {
      return `
        <p class="ws-guide-empty">${esc(c.noResult(query.trim()))}</p>
        <div class="ws-guide-actions">
          <button type="button" data-guide-action="clear-search">${esc(c.clearSearch)}</button>
          <button type="button" data-guide-action="see-themes">${esc(c.seeThemes)}</button>
        </div>`;
    }
    let flat = -1;
    /* Valid listbox children only: group (labelled by category; the visible
       category line is aria-hidden to avoid duplication) > option. Options
       carry tabindex="-1": focus stays in the combobox input and moves via
       aria-activedescendant, never by Tab. */
    return `
      <p class="ws-guide-status" id="wsGuideStatus" role="status" aria-live="polite">${esc(resultCountText(total, isEn()))}</p>
      <div class="ws-guide-results" id="wsGuideResults" role="listbox" aria-label="${esc(c.tabSearch)}">
        ${groups.map((g) => `
          <div role="group" aria-label="${esc(g.catLabel)}">
            <p class="q-eyebrow ws-guide-cat" aria-hidden="true">${esc(g.catLabel)}</p>
            ${g.items.map((hit) => {
              flat += 1;
              const focused = flat === focusIdx;
              return `<button type="button" tabindex="-1" id="wsGuideOpt-${flat}" role="option" aria-selected="${focused}" class="ws-guide-hit${focused ? ' focused' : ''}" data-guide-route="${esc(hit.routeId)}" data-guide-idx="${flat}">
                <strong>${global.WS_SEARCH.highlightEscaped(hit.title, res.query || query, esc)}</strong>
                <span class="ws-guide-hit-cat">${esc(hit.catLabel)}</span>
              </button>`;
            }).join('')}
          </div>`).join('')}
      </div>`;
  }

  function panelHtml() {
    const c = copy();
    const lens = currentLens();
    const suggestions = suggestionsForLens(lens, isEn());
    const search = tab === 'search' ? computeSearch() : null;
    const combo = comboboxAttrs(Boolean(search && search.status === 'results'), focusIdx);
    return `
      <div class="ws-guide-backdrop" data-guide-backdrop="panel">
        <div class="ws-guide-pop" id="wsGuideDialog" role="dialog" aria-modal="true" aria-labelledby="wsGuideTitle">
          ${headerHtml()}
          <p class="ws-guide-short">${esc(c.shortLine)}</p>
          <div class="ws-guide-segmented" role="group" aria-label="${esc(c.modeGroup)}">
            <button type="button" data-guide-lens="executive" aria-pressed="${lens === 'executive'}" class="${lens === 'executive' ? 'active' : ''}">${esc(c.exec)}</button>
            <button type="button" data-guide-lens="technical" aria-pressed="${lens === 'technical'}" class="${lens === 'technical' ? 'active' : ''}">${esc(c.tech)}</button>
          </div>
          ${notice ? `<p class="ws-guide-notice" role="status">${esc(notice)}</p>` : ''}
          <div class="ws-guide-tabs" role="tablist" aria-label="${esc(c.title)}">
            <button type="button" role="tab" id="wsGuideTabSearch" aria-selected="${tab === 'search'}" aria-controls="wsGuidePanelSearch" tabindex="${tab === 'search' ? '0' : '-1'}" data-guide-tab="search" class="${tab === 'search' ? 'active' : ''}">${esc(c.tabSearch)}</button>
            <button type="button" role="tab" id="wsGuideTabTour" aria-selected="${tab === 'tour'}" aria-controls="wsGuidePanelTour" tabindex="${tab === 'tour' ? '0' : '-1'}" data-guide-tab="tour" class="${tab === 'tour' ? 'active' : ''}">${esc(c.tabTour)}</button>
          </div>
          ${tab === 'search' ? `
            <div role="tabpanel" id="wsGuidePanelSearch" aria-labelledby="wsGuideTabSearch">
              <label class="ws-guide-search-label" for="wsGuideSearchInput">${esc(c.searchLabel)}</label>
              <div class="ws-guide-search-row">
                <input id="wsGuideSearchInput" type="text" role="combobox" aria-autocomplete="list" aria-expanded="${combo.expanded}"
                  ${combo.controls ? `aria-controls="${combo.controls}"` : ''} aria-activedescendant="${combo.activeDescendant}"
                  value="${esc(query)}" placeholder="${esc(c.searchLabel)}" autocomplete="off" enterkeyhint="search" />
                <button type="button" id="wsGuideSearchBtn" class="ws-guide-search-btn${query.trim() ? ' is-active' : ''}" data-guide-search-submit aria-label="${esc(c.searchButton)}">${esc(c.searchButton)}</button>
              </div>
              <div class="ws-guide-suggestions">
                ${suggestions.map((s) => `<button type="button" data-guide-suggestion="${esc(s)}">${esc(s)}</button>`).join('')}
              </div>
              <div id="wsGuideResultsWrap">${searchResultsHtml(search)}</div>
            </div>` : `
            <div role="tabpanel" id="wsGuidePanelTour" aria-labelledby="wsGuideTabTour">
              <h3 class="ws-guide-tour-h">${esc(c.tourTitle)}</h3>
              <p class="ws-guide-short">${esc(c.tourText)}</p>
              <div class="ws-guide-actions ws-guide-actions-col">
                <button type="button" data-guide-action="review-tour">${esc(c.reviewTour(modeName(lens)))}</button>
                <button type="button" data-guide-action="switch-tour">${esc(c.switchAndTour(modeName(lens === 'technical' ? 'executive' : 'technical')))}</button>
                <button type="button" data-guide-action="reposition">${esc(c.reposition)}</button>
              </div>
            </div>`}
          ${tab === 'search'
            ? '<div role="tabpanel" id="wsGuidePanelTour" aria-labelledby="wsGuideTabTour" hidden></div>'
            : '<div role="tabpanel" id="wsGuidePanelSearch" aria-labelledby="wsGuideTabSearch" hidden></div>'}
        </div>
      </div>`;
  }

  function welcomeHtml() {
    const c = copy();
    if (welcomeKind(prefs) === 'compact') {
      const last = compactWelcomeLens(stateLens());
      const other = last === 'technical' ? 'executive' : 'technical';
      return `
      <div class="ws-guide-backdrop" data-guide-backdrop="welcome">
        <div class="ws-guide-pop ws-guide-welcome" id="wsGuideDialog" role="dialog" aria-modal="true" aria-labelledby="wsGuideTitle">
          ${headerHtml()}
          <div class="ws-guide-welcome-seal" aria-hidden="true">${sealImg(56)}</div>
          <h3 class="ws-guide-welcome-h">${esc(c.welcomeBack)}</h3>
          <p class="ws-guide-short">${esc(c.youWereIn(modeName(last)))}</p>
          <div class="ws-guide-welcome-footer">
            <div class="ws-guide-actions ws-guide-actions-col">
              <button type="button" class="btn-primary" data-guide-action="welcome-enter">${esc(c.enterMode(modeName(last)))}</button>
              <button type="button" data-guide-action="welcome-switch">${esc(c.switchToMode(modeName(other)))}</button>
              <button type="button" data-guide-action="welcome-review">${esc(c.reviewTourShort)}</button>
              <button type="button" data-guide-action="welcome-skip">${esc(c.skipNow)}</button>
            </div>
          </div>
        </div>
      </div>`;
    }
    return `
      <div class="ws-guide-backdrop" data-guide-backdrop="welcome">
        <div class="ws-guide-pop ws-guide-welcome" id="wsGuideDialog" role="dialog" aria-modal="true" aria-labelledby="wsGuideWelcomeTitle">
          <div class="ws-guide-head">
            <span class="ws-guide-head-seal" aria-hidden="true">${sealImg(34)}</span>
            <h2 id="wsGuideTitle" class="ws-guide-title" tabindex="-1">${esc(c.title)}</h2>
            <button type="button" class="ws-guide-close" data-guide-action="welcome-skip" aria-label="${esc(c.close)}">✕</button>
          </div>
          <div class="ws-guide-welcome-seal" aria-hidden="true">${sealImg(64)}</div>
          <h3 id="wsGuideWelcomeTitle" class="ws-guide-welcome-h" tabindex="-1">${esc(c.welcomeTitle)}</h3>
          <p class="ws-guide-short">${esc(c.welcomeSupport)}</p>
          <p class="ws-guide-question">${esc(c.welcomeQuestion)}</p>
          <div class="ws-guide-mode-cards">
            <div class="ws-guide-mode-card">
              <strong>${esc(c.exec)}</strong>
              <p>${esc(c.execCard)}</p>
              <button type="button" class="btn-primary" data-guide-action="welcome-exec">${esc(c.execStart)}</button>
            </div>
            <div class="ws-guide-mode-card">
              <strong>${esc(c.tech)}</strong>
              <p>${esc(c.techCard)}</p>
              <button type="button" class="btn-primary" data-guide-action="welcome-tech">${esc(c.techStart)}</button>
            </div>
          </div>
          <p class="ws-guide-notice">${esc(c.welcomeNotice)}</p>
          <p class="ws-guide-helper">${esc(c.welcomeHelper)}</p>
          <div class="ws-guide-welcome-footer">
            <div class="ws-guide-actions">
              <button type="button" data-guide-action="welcome-skip">${esc(c.skipNow)}</button>
            </div>
          </div>
        </div>
      </div>`;
  }

  function tourHtml() {
    const c = copy();
    const steps = TOURS[tourLens];
    const step = steps[tourIdx];
    const s = isEn() ? step.en : step.pt;
    const other = tourLens === 'technical' ? 'executive' : 'technical';
    const extra = s.check
      ? `<p class="ws-guide-step-extra"><strong>${esc(c.check)}</strong> ${esc(s.check)}</p>`
      : (s.tryIt ? `<p class="ws-guide-step-extra"><strong>${esc(c.tryIt)}</strong> ${esc(s.tryIt)}</p>` : '');
    if (tourConfirmSwitch) {
      const adjusted = filtersWouldAdjust(other) ? c.confirmSwitchAdjusted : '';
      return `
      <div class="ws-guide-tour-card" id="wsGuideDialog" role="dialog" aria-modal="false" aria-labelledby="wsGuideTitle">
        ${headerHtml()}
        <p class="ws-guide-step-body">${esc(c.confirmSwitch(modeName(other)) + adjusted)}</p>
        <div class="ws-guide-actions">
          <button type="button" class="btn-primary" data-guide-action="tour-switch-yes">${esc(c.confirmYes)}</button>
          <button type="button" data-guide-action="tour-switch-no">${esc(c.confirmNo)}</button>
        </div>
      </div>`;
    }
    return `
      <div class="ws-guide-tour-card" id="wsGuideDialog" role="dialog" aria-modal="false" aria-labelledby="wsGuideTitle">
        ${headerHtml()}
        <p class="ws-guide-step-count" role="status" aria-live="polite">${esc(c.stepOf(tourIdx + 1, steps.length))} · ${esc(s.title)}</p>
        <h3 class="ws-guide-step-title">${esc(s.title)}</h3>
        <p class="ws-guide-step-body">${esc(s.body)}</p>
        ${extra}
        <div class="ws-guide-dots" aria-hidden="true">${steps.map((_, i) => `<span class="${i === tourIdx ? 'active' : ''}"></span>`).join('')}</div>
        <div class="ws-guide-actions">
          <button type="button" data-guide-action="tour-back" ${tourIdx === 0 ? 'disabled' : ''}>${esc(c.back)}</button>
          ${tourIdx === steps.length - 1
            ? `<button type="button" class="btn-primary" data-guide-action="tour-finish">${esc(c.startExploring)}</button>`
            : `<button type="button" class="btn-primary" data-guide-action="tour-next">${esc(c.next)}</button>`}
          <button type="button" data-guide-action="tour-skip">${esc(c.skipTour)}</button>
          <button type="button" data-guide-action="tour-switch">${esc(c.switchMidTour(modeName(other)))}</button>
        </div>
      </div>`;
  }

  function clearHighlight() {
    if (highlightedEl) highlightedEl.classList.remove('ws-guide-highlight');
    highlightedEl = null;
  }

  function positionTourCard() {
    const card = doc.getElementById('wsGuideDialog');
    if (!card || view !== 'tour') return;
    const placement = highlightedEl
      ? tourCardPlacement(highlightedEl.getBoundingClientRect(), global.innerHeight)
      : 'bottom';
    card.classList.toggle('is-top', placement === 'top');
  }

  function applyTourHighlight() {
    /* Tour is non-modal: no welcome/panel backdrop may darken it. */
    doc.querySelectorAll('.ws-guide-backdrop').forEach((el) => el.remove());
    clearHighlight();
    if (view !== 'tour' || tourConfirmSwitch) { positionTourCard(); return; }
    const step = TOURS[tourLens][tourIdx];
    for (const sel of step.targets) {
      const el = doc.querySelector(sel);
      if (el && (el.offsetParent !== null || el === btnEl)) {
        highlightedEl = el;
        el.classList.add('ws-guide-highlight');
        const placement = tourCardPlacement(el.getBoundingClientRect(), global.innerHeight);
        const card = doc.getElementById('wsGuideDialog');
        if (card) card.classList.toggle('is-top', placement === 'top');
        el.scrollIntoView({
          behavior: reducedMotion() ? 'auto' : 'smooth',
          block: placement === 'top' ? 'end' : 'center'
        });
        return;
      }
    }
    /* No real target on this layout: step shows without highlight. */
    positionTourCard();
  }

  function positionPanel() {
    const pop = doc.getElementById('wsGuideDialog');
    if (!pop || !pos) return;
    if (global.innerWidth <= 640) {
      pop.style.left = ''; pop.style.top = ''; pop.style.width = '';
      return;
    }
    const rect = pop.getBoundingClientRect();
    const placed = popupPlacement(pos, 400, rect.height || 480, global.innerWidth, global.innerHeight, safeInsets());
    pop.style.width = `${placed.width}px`;
    pop.style.left = `${placed.x}px`;
    pop.style.top = `${placed.y}px`;
  }

  function renderDialog(focusSelector) {
    if (!dialogWrapEl) return;
    if (!view) {
      dialogWrapEl.innerHTML = '';
      clearHighlight();
      return;
    }
    dialogWrapEl.innerHTML = view === 'welcome' ? welcomeHtml()
      : view === 'tour' ? tourHtml() : panelHtml();
    bindSealFallback(dialogWrapEl);
    bindDialogEvents();
    if (view === 'panel') positionPanel();
    if (view === 'tour') applyTourHighlight();
    if (btnEl) btnEl.setAttribute('aria-expanded', view === 'panel' ? 'true' : 'false');
    if (focusSelector) {
      const target = dialogWrapEl.querySelector(focusSelector);
      if (target) setTimeout(() => target.focus(), 20);
    }
  }

  /* ----- state transitions ----- */

  function openPanel(whichTab) {
    view = 'panel';
    tab = whichTab === 'tour' ? 'tour' : 'search';
    notice = '';
    setScrollLock(true);
    const mobile = global.innerWidth <= 640;
    renderDialog(tab === 'search' && !mobile ? '#wsGuideSearchInput' : '#wsGuideTitle');
  }

  function cleanupGuideOverlay() {
    /* Live failure 2027-01-01: darkening/highlight survived tour end.
       Sweep the whole document, not only the tracked nodes, so a stale
       backdrop/card/highlight can never leave the page unreadable. */
    clearHighlight();
    doc.querySelectorAll('.ws-guide-highlight, .ws-guide-arrived')
      .forEach((el) => el.classList.remove('ws-guide-highlight', 'ws-guide-arrived'));
    doc.querySelectorAll('.ws-guide-backdrop, .ws-guide-tour-card, .ws-guide-pop')
      .forEach((el) => el.remove());
    if (dialogWrapEl) dialogWrapEl.innerHTML = '';
    if (doc.body) doc.body.style.overflow = '';
  }

  function closeAll(returnFocus) {
    view = null;
    tourConfirmSwitch = false;
    notice = '';
    setScrollLock(false);
    renderDialog(null);
    cleanupGuideOverlay();
    if (btnEl) btnEl.setAttribute('aria-expanded', 'false');
    if (returnFocus && btnEl) setTimeout(() => btnEl.focus(), 20);
  }

  function markTour(lens, status) {
    prefs.tour[validateLens(lens)] = status;
    prefs.tourVersionSeen = TOUR_VERSION;
    prefs.lastMode = validateLens(lens);
    savePrefs();
  }

  function startTour(lens) {
    tourLens = setLens(lens);
    tourIdx = 0;
    tourConfirmSwitch = false;
    view = 'tour';
    setScrollLock(false);
    if (typeof global.__renderWorkspaceShell === 'function') global.__renderWorkspaceShell();
    renderDialog('#wsGuideTitle');
  }

  function sweepResidualVeils() {
    /* Round 3 live proof (2027-01-01): top return worked but a strong
       veil persisted on every exit path, below the topbar/guide button.
       The only fixed veils in the codebase are the guide backdrop
       (z880), drawer (z940), search/seal (z970), pin modal (z9999) and
       epi-audit modal (z80, rgba .86 on mobile -- the one layer that
       sits under topbar z800 and guide button z860, matching the live
       screenshot). Sweep every known veil class so no stale modal layer
       can leave the cover unreadable after the tour. */
    doc.querySelectorAll(
      '.ws-guide-backdrop, .ws-drawer-backdrop, .ws-search-backdrop,'
      + ' .epi-audit-modal-backdrop, .pin-modal-backdrop'
    ).forEach((el) => el.remove());
    const drawerWrap = doc.getElementById('wsMobileDrawerWrap');
    if (drawerWrap) drawerWrap.innerHTML = '';
    if (doc.body) doc.body.style.overflow = '';
  }

  function returnToProjectStart() {
    /* Tour end (finish, skip or close) always lands back at the project
       start: cover route, top of page, current lens preserved.
       Round 2 (2027-01-01): live proof still failed with the round-1 code
       because index.html kept panel-guide.js query, so browsers reused
       the pre-fix cached asset. The query is now cache-busted, and this
       return is deterministic: cleanup runs again AFTER navigate/render
       (a re-render must never resurrect backdrop/card/highlight), and the
       scroll to top is immediate + repeated on the next frame instead of
       a long smooth scroll that render/focus can cancel mid-page. */
    if (global.WS_NAV && typeof global.WS_NAV.navigateTo === 'function') {
      global.WS_NAV.navigateTo('cover', { preserveLens: true });
    }
    sweepResidualVeils();
    cleanupGuideOverlay();
    global.scrollTo({ top: 0, behavior: 'auto' });
    const settle = () => {
      sweepResidualVeils();
      cleanupGuideOverlay();
      global.scrollTo({ top: 0, behavior: 'auto' });
      const title = doc.querySelector('#wsPageHeader h1, #wsMain h1, #wsMain h2');
      if (title) {
        title.setAttribute('tabindex', '-1');
        title.focus({ preventScroll: true });
      }
    };
    if (typeof global.requestAnimationFrame === 'function') {
      global.requestAnimationFrame(settle);
    } else {
      setTimeout(settle, 30);
    }
  }

  function endTour(status) {
    markTour(tourLens, status);
    closeAll(false);
    returnToProjectStart();
  }

  function skipWelcome() {
    prefs = applySkipWelcome(prefs, stateLens());
    savePrefs();
    closeAll(false);
    returnToProjectStart();
  }

  function chooseResult(routeId) {
    closeAll(false);
    if (global.WS_NAV && typeof global.WS_NAV.navigateTo === 'function') {
      global.WS_NAV.navigateTo(routeId);
    }
    setTimeout(() => {
      const title = doc.querySelector('#wsPageHeader h1, #wsMain h1, #wsMain h2');
      if (title) {
        title.setAttribute('tabindex', '-1');
        title.classList.add('ws-guide-arrived');
        title.focus({ preventScroll: true });
        setTimeout(() => title.classList.remove('ws-guide-arrived'), 2600);
      }
    }, 30);
  }

  function switchLensInPanel(next) {
    const lens = validateLens(next);
    if (lens === currentLens()) return;
    notice = filtersWouldAdjust(lens) ? copy().modeAdjusted : '';
    setLens(lens);
    if (typeof global.__renderWorkspaceShell === 'function') global.__renderWorkspaceShell();
    renderDialog(null);
    const active = dialogWrapEl.querySelector(`[data-guide-lens="${lens}"]`);
    if (active) active.focus();
  }

  function bindDialogEvents() {
    const backdrop = dialogWrapEl.querySelector('[data-guide-backdrop]');
    if (backdrop) {
      backdrop.addEventListener('click', (e) => {
        if (e.target !== backdrop) return;
        if (view === 'welcome') skipWelcome();
        else closeAll(true);
      });
    }

    bindActionButtons(dialogWrapEl);
    bindDialogRest();
  }

  function bindActionButtons(scope) {
    scope.querySelectorAll('[data-guide-action]:not([data-guide-bound])').forEach((el) => {
      el.dataset.guideBound = '1';
      el.addEventListener('click', () => {
        const action = el.dataset.guideAction;
        const last = compactWelcomeLens(stateLens());
        const other = last === 'technical' ? 'executive' : 'technical';
        if (action === 'close') {
          if (view === 'tour') endTour('skipped');
          else if (view === 'welcome') skipWelcome();
          else closeAll(true);
        } else if (action === 'clear-search') {
          query = ''; focusIdx = -1; renderDialog('#wsGuideSearchInput');
        } else if (action === 'see-themes') {
          chooseResult('cover');
          setTimeout(() => {
            const section = doc.getElementById('unifiedNicheSection');
            if (section) section.scrollIntoView({ behavior: reducedMotion() ? 'auto' : 'smooth', block: 'start' });
          }, 80);
        } else if (action === 'review-tour') startTour(currentLens());
        else if (action === 'switch-tour') startTour(currentLens() === 'technical' ? 'executive' : 'technical');
        else if (action === 'reposition') { closeAll(false); reposition(); }
        else if (action === 'welcome-exec') startTour('executive');
        else if (action === 'welcome-tech') startTour('technical');
        else if (action === 'welcome-enter') {
          setLens(last);
          markTour(last, prefs.tour[last] || 'skipped');
          closeAll(true);
          if (typeof global.__renderWorkspaceShell === 'function') global.__renderWorkspaceShell();
        }
        else if (action === 'welcome-switch') startTour(other);
        else if (action === 'welcome-review') startTour(last);
        else if (action === 'welcome-skip') skipWelcome();
        else if (action === 'tour-back') { tourIdx = Math.max(0, tourIdx - 1); renderDialog('#wsGuideTitle'); }
        else if (action === 'tour-next') { tourIdx = Math.min(TOURS[tourLens].length - 1, tourIdx + 1); renderDialog('#wsGuideTitle'); }
        else if (action === 'tour-finish') endTour('completed');
        else if (action === 'tour-skip') endTour('skipped');
        else if (action === 'tour-switch') { tourConfirmSwitch = true; renderDialog('#wsGuideTitle'); }
        else if (action === 'tour-switch-no') { tourConfirmSwitch = false; renderDialog('#wsGuideTitle'); }
        else if (action === 'tour-switch-yes') startTour(tourLens === 'technical' ? 'executive' : 'technical');
      });
    });
  }

  function bindDialogRest() {
    dialogWrapEl.querySelectorAll('[data-guide-lens]').forEach((el) => {
      el.addEventListener('click', () => switchLensInPanel(el.dataset.guideLens));
    });
    dialogWrapEl.querySelectorAll('[data-guide-tab]').forEach((el) => {
      el.addEventListener('click', () => {
        tab = el.dataset.guideTab;
        renderDialog(tab === 'search' && global.innerWidth > 640 ? '#wsGuideSearchInput' : '#wsGuideTitle');
      });
      el.addEventListener('keydown', (e) => {
        const order = ['search', 'tour'];
        const idx = order.indexOf(el.dataset.guideTab);
        let next = null;
        if (e.key === 'ArrowRight') next = order[(idx + 1) % order.length];
        else if (e.key === 'ArrowLeft') next = order[(idx + order.length - 1) % order.length];
        else if (e.key === 'Home') next = order[0];
        else if (e.key === 'End') next = order[order.length - 1];
        if (!next) return;
        e.preventDefault();
        tab = next;
        renderDialog(next === 'search' ? '#wsGuideTabSearch' : '#wsGuideTabTour');
      });
    });
    dialogWrapEl.querySelectorAll('[data-guide-suggestion]').forEach((el) => {
      el.addEventListener('click', () => {
        query = el.dataset.guideSuggestion;
        focusIdx = -1;
        renderDialog('#wsGuideSearchInput');
        const input = doc.getElementById('wsGuideSearchInput');
        if (input) input.setSelectionRange(input.value.length, input.value.length);
      });
    });
    bindResultEvents();

    const input = doc.getElementById('wsGuideSearchInput');
    if (input) {
      let debounce = null;
      const runSearch = () => {
        if (debounce) { clearTimeout(debounce); debounce = null; }
        query = input.value;
        focusIdx = -1;
        const search = computeSearch();
        const wrap = doc.getElementById('wsGuideResultsWrap');
        if (wrap) { wrap.innerHTML = searchResultsHtml(search); bindResultEvents(); }
        const combo = comboboxAttrs(search.status === 'results', focusIdx);
        input.setAttribute('aria-expanded', String(combo.expanded));
        if (combo.controls) input.setAttribute('aria-controls', combo.controls);
        else input.removeAttribute('aria-controls');
        input.setAttribute('aria-activedescendant', combo.activeDescendant);
        const btn = doc.getElementById('wsGuideSearchBtn');
        if (btn) btn.classList.toggle('is-active', Boolean(query.trim()));
        positionPanel();
      };
      const submitBtn = doc.getElementById('wsGuideSearchBtn');
      if (submitBtn) submitBtn.addEventListener('click', runSearch);
      input.addEventListener('input', () => {
        const btn = doc.getElementById('wsGuideSearchBtn');
        if (btn) btn.classList.toggle('is-active', Boolean(input.value.trim()));
        if (debounce) clearTimeout(debounce);
        debounce = setTimeout(runSearch, 70);
      });
      input.addEventListener('keydown', (e) => {
        const hits = dialogWrapEl.querySelectorAll('.ws-guide-hit');
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
          e.preventDefault();
          focusIdx = e.key === 'ArrowDown'
            ? Math.min(hits.length - 1, focusIdx + 1)
            : Math.max(0, focusIdx - 1);
          hits.forEach((h, i) => {
            h.classList.toggle('focused', i === focusIdx);
            h.setAttribute('aria-selected', i === focusIdx ? 'true' : 'false');
          });
          input.setAttribute('aria-activedescendant', focusIdx >= 0 ? `wsGuideOpt-${focusIdx}` : '');
          if (hits[focusIdx]) hits[focusIdx].scrollIntoView({ block: 'nearest' });
        } else if (e.key === 'Enter') {
          e.preventDefault();
          const picked = focusIdx >= 0 ? hits[focusIdx] : null;
          if (picked && picked.dataset.guideRoute) chooseResult(picked.dataset.guideRoute);
          else runSearch();
        }
      });
    }
  }

  function bindResultEvents() {
    dialogWrapEl.querySelectorAll('[data-guide-route]').forEach((el) => {
      el.addEventListener('click', () => chooseResult(el.dataset.guideRoute));
    });
    const wrap = doc.getElementById('wsGuideResultsWrap');
    if (wrap) bindActionButtons(wrap);
  }

  function handleEscape() {
    if (view === 'welcome') { skipWelcome(); return true; }
    if (view === 'tour') { endTour('skipped'); return true; }
    if (view === 'panel') { closeAll(true); return true; }
    return false;
  }

  function trapTab(e) {
    if (view === 'tour') return false; /* non-modal tour: Tab reaches the page */
    const root = doc.getElementById('wsGuideDialog');
    if (!root || e.key !== 'Tab') return false;
    const focusables = Array.from(root.querySelectorAll(
      'button:not([disabled]):not([tabindex="-1"]), a[href]:not([tabindex="-1"]), '
      + 'input:not([disabled]):not([tabindex="-1"]), [tabindex]:not([tabindex="-1"])'
    )).filter((el) => el.offsetParent !== null);
    if (!focusables.length) return true;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (e.shiftKey && (doc.activeElement === first || !root.contains(doc.activeElement))) {
      e.preventDefault(); last.focus();
    } else if (!e.shiftKey && (doc.activeElement === last || !root.contains(doc.activeElement))) {
      e.preventDefault(); first.focus();
    }
    return true;
  }

  /* Idempotent mount: creates nodes once, then only refreshes labels/state,
     preserving node, drag position, focus and any open dialog. */
  function mount(ctx) {
    if (!ctx) return;
    ctxRef = ctx;
    wrapEl = doc.getElementById('wsPanelGuideWrap');
    if (!wrapEl) return;

    if (!btnEl) {
      wrapEl.innerHTML = `
        <button type="button" id="wsPanelGuideBtn" class="ws-guide-btn" aria-haspopup="dialog" aria-expanded="false">
          <span class="ws-guide-btn-seal" aria-hidden="true">${sealImg(48)}</span>
        </button>
        <div id="wsGuideDialogWrap"></div>`;
      btnEl = doc.getElementById('wsPanelGuideBtn');
      dialogWrapEl = doc.getElementById('wsGuideDialogWrap');
      bindSealFallback(wrapEl);
      resolvePos();
      bindButton();
    }

    const c = copy();
    btnEl.setAttribute('aria-label', c.openLabel);
    btnEl.setAttribute('title', c.tooltip);
    btnEl.setAttribute('aria-expanded', view === 'panel' ? 'true' : 'false');

    const lang = isEn() ? 'en' : 'pt';
    if (view && lastLang && lastLang !== lang) {
      const activeId = doc.activeElement && doc.activeElement.id;
      renderDialog(activeId ? `#${activeId}` : '#wsGuideTitle');
    }
    lastLang = lang;

    if (!entryWelcomeShown) {
      entryWelcomeShown = true;
      view = 'welcome';
      setScrollLock(true);
      renderDialog(welcomeKind(prefs) === 'full' ? '#wsGuideWelcomeTitle' : '[data-guide-action="welcome-enter"]');
    } else if (view === 'tour') {
      applyTourHighlight();
    }
  }

  function clearSearch() {
    query = '';
    focusIdx = -1;
    const input = doc.getElementById('wsGuideSearchInput');
    if (input) input.value = '';
    if (view === 'panel') renderDialog('#wsGuideSearchInput');
  }

  global.WS_PANEL_GUIDE = {
    mount,
    openPanel,
    closeAll,
    clearSearch,
    handleEscape,
    trapTab,
    isOpen: () => Boolean(view),
    view: () => view,
    pure
  };
})(typeof window !== 'undefined' ? window : globalThis);
