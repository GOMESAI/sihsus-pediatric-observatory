"""Guia do painel (floating Triad guide): deterministic search + welcome +
mode tour, no free AI. Logic tests run the pure helpers in Node; the rest
pin the wiring/guardrails in source (no browser in CI)."""

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = (ROOT / "assets/js/panel-guide.js").read_text(encoding="utf-8")
SHELL = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
CSS = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")


def _node(script: str):
    node = shutil.which("node")
    assert node, "node is required for panel-guide logic tests"
    out = subprocess.run(
        [node, "-e", script], cwd=ROOT, capture_output=True, text=True, timeout=60
    )
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_pure_logic_drag_snap_clamp_keyboard_and_placement() -> None:
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        console.log(JSON.stringify({
          lensBad: g.validateLens('banana'),
          lensTech: g.validateLens('technical'),
          bucketSmall: g.screenBucket(360),
          bucketLarge: g.screenBucket(1280),
          clampInvalid: g.clampPosition({x: NaN, y: -50}, 360, 640),
          clampFar: g.clampPosition({x: 9999, y: 9999}, 360, 640),
          snapLeft: g.snapPosition({x: 40, y: 300}, 1280, 800),
          snapRight: g.snapPosition({x: 900, y: 300}, 1280, 800),
          initial: g.initialPosition(360, 640, 57),
          keyMove: g.keyboardMove({x: 100, y: 100}, 'ArrowRight', false, 1280, 800),
          keyMoveShift: g.keyboardMove({x: 100, y: 100}, 'ArrowDown', true, 1280, 800),
          keyOther: g.keyboardMove({x: 100, y: 100}, 'Enter', false, 1280, 800),
          dragTap: g.isDragMovement(3, 3),
          dragReal: g.isDragMovement(8, 0),
          popBottomRight: g.popupPlacement({x: 1212, y: 732}, 400, 480, 1280, 800),
          popTopLeft: g.popupPlacement({x: 12, y: 12}, 400, 480, 1280, 800),
          count1: g.resultCountText(1, false),
          countN: g.resultCountText(4, false),
          countEn1: g.resultCountText(1, true),
        }));
        """
    )
    assert r["lensBad"] == "executive" and r["lensTech"] == "technical"
    assert r["bucketSmall"] == "small" and r["bucketLarge"] == "large"
    assert r["clampInvalid"] == {"x": 292, "y": 12}
    assert r["clampFar"] == {"x": 292, "y": 572}
    assert r["snapLeft"]["x"] == 12 and r["snapRight"]["x"] == 1212
    # Initial spot: top-right zone, below the topbar (covers no topbar action).
    assert r["initial"] == {"x": 292, "y": 69}
    assert r["keyMove"] == {"x": 116, "y": 100}
    assert r["keyMoveShift"] == {"x": 100, "y": 148}
    assert r["keyOther"] is None
    assert r["dragTap"] is False and r["dragReal"] is True
    for pop in (r["popBottomRight"], r["popTopLeft"]):
        assert 12 <= pop["x"] and pop["x"] + pop["width"] <= 1280 - 12
        assert 12 <= pop["y"] <= 800 - 12
    assert r["count1"] == "1 resultado encontrado"
    assert r["countN"] == "4 resultados encontrados"
    assert r["countEn1"] == "1 result found"


def test_welcome_kind_and_prefs_sanitization() -> None:
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        console.log(JSON.stringify({
          first: g.welcomeKind(null),
          returning: g.welcomeKind({tourVersionSeen: g.TOUR_VERSION,
            tour: {executive: 'skipped', technical: null}, lastMode: 'technical'}),
          bumped: g.welcomeKind({tourVersionSeen: g.TOUR_VERSION - 1,
            tour: {executive: 'completed', technical: 'completed'}}),
          sanitized: g.sanitizePrefs({lastMode: 'banana', tourVersionSeen: 'x',
            tour: {executive: 'done'}, pos: {small: {x: 'a', y: 1}, large: {x: 5, y: 6}}}),
          execSugg: g.suggestionsForLens('executive', false),
          techSugg: g.suggestionsForLens('technical', false),
        }));
        """
    )
    assert r["first"] == "full"
    assert r["returning"] == "compact"
    assert r["bumped"] == "full"
    assert r["sanitized"]["lastMode"] is None
    assert r["sanitized"]["tour"]["executive"] is None
    assert r["sanitized"]["pos"]["small"] is None
    assert r["sanitized"]["pos"]["large"] == {"x": 5, "y": 6}
    assert r["execSugg"] == ["Saúde mental", "Escorpionismo", "COVID-19", "O que é AIH?"]
    assert r["techSugg"] == ["Procedência", "Denominador", "Células pequenas", "Reprodutibilidade"]


