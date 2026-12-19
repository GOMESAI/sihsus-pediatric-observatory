"""Adversarial privacy, complementary suppression, SSOT, semantics, and filter regression tests (v5.6.0)."""

import json
import re
from pathlib import Path

META_SKIP = (
    "threshold", "month", "version", "rank", "los", "day", "min", "max",
    "expected", "code", "distinct_cnes", "mismatch", "missing_or",
    "missing_principal", "quarter", "priority", "order", "level", "schema",
    "window", "stride", "pilot_year", "seq", "yearscount", "valid_los",
)


def _load_snapshot(html: str) -> dict:
    m = re.search(
        r"// <HARNESS_SNAPSHOT_START>\s*const DEFAULT_HARNESS_SNAPSHOT = (\{.*?\});\s*// <HARNESS_SNAPSHOT_END>",
        html,
        re.DOTALL,
    )
    assert m is not None, "DEFAULT_HARNESS_SNAPSHOT missing"
    return json.loads(m.group(1))


def test_adversarial_zero_small_cells_and_complementary_suppression_in_public_snapshot() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    snap = _load_snapshot(html)

    # 1. Zero raw integer 1..4 count fields anywhere in public snapshot
    leaks = []

    def walk(obj, path="$"):
        if isinstance(obj, dict):
            if any(seg in path for seg in ("privacy_governance", "warehouse_summary", "coverage_summary", "source_url")):
                return
            for k, v in obj.items():
                kl = k.lower()
                if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 4:
                    if not any(sk in kl for sk in META_SKIP):
                        leaks.append((f"{path}.{k}", v))
                else:
                    walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, it in enumerate(obj):
                walk(it, f"{path}[{i}]")

    walk(snap)
    assert leaks == [], f"Raw 1-4 count(s) leaked in DEFAULT_HARNESS_SNAPSHOT: {leaks[:10]}"

    # 2. Row-level records completely stripped
    for sec in (
        snap.get("epidemiological_analytics"),
        snap.get("annual_analytics", {}).get("epidemiological_annual"),
        snap.get("historical_analytics", {}).get("epidemiological_historical"),
    ):
        assert sec["research_explorer_records"] == []
        assert sec["research_explorer_redacted_for_privacy"] is True
        assert sec["clinical_plausibility"]["flagged_records"] == []
        assert sec["self_harm_x60_x84"]["detail_rows"] == []

    # 3. Adversarial subtraction checks: no single '<5' cell recoverable from total
    ann_at = snap["annual_analytics"]["epidemiological_annual"]["chapter_v_by_age"]["age_totals"]
    assert ann_at["< 1 year"] == "<5"
    assert ann_at["1 to 4 years"] == "<5"
    assert ann_at["5 to 9 years"] == "suppr.", "5-9y must be complementary-suppressed to block 115-(5+34+74)=2 -> (1,1)"

    ms_cv = [r["chapter_v_aihs"] for r in snap["annual_analytics"]["monthly_series"]]
    assert ms_cv.count("<5") >= 1 and "suppr." in ms_cv, "2024 monthly Cap. V requires complementary suppression"

    ys_dep = [r["depressive_episodes"] for r in snap["historical_analytics"]["yearly_series"]]
    assert ys_dep.count("<5") >= 1 and "suppr." in ys_dep, "2015-2025 yearly F32-F33 requires complementary suppression"

    # 4. Sandbox JS source must not leak hardcoded raw 3, 1, 1, 3 counts
    assert "[isEn ? '4. Self-Harm X60–X84' : '4. Autolesão X60–X84', 3]" not in html
    assert "[isEn ? '< 1 year' : 'Menores de 1 ano', 1, '<5']" not in html

    # 5. Zero stale UI versions, stale test counts, or prevalence/incidence mislabeling
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "v4.1.0" not in html
    assert "99 pytest" not in ws
    assert "99 testes" not in ws
    assert "Pre-Git → v5.2.0" not in ws
    assert "Prevalence Highlights" not in html
    assert "Mês de Maior Prevalência" not in html
    assert "Grupo Etário de Maior Incidência" not in html

    # 6. Accent-insensitive search + honest public filter behavior
    si = Path("assets/js/search-index.js").read_text(encoding="utf-8")
    assert "normalize('NFD')" in si
    assert "publicModeAgg ? 'disabled" in html
    assert "activeSubDenom" in html


def test_v570_global_backlit_design_and_dedicated_pages() -> None:
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    ds = Path("assets/css/design-system.css").read_text(encoding="utf-8")
    css = Path("assets/css/workspace.css").read_text(encoding="utf-8")
    html = Path("index.html").read_text(encoding="utf-8")

    # Zero stale 136 manifest count or 102 test claims in active UI
    assert "<p class=\"kpi-num\">136</p>" not in ws
    assert "102 pytest" not in html
    assert "102 testes" not in html
    assert "Prevalência Anual" not in html

    # Zero mid-sentence ALL-CAPS NÃO / NOT in active prose
    assert "do NOT represent unique" not in ws
    assert "NÃO representam pacientes" not in ws
    assert "do NOT replace laboratory" not in ws
    assert "NÃO substituem a incidência" not in ws
    assert "What does this NOT prove?" not in ws
    assert "O que isso NÃO prova?" not in ws
    assert "do NOT modify the official" not in html
    assert "NÃO alteram a publicação" not in html

    # All 5 dedicated technical/audit/docs pages exist
    for key_marker in (
        "if (key === 'data-validation')",
        "if (key === 'qa-testing')",
        "if (key === 'data-integrity')",
        "if (key === 'technical-docs-map')",
    ):
        assert key_marker in ws

    # Backlit global CSS accents exist
    assert ".q-card::before" in ds
    assert ".q-card.glow::after" in ds
    assert ".pub-card.is-indigo" in css
    assert ".ws-page-header::before" in css
