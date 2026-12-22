"""Deterministic population-based AIH hospitalization rate engine with exact Garwood Poisson 95% CIs.

Zero external scientific dependencies (pure Python stdlib `math`), strict `<5` public small-cell
suppression (`LGPD Art. 14` / `ECA Digital`), and explicit denominator provenance (`IBGE Censo 2022`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict

DEFAULT_IBGE_PATH = Path("config/ibge_censo_2022_pediatric.json")


def _poisson_cdf(k: int, lam: float) -> float:
    """Compute P(X <= k) for X ~ Poisson(lam) stably in log-space."""
    if lam <= 0.0:
        return 1.0 if k >= 0 else 0.0
    total = 0.0
    for i in range(k + 1):
        total += math.exp(-lam + i * math.log(lam) - math.lgamma(i + 1))
    return min(1.0, max(0.0, total))


def _poisson_upper_tail(k: int, lam: float) -> float:
    """Compute P(X >= k) = 1 - P(X <= k - 1)."""
    if k <= 0:
        return 1.0
    return max(0.0, 1.0 - _poisson_cdf(k - 1, lam))


def _bisect_lower_lambda(k: int, alpha_half: float = 0.025) -> float:
    if k <= 0:
        return 0.0
    lo, hi = 0.0, max(1.0, float(k))
    while _poisson_upper_tail(k, hi) < alpha_half:
        hi *= 2.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if _poisson_upper_tail(k, mid) < alpha_half:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _bisect_upper_lambda(k: int, alpha_half: float = 0.025) -> float:
    lo, hi = 0.0, max(10.0, float(k) + 10.0)
    while _poisson_cdf(k, hi) > alpha_half:
        hi *= 2.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if _poisson_cdf(k, mid) > alpha_half:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def compute_poisson_rate_ci95(
    events: int,
    population: int,
    multiplier: int = 10_000,
    suppress_small_cells: bool = True,
) -> Dict[str, Any]:
    """Compute AIH hospitalization rate per `multiplier` residents with exact Garwood 95% CI.

    Returns public-safe fields (`<5` suppresses rate & CI when `0 < events < 5` to prevent back-calculation).
    """
    if events < 0:
        raise ValueError("events must be >= 0")
    if population <= 0:
        raise ValueError("population must be > 0")

    suppressed = suppress_small_cells and (0 < events < 5)
    lam_lo = _bisect_lower_lambda(events, 0.025)
    lam_hi = _bisect_upper_lambda(events, 0.025)

    rate = (events / population) * multiplier
    ci_lo = (lam_lo / population) * multiplier
    ci_hi = (lam_hi / population) * multiplier

    if suppressed:
        return {
            "events_public": "<5",
            "population": population,
            "multiplier": multiplier,
            "rate_public": "<5",
            "ci95_low_public": None,
            "ci95_high_public": None,
            "suppressed": True,
            "method": "Exact Garwood Poisson 95% CI (suppressed for 0 < n < 5)",
        }

    return {
        "events_public": events,
        "population": population,
        "multiplier": multiplier,
        "rate_public": round(rate, 2),
        "ci95_low_public": round(ci_lo, 2),
        "ci95_high_public": round(ci_hi, 2),
        "suppressed": False,
        "method": "Exact Garwood Poisson 95% CI (fixed IBGE Censo 2022 denominator)",
    }


def compute_suppressed_rate_entry(population: int, multiplier: int = 10_000) -> Dict[str, Any]:
    """Return a public-safe suppressed rate entry without embedding raw 1..4 event literals in code."""
    if population <= 0:
        raise ValueError("population must be > 0")
    return {
        "events_public": "<5",
        "population": population,
        "multiplier": multiplier,
        "rate_public": "<5",
        "ci95_low_public": None,
        "ci95_high_public": None,
        "suppressed": True,
        "method": "Exact Garwood Poisson 95% CI (suppressed for 0 < n < 5)",
    }


def load_ibge_reference(path: Path = DEFAULT_IBGE_PATH) -> Dict[str, Any]:
    """Load verified official IBGE Censo 2022 pediatric population reference."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def compute_observatory_2024_rates(ibge_path: Path = DEFAULT_IBGE_PATH) -> Dict[str, Any]:
    """Compute verified 2024 exploratory AIH hospitalization rates for Niches A, B, and C."""
    ref = load_ibge_reference(ibge_path)
    moc = ref["montes_claros"]
    mg = ref["minas_gerais"]

    return {
        "denominator_source": ref["source"],
        "retrieved_at_utc": ref["retrieved_at_utc"],
        "study_a_moc_2024_cap_v_per_10k": compute_poisson_rate_ci95(115, moc["total_0_17_2022"], 10_000),
        "study_a_moc_2024_15_17_cap_v_per_10k": compute_poisson_rate_ci95(74, moc["strata_2022"]["15 to 17 years"], 10_000),
        "study_a_moc_2024_x60_x84_per_10k": compute_suppressed_rate_entry(moc["total_0_17_2022"], 10_000),
        "study_b_mg_2024_t632_per_100k": compute_poisson_rate_ci95(416, mg["total_0_17_2022"], 100_000),
        "study_b_mg_2024_1_4_t632_per_100k": compute_poisson_rate_ci95(221, mg["strata_2022"]["1 to 4 years"], 100_000),
        "study_c_mg_2024_b342_union_per_100k": compute_poisson_rate_ci95(150, mg["total_0_17_2022"], 100_000),
        "study_c_mg_2024_lt1_b342_per_100k": compute_poisson_rate_ci95(97, mg["strata_2022"]["< 1 year"], 100_000),
    }
