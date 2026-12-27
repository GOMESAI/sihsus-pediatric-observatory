"""Tests for Etapa 4: Niche B & C 2015-2025 panels, accessible tables, filters, and anti-oracle JS payload."""

import json
from pathlib import Path
import re


def test_bc_series_data_js_exists_loaded_and_privacy_safe() -> None:
    idx = Path("index.html").read_text(encoding="utf-8")
    assert 'assets/js/bc-series-data.js?v=5.7.1' in idx

    js = Path("assets/js/bc-series-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.BC_SERIES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    payload = json.loads(m.group(1))

    assert payload["study_b_scorpionism"]["totalAih"] == 5515
    assert payload["study_c_covid19"]["totalAih"] == 3992

    # Ensure zero 1..4 integer leaks in any count/n/total key
    stack = [payload]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            for k, v in cur.items():
                if k in ("count", "n", "total") and isinstance(v, int):
                    assert not (1 <= v <= 4), f"Small count leak in {k}={v}"
            stack.extend(cur.values())
        elif isinstance(cur, list):
            stack.extend(cur)


def test_workspace_shell_renders_etapa4_bc_panels_controls_and_tables() -> None:
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8") + "\n" + Path("assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    for token in (
        "BC_SERIES_2015_2025",
        "data-bc-period",
        "data-bc-reset",
        "data-bc-export",
        "NOT ANSWERABLE HERE",
        "NÃO RESPONDÍVEL AQUI",
        "5,515 AIHs by occurrence in MG",
        "5.515 AIHs por ocorrência em MG",
        "3,992 AIHs by occurrence",
        "3.992 AIHs por ocorrência",
        "416 AIHs",
        "150 AIHs",
        "Pre-pandemic structural zero (0)",
        "Zero estrutural pré-pandemia (0)",
    ):
        assert token in ws, f"Missing Etapa 4 token in workspace-shell.js: {token}"


def test_etapa5_thoth_polish_and_locale_parity() -> None:
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8") + "\n" + Path("assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    wcss = Path("assets/css/workspace.css").read_text(encoding="utf-8")
    assert "Studies A/B/C 2015–2025 internally checked" in ws
    assert "132-DBC CLI batch Pending" not in ws
    assert "95% CI" in ws and "/100 mil" in ws
    assert "suppr." in ws and "ws-thoth-guardrail" in ws
    assert "URLSearchParams" in ws and "replaceState" in ws
    assert "prefers-reduced-motion" in wcss
    idx = Path("index.html").read_text(encoding="utf-8")
    assert "Clique em <strong>A · Saúde Mental</strong> acima para abri-los" not in idx
    assert "BC_SERIES_2015_2025" in idx
    bc_js = Path("assets/js/bc-series-data.js").read_text(encoding="utf-8")
    assert "Other municipalities (>=5 & grouped tail)" in bc_js
