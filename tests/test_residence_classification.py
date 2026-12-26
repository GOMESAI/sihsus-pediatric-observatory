"""Unit, integration, reconciliation & privacy anti-derivation tests for core/residence.py."""

from pathlib import Path
import json
import re

import pandas as pd

from core.residence import (
    A_MOC_RESIDENT,
    A_OTHER_MG_RESIDENT,
    RESIDENCE_UNKNOWN_OR_INVALID,
    RESIDENT_MG,
    RESIDENT_OTHER_UF,
    build_mg_residence_occurrence_summary,
    build_moc_residence_occurrence_summary,
    classify_residence_mg,
    classify_residence_moc,
    dedup_with_residence_audit,
    ibge_7_to_6_if_valid,
    normalize_munic_code,
    sql_is_mg_resident_expr,
)


def test_normalize_and_classify_edge_cases() -> None:
    # Valid 6-digit MG & MOC
    assert normalize_munic_code("314330") == "314330"
    assert normalize_munic_code("  314330  ") == "314330"
    assert normalize_munic_code("314330.0") == "314330"
    assert classify_residence_mg("314330") == RESIDENT_MG
    assert classify_residence_moc("314330") == A_MOC_RESIDENT
    assert classify_residence_mg("310620") == RESIDENT_MG
    assert classify_residence_moc("310620") == A_OTHER_MG_RESIDENT

    # Valid other UF
    assert classify_residence_mg("355030") == RESIDENT_OTHER_UF
    assert classify_residence_moc("355030") == RESIDENT_OTHER_UF

    # 7-digit IBGE check-digit validation (3143302 is valid Montes Claros; 3143309 invalid!)
    assert ibge_7_to_6_if_valid("3143302") == "314330"
    assert normalize_munic_code("3143302") == "314330"
    assert ibge_7_to_6_if_valid("3143309") is None
    assert classify_residence_mg("3143309") == RESIDENCE_UNKNOWN_OR_INVALID

    # Leading zero preservation (never cast away, rejected if invalid UF prefix)
    assert normalize_munic_code("012345") is None
    assert classify_residence_mg("012345") == RESIDENCE_UNKNOWN_OR_INVALID

    # Null, empty, spaces, ignored magic codes, bad lengths, non-numeric
    for bad in (None, float("nan"), "", "   ", "000000", "999999", "31433", "31433000", "ABCDEF", "314330.5", "990001"):
        assert normalize_munic_code(bad) is None, f"Should reject {bad!r}"
        assert classify_residence_mg(bad) == RESIDENCE_UNKNOWN_OR_INVALID
        assert classify_residence_moc(bad) == RESIDENCE_UNKNOWN_OR_INVALID


def test_dedup_with_residence_audit_detects_divergent_munic_res() -> None:
    df = pd.DataFrame([
        {"N_AIH": "1001", "MUNIC_RES": "355030", "MUNIC_MOV": "310620", "IDENT": "5", "_bronze_competency": "2024-01", "DT_INTER": "20240101"},
        {"N_AIH": "1001", "MUNIC_RES": "310620", "MUNIC_MOV": "310620", "IDENT": "1", "_bronze_competency": "2024-02", "DT_INTER": "20240101"},
        {"N_AIH": "1002", "MUNIC_RES": "314330", "MUNIC_MOV": "314330", "IDENT": "1", "_bronze_competency": "2024-01", "DT_INTER": "20240102"},
    ])
    dedup, audit = dedup_with_residence_audit(df)
    assert len(dedup) == 2
    assert audit["duplicate_naih_rows"] == 1
    assert audit["divergent_munic_res_naihs"] == 1
    # Deterministic IDENT=='1' priority picks 310620 over IDENT=='5' 355030
    picked = dedup.loc[dedup["N_AIH"] == "1001", "MUNIC_RES"].iloc[0]
    assert picked == "310620"


