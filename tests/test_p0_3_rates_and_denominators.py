"""P0-3 tests: Annual vs. Cumulative Hospitalization Rates and Denominator Declarations."""

import json
from pathlib import Path
import re


def test_p0_3_recompute_mean_annual_and_cumulative_rates_abc() -> None:
    js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    payload = json.loads(m.group(1))

    specs = [
        ("study_a_pediatric_mh", 715, 715, 97905, 11, 66.39, 730.3),
        ("study_b_scorpionism", 5515, 5485, 4517400, 11, 11.04, 121.42),
        ("study_c_covid19", 3992, 3967, 4517400, 6, 14.64, 87.82),
    ]
    for study_id, expected_occ, expected_res, pop, span, expected_ann, expected_cum in specs:
        fp = payload["niches"][study_id]["full_period"]
        assert fp["total"]["count"] == expected_occ
        calc_ann = round((expected_res / span) / pop * 100_000.0, 2)
        calc_cum = round(expected_res / pop * 100_000.0, 2)
        assert abs(fp["annual_mean_rate_100k"] - calc_ann) <= 0.02
        assert abs(fp["annual_mean_rate_100k"] - expected_ann) <= 0.02
        assert abs(fp["rate_100k"] - calc_cum) <= 0.02
        assert abs(fp["rate_100k"] - expected_cum) <= 0.02


def test_p0_3_ui_declares_annual_headline_cumulative_warning_and_denominator() -> None:
    ui = Path("assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")

    assert "CUMULATIVE IN PERIOD" in ui
    assert "ACUMULADA NO PERÍODO" in ui
    assert "NOT AN ANNUAL RATE" in ui
    assert "NÃO É TAXA ANUAL" in ui
    assert "IBGE Censo 2022" in ui
    assert "annual_mean_rate_100k" in ui

    assert "CUMULATIVE IN PERIOD (11y):" in ws
    assert "CUMULATIVE IN PERIOD (6y):" in ws
    assert "ACUMULADA NO PERÍODO (11a):" in ws
    assert "ACUMULADA NO PERÍODO (6a):" in ws
    assert "(cum. period)" in ws
    assert "(acum. período)" in ws
