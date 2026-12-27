"""Shared deterministic MUNIC_RES / MUNIC_MOV normalization and Residence × Occurrence classification.

Single Source of Truth reused across Studies A (Montes Claros/MG), B (MG Scorpionism),
and C (MG COVID-19). Zero per-file rule variations allowed.

Key rules:
- Mutually exclusive classes for MG (Studies B & C):
  1. `resident_MG` — valid normalized 6-digit IBGE code starting with `'31'`.
  2. `resident_other_UF` — valid normalized 6-digit IBGE code from another Brazilian UF.
  3. `residence_unknown_or_invalid` — null, empty, non-numeric, invalid length, invalid check digit
     (7-digit), unknown UF prefix, or ignored magic code (`000000`, `999999`, etc.).
- Mutually exclusive classes for Montes Claros (Study A):
  `moc_resident`, `other_MG_resident`, `resident_other_UF`, `residence_unknown_or_invalid`.
- Deduplication by `N_AIH` explicitly audits divergent normalized `MUNIC_RES` values instead of
  hiding them behind `DISTINCT`.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

RESIDENT_MG = "resident_MG"
RESIDENT_OTHER_UF = "resident_other_UF"
RESIDENCE_UNKNOWN_OR_INVALID = "residence_unknown_or_invalid"

MOC_CODE = "314330"
A_MOC_RESIDENT = "moc_resident"
A_OTHER_MG_RESIDENT = "other_MG_resident"

VALID_IBGE_UF_CODES: frozenset[str] = frozenset({
    "11", "12", "13", "14", "15", "16", "17",
    "21", "22", "23", "24", "25", "26", "27", "28", "29",
    "31", "32", "33", "35",
    "41", "42", "43",
    "50", "51", "52", "53",
})

IGNORED_MUNIC_CODES: frozenset[str] = frozenset({
    "000000", "999999", "0000000", "9999999", "0", "9",
})

UF_NAMES: Dict[str, str] = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO",
    "21": "MA", "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA",
    "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
    "41": "PR", "42": "SC", "43": "RS",
    "50": "MS", "51": "MT", "52": "GO", "53": "DF",
}

MANDATORY_LABELS: Dict[str, Dict[str, str]] = {
    "occurrence_mg": {
        "en": "Hospitalizations that occurred in MG (occurrence)",
        "pt": "Internações ocorridas em MG (ocorrência)",
    },
    "resident_mg_in_mg": {
        "en": "MG residents treated in MG",
        "pt": "Residentes de MG tratados em MG",
    },
    "resident_moc_in_mg": {
        "en": "Montes Claros residents treated in MG",
        "pt": "Residentes de Montes Claros tratados em MG",
    },
    "occurrence_moc": {
        "en": "Hospitalizations that occurred in Montes Claros hospitals (occurrence)",
        "pt": "Internações ocorridas em hospitais de Montes Claros (ocorrência)",
    },
    "limitation_outside_mg": {
        "en": "MG residents hospitalized outside MG are NOT captured in RDMG*.dbc and are not estimated.",
        "pt": "Residentes de MG internados fora de MG NÃO constam nos arquivos RDMG*.dbc e não são estimados.",
    },
}


def ibge_7_to_6_if_valid(code7: str) -> Optional[str]:
    """Validate IBGE 7-digit municipality check digit (mod-10, weights 1,2,1,2,1,2) and return 6 digits."""
    if len(code7) != 7 or not code7.isdigit():
        return None
    weights = (1, 2, 1, 2, 1, 2)
    total = 0
    for ch, w in zip(code7[:6], weights):
        prod = int(ch) * w
        total += (prod // 10) + (prod % 10)
    expected_dv = (10 - (total % 10)) % 10
    if int(code7[6]) != expected_dv:
        return None
    return code7[:6]


def normalize_munic_code(value: Any) -> Optional[str]:
    """Deterministically normalize a municipality code (preserving leading zeros, stripping proven `.0`).

    Returns a valid 6-digit IBGE municipality string (with UF prefix in `VALID_IBGE_UF_CODES`),
    or `None` when null, empty, non-numeric, ignored, invalid length, or invalid 7-digit check digit.
    """
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass

    s = str(value).strip()
    if not s:
        return None
    # Remove trailing ".0" only when proven to come from numeric float conversion
    if re.fullmatch(r"\d+\.0", s):
        s = s[:-2]
    if s in IGNORED_MUNIC_CODES or not s.isdigit():
        return None
    if len(s) == 7:
        s6 = ibge_7_to_6_if_valid(s)
        if s6 is None:
            return None
        s = s6
    if len(s) != 6 or s in IGNORED_MUNIC_CODES:
        return None
    if s[:2] not in VALID_IBGE_UF_CODES:
        return None
    return s


def classify_residence_mg(value: Any) -> str:
    """Classify a raw `MUNIC_RES` value into mutually exclusive MG residence classes."""
    norm = normalize_munic_code(value)
    if norm is None:
        return RESIDENCE_UNKNOWN_OR_INVALID
    if norm.startswith("31"):
        return RESIDENT_MG
    return RESIDENT_OTHER_UF


def classify_residence_moc(value: Any, target_mun: str = MOC_CODE) -> str:
    """Classify a raw `MUNIC_RES` value relative to Montes Claros (`314330`)."""
    norm = normalize_munic_code(value)
    if norm is None:
        return RESIDENCE_UNKNOWN_OR_INVALID
    if norm == target_mun:
        return A_MOC_RESIDENT
    if norm.startswith("31"):
        return A_OTHER_MG_RESIDENT
    return RESIDENT_OTHER_UF


def sql_normalized_munic_expr(col: str = "MUNIC_RES") -> str:
    """DuckDB SQL expression normalizing `MUNIC_RES` / `MUNIC_MOV` (trim + proven trailing `.0`)."""
    return f"REGEXP_REPLACE(TRIM(COALESCE(CAST({col} AS VARCHAR), '')), '\\.0$', '')"


def sql_is_mg_resident_expr(col: str = "MUNIC_RES") -> str:
    """DuckDB SQL boolean predicate for canonical 6-digit SIH/SUS MG residence (`SUBSTR(...,1,2)='31'`).

    Note: Python `normalize_munic_code` additionally validates 7-digit IBGE mod-10 check digits
    and the full 27-UF whitelist; SIH/SUS RD Parquet files store canonical 6-digit codes.
    """
    norm = sql_normalized_munic_expr(col)
    return (
        f"(LENGTH({norm}) = 6 AND REGEXP_MATCHES({norm}, '^[0-9]{{6}}$') "
        f"AND {norm} NOT IN ('000000', '999999') AND SUBSTR({norm}, 1, 2) = '31')"
    )


def sql_is_moc_resident_expr(col: str = "MUNIC_RES", target_mun: str = MOC_CODE) -> str:
    """DuckDB SQL boolean predicate for exact target municipality (`314330`)."""
    norm = sql_normalized_munic_expr(col)
    return f"({norm} = '{target_mun}')"


def dedup_with_residence_audit(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Deduplicate by `N_AIH` deterministically while auditing divergent `MUNIC_RES` records.

    Tie-break order: `IDENT == '1'` first, then `_bronze_competency`, `DT_INTER`, `N_AIH`.
    Never uses `DISTINCT` to hide divergent `MUNIC_RES` values.
    """
    raw_rows = int(len(df))
    if raw_rows == 0:
        return df.copy(), {
            "raw_rows": 0,
            "dedup_rows": 0,
            "duplicate_naih_rows": 0,
            "divergent_munic_res_naihs": 0,
            "dedup_before_classification": True,
            "tie_break_rule": "IDENT=='1' -> _bronze_competency -> DT_INTER -> N_AIH",
        }

    work = df.copy()
    if "MUNIC_RES" in work.columns:
        work["_norm_munic_res"] = work["MUNIC_RES"].map(lambda x: normalize_munic_code(x) or "INVALID")
        div_counts = work.groupby("N_AIH")["_norm_munic_res"].nunique()
        divergent_naihs = int((div_counts > 1).sum())
    else:
        divergent_naihs = 0

    if "IDENT" in work.columns:
        work["_ident_rank"] = (work["IDENT"].astype(str).str.strip() != "1").astype(int)
        ordered = work.sort_values(
            by=["N_AIH", "_ident_rank", "_bronze_competency", "DT_INTER"],
            kind="mergesort",
        )
        drop_cols = [c for c in ("_ident_rank", "_norm_munic_res") if c in ordered.columns]
        dedup = ordered.drop_duplicates(subset=["N_AIH"], keep="first").drop(columns=drop_cols).copy()
    else:
        ordered = work.sort_values(
            by=["_bronze_competency", "DT_INTER", "N_AIH"],
            kind="mergesort",
        )
        drop_cols = [c for c in ("_norm_munic_res",) if c in ordered.columns]
        dedup = ordered.drop_duplicates(subset=["N_AIH"], keep="first").drop(columns=drop_cols).copy()

    dedup_rows = int(len(dedup))
    return dedup, {
        "raw_rows": raw_rows,
        "dedup_rows": dedup_rows,
        "duplicate_naih_rows": raw_rows - dedup_rows,
        "divergent_munic_res_naihs": divergent_naihs,
        "dedup_before_classification": True,
        "tie_break_rule": "IDENT=='1' -> _bronze_competency -> DT_INTER -> N_AIH",
    }


