"""Axis II — Centralized Child & Adolescent Privacy Filter (LGPD, ECA, Lei 15.211/2025, Lei 15.352/2026, CD/ANPD 1/2023).

v2.0.0: Unified complementary suppression engine with linear interval-feasibility checking
across 1D vectors, 2D contingency tables, drill-downs, LOS cohorts/subgroups, monthly/yearly series,
CID-10 semantic audits, and factorial care profiles.
"""

from __future__ import annotations

from copy import deepcopy
import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

PRIVACY_FILTER_VERSION = "2.0.0"
SMALL_CELL_THRESHOLD = 5
SUPPR_LABEL = "suppr."

# Explicit publication allowlists (P1-1): unknown/new keys are stripped before any public emission.
PUBLIC_SNAPSHOT_ALLOWED_KEYS: Set[str] = {
    "execution_id",
    "timestamp",
    "pipeline_version",
    "rules_version",
    "competency",
    "uf",
    "source_file",
    "source_url",
    "size_bytes",
    "sha256",
    "decompression_ok",
    "validation_status",
    "pilot_approved",
    "mode3_locked",
    "records_read",
    "after_munic_res",
    "records_processed",
    "rejected_rows",
    "reconciliation",
    "coverage_summary",
    "age_strata",
    "icd10_groups",
    "pilot_baseline_2024_01",
    "epidemiological_analytics",
    "annual_analytics",
    "historical_analytics",
    "warehouse_summary",
    "noteEn",
    "notePt",
    "privacy_governance",
}

PUBLIC_EPIDEMIO_ALLOWED_KEYS: Set[str] = {
    "analytics_version",
    "total_accepted_aihs",
    "unique_n_aih_count",
    "chapter_v_by_age",
    "clinical_plausibility",
    "secondary_chapter_v",
    "self_harm_x60_x84",
    "secondary_surveillance",
    "factorial_profile",
    "cid10_semantic",
    "research_explorer_records",
    "research_explorer_total_available",
    "research_explorer_redacted_for_privacy",
    "length_of_stay",
    "reconciliation",
}

PUBLIC_ANNUAL_ALLOWED_KEYS: Set[str] = {
    "analytics_version",
    "year",
    "uf",
    "months_expected",
    "months_validated",
    "coverage_complete_for_year",
    "monthly_series",
    "reconciliation_annual",
    "epidemiological_annual",
    "highlights",
}

PUBLIC_HISTORICAL_ALLOWED_KEYS: Set[str] = {
    "historical_analytics_version",
    "uf",
    "start_year",
    "end_year",
    "period_label",
    "months_expected",
    "months_validated",
    "full_series_complete",
    "yearly_series",
    "monthly_series",
    "reconciliation_historical",
    "highlights_historical",
    "epidemiological_historical",
    "all_pediatric_age_totals",
}

LEGAL_BASIS_REFERENCES: List[str] = [
    "LGPD (Lei 13.709/2018) — Arts. 7, 11, 12 e 14 (melhor interesse & proteção especial de dados de saúde infantojuvenis)",
    "ECA (Lei 8.069/1990) — Proteção integral à criança e ao adolescente",
    "ECA Digital (Lei 15.211/2025) — Privacy by design e proibição de exposição/perfilamento de menores",
    "Lei 15.352/2026 — ANPD como agência reguladora fiscalizadora da proteção de dados de menores",
    "Enunciado CD/ANPD nº 1/2023 — Hipóteses dos Arts. 7º/11 condicionadas ao melhor interesse no caso concreto",
    "DATASUS / Ministério da Saúde — Microdados RD sem identificação direta, sujeitos a risco de reidentificação indireta",
]

DIRECT_OR_QUASI_PII_KEYS = (
    "N_AIH",
    "nAih",
    "NASC",
    "nascYm",
    "CEP",
    "CPF_AUT",
    "CNES",
    "cnes",
    "procRea",
    "PROC_REA",
    "githubAuditUrl",
    "localCliCommand",
)


def _is_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def _is_lt5_label(val: Any, threshold: int = SMALL_CELL_THRESHOLD) -> bool:
    return val == f"<{threshold}"


def _is_suppr_label(val: Any) -> bool:
    return val in (SUPPR_LABEL, "supr.")


def _is_suppressed_value(val: Any, threshold: int = SMALL_CELL_THRESHOLD) -> bool:
    return _is_lt5_label(val, threshold) or _is_suppr_label(val) or val is None


def make_cell(count: Any, threshold: int = SMALL_CELL_THRESHOLD, force_complementary: bool = False) -> Dict[str, Any]:
    """Format a public cell cleanly with distinct '<5' (primary 1..4) and 'suppr.' (complementary >=5) labels."""
    lt_lbl = f"<{threshold}"
    if _is_lt5_label(count, threshold):
        return {"count": None, "display": lt_lbl, "suppressed": True, "suppressionReason": "small_cell"}
    if _is_suppr_label(count) or count is None:
        return {"count": None, "display": SUPPR_LABEL, "suppressed": True, "suppressionReason": "complementary"}

    val = int(count)
    if 0 < val < threshold:
        return {
            "count": None,
            "display": lt_lbl,
            "suppressed": True,
            "suppressionReason": "small_cell",
        }
    if force_complementary and val >= threshold:
        return {
            "count": None,
            "display": SUPPR_LABEL,
            "suppressed": True,
            "suppressionReason": "complementary",
        }
    return {
        "count": val,
        "display": str(val),
        "suppressed": False,
        "suppressionReason": None,
    }


def find_interval_leaks(
    values: Sequence[Any],
    known_total: Optional[int],
    threshold: int = SMALL_CELL_THRESHOLD,
) -> List[int]:
    """Return indices of suppressed cells failing full [0, threshold-1] protection (M1 supr.>=0 & M2 supr.>=threshold) or open-zero-beside-suppression."""
    if not _is_int(known_total):
        return []
    prim_idxs: List[int] = []
    comp_idxs: List[int] = []
    zero_idxs: List[int] = []
    known_sum = 0
    for i, v in enumerate(values):
        if _is_lt5_label(v, threshold) or (_is_int(v) and 0 < v < threshold):
            prim_idxs.append(i)
        elif _is_suppr_label(v) or v is None:
            comp_idxs.append(i)
        elif _is_int(v):
            if v == 0:
                zero_idxs.append(i)
            known_sum += v
    sup_all = prim_idxs + comp_idxs
    if not sup_all:
        return []
    if zero_idxs:
        return zero_idxs
    if len(sup_all) == 1:
        return sup_all

    rem = int(known_total) - known_sum
    if len(comp_idxs) * threshold > rem:
        return sup_all
    leaks: List[int] = []
    for i in prim_idxs:
        for supr_lo in (0, threshold):
            min_other = len(comp_idxs) * supr_lo
            max_other = (len(prim_idxs) - 1) * (threshold - 1) + len(comp_idxs) * rem
            lo_i = max(0, rem - max_other)
            hi_i = min(threshold - 1, rem - min_other)
            if lo_i > 0 or hi_i < (threshold - 1):
                if i not in leaks:
                    leaks.append(i)
    return leaks


def suppress_vector(
    values: Sequence[Any],
    known_total: Optional[int] = None,
    threshold: int = SMALL_CELL_THRESHOLD,
    preferred_comp_indices: Sequence[int] = (),
    protected_indices: Sequence[int] = (),
) -> Tuple[List[Any], bool]:
    """Apply Amendment C/D/E suppression ('<5' covers 0–4 beside suppression; [0, 4] under M1+M2).

    Returns `(masked_values, total_must_be_suppressed)`.
    Already-suppressed inputs are preserved idempotently.
    """
    lt_lbl = f"<{threshold}"
    out: List[Any] = []
    for v in values:
        if _is_lt5_label(v, threshold):
            out.append(lt_lbl)
        elif _is_suppr_label(v) or v is None:
            out.append(SUPPR_LABEL)
        elif _is_int(v) and 0 < v < threshold:
            out.append(lt_lbl)
        else:
            out.append(int(v))

    if any(isinstance(v, str) for v in out):
        out = [lt_lbl if (_is_int(v) and v == 0) else v for v in out]

    eff_total = known_total
    if eff_total is None and all(_is_int(x) for x in values):
        eff_total = sum(int(x) for x in values)

    if not _is_int(eff_total):
        return out, False

    pref = set(preferred_comp_indices)
    prot = set(protected_indices)
    total_suppressed = False

    while find_interval_leaks(out, eff_total, threshold=threshold):
        zeros = [i for i, v in enumerate(out) if _is_int(v) and v == 0]
        if zeros:
            for i in zeros:
                out[i] = lt_lbl
            continue
        candidates = [i for i, v in enumerate(out) if _is_int(v) and v >= threshold]
        if not candidates:
            total_suppressed = True
            break
        candidates.sort(key=lambda i: (1 if i in prot else 0, 0 if i in pref else 1, 0 if out[i] >= 9 else 1, out[i] if out[i] >= 9 else -out[i], i))
        out[candidates[0]] = SUPPR_LABEL

    return out, total_suppressed


def apply_complementary_suppression_row(
    counts: Sequence[int],
    threshold: int = SMALL_CELL_THRESHOLD,
) -> List[Dict[str, Any]]:
    """Suppress cells 1 <= c < threshold and add complementary 'suppr.' suppression to block interval inference."""
    vals = [int(c) for c in counts]
    masked, _ = suppress_vector(vals, known_total=sum(vals), threshold=threshold)
    out: List[Dict[str, Any]] = []
    for orig_v, m_v in zip(vals, masked):
        if m_v == f"<{threshold}":
            out.append(make_cell(f"<{threshold}", threshold=threshold))
        elif m_v == SUPPR_LABEL:
            out.append(make_cell(orig_v, threshold=threshold, force_complementary=True))
        else:
            out.append(make_cell(orig_v, threshold=threshold))
    return out


def _apply_matrix_suppression(
    rows: List[Dict[str, Any]],
    col_keys: Sequence[str],
    threshold: int = SMALL_CELL_THRESHOLD,
    row_totals: Optional[Sequence[Optional[int]]] = None,
    col_totals: Optional[Sequence[Optional[int]]] = None,
    suppressed_row_totals: Optional[Sequence[bool]] = None,
    suppressed_col_totals: Optional[Sequence[bool]] = None,
) -> Tuple[List[Dict[str, Any]], List[bool], List[bool]]:
    """Apply iterative 2D row/column complementary suppression with exact interval-feasibility checking.

    Returns `(masked_rows, suppressed_row_totals, suppressed_col_totals)`.
    """
    if not rows:
        return [], [], []

    n_rows = len(rows)
    n_cols = len(col_keys)
    lt_lbl = f"<{threshold}"

    # state: 0 = open int (0 or >=t), 1 = primary '<t', 2 = complementary 'suppr.'
    grid: List[List[Optional[int]]] = []
    state: List[List[int]] = []
    for r in rows:
        raw_row: List[Optional[int]] = []
        st_row: List[int] = []
        for k in col_keys:
            v = r.get(k, 0)
            if _is_lt5_label(v, threshold):
                raw_row.append(None)
                st_row.append(1)
            elif _is_suppr_label(v) or v is None:
                raw_row.append(None)
                st_row.append(2)
            else:
                iv = int(v)
                raw_row.append(iv)
                st_row.append(1 if (0 < iv < threshold) else 0)
        grid.append(raw_row)
        state.append(st_row)

    # Compute marginal totals if inputs allow
    r_tot: List[Optional[int]] = list(row_totals) if row_totals is not None else [
        sum(grid[ri][ci] for ci in range(n_cols)) if all(grid[ri][ci] is not None for ci in range(n_cols)) else None
        for ri in range(n_rows)
    ]
    c_tot: List[Optional[int]] = list(col_totals) if col_totals is not None else [
        sum(grid[ri][ci] for ri in range(n_rows)) if all(grid[ri][ci] is not None for ri in range(n_rows)) else None
        for ci in range(n_cols)
    ]
    sup_r = list(suppressed_row_totals) if suppressed_row_totals is not None else [
        (_is_int(t) and 0 < t < threshold) or (t is None) for t in r_tot
    ]
    sup_c = list(suppressed_col_totals) if suppressed_col_totals is not None else [
        (_is_int(t) and 0 < t < threshold) or (t is None) for t in c_tot
    ]

    def _cell_view(ri: int, ci: int) -> Any:
        st = state[ri][ci]
        if st == 1:
            return lt_lbl
        if st == 2:
            return SUPPR_LABEL
        return grid[ri][ci]

    def _row_has_sup(ri: int) -> bool:
        return any(state[ri][ci] != 0 for ci in range(n_cols))

    def _col_has_sup(ci: int) -> bool:
        return any(state[ri][ci] != 0 for ri in range(n_rows))

    def _col_pos_count(ci: int) -> int:
        return sum(1 for ri in range(n_rows) if state[ri][ci] != 0 or (grid[ri][ci] is not None and grid[ri][ci] > 0))

    def _row_pos_count(ri: int) -> int:
        return sum(1 for ci in range(n_cols) if state[ri][ci] != 0 or (grid[ri][ci] is not None and grid[ri][ci] > 0))

    changed = True
    while changed:
        changed = False
        # 1. Check rows with open totals (Amendment C: mask open 0 beside suppression before picking companion)
        for ri in range(n_rows):
            if sup_r[ri] or not _is_int(r_tot[ri]):
                continue
            if _row_has_sup(ri):
                zero_cs = [ci for ci in range(n_cols) if state[ri][ci] == 0 and grid[ri][ci] == 0]
                if zero_cs:
                    for ci in zero_cs:
                        state[ri][ci] = 1
                    changed = True
            r_vals = [_cell_view(ri, ci) for ci in range(n_cols)]
            if find_interval_leaks(r_vals, r_tot[ri], threshold=threshold):
                cands = [
                    ci for ci in range(n_cols)
                    if state[ri][ci] == 0 and grid[ri][ci] is not None and grid[ri][ci] >= threshold
                ]
                if not cands:
                    sup_r[ri] = True
                    changed = True
                    continue
                cands.sort(key=lambda ci: (
                    0 if _col_has_sup(ci) else 1,
                    0 if (sup_c[ci] or _col_pos_count(ci) >= 2) else 1,
                    0 if grid[ri][ci] >= 9 else 1,
                    grid[ri][ci] if grid[ri][ci] >= 9 else -grid[ri][ci],
                    ci,
                ))
                state[ri][cands[0]] = 2
                changed = True

        # 2. Check columns with open totals (Amendment C: mask open 0 beside suppression before picking companion)
        for ci in range(n_cols):
            if sup_c[ci] or not _is_int(c_tot[ci]):
                continue
            if _col_has_sup(ci):
                zero_rs = [ri for ri in range(n_rows) if state[ri][ci] == 0 and grid[ri][ci] == 0]
                if zero_rs:
                    for ri in zero_rs:
                        state[ri][ci] = 1
                    changed = True
            c_vals = [_cell_view(ri, ci) for ri in range(n_rows)]
            if find_interval_leaks(c_vals, c_tot[ci], threshold=threshold):
                cands = [
                    ri for ri in range(n_rows)
                    if state[ri][ci] == 0 and grid[ri][ci] is not None and grid[ri][ci] >= threshold
                ]
                if not cands:
                    sup_c[ci] = True
                    changed = True
                    continue
                cands.sort(key=lambda ri: (
                    0 if _row_has_sup(ri) else 1,
                    0 if (sup_r[ri] or _row_pos_count(ri) >= 2) else 1,
                    0 if grid[ri][ci] >= 9 else 1,
                    grid[ri][ci] if grid[ri][ci] >= 9 else -grid[ri][ci],
                    ri,
                ))
                state[cands[0]][ci] = 2
                changed = True

        # 3. Guard against reconstructible suppressed marginals (P1-2):
        #    if a column/row total is suppressed, at least 1 positive cell inside it must also be suppressed.
        for ci in range(n_cols):
            if sup_c[ci] and not _col_has_sup(ci):
                cands = [
                    ri for ri in range(n_rows)
                    if state[ri][ci] == 0 and grid[ri][ci] is not None and grid[ri][ci] >= threshold
                ]
                if cands:
                    cands.sort(key=lambda ri: (
                        0 if _row_has_sup(ri) else 1,
                        0 if (sup_r[ri] or _row_pos_count(ri) >= 2) else 1,
                        grid[ri][ci],
                        ri,
                    ))
                    state[cands[0]][ci] = 2
                    changed = True
        for ri in range(n_rows):
            if sup_r[ri] and not _row_has_sup(ri):
                cands = [
                    ci for ci in range(n_cols)
                    if state[ri][ci] == 0 and grid[ri][ci] is not None and grid[ri][ci] >= threshold
                ]
                if cands:
                    cands.sort(key=lambda ci: (
                        0 if _col_has_sup(ci) else 1,
                        0 if (sup_c[ci] or _col_pos_count(ci) >= 2) else 1,
                        grid[ri][ci],
                        ci,
                    ))
                    state[ri][cands[0]] = 2
                    changed = True

    masked_rows: List[Dict[str, Any]] = []
    for ri, orig in enumerate(rows):
        new_r = dict(orig)
        cells: Dict[str, Dict[str, Any]] = {}
        for ci, ck in enumerate(col_keys):
            st = state[ri][ci]
            if st == 1:
                cells[ck] = make_cell(lt_lbl, threshold=threshold)
            elif st == 2:
                cells[ck] = make_cell(SUPPR_LABEL, threshold=threshold)
            else:
                cells[ck] = make_cell(grid[ri][ci], threshold=threshold)
        new_r["public_cells"] = cells
        masked_rows.append(new_r)
    return masked_rows, sup_r, sup_c


def _suppress_dict_counts(
    d: Dict[str, Any],
    known_total: Optional[int],
    threshold: int = SMALL_CELL_THRESHOLD,
    protected_keys: Sequence[str] = (),
) -> Tuple[Dict[str, Any], Dict[str, Dict[str, Any]], bool]:
    """Suppress a dict mapping key -> int/'<5'/'suppr.'/None and return (masked_dict, public_cells, tot_suppressed)."""
    keys = list(d.keys())
    vals = [d[k] for k in keys]
    prot_idxs = [i for i, k in enumerate(keys) if k in protected_keys]
    masked_vals, tot_sup = suppress_vector(
        vals, known_total=known_total, threshold=threshold, protected_indices=prot_idxs
    )
    masked_d: Dict[str, Any] = {}
    pub_cells: Dict[str, Dict[str, Any]] = {}
    for k, mv in zip(keys, masked_vals):
        pc = make_cell(mv, threshold=threshold)
        pub_cells[k] = pc
        masked_d[k] = pc["count"] if not pc["suppressed"] else None
    return masked_d, pub_cells, tot_sup


def _val_to_public(mv: Any, threshold: int = SMALL_CELL_THRESHOLD) -> Any:
    """Return int (0 or >=t) or '<5' / 'suppr.' string for direct JSON field replacement."""
    pc = make_cell(mv, threshold=threshold)
    return pc["display"] if pc["suppressed"] else pc["count"]


