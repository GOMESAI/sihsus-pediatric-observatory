"""Regression tests enforcing Permanent Rule R11 (Stage 4 mobile performance budget) & Stage 3 P3 cleanups."""

from pathlib import Path

from scripts.check_perf_budget import (
    _check_mobile_768_block,
    _find_backdrop_filter_selectors,
    _strip_css_comments,
    extract_inline_scripts,
    extract_inline_styles,
    find_stroke_dashoffset_keyframes,
    measure_budget,
)

ROOT = Path(__file__).resolve().parent.parent


def test_r11_static_mobile_performance_budget_passes() -> None:
    rep = measure_budget(ROOT)
    assert rep["passed"] is True, f"R11 violations: {rep['violations']}"
    m = rep["metrics"]
    assert m["infinite_animations"] <= 14
    assert m["box_shadow_rules"] <= 64
    assert m["backdrop_filter_rules"] <= 2
    assert m["active_will_change_rules"] <= 1
    assert m["content_visibility_auto_blocks"] >= 2
    assert m["stroke_dashoffset_keyframes"] <= 1
    assert m["canvas_elements"] == 0
    assert m["uses_device_pixel_ratio"] is False
    assert m["mobile_missing_backdrop_neutralization"] == []
    # Negative test (MAAT-TR-S4-02): brace-balanced parser catches stroke-dashoffset even at 100% stop
    fake_kf = "@keyframes regressDash { 0% { opacity: 0.4; } 100% { stroke-dashoffset: 0; opacity: 1; } }"
    assert find_stroke_dashoffset_keyframes(fake_kf) == ["regressDash"]


def test_r11_triad_seal_no_blur_and_no_noncomposited_loops() -> None:
    ws_css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
    assert "animation: wsTriadEcg" not in ws_css
    assert "animation: wsTriadSynapse" not in ws_css
    assert "@keyframes wsTriadEcg" not in ws_css
    assert "@keyframes wsTriadSynapse" not in ws_css
    assert "backdrop-filter: blur(8px)" not in ws_css
    assert "-webkit-backdrop-filter: blur(8px)" not in ws_css


def test_r11_offscreen_observer_and_mobile_rules_present() -> None:
    ws_css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
    ws_js = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    ds_css = (ROOT / "assets/css/design-system.css").read_text(encoding="utf-8")

    # Unified off-screen IntersectionObserver pauses neon rings, seals, flow arrow & hairline
    assert "data-perf-offscreen" in ws_css
    assert "dataset.perfOffscreen = off" in ws_js
    assert ".ws-neon-panel, .pub-hero, .pub-card" in ws_js
    assert 'html[data-tab-hidden="true"] .ws-neon-panel::after' in ws_css
    assert 'html[data-tab-hidden="true"] .thoth-diary-bar::before' in ds_css
    # Mobile block neutralizes EVERY backdrop-filter selector incl. .epi-audit-modal-backdrop (MAAT-TR-S4-01)
    ws_clean = _strip_css_comments(ws_css)
    bf_sels = _find_backdrop_filter_selectors(ws_css)
    assert ".epi-audit-modal-backdrop" in bf_sels
    mobile_bf_ok, mobile_virion_ok, missing_bf = _check_mobile_768_block(ws_clean, bf_sels)
    assert mobile_bf_ok is True and missing_bf == []
    assert mobile_virion_ok is True
    # Negative tests (MAAT-TR-S4-03): un-neutralized backdrop-filter or disabled .ico-slow-spin fail closed
    bad_bf_ok, bad_vir_ok, bad_missing = _check_mobile_768_block(
        "@media (max-width: 768px) { .ico-slow-spin { animation: none !important; } }",
        {".epi-audit-modal-backdrop"},
    )
    assert bad_bf_ok is False and bad_missing == [".epi-audit-modal-backdrop"]
    assert bad_vir_ok is False
    assert "backdrop-filter: none !important;" in ws_css
    assert ".ws-triad-seal-btn {\n    box-shadow: 0 4px 12px rgba(2, 6, 23, 0.28);" in ws_css
    assert "animation: icoSlowSpin 16s linear infinite;" in ws_css
    assert ".ico-pulse-stroke" in ws_js and ".ico-amber-sweep" in ws_js
    assert "global.__WS_ICO_IO__.observe" in (ROOT / "assets/js/triad-seal.js").read_text(encoding="utf-8")
    # Neon halo safety preserved (no paint-containment clipping on cover portals)
    assert ".uc-section,\n  .ws-portal-card {\n    content-visibility: visible;" in ws_css


