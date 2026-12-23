"""ECA 0-17 age-terminology, Triad permanent optimization/seal provenance & Seal UI tests."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def test_eca_age_terminology_does_not_reduce_0_17_adolescents_to_children() -> None:
    """0-17 cohort text in workspace-shell.js must use 'children and adolescents' / 'crianças e adolescentes'."""
    ws = (ROOT / "assets" / "js" / "workspace-shell.js").read_text(encoding="utf-8")
    forbidden_patterns = (
        r"\bnot unique children(?!\s+and\s+adolescents)\b",
        r"\bnão crianças únicas\b",
        r"\bmeasure unique children(?!\s+and\s+adolescents)\b",
        r"\bmede crianças únicas\b",
        r"\b115 different children(?!\s+and\s+adolescents)\b",
        r"\b115 crianças diferentes\b",
        r"\bchildren and teenagers\b",
        r"\bfamilies and children\b",
        r"\bdas famílias e das crianças\b",
        r"\bcrianças de 0 a 17\b",
        r"\bCOVID-19 em crianças é\b",
        r"\bchildren aged 0-17\b",
        r"\bpediatric children\b",
    )
    for pat in forbidden_patterns:
        assert not re.search(pat, ws, re.I), f"Forbidden 0-17 terminology matched: {pat}"


def test_permanent_journal_benchmark_and_seal_provenance_documented() -> None:
    """Triad rule, root README, and triad-seal.js document 10 journals, SHA-256 & IN DEVELOPMENT lock."""
    rule = (ROOT / ".agent" / "rules" / "triad-harness-designer-judge.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    seal_js = (ROOT / "assets" / "js" / "triad-seal.js").read_text(encoding="utf-8")
    search_js = (ROOT / "assets" / "js" / "search-index.js").read_text(encoding="utf-8")
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    seal_sha = "9d2cb11f6cda5e46a035962849485fcf7da0e6036fccdb71ba93dc6a6c43890c"
    journals = (
        "Epidemiologia e Serviços de Saúde",
        "Cadernos de Saúde Pública",
        "Revista de Saúde Pública",
        "Jornal de Pediatria",
        "Revista Brasileira de Epidemiologia",
        "BMC Public Health",
        "PLOS ONE",
        "BMJ Open",
        "The Lancet Child & Adolescent Health",
        "Pediatrics",
    )
    for j in journals:
        assert j in rule
        assert j in readme
    assert seal_sha in rule
    assert seal_sha in readme
    assert seal_sha in seal_js
    assert "const CURRENT_SEAL_STATE = SEAL_STATES.IN_DEVELOPMENT;" in seal_js
    assert "not peer review" in seal_js
    assert "triad-seal.js?v=5.7.0" in html
    assert "selo seal" in search_js
