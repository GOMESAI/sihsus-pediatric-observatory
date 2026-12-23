"""P0-5 tests: Scope Universes Bridge, IDENT/COD_IDADE rules, and Study C B34.2 overlap."""

from pathlib import Path


def test_p0_5_universe_bridge_present_in_ui_and_errata() -> None:
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    errata = Path("P0_AUDIT_AND_ERRATA_2026_12_23.md").read_text(encoding="utf-8")

    for doc in (ws, errata):
        assert "14,430,324" in doc
        assert "1,982,744" in doc
        assert "46,134" in doc
        assert "5,281" in doc
        assert "5,515" in doc
        assert "3,992" in doc
        assert "3,823" in doc
        assert "169" in doc
        assert "1,982,348" in doc
        assert "396" in doc

    assert 'id="p05UniverseBridgeTable"' in ws
    assert "2025-10..2025-12" in ws