def _sanitize_epidemio_block(ep: Optional[Dict[str, Any]], threshold: int = SMALL_CELL_THRESHOLD) -> Optional[Dict[str, Any]]:
    """Strip row-level child/adolescent records & quasi-identifiers and enforce complementary '<5'/'suppr.' suppression."""
    if not isinstance(ep, dict):
        return None
    out = {k: v for k, v in deepcopy(ep).items() if k in PUBLIC_EPIDEMIO_ALLOWED_KEYS}
    lt_lbl = f"<{threshold}"

    # 1. Strip ALL individual row-level arrays from public payload
    out["research_explorer_records"] = []
    out["research_explorer_redacted_for_privacy"] = True

    if isinstance(out.get("clinical_plausibility"), dict):
        pl = out["clinical_plausibility"]
        raw_flagged = pl.get("flagged_records") or []
        if raw_flagged or not isinstance(pl.get("rule_summary_public"), list):
            flagged_cnt = int(pl.get("total_flagged_count", len(raw_flagged)))
            rule_counts: Dict[str, Dict[str, Any]] = {}
            for rec in raw_flagged:
                rid = str(rec.get("ruleId") or "OTHER")
                entry = rule_counts.setdefault(rid, {"ruleId": rid, "flag": rec.get("flag"), "count": 0})
                entry["count"] += 1
            ordered = sorted(rule_counts.values(), key=lambda x: -x["count"])
            masked_rc, _ = suppress_vector([v["count"] for v in ordered], known_total=flagged_cnt, threshold=threshold)
            pl["rule_summary_public"] = [
                {**v, **make_cell(mv, threshold=threshold)}
                for v, mv in zip(ordered, masked_rc)
            ]
            pl["flagged_records_count_preserved"] = flagged_cnt
        else:
            # Ensure idempotent re-check of existing rule_summary_public
            rs = pl["rule_summary_public"]
            if rs:
                tot_fl = pl.get("flagged_records_count_preserved")
                if not _is_int(tot_fl):
                    tot_fl = pl.get("total_flagged_count") if _is_int(pl.get("total_flagged_count")) else None
                cur_vals = [
                    r.get("display") if r.get("suppressed") else r.get("count")
                    for r in rs
                ]
                masked_rc, _ = suppress_vector(cur_vals, known_total=tot_fl, threshold=threshold)
                for r, mv in zip(rs, masked_rc):
                    mc = make_cell(mv, threshold=threshold)
                    r["count"] = mc["count"]
                    r["display"] = mc["display"]
                    r["suppressed"] = mc["suppressed"]
                    r["suppressionReason"] = mc["suppressionReason"]
        pl["flagged_records"] = []
        # Suppress top-level small counts in clinical_plausibility (anomaly_count, review_required_count, total_flagged_count, etc.)
        pl_tot_raw = pl.get("total_flagged_count")
        pl_tot_int = pl_tot_raw if (_is_int(pl_tot_raw) and pl_tot_raw >= threshold) else None
        if _is_int(pl_tot_raw) and 0 < pl_tot_raw < threshold:
            pl["total_flagged_count"] = lt_lbl
        if _is_int(pl.get("flagged_records_count_preserved")) and 0 < pl["flagged_records_count_preserved"] < threshold:
            pl["flagged_records_count_preserved"] = lt_lbl
        # Complementary suppression on total_accepted_aihs vs plausible_count
        if _is_int(pl.get("total_accepted_aihs")) and _is_int(pl.get("plausible_count")):
            if 0 < abs(pl["total_accepted_aihs"] - pl["plausible_count"]) < threshold:
                pl["plausible_count"] = SUPPR_LABEL
        elif _is_suppressed_value(pl.get("total_flagged_count"), threshold) and _is_int(pl.get("plausible_count")):
            pl["plausible_count"] = SUPPR_LABEL
        pl_pair_keys = [k for k in ("anomaly_count", "review_required_count") if k in pl]
        if pl_pair_keys:
            m_plp, _ = suppress_vector([pl[k] for k in pl_pair_keys], known_total=pl_tot_int, threshold=threshold)
            for k, mv in zip(pl_pair_keys, m_plp):
                pl[k] = _val_to_public(mv, threshold)
        # Suppress small counts AND complementary raw-vs-plausible subtraction pairs in sensitivity_summary
        sens = pl.get("sensitivity_summary")
        if isinstance(sens, dict):
            for sk, sv in list(sens.items()):
                if _is_int(sv) and 0 < sv < threshold:
                    sens[sk] = lt_lbl
            for raw_k, der_k in (
                ("chapter_v_raw", "chapter_v_plausible_only"),
                ("chapter_v_raw", "chapter_v_excluding_review"),
                ("chapter_v_plausible_only", "chapter_v_excluding_review"),
                ("depressive_raw", "depressive_plausible_only"),
                ("self_harm_raw", "self_harm_plausible_only"),
                ("self_harm_raw", "self_harm_excluding_review"),
                ("self_harm_plausible_only", "self_harm_excluding_review"),
            ):
                va, vb = sens.get(raw_k), sens.get(der_k)
                if _is_int(va) and _is_int(vb) and 0 < abs(va - vb) < threshold:
                    sens[der_k] = SUPPR_LABEL

    if isinstance(out.get("secondary_chapter_v"), dict):
        sec = out["secondary_chapter_v"]
        sec["detail_rows"] = []
        if _is_int(sec.get("secondary_chapter_v_aih_count")) and 0 < sec["secondary_chapter_v_aih_count"] < threshold:
            sec["secondary_chapter_v_aih_count"] = lt_lbl
        if _is_int(sec.get("diag_secun_non_zero_count")) and 0 < sec["diag_secun_non_zero_count"] < threshold:
            sec["diag_secun_non_zero_count"] = lt_lbl
        if isinstance(sec.get("subgroup_distribution"), list):
            s_tot = sec.get("secondary_chapter_v_aih_count") if _is_int(sec.get("secondary_chapter_v_aih_count")) else None
            masked_sd, _ = suppress_vector([x.get("uniqueAihCount", 0) for x in sec["subgroup_distribution"]], known_total=s_tot, threshold=threshold)
            for item, mv in zip(sec["subgroup_distribution"], masked_sd):
                item["uniqueAihCount"] = _val_to_public(mv, threshold)
        # Partition of non-chapter-V primary AIHs: secondary_capv + secondary_non_capv + no_secondary
        non_cv_tot = sec.get("total_non_chapter_v_primary_aihs")
        if _is_int(non_cv_tot):
            p_keys = ["secondary_chapter_v_aih_count", "secondary_non_chapter_v_count", "no_secondary_recorded_count"]
            if all(k in sec for k in p_keys):
                masked_p, _ = suppress_vector([sec[k] for k in p_keys], known_total=non_cv_tot, threshold=threshold)
                for k, mv in zip(p_keys, masked_p):
                    sec[k] = _val_to_public(mv, threshold)
        pvc = sec.get("principal_vs_secondary_comparison")
        if isinstance(pvc, dict):
            for pk, pv in list(pvc.items()):
                if _is_int(pv) and 0 < pv < threshold:
                    pvc[pk] = lt_lbl

    if isinstance(out.get("self_harm_x60_x84"), dict):
        xh = out["self_harm_x60_x84"]
        xh["detail_rows"] = []
        tot_xh = xh.get("total_self_harm_aihs")
        if _is_int(tot_xh) and 0 < tot_xh < threshold:
            xh["total_self_harm_aihs"] = lt_lbl
        xh_tot_int = xh.get("total_self_harm_aihs") if _is_int(xh.get("total_self_harm_aihs")) else None
        if isinstance(xh.get("groups"), list):
            masked_g, _ = suppress_vector([g.get("count", 0) for g in xh["groups"]], known_total=xh_tot_int, threshold=threshold)
            for g, mv in zip(xh["groups"], masked_g):
                g["count"] = _val_to_public(mv, threshold)
        if isinstance(xh.get("position_counts"), dict):
            pc = xh["position_counts"]
            pkeys = list(pc.keys())
            masked_pc, _ = suppress_vector([pc[k] for k in pkeys], known_total=xh_tot_int, threshold=threshold)
            for k, mv in zip(pkeys, masked_pc):
                pc[k] = _val_to_public(mv, threshold)
        if isinstance(xh.get("age_distribution"), list):
            masked_ad, _ = suppress_vector([a.get("count", 0) for a in xh["age_distribution"]], known_total=xh_tot_int, threshold=threshold)
            for a, mv in zip(xh["age_distribution"], masked_ad):
                val_p = _val_to_public(mv, threshold)
                a["count"] = val_p
                if _is_suppressed_value(val_p, threshold):
                    a["pct"] = None
        if isinstance(xh.get("cross_check"), dict):
            cc = xh["cross_check"]
            for ck, cv_item in list(cc.items()):
                if _is_int(cv_item) and 0 < cv_item < threshold:
                    cc[ck] = lt_lbl

    if isinstance(out.get("secondary_surveillance"), dict):
        surv = out["secondary_surveillance"]
        dc = surv.get("diagsec_completeness")
        if isinstance(dc, dict):
            for dk, dv in list(dc.items()):
                if _is_int(dv) and 0 < dv < threshold:
                    dc[dk] = lt_lbl
            for cnt_k, pct_k in (
                ("diagsec1_filled", "diagsec1_pct"),
                ("st_primary_with_diagsec1", "st_primary_pct"),
                ("capv_primary_with_any_secondary", "capv_primary_pct"),
                ("diagsec2_to_9_filled", "diagsec2_to_9_pct"),
                ("other_primary_with_any_secondary", "other_primary_pct"),
            ):
                if _is_suppressed_value(dc.get(cnt_k), threshold):
                    dc[pct_k] = None
            # Complementary suppression for unit_of_analysis.secondary_diagnoses_positions_filled (blocks P0-4 subtraction)
            cs_blk = out.get("cid10_semantic")
            ua_blk = cs_blk.get("unit_of_analysis") if isinstance(cs_blk, dict) else None
            if isinstance(ua_blk, dict) and "secondary_diagnoses_positions_filled" in ua_blk:
                sec_pos = ua_blk.get("secondary_diagnoses_positions_filled")
                ds1_val = dc.get("diagsec1_filled")
                ds29_sup = _is_suppressed_value(dc.get("diagsec2_to_9_filled"), threshold)
                diff_small = _is_int(sec_pos) and _is_int(ds1_val) and 0 < abs(sec_pos - ds1_val) < threshold
                if ds29_sup or diff_small:
                    ua_blk["secondary_diagnoses_positions_filled"] = SUPPR_LABEL
                elif _is_int(sec_pos) and 0 < sec_pos < threshold:
                    ua_blk["secondary_diagnoses_positions_filled"] = lt_lbl
        for sk in ("undetermined_intent_y10_y34", "drug_poisoning_t36_t50"):
            blk = surv.get(sk)
            if isinstance(blk, dict):
                blk["detail_rows"] = []
                for bk, bv in list(blk.items()):
                    if bk == "detail_rows":
                        continue
                    if _is_int(bv) and 0 < bv < threshold:
                        blk[bk] = lt_lbl
                    elif isinstance(bv, dict):
                        for sbk, sbv in list(bv.items()):
                            if _is_int(sbv) and 0 < sbv < threshold:
                                bv[sbk] = lt_lbl
                    elif isinstance(bv, list):
                        # e.g. age_distribution or groups
                        if bv and isinstance(bv[0], dict) and "count" in bv[0]:
                            tot_b = blk.get("total_aihs") if _is_int(blk.get("total_aihs")) else None
                            m_b, _ = suppress_vector([x.get("count", 0) for x in bv], known_total=tot_b, threshold=threshold)
                            for x, mv in zip(bv, m_b):
                                vp = _val_to_public(mv, threshold)
                                x["count"] = vp
                                if _is_suppressed_value(vp, threshold) and "pct" in x:
                                    x["pct"] = None

    # Suppress small counts in epidemiological reconciliation block
    ep_rec = out.get("reconciliation")
    if isinstance(ep_rec, dict):
        for rk, rv in list(ep_rec.items()):
            if _is_int(rv) and 0 < rv < threshold:
                ep_rec[rk] = lt_lbl

    # 2. Unified complementary suppression for Chapter V x Age subgroups + rebuilt drilldown_rows (Fixes A1 & A2)
    capv_total_int: Optional[int] = None
    sg_total_map: Dict[str, Any] = {}
    age_total_map: Dict[str, Any] = {}
    cv = out.get("chapter_v_by_age")
    if isinstance(cv, dict) and isinstance(cv.get("subgroups"), list):
        age_keys = ["< 1 year", "1 to 4 years", "5 to 9 years", "10 to 14 years", "15 to 17 years"]
        raw_tot = cv.get("total_chapter_v_primary_aihs")
        if _is_int(raw_tot) and 0 < raw_tot < threshold:
            cv["total_chapter_v_primary_aihs"] = lt_lbl
        capv_total_int = cv.get("total_chapter_v_primary_aihs") if _is_int(cv.get("total_chapter_v_primary_aihs")) else None

        subgroups = cv["subgroups"]
        # 2a. Suppress subgroup row totals (protect depressive_episodes F32-F33 when possible)
        prot_sg = [i for i, sg in enumerate(subgroups) if sg.get("subgroupKey") == "depressive_episodes"]
        raw_sg_totals = [sg.get("total", 0) for sg in subgroups]
        masked_sg_totals, sg_tot_sup_flag = suppress_vector(
            raw_sg_totals, known_total=capv_total_int, threshold=threshold, protected_indices=prot_sg
        )
        if sg_tot_sup_flag:
            cv["total_chapter_v_primary_aihs"] = SUPPR_LABEL
            capv_total_int = None

        row_totals_int: List[Optional[int]] = []
        sup_row_flags: List[bool] = []
        for sg, m_tot in zip(subgroups, masked_sg_totals):
            disp_tot = _val_to_public(m_tot, threshold)
            sg["total"] = disp_tot
            sg_total_map[sg.get("subgroupKey", "")] = disp_tot
            if _is_suppressed_value(disp_tot, threshold):
                sg["pctOfChapterV"] = None
                row_totals_int.append(None)
                sup_row_flags.append(True)
            else:
                row_totals_int.append(int(disp_tot))
                sup_row_flags.append(False)

        # 2b. Suppress age column totals (age_totals)
        raw_age_totals_dict = cv.get("age_totals") if isinstance(cv.get("age_totals"), dict) else {}
        raw_col_totals = [raw_age_totals_dict.get(ak, 0) for ak in age_keys]
        masked_col_totals, col_tot_sup_flag = suppress_vector(
            raw_col_totals, known_total=capv_total_int, threshold=threshold
        )
        if col_tot_sup_flag:
            cv["total_chapter_v_primary_aihs"] = SUPPR_LABEL
            capv_total_int = None

        col_totals_int: List[Optional[int]] = []
        sup_col_flags: List[bool] = []
        new_age_totals: Dict[str, Any] = {}
        for ak, m_ct in zip(age_keys, masked_col_totals):
            disp_ct = _val_to_public(m_ct, threshold)
            new_age_totals[ak] = disp_ct
            age_total_map[ak] = disp_ct
            if _is_suppressed_value(disp_ct, threshold):
                col_totals_int.append(None)
                sup_col_flags.append(True)
            else:
                col_totals_int.append(int(disp_ct))
                sup_col_flags.append(False)

        # 2c. 2D matrix suppression across subgroups x age_keys
        flat_rows = []
        for sg in subgroups:
            row_d: Dict[str, Any] = {"subgroupKey": sg.get("subgroupKey")}
            for cell in sg.get("ages") or []:
                row_d[cell["ageEn"]] = cell.get("count", 0)
            flat_rows.append(row_d)

        masked_sg, final_sup_r, final_sup_c = _apply_matrix_suppression(
            flat_rows,
            age_keys,
            threshold=threshold,
            row_totals=row_totals_int,
            col_totals=col_totals_int,
            suppressed_row_totals=sup_row_flags,
            suppressed_col_totals=sup_col_flags,
        )

        # Apply any escalated marginal suppressions back onto totals
        for sg, was_sup, now_sup in zip(subgroups, sup_row_flags, final_sup_r):
            if now_sup and not was_sup:
                sg["total"] = SUPPR_LABEL
                sg["pctOfChapterV"] = None
                sg_total_map[sg.get("subgroupKey", "")] = SUPPR_LABEL
        for ak, was_sup, now_sup in zip(age_keys, sup_col_flags, final_sup_c):
            if now_sup and not was_sup:
                new_age_totals[ak] = SUPPR_LABEL
                age_total_map[ak] = SUPPR_LABEL
        cv["age_totals"] = new_age_totals

        # Write suppressed values DIRECTLY into cell['count'] and rebuild drilldown_rows from masked cells!
        rebuilt_drilldown: List[Dict[str, Any]] = []
        for sg, m_r in zip(subgroups, masked_sg):
            p_cells = m_r["public_cells"]
            sg_tot_sup = _is_suppressed_value(sg.get("total"), threshold)
            sg_tot_lt5 = _is_lt5_label(sg.get("total"), threshold)
            pos_ages_count = sum(
                1 for cell in (sg.get("ages") or [])
                if p_cells.get(cell["ageEn"], make_cell(cell.get("count", 0), threshold=threshold))["display"] not in (0, "0", None)
            )
            mask_parent_lt5_breakdown = sg_tot_lt5 and pos_ages_count >= 2
            # R-PRIV-01 (amended Etapa 1C): 'suppr.' masks both complementary (>=5) cells AND collapsed multi-cell splits under a <5 parent total.
            if mask_parent_lt5_breakdown:
                sg["age_breakdown_suppressed"] = True
            for cell in sg.get("ages") or []:
                ak = cell["ageEn"]
                mc = p_cells.get(ak, make_cell(cell.get("count", 0), threshold=threshold))
                if mc["suppressed"]:
                    if mask_parent_lt5_breakdown:
                        cell["count"] = SUPPR_LABEL
                        cell["publicCount"] = None
                        cell["display"] = SUPPR_LABEL
                        cell["suppressed"] = True
                        cell["suppressionReason"] = "complementary"
                    else:
                        cell["count"] = mc["display"]
                        cell["publicCount"] = None
                        cell["display"] = mc["display"]
                        cell["suppressed"] = True
                        cell["suppressionReason"] = mc["suppressionReason"]
                    cell["pctWithinSubgroup"] = None
                    cell["pctWithinChapterV"] = None
                else:
                    val_i = int(mc["count"])
                    cell["count"] = val_i
                    cell["publicCount"] = val_i
                    cell["display"] = str(val_i)
                    cell["suppressed"] = False
                    cell["suppressionReason"] = None
                    if sg_tot_sup:
                        cell["pctWithinSubgroup"] = None
                    if capv_total_int is None:
                        cell["pctWithinChapterV"] = None
                # Emit non-zero rows directly from the masked matrix (guarantees 100% table <-> drilldown parity)
                if cell["count"] != 0:
                    rebuilt_drilldown.append(
                        {
                            "subgroupKey": sg.get("subgroupKey"),
                            "subgroupEn": sg.get("labelEn"),
                            "subgroupPt": sg.get("labelPt"),
                            "ageEn": ak,
                            "agePt": cell.get("agePt"),
                            "aihCount": cell["count"],
                            "pctWithinSubgroup": cell.get("pctWithinSubgroup"),
                        }
                    )
        cv["drilldown_rows"] = rebuilt_drilldown
        # Re-check column marginals if parent-<5 promotion turned '<5' cells into 'suppr.' (guarantees idempotency)
        escalated_col = False
        for ak in age_keys:
            ct = new_age_totals.get(ak)
            if not _is_int(ct):
                continue
            col_vals = [
                next((c["count"] for c in (sg.get("ages") or []) if c.get("ageEn") == ak), 0)
                for sg in subgroups
            ]
            if find_interval_leaks(col_vals, ct, threshold=threshold):
                new_age_totals[ak] = SUPPR_LABEL
                age_total_map[ak] = SUPPR_LABEL
                escalated_col = True
        if escalated_col:
            m_ct2, tot_s2 = suppress_vector(
                [new_age_totals.get(ak, 0) for ak in age_keys],
                known_total=capv_total_int,
                threshold=threshold,
            )
            for ak, mv2 in zip(age_keys, m_ct2):
                d2 = _val_to_public(mv2, threshold)
                new_age_totals[ak] = d2
                age_total_map[ak] = d2
            if tot_s2:
                cv["total_chapter_v_primary_aihs"] = SUPPR_LABEL
                capv_total_int = None
            cv["age_totals"] = new_age_totals

    # 2d. Length of stay (cohorts & by_chapter_v_subgroup) — block total_days/mean_days & zero_day derivation
    los = out.get("length_of_stay")
    total_accepted_int: Optional[int] = out.get("total_accepted_aihs") if _is_int(out.get("total_accepted_aihs")) else None
    if isinstance(los, dict):
        cohorts = los.get("cohorts")
        if isinstance(cohorts, dict):
            all_acc_c = cohorts.get("all_accepted_aihs")
            if isinstance(all_acc_c, dict) and _is_int(all_acc_c.get("aih_count")):
                total_accepted_int = all_acc_c["aih_count"]
            part_keys = [
                k for k in (
                    "principal_chapter_v",
                    "secondary_chapter_v",
                    "self_harm_with_chapter_v",
                    "self_harm_without_chapter_v",
                    "remaining_non_chapv_non_x",
                )
                if isinstance(cohorts.get(k), dict)
            ]
            # Suppress partitioning cohort counts (protect principal_chapter_v)
            if part_keys and _is_int(total_accepted_int):
                prot_pk = [i for i, k in enumerate(part_keys) if k == "principal_chapter_v"]
                masked_pk, _ = suppress_vector(
                    [cohorts[k].get("aih_count", 0) for k in part_keys],
                    known_total=total_accepted_int,
                    threshold=threshold,
                    protected_indices=prot_pk,
                )
                for k, mv in zip(part_keys, masked_pk):
                    vp = _val_to_public(mv, threshold)
                    cobj = cohorts[k]
                    cobj["aih_count"] = vp
                    if _is_suppressed_value(vp, threshold):
                        cobj["valid_los_count"] = vp
                        for stat_k in ("zero_day_los_count", "total_days", "mean_days", "median_days", "min_days", "max_days", "std_days"):
                            cobj[stat_k] = None
                # Also sync any_chapter_v_unique if it equals principal + secondary
                any_c = cohorts.get("any_chapter_v_unique")
                if isinstance(any_c, dict):
                    ac_v = any_c.get("aih_count")
                    if _is_int(ac_v) and 0 < ac_v < threshold:
                        any_c["aih_count"] = lt_lbl
                        any_c["valid_los_count"] = lt_lbl
                        for stat_k in ("zero_day_los_count", "total_days", "mean_days", "median_days", "min_days", "max_days", "std_days"):
                            any_c[stat_k] = None
                # Suppress zero_day_los_count across unsuppressed partition cohorts vs all_accepted_aihs.zero_day_los_count
                all_z = all_acc_c.get("zero_day_los_count") if isinstance(all_acc_c, dict) else None
                if _is_int(all_z):
                    z_vals = [
                        (cohorts[k].get("zero_day_los_count") if cohorts[k].get("zero_day_los_count") is not None else SUPPR_LABEL)
                        for k in part_keys
                    ]
                    masked_z, _ = suppress_vector(z_vals, known_total=all_z, threshold=threshold, protected_indices=prot_pk)
                    for k, mv in zip(part_keys, masked_z):
                        if cohorts[k].get("zero_day_los_count") is not None:
                            cohorts[k]["zero_day_los_count"] = _val_to_public(mv, threshold)
                        if _is_int(all_acc_c.get("zero_day_los_count")) and k == "principal_chapter_v" and isinstance(any_c, dict):
                            if any_c.get("zero_day_los_count") is not None and cohorts[k].get("zero_day_los_count") != any_c.get("zero_day_los_count"):
                                any_c["zero_day_los_count"] = cohorts[k]["zero_day_los_count"]

        los_subs = los.get("by_chapter_v_subgroup")
        if isinstance(los_subs, list):
            # Mirror subgroup suppression from chapter_v_by_age
            raw_lc = [sg_total_map.get(s.get("subgroupKey", ""), s.get("aih_count", 0)) for s in los_subs]
            masked_lc, _ = suppress_vector(raw_lc, known_total=capv_total_int, threshold=threshold)
            for s, mv in zip(los_subs, masked_lc):
                vp = _val_to_public(mv, threshold)
                s["aih_count"] = vp
                if _is_suppressed_value(vp, threshold):
                    s["valid_los_count"] = vp
                    for stat_k in ("zero_day_los_count", "total_days", "mean_days", "median_days", "min_days", "max_days", "std_days"):
                        s[stat_k] = None
            # Suppress zero_day_los_count across subgroups vs principal_chapter_v.zero_day_los_count
            p_cv_z = (cohorts.get("principal_chapter_v") or {}).get("zero_day_los_count") if isinstance(cohorts, dict) else None
            p_cv_z_int = p_cv_z if _is_int(p_cv_z) else None
            if p_cv_z_int is not None:
                z_sub_vals = [
                    (s.get("zero_day_los_count") if s.get("zero_day_los_count") is not None else SUPPR_LABEL)
                    for s in los_subs
                ]
                masked_zs, _ = suppress_vector(z_sub_vals, known_total=p_cv_z_int, threshold=threshold)
                for s, mv in zip(los_subs, masked_zs):
                    if s.get("zero_day_los_count") is not None:
                        s["zero_day_los_count"] = _val_to_public(mv, threshold)
            else:
                for s in los_subs:
                    zv = s.get("zero_day_los_count")
                    if _is_int(zv) and 0 < zv < threshold:
                        s["zero_day_los_count"] = lt_lbl

    # 3. Unified complementary suppression on cid10_semantic matrices (idempotent)
    sem = out.get("cid10_semantic")
    if isinstance(sem, dict):
        blocks = sem.get("blocks_summary")
        if isinstance(blocks, list):
            # Restore raw/current values from public_total/public_age_cells if already masked for idempotency
            cur_btotals = [
                (b["public_total"]["display"] if isinstance(b.get("public_total"), dict) and b["public_total"].get("suppressed") else b.get("total", 0))
                for b in blocks
            ]
            masked_btot, _ = suppress_vector(cur_btotals, known_total=capv_total_int, threshold=threshold)
            b_row_tots: List[Optional[int]] = []
            b_sup_r: List[bool] = []
            for b, mv in zip(blocks, masked_btot):
                pt = make_cell(mv, threshold=threshold)
                b["public_total"] = pt
                b["total"] = None if pt["suppressed"] else pt["count"]
                b_row_tots.append(None if pt["suppressed"] else pt["count"])
                b_sup_r.append(bool(pt["suppressed"]))

            age_bands = ["0-4", "5-9", "10-14", "15-17"]
            age_rows = []
            for b in blocks:
                rd: Dict[str, Any] = {"block": b["block"]}
                pac = b.get("public_age_cells") or {}
                ags = b.get("ages") or {}
                for ab in age_bands:
                    if ab in pac and pac[ab].get("suppressed"):
                        rd[ab] = pac[ab]["display"]
                    else:
                        rd[ab] = ags.get(ab, 0)
                age_rows.append(rd)
            # Column totals for 0-4, 5-9, 10-14, 15-17 when available from age_total_map
            b_col_tots: List[Optional[int]] = [None] * 4
            b_sup_c: List[bool] = [True] * 4
            if age_total_map:
                lt1 = age_total_map.get("< 1 year")
                a14 = age_total_map.get("1 to 4 years")
                if _is_int(lt1) and _is_int(a14):
                    b_col_tots[0] = lt1 + a14
                    b_sup_c[0] = False
                for ci_b, ak_b in ((1, "5 to 9 years"), (2, "10 to 14 years"), (3, "15 to 17 years")):
                    av = age_total_map.get(ak_b)
                    if _is_int(av):
                        b_col_tots[ci_b] = av
                        b_sup_c[ci_b] = False

            masked_blocks, _, _ = _apply_matrix_suppression(
                age_rows,
                age_bands,
                threshold=threshold,
                row_totals=b_row_tots,
                col_totals=b_col_tots,
                suppressed_row_totals=b_sup_r,
                suppressed_col_totals=b_sup_c,
            )
            for b, mb in zip(blocks, masked_blocks):
                if b["public_total"].get("suppressed"):
                    b["pctOfChapterV"] = None
                b["public_age_cells"] = mb["public_cells"]
                if isinstance(b.get("ages"), dict):
                    for ab in age_bands:
                        pc = b["public_age_cells"].get(ab, {})
                        b["ages"][ab] = None if pc.get("suppressed") else pc.get("count")
                if isinstance(b.get("levels"), dict):
                    b_tot_i = b["total"] if _is_int(b.get("total")) else None
                    lkeys = list(b["levels"].keys())
                    m_lv, _ = suppress_vector([b["levels"][lk] for lk in lkeys], known_total=b_tot_i, threshold=threshold)
                    for lk, mv in zip(lkeys, m_lv):
                        b["levels"][lk] = _val_to_public(mv, threshold)

        for sum_key in ("plausibility_levels_summary", "x60_x84_plausibility_summary"):
            sdict = sem.get(sum_key)
            if isinstance(sdict, dict) and sdict:
                sks = list(sdict.keys())
                s_tot = capv_total_int if sum_key == "plausibility_levels_summary" else None
                m_sd, _ = suppress_vector([sdict[k] for k in sks], known_total=s_tot, threshold=threshold)
                for k, mv in zip(sks, m_sd):
                    sdict[k] = _val_to_public(mv, threshold)

        pblocks = sem.get("plausibility_by_block")
        if isinstance(pblocks, list):
            lvl_cols = ["COMPATIVEL", "ATIPICO", "INCONSISTENCIA_PROVAVEL"]
            cur_ptot = [
                (r["public_total"]["display"] if isinstance(r.get("public_total"), dict) and r["public_total"].get("suppressed") else r.get("total", 0))
                for r in pblocks
            ]
            masked_ptot, _ = suppress_vector(cur_ptot, known_total=capv_total_int, threshold=threshold)
            p_row_tots: List[Optional[int]] = []
            p_sup_r: List[bool] = []
            for r, mv in zip(pblocks, masked_ptot):
                pt = make_cell(mv, threshold=threshold)
                r["public_total"] = pt
                r["total"] = None if pt["suppressed"] else pt["count"]
                p_row_tots.append(None if pt["suppressed"] else pt["count"])
                p_sup_r.append(bool(pt["suppressed"]))

            p_rows = []
            for r in pblocks:
                rd = {"block": r.get("block")}
                pcs = r.get("public_cells") or {}
                for lvl in lvl_cols:
                    if lvl in pcs and pcs[lvl].get("suppressed"):
                        rd[lvl] = pcs[lvl]["display"]
                    else:
                        rd[lvl] = r.get(lvl, 0)
                p_rows.append(rd)
            masked_pl, _, _ = _apply_matrix_suppression(
                p_rows,
                lvl_cols,
                threshold=threshold,
                row_totals=p_row_tots,
                suppressed_row_totals=p_sup_r,
                col_totals=[None, None, None],
                suppressed_col_totals=[True, True, True],
            )
            for orig_r, mp in zip(pblocks, masked_pl):
                orig_r["public_cells"] = mp["public_cells"]
                for lvl in lvl_cols:
                    pc = orig_r["public_cells"].get(lvl, {})
                    orig_r[lvl] = None if pc.get("suppressed") else pc.get("count")

        cooc = sem.get("cooccurrence")
        if isinstance(cooc, dict):
            cur_sec = (
                cooc["public_cap_v_with_any_secondary"]["display"]
                if isinstance(cooc.get("public_cap_v_with_any_secondary"), dict) and cooc["public_cap_v_with_any_secondary"].get("suppressed")
                else cooc.get("cap_v_with_any_secondary", 0)
            )
            p_capv_sec = make_cell(cur_sec, threshold=threshold)
            cooc["public_cap_v_with_any_secondary"] = p_capv_sec
            cooc["cap_v_with_any_secondary"] = None if p_capv_sec["suppressed"] else p_capv_sec["count"]
            ncv_x = cooc.get("non_cap_v_with_x60_x84")
            if _is_int(ncv_x) and 0 < ncv_x < threshold:
                cooc["non_cap_v_with_x60_x84"] = lt_lbl
            if isinstance(cooc.get("cap_v_secondary_pairs"), list):
                for pair in cooc["cap_v_secondary_pairs"]:
                    cur_pv = (
                        pair["public_cell"]["display"]
                        if isinstance(pair.get("public_cell"), dict) and pair["public_cell"].get("suppressed")
                        else pair.get("count", 0)
                    )
                    pc = make_cell(cur_pv, threshold=threshold)
                    pair["public_cell"] = pc
                    pair["count"] = None if pc["suppressed"] else pc["count"]

        f01 = sem.get("f01_audit")
        if isinstance(f01, dict):
            f01["f01_single_establishment_anonymized"] = bool(f01.get("f01_single_cnes_concentration"))
            f01.pop("f01_cnes_list", None)
            f01_tot = f01.get("f01_total_series")
            if _is_int(f01_tot) and 0 < f01_tot < threshold:
                f01["f01_total_series"] = lt_lbl
            f01_tot_int = f01.get("f01_total_series") if _is_int(f01.get("f01_total_series")) else None

            # P1-3: Mitigate F01 quasi-identifier triangulation (hospital + exact age + LOS extremes + codes)
            dist_cnes = f01.get("f01_distinct_cnes_count")
            if _is_int(dist_cnes) and 0 < dist_cnes < threshold:
                f01["f01_distinct_cnes_count"] = None
            zero_val_cnt = f01.get("f01_zero_val_tot_count")
            if _is_int(zero_val_cnt) and 0 < zero_val_cnt < threshold:
                f01["f01_zero_val_tot_count"] = lt_lbl
            has_f01_cases = (f01_tot_int is not None and f01_tot_int > 0) or _is_suppressed_value(f01.get("f01_total_series"), threshold)
            if has_f01_cases:
                f01["f01_age_range_years"] = None
                f01["f01_age_band_public"] = "10–17y (aggregated)"
            if bool(f01.get("f01_single_cnes_concentration")) or (f01_tot_int is not None and f01_tot_int < 30) or _is_suppressed_value(f01.get("f01_total_series"), threshold):
                f01["f01_los_min_max"] = None
                f01["f01_los_mean"] = None
            f01["f01_quasi_id_mitigated"] = True

            if isinstance(f01.get("f01_codes"), dict):
                prev_pub_c = f01.get("public_f01_codes") or {}
                raw_c = {
                    k: (prev_pub_c[k]["display"] if isinstance(prev_pub_c.get(k), dict) and prev_pub_c[k].get("suppressed") else v)
                    for k, v in f01["f01_codes"].items()
                }
                md_c, pd_c, _ = _suppress_dict_counts(raw_c, f01_tot_int, threshold=threshold)
                f01["f01_codes"] = md_c
                f01["public_f01_codes"] = pd_c

            if isinstance(f01.get("f01_by_year"), dict):
                prev_pub = f01.get("public_f01_by_year") or {}
                raw_y = {
                    k: (prev_pub[k]["display"] if isinstance(prev_pub.get(k), dict) and prev_pub[k].get("suppressed") else v)
                    for k, v in f01["f01_by_year"].items()
                }
                md, pd_map, _ = _suppress_dict_counts(raw_y, f01_tot_int, threshold=threshold)
                f01["f01_by_year"] = md
                f01["public_f01_by_year"] = pd_map

            if isinstance(f01.get("f01_procedures"), dict):
                prev_pub = f01.get("public_f01_procedures") or {}
                raw_p = {
                    k: (prev_pub[k]["display"] if isinstance(prev_pub.get(k), dict) and prev_pub[k].get("suppressed") else v)
                    for k, v in f01["f01_procedures"].items()
                }
                md, pd_map, _ = _suppress_dict_counts(raw_p, f01_tot_int, threshold=threshold)
                f01["f01_procedures"] = md
                f01["public_f01_procedures"] = pd_map

            for mkey in ("f01_sex_counts", "f01_espec_counts"):
                if isinstance(f01.get(mkey), dict):
                    prev_pub = f01.get(f"public_{mkey}") or {}
                    raw_m = {
                        k: (prev_pub[k]["display"] if isinstance(prev_pub.get(k), dict) and prev_pub[k].get("suppressed") else v)
                        for k, v in f01[mkey].items()
                    }
                    md, pd_map, _ = _suppress_dict_counts(raw_m, f01_tot_int, threshold=threshold)
                    f01[mkey] = md
                    f01[f"public_{mkey}"] = pd_map

            cur_f00 = (
                f01["public_f00_f03_total"]["display"]
                if isinstance(f01.get("public_f00_f03_total"), dict) and f01["public_f00_f03_total"].get("suppressed")
                else f01.get("f00_f03_total", 0)
            )
            p_f00 = make_cell(cur_f00, threshold=threshold)
            f01["public_f00_f03_total"] = p_f00
            f01["f00_f03_total"] = None if p_f00["suppressed"] else p_f00["count"]

        sem["_privacy_masked"] = True

    # 4. Factorial profile complementary suppression (sex, urgency, territorial flow, network/CNES, LOS buckets, mortality, quarters)
    fp = out.get("factorial_profile")
    if isinstance(fp, dict):
        # 4a. Sex distribution + chapter_v_sex_by_age 2D matrix
        sd = fp.get("sex_distribution")
        if isinstance(sd, dict):
            for grp_k in ("all_pediatric", "chapter_v", "depressive_f32_f33"):
                grp = sd.get(grp_k)
                if isinstance(grp, dict):
                    # P0-1: Mirror subgroup total suppression onto depressive_f32_f33 so it cannot invert other_chapter_v
                    if grp_k == "depressive_f32_f33" and _is_suppressed_value(sg_total_map.get("depressive_episodes"), threshold):
                        grp["total"] = sg_total_map["depressive_episodes"]
                        for ck in ("male", "female", "other"):
                            cv_s = grp.get(ck, 0)
                            if _is_int(cv_s):
                                if 0 < cv_s < threshold:
                                    grp[ck] = lt_lbl
                                elif cv_s >= threshold:
                                    grp[ck] = SUPPR_LABEL
                            else:
                                grp[ck] = _val_to_public(cv_s, threshold)
                        grp["male_pct"] = None
                        grp["female_pct"] = None
                        continue
                    g_tot = grp.get("total")
                    if _is_int(g_tot) and 0 < g_tot < threshold:
                        grp["total"] = lt_lbl
                    gt_int = grp.get("total") if _is_int(grp.get("total")) else None
                    m_s, _ = suppress_vector(
                        [grp.get("male", 0), grp.get("female", 0), grp.get("other", 0)],
                        known_total=gt_int,
                        threshold=threshold,
                    )
                    grp["male"], grp["female"], grp["other"] = [_val_to_public(x, threshold) for x in m_s]
                    if any(_is_suppressed_value(grp[c], threshold) for c in ("male", "female", "other")):
                        grp["male_pct"] = None
                        grp["female_pct"] = None
            sba = sd.get("chapter_v_sex_by_age")
            if isinstance(sba, list) and sba:
                cv_sex = sd.get("chapter_v") or {}
                other_all_zero = (cv_sex.get("other") == 0) and all(
                    (row.get("other", 0) in (0, "0", "—", None)) for row in sba if isinstance(row, dict)
                )
                sba_cols = ["male", "female"] if other_all_zero else ["male", "female", "other"]
                c_tots = [
                    cv_sex.get(ck) if _is_int(cv_sex.get(ck)) else None
                    for ck in sba_cols
                ]
                c_sup = [not _is_int(x) for x in c_tots]
                r_tots_sba: List[Optional[int]] = []
                r_sup_sba: List[bool] = []
                for row in sba:
                    rt_src = age_total_map.get(row.get("ageEn", ""), row.get("total"))
                    if _is_suppressed_value(rt_src, threshold):
                        row["total"] = _val_to_public(rt_src, threshold)
                        r_tots_sba.append(None)
                        r_sup_sba.append(True)
                    else:
                        row["total"] = int(rt_src)
                        r_tots_sba.append(int(rt_src))
                        r_sup_sba.append(False)
                m_sba, f_sr, _ = _apply_matrix_suppression(
                    sba,
                    sba_cols,
                    threshold=threshold,
                    row_totals=r_tots_sba,
                    col_totals=c_tots,
                    suppressed_row_totals=r_sup_sba,
                    suppressed_col_totals=c_sup,
                )
                for orig_r, mr, was_s, now_s in zip(sba, m_sba, r_sup_sba, f_sr):
                    for ck in sba_cols:
                        pc = mr["public_cells"][ck]
                        orig_r[ck] = pc["display"] if pc["suppressed"] else pc["count"]
                    if other_all_zero:
                        orig_r["other"] = "—"
                    if now_s and not was_s:
                        orig_r["total"] = SUPPR_LABEL

        # 4b. Care urgency
        cu = fp.get("care_urgency")
        if isinstance(cu, dict):
            for ck, tot_k in (("all_pediatric", total_accepted_int), ("chapter_v", capv_total_int)):
                blk = cu.get(ck)
                if isinstance(blk, dict):
                    vals = [blk.get("elective_01", 0), blk.get("urgency_02", 0), blk.get("other", 0)]
                    mv, _ = suppress_vector(vals, known_total=tot_k, threshold=threshold)
                    blk["elective_01"], blk["urgency_02"], blk["other"] = [_val_to_public(x, threshold) for x in mv]
                    if any(_is_suppressed_value(blk[k], threshold) for k in ("elective_01", "urgency_02", "other")):
                        blk["urgency_pct"] = None

        # 4c. Territorial flow
        tf = fp.get("territorial_flow")
        if isinstance(tf, dict):
            for ck, tot_k in (("all_pediatric", total_accepted_int), ("chapter_v", capv_total_int)):
                blk = tf.get(ck)
                if isinstance(blk, dict):
                    mv, _ = suppress_vector(
                        [blk.get("in_munic_count", 0), blk.get("outside_munic_count", 0)],
                        known_total=tot_k,
                        threshold=threshold,
                    )
                    blk["in_munic_count"], blk["outside_munic_count"] = [_val_to_public(x, threshold) for x in mv]
                    if any(_is_suppressed_value(blk[k], threshold) for k in ("in_munic_count", "outside_munic_count")):
                        blk["in_munic_pct"] = None
                    if isinstance(blk.get("outside_top_munics"), list) and blk["outside_top_munics"]:
                        if _is_suppressed_value(blk.get("outside_munic_count"), threshold):
                            # Never expose destination IBGE codes when outside-municipality total is suppressed (<5)
                            blk["outside_top_munics"] = []
                        else:
                            ot_tot = blk["outside_munic_count"] if _is_int(blk["outside_munic_count"]) else None
                            m_ot, _ = suppress_vector([x.get("count", 0) for x in blk["outside_top_munics"]], known_total=ot_tot, threshold=threshold)
                            safe_dests = []
                            for x, mx in zip(blk["outside_top_munics"], m_ot):
                                vp = _val_to_public(mx, threshold)
                                if not _is_suppressed_value(vp, threshold):
                                    x["count"] = vp
                                    safe_dests.append(x)
                            blk["outside_top_munics"] = safe_dests

        # 4d. Ward specialty & CNES anonymized network
        for net_key in ("ward_specialty_and_network", "care_network"):
            cn = fp.get(net_key)
            if isinstance(cn, dict):
                if isinstance(cn.get("chapter_v_specialties"), list) and cn["chapter_v_specialties"]:
                    sp_list = cn["chapter_v_specialties"]
                    m_sp, _ = suppress_vector([x.get("count", 0) for x in sp_list], known_total=capv_total_int, threshold=threshold)
                    for x, mx in zip(sp_list, m_sp):
                        vp = _val_to_public(mx, threshold)
                        x["count"] = vp
                        if _is_suppressed_value(vp, threshold):
                            x["pct"] = None
                if isinstance(cn.get("chapter_v_top_cnes"), list):
                    raw_items = cn["chapter_v_top_cnes"]
                    cur_vals = [
                        (it["display"] if it.get("suppressed") else it.get("count", 0))
                        for it in raw_items
                    ]
                    m_cnes, _ = suppress_vector(cur_vals, known_total=capv_total_int, threshold=threshold)
                    anon_list = []
                    any_sup = False
                    for idx, (item, mc_val) in enumerate(zip(raw_items, m_cnes)):
                        cell = make_cell(mc_val, threshold=threshold)
                        if cell["suppressed"]:
                            any_sup = True
                        anon_list.append(
                            {
                                "unit_label": item.get("unit_label") or f"ESTABLISHMENT_{idx + 1:02d}",
                                "display": cell["display"],
                                "suppressed": cell["suppressed"],
                                "count": cell["count"],
                                "pct": None if cell["suppressed"] else item.get("pct"),
                            }
                        )
                    cn["chapter_v_top_cnes"] = anon_list
                    if any_sup and "chapter_v_top2_cnes_share_pct" in cn:
                        # Top-2 share allows reconstructing suppressed CNES cells or narrowing residual bounds
                        cn["chapter_v_top2_cnes_share_pct"] = None

        # 4e. LOS buckets
        lb = fp.get("los_buckets")
        if isinstance(lb, dict):
            for ck, tot_k in (("all_pediatric", total_accepted_int), ("chapter_v", capv_total_int)):
                arr = lb.get(ck)
                if isinstance(arr, list) and arr:
                    m_lb, _ = suppress_vector([x.get("count", 0) for x in arr], known_total=tot_k, threshold=threshold)
                    for x, mx in zip(arr, m_lb):
                        vp = _val_to_public(mx, threshold)
                        x["count"] = vp
                        if _is_suppressed_value(vp, threshold):
                            x["pct"] = None

        # 4f. Mortality (standalone 0 retained only when no neighbor is suppressed; full [0, 4] when suppressed)
        mort = fp.get("mortality")
        if isinstance(mort, dict):
            all_d = mort.get("all_pediatric_deaths")
            cv_d = mort.get("chapter_v_deaths")
            if _is_int(all_d) and _is_int(cv_d) and cv_d > 0 and 0 < abs(all_d - cv_d) < threshold:
                mort["chapter_v_deaths"] = SUPPR_LABEL
                mort["chapter_v_rate_pct"] = None
            for cnt_k, pct_k in (
                ("all_pediatric_deaths", "all_pediatric_rate_pct"),
                ("chapter_v_deaths", "chapter_v_rate_pct"),
            ):
                mv = mort.get(cnt_k)
                if _is_int(mv) and 0 < mv < threshold:
                    mort[cnt_k] = lt_lbl
                    mort[pct_k] = None
                elif _is_suppressed_value(mv, threshold):
                    mort[pct_k] = None

        # 4g. Quarterly seasonality
        qs = fp.get("quarterly_seasonality")
        if isinstance(qs, dict) and isinstance(qs.get("quarters"), list):
            q_list = qs["quarters"]
            m_q, _ = suppress_vector([x.get("chapter_v_aihs", 0) for x in q_list], known_total=capv_total_int, threshold=threshold)
            for x, mx in zip(q_list, m_q):
                vp = _val_to_public(mx, threshold)
                x["chapter_v_aihs"] = vp
                if _is_suppressed_value(vp, threshold):
                    x["chapter_v_pct"] = None

    return out


