"""Regression tests locking Gabriel's live mobile bug fixes (Entry 92)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_dark_print_and_color_scheme_and_backup_menu() -> None:
    ds_css = (ROOT / "assets/css/design-system.css").read_text(encoding="utf-8")
    ic_css = (ROOT / "assets/css/index-core.css").read_text(encoding="utf-8")
    ws_css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
    ws_js = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")

    # Native mobile UI + print respect active theme
    assert "color-scheme: dark;" in ds_css
    assert "color-scheme: light;" in ds_css
    print_tail = ic_css.split("@media print", 1)[1]
    assert 'html[data-theme="dark"]' in print_tail
    assert "--bg: #060b17 !important;" in print_tail
    assert "print-color-adjust: exact !important;" in print_tail
    assert 'html[data-theme="light"]' in print_tail
    assert "--bg: #ffffff !important;" in print_tail
    assert 'html[data-theme="dark"] .q-card' in ws_css

    # Tools menu separates public JSON aggregates from private local workbench backup
    assert 'data-ws-proxy="exportJsonBtn"' in ws_js
    assert 'data-ws-proxy="exportBackupBtn"' in ws_js
    assert "Export Public JSON Aggregates" in ws_js
    assert "Exportar Agregados Públicos JSON" in ws_js
    assert "Export Local Backup JSON" in ws_js
    assert "Exportar Backup Local JSON" in ws_js
    assert "active theme" in ws_js and "tema atual" in ws_js


def test_coverage_matrix_compact_range_badge_and_details() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "const covRange = vc.length > 1 ? `${vc[0]} → ${vc[vc.length - 1]}`" in html
    assert "cov-months-list" in html
    assert "validated_competencies || []).join(', '))}" not in html


def test_mobile_badge_wrap_and_table_wrappers_present() -> None:
    ws_css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
    ws_js = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    wave_ui = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    html = (ROOT / "index.html").read_text(encoding="utf-8")

    # Global mobile <=640px badge wrapping & overflow guards
    assert ".badge:not(.ws-save-pill)" in ws_css
    assert ".hist-year-grid" in ws_css and "hist-year-grid" in html
    assert ".num-nowrap" in ws_css and "mono num-nowrap" in wave_ui
    assert ".tbl-wrap" in ws_css
    assert 'class="tbl-wrap"' not in ws_js
    assert 'table-wrap hscroll-scroller' in ws_js
    assert wave_ui.count("table-wrap hscroll-scroller") >= 5
    # 320px-safe responsive grids
    assert "minmax(min(260px,100%),1fr)" in ws_js
    assert "minmax(min(240px, 100%), 1fr)" in ws_js


def test_epi_safe_search_isolation_and_no_input_detach() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    ss = (ROOT / "assets/js/epi-safe-search.js").read_text(encoding="utf-8")

    # Loaded cleanly as external module so index.html stays inside R11 ceiling
    assert 'src="assets/js/epi-safe-search.js?v=5.7.1"' in html
    assert "window.EPI_SAFE_SEARCH" in html
    assert 'id="epiAggSearchResults"' in html
    assert 'id="epiFilterApplyBtn"' in html
    assert "compositionstart" in html and "compositionend" in html
    assert "if (publicModeAgg)" in html

    # X60-X84, Y10-Y34 and T36-T50 are NEVER routed into Chapter V mental_behavioral_disorders
    assert "x60|x84|y10|y34|t36|t50" not in ss
    assert "x60|x84|y10|y34|t36|t50" not in html
    assert "matchIcdRange('X', 60, 84" in ss
    assert "matchIcdRange('Y', 10, 34" in ss
    assert "matchIcdRange('T', 36, 50" in ss
    assert "#research/niche-scorpionism" in ss
    assert "#research/niche-covid19" in ss
    assert "categories_3char" in ss and "specific_codes" in ss
    assert "monthly_series" in ss and "yearly_series" in ss
    assert "isSupVal(v)" in ss
    # Fallback reset respects snapshot capabilities & MAAT-MOB-01..08 closed
    assert "hasHistorical ? 'historical' : (hasAnnual ? 'annual' : 'single')" in html
    assert "fmtAgg(xhTot ?? 0)" not in ss
    assert "fmtAgg(yTot ?? 0)" not in ss
    assert "fmtAgg(tTot ?? 0)" not in ss
    assert "ql.replace(/\\./g, '')" in ss
    assert "Math.min(a, b)" in ss
    assert 'role="presentation"' in html
    assert "manifestArtifactCount != null ? Number(cfg.manifestArtifactCount) : 249" in (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
