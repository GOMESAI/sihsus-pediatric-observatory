"""Parte 5 tests: isolated scientific-increment prototypes (zero mutation of A/B/C), RACA_COR fix & blockers."""

from pathlib import Path
import re

from src.scientific_increments import (
    build_exploratory_annual_pediatric_denominators,
    chi_square_uniform_seasonality,
    direct_age_standardize,
    mann_kendall_theil_sen,
)


def test_part5_scientific_increment_prototypes_and_raca_cor_suppression() -> None:
    # 1. Intercensal denominator prototype preserves exact 2022 census & flags 2023 missing
    den = build_exploratory_annual_pediatric_denominators(territory="montes_claros")
    assert den["denominators_by_year"]["2022"]["denominator_0_17"] == 97905
    assert den["denominators_by_year"]["2022"]["source_type"] == "CENSO_2022_EXACT"
    assert den["denominators_by_year"]["2023"]["denominator_0_17"] is None
    assert den["denominators_by_year"]["2024"]["source_type"] == "SCALED_T6579_ESTIMATE_EXPLORATORY"

    # 2. Direct age standardization equals crude rate when weights match target population
    std = direct_age_standardize(
        {"<1": 10, "1-17": 90},
        {"<1": 1000, "1-17": 9000},
        {"<1": 1000, "1-17": 9000},
        multiplier=10_000,
    )
    assert std["crude_rate"] == std["age_standardized_rate"] == 100.0
    assert std["ci95_low_wald"] < std["age_standardized_rate"] < std["ci95_high_wald"]

    # 3. Real 2015-2025 Cap. V trend (Mann-Kendall + Theil-Sen) & Q1-Q4 seasonality
    capv_series = [42, 25, 14, 44, 42, 44, 75, 95, 94, 115, 125]
    mk = mann_kendall_theil_sen(capv_series)
    assert mk["n"] == 11
    assert mk["mann_kendall_s"] == 43
    assert mk["z_stat"] == 3.29
    assert mk["p_two_sided"] == 0.001003
    assert mk["theil_sen_slope_per_step"] == 11.111
    assert mk["direction_descriptive"] == "increasing"
    assert "does NOT establish causality" in mk["interpretation_guardrail"]

    q_seas = chi_square_uniform_seasonality([135, 177, 181, 222])
    assert q_seas["total"] == 715
    assert q_seas["df"] == 3
    assert q_seas["chi2_stat"] == 21.218
    assert q_seas["p_value_exact"] == 0.000095

    # 4. RACA_COR complementary suppression applied in SCIENTIFIC_REVALIDATION_P1.md
    sci = Path("docs/SCIENTIFIC_REVALIDATION_P1.md").read_text(encoding="utf-8")
    assert "`02 Preta = supr.`" in sci
    assert not re.search(r"`02 Preta\s*=\s*\d+`", sci)

    # 5. Blueprint doc lists all 5 Parte 5 increments & B/C 132-month local disk readiness honestly
    bp = Path("docs/PART5_SCIENTIFIC_INCREMENTS_AND_BLOCKERS.md").read_text(encoding="utf-8")
    for token in ("1.070,0 MB", "bronze-ingest --scope historical --uf MG", "TABNET", "SINAN", "SIVEP-Gripe", "ICSAP / CSAP", "221/2008"):
        assert token in bp, f"Missing Parte 5 blueprint token: {token}"
