"""Etapa 2: Complete 2015-2025 age-strata matrices (<1, 1-4, 5-9, 10-14, 15-17, Total)
with iterative 2D complementary suppression, <1y neonatal/post-neonatal evaluation,
and automated derivation-attack verification across Studies A, B, and C.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import duckdb
import pandas as pd

from core.contracts import PEDIATRIC_AGE_STRATA

DIAGSEC_COLS: Tuple[str, ...] = tuple(f"DIAGSEC{i}" for i in range(1, 10))
DEFAULT_BRONZE_PARQUET = Path("data/bronze/RDMG_2015_2025_pediatric_bronze.parquet")


def _is_line_pinned(sup_items: List[Tuple[str, int]], has_open_zero: bool = False) -> bool:
    """Return True if any '<5' cell fails full [0, 4] feasibility under M1 (supr.>=0) or M2 (supr.>=5), or '0' sits beside suppression."""
    if not sup_items:
        return False
    if has_open_zero:
        return True
    if len(sup_items) == 1:
        return True
    n_lt5 = sum(1 for reason, _ in sup_items if reason == "suppressed_lt5")
    n_comp = sum(1 for reason, _ in sup_items if reason == "complementary_suppressed")
    sup_sum = sum(val for _, val in sup_items)
    if n_comp * 5 > sup_sum:
        return True
    if n_lt5 > 0:
        for supr_lo in (0, 5):
            lo_i = 0 if n_comp >= 1 else max(0, sup_sum - (n_lt5 - 1) * 4)
            hi_i = min(4, sup_sum - n_comp * supr_lo)
            if lo_i > 0 or hi_i < 4:
                return True
    return False


def _pick_companion(cands: List[Tuple[int, str]]) -> str:
    """Prefer smallest >=9 companion to immediately satisfy M2 (rem >= 4 + 5*c); else largest 5..8 companion."""
    cands.sort(key=lambda x: (0 if x[0] >= 9 else 1, x[0] if x[0] >= 9 else -x[0], x[1]))
    return cands[0][1]


def suppress_2d_matrix(
    raw_matrix: Dict[str, Dict[str, int]],
    row_keys: List[str],
    col_keys: List[str],
    structural_zero_rows: Optional[Set[str]] = None,
    forced_suppressed: Optional[Set[Tuple[str, str]]] = None,
) -> Dict[str, Any]:
    """Apply iterative 2D primary (<5) + complementary + interval-bound suppression.

    Guarantees that no 1..4 cell is exposed or reconstructible via row totals,
    column totals, or k / 4k sum-bound pinning.
    """
    struct_rows = structural_zero_rows or set()
    suppressed: Dict[Tuple[str, str], str] = {}

    for r in row_keys:
        if r in struct_rows:
            continue
        for c in col_keys:
            val = int(raw_matrix.get(r, {}).get(c, 0))
            if 1 <= val <= 4:
                suppressed[(r, c)] = "suppressed_lt5"
            elif forced_suppressed and (r, c) in forced_suppressed:
                suppressed[(r, c)] = "complementary_suppressed"

    # Iterate to fixed point across rows & columns
    changed = True
    while changed:
        changed = False
        # Row pass (Amendment C: mask open zeros beside suppression; Amendment D: [0, 4] under M1+M2)
        for r in row_keys:
            if r in struct_rows:
                continue
            sup_cols = [(suppressed[(r, c)], int(raw_matrix.get(r, {}).get(c, 0))) for c in col_keys if (r, c) in suppressed]
            if sup_cols:
                for c in col_keys:
                    if (r, c) not in suppressed and int(raw_matrix.get(r, {}).get(c, 0)) == 0:
                        suppressed[(r, c)] = "suppressed_lt5"
                        changed = True
                sup_cols = [(suppressed[(r, c)], int(raw_matrix.get(r, {}).get(c, 0))) for c in col_keys if (r, c) in suppressed]
            if _is_line_pinned(sup_cols):
                cands = [
                    (int(raw_matrix.get(r, {}).get(c, 0)), c)
                    for c in col_keys
                    if (r, c) not in suppressed and int(raw_matrix.get(r, {}).get(c, 0)) >= 5
                ]
                if cands:
                    suppressed[(r, _pick_companion(cands))] = "complementary_suppressed"
                    changed = True

        # Column pass (Amendment C & D)
        for c in col_keys:
            active_rows = [r for r in row_keys if r not in struct_rows]
            sup_rows = [(suppressed[(r, c)], int(raw_matrix.get(r, {}).get(c, 0))) for r in active_rows if (r, c) in suppressed]
            if sup_rows:
                for r in active_rows:
                    if (r, c) not in suppressed and int(raw_matrix.get(r, {}).get(c, 0)) == 0:
                        suppressed[(r, c)] = "suppressed_lt5"
                        changed = True
                sup_rows = [(suppressed[(r, c)], int(raw_matrix.get(r, {}).get(c, 0))) for r in active_rows if (r, c) in suppressed]
            if _is_line_pinned(sup_rows):
                cands = [
                    (int(raw_matrix.get(r, {}).get(c, 0)), r)
                    for r in active_rows
                    if (r, c) not in suppressed and int(raw_matrix.get(r, {}).get(c, 0)) >= 5
                ]
                if cands:
                    suppressed[(_pick_companion(cands), c)] = "complementary_suppressed"
                    changed = True

    # Build output cells with explicit status
    cells: Dict[str, Dict[str, Dict[str, Any]]] = {}
    row_totals: Dict[str, Dict[str, Any]] = {}
    col_totals: Dict[str, Dict[str, Any]] = {}

    for r in row_keys:
        cells[r] = {}
        r_sum = sum(int(raw_matrix.get(r, {}).get(c, 0)) for c in col_keys)
        if r in struct_rows:
            for c in col_keys:
                cells[r][c] = {
                    "count": 0, "display": "0", "suppressed": False,
                    "status": "structural_zero_pre_pandemic",
                }
            row_totals[r] = {
                "count": 0, "display": "0", "suppressed": False,
                "status": "structural_zero_pre_pandemic",
            }
            continue

        sup_in_row = [c for c in col_keys if (r, c) in suppressed]
        for c in col_keys:
            val = int(raw_matrix.get(r, {}).get(c, 0))
            if (r, c) in suppressed:
                reason = suppressed[(r, c)]
                cells[r][c] = {
                    "count": None,
                    "display": "<5" if reason == "suppressed_lt5" else "supr.",
                    "suppressed": True,
                    "status": reason,
                }
            else:
                cells[r][c] = {
                    "count": val,
                    "display": str(val),
                    "suppressed": False,
                    "status": "true_zero" if val == 0 else "available",
                }

        # Row total protection using mixed-bound pinning check
        sup_in_row = [(suppressed[(r, c)], int(raw_matrix.get(r, {}).get(c, 0))) for c in col_keys if (r, c) in suppressed]
        row_pinned = _is_line_pinned(sup_in_row)
        if 1 <= r_sum <= 4:
            row_totals[r] = {"count": None, "display": "<5", "suppressed": True, "status": "suppressed_lt5"}
        elif row_pinned:
            row_totals[r] = {"count": None, "display": "supr.", "suppressed": True, "status": "complementary_suppressed"}
        else:
            row_totals[r] = {
                "count": r_sum, "display": str(r_sum), "suppressed": False,
                "status": "true_zero" if r_sum == 0 else "available",
            }

    active_rows = [r for r in row_keys if r not in struct_rows]
    for c in col_keys:
        c_sum = sum(int(raw_matrix.get(r, {}).get(c, 0)) for r in row_keys)
        sup_in_col = [(suppressed[(r, c)], int(raw_matrix.get(r, {}).get(c, 0))) for r in active_rows if (r, c) in suppressed]
        col_pinned = _is_line_pinned(sup_in_col)
        if 1 <= c_sum <= 4:
            col_totals[c] = {"count": None, "display": "<5", "suppressed": True, "status": "suppressed_lt5"}
        elif col_pinned:
            col_totals[c] = {"count": None, "display": "supr.", "suppressed": True, "status": "complementary_suppressed"}
        else:
            col_totals[c] = {
                "count": c_sum, "display": str(c_sum), "suppressed": False,
                "status": "true_zero" if c_sum == 0 else "available",
            }

    # Marginal complementary suppression so grand_total cannot back-calculate a single suppressed row/col total
    sup_rt = [r for r in row_keys if row_totals[r]["suppressed"]]
    if len(sup_rt) == 1:
        cands = [(int(row_totals[r]["count"]), r) for r in row_keys if not row_totals[r]["suppressed"] and int(row_totals[r]["count"]) >= 5]
        if cands:
            cands.sort(key=lambda x: (x[0], x[1]))
            row_totals[cands[0][1]] = {"count": None, "display": "supr.", "suppressed": True, "status": "complementary_suppressed"}

    sup_ct = [c for c in col_keys if col_totals[c]["suppressed"]]
    if len(sup_ct) == 1:
        cands = [(int(col_totals[c]["count"]), c) for c in col_keys if not col_totals[c]["suppressed"] and int(col_totals[c]["count"]) >= 5]
        if cands:
            cands.sort(key=lambda x: (x[0], x[1]))
            col_totals[cands[0][1]] = {"count": None, "display": "supr.", "suppressed": True, "status": "complementary_suppressed"}

    grand_sum = sum(int(raw_matrix.get(r, {}).get(c, 0)) for r in row_keys for c in col_keys)
    if 1 <= grand_sum <= 4:
        grand_total = {"count": None, "display": "<5", "suppressed": True, "status": "suppressed_lt5"}
    else:
        grand_total = {"count": grand_sum, "display": str(grand_sum), "suppressed": False, "status": "available"}

    return {
        "row_keys": row_keys,
        "col_keys": col_keys,
        "cells": cells,
        "row_totals": row_totals,
        "col_totals": col_totals,
        "grand_total": grand_total,
    }


def run_derivation_attack(matrix_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Attempt to reconstruct any suppressed cell via row/col subtraction, sum bounds, or raw 1..4 scan."""
    leaks: List[str] = []
    attacks_tested = 0

    # 1. Recursive scan for any raw integer 1..4 in count/n/total fields
    stack: List[Tuple[str, Any]] = [("root", matrix_dict)]
    while stack:
        path, cur = stack.pop()
        if isinstance(cur, dict):
            for k, v in cur.items():
                if k in ("count", "n", "total") and isinstance(v, int) and 1 <= v <= 4:
                    leaks.append(f"raw_small_int:{path}.{k}={v}")
                stack.append((f"{path}.{k}", v))
        elif isinstance(cur, list):
            for i, v in enumerate(cur):
                stack.append((f"{path}[{i}]", v))

    row_keys = matrix_dict["row_keys"]
    col_keys = matrix_dict["col_keys"]
    cells = matrix_dict["cells"]
    row_totals = matrix_dict["row_totals"]
    col_totals = matrix_dict["col_totals"]

    # 2. Row subtraction & mixed linear-bound attack (<5 floor=1, supr. floor=5)
    for r in row_keys:
        attacks_tested += 1
        rt = row_totals[r]
        if rt["suppressed"] or rt["count"] is None:
            continue
        sup_cols = [c for c in col_keys if cells[r][c]["suppressed"]]
        if len(sup_cols) == 1:
            leaks.append(f"row_single_suppressed:{r}/{sup_cols[0]}")
        elif len(sup_cols) >= 2:
            open_sum = sum(int(cells[r][c]["count"]) for c in col_keys if not cells[r][c]["suppressed"])
            residual = int(rt["count"]) - open_sum
            n_lt5 = sum(1 for c in sup_cols if cells[r][c]["display"] == "<5")
            n_comp = sum(1 for c in sup_cols if cells[r][c]["display"] == "supr.")
            min_sum = n_lt5 * 1 + n_comp * 5
            if residual <= min_sum or (n_comp == 0 and residual == 4 * n_lt5):
                leaks.append(f"row_bound_pinned:{r}(k={len(sup_cols)},min={min_sum})")
            else:
                for idx, c in enumerate(sup_cols):
                    if cells[r][c]["display"] != "<5":
                        continue
                    min_other = sum(1 if cells[r][oc]["display"] == "<5" else 5 for j, oc in enumerate(sup_cols) if j != idx)
                    max_other = sum(4 if cells[r][oc]["display"] == "<5" else residual for j, oc in enumerate(sup_cols) if j != idx)
                    lo_i = max(1, residual - max_other)
                    hi_i = min(4, residual - min_other)
                    if hi_i - lo_i < 2:
                        leaks.append(f"row_tight_interval:{r}/{c}(width={hi_i - lo_i + 1})")

    # 3. Column subtraction & mixed linear-bound attack
    for c in col_keys:
        attacks_tested += 1
        ct = col_totals[c]
        if ct["suppressed"] or ct["count"] is None:
            continue
        sup_rows = [r for r in row_keys if cells[r][c]["suppressed"]]
        if len(sup_rows) == 1:
            leaks.append(f"col_single_suppressed:{sup_rows[0]}/{c}")
        elif len(sup_rows) >= 2:
            open_sum = sum(int(cells[r][c]["count"]) for r in row_keys if not cells[r][c]["suppressed"])
            residual = int(ct["count"]) - open_sum
            n_lt5 = sum(1 for r in sup_rows if cells[r][c]["display"] == "<5")
            n_comp = sum(1 for r in sup_rows if cells[r][c]["display"] == "supr.")
            min_sum = n_lt5 * 1 + n_comp * 5
            if residual <= min_sum or (n_comp == 0 and residual == 4 * n_lt5):
                leaks.append(f"col_bound_pinned:{c}(k={len(sup_rows)},min={min_sum})")
            else:
                for idx, r in enumerate(sup_rows):
                    if cells[r][c]["display"] != "<5":
                        continue
                    min_other = sum(1 if cells[orow][c]["display"] == "<5" else 5 for j, orow in enumerate(sup_rows) if j != idx)
                    max_other = sum(4 if cells[orow][c]["display"] == "<5" else residual for j, orow in enumerate(sup_rows) if j != idx)
                    lo_i = max(1, residual - max_other)
                    hi_i = min(4, residual - min_other)
                    if hi_i - lo_i < 2:
                        leaks.append(f"col_tight_interval:{r}/{c}(width={hi_i - lo_i + 1})")

    return {"passed": len(leaks) == 0, "attacks_tested": attacks_tested, "leaks_found": leaks}


