"""P1 tests: Seasonality (P1-1), Cost (P1-2), Terminology (P1-4), Seal (P1-5), Export (P1-6), 410/410 (P1-8)."""

import json
from pathlib import Path
import re


def test_p1_1_seasonality_single_window_aug_dec() -> None:
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "Aug–Dec" in ws and "2,680" in ws and "48.59%" in ws
    assert "Dec–Mar = " not in ws


def test_p1_2_cost_omitted_from_executive_and_flagged_exploratory() -> None:
    ui = Path("assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    assert "ctx.isTech" in ui
    assert "not budget evidence" in ui
    assert "não é prova orçamentária" in ui


def test_p1_4_zero_pediatric_patients_residual_terms() -> None:
    for rel in (
        "assets/js/workspace-shell.js",
        "assets/js/thoth-wave-ui.js",
        "assets/js/navigation-schema.js",
        "index.html",
        "README.md",
    ):
        txt = Path(rel).read_text(encoding="utf-8", errors="ignore")
        hits = re.findall(r"pediatric patients|pacientes pedi[áa]tricos", txt, re.I)
        assert hits == [], f"Forbidden term in {rel}: {hits}"


def test_p1_5_p1_6_seal_and_csv_export_metadata() -> None:
    seal = Path("assets/js/triad-seal.js").read_text(encoding="utf-8")
    assert "CURRENT_SEAL_STATE = SEAL_STATES.IN_DEVELOPMENT" in seal
    assert "Ptah executes. Ma\\'at audits with veto. Thoth communicates verified evidence." in seal

    ui = Path("assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    assert "2026-12-13_to_2026-12-22" in ui
    assert "lt5_includes_zero=true (0..4=<5_beside_suppression; supr.=complementary_protection; full_[0,4]_interval_M1_M2; N/A=missing)" in ui


def test_p1_8_study_c_410_410_coincidence_in_bundle() -> None:
    js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    fp_age = json.loads(m.group(1))["niches"]["study_c_covid19"]["full_period"]["age_strata"]
    assert fp_age["10 to 14 years"]["count"] == 410
    assert fp_age["15 to 17 years"]["count"] == 410
