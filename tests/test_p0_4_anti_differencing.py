"""P0-4 tests: Global 2D + forced-sum anti-differencing and percentage-precision privacy."""

import json
from pathlib import Path
import re


def test_p0_4_zero_forced_derivations_and_zero_raca_pct_leaks() -> None:
    js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    w = json.loads(m.group(1))

    findings = []
    for sid, n in w["niches"].items():
        yx = n["year_x_age"]
        rows, cols = yx["row_keys"], yx["col_keys"]

        # 1. year_x_age column forced derivations
        for c in cols:
            col_tot = n["full_period"]["age_strata"][c]["count"]
            if col_tot is not None:
                known_sum = sum(yx["cells"][r][c]["count"] for r in rows if yx["cells"][r][c]["count"] is not None)
                sup_cells = [r for r in rows if yx["cells"][r][c]["suppressed"]]
                rem, k = col_tot - known_sum, len(sup_cells)
                if k > 0 and (rem == k or rem == 4 * k or k == 1):
                    findings.append(f"{sid} year_x_age col={c}")

        # 2. raca_completeness_pct leak when Missing/Unknown is suppressed
        for y_label, sl in [("full_period", n["full_period"])] + [(y, d) for y, d in n["by_year"].items()]:
            tot = sl["total"]["count"]
            miss = sl["raca_cor"]["Missing/Unknown"]
            if tot is not None and miss["suppressed"] and sl.get("raca_completeness_pct") is not None:
                findings.append(f"{sid} {y_label} raca_completeness_pct")

        # 3. 2D row & cross-year anti-differencing across all 6 dimensions
        for dim in ["age_strata", "sex", "raca_cor", "flow", "icu", "death"]:
            fp_dim = n["full_period"][dim]
            for cat, fp_cell in fp_dim.items():
                if fp_cell["count"] is not None:
                    yr_cells = [n["by_year"][y][dim][cat] for y in rows]
                    sup_yrs = [y for y, c in zip(rows, yr_cells) if c["suppressed"]]
                    known_sum = sum(c["count"] for c in yr_cells if c["count"] is not None)
                    rem, k = fp_cell["count"] - known_sum, len(sup_yrs)
                    if k > 0 and (rem == k or rem == 4 * k or k == 1):
                        findings.append(f"{sid} 1D_cross_year {dim}.{cat}")
            for row_lbl, row_sl in [("full_period", n["full_period"])] + [(y, d) for y, d in n["by_year"].items()]:
                tot = row_sl["total"]["count"]
                if tot is None:
                    continue
                rmap = row_sl[dim]
                sup_cats = [c for c in fp_dim if rmap[c]["suppressed"]]
                known_sum = sum(rmap[c]["count"] for c in fp_dim if rmap[c]["count"] is not None)
                rem, k = tot - known_sum, len(sup_cats)
                if k > 0 and (rem == k or rem == 4 * k or k == 1):
                    findings.append(f"{sid} row {row_lbl} {dim}")

        # 4. Cross-table parity: by_year[y].age_strata == year_x_age.cells[y] and full_period.age_strata == col_totals
        for r in rows:
            for c in cols:
                assert n["by_year"][r]["age_strata"][c]["count"] == yx["cells"][r][c]["count"], f"{sid} {r} {c} count mismatch"
                assert n["by_year"][r]["age_strata"][c]["suppressed"] == yx["cells"][r][c]["suppressed"], f"{sid} {r} {c} suppr mismatch"
        for c in cols:
            assert n["full_period"]["age_strata"][c]["count"] == yx["col_totals"][c]["count"], f"{sid} full {c} count mismatch"
            assert n["full_period"]["age_strata"][c]["suppressed"] == yx["col_totals"][c]["suppressed"], f"{sid} full {c} suppr mismatch"

    assert findings == [], f"Anti-differencing leaks found: {findings}"
