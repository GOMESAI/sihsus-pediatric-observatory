"""Tests for v3.0.0 hierarchical workspace, Quantum color system, search & scroll architecture."""

from pathlib import Path


def test_hierarchical_navigation_defines_five_categories_and_nested_weeks() -> None:
    nav_js = Path("assets/js/navigation-schema.js").read_text(encoding="utf-8")
    for cat_id in ("cat-overview", "cat-research", "cat-engineering", "cat-docs", "cat-audit"):
        assert cat_id in nav_js
    for week_id in ("docs/weeks", "docs/weeks/w1", "docs/weeks/w2", "docs/weeks/w3", "docs/weeks/w4"):
        assert week_id in nav_js
    assert "getBreadcrumbs" in nav_js
    assert "parseHashRoute" in nav_js


def test_sequential_bottom_bar_removed() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    assert 'id="journeyBottomBar"' not in html
    assert not Path("assets/js/journey-nav.js").exists()
    assert not Path("assets/js/executive-journey.js").exists()
    assert not Path("assets/css/experience.css").exists()


def test_quantum_design_system_defines_semantic_viz_colors_and_missing_classes() -> None:
    ds_css = Path("assets/css/design-system.css").read_text(encoding="utf-8")
    for token in ("--viz-cyan", "--viz-indigo", "--viz-emerald", "--viz-violet", "--viz-teal", "--viz-amber", "--viz-rose"):
        assert token in ds_css
    for cls in (".terminal-box", ".badge-danger", ".filter-btn", ".hscroll-wrap.can-scroll-left", ".hscroll-wrap.can-scroll-right"):
        assert cls in ds_css


def test_workspace_css_includes_drawer_search_collapsible_and_print_rules() -> None:
    ws_css = Path("assets/css/workspace.css").read_text(encoding="utf-8")
    for selector in (".ws-topbar", ".ws-sidebar", ".ws-drawer", ".ws-search-modal", "details.readme-section-details", "@media print"):
        assert selector in ws_css


def test_scroll_manager_tracks_edges_and_drawer_lock() -> None:
    sm_js = Path("assets/js/scroll-manager.js").read_text(encoding="utf-8")
    assert "can-scroll-left" in sm_js
    assert "can-scroll-right" in sm_js
    assert "setDrawerScrollLock" in sm_js
    assert "syncScrollOnNavigate" in sm_js


def test_search_index_covers_readme_notebooks_checklists_and_fields() -> None:
    sr_js = Path("assets/js/search-index.js").read_text(encoding="utf-8")
    for symbol in ("readmeHtml", "SECTIONS_META", "NOTEBOOK_SCHEMAS", "FIELDS_META", "DELIVERABLES_META", "getSharedVerifiedMetrics", "<mark>"):
        assert symbol in sr_js


def test_cover_and_tools_menu_expose_honest_status_without_mode3_unlock() -> None:
    sh_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    for status_label in ("IN DEVELOPMENT", "checked competencies", "Pending", "In Preparation"):
        assert status_label in sh_js
    assert "wsToolsMenu" in sh_js
    assert "AUTHORIZE_FULL_2015_2025" not in sh_js