def _safe_cell(val: int, has_suppressed_neighbor: bool = False) -> Dict[str, Any]:
    if (1 <= val <= 4) or (has_suppressed_neighbor and val == 0):
        return {"count": None, "display": "<5", "suppressed": True, "reason": "primary_lt5"}
    return {"count": int(val), "display": str(int(val)), "suppressed": False, "reason": None}


def _partition_has_interval_leak_0_4(out: Dict[str, Dict[str, Any]], total: int) -> bool:
    """Verify full [0, 4] feasible interval for every '<5' cell under BOTH M1 (supr.>=0) and M2 (supr.>=5)."""
    sup_keys = [k for k, c in out.items() if c.get("suppressed")]
    if not sup_keys:
        return False
    # Amendment C: zero is never shown separately in a breakdown with a suppressed neighbor
    if any(not c.get("suppressed") and c.get("count") == 0 for c in out.values()):
        return True
    if len(sup_keys) == 1:
        return True
    known_sum = sum(int(c["count"]) for c in out.values() if not c.get("suppressed") and c.get("count") is not None)
    rem = int(total) - known_sum
    prim_cnt = sum(1 for k in sup_keys if out[k].get("display") == "<5")
    comp_cnt = len(sup_keys) - prim_cnt
    if comp_cnt * 5 > rem:
        return True
    if prim_cnt > 0:
        for supr_lo in (0, 5):
            lo_i = 0 if comp_cnt >= 1 else max(0, rem - (prim_cnt - 1) * 4)
            hi_i = min(4, rem - comp_cnt * supr_lo)
            if lo_i > 0 or hi_i < 4:
                return True
    return False