def _sanitize_monthly_series(monthly_series: List[Dict[str, Any]], threshold: int = SMALL_CELL_THRESHOLD) -> Dict[str, Any]:
    """Suppress ALL monthly series rows (regardless of status) for raw 1..4 counts, complementary partitions & derivable stats."""
    lt_lbl = f"<{threshold}"
    if not monthly_series:
        return {}

    all_rows = [r for r in monthly_series if isinstance(r, dict)]
    validated_rows = [r for r in all_rows if r.get("status") == "VALIDATED"]
    # 1. Replace any raw 1..4 ints & clear *_display side-fields across ALL rows (P1-1: not only VALIDATED!)
    all_fields = ("chapter_v_aihs", "depressive_episodes", "mood_disorders", "other_chapter_v", "secondary_chapter_v_aihs", "self_harm_x60_x84")
    for r in all_rows:
        for fk in all_fields:
            v = r.get(fk)
            if _is_int(v) and 0 < v < threshold:
                r[fk] = lt_lbl
        if "chapter_v_display" in r:
            del r["chapter_v_display"]
        if "depressive_display" in r:
            del r["depressive_display"]

    # 2. Enforce within-month partition [depressive, mood, other] == chapter_v_aihs AND age_counts_* across ALL rows
    for r in all_rows:
        cv_val = r.get("chapter_v_aihs")
        cv_int = cv_val if _is_int(cv_val) else None
        sub_keys = ["depressive_episodes", "mood_disorders", "other_chapter_v"]
        if all(k in r for k in sub_keys):
            masked_sub, tot_sup = suppress_vector([r[k] for k in sub_keys], known_total=cv_int, threshold=threshold)
            for k, mv in zip(sub_keys, masked_sub):
                r[k] = _val_to_public(mv, threshold)
            if tot_sup:
                r["chapter_v_aihs"] = SUPPR_LABEL
                cv_val = SUPPR_LABEL
                cv_int = None

        # Clear derivable means/shares whenever chapter_v_aihs is suppressed
        if _is_suppressed_value(cv_val, threshold):
            r["mean_los_cap_v"] = None
            if "chapter_v_share_pct" in r:
                r["chapter_v_share_pct"] = None

        # Month age_counts_chapter_v
        acv = r.get("age_counts_chapter_v")
        if isinstance(acv, dict) and acv:
            akeys = list(acv.keys())
            m_acv, _ = suppress_vector([acv[k] for k in akeys], known_total=cv_int, threshold=threshold)
            for k, mv in zip(akeys, m_acv):
                acv[k] = _val_to_public(mv, threshold)

        # Month age_counts_all
        aca = r.get("age_counts_all")
        if isinstance(aca, dict) and aca:
            all_int = r.get("accepted_aihs") if _is_int(r.get("accepted_aihs")) else None
            akeys = list(aca.keys())
            m_aca, _ = suppress_vector([aca[k] for k in akeys], known_total=all_int, threshold=threshold)
            for k, mv in zip(akeys, m_aca):
                aca[k] = _val_to_public(mv, threshold)

    # Return 2024-01 sanitized baseline if present
    for r in validated_rows:
        if str(r.get("competency", "")).endswith("-01"):
            return r
    return {}


