"""P0 regression tests: Single Source of Truth, <5 small-cell masking, Outlier removal, and safe root routing."""

import json
from pathlib import Path
import re

from acquisition.services.security_guard import PIPELINE_RELEASE_VERSION
from src.audit_inventory import VERSION as INVENTORY_VERSION


def test_single_source_of_truth_version_across_all_active_files() -> None:
    meta = json.loads(Path("PROJECT_METADATA.json").read_text(encoding="utf-8"))
    ver = meta["version"]
    assert ver == "5.7.2"
    assert PIPELINE_RELEASE_VERSION == ver
    assert INVENTORY_VERSION == ver

    profile_js = Path("assets/js/project-profile.js").read_text(encoding="utf-8")
    assert f"releaseVersion: 'v{ver}'" in profile_js

    cff = Path("CITATION.cff").read_text(encoding="utf-8")
    assert f"version: {ver}" in cff

    html = Path("index.html").read_text(encoding="utf-8")
    refs = re.findall(r'(?:href|src)="(assets/[^"]+)"', html)
    assert len(refs) >= 8
    for r in refs:
        # panel-guide.js extra suffix: tour round-1 fix shipped under the
        # unchanged ?v=5.7.2 and browsers kept the cached pre-fix asset.
        bust = {"assets/js/panel-guide.js", "assets/css/index-core.css",
                "assets/css/design-system.css", "assets/css/workspace.css"}
        suffix = f"?v={ver}-tour-return3" if r.split("?")[0] in bust else f"?v={ver}"
        assert r.endswith(suffix), f"Out-of-sync cache-busting query string: {r}"


def test_no_stale_37_test_claims_and_no_active_outlier_references() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    assert re.search(r"\b37\s+(?:pytest|tests?|testes?|verifica)", html, re.I) is None

    for rel in (
        "assets/js/workspace-shell.js",
        "assets/js/navigation-schema.js",
        "assets/js/search-index.js",
    ):
        txt = Path(rel).read_text(encoding="utf-8")
        assert "outlier" not in txt.lower(), f"Outdated Outlier mention remained in active UI file: {rel}"


def test_p0_small_cell_masking_and_honest_empty_state_and_safe_root() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    nav_js = Path("assets/js/navigation-schema.js").read_text(encoding="utf-8")
    search_js = Path("assets/js/search-index.js").read_text(encoding="utf-8")

    # Sandbox Study A 2024 JSON must never print raw 1..4 for X60-X84
    assert re.search(r"self_harm_x60_x84_aihs\s*:\s*[1-4]\b", html) is None
    assert "self_harm_x60_x84_public: '<5'" in html

    # Workspace charts must mask <5 instead of printing prose small counts or raw small bar labels
    assert re.search(r"\b(?:One|Two|Three|Four)\s+pediatric\s+AIHs\s+carried\s+secondary\s+X60", shell_js, re.I) is None
    assert "X60–X84 secondary layer is masked as <5" in shell_js
    assert "const isSup = isSupprLabel || isLt5Label || (v > 0 && v < 5) || (anyRowSup && v === 0);" in shell_js

    # Honest privacy empty state in explorer table
    assert "Individual child records are withheld in the public version for privacy protection" in html

    # Root URL without hash always opens Cover; invalid #hash shows explicit Not-Found (R10)
    assert "const startRoute = parsed.route || 'cover';" in shell_js
    assert "navigateTo('not-found', { skipHashUpdate: true });" in shell_js

    # Chart count matches 8 (not 6)
    assert "Six color-coded analytical charts" not in nav_js
    assert "Seis gráficos analíticos coloridos" not in nav_js
    assert "Gráficos analíticos do Estudo A (Montes Claros)" in nav_js

    # Search displayText uses active language only (no EN+PT concat and no internal keywords leakage — B6)
    assert "displayText: isEn ? String(r.descEn || '') : String(r.descPt || '')," in search_js
    assert "${r.descEn || ''} ${r.keywords || ''}" not in search_js
    assert "${r.descPt || ''} ${r.keywords || ''}" not in search_js

    # CI workflows and governance files exist (CodeQL uses GitHub Default Setup to avoid duplicate SARIF uploads)
    for p in (
        ".github/workflows/ci.yml",
        ".github/dependabot.yml",
        "requirements.lock",
        "scripts/verify_release_gates.py",
        "docs/RISK_REGISTER_AND_MITIGATIONS.md",
        "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md",
        "CITATION.cff",
        "CHANGELOG.md",
    ):
        assert Path(p).exists(), f"Missing CI/governance file: {p}"
