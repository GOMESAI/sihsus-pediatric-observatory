"""P1 tests: official IBGE Censo 2022 denominators, exact Poisson 95% CI, RACA_COR Bronze, and executive/public pages."""

import json
from pathlib import Path

from core.bronze import BRONZE_SERIES_COLUMNS
from src.population_rates import compute_observatory_2024_rates, compute_poisson_rate_ci95, load_ibge_reference


def test_ibge_censo_2022_sums_are_exact() -> None:
    ref = load_ibge_reference()
    for loc_key in ("montes_claros", "minas_gerais"):
        loc = ref[loc_key]
        assert sum(loc["strata_2022"].values()) == loc["total_0_17_2022"]
        assert sum(loc["single_years_15_17_2022"].values()) == loc["strata_2022"]["15 to 17 years"]
    assert ref["montes_claros"]["total_0_17_2022"] == 97905
    assert ref["minas_gerais"]["total_0_17_2022"] == 4517400


def test_poisson_rate_engine_and_small_cell_suppression() -> None:
    res = compute_poisson_rate_ci95(115, 97905, 10_000)
    assert res["suppressed"] is False
    assert 11.7 <= res["rate_public"] <= 11.8
    assert res["ci95_low_public"] < res["rate_public"] < res["ci95_high_public"]

    sup = compute_poisson_rate_ci95(2, 100_000, 10_000)
    assert sup["suppressed"] is True
    assert sup["rate_public"] == "<5"
    assert sup["ci95_low_public"] is None

    rates = compute_observatory_2024_rates()
    assert rates["study_a_moc_2024_x60_x84_per_10k"]["suppressed"] is True
    assert rates["study_b_mg_2024_t632_per_100k"]["rate_public"] == 9.21
    assert rates["study_c_mg_2024_b342_union_per_100k"]["rate_public"] == 3.32


def test_raca_cor_in_bronze_and_p1_routes_present() -> None:
    assert "RACA_COR" in BRONZE_SERIES_COLUMNS
    nav_js = Path("assets/js/navigation-schema.js").read_text(encoding="utf-8")
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")

    for rid in ("overview/government-brief", "overview/public-plain"):
        assert rid in nav_js
        assert rid in shell_js

    assert "188 · CVV" in shell_js
    assert "192 · SAMU" in shell_js
    assert "Para Famílias e Público (Linguagem Simples)" not in nav_js
    assert "For Families & Public (Plain Language)" not in nav_js
    assert "O que estes números NÃO significam" not in shell_js
    assert "What these numbers do NOT mean" not in shell_js
    assert "pub-hero" in shell_js and "pub-help-grid" in shell_js
    css = Path("assets/css/workspace.css").read_text(encoding="utf-8")
    assert ".pub-card.is-cyan" in css and ".pub-help-tile" in css
    assert 'id="govPrintBtn"' in shell_js
    assert "govPrintEl.addEventListener('click', () => window.print())" in shell_js
    assert Path("docs/SCIENTIFIC_REVALIDATION_P1.md").exists()