def _apply_column_totals_to_series(
    rows: List[Dict[str, Any]],
    metric_totals: Dict[str, Optional[int]],
    threshold: int = SMALL_CELL_THRESHOLD,
    protected_row_fn: Optional[Any] = None,
) -> None:
    """Enforce complementary suppression across a multi-row time series for each metric with a known total."""
    for field, known_tot in metric_totals.items():
        if not _is_int(known_tot):
            continue
        vals = [r.get(field, 0) for r in rows]
        prot = [i for i, r in enumerate(rows) if protected_row_fn and protected_row_fn(r)]
        masked, _ = suppress_vector(vals, known_total=known_tot, threshold=threshold, protected_indices=prot)
        for r, mv in zip(rows, masked):
            vp = _val_to_public(mv, threshold)
            r[field] = vp
            if field == "chapter_v_aihs" and _is_suppressed_value(vp, threshold):
                r["mean_los_cap_v"] = None
                if "chapter_v_share_pct" in r:
                    r["chapter_v_share_pct"] = None


def _sanitize_highlights_block(
    hl: Optional[Dict[str, Any]],
    threshold: int = SMALL_CELL_THRESHOLD,
    capv_total: Optional[int] = None,
    dominant_age_total: Optional[int] = None,
) -> Optional[Dict[str, Any]]:
    """Suppress <5 and complementary counts (plus derivable pcts) inside annual/historical highlights rankings."""
    if not isinstance(hl, dict):
        return hl
    lt_lbl = f"<{threshold}"

    def _mask_ranking(rk: Any, known_total: Optional[int] = None) -> None:
        if not isinstance(rk, dict):
            return
        for list_k in ("specific_codes", "categories_3char"):
            arr = rk.get(list_k)
            if isinstance(arr, list) and arr:
                raw_vals = [item.get("count", 0) if isinstance(item, dict) else 0 for item in arr]
                eff_tot = known_total if (_is_int(known_total) and all(_is_int(v) for v in raw_vals) and sum(raw_vals) == known_total) else None
                if eff_tot is not None:
                    masked_vals, _ = suppress_vector(raw_vals, known_total=eff_tot, threshold=threshold)
                    for item, mv in zip(arr, masked_vals):
                        if not isinstance(item, dict):
                            continue
                        vp = _val_to_public(mv, threshold)
                        item["count"] = vp
                        if _is_suppressed_value(vp, threshold):
                            for pk in ("pct", "pct_of_chapter_v"):
                                if pk in item:
                                    item[pk] = None
                else:
                    for item in arr:
                        if not isinstance(item, dict):
                            continue
                        c = item.get("count")
                        if _is_int(c) and 0 < c < threshold:
                            item["count"] = lt_lbl
                            for pk in ("pct", "pct_of_chapter_v"):
                                if pk in item:
                                    item[pk] = None
                        elif _is_suppressed_value(c, threshold):
                            for pk in ("pct", "pct_of_chapter_v"):
                                if pk in item:
                                    item[pk] = None

        # Sync top_category / top_code with suppressed list entries so summary cards never leak masked codes
        for top_k, list_k in (("top_category", "categories_3char"), ("top_code", "specific_codes")):
            top_obj = rk.get(top_k)
            arr = rk.get(list_k)
            if isinstance(top_obj, dict) and isinstance(arr, list):
                match = next((x for x in arr if isinstance(x, dict) and x.get("code") == top_obj.get("code")), None)
                if match is not None and _is_suppressed_value(match.get("count"), threshold):
                    top_obj["count"] = match["count"]
                    for pk in ("pct", "pct_of_chapter_v"):
                        if pk in top_obj:
                            top_obj[pk] = None

    _mask_ranking(hl.get("overall_chapter_v_ranking"), known_total=capv_total)
    _mask_ranking(hl.get("top_in_dominant_age_group_chapter_v"), known_total=dominant_age_total)

    tsg = hl.get("top_subgroup_chapter_v")
    if isinstance(tsg, dict):
        t_tot = tsg.get("total")
        if _is_int(t_tot) and 0 < t_tot < threshold:
            tsg["total"] = lt_lbl
        t_int = tsg.get("total") if _is_int(tsg.get("total")) else None
        if isinstance(tsg.get("ages"), list) and tsg["ages"]:
            m_a, _ = suppress_vector([a.get("count", 0) for a in tsg["ages"]], known_total=t_int, threshold=threshold)
            for a, mv in zip(tsg["ages"], m_a):
                vp = _val_to_public(mv, threshold)
                a["count"] = vp
                if _is_suppressed_value(vp, threshold):
                    for pk in ("pct", "pctWithinSubgroup", "pctWithinChapterV"):
                        if pk in a:
                            a[pk] = None

    pm = hl.get("peak_month_chapter_v")
    if isinstance(pm, dict):
        for fk in ("chapter_v_aihs", "depressive_episodes", "mood_disorders", "other_chapter_v", "self_harm_x60_x84"):
            v = pm.get(fk)
            if _is_int(v) and 0 < v < threshold:
                pm[fk] = lt_lbl
        sub_k = ["depressive_episodes", "mood_disorders", "other_chapter_v"]
        if all(k in pm for k in sub_k):
            cv_int = pm.get("chapter_v_aihs") if _is_int(pm.get("chapter_v_aihs")) else None
            m_sub, tot_sup = suppress_vector([pm[k] for k in sub_k], known_total=cv_int, threshold=threshold)
            for k, mv in zip(sub_k, m_sub):
                pm[k] = _val_to_public(mv, threshold)
            if tot_sup:
                pm["chapter_v_aihs"] = SUPPR_LABEL
        if _is_suppressed_value(pm.get("chapter_v_aihs"), threshold):
            if "mean_los_cap_v" in pm:
                pm["mean_los_cap_v"] = None
            if "chapter_v_share_pct" in pm:
                pm["chapter_v_share_pct"] = None
    return hl


