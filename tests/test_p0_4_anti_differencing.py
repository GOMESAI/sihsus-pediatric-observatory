"""P0-4 tests (v2): Full [0, 4] coupled M1+M2 anti-differencing, disjoint RACA_COR blocks & active-surface rule parity."""

import json
from pathlib import Path
import re


def _propagate(domains: dict, eqs: list) -> dict | None:
    dom = {k: [v[0], v[1]] for k, v in domains.items()}
    changed = True
    iters = 0
    while changed and iters < 200:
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


def test_p0_4_zero_forced_derivations_and_zero_raca_pct_leaks() -> None:
    js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    w = json.loads(m.group(1))
    assert w["metadata"]["lt5_includes_zero"] is True

    findings = []
    for sid, n in w["niches"].items():
        assert n["lt5_includes_zero"] is True
        yx = n["year_x_age"]
        rows, cols = yx["row_keys"], yx["col_keys"]
        active_years = [y for y in rows if not n["by_year"][y].get("structural_zero_pre_pandemic")]

        # 1. Disjoint RACA_COR blocks: every published cell >= 5, zero suppressed, zero zeros
        blks = n.get("raca_cor_blocks", [])
        assert blks, f"{sid} missing raca_cor_blocks"
        for blk in blks:
            for rk, rv in blk["raca_cor"].items():
                if rv.get("suppressed") or rv.get("count") is None or rv["count"] < 5:
                    findings.append(f"{sid} raca_block {blk['period']} {rk} not >=5")

        # 2. Zero never open beside suppression across active dimensions
        for dim in ["age_strata", "sex", "flow", "icu", "death"]:
            for lbl, sl in [("full", n["full_period"])] + [(y, n["by_year"][y]) for y in active_years]:
                vals = list(sl[dim].values())
                if any(v.get("suppressed") for v in vals) and any(not v.get("suppressed") and v.get("count") == 0 for v in vals):
                    findings.append(f"{sid} open zero beside suppression {lbl} {dim}")

        # 3. Full coupled [0, 4] interval-propagation audit under M1 (supr.>=0) and M2 (supr.>=5)
        for mname, supr_lo in (("M1", 0), ("M2", 5)):
            domains: dict = {}
            eqs: list = []
            targets: list = []
            for dim in ["age_strata", "sex", "flow", "icu", "death"]:
                fp_dim = n["full_period"][dim]
                cats = list(fp_dim.keys())
                fp_T = n["full_period"]["total"]["count"]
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

            q_map: dict = {}
            for mo in n.get("monthly", []):
                if mo.get("pre_pandemic"):
                    continue
                y = mo["competency"][:4]
                mm = int(mo["competency"][5:7])
                q_map.setdefault(f"{y}-Q{(mm - 1) // 3 + 1}", []).append(mo)
                if mo.get("suppressed"):
                    is_l = mo["display"] == "<5"
                    vn = ("mo", mo["competency"])
                    y_T = n["by_year"][y]["total"]["count"] or n["full_period"]["total"]["count"]
                    domains[vn] = [0, 4] if is_l else [supr_lo, y_T]
                    if is_l:
                        targets.append(vn)
            for q in n.get("quarterly", []):
                if q.get("pre_pandemic"):
                    continue
                qn = q["quarter"]
                y = qn[:4]
                y_T = n["by_year"][y]["total"]["count"] or n["full_period"]["total"]["count"]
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
                eqs.append((pos, [], y_T - known))

            base = _propagate(domains, eqs)
            assert base is not None, f"{sid} [{mname}] coupled system infeasible!"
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
                    findings.append(f"{sid} [{mname}] {vn} feas={feas}")

        # 4. Cross-table parity: by_year[y].age_strata == year_x_age.cells[y] and full_period.age_strata == col_totals
        for r in rows:
            for c in cols:
                assert n["by_year"][r]["age_strata"][c]["count"] == yx["cells"][r][c]["count"], f"{sid} {r} {c} count mismatch"
                assert n["by_year"][r]["age_strata"][c]["suppressed"] == yx["cells"][r][c]["suppressed"], f"{sid} {r} {c} suppr mismatch"
        for c in cols:
            assert n["full_period"]["age_strata"][c]["count"] == yx["col_totals"][c]["count"], f"{sid} full {c} count mismatch"
            assert n["full_period"]["age_strata"][c]["suppressed"] == yx["col_totals"][c]["suppressed"], f"{sid} full {c} suppr mismatch"

    assert findings == [], f"Amendment C/D [0,4] leaks found: {findings}"