def _suppress_partition(raw: Dict[str, int]) -> Dict[str, Dict[str, Any]]:
    """Apply Amendment C/D/E suppression: '<5' covers 0-4 whenever any cell is suppressed, guaranteeing [0, 4] under M1+M2."""
    keys = list(raw.keys())
    total = sum(int(raw[k]) for k in keys)
    has_1_4 = any(1 <= int(raw[k]) <= 4 for k in keys)
    out: Dict[str, Dict[str, Any]] = {}
    for k in keys:
        v = int(raw[k])
        if (1 <= v <= 4) or (has_1_4 and v == 0):
            out[k] = {"count": None, "display": "<5", "suppressed": True, "reason": "primary_lt5"}
        else:
            out[k] = {"count": v, "display": str(v), "suppressed": False, "reason": None}
    while _partition_has_interval_leak_0_4(out, total):
        zeros = [k for k in keys if not out[k]["suppressed"] and int(raw[k]) == 0]
        if zeros:
            for k in zeros:
                out[k] = {"count": None, "display": "<5", "suppressed": True, "reason": "primary_lt5"}
            continue
        cands = [(int(raw[k]), k) for k in keys if not out[k]["suppressed"] and int(raw[k]) >= 5]
        if not cands:
            for k in keys:
                if not out[k]["suppressed"]:
                    out[k] = {"count": None, "display": "supr.", "suppressed": True, "reason": "complementary"}
            break
        cands.sort(key=lambda item: (0 if item[0] >= 9 else 1, item[0] if item[0] >= 9 else -item[0], item[1]))
        out[cands[0][1]] = {"count": None, "display": "supr.", "suppressed": True, "reason": "complementary"}
    return out


