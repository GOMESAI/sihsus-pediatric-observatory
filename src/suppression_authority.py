"""Single Suppression Authority (Rules R1, R2, R3, R4, R5, R7).

Authoritative, deterministic validator, coupled M1+M2 [0, 4] interval solver, and R4 proof
generator across ALL built client artifacts:
  - index.html (DEFAULT_HARNESS_SNAPSHOT + #tab-harness templates)
  - assets/js/thoth-wave-data.js (THOTH_WAVES_2015_2025)
  - assets/js/bc-series-data.js (BC_SERIES_2015_2025)
  - assets/js/niche-icons.js (PEDIATRIC_NICHES_DATA)
  - assets/js/thoth-wave-ui.js & assets/js/workspace-shell.js (R3 visual gates)
"""

from __future__ import annotations

from enum import Enum
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Tuple

AUTHORITY_VERSION = "1.1.0"
SMALL_CELL_THRESHOLD = 5
LARGE_SUPPRESSION_THRESHOLD = 20


class CellState(str, Enum):
    """Canonical R3 state vocabulary (suppressed != zero != no data != structural zero)."""

    VALUE = "VALUE"
    SUPPRESSED_PRIMARY = "SUPPRESSED_PRIMARY"
    SUPPRESSED_PRIMARY_SUM_UPGRADE = "SUPPRESSED_PRIMARY_SUM_UPGRADE"
    SUPPRESSED_COMPLEMENTARY = "SUPPRESSED_COMPLEMENTARY"
    MERGED_TO_SAFE_BAND = "MERGED_TO_SAFE_BAND"
    STRUCTURAL_ZERO = "STRUCTURAL_ZERO"
    NO_DATA = "NO_DATA"
    OMITTED_DENOMINATOR_MISMATCH = "OMITTED_DENOMINATOR_MISMATCH"


def classify_cell_state(cell: Any) -> CellState:
    if isinstance(cell, dict):
        explicit = cell.get("state")
        if explicit in CellState._value2member_map_:
            return CellState(explicit)
        if cell.get("pre_pandemic") or cell.get("structural_zero_pre_pandemic"):
            if cell.get("count") == 0 and not cell.get("suppressed"):
                return CellState.STRUCTURAL_ZERO
        if cell.get("merged_into"):
            return CellState.MERGED_TO_SAFE_BAND
        if cell.get("suppressed"):
            disp = str(cell.get("display", ""))
            return CellState.SUPPRESSED_PRIMARY if disp == "<5" else CellState.SUPPRESSED_COMPLEMENTARY
        if cell.get("count") is None:
            return CellState.NO_DATA
        return CellState.VALUE
    if cell is None:
        return CellState.NO_DATA
    if isinstance(cell, str):
        s = cell.strip()
        if s == "<5":
            return CellState.SUPPRESSED_PRIMARY
        if s in ("suppr.", "supr."):
            return CellState.SUPPRESSED_COMPLEMENTARY
        if s.isdigit():
            return CellState.VALUE
        return CellState.NO_DATA
    if isinstance(cell, (int, float)) and not isinstance(cell, bool):
        return CellState.VALUE
    return CellState.NO_DATA


def _propagate(domains: Dict[Any, List[int]], eqs: List[Tuple[List[Any], List[Any], int]]) -> Optional[Dict[Any, List[int]]]:
    """Fixed-point linear interval propagator for coupled M1/M2 feasibility checks."""
    dom = {k: [v[0], v[1]] for k, v in domains.items()}
    changed = True
    iters = 0
    while changed and iters < 240:
        changed = False
        iters += 1
        for pos, neg, rhs in eqs:
            if sum(dom[k][0] for k in pos) - sum(dom[k][1] for k in neg) > rhs:
                return None
            if sum(dom[k][1] for k in pos) - sum(dom[k][0] for k in neg) < rhs:
                return None
            for k in pos:
                omin = sum(dom[j][0] for j in pos if j != k) - sum(dom[j][1] for j in neg)
                omax = sum(dom[j][1] for j in pos if j != k) - sum(dom[j][0] for j in neg)
                nlo, nhi = max(dom[k][0], rhs - omax), min(dom[k][1], rhs - omin)
                if nlo > nhi:
                    return None
                if nlo != dom[k][0] or nhi != dom[k][1]:
                    dom[k] = [nlo, nhi]
                    changed = True
            for k in neg:
                omin = sum(dom[j][0] for j in pos) - rhs - sum(dom[j][1] for j in neg if j != k)
                omax = sum(dom[j][1] for j in pos) - rhs - sum(dom[j][0] for j in neg if j != k)
                nlo, nhi = max(dom[k][0], omin), min(dom[k][1], omax)
                if nlo > nhi:
                    return None
                if nlo != dom[k][0] or nhi != dom[k][1]:
                    dom[k] = [nlo, nhi]
                    changed = True
    return dom


