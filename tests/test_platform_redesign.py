"""Regression tests for v3.0.0 workspace, single-source snapshot, and safety guardrails."""

import json
import re
from pathlib import Path

from acquisition.services.security_guard import audit_repository_security
from src.epidemiological_analytics import AGE_STRATA_ORDER


def _extract_embedded_snapshot(html_text: str) -> dict:
    match = re.search(
        r"// <HARNESS_SNAPSHOT_START>\s*const DEFAULT_HARNESS_SNAPSHOT = (\{.*?\});\s*// <HARNESS_SNAPSHOT_END>",
        html_text,
        re.DOTALL,
    )
    assert match is not None, "DEFAULT_HARNESS_SNAPSHOT block missing from HTML"
    return json.loads(match.group(1))


def test_html_parity_classic_scripts_and_csp() -> None:
    index_text = Path("index.html").read_text(encoding="utf-8")
    assert not Path("PAINEL_ESTUDOS.html").exists()

    for expected in (
        'http-equiv="Content-Security-Policy"',
        'href="assets/css/design-system.css?v=5.7.2-tour-return3"',
        'href="assets/css/workspace.css?v=5.7.2-tour-return3"',
        'src="assets/js/project-profile.js?v=5.7.2"',
        'src="assets/js/navigation-schema.js?v=5.7.2"',
        'src="assets/js/scroll-manager.js?v=5.7.2"',
        'src="assets/js/search-index.js?v=5.7.2"',
        'src="assets/js/workspace-shell.js?v=5.7.2"',
        'id="wsAppShell"',
        'id="wsTopbar"',
        'id="wsSidebar"',
        'id="wsMain"',
        "Gabriel Gomes da Silva",
    ):
        assert expected in index_text

    assert 'type="module"' not in index_text
    assert "https://cdn." not in index_text
    assert "https://unpkg.com" not in index_text


def test_portuguese_age_typo_removed_from_engine_reports_and_html() -> None:
    assert ("15 to 17 years", "15 a 17 anos") in AGE_STRATA_ORDER
    assert ("15 to 17 years", "15 to 17 anos") not in AGE_STRATA_ORDER
    assert "15 to 17 anos" not in Path("index.html").read_text(encoding="utf-8")
    assert "15 to 17 anos" not in Path("docs/annual_2024_report.md").read_text(encoding="utf-8")


def test_embedded_snapshot_is_sanitized_and_reconciled() -> None:
    html_text = Path("index.html").read_text(encoding="utf-8")
    snap = _extract_embedded_snapshot(html_text)

    assert snap["mode3_locked"] is False
    assert snap["coverage_summary"]["counts"]["AVAILABLE_VALIDATED"] == 132
    assert snap["coverage_summary"]["counts"]["PENDING_VERIFICATION"] == 0
    assert snap["coverage_summary"]["full_series_complete"] is True
    assert snap["warehouse_summary"]["sql_vs_python_reconciled"] is True
    hist = snap["historical_analytics"]
    assert hist["months_validated"] == 132
    assert hist["reconciliation_historical"]["final_validated"] == 46134

    pilot = snap["pilot_baseline_2024_01"]
    assert pilot["accepted_aihs"] == 407
    assert pilot["chapter_v_aihs"] == 10

    annual = snap["annual_analytics"]
    assert annual["months_validated"] == 12
    assert annual["reconciliation_annual"]["final_validated"] == 5281
    assert annual["reconciliation_annual"]["reconciliation_balanced"] is True

    ep_ann = annual["epidemiological_annual"]
    assert ep_ann["chapter_v_by_age"]["total_chapter_v_primary_aihs"] == 115
    assert ep_ann["self_harm_x60_x84"]["total_self_harm_aihs"] == "<5"

    for row in ep_ann["self_harm_x60_x84"].get("detail_rows", []):
        assert "nAih" not in row
        assert str(row.get("recordRef", "")).startswith("SH-")
    assert re.search(r"\b31(?:1[5-9]|2[0-5])\d{9}\b", html_text) is None


def test_project_profile_preserves_unverified_optional_fields() -> None:
    profile_js = Path("assets/js/project-profile.js").read_text(encoding="utf-8")
    assert "age: null" in profile_js
    assert "2026-11-28" in profile_js
    assert "Gabriel Gomes da Silva" in profile_js
    assert "Public Healthcare Professional | Nursing Technician" in profile_js
    assert "Systems Analysis and Development Student" in profile_js
    assert "Undergraduate Technologist Program" in profile_js
    assert "SIH/SUS Pediatric Hospitalization Observatory" in profile_js


def test_workspace_shell_preserves_static_safety_boundaries() -> None:
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "Static GitHub Pages never executes Python" in shell_js
    assert "AIH" in shell_js
    assert "safeJsonParse" in Path("index.html").read_text(encoding="utf-8")


def test_no_stale_35_test_count_claims_in_html_or_readme() -> None:
    for path in (Path("index.html"), Path("README.md")):
        txt = path.read_text(encoding="utf-8")
        assert re.search(r"\b35\s+(?:automated|tests?|testes?)", txt, re.IGNORECASE) is None


def test_security_audit_passes_cleanly_including_frontend_assets() -> None:
    report = audit_repository_security(Path("."))
    counts = report["severity_counts"]
    assert counts["CRITICAL"] == 0
    assert counts["HIGH"] == 0
    assert counts["MEDIUM"] == 0