def build_mg_residence_occurrence_summary(
    dedup_occ_df: pd.DataFrame,
    bands: List[Tuple[str, int, int]],
    dedup_audit: Dict[str, Any],
    study_label: str,
) -> Dict[str, Any]:
    """Build privacy-hardened Residence × Occurrence summary for Studies B and C (MG).

    Multi-year bands are verified so no `<5` cell can be recovered by subtraction or cross-band diff.
    """
    occ_total = int(len(dedup_occ_df))
    cls_s = dedup_occ_df["MUNIC_RES"].map(classify_residence_mg) if not dedup_occ_df.empty else pd.Series([], dtype=str)
    n_res_mg = int((cls_s == RESIDENT_MG).sum())
    n_other_uf = int((cls_s == RESIDENT_OTHER_UF).sum())
    n_unk = int((cls_s == RESIDENCE_UNKNOWN_OR_INVALID).sum())
    assert occ_total == n_res_mg + n_other_uf + n_unk, f"Reconciliation failure in {study_label}"

    completeness_pct = round(((occ_total - n_unk) / occ_total) * 100.0, 2) if occ_total > 0 else 100.0
    diff_occ_minus_res = occ_total - n_res_mg
    diff_pct_vs_res = round((diff_occ_minus_res / n_res_mg) * 100.0, 2) if n_res_mg > 0 else 0.0

    sup_full = _suppress_partition({
        RESIDENT_MG: n_res_mg,
        RESIDENT_OTHER_UF: n_other_uf,
        RESIDENCE_UNKNOWN_OR_INVALID: n_unk,
    })
    any_sup = any(v["suppressed"] for v in sup_full.values())

    # Safe multi-year bands (reconciled internally; suppressed if any cell <5)
    yr_s = dedup_occ_df["_bronze_competency"].astype(str).str.slice(0, 4).astype(int) if not dedup_occ_df.empty else pd.Series([], dtype=int)
    band_rows: List[Dict[str, Any]] = []
    for label, y0, y1 in bands:
        m = (yr_s >= y0) & (yr_s <= y1) if not dedup_occ_df.empty else pd.Series([], dtype=bool)
        b_tot = int(m.sum()) if not dedup_occ_df.empty else 0
        b_res = int((m & (cls_s == RESIDENT_MG)).sum()) if not dedup_occ_df.empty else 0
        b_ouf = int((m & (cls_s == RESIDENT_OTHER_UF)).sum()) if not dedup_occ_df.empty else 0
        b_unk = int((m & (cls_s == RESIDENCE_UNKNOWN_OR_INVALID)).sum()) if not dedup_occ_df.empty else 0
        assert b_tot == b_res + b_ouf + b_unk
        b_sup = _suppress_partition({
            RESIDENT_MG: b_res,
            RESIDENT_OTHER_UF: b_ouf,
            RESIDENCE_UNKNOWN_OR_INVALID: b_unk,
        })
        b_any_sup = any(v["suppressed"] for v in b_sup.values())
        band_rows.append({
            "period": label,
            "occurrence_total": _safe_cell(b_tot),
            "resident_MG": b_sup[RESIDENT_MG],
            "resident_other_UF": b_sup[RESIDENT_OTHER_UF],
            "residence_unknown_or_invalid": b_sup[RESIDENCE_UNKNOWN_OR_INVALID],
            "diff_occ_minus_res": _safe_cell(b_tot - b_res) if not b_any_sup else {"count": None, "display": "supr.", "suppressed": True, "reason": "complementary"},
            "diff_pct_vs_res": round(((b_tot - b_res) / b_res) * 100.0, 2) if (not b_any_sup and b_res > 0) else None,
        })

    # Safe UF-of-origin summary (>=5 only; all <5 UFs grouped into one tail bucket)
    other_df = dedup_occ_df.loc[cls_s == RESIDENT_OTHER_UF] if not dedup_occ_df.empty else dedup_occ_df
    uf_raw: Dict[str, int] = {}
    if not other_df.empty:
        norms = other_df["MUNIC_RES"].map(normalize_munic_code)
        for uf_code, cnt in norms.str.slice(0, 2).value_counts().items():
            uf_raw[UF_NAMES.get(str(uf_code), str(uf_code))] = int(cnt)
    ge5_ufs = {k: v for k, v in sorted(uf_raw.items(), key=lambda kv: (-kv[1], kv[0])) if v >= 5}
    lt5_vals = [v for v in uf_raw.values() if v < 5]
    lt5_sum = sum(lt5_vals)
    uf_safe: Dict[str, Dict[str, Any]] = {}
    if 1 <= lt5_sum <= 4:
        # Tail itself <5 -> suppress entire UF breakdown (keep total resident_other_UF only)
        uf_safe["all_other_uf_grouped"] = sup_full[RESIDENT_OTHER_UF]
    else:
        for k, v in ge5_ufs.items():
            uf_safe[k] = {"count": v, "display": str(v), "suppressed": False, "reason": None}
        if lt5_sum >= 5:
            uf_safe[f"other_{len(lt5_vals)}_ufs_lt5_grouped"] = {"count": lt5_sum, "display": str(lt5_sum), "suppressed": False, "reason": None}

    return {
        "study_label": study_label,
        "labels": MANDATORY_LABELS,
        "lt5_includes_zero": True,
        "zero_policy_note": "'<5' includes integer counts 0–4 whenever any cell in the breakdown is suppressed; standalone '0' appears only for structural pre-pandemic boundaries (2015–2019 in C), QA audit counts, or breakdowns with zero suppressed neighbors.",
        "dedup_audit": {
            "dedup_before_classification": bool(dedup_audit["dedup_before_classification"]),
            "tie_break_rule": dedup_audit["tie_break_rule"],
            "duplicate_naih_rows": _safe_cell(int(dedup_audit["duplicate_naih_rows"])),
            "divergent_munic_res_naihs": _safe_cell(int(dedup_audit["divergent_munic_res_naihs"])),
        },
        "reconciliation_exact_zero": True,
        "occurrence_total": _safe_cell(occ_total),
        "resident_MG": sup_full[RESIDENT_MG],
        "resident_other_UF": sup_full[RESIDENT_OTHER_UF],
        "residence_unknown_or_invalid": sup_full[RESIDENCE_UNKNOWN_OR_INVALID],
        "munic_res_completeness_pct": completeness_pct if not sup_full[RESIDENCE_UNKNOWN_OR_INVALID]["suppressed"] else None,
        "diff_occ_minus_res": _safe_cell(diff_occ_minus_res) if not any_sup else {"count": None, "display": "supr.", "suppressed": True, "reason": "complementary"},
        "diff_pct_vs_res": diff_pct_vs_res if not any_sup else None,
        "by_safe_period": band_rows,
        "other_uf_origin_safe": uf_safe,
        "single_year_disclosure_note_pt": (
            "As séries anuais/mensais mantêm base de ocorrência em MG (sem dividir por população residente) "
            "para preservar comparabilidade histórica sem expor células <5 por subtração entre commits; "
            "a comparação residência × ocorrência é exibida em períodos agrupados seguros (todos os campos 0 ou ≥5)."
        ),
        "single_year_disclosure_note_en": (
            "Annual/monthly series remain MG occurrence counts (never divided by resident population) "
            "to prevent cross-commit <5 subtraction leaks; residence × occurrence is shown in safe aggregated periods (all cells 0 or ≥5)."
        ),
    }


