"""DOC_TRUTH_BARRIER regression tests: ensure canonical docs, pilot report, and web identity remain aligned."""

from pathlib import Path


def test_pilot_report_preserved_for_jan_2024_and_latest_report_isolated() -> None:
    pilot_md = Path("docs/pilot_extraction_report.md").read_text(encoding="utf-8")
    latest_md = Path("docs/reports/latest_extraction_report.md").read_text(encoding="utf-8")

    assert "MG` / `2024-01`" in pilot_md
    assert "RDMG2401.dbc" in pilot_md
    assert "| Stage 4 · Core quality (`DIAG_PRINC` & `IDENT` non-blank) | 407 |" in pilot_md
    assert "RDMG2512.dbc" not in pilot_md

    assert "MG` / `2025-12`" in latest_md
    assert "RDMG2512.dbc" in latest_md


def test_canonical_docs_and_web_reflect_132_validated_and_cli_gated_mode3() -> None:
    for rel in (
        "docs/METHODOLOGY.md",
        "docs/transformation_rules.md",
        "docs/system_architecture.md",
        "assets/js/navigation-schema.js",
    ):
        txt = Path(rel).read_text(encoding="utf-8")
        assert "permanece BLOQUEADO" not in txt, f"Stale lock string in {rel}"
        assert "remains LOCKED" not in txt, f"Stale lock string in {rel}"

    html = Path("index.html").read_text(encoding="utf-8")
    assert "remains LOCKED until pilot validation" not in html
    assert "permanece BLOQUEADO até validação do piloto" not in html
    assert "132/132" in html

    profile_js = Path("assets/js/project-profile.js").read_text(encoding="utf-8")
    assert "releaseVersion: 'v5.6.1'" in profile_js