def test_search_hit_view_strips_excerpt_display_text_and_keywords() -> None:
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        const hit = {routeId: 'docs/readme', title: 'README · X', catLabel: 'Docs',
          excerpt: 'SENSITIVE-EXCERPT <5 race/color 3', displayText: 'SENSITIVE-DISPLAY',
          keywords: 'SENSITIVE-KEYWORDS'};
        console.log(JSON.stringify(g.searchHitView(hit)));
        """
    )
    assert r == {"routeId": "docs/readme", "title": "README · X", "catLabel": "Docs"}
    # The pop-up renderer must never read those fields off a hit.
    for forbidden in ("hit.excerpt", "hit.displayText", "hit.keywords", ".excerpt"):
        assert forbidden not in GUIDE


def test_search_reuses_ws_search_and_never_touches_epi_engine() -> None:
    assert "WS_SEARCH.searchProject" in GUIDE
    assert "WS_SEARCH.highlightEscaped" in GUIDE
    assert "EPI_SAFE_SEARCH" not in GUIDE
    assert "epiFilterQuery" not in GUIDE
    assert "buildSafeAggSearchHtml" not in GUIDE


def test_adversarial_epi_query_via_analytics_stays_masked() -> None:
    """Category + block + year against the Analytics epi search (reached by
    navigation only): suppressed cells render masked, never derivable."""
    r = _node(
        """
        global.window = globalThis;
        require('./assets/js/epi-safe-search.js');
        const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
        const fold = s => String(s||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();
        const isSupVal = v => v === '<5' || v === 'supr.' || v === null || v === undefined
          || (typeof v === 'number' && v > 0 && v < 5);
        const snap = {historical_analytics: {
          highlights_historical: {overall_chapter_v_ranking: {
            categories_3char: [{code: 'F32', descEn: 'Depressive', descPt: 'Depressivo', count: '<5', pct: null}],
            specific_codes: []}},
          yearly_series: [{year: 2024, accepted_aihs: 5281, chapter_v_aihs: '<5',
            depressive_episodes: 3, self_harm_x60_x84: '<5'}],
          epidemiological_historical: {cid10_semantic: {blocks_summary: [
            {block: 'F30-F39', labelEn: 'Mood', labelPt: 'Humor', total: null,
             public_total: {count: null, display: '<5', suppressed: true}}]}}}};
        const html = EPI_SAFE_SEARCH.buildSafeAggSearchHtml({
          query: 'F32 F30-F39 2024', snap, isEn: false, escapeHtml: esc,
          foldStr: fold, isSupVal, fmtPct: v => v + '%'});
        console.log(JSON.stringify({html}));
        """
    )
    html = r["html"]
    assert "supr." in html
    # The raw suppressed count (3 depressive episodes in 2024) must not appear
    # as a value, and no percentage may be derived from a suppressed cell.
    assert "<strong>3</strong>" not in html
    assert "null%" not in html


def test_tours_have_literal_steps_and_real_targets() -> None:
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        console.log(JSON.stringify({
          execTitles: g.TOURS.executive.map(s => s.pt.title),
          techTitles: g.TOURS.technical.map(s => s.pt.title),
          execTargets: g.TOURS.executive.map(s => s.targets[0]),
          techTargets: g.TOURS.technical.map(s => s.targets[0]),
          execEn: g.TOURS.executive.map(s => s.en.title),
        }));
        """
    )
    assert r["execTitles"] == [
        "Escolha um tema", "Leia o número principal", "Ajuste e compare com cuidado",
        "Veja o que o dado não diz", "Encontre algo rápido",
    ]
    assert r["techTitles"] == [
        "Comece pela unidade de análise", "Confira procedência e recorte",
        "Valide numerador e denominador", "Trate células pequenas",
        "Reproduza antes de concluir", "Separe sinal de causa",
    ]
    assert r["execTargets"][0] == "#unifiedNicheSection"
    assert r["execTargets"][-1] == "#wsPanelGuideBtn"
    assert all(r["techTargets"])


