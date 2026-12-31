"""Part 3 (B1, B2, B3, B5, B6) real-function, filter, open-export, page-separation & search tests."""

from pathlib import Path


def _read(rel: str) -> str:
    return Path(rel).read_text(encoding="utf-8")


def test_b1_sandbox_initializers_and_explicit_feedback() -> None:
    html = _read("index.html")
    ws = _read("assets/js/workspace-shell.js")

    # Initializers must NOT start maxed out (which caused silent no-ops on +1 / Run All / Proceed)
    assert "let opHarnessStageIdx = 3;" in html
    assert "let menuEspecialSimStep = 2;" in html
    assert "let opRunCount = 0;" in html
    assert "let menuEspecialCycleCount = 0;" in html
    assert "let harnessReplayRunCount = 0;" in html

    # Explicit visible feedback elements & counters
    for elem_id in (
        'id="meStageCounter"',
        'id="meGateFeedback"',
        'id="harnessReplayCounter"',
        'id="harnessReplayFeedback"',
        'id="opStageCounter"',
        'id="opSandboxFeedback"',
    ):
        assert elem_id in html, f"Missing sandbox feedback element: {elem_id}"

    # Guided walkthrough step badge in workspace-shell.js
    assert 'id="wsGuidedStepBadge"' in ws
    assert "harnessDemoStep = 1;" in html  # immediate visual feedback on Replay click


def test_b2_epi_filters_drilldown_reset_and_pct_mode() -> None:
    html = _read("index.html")

    # Drill-down rows must be filtered by age and query/subgroup
    assert "const filteredDrilldownRows = allDrilldownRows.filter(" in html
    assert 'id="epiCapVDrilldown"' in html
    assert "filteredDrilldownRows.length" in html

    # CID-10 subgroup & block matching helpers
    assert "const cidMatchesSubgroup =" in html
    assert "const cidMatchesBlock =" in html
    assert "selectedYrRow" in html
    assert 'id="epiActiveFilterBanner"' in html
    assert 'id="epiResetFeedback"' in html

    # Reset restores all filters + analyticsMode = 'count'
    assert "epiFilter = { dim: 'all', plausibility: 'all', age: 'all', year: 'all', query: '', showAll: false };" in html
    assert "analyticsMode = 'count';" in html
    assert "epiResetNotice = true;" in html

    # Explicit scope disclaimers on unstratified aggregate cards
    assert "Full cohort scope — not subgroup-filtered" in html
    assert "Escopo completo da coorte — não filtrado por subgrupo" in html
    assert "Cohort scope — not age/year-split" in html
    assert "Escopo da coorte — não estratificado por ano/idade" in html


def test_b3_no_pin_barrier_on_public_downloads_or_copy() -> None:
    html = _read("index.html")
    ws = _read("assets/js/workspace-shell.js")

    for forbidden in (
        "SECURITY_PIN_SHA256",
        "requireCopyUnlock",
        "pinModalOverlay",
        'id="copyLockBtn"',
        "openPinModal",
    ):
        assert forbidden not in html, f"Unexpected PIN gate artifact in index.html: {forbidden}"

    assert 'data-ws-proxy="copyLockBtn"' not in ws
    assert "document.addEventListener('copy'" not in html
    assert "Apache-2.0" in html

    sec_doc = _read("docs/SECURITY_AUDIT.md")
    assert "Part 3" in sec_doc or "Parte 3" in sec_doc
    assert "Apache-2.0" in sec_doc


def test_b5_distinct_pages_week_sync_readonly_and_section_order() -> None:
    html = _read("index.html")
    ws = _read("assets/js/workspace-shell.js")
    nav = _read("assets/js/navigation-schema.js")

    # Separate dedicated views (not duplicating renderChartsGalleryHtml)
    assert "if (key === 'charts-indicators') {" in ws
    assert "if (key === 'annual-cohort') {" in ws
    assert 'id="annualCohortDedicatedPage"' in ws
    assert "if (key === 'age-distribution') {" in ws
    assert 'id="ageDistributionDedicatedPage"' in ws

    # Cover Executive lens must not display Technical Architecture card
    assert "${isTech ? `\n        <div class=\"ws-portal-card tech ws-neon-panel is-tech-tone\"" in ws
    assert "14.4M MG rows" in nav
    assert "14,4M linhas MG" in nav

    # Week route strict synchronization & read-only public workbench default
    assert "let localWorkbenchEdit = false;" in html
    assert "renderWorkbenchReadOnlyBar" in html
    assert "const routeWkMatch = curRouteNb.match(/^docs\\/weeks\\/(w[1-4])$/);" in html
    assert 'id="notebookActiveWeekCard" data-active-week=' in html
    assert "if (/^docs\\/weeks\\/w[1-4]$/.test(curRoute)) {" in html  # hides quickLogCard on week routes

    # Strict ascending section order inside renderAnalytics() container.innerHTML
    an_idx = html.index("function renderAnalytics()")
    an_end = html.index("const cntBtn = document.getElementById('anModeCountBtn');", an_idx)
    an_body = html[an_idx:an_end]
    order_tokens = [
        "${sectionSeriesHtml}",
        "${section11CapVHtml}",
        "${section11bPlausHtml}",
        "${section12_13Html}",
        "${section14Html}",
        "${section15FactorialHtml}",
        "${section16SemanticHtml}",
        "${section2LosHtml}",
        "${section3RecHtml}",
    ]
    positions = [an_body.index(tok) for tok in order_tokens]
    assert positions == sorted(positions), f"Analytics sections out of ascending order: {positions}"


def test_b6_search_multitoken_language_pure_and_resets_on_lang_switch() -> None:
    si = _read("assets/js/search-index.js")
    ws = _read("assets/js/workspace-shell.js")
    html = _read("index.html")

    # Separate displayText from keywords (no internal keyword leakage in excerpt)
    assert "displayText:" in si
    assert "buildExcerpt(doc.displayText, tokens)" in si
    assert "${r.descEn || ''} ${r.keywords || ''}" not in si
    assert "${r.descPt || ''} ${r.keywords || ''}" not in si

    # Multi-token matching
    assert "function tokenizeQuery(" in si
    assert "tokens.every(" in si

    # Honest non-Chapter-V clinical scope entry (CID-10 J18 / pneumonia) without invented counts
    assert "J18" in si
    assert "pneumonia" in si.lower()
    assert "Não há estratificação isolada de J18" in si
    assert "No separate J18 breakdown is published" in si

    # Language switch clears search query in both workspace-shell.js and index.html
    assert "global.__clearWorkspaceSearch = function ()" in ws
    assert "WS_PANEL_GUIDE.clearSearch" in ws
    assert "function clearSearch()" in _read("assets/js/panel-guide.js")
    assert "window.__clearWorkspaceSearch()" in html


def test_part3_no_stale_14_3m_in_navigation_schema() -> None:
    nav = _read("assets/js/navigation-schema.js")
    assert "14.3M" not in nav
    assert "14,3M" not in nav