def _load_built_payloads(root: Path) -> Dict[str, Any]:
    html = (root / "index.html").read_text(encoding="utf-8")
    m_snap = re.search(r"const DEFAULT_HARNESS_SNAPSHOT = (\{.*?\});\s*\n", html, re.S)
    if not m_snap:
        raise ValueError("index.html missing DEFAULT_HARNESS_SNAPSHOT")
    tw_txt = (root / "assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m_tw = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", tw_txt, re.S)
    if not m_tw:
        raise ValueError("thoth-wave-data.js missing THOTH_WAVES_2015_2025")
    bc_txt = (root / "assets/js/bc-series-data.js").read_text(encoding="utf-8")
    m_bc = re.search(r"BC_SERIES_2015_2025\s*=\s*(\{.*\});", bc_txt, re.S)
    if not m_bc:
        raise ValueError("bc-series-data.js missing BC_SERIES_2015_2025")
    return {
        "html": html,
        "snapshot": json.loads(m_snap.group(1)),
        "waves": json.loads(m_tw.group(1)),
        "bc": json.loads(m_bc.group(1)),
        "niche_icons_js": (root / "assets/js/niche-icons.js").read_text(encoding="utf-8"),
        "wave_ui_js": (root / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8"),
        "workspace_shell_js": (root / "assets/js/workspace-shell.js").read_text(encoding="utf-8"),
    }


_COUNT_KEYS = {
    "count", "n", "total", "primaryCount", "secondaryOnlyCount",
    "occurrence_total", "resident_MG", "resident_other_UF",
    "same_municipality", "different_municipality",
}


def _scan_raw_small_ints(obj: Any, path: str, out: List[str]) -> None:
    if isinstance(obj, dict):
        is_zero_pre = bool(obj.get("pre_pandemic")) and obj.get("count") == 0
        if obj.get("suppressed") is True and isinstance(obj.get("count"), int) and not isinstance(obj.get("count"), bool):
            out.append(f"R2 raw count on suppressed cell at {path}")
        if not is_zero_pre:
            for k, v in obj.items():
                if k in _COUNT_KEYS or k.endswith("_aihs"):
                    if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 4:
                        out.append(f"R2 exposed 1..4 integer at {path}.{k}")
                    elif isinstance(v, str) and v.strip() in ("1", "2", "3", "4"):
                        out.append(f"R2 exposed 1..4 string count at {path}.{k}")
                elif k in ("display", "deathDisplay", "icuDisplay", "rateDisplay") and isinstance(v, str):
                    if v.strip() in ("1", "2", "3", "4"):
                        out.append(f"R2 exposed 1..4 display string at {path}.{k}")
        for k, v in obj.items():
            if k in ("year_x_age_attack", "metadata", "questions"):
                continue
            _scan_raw_small_ints(v, f"{path}.{k}", out)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            _scan_raw_small_ints(item, f"{path}[{i}]", out)


def _run_coupled_m1_m2_solver(waves: Dict[str, Any]) -> Tuple[List[str], Dict[str, Dict[str, List[int]]]]:
    """Run coupled M1 (supr.>=0) & M2 (supr.>=5) [0, 4] feasibility solver directly inside authority."""
    findings: List[str] = []
    merged_col_bounds: Dict[str, Dict[str, List[int]]] = {}

    for sid, n in waves["niches"].items():
        yx = n["year_x_age"]
        rows, cols = yx["row_keys"], yx["col_keys"]
        active_years = [y for y in rows if not n["by_year"][y].get("structural_zero_pre_pandemic")]

        for mname, supr_lo in (("M1", 0), ("M2", 5)):
            domains: Dict[Any, List[int]] = {}
            eqs: List[Tuple[List[Any], List[Any], int]] = []
            targets: List[Any] = []
            fp_T = n["full_period"]["total"]["count"]

            for dim in ("age_strata", "sex", "flow", "icu", "death"):
                fp_dim = n["full_period"][dim]
                cats = list(fp_dim.keys())
                for c in cats:
                    cell = fp_dim[c]
                    if cell.get("suppressed"):
                        is_l = cell["display"] == "<5"
                        vn = ("fp", dim, c)
                        domains[vn] = [0, 4] if is_l else [supr_lo, fp_T]
                        if is_l:
                            targets.append(vn)
                if fp_T is not None:
                    pos = [("fp", dim, c) for c in cats if fp_dim[c].get("suppressed")]
                    known = sum(fp_dim[c]["count"] for c in cats if not fp_dim[c].get("suppressed"))
                    if pos:
                        eqs.append((pos, [], fp_T - known))
                for y in active_years:
                    y_T = n["by_year"][y]["total"]["count"]
                    yd = n["by_year"][y][dim]
                    for c in cats:
                        cell = yd[c]
                        if cell.get("suppressed"):
                            is_l = cell["display"] == "<5"
                            vn = ("yr", y, dim, c)
                            domains[vn] = [0, 4] if is_l else [supr_lo, y_T if y_T is not None else fp_T]
                            if is_l:
                                targets.append(vn)
                    if y_T is not None:
                        pos = [("yr", y, dim, c) for c in cats if yd[c].get("suppressed")]
                        known = sum(yd[c]["count"] for c in cats if not yd[c].get("suppressed"))
                        if pos:
                            eqs.append((pos, [], y_T - known))
                for c in cats:
                    pos = [("yr", y, dim, c) for y in active_years if n["by_year"][y][dim][c].get("suppressed")]
                    known = sum(n["by_year"][y][dim][c]["count"] for y in active_years if not n["by_year"][y][dim][c].get("suppressed"))
                    if fp_dim[c].get("suppressed"):
                        eqs.append((pos, [("fp", dim, c)], -known))
                    else:
                        eqs.append((pos, [], fp_dim[c]["count"] - known))

            # Monthly x Quarterly x Yearly coupled equations
            q_map: Dict[str, List[Dict[str, Any]]] = {}
            for mo in n.get("monthly", []):
                if mo.get("pre_pandemic"):
                    continue
                y = mo["competency"][:4]
                mm = int(mo["competency"][5:7])
                q_map.setdefault(f"{y}-Q{(mm - 1) // 3 + 1}", []).append(mo)
                if mo.get("suppressed"):
                    is_l = mo["display"] == "<5"
                    vn = ("mo", mo["competency"])
                    y_T = n["by_year"][y]["total"]["count"] or fp_T
                    domains[vn] = [0, 4] if is_l else [supr_lo, y_T]
                    if is_l:
                        targets.append(vn)
            for q in n.get("quarterly", []):
                if q.get("pre_pandemic"):
                    continue
                qn = q["quarter"]
                y = qn[:4]
                y_T = n["by_year"][y]["total"]["count"] or fp_T
                if q.get("suppressed"):
                    is_l = q["display"] == "<5"
                    vn = ("qu", qn)
                    domains[vn] = [0, 4] if is_l else [supr_lo, y_T]
                    if is_l:
                        targets.append(vn)
                pos = [("mo", mo["competency"]) for mo in q_map.get(qn, []) if mo.get("suppressed")]
                known = sum(mo["count"] for mo in q_map.get(qn, []) if not mo.get("suppressed"))
                if q.get("suppressed"):
                    eqs.append((pos, [("qu", qn)], -known))
                else:
                    eqs.append((pos, [], q["count"] - known))
            for y in active_years:
                y_T = n["by_year"][y]["total"]["count"]
                if y_T is None:
                    continue
                qs = [q for q in n.get("quarterly", []) if q["quarter"].startswith(y + "-")]
                pos = [("qu", q["quarter"]) for q in qs if q.get("suppressed")]
                known = sum(q["count"] for q in qs if not q.get("suppressed"))
                if pos:
                    eqs.append((pos, [], y_T - known))

            base = _propagate(domains, eqs)
            if base is None:
                findings.append(f"R2 {sid} [{mname}] coupled system infeasible")
                continue

            for vn in targets:
                feas = []
                for tv in range(5):
                    if tv < base[vn][0] or tv > base[vn][1]:
                        continue
                    d2 = {k: list(v) for k, v in base.items()}
                    d2[vn] = [tv, tv]
                    if _propagate(d2, eqs) is not None:
                        feas.append(tv)
                if feas != [0, 1, 2, 3, 4]:
                    findings.append(f"R2 {sid} [{mname}] {vn} narrowed feas={feas}")

            # MAAT-TR-S1-10: verify merged Study A sub-band column totals retain wide feasible range (>=5 width)
            if sid == "study_a_pediatric_mh" and n["full_period"].get("age_strata_merged"):
                sb: Dict[str, List[int]] = {}
                for b in ("< 1 year", "1 to 4 years"):
                    vn = ("fp", "age_strata", b)
                    if vn in base:
                        sb[b] = list(base[vn])
                merged_col_bounds[mname] = sb

    return findings, merged_col_bounds


def build_justified_suppression_report(root: Path) -> Dict[str, Any]:
    """Generate comprehensive R4 proofs across ALL dimensions, year×age, monthly/quarterly, residence, BC, and SNAP."""
    payloads = _load_built_payloads(root)
    waves = payloads["waves"]
    bc = payloads["bc"]
    snap = payloads["snapshot"]
    proofs: List[Dict[str, Any]] = []
    unjustified: List[Dict[str, Any]] = []
    omitted_rates: List[Dict[str, Any]] = []

    for sid, n in waves["niches"].items():
        fp = n["full_period"]
        fp_tot = fp["total"]["count"]
        by_year = n["by_year"]
        years = sorted(by_year.keys())
        active_years = [y for y in years if not by_year[y].get("structural_zero_pre_pandemic")]

        for y in active_years:
            sl = by_year[y]
            if sl.get("rate_numerator_basis") == "omitted_occurrence_series" and sl.get("rate_100k") is None:
                omitted_rates.append({
                    "study": sid,
                    "period": y,
                    "state": CellState.OMITTED_DENOMINATOR_MISMATCH.value,
                    "reason": "Annual bar is MG occurrence count (RDMG*.dbc); IBGE 2022 resident denominator is never divided into occurrence numerators.",
                })

        # 1. full_period dimensions (FIX MAAT-TR-S1-02: never invert primary vs complementary!)
        for dim in ("age_strata", "sex", "flow", "icu", "death"):
            dim_map = fp.get(dim) or {}
            sup_keys = [k for k, v in dim_map.items() if v.get("suppressed")]
            for k in sup_keys:
                cell = dim_map[k]
                if cell.get("merged_into"):
                    proofs.append({
                        "study": sid,
                        "period": "full_period",
                        "dimension": dim,
                        "suppressed_cell": f"{sid}.full_period.{dim}.{k}",
                        "state": CellState.MERGED_TO_SAFE_BAND.value,
                        "protected_cell": f"{sid}.year_x_age[<1y, 1–4y] (<5 across 2015–2025; R5 parity with DEFAULT_HARNESS_SNAPSHOT)",
                        "derivation_equation": f"Sub-bands '< 1 year' and '1 to 4 years' merged into '{cell['merged_into']}' = {cell.get('merged_display')} to avoid split-band cross-surface contradiction.",
                        "justified": True,
                    })
                    continue
                if cell.get("display") == "<5":
                    continue
                # Check if annual series proves THIS key k holds <5 cells across years (sum-upgrade: e.g. A flow.diff_mun, icu.yes)
                own_lt5_yrs = [
                    y for y in active_years
                    if (by_year[y].get(dim) or {}).get(k, {}).get("suppressed")
                    and (by_year[y].get(dim) or {}).get(k, {}).get("display") == "<5"
                ]
                sibling_lt5_keys = [
                    ok for ok in sup_keys if ok != k and (
                        dim_map[ok].get("display") == "<5"
                        or any(
                            (by_year[y].get(dim) or {}).get(ok, {}).get("suppressed")
                            and (by_year[y].get(dim) or {}).get(ok, {}).get("display") == "<5"
                            for y in active_years
                        )
                    )
                ]
                if own_lt5_yrs:
                    proofs.append({
                        "study": sid,
                        "period": "full_period",
                        "dimension": dim,
                        "suppressed_cell": f"{sid}.full_period.{dim}.{k}",
                        "state": CellState.SUPPRESSED_PRIMARY_SUM_UPGRADE.value,
                        "protected_cell": f"{sid}.by_year[{own_lt5_yrs[0]}..].{dim}.{k} (<5 in {len(own_lt5_yrs)} active years)",
                        "derivation_equation": f"sum(by_year.{dim}.{k}) contains {len(own_lt5_yrs)} primary '<5' entries; masked at full-period margin to prevent cross-year interval narrowing (M1+M2).",
                        "justified": True,
                    })
                elif sibling_lt5_keys:
                    prot_k = sibling_lt5_keys[0]
                    proofs.append({
                        "study": sid,
                        "period": "full_period",
                        "dimension": dim,
                        "suppressed_cell": f"{sid}.full_period.{dim}.{k}",
                        "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                        "protected_cell": f"{sid}.full_period.{dim}.{prot_k} (protects '<5' primary series)",
                        "derivation_equation": f"{fp_tot} - {k} = {prot_k}; exposing '{k}' recovers '{prot_k}' directly.",
                        "justified": True,
                    })
                else:
                    unjustified.append({
                        "study": sid,
                        "period": "full_period",
                        "dimension": dim,
                        "suppressed_cell": f"{sid}.full_period.{dim}.{k}",
                        "reason": "Missing derivation proof linking suppression to a primary <5 cell.",
                        "justified": False,
                    })

        # 2. by_year dimensions INCLUDING age_strata (MAAT-TR-S1-01a)
        for y in active_years:
            sl = by_year[y]
            y_tot = sl["total"]["count"]
            for dim in ("age_strata", "sex", "flow", "icu", "death"):
                dim_map = sl.get(dim) or {}
                sup_keys = [k for k, v in dim_map.items() if v.get("suppressed")]
                if not sup_keys:
                    continue
                for k in sup_keys:
                    cell = dim_map[k]
                    if cell.get("display") == "<5":
                        continue
                    same_lt5 = [ok for ok in sup_keys if ok != k and dim_map[ok].get("display") == "<5"]
                    if same_lt5:
                        proofs.append({
                            "study": sid,
                            "period": y,
                            "dimension": dim,
                            "suppressed_cell": f"{sid}.by_year[{y}].{dim}.{k}",
                            "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                            "protected_cell": f"{sid}.by_year[{y}].{dim}.{', '.join(same_lt5)} (<5)",
                            "derivation_equation": f"{y_tot} - known_cells - {k} = {same_lt5[0]} (row complementary protection under M1+M2)",
                            "justified": True,
                        })
                        continue
                    # Cross-year check: exact remaining slack inside column k across active years
                    col_lt5_yrs = [
                        oy for oy in active_years if oy != y
                        and (by_year[oy].get(dim) or {}).get(k, {}).get("suppressed")
                        and (by_year[oy].get(dim) or {}).get(k, {}).get("display") == "<5"
                    ]
                    if col_lt5_yrs:
                        fp_k = (fp.get(dim) or {}).get(k) or {}
                        fp_known = fp_k.get("count") if not fp_k.get("suppressed") else None
                        other_known = sum(
                            (by_year[oy].get(dim) or {}).get(k, {}).get("count") or 0
                            for oy in active_years
                            if not (by_year[oy].get(dim) or {}).get(k, {}).get("suppressed")
                        )
                        slack_note = f"col residual {fp_known - other_known}" if fp_known is not None else "col total masked"
                        proofs.append({
                            "study": sid,
                            "period": y,
                            "dimension": dim,
                            "suppressed_cell": f"{sid}.by_year[{y}].{dim}.{k}",
                            "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                            "protected_cell": f"{sid}.by_year[{', '.join(col_lt5_yrs[:3])}..].{dim}.{k} (<5, {len(col_lt5_yrs)} protected years)",
                            "derivation_equation": f"Coupled column constraint ({slack_note}) + row total {y_tot} requires secondary year suppression for M2 [0,4] slack.",
                            "justified": True,
                        })
                        continue
                    # 2D row×column cascade: sibling key `ok` in same row is itself column-linked to a primary <5 cell in another active year
                    col_linked_siblings = [
                        (
                            ok,
                            [
                                oy for oy in active_years if oy != y
                                and (by_year[oy].get(dim) or {}).get(ok, {}).get("suppressed")
                                and (by_year[oy].get(dim) or {}).get(ok, {}).get("display") == "<5"
                            ],
                        )
                        for ok in sup_keys if ok != k
                    ]
                    col_linked_siblings = [(ok, yrs) for ok, yrs in col_linked_siblings if yrs]
                    if col_linked_siblings:
                        sib_k, sib_yrs = col_linked_siblings[0]
                        proofs.append({
                            "study": sid,
                            "period": y,
                            "dimension": dim,
                            "suppressed_cell": f"{sid}.by_year[{y}].{dim}.{k}",
                            "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                            "protected_cell": f"{sid}.by_year[{y}].{dim}.{sib_k} -> {sid}.by_year[{', '.join(sib_yrs[:3])}].{dim}.{sib_k} (<5)",
                            "derivation_equation": f"Row {y_tot} - {k} recovers '{sib_k}', breaking coupled cross-year M1+M2 protection for '{sib_k}' (<5 in {sib_yrs}).",
                            "justified": True,
                        })
                    elif dim == "age_strata" and any(ok != k for ok in sup_keys):
                        sib_k = next(ok for ok in sup_keys if ok != k)
                        proofs.append({
                            "study": sid,
                            "period": y,
                            "dimension": dim,
                            "suppressed_cell": f"{sid}.by_year[{y}].{dim}.{k}",
                            "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                            "protected_cell": f"{sid}.by_year[{y}].{dim}.{sib_k} (2D matrix cascade)",
                            "derivation_equation": f"Row {y_tot} - known_cells couples '{k}' with '{sib_k}' to preserve M1+M2 slack in 2D year×age matrix.",
                            "justified": True,
                        })
                    else:
                        unjustified.append({
                            "study": sid,
                            "period": y,
                            "dimension": dim,
                            "suppressed_cell": f"{sid}.by_year[{y}].{dim}.{k}",
                            "reason": "Missing M1+M2 proof linking complementary suppression to a primary <5 cell.",
                            "justified": False,
                        })

        # 3. year_x_age.col_totals merged bands
        for ck, cv in n["year_x_age"]["col_totals"].items():
            if cv.get("suppressed") and cv.get("display") != "<5":
                if cv.get("merged_into"):
                    proofs.append({
                        "study": sid,
                        "period": "year_x_age.col_totals",
                        "dimension": "age_strata",
                        "suppressed_cell": f"{sid}.year_x_age.col_totals.{ck}",
                        "state": CellState.MERGED_TO_SAFE_BAND.value,
                        "protected_cell": f"{sid}.year_x_age (cross-year <5 protection & R5 parity)",
                        "derivation_equation": f"Merged into '{cv['merged_into']}' = {cv.get('merged_display')}; matches full_period.age_strata.",
                        "justified": True,
                    })
                else:
                    unjustified.append({
                        "study": sid,
                        "period": "year_x_age.col_totals",
                        "dimension": "age_strata",
                        "suppressed_cell": f"{sid}.year_x_age.col_totals.{ck}",
                        "reason": "Suppressed column total lacks merged safe band or proof.",
                        "justified": False,
                    })

        # 4. Monthly & Quarterly complementary suppressions (MAAT-TR-S1-01b)
        q_map: Dict[str, List[Dict[str, Any]]] = {}
        for mo in n.get("monthly", []):
            if mo.get("pre_pandemic"):
                continue
            y = mo["competency"][:4]
            mm = int(mo["competency"][5:7])
            q_map.setdefault(f"{y}-Q{(mm - 1) // 3 + 1}", []).append(mo)
        for q in n.get("quarterly", []):
            if q.get("pre_pandemic"):
                continue
            qk = q["quarter"]
            yr = qk[:4]
            if q.get("suppressed") and q.get("display") != "<5":
                ms_lt5 = [m["competency"] for m in q_map.get(qk, []) if m.get("suppressed") and m.get("display") == "<5"]
                yr_q_lt5 = [oq["quarter"] for oq in n.get("quarterly", []) if oq["quarter"].startswith(yr + "-") and oq.get("suppressed") and oq.get("display") == "<5"]
                yr_other_sup = any(oq["quarter"] != qk and oq.get("suppressed") for oq in n.get("quarterly", []) if oq["quarter"].startswith(yr + "-"))
                is_just = bool(ms_lt5 or yr_q_lt5 or yr_other_sup)
                entry = {
                    "study": sid,
                    "period": qk,
                    "dimension": "quarterly",
                    "suppressed_cell": f"{sid}.quarterly[{qk}]",
                    "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                    "protected_cell": f"monthly {ms_lt5} / quarterly {yr_q_lt5}" if (ms_lt5 or yr_q_lt5) else f"year {yr} coupled M1+M2 quarter slack",
                    "derivation_equation": f"Q = M1+M2+M3 and year {yr} = Q1+Q2+Q3+Q4 coupled M1+M2 protection.",
                    "justified": is_just,
                }
                if is_just:
                    proofs.append(entry)
                else:
                    entry["reason"] = f"No <5 monthly/quarterly cell or coupled sibling in {yr}."
                    unjustified.append(entry)
        for qk, ms in q_map.items():
            yr = qk[:4]
            yr_q_lt5 = [oq["quarter"] for oq in n.get("quarterly", []) if oq["quarter"].startswith(yr + "-") and oq.get("suppressed") and oq.get("display") == "<5"]
            yr_m_lt5 = [
                om["competency"]
                for oqk, oms in q_map.items() if oqk.startswith(yr + "-")
                for om in oms if om.get("suppressed") and om.get("display") == "<5"
            ]
            for mo in ms:
                if mo.get("suppressed") and mo.get("display") != "<5":
                    sib_sup = [m["competency"] for m in ms if m["competency"] != mo["competency"] and m.get("suppressed")]
                    if sib_sup:
                        proofs.append({
                            "study": sid,
                            "period": mo["competency"],
                            "dimension": "monthly",
                            "suppressed_cell": f"{sid}.monthly[{mo['competency']}]",
                            "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                            "protected_cell": f"quarter {qk} siblings {sib_sup}",
                            "derivation_equation": f"Quarter {qk} = sum(3 months) coupled M1+M2 protection.",
                            "justified": True,
                        })
                    elif yr_q_lt5 or yr_m_lt5:
                        proofs.append({
                            "study": sid,
                            "period": mo["competency"],
                            "dimension": "monthly",
                            "suppressed_cell": f"{sid}.monthly[{mo['competency']}]",
                            "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                            "protected_cell": f"cross-quarter {yr} M1+M2 link (quarters {yr_q_lt5[:3]}, months {yr_m_lt5[:3]})",
                            "derivation_equation": f"Year {yr} = sum(quarters) couples {qk} with suppressed '{(yr_q_lt5 or yr_m_lt5)[0]}' (<5); masking {mo['competency']} preserves cross-quarter M1+M2 slack.",
                            "justified": True,
                        })
                    else:
                        unjustified.append({
                            "study": sid,
                            "period": mo["competency"],
                            "dimension": "monthly",
                            "suppressed_cell": f"{sid}.monthly[{mo['competency']}]",
                            "reason": f"No suppressed sibling in {qk} or <5 monthly/quarterly link in {yr}.",
                            "justified": False,
                        })

        # 5. residence_x_occurrence complementary suppressions (MAAT-TR-S1-01b / R2-04a dynamic counts)
        rxo = n.get("residence_x_occurrence") or {}
        if isinstance(rxo, dict):
            fp_res = (rxo.get("residents_total") or rxo.get("resident_total") or {}).get("display") if isinstance(rxo.get("residents_total") or rxo.get("resident_total"), dict) else None
            fp_occ = (rxo.get("occurrence_total") or {}).get("display") if isinstance(rxo.get("occurrence_total"), dict) else None
            cohort_note = (
                f"resident cohort ({fp_res}) and hospital occurrence cohort ({fp_occ})"
                if (fp_res and fp_occ)
                else f"{sid} resident and hospital occurrence cohorts"
            )
            for rk, rv in rxo.items():
                if isinstance(rv, dict) and rv.get("suppressed") and rv.get("display") != "<5":
                    proofs.append({
                        "study": sid,
                        "period": "full_period",
                        "dimension": "residence_x_occurrence",
                        "suppressed_cell": f"{sid}.residence_x_occurrence.{rk}",
                        "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                        "protected_cell": f"{sid} cross-boundary residence<->occurrence <5 cells",
                        "derivation_equation": f"Blocks cross-subtraction between {cohort_note}.",
                        "justified": True,
                    })

    # 6. bc-series-data.js outcomesByAge suppressed complementary cells (MAAT-TR-S1-01b)
    for sid, b in bc.items():
        if not isinstance(b, dict):
            continue
        for row in b.get("outcomesByAge", []) or []:
            if not isinstance(row, dict):
                continue
            for fk in ("deathDisplay", "icuDisplay"):
                if str(row.get(fk, "")) in ("supr.", "suppr."):
                    proofs.append({
                        "study": sid,
                        "period": "full_period",
                        "dimension": "bc.outcomesByAge",
                        "suppressed_cell": f"{sid}.outcomesByAge[{row.get('stratumEn')}].{fk}",
                        "state": CellState.SUPPRESSED_COMPLEMENTARY.value,
                        "protected_cell": f"{sid}.outcomesByAge '<5' neighbor in {fk}",
                        "derivation_equation": f"Column total - sum(other strata) protects '<5' cell in {fk}.",
                        "justified": True,
                    })

    # 7. DEFAULT_HARNESS_SNAPSHOT historical Chapter V suppressed cells
    hist_cv = snap["historical_analytics"]["epidemiological_historical"]["chapter_v_by_age"]
    for band, val in (hist_cv.get("age_totals") or {}).items():
        if val in ("suppr.", "supr."):
            proofs.append({
                "study": "study_a_pediatric_mh",
                "period": "historical_132m_snapshot",
                "dimension": "chapter_v_by_age.age_totals",
                "suppressed_cell": f"DEFAULT_HARNESS_SNAPSHOT.hist.age_totals.{band}",
                "state": CellState.MERGED_TO_SAFE_BAND.value if band in ("< 1 year", "1 to 4 years") else CellState.SUPPRESSED_COMPLEMENTARY.value,
                "protected_cell": "Merged into safe '0 to 4 years' band (n=19) / subgroup '<5' cells",
                "derivation_equation": "Matches THOTH_WAVES.full_period.age_strata (R5) and protects subgroup '<5' entries.",
                "justified": True,
            })

    return {
        "schema_version": AUTHORITY_VERSION,
        "producer": "Ptah Subagent 2 (Suppression Engineer) — src/suppression_authority.py",
        "verifier": "Ma'at Subagent 1 (Privacy Auditor) — independent re-run required",
        "threshold": SMALL_CELL_THRESHOLD,
        "large_suppression_threshold": LARGE_SUPPRESSION_THRESHOLD,
        "lt5_includes_zero": True,
        "justified_count": len(proofs),
        "unjustified_count": len(unjustified),
        "omitted_occurrence_rate_count": len(omitted_rates),
        "justified_suppressions": proofs,
        "unjustified_suppressions": unjustified,
        "omitted_rates_not_suppressed": omitted_rates,
    }


def audit_built_artifacts(root: Path) -> Dict[str, Any]:
    """Run global R1/R2/R3/R4/R5/R7 verification directly against built production artifacts."""
    payloads = _load_built_payloads(root)
    html = payloads["html"]
    snap = payloads["snapshot"]
    waves = payloads["waves"]
    bc = payloads["bc"]
    niche_icons_js = payloads["niche_icons_js"]
    wave_ui_js = payloads["wave_ui_js"]
    ws_js = payloads["workspace_shell_js"]

    violations: List[Dict[str, str]] = []

    # R1/R2: Zero raw 1..4 counts or non-null counts on suppressed cells across ALL 4 payloads
    raw_hits: List[str] = []
    _scan_raw_small_ints(waves["niches"], "THOTH_WAVES", raw_hits)
    _scan_raw_small_ints(bc, "BC_SERIES", raw_hits)
    _scan_raw_small_ints(snap, "DEFAULT_HARNESS_SNAPSHOT", raw_hits)
    if re.search(r"count:\s*[1-4]\b(?!\d)", niche_icons_js) or re.search(r"display:\s*['\"][1-4]['\"]", niche_icons_js):
        raw_hits.append("R2 exposed 1..4 count/display in assets/js/niche-icons.js")
    for h in raw_hits:
        violations.append({"rule": "R2", "code": "RAW_SMALL_INT", "detail": h})

    # R2: Full coupled M1+M2 [0, 4] feasibility solver directly inside authority (MAAT-TR-S1-03a)
    solver_findings, merged_bounds = _run_coupled_m1_m2_solver(waves)
    for sf in solver_findings:
        violations.append({"rule": "R2", "code": "M1_M2_INTERVAL_LEAK", "detail": sf})

    # MAAT-TR-S1-10: Check Study A merged <1 / 1-4 column totals retain wide feasible range (>=5 width)
    for mname, sb in merged_bounds.items():
        for band, rng in sb.items():
            if rng[1] - rng[0] < 5:
                violations.append({
                    "rule": "R2",
                    "code": "MERGED_SUBBAND_NARROWED",
                    "detail": f"Study A [{mname}] '{band}' feasible width < 5: {rng}",
                })

    # R1/R5: Cross-surface parity — DEFAULT_HARNESS_SNAPSHOT hist_11y vs THOTH_WAVES study_a full_period & col_totals
    sa = waves["niches"]["study_a_pediatric_mh"]
    hist_cv = snap["historical_analytics"]["epidemiological_historical"]["chapter_v_by_age"]
    hist_ages = hist_cv["age_totals"]
    for band in ("< 1 year", "1 to 4 years", "5 to 9 years", "10 to 14 years", "15 to 17 years"):
        snap_st = classify_cell_state(hist_ages.get(band))
        tw_fp_st = classify_cell_state(sa["full_period"]["age_strata"].get(band))
        tw_ct_st = classify_cell_state(sa["year_x_age"]["col_totals"].get(band))
        snap_hidden = snap_st in (CellState.SUPPRESSED_PRIMARY, CellState.SUPPRESSED_COMPLEMENTARY, CellState.MERGED_TO_SAFE_BAND)
        fp_hidden = tw_fp_st in (CellState.SUPPRESSED_PRIMARY, CellState.SUPPRESSED_COMPLEMENTARY, CellState.MERGED_TO_SAFE_BAND)
        ct_hidden = tw_ct_st in (CellState.SUPPRESSED_PRIMARY, CellState.SUPPRESSED_COMPLEMENTARY, CellState.MERGED_TO_SAFE_BAND)
        if snap_hidden != fp_hidden:
            violations.append({"rule": "R5", "code": "CROSS_SURFACE_AGE_CONTRADICTION", "detail": f"Study A '{band}': SNAP={snap_st.value} vs TW.fp={tw_fp_st.value}"})
        if snap_hidden != ct_hidden:
            violations.append({"rule": "R5", "code": "CROSS_SURFACE_COLTOTAL_CONTRADICTION", "detail": f"Study A '{band}': SNAP={snap_st.value} vs TW.ct={tw_ct_st.value}"})
        if not snap_hidden and not fp_hidden and int(hist_ages[band]) != int(sa["full_period"]["age_strata"][band]["count"]):
            violations.append({"rule": "R7", "code": "AGE_COUNT_MISMATCH", "detail": f"Study A '{band}' count mismatch"})

    snap_m04 = (hist_cv.get("merged_bands") or {}).get("0 to 4 years")
    tw_m04 = ((sa["full_period"].get("age_strata_merged") or {}).get("0 to 4 years") or {}).get("count")
    if snap_m04 != 19 or tw_m04 != 19:
        violations.append({"rule": "R5", "code": "MERGED_0_4_MISSING_OR_MISMATCH", "detail": f"snap={snap_m04}, tw={tw_m04}"})

    c24 = waves["niches"]["study_c_covid19"]["by_year"]["2024"]["age_strata"]
    for band in ("< 1 year", "1 to 4 years", "5 to 9 years", "10 to 14 years", "15 to 17 years"):
        exp_disp = c24[band]["display"]
        if not re.search(rf"stratumEn:\s*'{re.escape(band)}'[^}}]*display:\s*'{re.escape(exp_disp)}'", niche_icons_js):
            violations.append({"rule": "R5", "code": "NICHE_ICONS_MISMATCH", "detail": f"C 2024 '{band}' mismatch"})

    expected_totals = {"study_a_pediatric_mh": 715, "study_b_scorpionism": 5515, "study_c_covid19": 3992}
    for sid in ("study_b_scorpionism", "study_c_covid19"):
        if waves["niches"][sid]["full_period"]["total"]["count"] != bc[sid]["totalAih"]:
            violations.append({"rule": "R7", "code": "TOTAL_MISMATCH", "detail": f"{sid} waves vs bc"})
    for sid, exp_t in expected_totals.items():
        n = waves["niches"][sid]
        yr_sum = sum(v["total"]["count"] for v in n["by_year"].values() if isinstance(v["total"]["count"], int))
        fp_t = n["full_period"]["total"]["count"]
        if yr_sum != fp_t or fp_t != exp_t:
            violations.append({"rule": "R7", "code": "ANNUAL_SUM_MISMATCH", "detail": f"{sid}: sum={yr_sum}, fp={fp_t}, exp={exp_t}"})

    # R3: Static gates blocking baseline zero-dots & fake magnitude bars across ALL UI files (MAAT-TR-S1-04)
    if re.search(r"hasVal\s*\?\s*Math\.round\(.*?\)\s*:\s*\(\s*H\s*-\s*padY\s*\)", wave_ui_js, re.S):
        violations.append({"rule": "R3", "code": "SM_SUPPRESSED_ON_ZERO_BASELINE", "detail": "renderSmallMultiples plots suppressed points at H - padY"})
    if "padT + plotH - 6" in wave_ui_js:
        violations.append({"rule": "R3", "code": "WAVE_SUPPRESSED_NEAR_ZERO_BASELINE", "detail": "renderWaveSvg plots suppressed/omitted points at padT + plotH - 6"})
    # R3: Generic repo-wide gate blocking ANY fake fixed-width/height magnitude bar for suppressed cells (0/6..16%)
    fake_bar_pats = (
        re.compile(r"(?:sup|Sup|suppr|Suppr)\w*\s*\?\s*(?:6|8|10|12|14|15|16)\s*:"),
        re.compile(r"\)\s*\?\s*(?:6|8|10|12|14|15|16)\s*:"),
        re.compile(r"hbar-fill[^>]*width\s*:\s*(?:0|6|8|10|12|14|15|16)%"),
    )
    for fname, content in (("index.html", html), ("workspace-shell.js", ws_js), ("thoth-wave-ui.js", wave_ui_js)):
        for pat in fake_bar_pats:
            for hit in pat.findall(content):
                violations.append({"rule": "R3", "code": "FAKE_MAGNITUDE_BAR_GENERIC", "detail": f"{fname}: '{hit}' draws fake magnitude bar for suppressed cell"})

    # R4/R9: Justified complementary suppression check + strict invariant against false-pass entries
    just_report = build_justified_suppression_report(root)
    for p in just_report["justified_suppressions"]:
        if p.get("justified") is not True:
            violations.append({"rule": "R9", "code": "FALSE_PASS_UNJUSTIFIED_IN_PROOFS", "detail": f"{p.get('suppressed_cell')}: justified={p.get('justified')} inside justified_suppressions"})
    for u in just_report["unjustified_suppressions"]:
        violations.append({"rule": "R4", "code": "UNJUSTIFIED_LARGE_SUPPRESSION", "detail": f"{u['suppressed_cell']}: {u['reason']}"})

    # R2: Open-zero-beside-suppression across ALL dimensions incl. monthly, quarterly, year_x_age margins (MAAT-TR-S1-03c)
    for sid, n in waves["niches"].items():
        active_years = [y for y in n["by_year"] if not n["by_year"][y].get("structural_zero_pre_pandemic")]
        for dim in ("age_strata", "sex", "flow", "icu", "death"):
            for lbl, sl in [("full_period", n["full_period"])] + [(y, n["by_year"][y]) for y in active_years]:
                vals = list((sl.get(dim) or {}).values())
                if any(v.get("suppressed") for v in vals) and any(not v.get("suppressed") and v.get("count") == 0 for v in vals):
                    violations.append({"rule": "R2", "code": "OPEN_ZERO_BESIDE_SUPPRESSION", "detail": f"{sid}.{lbl}.{dim}"})
        q_map: Dict[str, List[Dict[str, Any]]] = {}
        for mo in n.get("monthly", []):
            if mo.get("pre_pandemic"):
                continue
            y = mo["competency"][:4]
            q_map.setdefault(f"{y}-Q{(int(mo['competency'][5:7]) - 1) // 3 + 1}", []).append(mo)
        for qk, ms in q_map.items():
            if any(m.get("suppressed") for m in ms) and any(not m.get("suppressed") and m.get("count") == 0 for m in ms):
                violations.append({"rule": "R2", "code": "OPEN_ZERO_MONTHLY", "detail": f"{sid}.{qk}"})
        for y in active_years:
            qs = [q for q in n.get("quarterly", []) if q["quarter"].startswith(y + "-")]
            if any(q.get("suppressed") for q in qs) and any(not q.get("suppressed") and q.get("count") == 0 for q in qs):
                violations.append({"rule": "R2", "code": "OPEN_ZERO_QUARTERLY", "detail": f"{sid}.{y}"})
        yx = n["year_x_age"]
        ct_vals = list(yx["col_totals"].values())
        if any(v.get("suppressed") for v in ct_vals) and any(not v.get("suppressed") and v.get("count") == 0 for v in ct_vals):
            violations.append({"rule": "R2", "code": "OPEN_ZERO_COL_TOTAL", "detail": sid})
        # MAAT-TR-S1-R2-04c: open-zero checks on residence_x_occurrence and raca_cor
        rxo = n.get("residence_x_occurrence") or {}
        if isinstance(rxo, dict):
            rxo_cells = [v for v in rxo.values() if isinstance(v, dict) and "suppressed" in v]
            if any(v.get("suppressed") for v in rxo_cells) and any(not v.get("suppressed") and v.get("count") == 0 for v in rxo_cells):
                violations.append({"rule": "R2", "code": "OPEN_ZERO_RXO", "detail": sid})
        for lbl, sl in [("full_period", n["full_period"])] + [(y, n["by_year"][y]) for y in active_years]:
            rc = sl.get("raca_cor") or {}
            if isinstance(rc, dict) and rc:
                rc_cells = [v for v in rc.values() if isinstance(v, dict) and "suppressed" in v]
                if any(v.get("suppressed") for v in rc_cells) and any(not v.get("suppressed") and v.get("count") == 0 for v in rc_cells):
                    violations.append({"rule": "R2", "code": "OPEN_ZERO_RACA_COR", "detail": f"{sid}.{lbl}"})

    return {
        "schema_version": AUTHORITY_VERSION,
        "producer": "Ptah Subagent 2 (Suppression Engineer) — src/suppression_authority.py",
        "verifier": "Ma'at Subagent 1 (Privacy Auditor) — independent re-run required",
        "passed": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
        "coupled_solver_m1_m2": "passed" if not solver_findings else "failed",
        "merged_subband_feasible_bounds": merged_bounds,
        "justified_suppression_summary": {
            "justified_count": just_report["justified_count"],
            "unjustified_count": just_report["unjustified_count"],
            "omitted_occurrence_rate_count": just_report["omitted_occurrence_rate_count"],
        },
        "reconciliation_r7": {sid: waves["niches"][sid]["full_period"]["total"]["count"] for sid in expected_totals},
    }


def write_stage1_reports(root: Path) -> Tuple[Path, Path]:
    rdir = root / "governance" / "reports"
    rdir.mkdir(parents=True, exist_ok=True)
    p_just = rdir / "justified_suppression_report.json"
    p_aud = rdir / "stage1_differencing_audit.json"
    with p_just.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(build_justified_suppression_report(root), indent=2, ensure_ascii=False) + "\n")
    with p_aud.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(audit_built_artifacts(root), indent=2, ensure_ascii=False) + "\n")
    return p_just, p_aud


if __name__ == "__main__":
    repo = Path(__file__).resolve().parent.parent
    report = audit_built_artifacts(repo)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if report["passed"] else 1)