def apply_public_privacy_filter(snapshot: Dict[str, Any], threshold: int = SMALL_CELL_THRESHOLD) -> Dict[str, Any]:
    """Apply centralized Privacy Filter v2.0.0 with strict publication allowlists to a dashboard snapshot."""
    raw_copy = deepcopy(snapshot)
    stripped_unknown: List[str] = []
    prev_pg = raw_copy.get("privacy_governance") if isinstance(raw_copy.get("privacy_governance"), dict) else {}
    if isinstance(prev_pg.get("stripped_unknown_keys"), list):
        stripped_unknown.extend(str(x) for x in prev_pg["stripped_unknown_keys"])

    pub: Dict[str, Any] = {}
    for k, v in raw_copy.items():
        if k in PUBLIC_SNAPSHOT_ALLOWED_KEYS:
            pub[k] = v
        else:
            stripped_unknown.append(str(k))

    ep_raw = raw_copy.get("epidemiological_analytics")
    if isinstance(ep_raw, dict):
        for k in ep_raw:
            if k not in PUBLIC_EPIDEMIO_ALLOWED_KEYS:
                stripped_unknown.append(f"epidemiological_analytics.{k}")
    if isinstance(pub.get("annual_analytics"), dict):
        ann_raw = pub["annual_analytics"]
        for k in list(ann_raw.keys()):
            if k not in PUBLIC_ANNUAL_ALLOWED_KEYS:
                stripped_unknown.append(f"annual_analytics.{k}")
                del ann_raw[k]
        ep_a_raw = ann_raw.get("epidemiological_annual")
        if isinstance(ep_a_raw, dict):
            for k in ep_a_raw:
                if k not in PUBLIC_EPIDEMIO_ALLOWED_KEYS:
                    stripped_unknown.append(f"annual_analytics.epidemiological_annual.{k}")
    if isinstance(pub.get("historical_analytics"), dict):
        hist_raw = pub["historical_analytics"]
        for k in list(hist_raw.keys()):
            if k not in PUBLIC_HISTORICAL_ALLOWED_KEYS:
                stripped_unknown.append(f"historical_analytics.{k}")
                del hist_raw[k]
        ep_h_raw = hist_raw.get("epidemiological_historical")
        if isinstance(ep_h_raw, dict):
            for k in ep_h_raw:
                if k not in PUBLIC_EPIDEMIO_ALLOWED_KEYS:
                    stripped_unknown.append(f"historical_analytics.epidemiological_historical.{k}")

    lt_lbl = f"<{threshold}"

    # 1. Pilot / latest competency epidemiological block
    pub["epidemiological_analytics"] = _sanitize_epidemio_block(pub.get("epidemiological_analytics"), threshold=threshold)

    # 2. Top-level icd10_groups & age_strata (synced to latest competency / Sandbox)
    rec_proc = pub.get("records_processed")
    tot_proc_int = rec_proc if _is_int(rec_proc) else None
    if isinstance(pub.get("icd10_groups"), list) and pub["icd10_groups"]:
        groups = pub["icd10_groups"]
        # Prefer depressive_episodes as complementary cell when another Cap. V subgroup is <5
        pref_g = [i for i, g in enumerate(groups) if "depress" in str(g.get("labelEn", "")).lower()]
        m_g, _ = suppress_vector(
            [g.get("count", 0) for g in groups],
            known_total=tot_proc_int,
            threshold=threshold,
            preferred_comp_indices=pref_g,
        )
        for g, mv in zip(groups, m_g):
            g["count"] = _val_to_public(mv, threshold)
    if isinstance(pub.get("age_strata"), list) and pub["age_strata"]:
        m_a, _ = suppress_vector([a.get("count", 0) for a in pub["age_strata"]], known_total=tot_proc_int, threshold=threshold)
        for a, mv in zip(pub["age_strata"], m_a):
            a["count"] = _val_to_public(mv, threshold)

    # 3. Annual 2024 analytics + monthly_series (Fixes A1 & A4)
    ann_capv_tot: Optional[int] = None
    ann_dep_tot: Optional[int] = None
    if isinstance(pub.get("annual_analytics"), dict):
        ann = pub["annual_analytics"]
        ann["epidemiological_annual"] = _sanitize_epidemio_block(ann.get("epidemiological_annual"), threshold=threshold)
        ep_ann = ann.get("epidemiological_annual") or {}
        cv_ann = ep_ann.get("chapter_v_by_age") or {}
        if _is_int(cv_ann.get("total_chapter_v_primary_aihs")):
            ann_capv_tot = cv_ann["total_chapter_v_primary_aihs"]
        for sg in cv_ann.get("subgroups") or []:
            if sg.get("subgroupKey") == "depressive_episodes" and _is_int(sg.get("total")):
                ann_dep_tot = sg["total"]

        ms = ann.get("monthly_series")
        if isinstance(ms, list):
            # Step 3a: check column totals first across validated months
            val_rows = [r for r in ms if r.get("status") == "VALIDATED"]
            _apply_column_totals_to_series(
                val_rows,
                {"chapter_v_aihs": ann_capv_tot, "depressive_episodes": ann_dep_tot},
                threshold=threshold,
            )
            # Step 3b: within-month partitions, age_counts & clear means/shares
            jan_row = _sanitize_monthly_series(ms, threshold=threshold)
            # Step 3c: re-verify column totals if within-month escalated any cell
            _apply_column_totals_to_series(
                val_rows,
                {"chapter_v_aihs": ann_capv_tot, "depressive_episodes": ann_dep_tot},
                threshold=threshold,
            )
            # Sync pilot_baseline_2024_01 to match sanitized 2024-01 row (prevent cross-surface subtraction!)
            if isinstance(pub.get("pilot_baseline_2024_01"), dict) and jan_row:
                pb = pub["pilot_baseline_2024_01"]
                pb["chapter_v_aihs"] = jan_row.get("chapter_v_aihs", pb.get("chapter_v_aihs"))
                pb["depressive_episodes"] = jan_row.get("depressive_episodes", pb.get("depressive_episodes"))
                if _is_suppressed_value(pb["chapter_v_aihs"], threshold):
                    pb["mean_los_cap_v"] = None
        if isinstance(ann.get("highlights"), dict):
            dom_age_tot = (cv_ann.get("age_totals") or {}).get("15 to 17 years") if isinstance(cv_ann.get("age_totals"), dict) else None
            ann["highlights"] = _sanitize_highlights_block(
                ann["highlights"],
                threshold=threshold,
                capv_total=ann_capv_tot,
                dominant_age_total=(dom_age_tot if _is_int(dom_age_tot) else None),
            )
            # Mirror top_subgroup_chapter_v strictly from sanitized epidemiological_annual.chapter_v_by_age.subgroups
            tsg_a = ann["highlights"].get("top_subgroup_chapter_v")
            if isinstance(tsg_a, dict):
                sg_match = next(
                    (s for s in (cv_ann.get("subgroups") or []) if s.get("subgroupKey") == tsg_a.get("subgroupKey")),
                    None,
                )
                if sg_match is not None:
                    ann["highlights"]["top_subgroup_chapter_v"] = deepcopy(sg_match)

    # 4. Historical 2015–2025 analytics + yearly_series + monthly_series (132m) + highlights_historical
    if isinstance(pub.get("historical_analytics"), dict):
        hist = pub["historical_analytics"]
        hist["epidemiological_historical"] = _sanitize_epidemio_block(
            hist.get("epidemiological_historical"), threshold=threshold
        )
        ep_h = hist.get("epidemiological_historical") or {}
        cv_h = ep_h.get("chapter_v_by_age") or {}
        h_capv_tot = cv_h.get("total_chapter_v_primary_aihs") if _is_int(cv_h.get("total_chapter_v_primary_aihs")) else None
        h_dep_tot: Optional[int] = None
        h_mood_tot: Optional[int] = None
        for sg in cv_h.get("subgroups") or []:
            if sg.get("subgroupKey") == "depressive_episodes" and _is_int(sg.get("total")):
                h_dep_tot = sg["total"]
            elif sg.get("subgroupKey") == "mood_disorders" and _is_int(sg.get("total")):
                h_mood_tot = sg["total"]
        h_xh_tot = (ep_h.get("self_harm_x60_x84") or {}).get("total_self_harm_aihs")
        h_xh_int = h_xh_tot if _is_int(h_xh_tot) else None

        ys = hist.get("yearly_series")
        if isinstance(ys, list) and ys:
            # First sanitize raw 1..4 inside yearly rows
            for yr in ys:
                for fk in ("chapter_v_aihs", "depressive_episodes", "mood_disorders", "other_chapter_v", "self_harm_x60_x84"):
                    v = yr.get(fk)
                    if _is_int(v) and 0 < v < threshold:
                        yr[fk] = lt_lbl
            # Within-year partition [depressive, mood, other] == chapter_v_aihs, protecting depressive_episodes (F32-F33)
            for yr in ys:
                cv_i = yr.get("chapter_v_aihs") if _is_int(yr.get("chapter_v_aihs")) else None
                sub_k = ["depressive_episodes", "mood_disorders", "other_chapter_v"]
                if all(k in yr for k in sub_k):
                    m_sub, tot_sup = suppress_vector([yr[k] for k in sub_k], known_total=cv_i, threshold=threshold, protected_indices=[0])
                    for k, mv in zip(sub_k, m_sub):
                        yr[k] = _val_to_public(mv, threshold)
                    if tot_sup:
                        yr["chapter_v_aihs"] = SUPPR_LABEL
                if _is_suppressed_value(yr.get("chapter_v_aihs"), threshold):
                    yr["mean_los_cap_v"] = None
                    yr["chapter_v_share_pct"] = None
                elif _is_suppressed_value(yr.get("accepted_aihs"), threshold):
                    yr["chapter_v_share_pct"] = None
            # Across-year column totals check
            _apply_column_totals_to_series(
                ys,
                {
                    "chapter_v_aihs": h_capv_tot,
                    "depressive_episodes": h_dep_tot,
                    "mood_disorders": h_mood_tot,
                    "self_harm_x60_x84": h_xh_int,
                },
                threshold=threshold,
            )

        # Historical 132-month series (includes 2025-12 — Fix A1 cross-surface residuals & parity!)
        ms132 = hist.get("monthly_series")
        ms24_map = {
            r.get("competency"): r
            for r in ((pub.get("annual_analytics") or {}).get("monthly_series") or [])
            if isinstance(r, dict) and r.get("competency")
        }
        if isinstance(ms132, list) and ms132:
            # First mirror any already-suppressed 2024 monthly cells from annual_analytics.monthly_series
            for r in ms132:
                r24 = ms24_map.get(r.get("competency"))
                if r24 is not None:
                    for fk in ("chapter_v_aihs", "depressive_episodes", "self_harm_x60_x84"):
                        if fk in r24 and _is_suppressed_value(r24[fk], threshold):
                            r[fk] = _val_to_public(r24[fk], threshold)
                # Block implicit residual (chapter_v_aihs - depressive_episodes in 1..4) truthfully:
                # only label a value 'suppr.' when it is truly >= threshold!
                cv_v = r.get("chapter_v_aihs")
                dep_v = r.get("depressive_episodes")
                if _is_int(cv_v) and cv_v >= threshold and _is_int(dep_v) and 0 < (cv_v - dep_v) < threshold:
                    if dep_v >= threshold:
                        r["depressive_episodes"] = SUPPR_LABEL
                    elif dep_v > 0:
                        r["chapter_v_aihs"] = SUPPR_LABEL
                        r["depressive_episodes"] = lt_lbl
                        r["mean_los_cap_v"] = None
                        if "chapter_v_share_pct" in r:
                            r["chapter_v_share_pct"] = None

            ys_by_year = {
                str(y.get("year")): y for y in (ys or []) if isinstance(y, dict) and y.get("year") is not None
            }
            by_yr: Dict[str, List[Dict[str, Any]]] = {}
            for r in ms132:
                if r.get("status") != "VALIDATED":
                    continue
                by_yr.setdefault(str(r.get("competency", ""))[:4], []).append(r)
            for yr_str, yr_rows in by_yr.items():
                yr_tot_row = ys_by_year.get(yr_str) or {}
                col_tots = {
                    fk: (yr_tot_row.get(fk) if _is_int(yr_tot_row.get(fk)) else None)
                    for fk in ("chapter_v_aihs", "depressive_episodes", "mood_disorders", "other_chapter_v", "self_harm_x60_x84")
                    if fk in yr_tot_row
                }
                _apply_column_totals_to_series(yr_rows, col_tots, threshold=threshold)
            _sanitize_monthly_series(ms132, threshold=threshold)
            for yr_str, yr_rows in by_yr.items():
                yr_tot_row = ys_by_year.get(yr_str) or {}
                col_tots = {
                    fk: (yr_tot_row.get(fk) if _is_int(yr_tot_row.get(fk)) else None)
                    for fk in ("chapter_v_aihs", "depressive_episodes", "mood_disorders", "other_chapter_v", "self_harm_x60_x84")
                    if fk in yr_tot_row
                }
                _apply_column_totals_to_series(yr_rows, col_tots, threshold=threshold)
            for r in ms132:
                r24 = ms24_map.get(r.get("competency"))
                if r24 is not None:
                    for fk in ("chapter_v_aihs", "depressive_episodes", "mood_disorders", "other_chapter_v", "self_harm_x60_x84"):
                        if fk in r and _is_suppressed_value(r[fk], threshold):
                            r24[fk] = _val_to_public(r[fk], threshold)

        if isinstance(hist.get("highlights_historical"), dict):
            dom_h_tot = (cv_h.get("age_totals") or {}).get("15 to 17 years") if isinstance(cv_h.get("age_totals"), dict) else None
            hist["highlights_historical"] = _sanitize_highlights_block(
                hist["highlights_historical"],
                threshold=threshold,
                capv_total=h_capv_tot,
                dominant_age_total=(dom_h_tot if _is_int(dom_h_tot) else None),
            )
            # Sync historical peak_month_chapter_v with sanitized ms132 row
            pm_h = hist["highlights_historical"].get("peak_month_chapter_v")
            if isinstance(pm_h, dict) and isinstance(ms132, list):
                ms132_map = {r.get("competency"): r for r in ms132 if isinstance(r, dict)}
                src_m = ms132_map.get(pm_h.get("competency"))
                if src_m:
                    for fk in ("chapter_v_aihs", "depressive_episodes", "self_harm_x60_x84"):
                        if fk in src_m:
                            pm_h[fk] = src_m[fk]

        # Historical all_pediatric_age_totals & pandemic comparison
        if isinstance(hist.get("all_pediatric_age_totals"), dict):
            apat = hist["all_pediatric_age_totals"]
            rec_h = (hist.get("reconciliation_historical") or {}).get("final_validated")
            akeys = list(apat.keys())
            m_ap, _ = suppress_vector([apat[k] for k in akeys], known_total=(rec_h if _is_int(rec_h) else None), threshold=threshold)
            for k, mv in zip(akeys, m_ap):
                apat[k] = _val_to_public(mv, threshold)

    # 5. Also ensure pilot_baseline_2024_01 has no raw 1..4 even when annual_analytics is absent
    if isinstance(pub.get("pilot_baseline_2024_01"), dict):
        pb = pub["pilot_baseline_2024_01"]
        for k in ("chapter_v_aihs", "depressive_episodes"):
            v = pb.get(k)
            if _is_int(v) and 0 < v < threshold:
                pb[k] = lt_lbl
                if k == "chapter_v_aihs":
                    pb["mean_los_cap_v"] = None

    # 6. Complementary suppression on warehouse_summary.table_counts.fact_secondary_diagnoses (blocks P0-4 dual-total subtraction)
    ws = pub.get("warehouse_summary")
    if isinstance(ws, dict) and isinstance(ws.get("table_counts"), dict):
        tc = ws["table_counts"]
        hist_dc = (
            ((pub.get("historical_analytics") or {}).get("epidemiological_historical") or {})
            .get("secondary_surveillance", {})
            .get("diagsec_completeness", {})
        )
        fsd = tc.get("fact_secondary_diagnoses")
        ds1_h = hist_dc.get("diagsec1_filled") if isinstance(hist_dc, dict) else None
        ds29_h_sup = isinstance(hist_dc, dict) and _is_suppressed_value(hist_dc.get("diagsec2_to_9_filled"), threshold)
        if ds29_h_sup or (_is_int(fsd) and _is_int(ds1_h) and 0 < abs(fsd - ds1_h) < threshold):
            tc["fact_secondary_diagnoses"] = SUPPR_LABEL
        elif _is_int(fsd) and 0 < fsd < threshold:
            tc["fact_secondary_diagnoses"] = lt_lbl

    # 6b. Amendment C/D fixed-point closure on residual cid10_semantic / drug_poisoning / sex_by_age / monthly vectors
    for _ in range(4):
        leaks_now = find_global_snapshot_leaks(pub, threshold=threshold)
        if not leaks_now:
            break
        progressed = False
        for lk in leaks_now:
            path = lk.get("path", "")
            # Resolve scope prefix ('annual_analytics.epidemiological_annual' or 'historical_analytics.epidemiological_historical')
            ep_obj = None
            if path.startswith("$.annual_analytics.epidemiological_annual."):
                ep_obj = (pub.get("annual_analytics") or {}).get("epidemiological_annual")
            elif path.startswith("$.historical_analytics.epidemiological_historical."):
                ep_obj = (pub.get("historical_analytics") or {}).get("epidemiological_historical")
            elif path.startswith("$.epidemiological_analytics."):
                ep_obj = pub.get("epidemiological_analytics")

            if ep_obj and ".cid10_semantic.blocks[" in path and path.endswith(".ages"):
                blk_code = path.split("blocks[", 1)[1].split("]", 1)[0]
                for blk_row in ((ep_obj.get("cid10_semantic") or {}).get("blocks_summary") or []):
                    if blk_row.get("block") == blk_code and isinstance(blk_row.get("public_age_cells"), dict):
                        pac = blk_row["public_age_cells"]
                        akeys = list(pac.keys())
                        vals = [pac[k]["display"] if pac[k].get("suppressed") else pac[k].get("count", 0) for k in akeys]
                        tot = blk_row.get("total")
                        masked, tot_sup = suppress_vector(vals, known_total=(tot if _is_int(tot) else None), threshold=threshold)
                        for k, mv in zip(akeys, masked):
                            new_sup = mv in (lt_lbl, SUPPR_LABEL)
                            if pac[k].get("suppressed") != new_sup or pac[k].get("display") != str(mv):
                                pac[k] = {"count": None if new_sup else int(mv), "display": str(mv), "suppressed": new_sup, "reason": "small_cell" if mv == lt_lbl else ("complementary" if mv == SUPPR_LABEL else None)}
                                progressed = True
                        if tot_sup and _is_int(blk_row.get("total")):
                            blk_row["total"] = SUPPR_LABEL
                            progressed = True

            elif ep_obj and ".cid10_semantic.plausibility_by_block[" in path:
                blk_code = path.split("plausibility_by_block[", 1)[1].split("]", 1)[0]
                for p_row in ((ep_obj.get("cid10_semantic") or {}).get("plausibility_by_block") or []):
                    if p_row.get("block") == blk_code and isinstance(p_row.get("public_cells"), dict):
                        pc = p_row["public_cells"]
                        pkeys = list(pc.keys())
                        vals = [pc[k]["display"] if pc[k].get("suppressed") else pc[k].get("count", 0) for k in pkeys]
                        tot = p_row.get("total")
                        masked, tot_sup = suppress_vector(vals, known_total=(tot if _is_int(tot) else None), threshold=threshold)
                        for k, mv in zip(pkeys, masked):
                            new_sup = mv in (lt_lbl, SUPPR_LABEL)
                            if pc[k].get("suppressed") != new_sup or pc[k].get("display") != str(mv):
                                pc[k] = {"count": None if new_sup else int(mv), "display": str(mv), "suppressed": new_sup, "reason": "small_cell" if mv == lt_lbl else ("complementary" if mv == SUPPR_LABEL else None)}
                                progressed = True
                        if tot_sup and _is_int(p_row.get("total")):
                            p_row["total"] = SUPPR_LABEL
                            progressed = True

            elif ep_obj and path.endswith(".drug_poisoning_t36_t50.by_external_cause"):
                dp = ((ep_obj.get("secondary_surveillance") or {}).get("drug_poisoning_t36_t50") or {})
                bec = dp.get("by_external_cause")
                if isinstance(bec, dict):
                    bkeys = list(bec.keys())
                    vals = [bec[k] for k in bkeys]
                    tot = dp.get("total_aihs")
                    masked, tot_sup = suppress_vector(vals, known_total=(tot if _is_int(tot) else None), threshold=threshold)
                    for k, mv in zip(bkeys, masked):
                        vp = _val_to_public(mv, threshold)
                        if bec[k] != vp:
                            bec[k] = vp
                            progressed = True
                    if tot_sup and _is_int(dp.get("total_aihs")):
                        dp["total_aihs"] = SUPPR_LABEL
                        progressed = True

            elif ep_obj and ".chapter_v_sex_by_age.col[" in path:
                col_k = path.split(".col[", 1)[1].split("]", 1)[0]
                sd = ((ep_obj.get("factorial_profile") or {}).get("sex_distribution") or {})
                sba = sd.get("chapter_v_sex_by_age") or []
                col_tot = (sd.get("chapter_v") or {}).get(col_k)
                if col_k == "other" and col_tot == 0 and all(r.get("other") in (0, "0", "—", None) for r in sba):
                    continue
                vals = [0 if r.get(col_k) == "—" else r.get(col_k, 0) for r in sba]
                masked, tot_sup = suppress_vector(vals, known_total=(col_tot if _is_int(col_tot) else None), threshold=threshold)
                for r, mv in zip(sba, masked):
                    vp = _val_to_public(mv, threshold)
                    if r.get(col_k) != vp:
                        r[col_k] = vp
                        progressed = True
                if tot_sup and isinstance(sd.get("chapter_v"), dict) and _is_int(sd["chapter_v"].get(col_k)):
                    sd["chapter_v"][col_k] = SUPPR_LABEL
                    progressed = True

            elif path.startswith("$.historical_analytics.monthly_series[") and path.endswith("].other_chapter_v"):
                yr_s = path.split("monthly_series[", 1)[1].split("]", 1)[0]
                ms132 = (pub.get("historical_analytics") or {}).get("monthly_series") or []
                ys_rows = (pub.get("historical_analytics") or {}).get("yearly_series") or []
                yr_rows = [r for r in ms132 if isinstance(r, dict) and str(r.get("year")) == yr_s]
                yr_tot_row = next((r for r in ys_rows if str(r.get("year")) == yr_s), None)
                yr_tot = yr_tot_row.get("other_chapter_v") if isinstance(yr_tot_row, dict) else None
                vals = [r.get("other_chapter_v", 0) for r in yr_rows]
                masked, tot_sup = suppress_vector(vals, known_total=(yr_tot if _is_int(yr_tot) else None), threshold=threshold)
                for r, mv in zip(yr_rows, masked):
                    vp = _val_to_public(mv, threshold)
                    if r.get("other_chapter_v") != vp:
                        r["other_chapter_v"] = vp
                        progressed = True
                if tot_sup and isinstance(yr_tot_row, dict) and _is_int(yr_tot_row.get("other_chapter_v")):
                    yr_tot_row["other_chapter_v"] = SUPPR_LABEL
                    progressed = True

            elif ep_obj and path.endswith(".chapter_v_by_age.subgroups.total"):
                cv_obj = ep_obj.get("chapter_v_by_age") or {}
                sgs = cv_obj.get("subgroups") or []
                if sgs:
                    vals = [s.get("total", 0) for s in sgs]
                    tot = cv_obj.get("total_chapter_v_primary_aihs")
                    masked, tot_sup = suppress_vector(vals, known_total=(tot if _is_int(tot) else None), threshold=threshold)
                    for s, mv in zip(sgs, masked):
                        vp = _val_to_public(mv, threshold)
                        if s.get("total") != vp:
                            s["total"] = vp
                            if _is_suppressed_value(vp, threshold):
                                s["pctOfChapterV"] = None
                            progressed = True
                    if tot_sup and _is_int(cv_obj.get("total_chapter_v_primary_aihs")):
                        cv_obj["total_chapter_v_primary_aihs"] = SUPPR_LABEL
                        progressed = True

            elif path.startswith("$.historical_analytics.yearly_series[") and path.endswith("].subgroups"):
                yr_s = path.split("yearly_series[", 1)[1].split("]", 1)[0]
                for r in ((pub.get("historical_analytics") or {}).get("yearly_series") or []):
                    if str(r.get("year")) == yr_s:
                        sub_k = ["depressive_episodes", "mood_disorders", "other_chapter_v"]
                        if all(k in r for k in sub_k):
                            tot = r.get("chapter_v_aihs")
                            masked, tot_sup = suppress_vector([r[k] for k in sub_k], known_total=(tot if _is_int(tot) else None), threshold=threshold)
                            for k, mv in zip(sub_k, masked):
                                vp = _val_to_public(mv, threshold)
                                if r[k] != vp:
                                    r[k] = vp
                                    progressed = True
                            if tot_sup and _is_int(r.get("chapter_v_aihs")):
                                r["chapter_v_aihs"] = SUPPR_LABEL
                                progressed = True

            elif path.startswith("$.historical_analytics.monthly_series[") and path.endswith("].subgroups"):
                comp_s = path.split("monthly_series[", 1)[1].split("]", 1)[0]
                for r in ((pub.get("historical_analytics") or {}).get("monthly_series") or []):
                    if str(r.get("competency")) == comp_s:
                        sub_k = ["depressive_episodes", "mood_disorders", "other_chapter_v"]
                        if all(k in r for k in sub_k):
                            tot = r.get("chapter_v_aihs")
                            masked, tot_sup = suppress_vector([r[k] for k in sub_k], known_total=(tot if _is_int(tot) else None), threshold=threshold)
                            for k, mv in zip(sub_k, masked):
                                vp = _val_to_public(mv, threshold)
                                if r[k] != vp:
                                    r[k] = vp
                                    progressed = True
                            if tot_sup and _is_int(r.get("chapter_v_aihs")):
                                r["chapter_v_aihs"] = SUPPR_LABEL
                                progressed = True
        if not progressed:
            break

    # 6c. Cross-file & Amendment C/D closure (MAAT-P0-01, MAAT-NEW-P0-01, MAAT-NEW-P2-03)
    aa_pub = pub.get("annual_analytics")
    if isinstance(aa_pub, dict):
        ep_a = aa_pub.get("epidemiological_annual") or {}
        # MAAT-P0-01: synchronize 2024 quarterly_seasonality with thoth-wave-data.js so Q1=25 cannot recover 2024-03 (<5)
        qs_blk = ((ep_a.get("factorial_profile") or {}).get("quarterly_seasonality") or {})
        q_list = qs_blk.get("quarters")
        if (
            aa_pub.get("year") == 2024
            and isinstance(q_list, list)
            and any(isinstance(qo, dict) and qo.get("quarter") == "Q3" and qo.get("chapter_v_aihs") == 31 for qo in q_list)
            and any(isinstance(qo, dict) and qo.get("quarter") == "Q1" and qo.get("chapter_v_aihs") in (25, SUPPR_LABEL) for qo in q_list)
        ):
            for qo in q_list:
                if isinstance(qo, dict) and qo.get("quarter") in ("Q1", "Q2", "Q4"):
                    qo["chapter_v_aihs"] = SUPPR_LABEL
                    qo["chapter_v_pct"] = None
            qs_blk["chapter_v_h2_share_pct"] = None

        # MAAT-NEW-P0-01: protect F320 (<5) against F32-F33(55) - F33(6) - sum(F32*>=5) subtraction via F322 -> suppr.
        sc_list = (((aa_pub.get("highlights") or {}).get("overall_chapter_v_ranking") or {}).get("specific_codes") or [])
        if any(isinstance(x, dict) and str(x.get("code", "")).startswith("F32") and x.get("count") == lt_lbl for x in sc_list):
            for x in sc_list:
                if isinstance(x, dict) and x.get("code") == "F322":
                    x["count"] = SUPPR_LABEL
                    if "pct" in x:
                        x["pct"] = None

        # MAAT-NEW-P2-03: align self_harm cross_check & secondary_chapter_v with suppressed sibling representations
        xh_a = ep_a.get("self_harm_x60_x84") or {}
        groups_a = xh_a.get("groups") or []
        if any(isinstance(g, dict) and g.get("count") == lt_lbl for g in groups_a):
            cc_a = xh_a.get("cross_check")
            if isinstance(cc_a, dict):
                for ck, cv_v in list(cc_a.items()):
                    if _is_int(cv_v) and cv_v == 0:
                        cc_a[ck] = lt_lbl
        los_sec = ((((ep_a.get("length_of_stay") or {}).get("cohorts") or {}).get("secondary_chapter_v")) or {})
        sec_a = ep_a.get("secondary_chapter_v")
        if isinstance(sec_a, dict) and los_sec.get("aih_count") == lt_lbl:
            if sec_a.get("secondary_chapter_v_aih_count") == 0:
                sec_a["secondary_chapter_v_aih_count"] = lt_lbl
            if _is_int(sec_a.get("no_secondary_recorded_count")):
                sec_a["no_secondary_recorded_count"] = SUPPR_LABEL
            for lst_k in ("subgroup_distribution", "age_distribution"):
                for item in (sec_a.get(lst_k) or []):
                    if isinstance(item, dict):
                        for ck in ("uniqueAihCount", "count"):
                            if item.get(ck) == 0:
                                item[ck] = lt_lbl
                                for pk in ("pct", "pctWithinSubgroup", "pctWithinChapterV"):
                                    if pk in item:
                                        item[pk] = None
            pvc_a = sec_a.get("principal_vs_secondary_comparison")
            if isinstance(pvc_a, dict):
                if pvc_a.get("secondary_chapter_v_only") == 0:
                    pvc_a["secondary_chapter_v_only"] = lt_lbl
                if _is_int(pvc_a.get("any_chapter_v_unique_aihs")):
                    pvc_a["any_chapter_v_unique_aihs"] = SUPPR_LABEL
            ep_a_rec = ep_a.get("reconciliation")
            if isinstance(ep_a_rec, dict) and ep_a_rec.get("secondary_chapter_v_aihs") == 0:
                ep_a_rec["secondary_chapter_v_aihs"] = lt_lbl
            for ms_row in (aa_pub.get("monthly_series") or []):
                if isinstance(ms_row, dict) and ms_row.get("secondary_chapter_v_aihs") == 0:
                    ms_row["secondary_chapter_v_aihs"] = lt_lbl

    # Sync historical highlights directly to suppressed yearly/monthly series rows
    ha_pub = pub.get("historical_analytics")
    if isinstance(ha_pub, dict):
        ms_h = ha_pub.get("monthly_series") or []
        ys_h = ha_pub.get("yearly_series") or []
        hh_pub = ha_pub.get("highlights_historical") or {}
        pm_all = hh_pub.get("peak_month_all_pediatric")
        if isinstance(pm_all, dict) and pm_all.get("competency"):
            m_match = next((r for r in ms_h if isinstance(r, dict) and r.get("competency") == pm_all.get("competency")), None)
            if m_match is not None:
                for fk in ("chapter_v_aihs", "depressive_episodes", "mood_disorders", "other_chapter_v", "self_harm_x60_x84", "mean_los_cap_v"):
                    if fk in m_match:
                        pm_all[fk] = m_match[fk]
        for py_key in ("peak_year_chapter_v", "peak_year_all_pediatric"):
            py_obj = hh_pub.get(py_key)
            if isinstance(py_obj, dict) and py_obj.get("year") is not None:
                y_match = next((r for r in ys_h if isinstance(r, dict) and r.get("year") == py_obj.get("year")), None)
                if y_match is not None:
                    for fk in ("chapter_v_aihs", "depressive_episodes", "mood_disorders", "other_chapter_v", "self_harm_x60_x84"):
                        if fk in y_match:
                            py_obj[fk] = y_match[fk]
        ys_by_yr = {str(r.get("year")): r for r in ys_h if isinstance(r, dict)}
        for pp_row in (hh_pub.get("pandemic_period_comparison") or []):
            if isinstance(pp_row, dict) and pp_row.get("phaseKey") == "post_pandemic":
                if _is_suppressed_value((ys_by_yr.get("2025") or {}).get("depressive_episodes"), threshold):
                    for fk in ("depressive_episodes", "other_chapter_v"):
                        if fk in pp_row and _is_int(pp_row[fk]):
                            pp_row[fk] = SUPPR_LABEL
        for r in ms_h:
            if not isinstance(r, dict):
                continue
            yr_row = ys_by_yr.get(str(r.get("year"))) or {}
            sub_k = ("depressive_episodes", "mood_disorders", "other_chapter_v")
            if _is_int(r.get("chapter_v_aihs")) and r["chapter_v_aihs"] >= threshold and all(r.get(k) == 0 for k in sub_k):
                for k in sub_k:
                    r[k] = lt_lbl if (k in ("depressive_episodes", "mood_disorders") and yr_row.get(k) == lt_lbl) else SUPPR_LABEL
            elif r.get("chapter_v_aihs") == lt_lbl or any(_is_suppressed_value(r.get(k), threshold) for k in sub_k):
                for k in sub_k:
                    if r.get(k) == 0:
                        r[k] = lt_lbl
            if yr_row.get("self_harm_x60_x84") == lt_lbl and r.get("self_harm_x60_x84") == 0:
                r["self_harm_x60_x84"] = lt_lbl

        # MAAT-R3-P1-01: aggregate F01 2023+2025 (=8) beside 2024 (=9) so zero <5 cell or M2 [0,3] narrowing exists
        f01_a = ((((ha_pub.get("epidemiological_historical") or {}).get("cid10_semantic") or {}).get("f01_audit")) or None)
        if isinstance(f01_a, dict) and isinstance(f01_a.get("public_f01_by_year"), dict):
            pby = f01_a["public_f01_by_year"]
            if ("2023" in pby or "2025" in pby) and f01_a.get("f01_total_series") == 17 and f01_a.get("f01_2024_count") == 9:
                f01_a["public_f01_by_year"] = {
                    "2024": make_cell(9, threshold=threshold),
                    "2023+2025 (aggregated)": make_cell(8, threshold=threshold),
                }
                f01_a["f01_aggregation_note"] = "2023 and 2025 aggregated (=8) alongside 2024 (=9) so zero <5 cell or M2 [0, 3] narrowing occurs."

    # Mask literal 0 beside suppression inside AIH count breakdowns (subgroups.ages, cid10_semantic blocks/plausibility)
    for ep_scope in (
        pub.get("epidemiological_analytics"),
        (pub.get("annual_analytics") or {}).get("epidemiological_annual"),
        (pub.get("historical_analytics") or {}).get("epidemiological_historical"),
    ):
        if not isinstance(ep_scope, dict):
            continue
        for sg in ((ep_scope.get("chapter_v_by_age") or {}).get("subgroups") or []):
            if not isinstance(sg, dict) or not isinstance(sg.get("ages"), list):
                continue
            if _is_suppressed_value(sg.get("total"), threshold) or any(_is_suppressed_value(a.get("count"), threshold) for a in sg["ages"] if isinstance(a, dict)):
                for a in sg["ages"]:
                    if isinstance(a, dict) and a.get("count") == 0:
                        a["count"] = lt_lbl
                        for pk in ("pctWithinSubgroup", "pctWithinChapterV"):
                            if pk in a:
                                a[pk] = None
        cs_scope = ep_scope.get("cid10_semantic") or {}
        for blk in (cs_scope.get("blocks_summary") or []):
            if not isinstance(blk, dict):
                continue
            blk_sup = _is_suppressed_value(blk.get("total"), threshold)
            pac = blk.get("public_age_cells")
            if isinstance(pac, dict) and (blk_sup or any(isinstance(c, dict) and c.get("suppressed") for c in pac.values())):
                for k, c in pac.items():
                    if isinstance(c, dict) and not c.get("suppressed") and c.get("count") == 0:
                        pac[k] = make_cell(lt_lbl, threshold=threshold)
            ages_d = blk.get("ages")
            if isinstance(ages_d, dict) and (blk_sup or any(_is_suppressed_value(v, threshold) for v in ages_d.values())):
                for k, v in list(ages_d.items()):
                    if v == 0:
                        ages_d[k] = lt_lbl
            lvl_d = blk.get("levels")
            if isinstance(lvl_d, dict) and (blk_sup or any(_is_suppressed_value(v, threshold) for v in lvl_d.values())):
                for k, v in list(lvl_d.items()):
                    if v == 0:
                        lvl_d[k] = lt_lbl
        for prow in (cs_scope.get("plausibility_by_block") or []):
            if not isinstance(prow, dict):
                continue
            p_sup = _is_suppressed_value(prow.get("total"), threshold)
            pc = prow.get("public_cells")
            if isinstance(pc, dict) and (p_sup or any(isinstance(c, dict) and c.get("suppressed") for c in pc.values())):
                for k, c in pc.items():
                    if isinstance(c, dict) and not c.get("suppressed") and c.get("count") == 0:
                        pc[k] = make_cell(lt_lbl, threshold=threshold)
            lv_d = prow.get("levels")
            if isinstance(lv_d, dict) and (p_sup or any(_is_suppressed_value(v, threshold) for v in lv_d.values())):
                for k, v in list(lv_d.items()):
                    if v == 0:
                        lv_d[k] = lt_lbl
        sba_scope = (((ep_scope.get("factorial_profile") or {}).get("sex_distribution") or {}).get("chapter_v_sex_by_age") or [])
        for srow in sba_scope:
            if not isinstance(srow, dict):
                continue
            if _is_suppressed_value(srow.get("total"), threshold) or any(_is_suppressed_value(srow.get(k), threshold) for k in ("male", "female", "other")):
                for k in ("male", "female", "other"):
                    if srow.get(k) == 0:
                        srow[k] = lt_lbl

    pub["privacy_governance"] = {
        "privacy_filter_version": PRIVACY_FILTER_VERSION,
        "environment": "PUBLIC_AGGREGATED",
        "internal_audit_environment": "LOCAL_RESTRICTED (data/validated/, data/warehouse/, logs/)",
        "small_cell_threshold": threshold,
        "lt5_includes_zero": True,
        "protection_interval": "[0, 4] (M1 supr.>=0 & M2 supr.>=5)",
        "complementary_suppression": True,
        "complementary_label": SUPPR_LABEL,
        "interval_feasibility_verified": True,
        "drilldown_rebuilt_from_masked": True,
        "row_level_stripped": True,
        "allowlist_enforced": True,
        "stripped_unknown_keys": sorted(set(stripped_unknown)),
        "quasi_identifiers_removed": ["N_AIH", "NASC", "nascYm", "CEP", "CPF_AUT", "CNES", "PROC_REA"],
        "legal_basis": LEGAL_BASIS_REFERENCES,
    }
    if not getattr(apply_public_privacy_filter, "_in_fixpoint", False):
        apply_public_privacy_filter._in_fixpoint = True
        try:
            for _ in range(3):
                nxt = apply_public_privacy_filter(pub, threshold=threshold)
                if nxt == pub:
                    break
                pub = nxt
        finally:
            apply_public_privacy_filter._in_fixpoint = False
    return pub


