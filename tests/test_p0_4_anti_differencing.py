"""P0-4 tests: Global 2D + forced-sum anti-differencing and percentage-precision privacy."""

import json
from pathlib import Path
import re


def _check_tight_interval(cells: list[dict], known_total: int | None) -> bool:
    if known_total is None:
        return False
    sup_i = [i for i, c in enumerate(cells) if c.get("suppressed")]
    if not sup_i:
        return False
    if len(sup_i) == 1:
        return True
    known_s = sum(c["count"] for c in cells if not c.get("suppressed") and c.get("count") is not None)
    rem = int(known_total) - known_s
    prim = [i for i in sup_i if c.get("display") == "<5"] if False else [i for i in sup_i if cells[i].get("display") == "<5"]
    comp = [i for i in sup_i if cells[i].get("display") != "<5"]
    if len(prim) * 1 + len(comp) * 5 > rem:
        return True
    pset = set(prim)
    for i in prim:
        min_o = sum(1 if j in pset else 5 for j in sup_i if j != i)
        max_o = sum(4 if j in pset else rem for j in sup_i if j != i)
        if min(4, rem - min_o) - max(1, rem - max_o) < 2:
            return True
    return False


def test_p0_4_zero_forced_derivations_and_zero_raca_pct_leaks() -> None:
    js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    w = json.loads(m.group(1))

    findings = []
    for sid, n in w["niches"].items():
        yx = n["year_x_age"]
        rows, cols = yx["row_keys"], yx["col_keys"]

        # 1. year_x_age column forced & tight-interval derivations
        for c in cols:
            col_tot = n["full_period"]["age_strata"][c]["count"]
            if _check_tight_interval([yx["cells"][r][c] for r in rows], col_tot):
                findings.append(f"{sid} year_x_age col={c}")

        # 2. raca_completeness_pct leak when Missing/Unknown is suppressed
        for y_label, sl in [("full_period", n["full_period"])] + [(y, d) for y, d in n["by_year"].items()]:
            tot = sl["total"]["count"]
            miss = sl["raca_cor"]["Missing/Unknown"]
            if tot is not None and miss["suppressed"] and sl.get("raca_completeness_pct") is not None:
                findings.append(f"{sid} {y_label} raca_completeness_pct")

        # 3. 2D row, cross-year, and <5 full_period partitioning across all 6 dimensions
        for dim in ["age_strata", "sex", "raca_cor", "flow", "icu", "death"]:
            fp_dim = n["full_period"][dim]
            for cat, fp_cell in fp_dim.items():
                yr_cells = [n["by_year"][y][dim][cat] for y in rows]
                if fp_cell.get("suppressed") and fp_cell.get("display") == "<5":
                    if sum(1 for c in yr_cells if c.get("suppressed") and c.get("display") == "<5") >= 2:
                        findings.append(f"{sid} lt5_partition {dim}.{cat}")
                elif _check_tight_interval(yr_cells, fp_cell["count"]):
                    findings.append(f"{sid} 1D_cross_year {dim}.{cat}")
            for row_lbl, row_sl in [("full_period", n["full_period"])] + [(y, d) for y, d in n["by_year"].items()]:
                tot = row_sl["total"]["count"]
                rmap = row_sl[dim]
                if _check_tight_interval([rmap[c] for c in fp_dim], tot):
                    findings.append(f"{sid} row {row_lbl} {dim}")

        # 3b. Monthly x Quarterly joint anti-differencing
        m_map = {x["competency"]: x for x in n.get("monthly", [])}
        for q_obj in n.get("quarterly", []):
            if q_obj.get("suppressed") or q_obj.get("count") is None or q_obj.get("pre_pandemic"):
                continue
            yr, q_s = q_obj["quarter"].split("-Q")
            qn = int(q_s)
            ms = [m_map[f"{yr}-{mm:02d}"] for mm in range((qn - 1) * 3 + 1, qn * 3 + 1)]
            if _check_tight_interval(ms, q_obj["count"]):
                findings.append(f"{sid} quarter={q_obj['quarter']}")

        # 4. Cross-table parity: by_year[y].age_strata == year_x_age.cells[y] and full_period.age_strata == col_totals
        for r in rows:
            for c in cols:
                assert n["by_year"][r]["age_strata"][c]["count"] == yx["cells"][r][c]["count"], f"{sid} {r} {c} count mismatch"
                assert n["by_year"][r]["age_strata"][c]["suppressed"] == yx["cells"][r][c]["suppressed"], f"{sid} {r} {c} suppr mismatch"
        for c in cols:
            assert n["full_period"]["age_strata"][c]["count"] == yx["col_totals"][c]["count"], f"{sid} full {c} count mismatch"
            assert n["full_period"]["age_strata"][c]["suppressed"] == yx["col_totals"][c]["suppressed"], f"{sid} full {c} suppr mismatch"

    assert findings == [], f"Anti-differencing leaks found: {findings}"


def test_p0_4_cross_surface_parity_index_and_niche_icons() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    m = re.search(r"const DEFAULT_HARNESS_SNAPSHOT = (\{.*?\});\n", html, re.S)
    assert m is not None
    snap = json.loads(m.group(1))
    hist_ages = snap["historical_analytics"]["epidemiological_historical"]["chapter_v_by_age"]["age_totals"]
    assert hist_ages["< 1 year"] == "suppr."
    assert hist_ages["1 to 4 years"] == "suppr."

    niche_js = Path("assets/js/niche-icons.js").read_text(encoding="utf-8")
    assert "'10 to 14 years', stratumPt: '10 a 14 anos', count: null, display: 'supr.'" in niche_js
    assert "'15 to 17 years', stratumPt: '15 a 17 anos', count: null, display: 'supr.'" in niche_js
