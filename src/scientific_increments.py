"""Isolated Parte 5 scientific-increment prototypes (zero mutation of validated Studies A/B/C).

Pure Python stdlib (`math`, `statistics`, `json`) — zero extra dependencies.
All outputs carry explicit methodological break and non-causal interpretation labels.
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence

DEFAULT_IBGE_PATH = Path("config/ibge_censo_2022_pediatric.json")


def build_exploratory_annual_pediatric_denominators(
    ibge_ref: Mapping[str, Any] | None = None,
    territory: str = "montes_claros",
) -> Dict[str, Any]:
    """Scale IBGE Tabela 6579 all-age annual estimates by the Censo 2022 0–17y share.

    IMPORTANT METHODOLOGICAL BREAK: 2022 uses the exact Censo Demográfico count;
    non-census years are exploratory proportional approximations (not official age-specific
    intercensal projections). Missing years (e.g., 2023 in Tabela 6579) are reported as None.
    """
    ref = dict(ibge_ref) if ibge_ref is not None else json.loads(DEFAULT_IBGE_PATH.read_text(encoding="utf-8"))
    loc = ref[territory]
    share_2022 = loc["total_0_17_2022"] / loc["total_all_ages_2022"]
    estimates = loc.get("estimates_all_ages", {})
    by_year: Dict[str, Dict[str, Any]] = {}
    for year in range(2015, 2026):
        ys = str(year)
        if year == 2022:
            by_year[ys] = {
                "denominator_0_17": int(loc["total_0_17_2022"]),
                "source_type": "CENSO_2022_EXACT",
                "break_note": None,
            }
        elif ys in estimates:
            by_year[ys] = {
                "denominator_0_17": int(round(estimates[ys] * share_2022)),
                "source_type": "SCALED_T6579_ESTIMATE_EXPLORATORY",
                "break_note": "Assumes constant 2022 0–17y share; not an official age-specific intercensal projection.",
            }
        else:
            by_year[ys] = {
                "denominator_0_17": None,
                "source_type": "MISSING_IN_T6579",
                "break_note": "No Tabela 6579 estimate available for this year.",
            }
    return {
        "territory": territory,
        "censo_2022_share_0_17": round(share_2022, 6),
        "methodological_status": "PROTOTYPE_EXPLORATORY_NON_OFFICIAL",
        "denominators_by_year": by_year,
    }


def direct_age_standardize(
    events_by_stratum: Mapping[str, int],
    pop_by_stratum: Mapping[str, int],
    std_pop_by_stratum: Mapping[str, int],
    multiplier: int = 10_000,
) -> Dict[str, Any]:
    """Direct age-standardized AIH rate using a reference standard population (e.g., MG Censo 2022).

    Returns crude rate alongside standardized rate and normal-approx variance 95% CI.
    Strictly masks interpretation as hospital AIH billing rate (never unique-patient incidence).
    """
    strata = list(std_pop_by_stratum.keys())
    std_total = sum(std_pop_by_stratum[s] for s in strata)
    pop_total = sum(pop_by_stratum[s] for s in strata)
    ev_total = sum(events_by_stratum.get(s, 0) for s in strata)
    if std_total <= 0 or pop_total <= 0:
        raise ValueError("Standard and target populations must be positive")

    dsr = 0.0
    var_dsr = 0.0
    for s in strata:
        n_s = pop_by_stratum[s]
        if n_s <= 0:
            raise ValueError(f"Non-positive population in stratum {s!r}")
        w_s = std_pop_by_stratum[s] / std_total
        d_s = events_by_stratum.get(s, 0)
        dsr += w_s * (d_s / n_s) * multiplier
        var_dsr += (w_s ** 2) * (d_s / (n_s ** 2)) * (multiplier ** 2)

    se = math.sqrt(var_dsr)
    crude = (ev_total / pop_total) * multiplier
    return {
        "events_total": ev_total,
        "target_pop_total": pop_total,
        "std_pop_total": std_total,
        "multiplier": multiplier,
        "crude_rate": round(crude, 2),
        "age_standardized_rate": round(dsr, 2),
        "ci95_low_wald": round(max(0.0, dsr - 1.959964 * se), 2),
        "ci95_high_wald": round(dsr + 1.959964 * se, 2),
        "note": "Prototype direct standardization; assumes Poisson variance per stratum and fixed Censo 2022 weights. Small strata (<5) must remain suppressed in public views.",
    }


def mann_kendall_theil_sen(values: Sequence[float]) -> Dict[str, Any]:
    """Exact Mann-Kendall S/Z/two-sided p-value (normal approx) + Theil-Sen median slope.

    Descriptive trend detector only — NEVER establishes causality.
    """
    n = len(values)
    if n < 4:
        raise ValueError("At least 4 observations required for Mann-Kendall test")

    s = 0
    slopes: List[float] = []
    for i in range(n - 1):
        for j in range(i + 1, n):
            diff = values[j] - values[i]
            if diff > 0:
                s += 1
            elif diff < 0:
                s -= 1
            slopes.append(diff / (j - i))

    # Tie correction for Var(S)
    counts: Dict[float, int] = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    tie_term = sum(t * (t - 1) * (2 * t + 5) for t in counts.values() if t > 1)
    var_s = (n * (n - 1) * (2 * n + 5) - tie_term) / 18.0
    if var_s <= 0:
        z = 0.0
    elif s > 0:
        z = (s - 1.0) / math.sqrt(var_s)
    elif s < 0:
        z = (s + 1.0) / math.sqrt(var_s)
    else:
        z = 0.0
    p_two_sided = math.erfc(abs(z) / math.sqrt(2.0))
    ts_slope = statistics.median(slopes)

    return {
        "n": n,
        "mann_kendall_s": s,
        "z_stat": round(z, 3),
        "p_two_sided": round(p_two_sided, 6),
        "theil_sen_slope_per_step": round(ts_slope, 3),
        "direction_descriptive": "increasing" if (z > 1.96) else ("decreasing" if (z < -1.96) else "no_monotonic_signal"),
        "interpretation_guardrail": "Descriptive monotonic association on billed AIH counts only; does NOT establish causality (reflects demand, beds, coding, and post-pandemic factors).",
    }


def chi_square_uniform_seasonality(counts: Sequence[int]) -> Dict[str, Any]:
    """Goodness-of-fit chi-square statistic against uniform distribution across periods (e.g., Q1–Q4)."""
    k = len(counts)
    total = sum(counts)
    if k < 2 or total <= 0:
        raise ValueError("Need >=2 buckets and positive total count")
    expected = total / k
    chi2 = sum(((c - expected) ** 2) / expected for c in counts)
    df = k - 1
    # Upper-tail p-value using regularized gamma via series/erfc for df=3 exact closed-form check
    if df == 3:
        # For df=3: P(Chi2 >= x) = erfc(sqrt(x/2)) + sqrt(2x/pi) * exp(-x/2)
        p_val = math.erfc(math.sqrt(chi2 / 2.0)) + math.sqrt(2.0 * chi2 / math.pi) * math.exp(-chi2 / 2.0)
    else:
        p_val = None
    return {
        "buckets": k,
        "total": total,
        "expected_per_bucket": round(expected, 2),
        "chi2_stat": round(chi2, 3),
        "df": df,
        "p_value_exact": round(min(1.0, max(0.0, p_val)), 6) if p_val is not None else None,
        "interpretation_guardrail": "Descriptive departure from uniform quarterly/monthly billing volume only; non-causal.",
    }