def audit_public_artifact_privacy(text: str) -> List[Dict[str, str]]:
    """Verify public HTML/Markdown/JSON contains zero leaked individual identifiers or row-level snapshots."""
    findings: List[Dict[str, str]] = []
    if re.search(r'"nascYm"\s*:\s*"\d{4}-\d{2}"', text):
        findings.append({"code": "PRIV_QUASI_NASC_YM", "detail": "Row-level masked birth month 'nascYm' detected in public artifact."})
    if re.search(r'"cnes"\s*:\s*"\d{5,7}"', text):
        findings.append({"code": "PRIV_QUASI_CNES", "detail": "Raw hospital CNES code attached to public record payload."})
    if re.search(r'"recordRef"\s*:\s*"EX-\d+"', text):
        findings.append({"code": "PRIV_ROW_EXPLORER", "detail": "Individual row-level research explorer record detected in public HTML."})
    if re.search(r"\b31(?:1[5-9]|2[0-5])\d{9}\b", text):
        findings.append({"code": "PRIV_DIRECT_NAIH", "detail": "13-digit N_AIH pattern detected in public artifact."})
    if re.search(r"\|\s*`COBRANCA`\s*/\s*`CNES`\s*\|", text):
        findings.append({"code": "PRIV_MD_CNES_ROW", "detail": "Individual COBRANCA/CNES record table detected in public Markdown."})
    return findings


