"""Regression tests enforcing Permanent Rules R1, R2, R3, R4, R5, and R7 on built production artifacts.

Every test here was designed to FAIL on pre-fix commit c47cd54 (Niche A split <1/1–4 vs 0–4 leak,
baseline zero-dot suppressed markers, fixed 12%/14% fake bars, missing R4 derivation proofs).
"""

import json
from pathlib import Path
import re

from src.suppression_authority import (
    CellState,
    audit_built_artifacts,
    build_justified_suppression_report,
    classify_cell_state,
)

ROOT = Path(__file__).resolve().parent.parent


def test_r1_r2_r4_r5_r7_built_artifacts_pass() -> None:
    report = audit_built_artifacts(ROOT)
    assert report["passed"] is True, f"Built-artifact audit failed: {report['violations']}"
    assert report["violation_count"] == 0
    assert report["coupled_solver_m1_m2"] == "passed"
    for mname, sb in report["merged_subband_feasible_bounds"].items():
        for band, rng in sb.items():
            assert rng[1] - rng[0] >= 5, f"{mname} {band} feasible range too narrow: {rng}"
    assert report["reconciliation_r7"] == {
        "study_a_pediatric_mh": 715,
        "study_b_scorpionism": 5515,
        "study_c_covid19": 3992,
    }


def test_r4_every_large_complementary_suppression_justified() -> None:
    just = build_justified_suppression_report(ROOT)
    assert just["unjustified_count"] == 0, f"Unjustified suppressions: {just['unjustified_suppressions']}"
    assert just["justified_count"] > 0
    assert all(p.get("justified") is True for p in just["justified_suppressions"]), (
        f"False-pass entry inside justified_suppressions: {[p for p in just['justified_suppressions'] if p.get('justified') is not True]}"
    )
    # Verify Study A flow.same_mun carries explicit derivation equation pointing to diff_mun (<5)
    a_flow = [x for x in just["justified_suppressions"] if x["suppressed_cell"] == "study_a_pediatric_mh.full_period.flow.same_mun"]
    assert len(a_flow) == 1
    assert "diff_mun" in a_flow[0]["protected_cell"]
    assert "715 - same_mun" in a_flow[0]["derivation_equation"]
    # Verify Study B & C annual occurrence rates are tagged omitted (NOT suppressed)
    assert just["omitted_occurrence_rate_count"] == 17  # 11 years B + 6 active years C
    for item in just["omitted_rates_not_suppressed"]:
        assert item["state"] == CellState.OMITTED_DENOMINATOR_MISMATCH.value


def test_r5_study_a_age_0_4_merged_no_split_subband_contradiction() -> None:
    tw_txt = (ROOT / "assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    tw = json.loads(re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", tw_txt, re.S).group(1))
    sa = tw["niches"]["study_a_pediatric_mh"]

    # Neither full_period.age_strata nor year_x_age.col_totals exposes split <1 / 1–4 counts
    for container_name, container in (("full_period", sa["full_period"]["age_strata"]), ("col_totals", sa["year_x_age"]["col_totals"])):
        for band in ("< 1 year", "1 to 4 years"):
            cell = container[band]
            assert cell["suppressed"] is True, f"{container_name}.{band} must be merged/suppressed"
            assert cell["count"] is None
            assert cell.get("merged_into") == "0 to 4 years"
            assert classify_cell_state(cell) == CellState.MERGED_TO_SAFE_BAND

    # Safe merged band 0–4 == 19 reconciles cleanly with 29 + 227 + 440 == 715
    merged = sa["full_period"]["age_strata_merged"]
    assert merged["0 to 4 years"]["count"] == 19
    assert merged["0 to 4 years"]["suppressed"] is False
    assert (
        merged["0 to 4 years"]["count"]
        + merged["5 to 9 years"]["count"]
        + merged["10 to 14 years"]["count"]
        + merged["15 to 17 years"]["count"]
    ) == 715

    # DEFAULT_HARNESS_SNAPSHOT agrees on merged 0–4 band (19) and hides <1 / 1–4
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    snap = json.loads(re.search(r"const DEFAULT_HARNESS_SNAPSHOT = (\{.*?\});\s*\n", html, re.S).group(1))
    hist_cv = snap["historical_analytics"]["epidemiological_historical"]["chapter_v_by_age"]
    assert hist_cv["age_totals"]["< 1 year"] == "suppr."
    assert hist_cv["age_totals"]["1 to 4 years"] == "suppr."
    assert hist_cv["merged_bands"]["0 to 4 years"] == 19


def test_r3_no_baseline_suppressed_dots_and_no_fake_12pct_bar() -> None:
    twu = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    ws = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    ih = (ROOT / "index.html").read_text(encoding="utf-8")
    assert not re.search(r"hasVal\s*\?\s*Math\.round\(.*?\)\s*:\s*\(\s*H\s*-\s*padY\s*\)", twu, re.S)
    assert "padT + plotH - 6" not in twu
    assert "suppressed to protect small cells" in twu
    assert "suprimidos para proteger pequenas células" in twu
    assert "is-merged" in twu
    assert not re.search(r"cvSup\s*\?\s*12\s*:", ws)
    assert not re.search(r"sSup\s*\?\s*14\s*:", ih)
    assert "Omitted (occurrence ≠ resident denominator)" in twu


def test_governance_charters_and_reports_exist() -> None:
    assert (ROOT / "governance/README.md").is_file()
    assert (ROOT / "governance/RULES.md").is_file()
    subagents = sorted(p.name for p in (ROOT / "governance/subagents").glob("*.md"))
    assert len(subagents) == 9
    assert (ROOT / "governance/reports/justified_suppression_report.json").is_file()
    assert (ROOT / "governance/reports/stage1_differencing_audit.json").is_file()