def test_literal_pt_copy_and_no_ai_language() -> None:
    for literal in (
        "Guia do painel", "Abrir busca e tour guiado da Tríade",
        "Guia do painel — busca e tour", "Buscar seção, tema ou termo",
        "Encontre seções e termos ou reveja o passo a passo.",
        "A busca não está disponível agora. Você ainda pode navegar pelos temas do painel.",
        "Bem-vindo ao Observatório Pediátrico SIH/SUS", "Como você quer começar?",
        "Começar pelo Executivo", "Começar pelo Técnico", "Pular por agora",
        "Bem-vindo de volta", "Reposicionar o símbolo da Tríade",
        "Os dados contam AIH de internação, não crianças únicas.",
        "Você poderá buscar e rever o tour pelo símbolo da Tríade.",
        "Reveja o passo a passo do modo atual ou troque de modo para ver o outro tour.",
        "Modo alterado. Alguns filtros foram ajustados para esta visualização.",
        "Trocar e recomeçar", "Continuar neste tour", "Começar a explorar",
    ):
        assert literal in GUIDE, literal
    for forbidden in ("Assistente de IA", "ask the AI", "smart assistant", "coming soon"):
        assert forbidden not in GUIDE
    assert "não mostre novamente" not in GUIDE.lower()
    assert "do not show again" not in GUIDE.lower()


def test_real_seal_only_never_code_drawn() -> None:
    assert "renderOfficialSealImg" in GUIDE
    assert "renderSealSvg" not in GUIDE
    assert "triad-seal-in-development.png" in GUIDE
    assert "'Tríade'" in GUIDE  # text fallback if the image fails


def test_old_search_trigger_and_parallel_modal_are_gone() -> None:
    assert "wsSearchTriggerBtn" not in SHELL
    assert "renderSearchModalHtml" not in SHELL
    assert "wsSearchModalWrap" not in SHELL
    assert "wsSearchModalWrap" not in INDEX
    assert 'id="wsPanelGuideWrap"' in INDEX
    # Guide loads after the seal module and before the shell that mounts it.
    assert INDEX.index("triad-seal.js") < INDEX.index("panel-guide.js") < INDEX.index("workspace-shell.js")
    assert "WS_PANEL_GUIDE.mount(ctx)" in SHELL
    assert "WS_PANEL_GUIDE.openPanel('search')" in SHELL


def test_lens_validation_and_esc_chain_order() -> None:
    assert "state.nav.lens !== 'executive' && state.nav.lens !== 'technical'" in SHELL
    seal = SHELL.index("wsTriadSealModal")
    guide = SHELL.index("WS_PANEL_GUIDE.handleEscape()")
    drawer = SHELL.index("else if (drawerOpen)", guide)
    assert seal < guide < drawer
    # Shortcuts never bypass an open welcome/tour.
    assert "guideView === 'panel'" in SHELL


def test_css_button_sheet_motion_and_print() -> None:
    assert ".ws-guide-btn" in CSS
    assert "width: 56px" in CSS and "height: 56px" in CSS
    assert "touch-action: none" in CSS
    assert "z-index: 860" in CSS and "z-index: 880" in CSS
    assert "max-height: 88dvh" in CSS
    assert "prefers-reduced-motion" in CSS
    assert "#wsPanelGuideWrap { display: none !important; }" in CSS
    assert ".ws-guide-highlight" in CSS


