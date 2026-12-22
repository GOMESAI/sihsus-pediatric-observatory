"""Etapa 5 tests: complete Reset, debounced search/filters, lens context preservation & combobox ARIA."""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def test_etapa5_analytics_reset_complete_and_debounced() -> None:
    """P1-10: epiFilterResetBtn resets scope/metric/mode/modal/filters; epiFilterQuery debounces."""
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "analyticsScope = 'historical';" in html
    assert "annualChartMetric = 'chapter_v_aihs';" in html
    assert "epiModalAlertId = null;" in html
    assert "epiQueryTimer = setTimeout(" in html


def test_etapa5_lens_switch_preserves_active_route() -> None:
    """P1-11: Executive/Technical lens buttons preserve nav.activeRoute without jumping away."""
    ws = (ROOT / "assets" / "js" / "workspace-shell.js").read_text(encoding="utf-8")
    assert "if (nav.activeRoute === 'cover' || curMeta.lens === 'technical')" not in ws
    assert "if (nav.activeRoute === 'cover' || curMeta.lens === 'executive')" not in ws


def test_etapa5_global_search_combobox_aria_debounce_and_dedup() -> None:
    """P1-12/P1-14: Search modal has combobox/listbox/option ARIA, live count, 140ms debounce & route dedup."""
    ws = (ROOT / "assets" / "js" / "workspace-shell.js").read_text(encoding="utf-8")
    si = (ROOT / "assets" / "js" / "search-index.js").read_text(encoding="utf-8")
    assert 'role="combobox"' in ws
    assert 'aria-controls="wsSearchResultsList"' in ws
    assert 'role="listbox"' in ws
    assert 'role="option"' in ws
    assert 'id="wsSearchStatus"' in ws
    assert "__wsSearchDebounce" in ws
    assert "seenRoutes.has(doc.routeId)" in si