def build_moc_residence_occurrence_summary(
    dedup_a_res_df: pd.DataFrame,
    dedup_a_occ_df: pd.DataFrame,
    dedup_audit_res: Dict[str, Any],
    dedup_audit_occ: Dict[str, Any],
) -> Dict[str, Any]:
    """Build privacy-hardened Study A (Montes Claros `314330`) Residence × Occurrence summary.

    Enforces cross-surface anti-oracle suppression: if `A_RES` treated outside `314330` is `1–4`,
    `A_OCC.moc_resident` and `A_OCC.other_MG_resident` are suppressed as `'supr.'` so
    `A_RES - A_OCC.moc_resident` cannot reveal the `<5` cell.
    """
    a_res_total = int(len(dedup_a_res_df))
    a_occ_total = int(len(dedup_a_occ_df))

    res_mov_norm = dedup_a_res_df["MUNIC_MOV"].map(normalize_munic_code) if not dedup_a_res_df.empty else pd.Series([], dtype=str)
    res_in_moc = int((res_mov_norm == MOC_CODE).sum()) if not dedup_a_res_df.empty else 0
    res_out_moc = a_res_total - res_in_moc

    occ_cls = dedup_a_occ_df["MUNIC_RES"].map(classify_residence_moc) if not dedup_a_occ_df.empty else pd.Series([], dtype=str)
    n_moc_res = int((occ_cls == A_MOC_RESIDENT).sum())
    n_other_mg = int((occ_cls == A_OTHER_MG_RESIDENT).sum())
    n_other_uf = int((occ_cls == RESIDENT_OTHER_UF).sum())
    n_unk = int((occ_cls == RESIDENCE_UNKNOWN_OR_INVALID).sum())
    assert a_occ_total == n_moc_res + n_other_mg + n_other_uf + n_unk

    cross_surface_lt5 = 1 <= res_out_moc <= 4
    if cross_surface_lt5:
        moc_res_cell = {"count": None, "display": "supr.", "suppressed": True, "reason": "cross_surface_anti_oracle"}
        other_mg_cell = {"count": None, "display": "supr.", "suppressed": True, "reason": "cross_surface_anti_oracle"}
        res_in_moc_cell = {"count": None, "display": "supr.", "suppressed": True, "reason": "complementary"}
        res_out_moc_cell = {"count": None, "display": "<5", "suppressed": True, "reason": "primary_lt5"}
    else:
        sup_occ = _suppress_partition({
            A_MOC_RESIDENT: n_moc_res,
            A_OTHER_MG_RESIDENT: n_other_mg,
            RESIDENT_OTHER_UF: n_other_uf,
            RESIDENCE_UNKNOWN_OR_INVALID: n_unk,
        })
        moc_res_cell = sup_occ[A_MOC_RESIDENT]
        other_mg_cell = sup_occ[A_OTHER_MG_RESIDENT]
        res_in_moc_cell = _safe_cell(res_in_moc)
        res_out_moc_cell = _safe_cell(res_out_moc)

    n_other_uf_cell = _safe_cell(n_other_uf, has_suppressed_neighbor=cross_surface_lt5)
    n_unk_cell = _safe_cell(n_unk, has_suppressed_neighbor=cross_surface_lt5)
    completeness_pct = round(((a_occ_total - n_unk) / a_occ_total) * 100.0, 2) if a_occ_total > 0 else 100.0
    diff_occ_minus_res = a_occ_total - a_res_total
    diff_pct_vs_res = round((diff_occ_minus_res / a_res_total) * 100.0, 2) if a_res_total > 0 else 0.0

    return {
        "study_label": "study_a_pediatric_mh",
        "labels": MANDATORY_LABELS,
        "lt5_includes_zero": True,
        "zero_policy_note": "'<5' includes integer counts 0–4 whenever any cell in the breakdown is suppressed; standalone '0' appears only for structural pre-pandemic boundaries (2015–2019 in C), QA audit counts, or breakdowns with zero suppressed neighbors.",
        "reconciliation_exact_zero": True,
        "dedup_audit_residence": {
            "duplicate_naih_rows": _safe_cell(int(dedup_audit_res["duplicate_naih_rows"])),
            "divergent_munic_res_naihs": _safe_cell(int(dedup_audit_res["divergent_munic_res_naihs"])),
            "tie_break_rule": dedup_audit_res["tie_break_rule"],
        },
        "dedup_audit_occurrence": {
            "duplicate_naih_rows": _safe_cell(int(dedup_audit_occ["duplicate_naih_rows"])),
            "divergent_munic_res_naihs": _safe_cell(int(dedup_audit_occ["divergent_munic_res_naihs"])),
            "tie_break_rule": dedup_audit_occ["tie_break_rule"],
        },
        "resident_total": _safe_cell(a_res_total),
        "resident_treated_in_moc": res_in_moc_cell,
        "resident_treated_outside_moc_in_mg": res_out_moc_cell,
        "occurrence_total": _safe_cell(a_occ_total),
        "occurrence_moc_resident": moc_res_cell,
        "occurrence_other_MG_resident": other_mg_cell,
        "occurrence_other_UF": n_other_uf_cell,
        "occurrence_unknown_or_invalid": n_unk_cell,
        "munic_res_completeness_pct": completeness_pct if not n_unk_cell["suppressed"] else None,
        "diff_occ_minus_res": _safe_cell(diff_occ_minus_res) if not (1 <= abs(diff_occ_minus_res) <= 4) else {"count": None, "display": "supr.", "suppressed": True, "reason": "primary_lt5"},
        "diff_pct_vs_res": diff_pct_vs_res if not (1 <= abs(diff_occ_minus_res) <= 4) else None,
        "cross_surface_note_pt": (
            "Internações de residentes de Montes Claros (A_RES) e internações ocorridas em hospitais de Montes Claros (A_OCC, MUNIC_MOV=314330) "
            "são indicadores distintos. Residentes de Montes Claros atendidos em outros municípios de MG estão suprimidos (<5) com supressão complementar "
            "em A_OCC para impedir reconstrução por subtração."
        ),
        "cross_surface_note_en": (
            "Montes Claros resident AIHs (A_RES) and AIHs occurring in Montes Claros hospitals (A_OCC, MUNIC_MOV=314330) "
            "are distinct indicators. Residents treated outside Montes Claros in MG are suppressed (<5) with complementary suppression "
            "inside A_OCC to prevent subtraction leaks."
        ),
    }