def test_v1_active_segmented_tab_contrast_both_themes() -> None:
    """Active mode/tab text on --viz-cyan must reach WCAG AA 4.5:1 in dark
    (#22d3ee + dark text) and light (#0e7490 + white); white on dark cyan
    was 1.81:1."""
    import re

    ds = (ROOT / "assets/css/design-system.css").read_text(encoding="utf-8")
    dark_cyan = re.search(r":root \{[^}]*--viz-cyan: (#[0-9a-f]{6})", ds).group(1)
    light_cyan = re.search(
        r'html\[data-theme="light"\] \{[^}]*--viz-cyan: (#[0-9a-f]{6})', ds
    ).group(1)
    dark_fg = re.search(
        r"\.ws-guide-segmented button\.active, \.ws-guide-tabs button\.active \{\n"
        r"  background: var\(--viz-cyan\); color: (#[0-9a-f]{6});",
        CSS,
    ).group(1)
    light_fg = re.search(
        r'html\[data-theme="light"\] \.ws-guide-segmented button\.active,\n'
        r'html\[data-theme="light"\] \.ws-guide-tabs button\.active \{\n'
        r"  color: (#[0-9a-f]{6});",
        CSS,
    ).group(1)

    def lum(hexc: str) -> float:
        chans = [int(hexc[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        chans = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in chans]
        return 0.2126 * chans[0] + 0.7152 * chans[1] + 0.0722 * chans[2]

    def ratio(a: str, b: str) -> float:
        hi, lo = sorted((lum(a), lum(b)), reverse=True)
        return (hi + 0.05) / (lo + 0.05)

    assert ratio(dark_cyan, dark_fg) >= 4.5, (dark_cyan, dark_fg)
    assert ratio(light_cyan, light_fg) >= 4.5, (light_cyan, light_fg)


def test_v4_safe_area_insets_clamp_snap_initial_keyboard() -> None:
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        const ins = {top: 47, right: 0, bottom: 34, left: 0};
        const side = {top: 0, right: 44, bottom: 21, left: 44};
        console.log(JSON.stringify({
          norm: g.normalizeInsets({top: -5, right: 'x', bottom: 34, left: null}),
          clampTop: g.clampPosition({x: 292, y: 0}, 360, 640, 56, ins),
          clampBottom: g.clampPosition({x: 292, y: 9999}, 360, 640, 56, ins),
          snapLeftSide: g.snapPosition({x: 60, y: 300}, 800, 360, 56, side),
          snapRightSide: g.snapPosition({x: 700, y: 300}, 800, 360, 56, side),
          initialNotch: g.initialPosition(360, 640, 57, 56, ins),
          initialSide: g.initialPosition(800, 360, 57, 56, side),
          keyUpAtNotch: g.keyboardMove({x: 292, y: 59}, 'ArrowUp', false, 360, 640, 56, ins),
          keyDownAtIndicator: g.keyboardMove({x: 292, y: 530}, 'ArrowDown', true, 360, 640, 56, ins),
          zeroInsetsUnchanged: g.clampPosition({x: 9999, y: 9999}, 360, 640, 56, null),
          popNotch: g.popupPlacement({x: 12, y: 59}, 400, 480, 800, 360, side),
        }));
        """
    )
    assert r["norm"] == {"top": 0, "right": 0, "bottom": 34, "left": 0}
    assert r["clampTop"]["y"] == 12 + 47  # never under the notch
    assert r["clampBottom"]["y"] == 640 - 56 - 12 - 34  # above home indicator
    assert r["snapLeftSide"]["x"] == 12 + 44
    assert r["snapRightSide"]["x"] == 800 - 56 - 12 - 44
    assert r["initialNotch"] == {"x": 292, "y": 69}
    assert r["initialSide"]["x"] == 800 - 56 - 12 - 44
    assert r["keyUpAtNotch"]["y"] == 59  # keyboard cannot enter the notch
    assert r["keyDownAtIndicator"]["y"] == 640 - 56 - 12 - 34
    assert r["zeroInsetsUnchanged"] == {"x": 292, "y": 572}
    assert r["popNotch"]["x"] >= 12 + 44 and r["popNotch"]["y"] >= 12
    # DOM reads real env() insets via probe and passes them at every call site.
    assert "env(safe-area-inset-top,0px)" in GUIDE
    assert "safeInsets()" in GUIDE and "drag.insets" in GUIDE


def test_v2_compact_welcome_from_state_and_skip_preserves_divergent() -> None:
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        const divergent = {lastMode: 'technical', tourVersionSeen: g.TOUR_VERSION,
          tour: {executive: 'skipped', technical: 'completed'}, pos: {}};
        console.log(JSON.stringify({
          compactTech: g.compactWelcomeLens('technical'),
          compactExec: g.compactWelcomeLens('executive'),
          compactInvalid: g.compactWelcomeLens('banana'),
          skipDivergent: g.applySkipWelcome(divergent, 'executive'),
          skipFillsWhenEmpty: g.applySkipWelcome(null, 'technical'),
          skipKeepsCompleted: g.applySkipWelcome(divergent, 'technical'),
        }));
        """
    )
    assert r["compactTech"] == "technical" and r["compactExec"] == "executive"
    assert r["compactInvalid"] == "executive"
    # State lens is executive but saved lastMode technical: skip keeps it.
    assert r["skipDivergent"]["lastMode"] == "technical"
    assert r["skipDivergent"]["tour"]["executive"] == "skipped"
    assert r["skipFillsWhenEmpty"]["lastMode"] == "technical"
    assert r["skipKeepsCompleted"]["tour"]["technical"] == "completed"
    # Wiring: compact + actions derive from state; Entrar re-renders the shell.
    assert "const last = compactWelcomeLens(stateLens());" in GUIDE
    assert "prefs.lastMode || currentLens()" not in GUIDE
    enter = GUIDE[GUIDE.index("action === 'welcome-enter'"):]
    assert "__renderWorkspaceShell()" in enter[:400]


def test_v3_filters_would_adjust_real_val_tot_only() -> None:
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        console.log(JSON.stringify({
          techToExecValTot: g.filtersWouldAdjustFor('executive', 'val_tot'),
          techToExecAih: g.filtersWouldAdjustFor('executive', 'aih'),
          execToTechValTot: g.filtersWouldAdjustFor('technical', 'val_tot'),
          noWave: g.filtersWouldAdjustFor('executive', null),
        }));
        """
    )
    assert r == {
        "techToExecValTot": True, "techToExecAih": False,
        "execToTechValTot": False, "noWave": False,
    }
    # Detection reads the real wave state/DOM; the invented attribute is gone.
    assert "global.__thothWaveState" in GUIDE
    assert "getElementById('thothWaveIndSel')" in GUIDE
    assert "data-lens-only" not in GUIDE
    wave = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    assert "if (!ctx.isTech && st.indicator === 'val_tot')" in wave


def test_v5_v6_tour_placement_tabs_combobox_and_modal_alignment() -> None:
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        console.log(JSON.stringify({
          targetLow: g.tourCardPlacement({top: 600, bottom: 660}, 800),
          targetHigh: g.tourCardPlacement({top: 80, bottom: 160}, 800),
          targetNone: g.tourCardPlacement(null, 800),
          comboOpen: g.comboboxAttrs(true, 2),
          comboClosed: g.comboboxAttrs(false, 2),
          comboNoFocus: g.comboboxAttrs(true, -1),
        }));
        """
    )
    assert r["targetLow"] == "top" and r["targetHigh"] == "bottom"
    assert r["targetNone"] == "bottom"
    assert r["comboOpen"] == {
        "expanded": True, "controls": "wsGuideResults",
        "activeDescendant": "wsGuideOpt-2",
    }
    assert r["comboClosed"] == {
        "expanded": False, "controls": None, "activeDescendant": "",
    }
    assert r["comboNoFocus"]["activeDescendant"] == ""
    # Tour top-sheet + welcome sticky footer.
    assert ".ws-guide-tour-card.is-top" in CSS
    assert "env(safe-area-inset-top)" in CSS
    assert "classList.toggle('is-top'" in GUIDE
    assert GUIDE.count("ws-guide-welcome-footer") == 2  # compact + full
    assert ".ws-guide-welcome-footer {" in CSS and "position: sticky" in CSS
    # Tabs: arrows + aria-controls/labelledby pairs + roving tabindex.
    for pin in (
        'aria-controls="wsGuidePanelSearch"', 'aria-controls="wsGuidePanelTour"',
        'id="wsGuidePanelSearch" aria-labelledby="wsGuideTabSearch"',
        'id="wsGuidePanelTour" aria-labelledby="wsGuideTabTour"',
        "e.key === 'ArrowRight'", "e.key === 'ArrowLeft'",
        "e.key === 'Home'", "e.key === 'End'",
    ):
        assert pin in GUIDE, pin
    # Tour non-modal and untrapped; welcome/panel modal.
    assert GUIDE.count('aria-modal="false"') == 2  # tour step + confirm switch
    assert "if (view === 'tour') return false;" in GUIDE
    assert "if (!guideTrapped && drawerOpen)" in SHELL  # drawer trap still applies
    assert 'aria-labelledby="wsGuideTabTour" hidden' in GUIDE
    assert 'aria-labelledby="wsGuideTabSearch" hidden' in GUIDE