def test_r11_content_visibility_auto_applied_to_heavy_non_neon_containers() -> None:
    ws_css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
    for sel in ("#tab-guide", "#tab-checklist", "#tab-notes", "#tab-deliverables", ".readme-section-details"):
        assert sel in ws_css


def test_r11_reduced_motion_stops_all_stage4_animations() -> None:
    ws_css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
    tail = ws_css.split("Stage 4 (R11):", 1)[1]
    assert "@media (prefers-reduced-motion: reduce)" in tail
    assert ".ws-neon-panel::after" in tail
    assert ".ws-triad-seal-img" in tail
    assert ".ws-flow-arrow" in tail


def test_stage3_p3_cleanups_maat_s3_08_and_s3_10() -> None:
    ws_js = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    wave_ui = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    # MAAT-TR-S3-08: larger comparative SVG axis ticks for 320px legibility
    assert 'font-size="15.5"' in ws_js
    assert "padL = 62" in ws_js
    # MAAT-TR-S3-10: localized Card 5 LOS decimals/counts + wave integer thousands separators
    assert "const fmtLosD =" in ws_js
    assert "Number(c.valid_los_count ?? 0).toLocaleString(loc)" in ws_js
    assert "if (/^\\d+$/.test(s)) return Number(s).toLocaleString(isEn ? 'en-US' : 'pt-BR');" in wave_ui
    assert "sumM.toLocaleString(isEn ? 'en-US' : 'pt-BR')" in wave_ui


def test_r11_htmlparser_extractors_no_bad_tag_regex() -> None:
    # Closes CodeQL alert #5 (py/bad-tag-filter): zero <script>/<style> filtering regexes
    src = (ROOT / "scripts/check_perf_budget.py").read_text(encoding="utf-8")
    assert "from html.parser import HTMLParser" in src
    assert 're.finditer(r"<script' not in src
    assert 're.finditer(r"<style' not in src

    sample = (
        '<script src="ext.js"></script>'
        '<script type="text/javascript">const a = 1; const cmp = a < 2;</script>'
        '<SCRIPT>console.log("ok");</SCRIPT >'
        '<style>body { color: red; }</style>'
    )
    scripts = extract_inline_scripts(sample)
    assert len(scripts) == 2
    assert "const cmp = a < 2;" in scripts[0]
    assert 'console.log("ok");' in scripts[1]
    assert extract_inline_styles(sample) == ["body { color: red; }"]


def test_r11_keyframes_and_mobile_guard_edge_cases() -> None:
    # MAAT-TR-S4-10: vendor-prefixed/uppercase @keyframes and alternate mobile animation disables
    kf_vendor = "@-webkit-keyframes vendorDash { 0% { opacity: 0; } 100% { stroke-dashoffset: 4; } }"
    kf_upper = "@KEYFRAMES UPPERDASH { from { opacity: 1; } to { STROKE-DASHOFFSET: 0; } }"
    assert find_stroke_dashoffset_keyframes(kf_vendor) == ["vendorDash"]
    assert find_stroke_dashoffset_keyframes(kf_upper) == ["UPPERDASH"]

    for bad_css in (
        "@media (max-width: 768px) { .ico-slow-spin { animation-play-state: paused !important; } }",
        "@media (max-width: 600px) { .ico-slow-spin { animation-duration: 0s; } }",
        "@media (max-width: 480px) { .ico-slow-spin { animation: none !important; } }",
    ):
        _bf_ok, vir_ok, _missing = _check_mobile_768_block(bad_css, set())
        assert vir_ok is False, f"Failed to catch disabled mobile virion in: {bad_css}"


def test_ci_workflow_invokes_perf_budget_gate_directly() -> None:
    # MAAT-TR-S4-09(c): direct R11 gate invocation in GitHub Actions CI
    ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert "run: python scripts/check_perf_budget.py" in ci