def test_mg_and_moc_summaries_suppress_small_cells_and_prevent_subtraction() -> None:
    # MG fixture: 10 resident_MG, 2 other_UF (<5), 0 unknown
    rows = [
        {"N_AIH": f"R{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "310620", "_bronze_competency": "2024-01", "IDENT": "1", "DT_INTER": "20240101"}
        for i in range(10)
    ] + [
        {"N_AIH": f"O{i}", "MUNIC_RES": "355030", "MUNIC_MOV": "310620", "_bronze_competency": "2024-01", "IDENT": "1", "DT_INTER": "20240101"}
        for i in range(2)
    ]
    df, audit = dedup_with_residence_audit(pd.DataFrame(rows))
    res = build_mg_residence_occurrence_summary(df, [("2024-2024", 2024, 2024)], audit, "fixture_b")
    assert res["occurrence_total"]["count"] == 12
    assert res["resident_other_UF"]["display"] == "<5"
    assert res["resident_MG"]["display"] == "supr."
    assert res["diff_occ_minus_res"]["suppressed"] is True
    assert res["diff_pct_vs_res"] is None

    # MOC fixture: cross-surface anti-oracle suppresses moc_resident and other_MG_resident when res_out_moc in 1..4
    a_res_df = pd.DataFrame([
        {"N_AIH": f"A{i}", "MUNIC_RES": "314330", "MUNIC_MOV": "314330" if i < 9 else "310620", "_bronze_competency": "2024-01", "IDENT": "1", "DT_INTER": "20240101"}
        for i in range(11)
    ])
    a_occ_df = pd.DataFrame([
        {"N_AIH": f"A{i}", "MUNIC_RES": "314330", "MUNIC_MOV": "314330", "_bronze_competency": "2024-01", "IDENT": "1", "DT_INTER": "20240101"}
        for i in range(9)
    ] + [
        {"N_AIH": f"M{i}", "MUNIC_RES": "310730", "MUNIC_MOV": "314330", "_bronze_competency": "2024-01", "IDENT": "1", "DT_INTER": "20240101"}
        for i in range(8)
    ])
    d_res, aud_r = dedup_with_residence_audit(a_res_df)
    d_occ, aud_o = dedup_with_residence_audit(a_occ_df)
    moc_out = build_moc_residence_occurrence_summary(d_res, d_occ, aud_r, aud_o)
    assert moc_out["resident_total"]["count"] == 11
    assert moc_out["occurrence_total"]["count"] == 17
    assert moc_out["occurrence_moc_resident"]["display"] == "supr."
    assert moc_out["occurrence_other_MG_resident"]["display"] == "supr."
    assert moc_out["resident_treated_outside_moc_in_mg"]["display"] == "<5"


def test_bc_main_rate_queries_use_shared_residence_filter() -> None:
    for rel in ("studies/series_2015_2025.py", "studies/thoth_wave_engine.py"):
        src = Path(rel).read_text(encoding="utf-8")
        assert "from core.residence import" in src, f"{rel} must import shared core.residence"
        assert "classify_residence_mg" in src or "sql_is_mg_resident_expr" in src
    assert "SUBSTR" in sql_is_mg_resident_expr("MUNIC_RES")
    assert "'31'" in sql_is_mg_resident_expr("MUNIC_RES")


def test_generated_outputs_align_resident_rates_and_have_zero_leaks() -> None:
    js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    payload = json.loads(m.group(1))

    # Study A: MOC residents (715 / 97,905)
    a_rxo = payload["niches"]["study_a_pediatric_mh"]["residence_x_occurrence"]
    assert a_rxo["resident_total"]["count"] == 715
    assert a_rxo["occurrence_total"]["count"] == 851
    assert a_rxo["occurrence_moc_resident"]["display"] == "supr."
    assert a_rxo["occurrence_other_MG_resident"]["display"] == "supr."

    # Study B: resident_MG rate (5,485 / 4,517,400 = 121.42 cum, 11.04/yr); occurrence = 5,515
    b_rxo = payload["niches"]["study_b_scorpionism"]["residence_x_occurrence"]
    assert b_rxo["occurrence_total"]["count"] == 5515
    assert b_rxo["resident_MG"]["count"] == 5485
    assert b_rxo["resident_other_UF"]["count"] == 30
    assert b_rxo["residence_unknown_or_invalid"]["count"] == 0
    b_fp = payload["niches"]["study_b_scorpionism"]["full_period"]
    assert abs(b_fp["rate_100k"] - 121.42) <= 0.02
    assert abs(b_fp["annual_mean_rate_100k"] - 11.04) <= 0.02

    # Study C: resident_MG rate (3,967 / 4,517,400 = 87.82 cum, 14.64/yr); occurrence = 3,992
    c_rxo = payload["niches"]["study_c_covid19"]["residence_x_occurrence"]
    assert c_rxo["occurrence_total"]["count"] == 3992
    assert c_rxo["resident_MG"]["count"] == 3967
    assert c_rxo["resident_other_UF"]["count"] == 25
    assert c_rxo["residence_unknown_or_invalid"]["count"] == 0
    c_fp = payload["niches"]["study_c_covid19"]["full_period"]
    assert abs(c_fp["rate_100k"] - 87.82) <= 0.02
    assert abs(c_fp["annual_mean_rate_100k"] - 14.64) <= 0.02

    # No occurrence numerator divided by resident pop on single years of B or C
    for nid in ("study_b_scorpionism", "study_c_covid19"):
        for yr, yobj in payload["niches"][nid]["by_year"].items():
            if not yobj.get("structural_zero_pre_pandemic"):
                assert yobj["rate_100k"] is None, f"Single-year occurrence rate leaked for {nid} {yr}"
                assert yobj["annual_mean_rate_100k"] is None


def test_ui_null_safety_and_localization_for_maat_veto() -> None:
    """Regression test for Ma'at post-push audit veto items P1/P2/P3 on 01faa3e."""
    import shutil
    import subprocess

    wave_ui = Path("assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    ws_shell = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")

    # P1: rate null-safety in pointFromSlice, SVG <title>, #thothKpiRate, and Accessible Table
    assert "const isOmitted = r === null && !isSup && !isPre;" in wave_ui
    assert "Omitted (occ.)" in wave_ui and "Omitida (ocor.)" in wave_ui
    assert "rateOmitted: isOmitted" in wave_ui
    assert "Omitted: occurrence basis" in wave_ui and "Omitida: base ocorrência" in wave_ui
    assert "Rate omitted (occ.)" in wave_ui and "Taxa omitida (ocor.)" in wave_ui
    assert "Omitted (occurrence basis)" in wave_ui and "Omitida (base ocorrência)" in wave_ui
    assert "${slice.proportion_pct !== null ? fmtD(slice.proportion_pct, isEn) + '%' : '<5'} · ${fmtD(headlineRateVal, isEn)}" not in wave_ui
    assert "const p = numOrNull(ys.proportion_pct);" in wave_ui
    assert "(isSup ? fmtS(ys.total.display, isEn) : (isPre ? '0%' : '—'))" in wave_ui

    # P2: age-distribution bar null-safety and PT-BR CI localization in workspace-shell.js
    assert "const hasRate = r.rate100k !== null && r.rate100k !== undefined;" in ws_shell
    assert "const hasCi = r.ciLow !== null && r.ciLow !== undefined && r.ciHigh !== null && r.ciHigh !== undefined;" in ws_shell
    assert "const ciTxt = isEn ? '95% CI' : 'IC 95%';" in ws_shell
    assert "taxa res. supr. <5/comp." in ws_shell and "res. rate suppressed <5/comp." in ws_shell
    assert "r.pct !== undefined && r.rate100k !== undefined" not in ws_shell

    # P3: safe diff sign/null formatting and localized other-UF keys
    assert "const fmtDiff = (cell) =>" in wave_ui
    assert "const fmtDiffPct = (val) =>" in wave_ui
    assert "const fmtUfKey = (k) =>" in wave_ui
    assert "outras ${m[1]} UFs (<5 agrupadas)" in wave_ui
    assert "+${esc(fmtS(rxo.diff_occ_minus_res.display, isEn))}" not in wave_ui
    assert "+${esc(fmtS(b.diff_occ_minus_res.display, isEn))}" not in wave_ui

    # P3: dead legacy _dedup helper removed from thoth_wave_engine.py
    tw_py = Path("studies/thoth_wave_engine.py").read_text(encoding="utf-8")
    assert "def _dedup(" not in tw_py

    # Run real JS syntax check & behavioral probe whenever Node is available (e.g., CI runner)
    node = shutil.which("node")
    if node:
        for rel in ("assets/js/thoth-wave-ui.js", "assets/js/workspace-shell.js"):
            subprocess.check_call([node, "--check", rel])
        probe = (
            "const fs=require('fs');const vm=require('vm');"
            "const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\\\"/g,'&quot;');"
            "const ctx={window:{},document:{getElementById:()=>null,querySelectorAll:()=>[]},"
            "location:{search:'?scale=year&year=2024&ind=rate',href:'https://x/?scale=year&year=2024&ind=rate'},"
            "history:{replaceState:()=>{}},matchMedia:()=>({matches:false}),"
            "URL,URLSearchParams,Blob,setInterval,clearInterval,console};"
            "ctx.window=ctx;ctx.global=ctx;vm.createContext(ctx);"
            "vm.runInContext(fs.readFileSync('assets/js/thoth-wave-data.js','utf8'),ctx);"
            "vm.runInContext(fs.readFileSync('assets/js/thoth-wave-ui.js','utf8'),ctx);"
            "const bPt=ctx.window.THOTH_WAVE_UI.renderPanel({isEn:false,isTech:true,escapeHtml:esc},'study_b_scorpionism');"
            "if(!bPt.includes('Omitida (ocor.)')) throw new Error('missing Omitida (ocor.)');"
            "if(!bPt.includes('Taxa omitida (ocor.)')) throw new Error('missing Taxa omitida (ocor.)');"
            "if(!bPt.includes('Omitida (base ocorrência)')) throw new Error('missing table status PT');"
            "if(!bPt.includes('outras 7 UFs (&lt;5 agrupadas)=11')) throw new Error('missing localized UF key PT');"
            "if(bPt.includes('other 7 ufs lt5 grouped')) throw new Error('raw EN UF key leaked');"
            "if(/>416<\\/td>/.test(bPt)) throw new Error('raw occurrence count leaked into Rate column');"
            "ctx.__thothWaveState=null;"
            "const bEn=ctx.window.THOTH_WAVE_UI.renderPanel({isEn:true,isTech:true,escapeHtml:esc},'study_b_scorpionism');"
            "if(!bEn.includes('Omitted (occ.)')) throw new Error('missing Omitted (occ.)');"
            "if(!bEn.includes('Rate omitted (occ.)')) throw new Error('missing Rate omitted (occ.)');"
            "if(!bEn.includes('Omitted (occurrence basis)')) throw new Error('missing table status EN');"
            "if(!bEn.includes('other 7 UFs (&lt;5 grouped)=11')) throw new Error('missing formatted UF key EN');"
            "ctx.__thothWaveState=null;"
            "const cPt=ctx.window.THOTH_WAVE_UI.renderPanel({isEn:false,isTech:true,escapeHtml:esc},'study_c_covid19');"
            "if(!cPt.includes('outras 8 UFs (&lt;5 agrupadas)=20')) throw new Error('missing localized UF key Study C');"
            "if(/>150<\\/td>/.test(cPt)) throw new Error('raw occurrence count 150 leaked into Study C Rate column');"
            "ctx.__thothWaveState=null;"
            "const aPt=ctx.window.THOTH_WAVE_UI.renderPanel({isEn:false,isTech:true,escapeHtml:esc},'study_a_pediatric_mh');"
            "if(aPt.includes('Taxa omitida (ocor.)')) throw new Error('Study A resident rate should not be omitted');"
            "if(!aPt.includes('117,46/100 mil')) throw new Error('Study A 2024 rate missing');"
        )
        subprocess.check_call([node, "-e", probe])
