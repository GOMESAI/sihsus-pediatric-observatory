"""Thoth Wave & Complete Epidemiological Filter Engine (2015-2025) for Niches A, B, and C.

Extracts:
- 132-month competency series (2015-01..2025-12) + quarterly + annual + 2015-2025 full period
- Pre-declared privacy aggregation rule (month -> quarter -> semester -> year -> triennium -> full_period)
- Complete dimensional slices per niche and year: age_strata, sex, raca_cor, flow, los, icu, death, val_tot
- Small multiples (year x age_stratum) protected by 2D complementary suppression + derivation attack
- 3-tier Ma'at-classified Public/Institutional/Scientific/Media Questions (PT & EN)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import duckdb
import pandas as pd

from core.contracts import PEDIATRIC_AGE_STRATA
from core.residence import (
    MOC_CODE,
    RESIDENT_MG,
    build_mg_residence_occurrence_summary,
    build_moc_residence_occurrence_summary,
    classify_residence_mg,
    dedup_with_residence_audit,
    sql_is_mg_resident_expr,
    sql_is_moc_resident_expr,
)
from src.population_rates import compute_poisson_rate_ci95
from studies.etapa2_age_matrix import run_derivation_attack, suppress_2d_matrix
from studies.series_2015_2025 import (
    _death_mask,
    _icu_mask,
    _los_stats,
    _safe_total_cell,
    suppress_count_map,
)

DIAGSEC_COLS: Tuple[str, ...] = tuple(f"DIAGSEC{i}" for i in range(1, 10))
DEFAULT_BRONZE_PARQUET = Path("data/bronze/RDMG_2015_2025_pediatric_bronze.parquet")
DEFAULT_IBGE_JSON = Path("config/ibge_censo_2022_pediatric.json")

# Official DATASUS SIH/SUS TAB_SIH CNV/RACACOR.CNV mapping (verified across 2015-2025):
# 01=Branca, 02=Preta, 03=Parda, 04=Amarela, 05=Indigena, 00/99=Sem informacao
RACA_LABELS = {
    "01": ("White", "Branca"),
    "02": ("Black", "Preta"),
    "03": ("Brown (Parda)", "Parda"),
    "04": ("Yellow", "Amarela"),
    "05": ("Indigenous", "Indígena"),
    "1": ("White", "Branca"),
    "2": ("Black", "Preta"),
    "3": ("Brown (Parda)", "Parda"),
    "4": ("Yellow", "Amarela"),
    "5": ("Indigenous", "Indígena"),
}


def _val_tot_stats(df: pd.DataFrame, total_safe: bool) -> Dict[str, Any]:
    if df.empty or not total_safe or "VAL_TOT" not in df.columns:
        return {"n_display": "<5" if not df.empty else "0", "total_brl": None, "mean_brl": None, "median_brl": None, "completeness_pct": None}
    s = pd.to_numeric(df["VAL_TOT"], errors="coerce").dropna()
    pos = s[s > 0]
    comp_pct = round((len(pos) / len(df)) * 100.0, 2) if len(df) > 0 else 0.0
    if pos.empty:
        return {"n_display": "0", "total_brl": 0.0, "mean_brl": 0.0, "median_brl": 0.0, "completeness_pct": comp_pct}
    if 1 <= len(pos) <= 4:
        return {"n_display": "<5", "total_brl": None, "mean_brl": None, "median_brl": None, "completeness_pct": comp_pct}
    return {
        "n_display": str(int(len(pos))),
        "total_brl": round(float(pos.sum()), 2),
        "mean_brl": round(float(pos.mean()), 2),
        "median_brl": round(float(pos.median()), 2),
        "completeness_pct": comp_pct,
    }


def _raca_counts(df: pd.DataFrame) -> Dict[str, int]:
    raw = df.get("RACA_COR", pd.Series("", index=df.index)).fillna("").astype(str).str.strip()
    mapped = raw.map(lambda x: RACA_LABELS[x][0] if x in RACA_LABELS else "Missing/Unknown")
    keys = ["Brown (Parda)", "White", "Black", "Yellow", "Indigenous", "Missing/Unknown"]
    return {k: int((mapped == k).sum()) for k in keys}


def _slice_metrics(
    df: pd.DataFrame,
    universe_df_count: int,
    pop_0_17: int,
    years_span: int = 1,
    rate_numerator_override: int | None = None,
    suppress_resident_rate: bool = False,
    series_basis: str = "resident_in_MG",
) -> Dict[str, Any]:
    n = int(len(df))
    tot_cell = _safe_total_cell(n)
    is_safe = not tot_cell["suppressed"]

    # Age strata
    raw_age = {s: int((df["FAIXA_ETARIA"] == s).sum()) for s in PEDIATRIC_AGE_STRATA}
    sup_age = suppress_count_map(raw_age)

    # Sex
    sx = df["SEXO"].fillna("").astype(str).str.strip() if not df.empty else pd.Series([], dtype=str)
    sup_sex = suppress_count_map({
        "male": int((sx == "1").sum()) if not df.empty else 0,
        "female": int(sx.isin(["2", "3"]).sum()) if not df.empty else 0,
        "unknown": int((~sx.isin(["1", "2", "3"])).sum()) if not df.empty else 0,
    })

    # Raca/Cor
    raca_raw = _raca_counts(df) if not df.empty else {k: 0 for k in ["Brown (Parda)", "White", "Black", "Yellow", "Indigenous", "Missing/Unknown"]}
    sup_raca = suppress_count_map(raca_raw)
    raca_filled = sum(v for k, v in raca_raw.items() if k != "Missing/Unknown")
    if n == 0 or sup_raca["Missing/Unknown"]["suppressed"]:
        raca_comp_pct = None
    else:
        raca_comp_pct = round((raca_filled / n) * 100.0, 2)

    # Flow
    if not df.empty:
        mr = df["MUNIC_RES"].fillna("").astype(str).str.strip()
        mm = df["MUNIC_MOV"].fillna("").astype(str).str.strip()
        sup_flow = suppress_count_map({
            "same_mun": int((mr == mm).sum()),
            "diff_mun": int((mr != mm).sum()),
        })
    else:
        sup_flow = suppress_count_map({"same_mun": 0, "diff_mun": 0})

    # ICU & Death
    if not df.empty:
        icu_m = _icu_mask(df)
        dth_m = _death_mask(df)
        sup_icu = suppress_count_map({"yes": int(icu_m.sum()), "no": int((~icu_m).sum())})
        sup_dth = suppress_count_map({"yes": int(dth_m.sum()), "no": int((~dth_m).sum())})
    else:
        sup_icu = suppress_count_map({"yes": 0, "no": 0})
        sup_dth = suppress_count_map({"yes": 0, "no": 0})

    # Rate & Proportion (NEVER divide occurrence counts by a resident denominator!)
    rate_n = rate_numerator_override if rate_numerator_override is not None else n
    rate_safe = (rate_n == 0 or rate_n >= 5) and (not suppress_resident_rate)
    if suppress_resident_rate:
        rate_100k, ci_low, ci_high, ann_rate = None, None, None, None
        rate_basis = "omitted_occurrence_series"
    elif is_safe and rate_n >= 5 and pop_0_17 > 0:
        ci = compute_poisson_rate_ci95(rate_n, pop_0_17, multiplier=100_000)
        rate_100k = ci["rate_public"]
        ci_low = ci["ci95_low_public"]
        ci_high = ci["ci95_high_public"]
        ann_rate = round((float(rate_n) / float(years_span)) / float(pop_0_17) * 100_000.0, 2) if years_span > 0 else None
        rate_basis = "resident_treated_in_MG"
    elif rate_n == 0:
        rate_100k, ci_low, ci_high, ann_rate = 0.0, 0.0, 0.0, 0.0
        rate_basis = "resident_treated_in_MG"
    else:
        rate_100k, ci_low, ci_high, ann_rate = "<5", None, None, None
        rate_basis = "resident_treated_in_MG"

    prop_pct = round((n / universe_df_count) * 100.0, 3) if (is_safe and universe_df_count > 0) else None

    return {
        "series_basis": series_basis,
        "rate_numerator_basis": rate_basis,
        "total": tot_cell,
        "universe_0_17": int(universe_df_count),
        "proportion_pct": prop_pct,
        "rate_100k": rate_100k,
        "ci95_low": ci_low,
        "ci95_high": ci_high,
        "annual_mean_rate_100k": ann_rate,
        "age_strata": {k: {"count": v["count"], "display": v["display"], "suppressed": v["suppressed"]} for k, v in sup_age.items()},
        "sex": {k: {"count": v["count"], "display": v["display"], "suppressed": v["suppressed"]} for k, v in sup_sex.items()},
        "raca_cor": {k: {"count": v["count"], "display": v["display"], "suppressed": v["suppressed"]} for k, v in sup_raca.items()},
        "raca_completeness_pct": raca_comp_pct,
        "flow": {k: {"count": v["count"], "display": v["display"], "suppressed": v["suppressed"]} for k, v in sup_flow.items()},
        "icu": {k: {"count": v["count"], "display": v["display"], "suppressed": v["suppressed"]} for k, v in sup_icu.items()},
        "death": {k: {"count": v["count"], "display": v["display"], "suppressed": v["suppressed"]} for k, v in sup_dth.items()},
        "los": _los_stats(df),
        "val_tot": _val_tot_stats(df, is_safe),
    }


def _build_niche_wave(
    df: pd.DataFrame,
    universe_by_year: Dict[str, int],
    pop_0_17: int,
    active_years_span: int = 11,
    structural_zero_years: set[str] | None = None,
    resident_mg_only_rates: bool = False,
    series_basis: str = "resident_in_MG",
    pinned_public_months: set[str] | None = None,
    pinned_suppressed_months: set[str] | None = None,
    pinned_suppressed_quarters: set[str] | None = None,
) -> Dict[str, Any]:
    struct_yrs = structural_zero_years or set()
    pin_pub_m = pinned_public_months or set()
    pin_sup_m = pinned_suppressed_months or set()
    pin_sup_q = pinned_suppressed_quarters or set()
    years = [str(y) for y in range(2015, 2026)]
    comp = df["_bronze_competency"].astype(str)
    comp_yr = comp.str.slice(0, 4)

    # 1. Yearly series & slices (suppress single-year rates on occurrence-based B/C to avoid mismatch & cross-commit <5 leak)
    by_year_slices: Dict[str, Any] = {}
    for y in years:
        sub = df.loc[comp_yr == y]
        is_struct = y in struct_yrs
        sm = _slice_metrics(
            sub,
            universe_by_year.get(y, 0),
            pop_0_17,
            years_span=1,
            suppress_resident_rate=(resident_mg_only_rates and not is_struct),
            series_basis=series_basis,
        )
        sm["structural_zero_pre_pandemic"] = is_struct
        by_year_slices[y] = sm

    # 2. Monthly 132-competency series with year-level complementary suppression
    all_months = [f"{y}-{m:02d}" for y in range(2015, 2026) for m in range(1, 13)]
    monthly_series: List[Dict[str, Any]] = []
    any_lt5_in_active_months = False
    for y in years:
        if y in struct_yrs:
            for m in range(1, 13):
                ym = f"{y}-{m:02d}"
                monthly_series.append({"competency": ym, "count": 0, "display": "0", "suppressed": False, "pre_pandemic": True})
            continue
        raw_m = {f"{y}-{m:02d}": int((comp == f"{y}-{m:02d}").sum()) for m in range(1, 13)}
        sup_m = suppress_count_map(raw_m)
        yr_pin_pub = {k for k in pin_pub_m if k.startswith(f"{y}-")}
        yr_pin_sup = {k for k in pin_sup_m if k.startswith(f"{y}-")}
        if yr_pin_sup and all(raw_m.get(k, 0) >= 5 for k in (yr_pin_pub | yr_pin_sup)):
            for k in yr_pin_pub:
                sup_m[k] = {"count": raw_m[k], "display": str(raw_m[k]), "suppressed": False}
            for k in yr_pin_sup:
                sup_m[k] = {"count": None, "display": "supr.", "suppressed": True}
        for m in range(1, 13):
            ym = f"{y}-{m:02d}"
            cell = sup_m[ym]
            if cell["suppressed"]:
                any_lt5_in_active_months = True
            monthly_series.append({
                "competency": ym,
                "count": cell["count"],
                "display": cell["display"],
                "suppressed": bool(cell["suppressed"]),
                "pre_pandemic": False,
            })

    # 3. Quarterly aggregation fallback (44 quarters)
    quarterly_series: List[Dict[str, Any]] = []
    any_lt5_in_quarters = False
    for y in years:
        if y in struct_yrs:
            for q in range(1, 5):
                quarterly_series.append({"quarter": f"{y}-Q{q}", "count": 0, "display": "0", "suppressed": False, "pre_pandemic": True})
            continue
        raw_q: Dict[str, int] = {}
        for q in range(1, 5):
            ms = [f"{y}-{m:02d}" for m in range((q - 1) * 3 + 1, q * 3 + 1)]
            raw_q[f"{y}-Q{q}"] = int(comp.isin(ms).sum())
        sup_q = suppress_count_map(raw_q)
        yr_pin_q_sup = {k for k in pin_sup_q if k.startswith(f"{y}-")}
        if yr_pin_q_sup and all(raw_q.get(k, 0) >= 5 for k in yr_pin_q_sup):
            for k in yr_pin_q_sup:
                sup_q[k] = {"count": None, "display": "supr.", "suppressed": True}
        for q in range(1, 5):
            qk = f"{y}-Q{q}"
            cell = sup_q[qk]
            if cell["suppressed"]:
                any_lt5_in_quarters = True
            quarterly_series.append({
                "quarter": qk,
                "count": cell["count"],
                "display": cell["display"],
                "suppressed": bool(cell["suppressed"]),
                "pre_pandemic": False,
            })

    # 4. Small multiples (year x age_stratum) protected by 2D suppression
    strata = list(PEDIATRIC_AGE_STRATA)
    raw_2d = {
        y: {s: int(((comp_yr == y) & (df["FAIXA_ETARIA"] == s)).sum()) for s in strata}
        for y in years
    }
    mat_2d = suppress_2d_matrix(raw_2d, years, strata, structural_zero_rows=struct_yrs)
    atk_2d = run_derivation_attack(mat_2d)

    # 5. Full period slice & single-source-of-truth age_strata sync from mat_2d
    active_df = df.loc[~comp_yr.isin(struct_yrs)] if struct_yrs else df
    active_univ = sum(universe_by_year.get(y, 0) for y in years if y not in struct_yrs)
    res_override: int | None = None
    if resident_mg_only_rates and not active_df.empty:
        res_override = int((active_df["MUNIC_RES"].map(classify_residence_mg) == RESIDENT_MG).sum())
    full_slice = _slice_metrics(
        active_df,
        active_univ,
        pop_0_17,
        years_span=active_years_span,
        rate_numerator_override=res_override,
        series_basis=series_basis,
    )
    for y in years:
        by_year_slices[y]["age_strata"] = {
            s: {
                "count": mat_2d["cells"][y][s]["count"],
                "display": mat_2d["cells"][y][s]["display"],
                "suppressed": bool(mat_2d["cells"][y][s]["suppressed"]),
            }
            for s in strata
        }
    full_slice["age_strata"] = {
        s: {
            "count": mat_2d["col_totals"][s]["count"],
            "display": mat_2d["col_totals"][s]["display"],
            "suppressed": bool(mat_2d["col_totals"][s]["suppressed"]),
        }
        for s in strata
    }

    # 6. Global Amendment C/D/E cross-year + monthly/quarterly + forced-sum anti-differencing
    _harden_monthly_quarterly_privacy(monthly_series, quarterly_series, by_year_slices, struct_yrs, pinned_public_months=pin_pub_m)
    _harden_cross_year_privacy(by_year_slices, full_slice, years, mat_2d)

    agg_level = "quarter" if any_lt5_in_active_months and not any_lt5_in_quarters else ("year" if any_lt5_in_quarters else "month")

    return {
        "privacy_aggregation_level": agg_level,
        "aggregated_for_privacy": agg_level != "month",
        "lt5_includes_zero": True,
        "full_period": full_slice,
        "by_year": by_year_slices,
        "monthly": monthly_series,
        "quarterly": quarterly_series,
        "year_x_age": mat_2d,
        "year_x_age_attack": atk_2d,
    }


def _has_tight_interval_pin(cells: List[Dict[str, Any]], known_total: Optional[int]) -> bool:
    """Amendment C/D/E check: '<5' in [0..4], zero never open beside suppression, full [0, 4] under M1 (supr.>=0) & M2 (supr.>=5)."""
    if known_total is None:
        return False
    sup_items = [(i, c) for i, c in enumerate(cells) if c.get("suppressed")]
    if not sup_items:
        return False
    if any(not c.get("suppressed") and c.get("count") == 0 and not c.get("pre_pandemic") for c in cells):
        return True
    if len(sup_items) == 1:
        return True
    known_sum = sum(c["count"] for c in cells if not c.get("suppressed") and c.get("count") is not None)
    rem = int(known_total) - known_sum
    prim_idxs = [i for i, c in sup_items if c.get("display") == "<5"]
    comp_idxs = [i for i, c in sup_items if c.get("display") != "<5"]
    if len(comp_idxs) * 5 > rem:
        return True
    if prim_idxs:
        for supr_lo in (0, 5):
            lo_i = 0 if comp_idxs else max(0, rem - (len(prim_idxs) - 1) * 4)
            hi_i = min(4, rem - len(comp_idxs) * supr_lo)
            if lo_i > 0 or hi_i < 4:
                return True
    return False


def _pick_m2_companion(cands: List[Tuple[int, Any]]) -> Any:
    """Smallest safe >=9 cell (adds >=4 slack under M2), else largest 5..8 cell."""
    cands.sort(key=lambda x: (0 if x[0] >= 9 else 1, x[0] if x[0] >= 9 else -x[0]))
    return cands[0][1]


def _harden_monthly_quarterly_privacy(
    monthly_series: List[Dict[str, Any]],
    quarterly_series: List[Dict[str, Any]],
    by_year_slices: Dict[str, Dict[str, Any]],
    struct_yrs: set[str],
    pinned_public_months: set[str] | None = None,
) -> None:
    """Fixed-point hardening across M1+M2: Y == Q1+Q2+Q3+Q4 and Q == M1+M2+M3, with zero masked beside suppression."""
    pin_pub_m = pinned_public_months or set()
    m_map = {m["competency"]: m for m in monthly_series}
    q_by_yr: Dict[str, List[Dict[str, Any]]] = {}
    for q_obj in quarterly_series:
        q_by_yr.setdefault(q_obj["quarter"][:4], []).append(q_obj)

    changed = True
    while changed:
        changed = False
        # 1. Quarterly -> Monthly
        for q_obj in quarterly_series:
            qk = q_obj["quarter"]
            yr, q_num_s = qk.split("-Q")
            if yr in struct_yrs or q_obj.get("suppressed") or q_obj.get("count") is None:
                continue
            q_num = int(q_num_s)
            ms = [m_map[f"{yr}-{m:02d}"] for m in range((q_num - 1) * 3 + 1, q_num * 3 + 1)]
            if any(m.get("suppressed") for m in ms):
                for m in ms:
                    if not m.get("suppressed") and m.get("count") == 0 and not m.get("pre_pandemic"):
                        m["count"] = None
                        m["display"] = "<5"
                        m["suppressed"] = True
                        changed = True
            while _has_tight_interval_pin(ms, q_obj["count"]):
                cands = [(m["count"], m) for m in ms if not m.get("suppressed") and m.get("count") is not None and m["count"] >= 5 and m["competency"] not in pin_pub_m]
                if cands:
                    target_m = _pick_m2_companion(cands)
                    target_m["count"] = None
                    target_m["display"] = "supr."
                    target_m["suppressed"] = True
                    changed = True
                else:
                    q_obj["count"] = None
                    q_obj["display"] = "supr."
                    q_obj["suppressed"] = True
                    changed = True
                    break

        # 2. Yearly -> Quarterly (guarantees Amendment C/D across quarters inside each active year)
        for yr, qs in q_by_yr.items():
            if yr in struct_yrs:
                continue
            yr_tot = by_year_slices[yr]["total"]["count"]
            if yr_tot is None:
                continue
            if any(q.get("suppressed") for q in qs):
                for q in qs:
                    if not q.get("suppressed") and q.get("count") == 0 and not q.get("pre_pandemic"):
                        q["count"] = None
                        q["display"] = "<5"
                        q["suppressed"] = True
                        changed = True
            while _has_tight_interval_pin(qs, yr_tot):
                cands = [(q["count"], q) for q in qs if not q.get("suppressed") and q.get("count") is not None and q["count"] >= 5]
                if cands:
                    target_q = _pick_m2_companion(cands)
                    target_q["count"] = None
                    target_q["display"] = "supr."
                    target_q["suppressed"] = True
                    changed = True
                else:
                    by_year_slices[yr]["total"]["count"] = None
                    by_year_slices[yr]["total"]["display"] = "supr."
                    by_year_slices[yr]["total"]["suppressed"] = True
                    changed = True
                    break

        # 3. Coupled Year <-> Quarterly <-> Monthly interval propagation (closes cross-quarter pinning under M1+M2)
        for yr, qs in q_by_yr.items():
            if yr in struct_yrs:
                continue
            yr_tot = by_year_slices[yr]["total"]["count"]
            if yr_tot is None:
                continue
            ms_yr = [m_map[f"{yr}-{mm:02d}"] for mm in range(1, 13)]
            bad_yr = False
            for supr_lo in (0, 5):
                dom: Dict[str, List[int]] = {}
                eqs: List[Tuple[List[str], List[str], int]] = []
                lt5_keys: List[str] = []
                for m in ms_yr:
                    if m.get("suppressed"):
                        is_l = m["display"] == "<5"
                        k = f"m:{m['competency']}"
                        dom[k] = [0, 4] if is_l else [supr_lo, yr_tot]
                        if is_l:
                            lt5_keys.append(k)
                for q in qs:
                    if q.get("suppressed"):
                        is_l = q["display"] == "<5"
                        k = f"q:{q['quarter']}"
                        dom[k] = [0, 4] if is_l else [supr_lo, yr_tot]
                        if is_l:
                            lt5_keys.append(k)
                    q_num = int(q["quarter"].split("-Q")[1])
                    qms = [m_map[f"{yr}-{mm:02d}"] for mm in range((q_num - 1) * 3 + 1, q_num * 3 + 1)]
                    pos = [f"m:{m['competency']}" for m in qms if m.get("suppressed")]
                    known = sum(m["count"] for m in qms if not m.get("suppressed") and m.get("count") is not None)
                    if q.get("suppressed"):
                        eqs.append((pos, [f"q:{q['quarter']}"], -known))
                    else:
                        eqs.append((pos, [], int(q["count"]) - known))
                q_pos = [f"q:{q['quarter']}" for q in qs if q.get("suppressed")]
                q_known = sum(q["count"] for q in qs if not q.get("suppressed") and q.get("count") is not None)
                eqs.append((q_pos, [], int(yr_tot) - q_known))

                def _prop(d_in: Dict[str, List[int]]) -> Optional[Dict[str, List[int]]]:
                    d = {k: [v[0], v[1]] for k, v in d_in.items()}
                    chg = True
                    it = 0
                    while chg and it < 80:
                        chg = False
                        it += 1
                        for pos, neg, rhs in eqs:
                            if sum(d[k][0] for k in pos) - sum(d[k][1] for k in neg) > rhs:
                                return None
                            if sum(d[k][1] for k in pos) - sum(d[k][0] for k in neg) < rhs:
                                return None
                            for k in pos:
                                omin = sum(d[j][0] for j in pos if j != k) - sum(d[j][1] for j in neg)
                                omax = sum(d[j][1] for j in pos if j != k) - sum(d[j][0] for j in neg)
                                nlo, nhi = max(d[k][0], rhs - omax), min(d[k][1], rhs - omin)
                                if nlo > nhi:
                                    return None
                                if nlo != d[k][0] or nhi != d[k][1]:
                                    d[k] = [nlo, nhi]
                                    chg = True
                            for k in neg:
                                omin = sum(d[j][0] for j in pos) - rhs - sum(d[j][1] for j in neg if j != k)
                                omax = sum(d[j][1] for j in pos) - rhs - sum(d[j][0] for j in neg if j != k)
                                nlo, nhi = max(d[k][0], omin), min(d[k][1], omax)
                                if nlo > nhi:
                                    return None
                                if nlo != d[k][0] or nhi != d[k][1]:
                                    d[k] = [nlo, nhi]
                                    chg = True
                    return d

                base_d = _prop(dom)
                if base_d is None:
                    bad_yr = True
                    break
                for lk in lt5_keys:
                    for tv in range(5):
                        if tv < base_d[lk][0] or tv > base_d[lk][1]:
                            bad_yr = True
                            break
                        d2 = {k: [v[0], v[1]] for k, v in base_d.items()}
                        d2[lk] = [tv, tv]
                        if _prop(d2) is None:
                            bad_yr = True
                            break
                    if bad_yr:
                        break
                if bad_yr:
                    break
            if bad_yr:
                open_q = [(q["count"], q) for q in qs if not q.get("suppressed") and q.get("count") is not None and q["count"] >= 5]
                open_m = [(m["count"], m) for m in ms_yr if not m.get("suppressed") and m.get("count") is not None and m["count"] >= 5 and m["competency"] not in pin_pub_m]
                if open_m:
                    target_m = _pick_m2_companion(open_m)
                    target_m["count"] = None
                    target_m["display"] = "supr."
                    target_m["suppressed"] = True
                    changed = True
                elif open_q:
                    target_q = _pick_m2_companion(open_q)
                    target_q["count"] = None
                    target_q["display"] = "supr."
                    target_q["suppressed"] = True
                    changed = True
                else:
                    by_year_slices[yr]["total"]["count"] = None
                    by_year_slices[yr]["total"]["display"] = "supr."
                    by_year_slices[yr]["total"]["suppressed"] = True
                    changed = True


def _build_raca_cor_blocks(df: pd.DataFrame, study_mode: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Decision 3 (Amendment E/H): disjoint safe RACA_COR partitions eliminating annual sparsity.

    - Study A ('A'): single 2015-2025 block with 4 disjoint categories (Brown, White, Other declared [Black/Yellow/Indigenous], Missing/Unknown) -> 4/4 >= 5.
    - Study B ('B'): 2 disjoint blocks (2015-2019, 2020-2025) x 6 categories -> 12/12 >= 5.
    - Study C ('C'): 2 disjoint blocks (2020-2021, 2022-2025) x 6 categories -> 12/12 >= 5.
    """
    if study_mode == "A":
        defs = [("2015-2025", list(range(2015, 2026)))]
        cats4 = ["Brown (Parda)", "White", "Other declared (Black/Yellow/Indigenous)", "Missing/Unknown"]
        raw = _raca_counts(df)
        merged = {
            "Brown (Parda)": raw["Brown (Parda)"],
            "White": raw["White"],
            "Other declared (Black/Yellow/Indigenous)": raw["Black"] + raw["Yellow"] + raw["Indigenous"],
            "Missing/Unknown": raw["Missing/Unknown"],
        }
        sup = suppress_count_map(merged)
        tot = sum(merged.values())
        filled = tot - merged["Missing/Unknown"]
        comp_pct = round((filled / tot) * 100.0, 2) if (tot > 0 and not sup["Missing/Unknown"]["suppressed"]) else None
        blk = {"period": "2015-2025", "total": _safe_total_cell(tot), "raca_cor": sup, "raca_completeness_pct": comp_pct, "categories_merged": True}
        return [blk], sup

    defs = (
        [("2015-2019", list(range(2015, 2020))), ("2020-2025", list(range(2020, 2026)))]
        if study_mode == "B"
        else [("2020-2021", [2020, 2021]), ("2022-2025", list(range(2022, 2026)))]
    )
    comp_yr = df["_bronze_competency"].astype(str).str.slice(0, 4) if not df.empty else pd.Series([], dtype=str)
    blocks: List[Dict[str, Any]] = []
    for label, yrs in defs:
        yr_strs = {str(y) for y in yrs}
        sub = df.loc[comp_yr.isin(yr_strs)] if not df.empty else df
        raw_b = _raca_counts(sub)
        sup_b = suppress_count_map(raw_b)
        tot_b = sum(raw_b.values())
        filled_b = tot_b - raw_b["Missing/Unknown"]
        comp_pct = round((filled_b / tot_b) * 100.0, 2) if (tot_b > 0 and not sup_b["Missing/Unknown"]["suppressed"]) else None
        blocks.append({"period": label, "total": _safe_total_cell(tot_b), "raca_cor": sup_b, "raca_completeness_pct": comp_pct, "categories_merged": False})
    raw_full = _raca_counts(df)
    return blocks, suppress_count_map(raw_full)


