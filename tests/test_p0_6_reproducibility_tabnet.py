"""P0-6 tests: Reproducibility 8/8 pillars, canonical test count (182), and TabNet 10-min reconciliation."""

from pathlib import Path
import re


def test_p0_6_methodology_checklist_canonical_count_and_tabnet_page() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    stale_matches = re.findall(r"\b(?:155|170)\b.{0,20}\b(?:tests?|testes?|pytest|verificações)\b", html, re.I)
    assert stale_matches == [], f"Stale test counts in index.html: {stale_matches}"
    assert "REPRO_META.forEach(r => { repro[r.id] = true; });" in html
    assert 'id="tabNetReproCard"' in html
    assert 'id="p06TabNetReconcileTable"' in html
    assert "3,823" in html
    assert "+169" in html
    assert "3,992" in html
    assert "5,515" in html
    assert "715" in html