def run_niche_cross_matrix_attack(niche_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Verify shared col_totals AND interior column sums across matrices never leak a suppressed marginal."""
    leaks: List[str] = []
    matrices = ["year_x_age", "sex_x_age", "flow_x_age", "lt1_sub_strata"]
    suppressed_strata: Set[str] = set()
    for m_name in matrices:
        for stratum, cell in niche_dict[m_name]["col_totals"].items():
            if cell["suppressed"]:
                suppressed_strata.add(stratum)
    for m_name in matrices:
        mat = niche_dict[m_name]
        for stratum in suppressed_strata:
            if stratum in mat["col_totals"]:
                if not mat["col_totals"][stratum]["suppressed"]:
                    leaks.append(f"cross_matrix_marginal_leak:{m_name}.col_totals[{stratum}]")
                # Interior-to-marginal reconstruction check: if 0 interior cells are suppressed, summing them reveals col_total!
                sup_interior = sum(
                    1 for r in mat["row_keys"] if mat["cells"][r][stratum]["suppressed"]
                )
                if sup_interior == 0:
                    leaks.append(f"cross_matrix_interior_reconstruction:{m_name}.cells[*][{stratum}]")
    if "< 1 year" in suppressed_strata and not niche_dict["lt1_sub_strata"]["grand_total"]["suppressed"]:
        leaks.append("cross_matrix_marginal_leak:lt1_sub_strata.grand_total")
    return {"passed": len(leaks) == 0, "suppressed_strata": sorted(suppressed_strata), "leaks_found": leaks}


def _dedup_cohort(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    ordered = df.sort_values(by=["_bronze_competency", "DT_INTER", "N_AIH"], kind="mergesort")
    return ordered.drop_duplicates(subset=["N_AIH"], keep="first").copy()


def _build_niche_matrices(
    df: pd.DataFrame,
    structural_zero_years: Optional[Set[str]] = None,
) -> Dict[str, Any]:
    strata = list(PEDIATRIC_AGE_STRATA)
    years = [str(y) for y in range(2015, 2026)]

    comp_year = df["_bronze_competency"].astype(str).str.slice(0, 4)
    year_raw = {
        y: {s: int(((comp_year == y) & (df["FAIXA_ETARIA"] == s)).sum()) for s in strata}
        for y in years
    }
    year_mat = suppress_2d_matrix(year_raw, years, strata, structural_zero_rows=structural_zero_years)

    sexo_s = df["SEXO"].fillna("").astype(str).str.strip()
    sex_label = pd.Series("unknown", index=df.index)
    sex_label = sex_label.mask(sexo_s == "1", "male")
    sex_label = sex_label.mask(sexo_s.isin(["2", "3"]), "female")
    sex_keys = ["male", "female", "unknown"]
    sex_raw = {
        sk: {s: int(((sex_label == sk) & (df["FAIXA_ETARIA"] == s)).sum()) for s in strata}
        for sk in sex_keys
    }
    sex_mat = suppress_2d_matrix(sex_raw, sex_keys, strata)

    mres = df["MUNIC_RES"].fillna("").astype(str).str.strip()
    mmov = df["MUNIC_MOV"].fillna("").astype(str).str.strip()
    flow_label = pd.Series("different_municipality", index=df.index)
    flow_label = flow_label.mask(mres == mmov, "same_municipality")
    flow_keys = ["same_municipality", "different_municipality"]
    flow_raw = {
        fk: {s: int(((flow_label == fk) & (df["FAIXA_ETARIA"] == s)).sum()) for s in strata}
        for fk in flow_keys
    }
    flow_mat = suppress_2d_matrix(flow_raw, flow_keys, strata)

    # Sub-stratification of <1 year: neonatal (0-27d -> COD_IDADE=='2' & IDADE<=27) vs post-neonatal
    lt1 = df.loc[df["FAIXA_ETARIA"] == "< 1 year"]
    cod = lt1["COD_IDADE"].fillna("").astype(str).str.strip()
    idade_num = pd.to_numeric(lt1["IDADE"], errors="coerce").fillna(-1)
    neo_mask = (cod == "2") & (idade_num >= 0) & (idade_num <= 27)
    post_mask = ((cod == "2") & (idade_num > 27)) | (cod == "3") | ((cod == "4") & (idade_num == 0))
    other_lt1 = ~(neo_mask | post_mask)
    lt1_raw = {
        "neonatal_0_27d": {"< 1 year": int(neo_mask.sum())},
        "post_neonatal_28d_11m": {"< 1 year": int(post_mask.sum())},
        "other_lt1_unspecified": {"< 1 year": int(other_lt1.sum())},
    }
    lt1_keys = ["neonatal_0_27d", "post_neonatal_28d_11m", "other_lt1_unspecified"]
    lt1_mat = suppress_2d_matrix(lt1_raw, lt1_keys, ["< 1 year"])

    # Synchronize suppressed col_totals AND protect interior sums across all matrices in this niche (P0-B fix)
    specs = [
        ("year", year_raw, years, strata, structural_zero_years, year_mat),
        ("sex", sex_raw, sex_keys, strata, None, sex_mat),
        ("flow", flow_raw, flow_keys, strata, None, flow_mat),
        ("lt1", lt1_raw, lt1_keys, ["< 1 year"], None, lt1_mat),
    ]
    suppressed_strata: Set[str] = set()
    for _, _, _, _, _, mat in specs:
        for s, cell in mat["col_totals"].items():
            if cell["suppressed"]:
                suppressed_strata.add(s)

    rebuilt: Dict[str, Dict[str, Any]] = {}
    for name, raw_m, r_keys, c_keys, s_rows, mat in specs:
        forced: Set[Tuple[str, str]] = set()
        for s in suppressed_strata:
            if s not in c_keys:
                continue
            sup_in_col = [r for r in r_keys if mat["cells"][r][s]["suppressed"]]
            if len(sup_in_col) == 0:
                # Force-suppress smallest non-zero cells in column s (at least 2 if available) so interior sum cannot reveal col_total
                cands = sorted(
                    [(int(raw_m.get(r, {}).get(s, 0)), r) for r in r_keys if int(raw_m.get(r, {}).get(s, 0)) > 0],
                    key=lambda x: (x[0], x[1]),
                )
                for _, r_pick in cands[:2]:
                    forced.add((r_pick, s))
        rebuilt[name] = suppress_2d_matrix(raw_m, r_keys, c_keys, structural_zero_rows=s_rows, forced_suppressed=forced) if forced else mat

    year_mat, sex_mat, flow_mat, lt1_mat = rebuilt["year"], rebuilt["sex"], rebuilt["flow"], rebuilt["lt1"]
    all_mats = [year_mat, sex_mat, flow_mat, lt1_mat]
    for mat in all_mats:
        for s in suppressed_strata:
            if s in mat["col_totals"] and not mat["col_totals"][s]["suppressed"]:
                mat["col_totals"][s] = {
                    "count": None, "display": "supr.", "suppressed": True, "status": "complementary_suppressed"
                }
        sup_ct = [c for c in mat["col_keys"] if mat["col_totals"][c]["suppressed"]]
        if len(sup_ct) == 1 and len(mat["col_keys"]) > 1:
            cands = [
                (int(mat["col_totals"][c]["count"]), c)
                for c in mat["col_keys"]
                if not mat["col_totals"][c]["suppressed"] and int(mat["col_totals"][c]["count"]) >= 5
            ]
            if cands:
                cands.sort(key=lambda x: (x[0], x[1]))
                mat["col_totals"][cands[0][1]] = {
                    "count": None, "display": "supr.", "suppressed": True, "status": "complementary_suppressed"
                }
    if "< 1 year" in suppressed_strata:
        lt1_mat["grand_total"] = {
            "count": None, "display": "supr.", "suppressed": True, "status": "complementary_suppressed"
        }

    attacks = {
        "year_x_age": run_derivation_attack(year_mat),
        "sex_x_age": run_derivation_attack(sex_mat),
        "flow_x_age": run_derivation_attack(flow_mat),
        "lt1_sub_strata": run_derivation_attack(lt1_mat),
    }
    niche_out = {
        "year_x_age": year_mat,
        "sex_x_age": sex_mat,
        "flow_x_age": flow_mat,
        "lt1_sub_strata": lt1_mat,
        "derivation_attacks": attacks,
    }
    niche_out["cross_matrix_attack"] = run_niche_cross_matrix_attack(niche_out)
    return niche_out


def run_etapa2_age_matrices(
    bronze_parquet: Path | str = DEFAULT_BRONZE_PARQUET,
    out_path: Path | str = Path("data/studies/etapa2_age_matrices_2015_2025.json"),
) -> Dict[str, Any]:
    """Compute complete 2015-2025 age matrices for Studies A, B, and C + Bronze boundary audit."""
    pq_path = Path(bronze_parquet).as_posix()
    con = duckdb.connect(database=":memory:")

    # 1. Real-data boundary consistency check across all 1.98M Bronze rows
    boundary_sql = f"""
        SELECT
            COUNT(*) AS total_rows,
            SUM(CASE WHEN IDADE_ANOS < 0 OR IDADE_ANOS > 17 OR IDADE_ANOS IS NULL THEN 1 ELSE 0 END) AS out_of_bounds_rows,
            SUM(CASE WHEN FAIXA_ETARIA NOT IN ('< 1 year','1 to 4 years','5 to 9 years','10 to 14 years','15 to 17 years') THEN 1 ELSE 0 END) AS invalid_stratum_rows,
            SUM(CASE
                WHEN (IDADE_ANOS < 1 AND FAIXA_ETARIA != '< 1 year')
                  OR (IDADE_ANOS >= 1 AND IDADE_ANOS <= 4 AND FAIXA_ETARIA != '1 to 4 years')
                  OR (IDADE_ANOS >= 5 AND IDADE_ANOS <= 9 AND FAIXA_ETARIA != '5 to 9 years')
                  OR (IDADE_ANOS >= 10 AND IDADE_ANOS <= 14 AND FAIXA_ETARIA != '10 to 14 years')
                  OR (IDADE_ANOS >= 15 AND IDADE_ANOS <= 17 AND FAIXA_ETARIA != '15 to 17 years')
                THEN 1 ELSE 0 END) AS mismatched_stratum_rows
        FROM read_parquet('{pq_path}')
    """
    b_chk = con.execute(boundary_sql).fetchone()

    # Study A: Montes Claros 314330, F00-F99 in DIAG_PRINC (aligns with Study A protocol & Thoth Wave)
    a_df = con.execute(f"""
        SELECT N_AIH, MUNIC_RES, MUNIC_MOV, COD_IDADE, IDADE, FAIXA_ETARIA, SEXO, DT_INTER, _bronze_competency
        FROM read_parquet('{pq_path}')
        WHERE TRIM(COALESCE(MUNIC_RES, '')) = '314330'
          AND UPPER(TRIM(COALESCE(DIAG_PRINC, ''))) LIKE 'F%'
    """).df()

    # Study B: MG, T63.2 in DIAG_PRINC
    b_df = con.execute(f"""
        SELECT N_AIH, MUNIC_RES, MUNIC_MOV, COD_IDADE, IDADE, FAIXA_ETARIA, SEXO, DT_INTER, _bronze_competency
        FROM read_parquet('{pq_path}')
        WHERE UPPER(TRIM(COALESCE(DIAG_PRINC, ''))) LIKE 'T632%'
    """).df()

    # Study C: MG, B342/U071/U072 in DIAG_PRINC or DIAGSEC1..9
    c_codes = "('B342', 'U071', 'U072')"
    c_sec = " OR ".join(f"SUBSTR(UPPER(TRIM(COALESCE({c}, ''))), 1, 4) IN {c_codes}" for c in DIAGSEC_COLS)
    c_df = con.execute(f"""
        SELECT N_AIH, MUNIC_RES, MUNIC_MOV, COD_IDADE, IDADE, FAIXA_ETARIA, SEXO, DT_INTER, _bronze_competency
        FROM read_parquet('{pq_path}')
        WHERE SUBSTR(UPPER(TRIM(COALESCE(DIAG_PRINC, ''))), 1, 4) IN {c_codes} OR {c_sec}
    """).df()
    con.close()

    a_dedup = _dedup_cohort(a_df)
    b_dedup = _dedup_cohort(b_df)
    c_dedup = _dedup_cohort(c_df)

    result = {
        "bronze_boundary_audit": {
            "total_bronze_rows": int(b_chk[0]),
            "out_of_bounds_rows": int(b_chk[1]),
            "invalid_stratum_rows": int(b_chk[2]),
            "mismatched_stratum_rows": int(b_chk[3]),
        },
        "study_a_montes_claros_f00_f99": _build_niche_matrices(a_dedup),
        "study_b_mg_t632": _build_niche_matrices(b_dedup),
        "study_c_mg_covid19": _build_niche_matrices(
            c_dedup, structural_zero_years={"2015", "2016", "2017", "2018", "2019"}
        ),
    }

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_bytes((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return result
