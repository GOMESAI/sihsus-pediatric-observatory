"""Etapa 4 tests: SSOT derivation without stale fallbacks, P1-9 reconciliation, gate & manifest parity."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def test_etapa4_no_stale_fallbacks_or_dead_monthly_series_132() -> None:
    """P1-8: workspace-shell.js must never fall back to 118/162/161/38; dead monthly_series_132 removed."""
    ws = (ROOT / "assets" / "js" / "workspace-shell.js").read_text(encoding="utf-8")
    assert not re.search(r"\|\|\s*(118|162|161|38)\b", ws)
    pp = (ROOT / "assets" / "js" / "project-profile.js").read_text(encoding="utf-8")
    sec = (ROOT / "assets" / "js" / "security-sanitize.js").read_text(encoding="utf-8")
    assert "monthly_series_132" not in pp
    assert "monthly_series_132" not in sec


def test_etapa4_p1_9_pillars_deliverables_and_mode3_reconciled() -> None:
    """P1-9: 8 reproducibility pillars consistent, d-1..d-7 marked done, Mode 3 status dynamic."""
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    nav = (ROOT / "assets" / "js" / "navigation-schema.js").read_text(encoding="utf-8")
    assert not re.search(r"7\s+reproducibility", html, re.I)
    assert not re.search(r"7\s+pilares", html, re.I)
    assert not re.search(r"7\s+pilares", nav, re.I)
    assert "0/8" in html and "0/7" not in html
    assert "137 tests" not in html and "135 automated" not in html
    assert "8 pillars for repo replication" in html
    assert "8 pilares para replicar o repo" in html
    assert "COMPLETED_DELIVERABLE_PATHS" in html
    assert "snap.mode3_locked ? 'LOCKED' : 'VALIDATED (132/132)'" in html


def test_etapa4_manifest_and_gate_cover_core_governance_files() -> None:
    """P1-7: Manifest includes gate, lockfile, CITATION.cff, CHANGELOG.md, and gate verifies them."""
    manifest = json.loads((ROOT / "PROJECT_INTEGRITY_MANIFEST.json").read_text(encoding="utf-8"))
    paths = {a["path"] for a in manifest.get("artifacts", [])}
    for req in (
        "scripts/verify_release_gates.py",
        "requirements.lock",
        "CITATION.cff",
        "CHANGELOG.md",
        "PROJECT_METADATA.json",
        "tests/test_etapa4_ssot_gate_manifest_truth.py",
    ):
        assert req in paths
    gate = (ROOT / "scripts" / "verify_release_gates.py").read_text(encoding="utf-8")
    assert "(md/html/js/py/json/dax/bim/sql/yml/yaml)" in gate
    assert "required_core" in gate


def test_etapa4_security_sanitize_residual_keys_and_reconciliation() -> None:
    """Etapa 3 residual: float rate keys in NON_COUNT_NUMERIC_KEYS and normalized public_total.display."""
    sec = (ROOT / "assets" / "js" / "security-sanitize.js").read_text(encoding="utf-8")
    for k in ("mean_los_cap_v", "pctOfChapterV", "chapter_v_rate_pct", "chapter_v_top2_cnes_share_pct"):
        assert f"'{k}'" in sec
    assert "display: v.suppressed ? '<5' : String(maskedVal ?? 0)" in sec
    assert "const rec = maskCountsDeep({ ...recIn }, '');" in sec