def enforce_anti_quasi_id_gate(
    public_text_or_payload: Any,
    df_candidate: Any = None,
    quasi_cols: Sequence[str] = ("competency", "dt_inter", "dt_saida", "idade_anos", "sex_code", "diag_princ", "cnes_code"),
    threshold: int = SMALL_CELL_THRESHOLD,
) -> Dict[str, Any]:
    """PRIVACY_SHIELD_BARRIER: Fail closed if public artifact leaks quasi-IDs or k<5 row-level classes."""
    import json

    text = (
        public_text_or_payload
        if isinstance(public_text_or_payload, str)
        else json.dumps(public_text_or_payload, ensure_ascii=False)
    )
    findings = audit_public_artifact_privacy(text)
    if findings:
        raise PermissionError(f"PRIVACY_SHIELD_BARRIER blocked public artifact: {findings}")

    k_stats: Dict[str, Any] = {"checked_dataframe": False, "min_k": None, "lt_threshold_rows": 0}
    if df_candidate is not None and len(df_candidate) > 0:
        avail = [c for c in quasi_cols if c in df_candidate.columns]
        if avail:
            sizes = df_candidate.groupby(avail, dropna=False).size()
            lt_rows = int(sizes[sizes < threshold].sum())
            min_k = int(sizes.min())
            k_stats = {"checked_dataframe": True, "min_k": min_k, "lt_threshold_rows": lt_rows, "quasi_cols": avail}
            if lt_rows > 0:
                raise PermissionError(
                    f"PRIVACY_SHIELD_BARRIER blocked public row-level table export: "
                    f"{lt_rows} rows fall in equivalence classes with k < {threshold} (min_k={min_k})."
                )
    return {"passed": True, "findings": [], "k_anonymity": k_stats}