def _harden_cross_year_privacy(
    by_year_slices: Dict[str, Dict[str, Any]],
    full_slice: Dict[str, Any],
    years: List[str],
    mat_2d: Dict[str, Any],
) -> None:
    """Enforce Amendment C/D/E anti-differencing across (year x category) for all active dimensions and margins."""
    dims = ["age_strata", "sex", "flow", "icu", "death"]

    def _suppress_cell(cell: Dict[str, Any], as_lt5: bool = False) -> bool:
        target_disp = "<5" if as_lt5 else "supr."
        if cell.get("suppressed") and cell.get("display") == "supr.":
            return False
        if as_lt5 and cell.get("suppressed") and cell.get("display") == "<5":
            return False
        cell["count"] = None
        cell["display"] = target_disp
        cell["suppressed"] = True
        return True

    def _mask_open_zeros(cell_list: List[Dict[str, Any]], age_sync: Optional[List[Tuple[str, str]]] = None) -> bool:
        did = False
        if not any(c.get("suppressed") for c in cell_list):
            return False
        for idx, c in enumerate(cell_list):
            if not c.get("suppressed") and c.get("count") == 0 and not c.get("pre_pandemic"):
                if _suppress_cell(c, as_lt5=True):
                    did = True
                    if age_sync is not None:
                        _suppress_cell(mat_2d["cells"][age_sync[idx][0]][age_sync[idx][1]], as_lt5=True)
        return did

    changed = True
    while changed:
        changed = False
        for dim in dims:
            cats = list(full_slice[dim].keys())
            # 1) Column (cross-year) anti-differencing per category (skip pre-pandemic structural zero rows!)
            active_years = [y for y in years if not by_year_slices[y].get("structural_zero_pre_pandemic")]
            for cat in cats:
                fp_cell = full_slice[dim][cat]
                yr_cells = [by_year_slices[y][dim][cat] for y in active_years]
                if _mask_open_zeros(yr_cells, [(y, cat) for y in active_years] if dim == "age_strata" else None):
                    changed = True
                if fp_cell.get("suppressed") and fp_cell.get("display") == "<5":
                    lt5_yrs = sum(1 for c in yr_cells if c.get("suppressed") and c.get("display") == "<5")
                    if lt5_yrs >= 2 and _suppress_cell(fp_cell):
                        changed = True
                    continue
                if fp_cell["count"] is None:
                    continue
                if _has_tight_interval_pin(yr_cells, fp_cell["count"]):
                    candidates = [
                        (c["count"], i)
                        for i, c in enumerate(yr_cells)
                        if not c["suppressed"] and c["count"] is not None and c["count"] >= 5
                    ]
                    if candidates:
                        pick_i = _pick_m2_companion(candidates)
                        if _suppress_cell(yr_cells[pick_i]):
                            changed = True
                            if dim == "age_strata":
                                _suppress_cell(mat_2d["cells"][active_years[pick_i]][cat])
                    else:
                        if _suppress_cell(fp_cell):
                            changed = True
                            if dim == "age_strata" and cat in mat_2d.get("col_totals", {}):
                                _suppress_cell(mat_2d["col_totals"][cat])

            # 2) Row (within-year & full_period) anti-differencing across categories
            for row_label, row_slice in [("FULL", full_slice)] + [(y, by_year_slices[y]) for y in active_years]:
                tot = row_slice["total"]["count"]
                if tot is None:
                    continue
                row_map = row_slice[dim]
                row_cells = [row_map[c] for c in cats]
                if _mask_open_zeros(row_cells, [(row_label, c) for c in cats] if (dim == "age_strata" and row_label != "FULL") else None):
                    changed = True
                if _has_tight_interval_pin(row_cells, tot):
                    candidates = [
                        (row_map[c]["count"], c)
                        for c in cats
                        if not row_map[c]["suppressed"] and row_map[c]["count"] is not None and row_map[c]["count"] >= 5
                    ]
                    if candidates:
                        pick_c = _pick_m2_companion(candidates)
                        if _suppress_cell(row_map[pick_c]):
                            changed = True
                            if dim == "age_strata" and row_label != "FULL":
                                _suppress_cell(mat_2d["cells"][row_label][pick_c])
                            elif dim == "age_strata" and row_label == "FULL" and pick_c in mat_2d.get("col_totals", {}):
                                _suppress_cell(mat_2d["col_totals"][pick_c])
                    else:
                        if _suppress_cell(row_slice["total"]):
                            changed = True

        # 3) Hide raca_completeness_pct whenever Missing/Unknown is suppressed (only if raca_cor dict is present)
        for sl in [full_slice] + [by_year_slices[y] for y in years]:
            rc = sl.get("raca_cor") or {}
            miss = rc.get("Missing/Unknown")
            if miss and miss.get("suppressed") and sl.get("raca_completeness_pct") is not None:
                sl["raca_completeness_pct"] = None
                changed = True


