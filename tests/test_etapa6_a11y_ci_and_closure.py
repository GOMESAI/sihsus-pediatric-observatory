"""Etapa 6 tests: WCAG contrast CSS tokens, --border-strong, noscript, modal ARIA & pinned CI pip."""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def test_etapa6_css_contrast_tokens_border_strong_and_focus_visible() -> None:
    """P1-14/P2: --border-strong defined, --primary #1d4ed8 (>=4.5:1 vs #fff), :focus-visible present."""
    for css_name in ("index-core.css", "design-system.css"):
        css = (ROOT / "assets" / "css" / css_name).read_text(encoding="utf-8")
        assert "--border-strong:" in css
        assert "--primary: #1d4ed8;" in css
        assert ":focus-visible" in css


def test_etapa6_index_noscript_stage_aria_live_and_modal_labelledby() -> None:
    """P1-14: <noscript> fallback present, wsCustomStage free of aria-live, epiAuditModal aria-labelledby."""
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "<noscript>" in html
    assert '<div id="wsCustomStage"></div>' in html
    assert '<div id="wsCustomStage" aria-live="polite">' not in html
    assert 'aria-labelledby="epiAuditModalTitle"' in html


def test_etapa6_ci_pins_pip_and_uses_requirements_lock() -> None:
    """P1-15: CI pins pip==24.3.1 and installs from requirements.lock without unpinned --upgrade pip."""
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "pip==24.3.1" in ci
    assert "pip install --upgrade pip" not in ci
    assert "requirements.lock" in ci


def test_etapa6_final_audit_inventory_exists() -> None:
    """Etapa 6 closure: itemized audit inventory document exists and records honest statuses."""
    inv = (ROOT / "docs" / "FINAL_AUDIT_INVENTORY_2026_12_22.md").read_text(encoding="utf-8")
    for key in ("P0-1", "P0-5", "P1-1", "P1-15", "NÃO VERIFICADO"):
        assert key in inv