def test_p0_4_active_surfaces_rule_parity_and_no_bound_leaks() -> None:
    """Block regression of lt5_includes_zero=false, >96%/>99% bound leaks, never_0 CSV, and DAX >0&&<5."""
    for rel in ("README.md", "README.pt-BR.md", "docs/METHODOLOGY.md", "assets/js/workspace-shell.js", "index.html", "assets/js/bc-series-data.js"):
        txt = Path(rel).read_text(encoding="utf-8")
        assert not re.search(r"lt5_includes_zero[\"']?\s*[:=]\s*false", txt, re.I), f"Legacy lt5_includes_zero=false in {rel}"
    ui = Path("assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    assert ">96% local" not in ui
    assert "never_0" not in ui
    assert "lt5_includes_zero=true" in ui
    for rel in ("assets/js/workspace-shell.js", "index.html"):
        txt = Path(rel).read_text(encoding="utf-8")
        assert ">99% (suppr.)" not in txt and ">99% (supr.)" not in txt
    for rel in ("bi/dax_measures.dax", "bi/sihsus_analytics.SemanticModel/model.bim"):
        txt = Path(rel).read_text(encoding="utf-8")
        assert not re.search(r">\s*0\s*&&\s*\w+\s*<\s*5", txt), f"Legacy >0&&<5 DAX guard in {rel}"


def test_p0_4_cross_surface_parity_index_and_niche_icons() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    m = re.search(r"const DEFAULT_HARNESS_SNAPSHOT = (\{.*?\});\n", html, re.S)
    assert m is not None
    snap = json.loads(m.group(1))
    hist_ages = snap["historical_analytics"]["epidemiological_historical"]["chapter_v_by_age"]["age_totals"]
    assert hist_ages["< 1 year"] == "suppr."
    assert hist_ages["1 to 4 years"] == "suppr."

    niche_js = Path("assets/js/niche-icons.js").read_text(encoding="utf-8")
    tw_js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    tw_data = json.loads(re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", tw_js, re.S).group(1))
    # Cross-surface suppression parity: niche-icons.js Study C 2024 ageRows == thoth-wave-data.js by_year['2024'].age_strata
    c24_tw = tw_data["niches"]["study_c_covid19"]["by_year"]["2024"]["age_strata"]
    for st in ("< 1 year", "1 to 4 years", "5 to 9 years", "10 to 14 years", "15 to 17 years"):
        expected_disp = c24_tw[st]["display"]
        assert re.search(rf"stratumEn:\s*'{re.escape(st)}'[^}}]*display:\s*'{re.escape(expected_disp)}'", niche_js), (
            f"niche-icons mismatch for C 2024 {st}: expected {expected_disp}"
        )
    assert "'15 to 17 years', stratumPt: '15 a 17 anos', count: 7, display: '7', suppressed: false" in niche_js

    # MAAT-P0-01 cross-file test: couple thoth-wave-data.js Study A 2024 WITH index.html SNAP monthly_series,
    # quarterly_seasonality, AND external public pilot 2024-01=10
    sa = tw_data["niches"]["study_a_pediatric_mh"]
    snap_ms = {r["competency"]: r["chapter_v_aihs"] for r in snap["annual_analytics"]["monthly_series"]}
    qs_blk = snap["annual_analytics"]["epidemiological_annual"]["factorial_profile"]["quarterly_seasonality"]
    assert qs_blk["chapter_v_h2_share_pct"] is None
    for q_snap in qs_blk["quarters"]:
        if q_snap["quarter"] in ("Q1", "Q2", "Q4"):
            assert q_snap["chapter_v_aihs"] == "suppr." and q_snap["chapter_v_pct"] is None
    for mname, supr_lo in (("M1", 0), ("M2", 5)):
        dom = {}
        eqs = []
        lt5 = []
        yr_tot = sa["by_year"]["2024"]["total"]["count"]
        assert yr_tot == 115
        for mm in range(1, 13):
            ym = f"2024-{mm:02d}"
            mo = next(x for x in sa["monthly"] if x["competency"] == ym)
            sv = snap_ms[ym]
            assert mo["display"] == (sv.replace("suppr.", "supr.") if isinstance(sv, str) else str(sv)), f"SNAP vs TW mismatch {ym}: {sv!r} vs {mo['display']!r}"
            if mo["suppressed"]:
                is_l = mo["display"] == "<5"
                dom[f"m:{ym}"] = [0, 4] if is_l else [supr_lo, yr_tot]
                if is_l:
                    lt5.append(f"m:{ym}")
            else:
                dom[f"m:{ym}"] = [mo["count"], mo["count"]]
        dom["m:2024-01"] = [10, 10]
        qs = [q for q in sa["quarterly"] if q["quarter"].startswith("2024-")]
        for q in qs:
            qn = q["quarter"]
            q_num = int(qn.split("-Q")[1])
            qms = [f"2024-{mm:02d}" for mm in range((q_num - 1) * 3 + 1, q_num * 3 + 1)]
            if q["suppressed"]:
                dom[f"q:{qn}"] = [0, 4] if q["display"] == "<5" else [supr_lo, yr_tot]
                eqs.append(([f"m:{k}" for k in qms], [f"q:{qn}"], 0))
            else:
                eqs.append(([f"m:{k}" for k in qms], [], q["count"]))
        q_pos = [f"q:{q['quarter']}" for q in qs if q["suppressed"]]
        q_known = sum(q["count"] for q in qs if not q["suppressed"])
        eqs.append((q_pos, [], yr_tot - q_known))
        assert len(lt5) >= 1, "Non-vacuity: expected at least one <5 month in 2024"
        base = _propagate(dom, eqs)
        assert base is not None, f"MAAT-P0-01 coupled system infeasible [{mname}]"
        for lk in lt5:
            feas = [tv for tv in range(5) if base[lk][0] <= tv <= base[lk][1] and _propagate({**{k: list(v) for k, v in base.items()}, lk: [tv, tv]}, eqs) is not None]
            assert feas == [0, 1, 2, 3, 4], f"MAAT-P0-01 [{mname}] leak on {lk}: feas={feas}"

    # MAAT-NEW-P0-01: F320 (<5) in 2024 specific_codes keeps full [0, 4] under F32-F33(55) - F33(6) = 49 (M1 & M2)
    sc24 = snap["annual_analytics"]["highlights"]["overall_chapter_v_ranking"]["specific_codes"]
    f32_rows = [x for x in sc24 if str(x.get("code", "")).startswith("F32")]
    f32_lt5 = [x for x in f32_rows if x.get("count") == "<5"]
    f32_sup = [x for x in f32_rows if x.get("count") == "suppr."]
    f32_known = sum(x["count"] for x in f32_rows if isinstance(x.get("count"), int))
    assert len(f32_lt5) >= 1 and len(f32_sup) >= 1
    rem_f32 = 49 - f32_known
    for mname, supr_lo in (("M1", 0), ("M2", 5)):
        d_f = {x["code"]: ([0, 4] if x["count"] == "<5" else [supr_lo, 49]) for x in (f32_lt5 + f32_sup)}
        e_f = [(list(d_f.keys()), [], rem_f32)]
        bf = _propagate(d_f, e_f)
        assert bf is not None
        for x in f32_lt5:
            k = x["code"]
            feas = [tv for tv in range(5) if bf[k][0] <= tv <= bf[k][1] and _propagate({**{kk: list(vv) for kk, vv in bf.items()}, k: [tv, tv]}, e_f) is not None]
            assert feas == [0, 1, 2, 3, 4], f"MAAT-NEW-P0-01 [{mname}] F32 leak on {k}: feas={feas}"

    # MAAT-NEW-P1-01: model.bim matches dax_measures.dax on Chapter V Share % & DIAGSEC1 Completeness %
    bim = json.loads(Path("bi/sihsus_analytics.SemanticModel/model.bim").read_text(encoding="utf-8"))
    meas_map = {m_obj["name"]: m_obj["expression"] for t in bim["model"]["tables"] for m_obj in t.get("measures", [])}
    assert "(Num < 5) || (Den < 5) || (Comp < 5)" in meas_map["Chapter V Share %"]
    assert "(WithSec1 < 5) || (Den < 5) || (Comp < 5)" in meas_map["DIAGSEC1 Completeness %"]

    # MAAT-NEW-P2-01, MAAT-NEW-P2-03, MAAT-R3-P1-01, MAAT-R3-P2-01..06
    ui_js = Path("assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    assert "True zeros verified" not in ui_js and "Zeros verdadeiros verificados" not in ui_js
    py_cv = snap["historical_analytics"]["highlights_historical"]["peak_year_chapter_v"]
    py_all = snap["historical_analytics"]["highlights_historical"]["peak_year_all_pediatric"]
    y25 = next(r for r in snap["historical_analytics"]["yearly_series"] if r["year"] == py_cv["year"])
    for fk in ("depressive_episodes", "other_chapter_v"):
        assert py_cv[fk] == y25[fk]
        assert py_all[fk] == y25[fk]
    f01_by_yr = snap["historical_analytics"]["epidemiological_historical"]["cid10_semantic"]["f01_audit"]["public_f01_by_year"]
    f01_vals = [v["count"] if isinstance(v, dict) else v for v in f01_by_yr.values()]
    assert all(isinstance(v, int) and v >= 5 for v in f01_vals) and sum(f01_vals) == 17
    assert "Other mood (F30–F39): 0" not in html and "Outros humor (F30–F39): 0" not in html
    hist_md = Path("docs/historical_2015_2025_report.md").read_text(encoding="utf-8")
    assert ">99%" not in hist_md

    # MAAT-P2-04: Study A residence_x_occurrence has zero literal 0 beside suppressed neighbors
    a_rxo = sa["residence_x_occurrence"]
    occ_cells = [a_rxo["occurrence_moc_resident"], a_rxo["occurrence_other_MG_resident"], a_rxo["occurrence_other_UF"], a_rxo["occurrence_unknown_or_invalid"]]
    if any(c["suppressed"] for c in occ_cells):
        assert not any(not c["suppressed"] and c["count"] == 0 for c in occ_cells), "Zero beside suppression in A_OCC"


def test_p0_4_monthly_series_yr_row_first_row_and_cross_year_boundary() -> None:
    """Regression test for MAAT-R5-P1-01: yr_row must initialize before branching on every monthly row."""
    from src.privacy_filter import apply_public_privacy_filter

    synth = {
        "historical_analytics": {
            "yearly_series": [
                {"year": 2015, "chapter_v_aihs": 20, "depressive_episodes": "<5", "mood_disorders": "<5", "other_chapter_v": "suppr.", "self_harm_x60_x84": "<5"},
                {"year": 2024, "chapter_v_aihs": 30, "depressive_episodes": 12, "mood_disorders": 6, "other_chapter_v": 12, "self_harm_x60_x84": 0},
            ],
            "monthly_series": [
                # First row hits chapter_v_aihs >= 5 and all zeros (would raise UnboundLocalError if yr_row is late!)
                {"competency": "2015-10", "year": 2015, "month": 10, "chapter_v_aihs": 11, "depressive_episodes": 0, "mood_disorders": 0, "other_chapter_v": 0, "self_harm_x60_x84": 0},
                # Cross-year boundary: must read 2024 yearly_series (NOT stale 2015!)
                {"competency": "2024-02", "year": 2024, "month": 2, "chapter_v_aihs": 8, "depressive_episodes": 0, "mood_disorders": 0, "other_chapter_v": 0, "self_harm_x60_x84": 0},
            ],
        }
    }
    out = apply_public_privacy_filter(synth)
    ms = out["historical_analytics"]["monthly_series"]
    assert ms[0]["depressive_episodes"] == "<5" and ms[0]["mood_disorders"] == "<5" and ms[0]["other_chapter_v"] == "suppr."
    assert ms[1]["depressive_episodes"] == "suppr." and ms[1]["mood_disorders"] == "suppr." and ms[1]["other_chapter_v"] == "suppr."