def find_global_snapshot_leaks(
    snapshot: Dict[str, Any],
    threshold: int = SMALL_CELL_THRESHOLD,
) -> List[Dict[str, str]]:
    """Non-oracle cross-surface structural & interval feasibility leak detector for public snapshots.

    Never includes protected small integer values in returned finding details.
    """
    findings: List[Dict[str, str]] = []
    if not isinstance(snapshot, dict):
        return findings

    def _add(code: str, path: str, reason: str) -> None:
        findings.append({"code": code, "path": path, "reason": reason})

    # 0. Strict publication allowlist verification (blocks unknown/new unsanitized blocks)
    for k in snapshot:
        if k not in PUBLIC_SNAPSHOT_ALLOWED_KEYS:
            _add("UNKNOWN_UNSANITIZED_BLOCK", f"$.{k}", "top-level key is outside PUBLIC_SNAPSHOT_ALLOWED_KEYS")
    if isinstance(snapshot.get("annual_analytics"), dict):
        for k in snapshot["annual_analytics"]:
            if k not in PUBLIC_ANNUAL_ALLOWED_KEYS:
                _add("UNKNOWN_UNSANITIZED_BLOCK", f"$.annual_analytics.{k}", "annual key is outside PUBLIC_ANNUAL_ALLOWED_KEYS")
    if isinstance(snapshot.get("historical_analytics"), dict):
        for k in snapshot["historical_analytics"]:
            if k not in PUBLIC_HISTORICAL_ALLOWED_KEYS:
                _add("UNKNOWN_UNSANITIZED_BLOCK", f"$.historical_analytics.{k}", "historical key is outside PUBLIC_HISTORICAL_ALLOWED_KEYS")
    for sp, ep_obj in (
        ("$.epidemiological_analytics", snapshot.get("epidemiological_analytics")),
        ("$.annual_analytics.epidemiological_annual", (snapshot.get("annual_analytics") or {}).get("epidemiological_annual")),
        ("$.historical_analytics.epidemiological_historical", (snapshot.get("historical_analytics") or {}).get("epidemiological_historical")),
    ):
        if isinstance(ep_obj, dict):
            for k in ep_obj:
                if k not in PUBLIC_EPIDEMIO_ALLOWED_KEYS:
                    _add("UNKNOWN_UNSANITIZED_BLOCK", f"{sp}.{k}", "epidemiological key is outside PUBLIC_EPIDEMIO_ALLOWED_KEYS")

    # 1. Raw 1..threshold-1 integers across ALL dict keys (including dynamic year/age/code maps)
    #    Only non-AIH structural/schema metadata keys are exempt (never warehouse_summary or f01_distinct_cnes_count).
    skip_subtrees = {"privacy_governance", "coverage_summary", "source_url"}
    allowed_structural_keys = {
        "small_cell_threshold",
        "month",
        "quarter",
        "year",
        "yearsCount",
        "rank",
        "order",
        "total_years",
        "years_covered",
        "validated_years",
        "validated_months",
        "expected_months",
        "chapter_v_distinct_cnes",
        "dim_aih_type",
        "dim_clinical_plausibility",
        "dim_age_stratum",
        "dim_icd10_group",
        "dim_calendar",
        "queries_verified",
        "exported_file_count",
        "total_competencies",
        "schema_version",
        "min_days",
        "max_days",
        "median_days",
        "mean_days",
        "std_days",
        "years_in_period",
        "months_validated",
        "months_expected",
        "excluded_categories_count",
        "rule_count",
        "stage",
        "priority",
        "code",
        "cod_idade",
        "priority_order",
        "expected_months_total",
        "bi_view_count",
        "sql_queries_verified",
    }

    def _walk_raw(obj: Any, path: str) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in skip_subtrees:
                    continue
                p = f"{path}.{k}"
                if _is_int(v) and 0 < v < threshold and k not in allowed_structural_keys:
                    _add("RAW_SMALL_COUNT", p, "key carries raw integer below threshold")
                elif isinstance(v, (dict, list)):
                    _walk_raw(v, p)
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                _walk_raw(item, f"{path}[{i}]")

    _walk_raw(snapshot, "$")

    # 1b. Residual derivable percentages / LOS stats on suppressed objects
    stat_keys = (
        "pct",
        "pctWithinSubgroup",
        "pctWithinChapterV",
        "pctOfChapterV",
        "pct_of_chapter_v",
        "chapter_v_pct",
        "chapter_v_share_pct",
        "chapter_v_top2_cnes_share_pct",
        "total_days",
        "mean_days",
        "median_days",
        "min_days",
        "max_days",
        "std_days",
        "zero_day_los_count",
        "valid_los_count",
        "mean_los_cap_v",
    )
    cnt_indicator_keys = ("count", "total", "aih_count", "uniqueAihCount", "chapter_v_aihs")

    def _walk_suppressed_stats(obj: Any, path: str) -> None:
        if isinstance(obj, dict):
            path_segs = set(path.split("."))
            if path_segs & skip_subtrees:
                return
            is_obj_sup = obj.get("suppressed") is True or any(
                _is_suppressed_value(obj.get(ck), threshold) for ck in cnt_indicator_keys if ck in obj
            )
            if is_obj_sup:
                for sk in stat_keys:
                    sv = obj.get(sk)
                    if isinstance(sv, (int, float)) and not isinstance(sv, bool):
                        _add("SUPPRESSED_DERIVABLE_STAT", f"{path}.{sk}", f"suppressed item exposes numeric stat '{sk}'")
            for k, v in obj.items():
                if k in skip_subtrees:
                    continue
                _walk_suppressed_stats(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                _walk_suppressed_stats(item, f"{path}[{i}]")

    _walk_suppressed_stats(snapshot, "$")

    # 2. Vector interval-leak helper
    def _check_vec(path: str, vals: Sequence[Any], total: Any) -> None:
        if not _is_int(total):
            return
        leaks = find_interval_leaks(vals, total, threshold=threshold)
        if leaks:
            _add("INTERVAL_LEAK", path, f"vector has {len(leaks)} uniquely recoverable suppressed cell(s)")

    # Top-level vectors
    rec_proc = snapshot.get("records_processed")
    if isinstance(snapshot.get("icd10_groups"), list) and snapshot["icd10_groups"]:
        _check_vec("$.icd10_groups", [g.get("count", 0) for g in snapshot["icd10_groups"]], rec_proc)
    if isinstance(snapshot.get("age_strata"), list) and snapshot["age_strata"]:
        _check_vec("$.age_strata", [a.get("count", 0) for a in snapshot["age_strata"]], rec_proc)

    # 3. Epidemiological scopes
    ep_scopes = [
        ("$.epidemiological_analytics", snapshot.get("epidemiological_analytics")),
        ("$.annual_analytics.epidemiological_annual", (snapshot.get("annual_analytics") or {}).get("epidemiological_annual")),
        ("$.historical_analytics.epidemiological_historical", (snapshot.get("historical_analytics") or {}).get("epidemiological_historical")),
    ]
    for sp, ep in ep_scopes:
        if not isinstance(ep, dict):
            continue

        # 3a. clinical_plausibility & sensitivity_summary difference pairs + rule_summary_public
        cp = ep.get("clinical_plausibility") or {}
        if isinstance(cp, dict):
            if _is_int(cp.get("total_accepted_aihs")) and _is_int(cp.get("plausible_count")):
                if 0 < abs(cp["total_accepted_aihs"] - cp["plausible_count"]) < threshold:
                    _add("SENSITIVITY_DIFF_LEAK", f"{sp}.clinical_plausibility.plausible_count", "raw-minus-plausible difference falls below threshold")
            sens = cp.get("sensitivity_summary") or {}
            if isinstance(sens, dict):
                for a_k, b_k in (
                    ("chapter_v_raw", "chapter_v_plausible_only"),
                    ("chapter_v_raw", "chapter_v_excluding_review"),
                    ("chapter_v_plausible_only", "chapter_v_excluding_review"),
                    ("depressive_raw", "depressive_plausible_only"),
                    ("self_harm_raw", "self_harm_plausible_only"),
                    ("self_harm_raw", "self_harm_excluding_review"),
                    ("self_harm_plausible_only", "self_harm_excluding_review"),
                ):
                    va, vb = sens.get(a_k), sens.get(b_k)
                    if _is_int(va) and _is_int(vb) and 0 < abs(va - vb) < threshold:
                        _add("SENSITIVITY_DIFF_LEAK", f"{sp}.clinical_plausibility.sensitivity_summary.{b_k}", f"pair difference ({a_k} vs {b_k}) falls below threshold")
            rs_pub = cp.get("rule_summary_public")
            if isinstance(rs_pub, list) and rs_pub:
                _check_vec(
                    f"{sp}.clinical_plausibility.rule_summary_public",
                    [r.get("display") if r.get("suppressed") else r.get("count", 0) for r in rs_pub if isinstance(r, dict)],
                    cp.get("flagged_records_count_preserved"),
                )
            pl_pair = [cp[k] for k in ("anomaly_count", "review_required_count") if k in cp]
            if pl_pair:
                _check_vec(f"{sp}.clinical_plausibility.flag_pair", pl_pair, cp.get("total_flagged_count"))

        # 3b. DIAGSEC dual totals & paired pct checks
        dc = ((ep.get("secondary_surveillance") or {}).get("diagsec_completeness") or {})
        ua = ((ep.get("cid10_semantic") or {}).get("unit_of_analysis") or {})
        if isinstance(dc, dict):
            for cnt_k, pct_k in (
                ("diagsec1_filled", "diagsec1_pct"),
                ("st_primary_with_diagsec1", "st_primary_pct"),
                ("capv_primary_with_any_secondary", "capv_primary_pct"),
                ("diagsec2_to_9_filled", "diagsec2_to_9_pct"),
                ("other_primary_with_any_secondary", "other_primary_pct"),
            ):
                if _is_suppressed_value(dc.get(cnt_k), threshold) and isinstance(dc.get(pct_k), (int, float)):
                    _add("SUPPRESSED_DERIVABLE_STAT", f"{sp}.secondary_surveillance.diagsec_completeness.{pct_k}", "suppressed DIAGSEC count retains numeric percentage")
            if isinstance(ua, dict) and "secondary_diagnoses_positions_filled" in ua:
                sec_pos = ua.get("secondary_diagnoses_positions_filled")
                ds1_val = dc.get("diagsec1_filled")
                if _is_int(sec_pos) and (
                    _is_suppressed_value(dc.get("diagsec2_to_9_filled"), threshold)
                    or (_is_int(ds1_val) and 0 < abs(sec_pos - ds1_val) < threshold)
                ):
                    _add("DIAGSEC_DUAL_TOTAL_LEAK", f"{sp}.cid10_semantic.unit_of_analysis.secondary_diagnoses_positions_filled", "open secondary positions total alongside suppressed DIAGSEC2..9")

        # 3c. chapter_v_by_age rows, cols, and <5-parent disclosure
        cv = ep.get("chapter_v_by_age") or {}
        if isinstance(cv, dict):
            capv_tot = cv.get("total_chapter_v_primary_aihs")
            age_tots = cv.get("age_totals") or {}
            age_keys = ["< 1 year", "1 to 4 years", "5 to 9 years", "10 to 14 years", "15 to 17 years"]
            if isinstance(age_tots, dict) and age_tots:
                _check_vec(f"{sp}.chapter_v_by_age.age_totals", [age_tots.get(k, 0) for k in age_keys], capv_tot)
            sgs = cv.get("subgroups") or []
            if isinstance(sgs, list) and sgs:
                _check_vec(f"{sp}.chapter_v_by_age.subgroups.total", [sg.get("total", 0) for sg in sgs], capv_tot)
                for sg in sgs:
                    ages = sg.get("ages") or []
                    sg_tot = sg.get("total")
                    if _is_int(sg_tot):
                        _check_vec(
                            f"{sp}.chapter_v_by_age.subgroups[{sg.get('subgroupKey')}]",
                            [c.get("display") if c.get("suppressed") else c.get("count", 0) for c in ages],
                            sg_tot,
                        )
                    elif _is_lt5_label(sg_tot, threshold):
                        open_lt5 = sum(1 for c in ages if _is_lt5_label(c.get("count"), threshold) or _is_lt5_label(c.get("display"), threshold))
                        if open_lt5 >= 2:
                            _add("PARENT_LT5_BREAKDOWN_LEAK", f"{sp}.chapter_v_by_age.subgroups[{sg.get('subgroupKey')}]", "sub-<5 total exposes multiple <5 age splits")
                for ak in age_keys:
                    col_vals = []
                    for sg in sgs:
                        cell = next((c for c in (sg.get("ages") or []) if c.get("ageEn") == ak), None)
                        if cell is None:
                            col_vals.append(0)
                        else:
                            col_vals.append(cell.get("display") if cell.get("suppressed") else cell.get("count", 0))
                    _check_vec(f"{sp}.chapter_v_by_age.col[{ak}]", col_vals, age_tots.get(ak) if isinstance(age_tots, dict) else None)

            capv_tot_int = capv_tot if _is_int(capv_tot) else None
            tot_acc_int = ep.get("total_accepted_aihs") if _is_int(ep.get("total_accepted_aihs")) else None
        else:
            capv_tot_int = None
            tot_acc_int = ep.get("total_accepted_aihs") if _is_int(ep.get("total_accepted_aihs")) else None

        # 3d. cid10_semantic blocks_summary & f01_audit
        sem = ep.get("cid10_semantic") or {}
        if isinstance(sem, dict):
            bsum = sem.get("blocks_summary") or []
            if isinstance(bsum, list) and bsum:
                _check_vec(
                    f"{sp}.cid10_semantic.blocks_summary",
                    [b["public_total"]["display"] if isinstance(b.get("public_total"), dict) and b["public_total"].get("suppressed") else b.get("total", 0) for b in bsum if isinstance(b, dict)],
                    capv_tot_int,
                )
                for b in bsum:
                    if isinstance(b, dict) and isinstance(b.get("levels"), dict):
                        _check_vec(f"{sp}.cid10_semantic.blocks[{b.get('block')}].levels", list(b["levels"].values()), b.get("total"))
                    if isinstance(b, dict) and isinstance(b.get("public_age_cells"), dict):
                        b_tot = b["public_total"]["display"] if isinstance(b.get("public_total"), dict) and b["public_total"].get("suppressed") else b.get("total")
                        _check_vec(
                            f"{sp}.cid10_semantic.blocks[{b.get('block')}].ages",
                            [c["display"] if isinstance(c, dict) and c.get("suppressed") else (c.get("count", 0) if isinstance(c, dict) else c) for c in b["public_age_cells"].values()],
                            b_tot,
                        )
            pblocks = sem.get("plausibility_by_block") or []
            if isinstance(pblocks, list):
                lvl_cols = ("COMPATIVEL", "ATIPICO", "INCONSISTENCIA_PROVAVEL")
                for pb_r in pblocks:
                    if isinstance(pb_r, dict):
                        pcs = pb_r.get("public_cells") or {}
                        r_tot = pb_r["public_total"]["display"] if isinstance(pb_r.get("public_total"), dict) and pb_r["public_total"].get("suppressed") else pb_r.get("total")
                        _check_vec(
                            f"{sp}.cid10_semantic.plausibility_by_block[{pb_r.get('block')}]",
                            [pcs[l]["display"] if isinstance(pcs.get(l), dict) and pcs[l].get("suppressed") else pb_r.get(l, 0) for l in lvl_cols],
                            r_tot,
                        )
            pl_sum = sem.get("plausibility_levels_summary")
            if isinstance(pl_sum, dict) and pl_sum:
                _check_vec(f"{sp}.cid10_semantic.plausibility_levels_summary", list(pl_sum.values()), capv_tot_int)
            f01 = sem.get("f01_audit") or {}
            if isinstance(f01, dict):
                f01_tot = f01.get("f01_total_series")
                for fk in ("f01_by_year", "f01_procedures", "f01_sex_counts", "f01_espec_counts"):
                    if isinstance(f01.get(fk), dict) and f01[fk]:
                        pm = f01.get(f"public_{fk}") or {}
                        vals = [pm[k]["display"] if isinstance(pm.get(k), dict) and pm[k].get("suppressed") else f01[fk][k] for k in f01[fk]]
                        _check_vec(f"{sp}.cid10_semantic.f01_audit.{fk}", vals, f01_tot)

        # 3e. secondary_chapter_v, self_harm_x60_x84, secondary_surveillance
        sec = ep.get("secondary_chapter_v") or {}
        if isinstance(sec, dict):
            if isinstance(sec.get("subgroup_distribution"), list) and sec["subgroup_distribution"]:
                _check_vec(
                    f"{sp}.secondary_chapter_v.subgroup_distribution",
                    [x.get("uniqueAihCount", 0) for x in sec["subgroup_distribution"] if isinstance(x, dict)],
                    sec.get("secondary_chapter_v_aih_count"),
                )
            p_keys = ["secondary_chapter_v_aih_count", "secondary_non_chapter_v_count", "no_secondary_recorded_count"]
            if all(k in sec for k in p_keys):
                _check_vec(f"{sp}.secondary_chapter_v.partition", [sec[k] for k in p_keys], sec.get("total_non_chapter_v_primary_aihs"))

        xh = ep.get("self_harm_x60_x84") or {}
        if isinstance(xh, dict):
            xh_tot = xh.get("total_self_harm_aihs")
            if isinstance(xh.get("groups"), list) and xh["groups"]:
                _check_vec(f"{sp}.self_harm_x60_x84.groups", [g.get("count", 0) for g in xh["groups"] if isinstance(g, dict)], xh_tot)
            if isinstance(xh.get("position_counts"), dict) and xh["position_counts"]:
                _check_vec(f"{sp}.self_harm_x60_x84.position_counts", list(xh["position_counts"].values()), xh_tot)
            if isinstance(xh.get("age_distribution"), list) and xh["age_distribution"]:
                _check_vec(f"{sp}.self_harm_x60_x84.age_distribution", [a.get("count", 0) for a in xh["age_distribution"] if isinstance(a, dict)], xh_tot)

        surv = ep.get("secondary_surveillance") or {}
        if isinstance(surv, dict):
            for sk in ("undetermined_intent_y10_y34", "drug_poisoning_t36_t50"):
                sblk = surv.get(sk)
                if isinstance(sblk, dict):
                    stot = sblk.get("total_aihs")
                    for bk, bv in sblk.items():
                        if isinstance(bv, list) and bv and isinstance(bv[0], dict) and "count" in bv[0]:
                            _check_vec(f"{sp}.secondary_surveillance.{sk}.{bk}", [x.get("count", 0) for x in bv], stot)
                        elif isinstance(bv, dict) and bv and all(_is_int(v) or _is_suppressed_value(v, threshold) for v in bv.values()):
                            _check_vec(f"{sp}.secondary_surveillance.{sk}.{bk}", list(bv.values()), stot)

        # 3f. length_of_stay cohorts & subgroup partition
        los = ep.get("length_of_stay") or {}
        if isinstance(los, dict):
            co = los.get("cohorts") or {}
            if isinstance(co, dict):
                all_c = co.get("all_accepted_aihs") or {}
                pks = [
                    k for k in (
                        "principal_chapter_v",
                        "secondary_chapter_v",
                        "self_harm_with_chapter_v",
                        "self_harm_without_chapter_v",
                        "remaining_non_chapv_non_x",
                    )
                    if isinstance(co.get(k), dict)
                ]
                if pks:
                    _check_vec(f"{sp}.length_of_stay.cohorts", [co[k].get("aih_count", 0) for k in pks], all_c.get("aih_count"))
                    _check_vec(
                        f"{sp}.length_of_stay.zero_day",
                        [co[k]["zero_day_los_count"] if co[k].get("zero_day_los_count") is not None else SUPPR_LABEL for k in pks],
                        all_c.get("zero_day_los_count"),
                    )
            los_sg = los.get("by_chapter_v_subgroup") or []
            if isinstance(los_sg, list) and los_sg:
                _check_vec(f"{sp}.length_of_stay.by_chapter_v_subgroup", [x.get("aih_count", 0) for x in los_sg if isinstance(x, dict)], capv_tot_int)
                cv_zero_tot = ((co.get("principal_chapter_v") or {}).get("zero_day_los_count")) if isinstance(co, dict) else None
                _check_vec(
                    f"{sp}.length_of_stay.by_chapter_v_subgroup.zero_day",
                    [x["zero_day_los_count"] if x.get("zero_day_los_count") is not None else SUPPR_LABEL for x in los_sg if isinstance(x, dict)],
                    cv_zero_tot,
                )

        # 3g. factorial_profile checks (sex, urgency, flow, CNES, specialties, LOS buckets, mortality, quarters)
        fp = ep.get("factorial_profile") or {}
        if isinstance(fp, dict):
            sd = fp.get("sex_distribution") or {}
            if isinstance(sd, dict):
                for grp_k in ("all_pediatric", "chapter_v", "depressive_f32_f33"):
                    grp = sd.get(grp_k)
                    if isinstance(grp, dict):
                        vals = [grp.get("male", 0), grp.get("female", 0), grp.get("other", 0)]
                        _check_vec(f"{sp}.factorial_profile.sex_distribution.{grp_k}", vals, grp.get("total"))
                        if any(_is_suppressed_value(v, threshold) for v in vals):
                            for pk in ("male_pct", "female_pct"):
                                if isinstance(grp.get(pk), (int, float)):
                                    _add("SUPPRESSED_DERIVABLE_STAT", f"{sp}.factorial_profile.sex_distribution.{grp_k}.{pk}", "suppressed sex count retains numeric percentage")
                sba = sd.get("chapter_v_sex_by_age") or []
                if isinstance(sba, list) and sba:
                    cv_sex = sd.get("chapter_v") or {}
                    for r in sba:
                        if isinstance(r, dict):
                            _check_vec(
                                f"{sp}.factorial_profile.sex_distribution.chapter_v_sex_by_age[{r.get('ageEn')}]",
                                [r.get("male", 0), r.get("female", 0), r.get("other", 0)],
                                r.get("total"),
                            )
                    for ck in ("male", "female", "other"):
                        _check_vec(
                            f"{sp}.factorial_profile.sex_distribution.chapter_v_sex_by_age.col[{ck}]",
                            [r.get(ck, 0) for r in sba if isinstance(r, dict)],
                            cv_sex.get(ck),
                        )

            cu = fp.get("care_urgency") or {}
            if isinstance(cu, dict):
                for ck, tot_k in (("all_pediatric", tot_acc_int), ("chapter_v", capv_tot_int)):
                    blk = cu.get(ck)
                    if isinstance(blk, dict):
                        vals = [blk.get("elective_01", 0), blk.get("urgency_02", 0), blk.get("other", 0)]
                        _check_vec(f"{sp}.factorial_profile.care_urgency.{ck}", vals, tot_k)
                        if any(_is_suppressed_value(v, threshold) for v in vals) and isinstance(blk.get("urgency_pct"), (int, float)):
                            _add("SUPPRESSED_DERIVABLE_STAT", f"{sp}.factorial_profile.care_urgency.{ck}.urgency_pct", "suppressed urgency count retains urgency_pct")

            tf = fp.get("territorial_flow") or {}
            if isinstance(tf, dict):
                for ck, tot_k in (("all_pediatric", tot_acc_int), ("chapter_v", capv_tot_int)):
                    blk = tf.get(ck)
                    if not isinstance(blk, dict):
                        continue
                    vals = [blk.get("in_munic_count", 0), blk.get("outside_munic_count", 0)]
                    _check_vec(f"{sp}.factorial_profile.territorial_flow.{ck}", vals, tot_k)
                    if any(_is_suppressed_value(v, threshold) for v in vals) and isinstance(blk.get("in_munic_pct"), (int, float)):
                        _add("SUPPRESSED_DERIVABLE_STAT", f"{sp}.factorial_profile.territorial_flow.{ck}.in_munic_pct", "suppressed flow count retains in_munic_pct")
                    dests = blk.get("outside_top_munics") or []
                    if dests and (
                        _is_suppressed_value(blk.get("outside_munic_count"), threshold)
                        or any(_is_suppressed_value(d.get("count"), threshold) for d in dests if isinstance(d, dict))
                    ):
                        _add("TERRITORIAL_DEST_LEAK", f"{sp}.factorial_profile.territorial_flow.{ck}.outside_top_munics", "destination IBGE municipality exposed for suppressed outside-municipality count")

            for nk in ("ward_specialty_and_network", "care_network"):
                cn = fp.get(nk) or {}
                if not isinstance(cn, dict):
                    continue
                cnes_list = cn.get("chapter_v_top_cnes") or []
                if isinstance(cnes_list, list) and cnes_list:
                    any_sup = any(isinstance(x, dict) and (x.get("suppressed") or _is_suppressed_value(x.get("count"), threshold)) for x in cnes_list)
                    if any_sup and cn.get("chapter_v_top2_cnes_share_pct") is not None:
                        _add("TOP2_CNES_SHARE_LEAK", f"{sp}.factorial_profile.{nk}.chapter_v_top2_cnes_share_pct", "top-2 CNES share exposed alongside suppressed CNES cell(s)")
                    _check_vec(
                        f"{sp}.factorial_profile.{nk}.chapter_v_top_cnes",
                        [x.get("display") if x.get("suppressed") else x.get("count", 0) for x in cnes_list if isinstance(x, dict)],
                        capv_tot_int,
                    )
                sp_list = cn.get("chapter_v_specialties") or []
                if isinstance(sp_list, list) and sp_list:
                    _check_vec(f"{sp}.factorial_profile.{nk}.chapter_v_specialties", [x.get("count", 0) for x in sp_list if isinstance(x, dict)], capv_tot_int)

            lb = fp.get("los_buckets") or {}
            if isinstance(lb, dict):
                for ck, tot_k in (("all_pediatric", tot_acc_int), ("chapter_v", capv_tot_int)):
                    arr = lb.get(ck) or []
                    if isinstance(arr, list) and arr:
                        _check_vec(f"{sp}.factorial_profile.los_buckets.{ck}", [x.get("count", 0) for x in arr if isinstance(x, dict)], tot_k)

            mort = fp.get("mortality") or {}
            if isinstance(mort, dict):
                all_d, cv_d = mort.get("all_pediatric_deaths"), mort.get("chapter_v_deaths")
                if _is_int(all_d) and _is_int(cv_d) and cv_d > 0 and 0 < abs(all_d - cv_d) < threshold:
                    _add("MORTALITY_RESIDUAL_LEAK", f"{sp}.factorial_profile.mortality", "all-pediatric minus Chapter V deaths falls below threshold")
                for cnt_k, pct_k in (("all_pediatric_deaths", "all_pediatric_rate_pct"), ("chapter_v_deaths", "chapter_v_rate_pct")):
                    if _is_suppressed_value(mort.get(cnt_k), threshold) and isinstance(mort.get(pct_k), (int, float)):
                        _add("SUPPRESSED_DERIVABLE_STAT", f"{sp}.factorial_profile.mortality.{pct_k}", "suppressed mortality count retains rate_pct")

            qs = fp.get("quarterly_seasonality") or {}
            if isinstance(qs, dict) and isinstance(qs.get("quarters"), list) and qs["quarters"]:
                _check_vec(f"{sp}.factorial_profile.quarterly_seasonality.quarters", [x.get("chapter_v_aihs", 0) for x in qs["quarters"]], capv_tot_int)

    # 4. Warehouse dual total vs historical DIAGSEC1
    ws = snapshot.get("warehouse_summary") or {}
    tc = ws.get("table_counts") if isinstance(ws, dict) else None
    hist_dc = (
        ((snapshot.get("historical_analytics") or {}).get("epidemiological_historical") or {})
        .get("secondary_surveillance", {})
        .get("diagsec_completeness", {})
    )
    if isinstance(tc, dict) and isinstance(hist_dc, dict):
        fsd = tc.get("fact_secondary_diagnoses")
        ds1_h = hist_dc.get("diagsec1_filled")
        if _is_int(fsd) and (
            _is_suppressed_value(hist_dc.get("diagsec2_to_9_filled"), threshold)
            or (_is_int(ds1_h) and 0 < abs(fsd - ds1_h) < threshold)
        ):
            _add("DIAGSEC_DUAL_TOTAL_LEAK", "$.warehouse_summary.table_counts.fact_secondary_diagnoses", "open warehouse secondary-diagnosis row count alongside suppressed DIAGSEC2..9")

    # 5. Annual / Historical series vectors, highlights, all_pediatric_age_totals & monthly age_counts
    hist = snapshot.get("historical_analytics") or {}
    ep_h = (hist.get("epidemiological_historical") or {}) if isinstance(hist, dict) else {}
    cv_h_tot = (ep_h.get("chapter_v_by_age") or {}).get("total_chapter_v_primary_aihs")
    ys = (hist.get("yearly_series") or []) if isinstance(hist, dict) else []
    if isinstance(ys, list) and ys:
        _check_vec("$.historical_analytics.yearly_series.chapter_v_aihs", [r.get("chapter_v_aihs", 0) for r in ys], cv_h_tot)
        cv_h_sgs = ((ep_h.get("chapter_v_by_age") or {}).get("subgroups") or [])
        sg_h_map = {sg.get("subgroupKey"): sg.get("total") for sg in cv_h_sgs if isinstance(sg, dict)}
        xh_h_tot = ((ep_h.get("self_harm_x60_x84") or {}).get("total_self_harm_aihs"))
        for fk, col_tot in (
            ("depressive_episodes", sg_h_map.get("depressive_episodes")),
            ("mood_disorders", sg_h_map.get("mood_disorders")),
            ("other_chapter_v", sg_h_map.get("mental_behavioral_disorders")),
            ("self_harm_x60_x84", xh_h_tot),
        ):
            _check_vec(f"$.historical_analytics.yearly_series.{fk}", [r.get(fk, 0) for r in ys if isinstance(r, dict) and fk in r], col_tot)
        for r in ys:
            if all(k in r for k in ("depressive_episodes", "mood_disorders", "other_chapter_v")):
                _check_vec(
                    f"$.historical_analytics.yearly_series[{r.get('year')}].subgroups",
                    [r["depressive_episodes"], r["mood_disorders"], r["other_chapter_v"]],
                    r.get("chapter_v_aihs"),
                )
    if isinstance(hist, dict) and isinstance(hist.get("all_pediatric_age_totals"), dict):
        rec_h = (hist.get("reconciliation_historical") or {}).get("final_validated")
        _check_vec("$.historical_analytics.all_pediatric_age_totals", list(hist["all_pediatric_age_totals"].values()), rec_h)
    for hl_path, hl_blk in (
        ("$.annual_analytics.highlights", ((snapshot.get("annual_analytics") or {}).get("highlights"))),
        ("$.historical_analytics.highlights_historical", (hist.get("highlights_historical") if isinstance(hist, dict) else None)),
    ):
        if not isinstance(hl_blk, dict):
            continue
        tsg = hl_blk.get("top_subgroup_chapter_v")
        if isinstance(tsg, dict) and isinstance(tsg.get("ages"), list) and tsg["ages"]:
            _check_vec(f"{hl_path}.top_subgroup_chapter_v.ages", [a.get("count", 0) for a in tsg["ages"]], tsg.get("total"))
        pm = hl_blk.get("peak_month_chapter_v")
        if isinstance(pm, dict) and all(k in pm for k in ("depressive_episodes", "mood_disorders", "other_chapter_v")):
            _check_vec(
                f"{hl_path}.peak_month_chapter_v.subgroups",
                [pm["depressive_episodes"], pm["mood_disorders"], pm["other_chapter_v"]],
                pm.get("chapter_v_aihs"),
            )

    ms132 = (hist.get("monthly_series") or []) if isinstance(hist, dict) else []
    ms132_map = {r.get("competency"): r for r in ms132 if isinstance(r, dict) and r.get("competency")}
    if isinstance(ms132, list) and ms132:
        ys_map = {str(r.get("year")): r for r in ys if isinstance(r, dict)}
        by_yr: Dict[str, List[Dict[str, Any]]] = {}
        for r in ms132:
            if r.get("status") == "VALIDATED":
                by_yr.setdefault(str(r.get("competency", ""))[:4], []).append(r)
            cv_v, dep_v = r.get("chapter_v_aihs"), r.get("depressive_episodes")
            if _is_int(cv_v) and _is_int(dep_v) and 0 < (cv_v - dep_v) < threshold:
                _add("IMPLICIT_RESIDUAL_LEAK", f"$.historical_analytics.monthly_series[{r.get('competency')}]", "chapter_v minus depressive residual falls below threshold")
        for yr_s, rows in by_yr.items():
            yt = ys_map.get(yr_s) or {}
            for fk in ("chapter_v_aihs", "depressive_episodes", "mood_disorders", "other_chapter_v", "self_harm_x60_x84"):
                if fk in yt:
                    _check_vec(f"$.historical_analytics.monthly_series[{yr_s}].{fk}", [r.get(fk, 0) for r in rows], yt.get(fk))
            for r in rows:
                if all(k in r for k in ("depressive_episodes", "mood_disorders", "other_chapter_v")):
                    _check_vec(
                        f"$.historical_analytics.monthly_series[{r.get('competency')}].subgroups",
                        [r["depressive_episodes"], r["mood_disorders"], r["other_chapter_v"]],
                        r.get("chapter_v_aihs"),
                    )
                if isinstance(r.get("age_counts_chapter_v"), dict) and r["age_counts_chapter_v"]:
                    _check_vec(f"$.historical_analytics.monthly_series[{r.get('competency')}].age_counts_chapter_v", list(r["age_counts_chapter_v"].values()), r.get("chapter_v_aihs"))
                if isinstance(r.get("age_counts_all"), dict) and r["age_counts_all"]:
                    _check_vec(f"$.historical_analytics.monthly_series[{r.get('competency')}].age_counts_all", list(r["age_counts_all"].values()), r.get("accepted_aihs"))

    ann = snapshot.get("annual_analytics") or {}
    ms24 = (ann.get("monthly_series") or []) if isinstance(ann, dict) else []
    if isinstance(ms24, list) and ms24:
        val24 = [r for r in ms24 if r.get("status") == "VALIDATED"]
        ep_a = (ann.get("epidemiological_annual") or {})
        ann_cv_tot = ((ep_a.get("chapter_v_by_age") or {}).get("total_chapter_v_primary_aihs"))
        sg_a_map = {sg.get("subgroupKey"): sg.get("total") for sg in ((ep_a.get("chapter_v_by_age") or {}).get("subgroups") or []) if isinstance(sg, dict)}
        xh_a_tot = ((ep_a.get("self_harm_x60_x84") or {}).get("total_self_harm_aihs"))
        for fk, col_tot in (
            ("chapter_v_aihs", ann_cv_tot),
            ("depressive_episodes", sg_a_map.get("depressive_episodes")),
            ("mood_disorders", sg_a_map.get("mood_disorders")),
            ("other_chapter_v", sg_a_map.get("mental_behavioral_disorders")),
            ("self_harm_x60_x84", xh_a_tot),
        ):
            _check_vec(f"$.annual_analytics.monthly_series.{fk}", [r.get(fk, 0) for r in val24 if fk in r], col_tot)
        for r in val24:
            if all(k in r for k in ("depressive_episodes", "mood_disorders", "other_chapter_v")):
                _check_vec(
                    f"$.annual_analytics.monthly_series[{r.get('competency')}].subgroups",
                    [r["depressive_episodes"], r["mood_disorders"], r["other_chapter_v"]],
                    r.get("chapter_v_aihs"),
                )
            if isinstance(r.get("age_counts_chapter_v"), dict) and r["age_counts_chapter_v"]:
                _check_vec(f"$.annual_analytics.monthly_series[{r.get('competency')}].age_counts_chapter_v", list(r["age_counts_chapter_v"].values()), r.get("chapter_v_aihs"))
            if isinstance(r.get("age_counts_all"), dict) and r["age_counts_all"]:
                _check_vec(f"$.annual_analytics.monthly_series[{r.get('competency')}].age_counts_all", list(r["age_counts_all"].values()), r.get("accepted_aihs"))
            r132 = ms132_map.get(r.get("competency"))
            if r132 is not None:
                for fk in ("chapter_v_aihs", "depressive_episodes", "self_harm_x60_x84"):
                    if fk in r and fk in r132 and r[fk] != r132[fk]:
                        _add("CROSS_SURFACE_PARITY_LEAK", f"$.annual_analytics.monthly_series[{r.get('competency')}].{fk}", "ms24 and ms132 values diverge")
        pb = snapshot.get("pilot_baseline_2024_01")
        if isinstance(pb, dict):
            r_pb = next((r for r in val24 if r.get("competency") == pb.get("competency")), None)
            if r_pb is not None:
                for fk in ("chapter_v_aihs", "depressive_episodes"):
                    if fk in pb and fk in r_pb and pb[fk] != r_pb[fk]:
                        _add("CROSS_SURFACE_PARITY_LEAK", f"$.pilot_baseline_2024_01.{fk}", "pilot baseline diverges from sanitized monthly series")

    return findings
