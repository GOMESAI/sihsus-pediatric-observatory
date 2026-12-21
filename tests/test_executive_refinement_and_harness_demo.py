"""Automated tests for Axis III/IV/VI: Executive 6Q, Operational Harness Sandbox & Auditable Inventory."""

import json
from pathlib import Path

from src.audit_inventory import build_auditable_inventory


def test_executive_sixq_and_semantic_route_present_in_workspace_shell() -> None:
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "renderExecutiveSixQSummary" in shell_js
    assert "renderSemanticCid10Html" in shell_js
    assert "privacy-cell-suppressed" in shell_js
    assert "AUTHORIZE_FULL_2015_2025" not in shell_js


def test_operational_harness_9_stage_sandbox_present_in_html() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    for expected in (
        'id="harnessOpSandbox"',
        'id="harnessOpStageCard"',
        "PASS_VALID",
        "FAIL_CORRUPT_DBC",
        "FAIL_DUP_SHA256",
        "WARN_DATE_AGE",
        'id="opNextStepBtn"',
        'id="opRunAllBtn"',
        'id="opResetBtn"',
        "SYNTHETIC DEMO ONLY",
        'id="epiSemanticCid10Section"',
    ):
        assert expected in html


def test_auditable_inventory_manifest_builder(tmp_path: Path) -> None:
    out_path = tmp_path / "inventory.json"
    inv = build_auditable_inventory(root_dir=Path("."), out_path=out_path)
    assert out_path.exists()
    assert inv["versioned_artifact_count"] >= 20
    parsed = json.loads(out_path.read_text(encoding="utf-8"))
    assert parsed["versioned_artifact_count"] >= 20
    assert parsed["restricted_local_boundary_count"] == 3
    assert any(x["path"] == "src/privacy_filter.py" and x["status"] == "Aprovado" for x in parsed["versioned_artifacts"])
    assert any(x["path"] == "data/validated/" and x["publishable"] is False for x in parsed["restricted_non_publishable_boundaries"])


def test_executive_action_menu_order_matches_workflow() -> None:
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    start = shell_js.index("if (key === 'executive-summary'")
    end = shell_js.index("if (key === 'project-status'")
    exec_block = shell_js[start:end]

    pos_harness = exec_block.index('data-ws-route="audit/harness-demo"')
    pos_charts = exec_block.index('data-ws-route="research/charts"')
    pos_icd10 = exec_block.index('data-ws-route="research/icd10"')
    pos_readme = exec_block.index('data-ws-route="docs/readme"')
    pos_cover = exec_block.index('data-ws-route="cover"')
    assert pos_harness < pos_charts < pos_icd10 < pos_readme < pos_cover


def test_navigation_fixes_allow_folder_toggle_lens_switch_and_breadcrumbs() -> None:
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    nav_js = Path("assets/js/navigation-schema.js").read_text(encoding="utf-8")

    render_start = shell_js.index("function renderWorkspaceShell()")
    render_end = shell_js.index("function bindWorkspaceEvents(")
    render_block = shell_js[render_start:render_end]
    assert "ensureParentExpanded" not in render_block

    assert "lastExecRoute" in shell_js
    assert "lastTechRoute" in shell_js
    assert "addEventListener('popstate'" in shell_js
    assert "catHub = 'audit/modes'" in nav_js
