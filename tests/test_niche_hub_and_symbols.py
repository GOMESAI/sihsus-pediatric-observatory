"""Automated checks for v5.1.0 Luminous Cover, International SVG Symbols, and Symmetric Study A/B/C Hub."""

import json
from pathlib import Path
import re


def test_niche_icons_are_csp_safe_inline_svgs_with_zero_external_media() -> None:
    src = Path("assets/js/niche-icons.js").read_text(encoding="utf-8")
    for fn_name in ("mentalHealth", "scorpionism", "covid19", "shieldPediatric", "bronzeRepo", "menuGate"):
        assert f"{fn_name}(" in src
    # Strictly prohibit external image/GIF URLs (allow only standard SVG XML namespace URI)
    cleaned = src.replace('xmlns="http://www.w3.org/2000/svg"', "")
    assert re.search(r"https?://", cleaned) is None
    assert ".gif" not in src.lower()
    assert 'aria-label=' in src and 'role="img"' in src


def test_niche_data_matches_verified_study_b_and_c_artifacts_when_present() -> None:
    src = Path("assets/js/niche-icons.js").read_text(encoding="utf-8")
    for token in ("primaryAihs: 416", "secondaryX22: 248", "pairedT632X22: 223", "meanLosDays: 1.88", "b342Primary: 123", "b342Secondary: 27", "u071u072Count: 0", "unionTotal: 150"):
        assert token in src, f"Missing verified metric token in niche-icons.js: {token}"

    b_path = Path("data/studies/study_b_scorpionism/study_b_scorpionism_summary.json")
    c_path = Path("data/studies/study_c_covid19/study_c_covid19_summary.json")
    if b_path.exists() and c_path.exists():
        b = json.loads(b_path.read_text(encoding="utf-8"))
        c = json.loads(c_path.read_text(encoding="utf-8"))
        assert b["t632_primary_pediatric_aihs"] == 416
        assert b["x22_secondary_pediatric_aihs"] == 248
        assert b["t632_with_x22_confirmed"] == 223
        assert c["total_pediatric_covid_union_aihs"] == 150
        assert c["u071_u072_primary_or_secondary_aihs"] == 0


def test_three_symmetric_niche_routes_and_zero_stale_fallbacks() -> None:
    nav_js = Path("assets/js/navigation-schema.js").read_text(encoding="utf-8")
    search_js = Path("assets/js/search-index.js").read_text(encoding="utf-8")
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    html = Path("index.html").read_text(encoding="utf-8")

    assert 'src="assets/js/niche-icons.js?v=5.7.2"' in html
    assert "img-src 'self' data:;" in html

    for rid in ("research/niche-mental-health", "research/niche-scorpionism", "research/niche-covid19"):
        assert rid in nav_js
        assert rid in search_js

    for stale in ("'v4.1.0'", "automatedTestCount || 62", "automatedTestCount || 63", ">75+<"):
        assert stale not in shell_js, f"Stale fallback remained in workspace-shell.js: {stale}"

    for marker in ("ws-cover-aurora", "ws-flow-strip", "ws-niche-grid", "renderNicheHubPage"):
        assert marker in shell_js


def test_v520_cache_busting_lens_portal_and_per_niche_sandbox_order() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    css = Path("assets/css/workspace.css").read_text(encoding="utf-8")

    asset_refs = re.findall(r'(?:href|src)="(assets/[^"]+)"', html)
    assert len(asset_refs) >= 8
    guide_assets = ("assets/css/workspace.css", "assets/js/search-index.js", "assets/js/panel-guide.js")
    for ref in asset_refs:
        # panel-guide.js carries an extra suffix: round-1 tour fix shipped
        # under the unchanged ?v=5.7.2 and browsers kept the cached old
        # asset, so the live tour still failed (2027-01-01 round 2).
        bust = {"assets/js/panel-guide.js", "assets/css/index-core.css",
                "assets/css/design-system.css", "assets/css/workspace.css"}
        expected = "?v=5.7.2-tour-return3" if ref.split("?")[0] in bust else "?v=5.7.2"
        assert ref.endswith(expected), f"Asset missing {expected} cache-busting query string: {ref}"

    for marker in ("data-cover-lens", "data-niche-lens-toggle", "ws-method-highlight", "data-open-niche-sandbox"):
        assert marker in shell_js, f"Missing v5.2.0 UX marker in workspace-shell.js: {marker}"

    for css_marker in (".ws-lens-portal-bar", ".ws-lens-portal-btn", ".ws-method-highlight", ".ws-lens-inline-toggle"):
        assert css_marker in css, f"Missing v5.2.0 CSS rule: {css_marker}"

    assert "window.__openNicheSandbox" in html
    assert "preserveLens: true" in html
    assert "opts.preserveLens" in shell_js
    pos_render_h = html.find("function renderHarness(")
    pos_me = html.find('id="harnessMenuEspecialCard"')
    pos_legacy = html.find('id="harnessOpenAnalyticsTopBtn"')
    assert 0 <= pos_render_h < pos_me < pos_legacy, (
        f"Expected #harnessMenuEspecialCard before legacy Mental Health card inside renderHarness() "
        f"(got render={pos_render_h}, me={pos_me}, legacy={pos_legacy})"
    )


def test_all_three_niches_authoritative_numbers_and_scope_honesty() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    search_js = Path("assets/js/search-index.js").read_text(encoding="utf-8")

    # Study A 2015-2025 authoritative primary Chapter V count is 715 (never stale 951)
    assert "principal_chapter_v_aihs: 951" not in html
    assert "951 Cap. V" not in shell_js
    assert "histCapV || 951" not in shell_js
    assert "46134 951 132/132" not in search_js
    assert "principal_chapter_v_aihs: 715" in html
    assert "715 resident AIHs" in shell_js
    assert "715 AIHs de residentes" in shell_js
    assert "histCapV || 715" in shell_js
    assert "46134 715 132/132" in search_js

    # Study A pilot 2024-01 age counts must be masked (null + '<5') in public JS source (no raw 1/3 leak)
    assert "['5–9y', 2, '<5']" not in html
    assert "['10–14y', 2, '<5']" not in html
    assert "[isEn ? '5 to 9 years' : '5 a 9 anos', 1, '<5']" not in html
    assert "[isEn ? '10 to 14 years' : '10 a 14 anos', 3, '<5']" not in html
    assert "[isEn ? '5 to 9 years' : '5 a 9 anos', null, '<5']" in html
    assert "[isEn ? '10 to 14 years' : '10 a 14 anos', null, '<5']" in html

    # Study B and C now report the reconciled 132/132 DBC 2015-2025 results (never stale PENDING_LOCAL_BATCH_132_DBCS)
    assert "PENDING_LOCAL_BATCH_132_DBCS" not in html
    assert html.count("VALIDATED (132/132)") >= 2