def test_v7_exact_tour_targets_no_misleading_fallbacks() -> None:
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        console.log(JSON.stringify({
          exec: g.TOURS.executive.map(s => s.targets),
          tech: g.TOURS.technical.map(s => s.targets),
        }));
        """
    )
    assert r["exec"] == [
        ["#unifiedNicheSection", ".ws-niche-chip-group"],
        ["#unifiedNicheSection .uc-card", ".ws-kpi-grid .kpi-tile", ".kpi-tile"],
        ["[data-bc-period]", ".ws-wave-toolbar", ".epi-filter-bar"],
        [".ws-thoth-guardrail", ".ws-page-header-aside", ".ws-cover-rail"],
        ["#wsPanelGuideBtn"],
    ]
    assert r["tech"] == [
        [".chart-meta-bar", ".ws-page-header-aside", ".ws-cover-rail"],
        [".chart-meta-bar", ".ws-telemetry-bar", ".ws-triad-seal-bar"],
        [".chart-meta-bar", ".ws-kpi-grid"],
        [".r3-mini-legend", ".ws-page-header-aside"],
        ["[data-wave-export]", "[data-bc-export]", "#wsToolsBtn"],
        [".ws-thoth-guardrail", ".ws-page-header-aside"],
    ]
    flat = [t for chain in r["exec"] + r["tech"] for t in chain]
    assert not any("lens" in t for t in flat)  # lens switch is not a filter


def test_maat_filters_would_adjust_url_ind_is_third_source() -> None:
    """Deep link ?ind=val_tot counts even with no wave state/select yet, and
    is not shadowed by another source still saying 'aih'."""
    r = _node(
        """
        const g = require('./assets/js/panel-guide.js');
        console.log(JSON.stringify({
          urlOnly: g.filtersWouldAdjustFor('executive', [null, null, 'val_tot']),
          urlNotShadowed: g.filtersWouldAdjustFor('executive', ['aih', 'aih', 'val_tot']),
          allAih: g.filtersWouldAdjustFor('executive', ['aih', 'aih', 'aih']),
          urlAbsent: g.filtersWouldAdjustFor('executive', [null, null, null]),
          urlToTechnical: g.filtersWouldAdjustFor('technical', [null, null, 'val_tot']),
          singleStillWorks: g.filtersWouldAdjustFor('executive', 'val_tot'),
        }));
        """
    )
    assert r == {
        "urlOnly": True, "urlNotShadowed": True, "allAih": False,
        "urlAbsent": False, "urlToTechnical": False, "singleStillWorks": True,
    }
    # DOM wiring: all three sources feed the check, URL via URLSearchParams.
    body = GUIDE[GUIDE.index("function filtersWouldAdjust(nextLens)"):]
    body = body[: body.index("\n  }")]
    assert "global.__thothWaveState" in body
    assert "getElementById('thothWaveIndSel')" in body
    assert "new URLSearchParams(global.location.search).get('ind')" in body
    assert "wave && wave.indicator" in body
    assert "sel && sel.value" in body
    assert "urlIndicator" in body


def test_maat_listbox_valid_children_and_options_not_tabbable() -> None:
    """listbox > group[aria-label=category] > option[tabindex=-1] only; the
    visible category line is aria-hidden (group label carries it), and the
    Tab trap must not cycle focus onto the options."""
    results = GUIDE[GUIDE.index('role="listbox"') : GUIDE.index("function panelHtml()")]
    assert '<div role="group" aria-label="${esc(g.catLabel)}">' in results
    assert '<p class="q-eyebrow ws-guide-cat" aria-hidden="true">' in results
    assert 'tabindex="-1" id="wsGuideOpt-${flat}" role="option"' in results
    # No bare wrapper div / unlabelled category left inside the listbox, and
    # the only button template in it is the non-tabbable option.
    assert "\n          <div>\n" not in results
    assert '<p class="q-eyebrow ws-guide-cat">' not in results
    assert results.count("<button") == results.count('tabindex="-1"') == 1
    # Group opens before its options and the aria-hidden label precedes them.
    assert results.index('role="group"') < results.index('role="option"')
    assert results.index('aria-hidden="true"') < results.index('role="option"')
    # Focus trap excludes tabindex="-1" buttons (options) from the Tab cycle.
    assert 'button:not([disabled]):not([tabindex="-1"])' in GUIDE


def test_drag_performance_no_transition_raf_coalesced() -> None:
    """Tremor/delay regression: global button transition:all must not fight
    the drag transform; pointermove coalesces through rAF + translate3d,
    safe-area insets are cached, snap transition is short and opt-in."""
    css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
    tail = css[css.rindex("Guia do painel — performance"):]
    assert ".ws-guide-btn {\n  transition: none;" in tail
    assert ".ws-guide-btn.is-dragging { transition: none; }" in tail
    assert ".ws-guide-btn.is-snapping { transition: transform .18s" in tail
    assert "backdrop-filter" not in tail
    assert "translate3d(${Math.round(pos.x)}px" in GUIDE
    assert "requestAnimationFrame" in GUIDE and "getCoalescedEvents" in GUIDE
    assert "cachedInsets" in GUIDE
    # pointermove itself never persists or re-renders the dialog.
    move = GUIDE[GUIDE.index("pointermove"):]
    move = move[: move.index("const endDrag")]
    assert "savePrefs" not in move and "renderDialog" not in move


def test_chip_o_que_e_aih_encontra_definicao() -> None:
    """Regressao 2026-12-31 (foto Gabriel): chip 'O que é AIH?' retornava
    Nada encontrado. Normalizacao deterministica + definicao no indice."""
    script = """
        global.window = global;
        const g = require('./assets/js/panel-guide.js');
        require('./assets/js/search-index.js');
        const ctx = { isEn: false, state: {}, snap: {} };
        const chip = g.suggestionsForLens('executive', false)[3];
        const res = global.WS_SEARCH.searchProject(ctx, g.normalizeSearchQuery(chip));
        const direct = global.WS_SEARCH.searchProject(ctx, chip);
        const titles = res.groups.flatMap((x) => x.items.map((i) => i.title));
        console.log(JSON.stringify({
          chip, norm: g.normalizeSearchQuery(chip),
          en: g.normalizeSearchQuery('What is an AIH?'),
          total: res.total, directTotal: direct.total, titles,
          excerptLeak: JSON.stringify(res.groups[0].items[0]).includes('excerpt')
        }));
    """
    r = _node(script)
    assert r["chip"] == "O que é AIH?"
    assert r["norm"] == "aih" and r["en"] == "aih"
    assert r["total"] >= 1 and r["directTotal"] >= 1
    assert any("O que é AIH?" in t for t in r["titles"]), r["titles"]


def test_botao_buscar_ativo_e_enter_executam_busca() -> None:
    """Gabriel 2026-12-31: nao tinha Buscar ativo. Botao explicito ao lado
    do campo + Enter executam a busca; estado ativo visual com texto."""
    assert 'id="wsGuideSearchBtn"' in GUIDE
    assert "data-guide-search-submit" in GUIDE
    assert "searchButton: 'Buscar'" in GUIDE
    assert "searchButton: 'Search'" in GUIDE
    assert "submitBtn.addEventListener('click', runSearch)" in GUIDE
    assert "else runSearch();" in GUIDE  # Enter sem foco em resultado
    assert "is-active" in GUIDE and "is-active" in CSS
    assert 'enterkeyhint="search"' in GUIDE


def test_tour_end_returns_to_project_start() -> None:
    """Gabriel 2027-01-01: tour final ficava embaixo. Concluir, pular ou
    fechar retorna a capa/topo, preservando modo, sem foco no botao flutuante."""
    assert "function returnToProjectStart()" in GUIDE
    assert "global.WS_NAV.navigateTo('cover', { preserveLens: true })" in GUIDE
    assert "global.scrollTo({ top: 0, behavior: 'auto' })" in GUIDE
    # Round 2: cleanup repeats after navigate/render; scroll settles on rAF.
    assert "cleanupGuideOverlay();\n    global.scrollTo" in GUIDE
    assert "requestAnimationFrame(settle)" in GUIDE
    # Round 2 root cause: unchanged ?v=5.7.2 served the pre-fix cached JS.
    assert "assets/js/panel-guide.js?v=5.7.2-tour-return3" in INDEX
    assert "closeAll(false);\n    returnToProjectStart();" in GUIDE
    assert "else if (action === 'tour-finish') endTour('completed');" in GUIDE
    assert "else if (action === 'tour-skip') endTour('skipped');" in GUIDE
    assert "if (view === 'tour') endTour('skipped');" in GUIDE


def test_tour_end_cleans_overlay_darkening() -> None:
    """Live 2027-01-01: spotlight/escurecimento >15s apos concluir, x,
    Pular tour e Pular por agora. Cleanup varre documento inteiro."""
    assert "function cleanupGuideOverlay()" in GUIDE
    assert "doc.querySelectorAll('.ws-guide-backdrop, .ws-guide-tour-card, .ws-guide-pop')" in GUIDE
    assert "doc.querySelectorAll('.ws-guide-highlight, .ws-guide-arrived')" in GUIDE
    assert "doc.body.style.overflow = ''" in GUIDE
    assert "cleanupGuideOverlay();" in GUIDE
    assert "doc.querySelectorAll('.ws-guide-backdrop').forEach((el) => el.remove());" in GUIDE
    # Round 3: strong veil persisted below topbar/guide button on every
    # exit; sweep every known fixed veil class, not only ws-guide.
    assert "function sweepResidualVeils()" in GUIDE
    for cls in (".ws-drawer-backdrop", ".ws-search-backdrop",
                ".epi-audit-modal-backdrop", ".pin-modal-backdrop"):
        assert cls in GUIDE, cls
    assert "sweepResidualVeils();\n    cleanupGuideOverlay();" in GUIDE
    assert "else if (view === 'welcome') skipWelcome();" in GUIDE
    assert "closeAll(false);\n    returnToProjectStart();" in GUIDE