def _scan_small_ints(obj: Any, path: str = "root") -> List[str]:
    leaks: List[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("count", "n", "total") and isinstance(v, int) and 1 <= v <= 4:
                leaks.append(f"{path}.{k}={v}")
            if k == "n_display" and isinstance(v, str) and v.strip() in {"1", "2", "3", "4"}:
                leaks.append(f"{path}.{k}={v}")
            leaks.extend(_scan_small_ints(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            leaks.extend(_scan_small_ints(v, f"{path}[{i}]"))
    return leaks


def _build_questions_catalog() -> Dict[str, List[Dict[str, Any]]]:
    return {
        "study_a_pediatric_mh": [
            {
                "id": "A-Q1", "tier": "answerable",
                "source_pt": "OMS / Ministério da Saúde / RESS", "source_en": "WHO / Ministry of Health / RESS",
                "question_pt": "As internações por saúde mental infantojuvenil (F00–F99) em Montes Claros estão aumentando ou diminuindo?",
                "question_en": "Are child-and-adolescent mental health hospitalizations (F00–F99) in Montes Claros increasing or decreasing?",
                "finding_pt": "Subiram de 42 AIHs (2015) para 125 AIHs (2025), totalizando 715 AIHs em 46.134 internações 0–17 (1,55%).",
                "finding_en": "Rose from 42 AIHs (2015) to 125 AIHs (2025), totaling 715 AIHs out of 46,134 0–17 admissions (1.55%).",
                "how_to_read_pt": "Leia a onda anual de 2015 a 2025 com denominador de Montes Claros (97.905 hab. 0–17, IBGE 2022).",
                "how_to_read_en": "Read the 2015–2025 annual wave with Montes Claros denominator (97,905 residents aged 0–17, IBGE 2022).",
                "what_not_proves_pt": "Não mede incidência comunitária nem número de pessoas únicas (AIH ≠ paciente).",
                "what_not_proves_en": "Does not measure community incidence or unique persons (AIH ≠ patient).",
                "triangulation": "RAPS / CAPSij / SINAN",
            },
            {
                "id": "A-Q2", "tier": "answerable",
                "source_pt": "Jornal de Pediatria / SBP", "source_en": "Jornal de Pediatria / SBP",
                "question_pt": "Qual faixa etária concentra as internações do Capítulo V em Montes Claros?",
                "question_en": "Which age band concentrates Chapter V admissions in Montes Claros?",
                "finding_pt": "Adolescentes de 15–17 anos (440 AIHs) e 10–14 anos (227 AIHs) concentram 93,29% do total (667/715).",
                "finding_en": "Adolescents aged 15–17 (440 AIHs) and 10–14 (227 AIHs) represent 93.29% of the total (667/715).",
                "how_to_read_pt": "Compare as 5 faixas canônicas mantendo <1a e 1–4a protegidos por supressão 2D.",
                "how_to_read_en": "Compare all 5 canonical strata with <1y and 1–4y protected under 2D suppression.",
                "what_not_proves_pt": "Não prova ausência de sofrimento psíquico em crianças menores atendidas em ambulatório.",
                "what_not_proves_en": "Does not imply absence of mental health needs among younger children treated in outpatient clinics.",
                "triangulation": "CAPSij / e-SUS APS",
            },
            {
                "id": "A-Q3", "tier": "not_answerable",
                "source_pt": "Vigilância Epidemiológica / SINAN", "source_en": "Epidemiological Surveillance / SINAN",
                "question_pt": "Isto prova eficácia de política pública, campanha ou atendimento ambulatorial no CAPS?",
                "question_en": "Does this prove public policy effectiveness, campaign impact, or outpatient CAPS volume?",
                "finding_pt": "Não respondível neste recorte: o SIH/SUS não contém atendimentos CAPS/APS nem grupo de controle causal.",
                "finding_en": "Not answerable in this slice: SIH/SUS lacks CAPS/primary-care visits and causal control groups.",
                "how_to_read_pt": "Use o cartão como fronteira honesta de escopo antes de interpretar variações temporais.",
                "how_to_read_en": "Use this card as an honest scope boundary before interpreting temporal changes.",
                "what_not_proves_pt": "Associação temporal em base hospitalar ≠ causalidade.",
                "what_not_proves_en": "Temporal association in hospital claims ≠ causality.",
                "triangulation": "RAAS / BPA / SINAN / SIM",
            },
        ],
        "study_b_scorpionism": [
            {
                "id": "B-Q1", "tier": "answerable",
                "source_pt": "SES-MG / Ministério da Saúde", "source_en": "SES-MG / Ministry of Health",
                "question_pt": "As internações por escorpionismo (T63.2) em MG estão aumentando ou diminuindo entre 2015 e 2025?",
                "question_en": "Are pediatric scorpionism hospitalizations (T63.2) in MG increasing or decreasing in 2015–2025?",
                "finding_pt": "Passaram de 349 AIHs (2015) para pico de 647 (2020) e 581 (2025), somando 5.515 AIHs de ocorrência em MG (5.485 residentes de MG tratados em MG; 30 outros estados; 0 ignorada). Taxa residente IBGE 2022: média 11,04/100 mil/ano (acum. 11a: 121,42/100 mil — não é taxa anual).",
                "finding_en": "Moved from 349 AIHs (2015) to a 647 peak (2020) and 581 (2025), totaling 5,515 MG occurrence AIHs (5,485 MG residents treated in MG; 30 other UFs; 0 unknown). Resident IBGE 2022 rate: mean 11.04/100k/yr (11y cum.: 121.42/100k — not an annual rate).",
                "how_to_read_pt": "Séries anuais são contagens de ocorrência em MG; a taxa usa apenas residentes de MG tratados em MG ÷ IBGE 2022 fixo (4.517.400), sem capturar residentes atendidos fora de MG.",
                "how_to_read_en": "Annual series are MG occurrence counts; rates use MG residents treated in MG ÷ fixed IBGE 2022 (4,517,400), excluding MG residents treated outside MG.",
                "what_not_proves_pt": "Não mede total de picadas leves nem incidência comunitária (apenas internações SUS).",
                "what_not_proves_en": "Does not measure mild stings or community incidence (SUS hospitalizations only).",
                "triangulation": "SINAN",
            },
            {
                "id": "B-Q2", "tier": "answerable",
                "source_pt": "SES-MG / Jornal de Pediatria", "source_en": "SES-MG / Jornal de Pediatria",
                "question_pt": "Qual faixa etária é mais atingida e qual o peso de crianças até 7 e até 10 anos?",
                "question_en": "Which age band is most affected and what share is <=7 and <=10 years old?",
                "finding_pt": "1–4 anos concentra 2.636 AIHs (47,80%); <=7 anos soma 4.074 (73,87%) e <=10 anos soma 4.869 (88,29%).",
                "finding_en": "1–4 years holds 2,636 AIHs (47.80%); <=7 years totals 4,074 (73.87%) and <=10 years totals 4,869 (88.29%).",
                "how_to_read_pt": "As 5 faixas canônicas são mantidas intactas e <=7/<=10 aparecem como cortes clínicos suplementares.",
                "how_to_read_en": "All 5 canonical strata remain intact while <=7/<=10 appear as supplementary clinical cuts.",
                "what_not_proves_pt": "Não prova maior exposição externa sem denominador de picadas leves por idade no SINAN.",
                "what_not_proves_en": "Does not prove higher sting exposure without age-stratified mild stings from SINAN.",
                "triangulation": "SINAN",
            },
            {
                "id": "B-Q3", "tier": "partially_answerable",
                "source_pt": "SBP / Ministério da Saúde", "source_en": "SBP / Ministry of Health",
                "question_pt": "É mais grave em criança pequena ou adolescente (UTI, permanência e óbito hospitalar)?",
                "question_en": "Is it more severe in young children or adolescents (ICU, LOS, and in-hospital death)?",
                "finding_pt": "1–4a concentra 199 UTIs e 40 óbitos; <1a teve 31 UTIs e <5 óbitos; mediana de permanência foi 2,0 dias em todas as faixas.",
                "finding_en": "1–4y holds 199 ICU stays and 40 deaths; <1y had 31 ICU stays and <5 deaths; median LOS was 2.0 days across strata.",
                "how_to_read_pt": "Óbito aqui é estritamente intra-hospitalar em AIH; células <5 e complementares ('supr.') impedem derivação.",
                "how_to_read_en": "Deaths are strictly in-hospital AIH events; <5 and complementary ('suppr.') cells prevent derivation.",
                "what_not_proves_pt": "Não captura óbitos ocorridos antes da internação nem escore clínico completo.",
                "what_not_proves_en": "Does not capture pre-hospital deaths or full clinical severity grading.",
                "triangulation": "SIM / SINAN",
            },
            {
                "id": "B-Q4", "tier": "answerable",
                "source_pt": "Gestão Regional SUS-MG / CSP", "source_en": "SUS-MG Regional Management / CSP",
                "question_pt": "Acontece mais onde a criança mora ou onde foi internada (residência vs. ocorrência)?",
                "question_en": "Does it occur more where the child lives or where hospitalized (residence vs. occurrence)?",
                "finding_pt": "3.289 AIHs ocorreram no mesmo município (59,64%) e 2.226 em outro município (40,36%), mostrando fluxo regional para polos.",
                "finding_en": "3,289 AIHs occurred in the same municipality (59.64%) and 2,226 in a different municipality (40.36%), showing regional referral.",
                "how_to_read_pt": "Residência (MUNIC_RES) ≠ ocorrência hospitalar (MUNIC_MOV); fluxo reflete rede de leitos e soro.",
                "how_to_read_en": "Residence (MUNIC_RES) ≠ hospital occurrence (MUNIC_MOV); flow reflects bed and antivenom referral networks.",
                "what_not_proves_pt": "MUNIC_RES não garante o local geográfico exato da picada.",
                "what_not_proves_en": "MUNIC_RES does not guarantee the exact geographic site of the sting.",
                "triangulation": "SINAN",
            },
            {
                "id": "B-Q5", "tier": "not_answerable",
                "source_pt": "Vigilância Toxicológica / SINAN", "source_en": "Toxicology Surveillance / SINAN",
                "question_pt": "Picadas leves entram aqui? Dá para saber espécie do escorpião, tempo até soro e número de ampolas?",
                "question_en": "Are mild stings included? Can we know scorpion species, time-to-antivenom, or ampoule count?",
                "finding_pt": "Não respondível no SIH/SUS: picadas leves ambulatoriais, espécie, tempo até atendimento e ampolas exigem SINAN.",
                "finding_en": "Not answerable in SIH/SUS: mild outpatient stings, species, time-to-care, and ampoules require SINAN.",
                "how_to_read_pt": "Use o painel para planejamento hospitalar/UTI e o SINAN para vigilância completa de acidentes.",
                "how_to_read_en": "Use this dashboard for hospital/ICU planning and SINAN for full sting surveillance.",
                "what_not_proves_pt": "Ausência de registro na AIH ≠ ausência do acidente ou da soroterapia.",
                "what_not_proves_en": "Absence of an AIH record ≠ absence of the sting or antivenom administration.",
                "triangulation": "SINAN / SIM",
            },
        ],
        "study_c_covid19": [
            {
                "id": "C-Q1", "tier": "answerable",
                "source_pt": "Fiocruz InfoGripe / SIVEP-Gripe / RESS", "source_en": "Fiocruz InfoGripe / SIVEP-Gripe / RESS",
                "question_pt": "Como evoluíram as ondas de COVID-19 (B34.2 vs. U07.1/U07.2) em MG entre 2015 e 2025?",
                "question_en": "How did COVID-19 waves (B34.2 vs. U07.1/U07.2) evolve in MG across 2015–2025?",
                "finding_pt": "2015–2019 = 0 (pré-pandemia); 2020–2025 = 3.992 AIHs de ocorrência em MG (3.967 residentes de MG tratados em MG; 25 outros estados; 0 ignorada; 3.823 primárias DIAG_PRINC / 3.798 residentes), 100% em B34.2 (U07.1/U07.2 = 0). Taxa residente: média 14,64/100 mil/ano (acum. 6a: 87,82/100 mil).",
                "finding_en": "2015–2019 = 0 (pre-pandemic); 2020–2025 = 3,992 MG occurrence AIHs (3,967 MG residents treated in MG; 25 other UFs; 0 unknown; 3,823 primary DIAG_PRINC / 3,798 resident_MG), 100% under B34.2 (U07.1/U07.2 = 0). Resident rate: mean 14.64/100k/yr (6y cum.: 87.82/100k).",
                "how_to_read_pt": "U07.1/U07.2 = 0 reflete regra de faturamento SIH/SUS no Brasil, não ausência de confirmação no SIVEP-Gripe.",
                "how_to_read_en": "U07.1/U07.2 = 0 reflects Brazilian SIH/SUS billing rules, not lack of lab confirmation in SIVEP-Gripe.",
                "what_not_proves_pt": "Não prova incidência populacional nem circulação isolada de variantes.",
                "what_not_proves_en": "Does not prove population incidence or isolated variant circulation.",
                "triangulation": "SIVEP-Gripe / e-SUS Notifica",
            },
            {
                "id": "C-Q2", "tier": "partially_answerable",
                "source_pt": "Jornal de Pediatria / Lancet Child & Adolescent Health", "source_en": "Jornal de Pediatria / Lancet Child & Adolescent Health",
                "question_pt": "É mais frequente em bebês (<1 ano) ou mais grave em adolescentes (15–17 anos)?",
                "question_en": "Is it more frequent in infants (<1y) or more severe in adolescents (15–17y)?",
                "finding_pt": "<1a concentra o maior volume (1.479 AIHs; 215 UTIs; 31 óbitos = 2,10%); 15–17a teve 410 AIHs com maior proporção de UTI (75 = 18,29%) e óbito (21 = 5,12%).",
                "finding_en": "<1y holds the largest volume (1,479 AIHs; 215 ICU; 31 deaths = 2.10%); 15–17y had 410 AIHs with higher ICU (75 = 18.29%) and death share (21 = 5.12%).",
                "how_to_read_pt": "Compare volume absoluto vs. proporção interna de gravidade hospitalar sem inferir letalidade populacional.",
                "how_to_read_en": "Compare absolute volume vs. internal hospital severity share without inferring population case-fatality.",
                "what_not_proves_pt": "Sem ajuste para comorbidades crônicas nem confirmação laboratorial individual.",
                "what_not_proves_en": "Unadjusted for chronic comorbidities or individual lab confirmation.",
                "triangulation": "SIVEP-Gripe / SIM",
            },
            {
                "id": "C-Q3", "tier": "answerable",
                "source_pt": "Gestão Regional SUS-MG / BMJ Open", "source_en": "SUS-MG Regional Management / BMJ Open",
                "question_pt": "Onde ocorre mais: no município de residência ou em polos hospitalares?",
                "question_en": "Where does it happen more: residence municipality or referral hospital hubs?",
                "finding_pt": "2.688 AIHs no mesmo município (67,33%) e 1.304 em outro município (32,67%) em 2020–2025.",
                "finding_en": "2,688 AIHs in the same municipality (67.33%) and 1,304 in a different municipality (32.67%) in 2020–2025.",
                "how_to_read_pt": "Fluxo intermunicipal reflete regionalização de leitos de UTI pediátrica em MG.",
                "how_to_read_en": "Inter-municipal flow reflects pediatric ICU bed regionalization in MG.",
                "what_not_proves_pt": "Não mede transmissão local no município de internação.",
                "what_not_proves_en": "Does not measure local community transmission in the hospital municipality.",
                "triangulation": "SIVEP-Gripe",
            },
            {
                "id": "C-Q4", "tier": "not_answerable",
                "source_pt": "OMS / CDC / SI-PNI / SIVEP-Gripe", "source_en": "WHO / CDC / SI-PNI / SIVEP-Gripe",
                "question_pt": "Podemos saber variante, status vacinal, testagem, COVID longa ou eficácia de vacina?",
                "question_en": "Can we know variant, vaccination status, testing, long COVID, or vaccine effectiveness?",
                "finding_pt": "Não respondível no SIH/SUS isolado: faltam estado vacinal (SI-PNI), genômica/SRAG (SIVEP-Gripe) e seguimento ambulatorial.",
                "finding_en": "Not answerable with SIH/SUS alone: lacks vaccine status (SI-PNI), genomics/SRAG (SIVEP-Gripe), and outpatient follow-up.",
                "how_to_read_pt": "Quedas após 2021–2022 são observadas descritivamente; não atribuir causalidade sem estudo vinculado.",
                "how_to_read_en": "Post-2021–2022 declines are descriptive only; do not attribute causality without linked studies.",
                "triangulation": "SIVEP-Gripe / e-SUS / SIM / SI-PNI",
            },
        ],
    }


def run_thoth_wave_engine(
    bronze_parquet: Path | str = DEFAULT_BRONZE_PARQUET,
    ibge_json: Path | str = DEFAULT_IBGE_JSON,
    out_path: Path | str = Path("data/studies/thoth_waves_2015_2025.json"),
) -> Dict[str, Any]:
    """Compute complete 2015-2025 wave & filter dataset for Studies A, B, and C."""
    pq_path = Path(bronze_parquet).as_posix()
    ibge = json.loads(Path(ibge_json).read_text(encoding="utf-8"))
    pop_moc = int(ibge["montes_claros"]["total_0_17_2022"])
    pop_mg = int(ibge["minas_gerais"]["total_0_17_2022"])

    diag_cols = ", ".join(DIAGSEC_COLS)
    con = duckdb.connect(database=":memory:")

    # Universe 0-17 deduplicated N_AIH counts by year for MOC (314330), MG residents (31*), and MG occurrence (all)
    is_moc_sql = sql_is_moc_resident_expr("MUNIC_RES", MOC_CODE)
    is_mg_sql = sql_is_mg_resident_expr("MUNIC_RES")
    univ_rows = con.execute(f"""
        SELECT SUBSTR(_bronze_competency, 1, 4) AS yr,
               COUNT(DISTINCT N_AIH) AS mg_occ_cnt,
               COUNT(DISTINCT CASE WHEN {is_mg_sql} THEN N_AIH ELSE NULL END) AS mg_res_cnt,
               COUNT(DISTINCT CASE WHEN {is_moc_sql} THEN N_AIH ELSE NULL END) AS moc_cnt
        FROM read_parquet('{pq_path}')
        GROUP BY yr ORDER BY yr
    """).fetchall()
    mg_occ_univ_yr = {str(r[0]): int(r[1]) for r in univ_rows}
    mg_res_univ_yr = {str(r[0]): int(r[2]) for r in univ_rows}
    moc_univ_yr = {str(r[0]): int(r[3]) for r in univ_rows}

    pq_cols = {r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{pq_path}')").fetchall()}
    ident_col = "IDENT, " if "IDENT" in pq_cols else ""
    base_cols = f"N_AIH, {ident_col}MUNIC_RES, MUNIC_MOV, FAIXA_ETARIA, SEXO, RACA_COR, DT_INTER, DIAG_PRINC, {diag_cols}, DIAS_PERM, VAL_TOT, MORTE, MARCA_UTI, UTI_MES_TO, _bronze_competency"

    # Study A: MOC 314330 residence (715) vs MOC MUNIC_MOV occurrence (851)
    a_res_df, a_res_audit = dedup_with_residence_audit(con.execute(f"""
        SELECT {base_cols} FROM read_parquet('{pq_path}')
        WHERE {is_moc_sql}
          AND UPPER(TRIM(COALESCE(DIAG_PRINC, ''))) LIKE 'F%'
    """).df())
    a_occ_df, a_occ_audit = dedup_with_residence_audit(con.execute(f"""
        SELECT {base_cols} FROM read_parquet('{pq_path}')
        WHERE {sql_is_moc_resident_expr('MUNIC_MOV', MOC_CODE)}
          AND UPPER(TRIM(COALESCE(DIAG_PRINC, ''))) LIKE 'F%'
    """).df())

    # Study B: MG occurrence (5,515) with resident_MG (5,485) aligned for population rates
    b_df, b_audit = dedup_with_residence_audit(con.execute(f"""
        SELECT {base_cols} FROM read_parquet('{pq_path}')
        WHERE UPPER(TRIM(COALESCE(DIAG_PRINC, ''))) LIKE 'T632%'
    """).df())

    # Study C: MG occurrence union (3,992) with resident_MG (3,967) aligned for population rates
    c_codes = "('B342', 'U071', 'U072')"
    c_sec = " OR ".join(f"SUBSTR(UPPER(TRIM(COALESCE({c}, ''))), 1, 4) IN {c_codes}" for c in DIAGSEC_COLS)
    c_df, c_audit = dedup_with_residence_audit(con.execute(f"""
        SELECT {base_cols} FROM read_parquet('{pq_path}')
        WHERE SUBSTR(UPPER(TRIM(COALESCE(DIAG_PRINC, ''))), 1, 4) IN {c_codes} OR {c_sec}
    """).df())
    con.close()

    # Pin 2024 Study A monthly/quarterly masks to match DEFAULT_HARNESS_SNAPSHOT & annual_2024_report.md (closes MAAT-P0-01 cross-file pilot 2024-01=10 leak)
    a_wave = _build_niche_wave(
        a_res_df,
        moc_univ_yr,
        pop_moc,
        active_years_span=11,
        resident_mg_only_rates=False,
        series_basis="resident_MOC_treated_in_MG",
        pinned_public_months={"2024-01", "2024-02", "2024-05", "2024-06", "2024-07", "2024-08", "2024-09", "2024-10", "2024-12"},
        pinned_suppressed_months={"2024-04", "2024-11"},
        pinned_suppressed_quarters={"2024-Q1", "2024-Q2", "2024-Q4"},
    )
    a_raca_blocks, a_raca_full = _build_raca_cor_blocks(a_res_df, "A")
    a_wave["raca_cor_blocks"] = a_raca_blocks
    a_wave["full_period"]["raca_cor"] = a_raca_full
    a_wave["full_period"]["raca_completeness_pct"] = a_raca_blocks[0]["raca_completeness_pct"]
    for y_k in a_wave["by_year"]:
        a_wave["by_year"][y_k]["raca_cor"] = {}
        a_wave["by_year"][y_k]["raca_completeness_pct"] = None
        a_wave["by_year"][y_k]["raca_cor_aggregated_to"] = "2015-2025"
    a_wave["residence_x_occurrence"] = build_moc_residence_occurrence_summary(a_res_df, a_occ_df, a_res_audit, a_occ_audit)
    # R1/R2/R5 canonical sync: merge Study A full-period '< 1 year' + '1 to 4 years' into safe '0 to 4 years' band
    # so thoth-wave-data.js matches DEFAULT_HARNESS_SNAPSHOT and blocks cross-surface split-band contradiction.
    _sa_fp_age = a_wave["full_period"]["age_strata"]
    _sa_0_4_n = int((a_res_df["FAIXA_ETARIA"].isin(["< 1 year", "1 to 4 years"])).sum())
    _sa_merge_note = (
        f"Merged into safe 0–4 years band (n={_sa_0_4_n}) to match DEFAULT_HARNESS_SNAPSHOT "
        "and eliminate cross-surface contradiction (R1/R2/R5)."
    )
    if _sa_0_4_n >= 5:
        for _b in ("< 1 year", "1 to 4 years"):
            _sa_merged_entry = {
                "count": None,
                "display": "suppr.",
                "suppressed": True,
                "state": "MERGED_TO_SAFE_BAND",
                "merged_into": "0 to 4 years",
                "merged_display": str(_sa_0_4_n),
                "justification": _sa_merge_note,
            }
            _sa_fp_age[_b] = dict(_sa_merged_entry)
            a_wave["year_x_age"]["col_totals"][_b] = dict(_sa_merged_entry)
        a_wave["full_period"]["age_strata_merged"] = {
            "0 to 4 years": {
                "count": _sa_0_4_n,
                "display": str(_sa_0_4_n),
                "suppressed": False,
                "state": "VALUE",
                "merged_from": ["< 1 year", "1 to 4 years"],
            },
            "5 to 9 years": {**_sa_fp_age["5 to 9 years"], "state": "VALUE"},
            "10 to 14 years": {**_sa_fp_age["10 to 14 years"], "state": "VALUE"},
            "15 to 17 years": {**_sa_fp_age["15 to 17 years"], "state": "VALUE"},
        }

    b_wave = _build_niche_wave(b_df, mg_occ_univ_yr, pop_mg, active_years_span=11, resident_mg_only_rates=True, series_basis="occurrence_in_MG")
    b_raca_blocks, b_raca_full = _build_raca_cor_blocks(b_df, "B")
    b_wave["raca_cor_blocks"] = b_raca_blocks
    b_wave["full_period"]["raca_cor"] = b_raca_full
    for y_k in b_wave["by_year"]:
        b_wave["by_year"][y_k]["raca_cor"] = {}
        b_wave["by_year"][y_k]["raca_completeness_pct"] = None
        b_wave["by_year"][y_k]["raca_cor_aggregated_to"] = "2015-2019" if int(y_k) <= 2019 else "2020-2025"
    b_wave["residence_x_occurrence"] = build_mg_residence_occurrence_summary(
        b_df, [("2015-2019", 2015, 2019), ("2020-2022", 2020, 2022), ("2023-2025", 2023, 2025)], b_audit, "study_b_scorpionism"
    )

    c_struct = {"2015", "2016", "2017", "2018", "2019"}
    c_active_df = c_df.loc[~c_df["_bronze_competency"].astype(str).str.slice(0, 4).isin(c_struct)].copy() if not c_df.empty else c_df
    c_wave = _build_niche_wave(
        c_df, mg_occ_univ_yr, pop_mg, active_years_span=6, structural_zero_years=c_struct, resident_mg_only_rates=True, series_basis="occurrence_in_MG"
    )
    c_raca_blocks, c_raca_full = _build_raca_cor_blocks(c_active_df, "C")
    c_wave["raca_cor_blocks"] = c_raca_blocks
    c_wave["full_period"]["raca_cor"] = c_raca_full
    for y_k in c_wave["by_year"]:
        c_wave["by_year"][y_k]["raca_cor"] = {}
        c_wave["by_year"][y_k]["raca_completeness_pct"] = None
        c_wave["by_year"][y_k]["raca_cor_aggregated_to"] = (
            "structural_zero_pre_pandemic" if y_k in c_struct else ("2020-2021" if int(y_k) <= 2021 else "2022-2025")
        )
    c_wave["residence_x_occurrence"] = build_mg_residence_occurrence_summary(
        c_active_df, [("2020-2021", 2020, 2021), ("2022-2025", 2022, 2025)], c_audit, "study_c_covid19"
    )

    res = {
        "metadata": {
            "period": "2015-2025",
            "unit": "AIH (Autorização de Internação Hospitalar, nunca paciente)",
            "aggregation_rule": "month -> quarter -> semester -> year -> triennium -> full_period",
            "residence_rule": "Shared core/residence.py: population rates use resident numerator (MG: MUNIC_RES LIKE '31%'; MOC: '314330') over fixed IBGE 2022 pop. Occurrence series omit resident rates. MG residents treated outside MG are not in RDMG*.dbc.",
            "lt5_includes_zero": True,
            "suppression_policy": "<5 covers integer counts 0–4 whenever any cell in the breakdown is suppressed; full [0, 4] interval protected under M1 (supr.>=0) and M2 (supr.>=5). Standalone 0 appears only for pre-pandemic structural boundaries (C: 2015–2019), QA counts, or breakdowns with zero suppressed neighbors.",
            "universe_resident_mg_2015_2025": sum(mg_res_univ_yr.values()),
            "universe_occurrence_mg_2015_2025": sum(mg_occ_univ_yr.values()),
        },
        "niches": {
            "study_a_pediatric_mh": a_wave,
            "study_b_scorpionism": b_wave,
            "study_c_covid19": c_wave,
        },
        "questions": _build_questions_catalog(),
    }

    leaks = _scan_small_ints(res)
    res["anti_oracle_scan"] = {"passed": len(leaks) == 0, "leaks": leaks}

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_bytes((json.dumps(res, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return res
