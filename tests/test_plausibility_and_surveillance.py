"""Tests for v3.1.0 clinical-age plausibility, bidirectional X60–X84 recheck, Y10–Y34, T36–T50 & shortcut fixes."""

import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

from acquisition.services.dashboard_sync import _sanitize_epidemio_for_public_snapshot
from src.epidemiological_analytics import (
    analyze_clinical_plausibility,
    analyze_secondary_surveillance,
    analyze_self_harm_x60_x84,
    build_epidemiological_analytics,
    compute_epidemiological_expansion,
    evaluate_clinical_plausibility,
    export_plausibility_audit_artifacts,
)


def _sample_cohort_df() -> pd.DataFrame:
    """Synthetic LGPD-safe cohort mixing plausible, anomaly, review, Y10–Y34, T36–T50, T63 & multi-DIAGSEC."""
    return pd.DataFrame(
        [
            # 1. <1y depressive anomaly (CPA_CAPV_UNDER5)
            {
                "N_AIH": "9900000000001",
                "COMPETENCIA": "2024-09",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "3",
                "IDADE": "3",
                "IDADE_ANOS": 0.0,
                "FAIXA_ETARIA": "< 1 year",
                "NASC": "20240515",
                "CEP": "39400000",
                "SEXO": "3",
                "DIAG_PRINC": "F328",
                "DIAGSEC1": "",
                "DIAGSEC2": "",
                "ESPEC": "87",
                "PROC_REA": "0303170131",
                "DIAS_PERM": 2,
                "IDENT": "1",
                "COBRANCA": "12",
                "CNES": "2219638",
            },
            # 2. 3y X60-X84 anomaly (CPA_SELFHARM_UNDER5)
            {
                "N_AIH": "9900000000002",
                "COMPETENCIA": "2024-11",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "4",
                "IDADE": "3",
                "IDADE_ANOS": 3.0,
                "FAIXA_ETARIA": "1 to 4 years",
                "NASC": "20210110",
                "CEP": "39400001",
                "SEXO": "1",
                "DIAG_PRINC": "T16",
                "DIAGSEC1": "X845",
                "DIAGSEC2": "",
                "ESPEC": "01",
                "PROC_REA": "0404010318",
                "DIAS_PERM": 0,
                "IDENT": "1",
                "COBRANCA": "12",
                "CNES": "2219654",
            },
            # 3. 7y X60-X84 review required (CPA_SELFHARM_5_TO_9)
            {
                "N_AIH": "9900000000003",
                "COMPETENCIA": "2024-04",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "4",
                "IDADE": "7",
                "IDADE_ANOS": 7.0,
                "FAIXA_ETARIA": "5 to 9 years",
                "NASC": "20160920",
                "CEP": "39400002",
                "SEXO": "3",
                "DIAG_PRINC": "T192",
                "DIAGSEC1": "X789",
                "DIAGSEC2": "",
                "ESPEC": "07",
                "PROC_REA": "0308030010",
                "DIAS_PERM": 1,
                "IDENT": "1",
                "COBRANCA": "12",
                "CNES": "2219654",
            },
            # 4. 11y Drug poisoning + X649 without Cap V (Group B, plausible)
            {
                "N_AIH": "9900000000004",
                "COMPETENCIA": "2024-11",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "4",
                "IDADE": "11",
                "IDADE_ANOS": 11.0,
                "FAIXA_ETARIA": "10 to 14 years",
                "NASC": "20130301",
                "CEP": "39400003",
                "SEXO": "3",
                "DIAG_PRINC": "T432",
                "DIAGSEC1": "X649",
                "DIAGSEC2": "",
                "ESPEC": "07",
                "PROC_REA": "0308020030",
                "DIAS_PERM": 5,
                "IDENT": "1",
                "COBRANCA": "12",
                "CNES": "2219654",
            },
            # 5. 16y F329 plausible (no secondary)
            {
                "N_AIH": "9900000000005",
                "COMPETENCIA": "2024-08",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "4",
                "IDADE": "16",
                "IDADE_ANOS": 16.0,
                "FAIXA_ETARIA": "15 to 17 years",
                "NASC": "20080202",
                "CEP": "39400004",
                "SEXO": "3",
                "DIAG_PRINC": "F329",
                "DIAGSEC1": "",
                "DIAGSEC2": "",
                "ESPEC": "87",
                "PROC_REA": "0303170131",
                "DIAS_PERM": 6,
                "IDENT": "1",
                "COBRANCA": "12",
                "CNES": "2219638",
            },
            # 6. 14y Y10-Y34 undetermined intent + T420
            {
                "N_AIH": "9900000000006",
                "COMPETENCIA": "2024-07",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "4",
                "IDADE": "14",
                "IDADE_ANOS": 14.0,
                "FAIXA_ETARIA": "10 to 14 years",
                "NASC": "20100105",
                "CEP": "39400005",
                "SEXO": "3",
                "DIAG_PRINC": "T420",
                "DIAGSEC1": "Y190",
                "DIAGSEC2": "",
                "ESPEC": "07",
                "PROC_REA": "0308020030",
                "DIAS_PERM": 2,
                "IDENT": "1",
                "COBRANCA": "12",
                "CNES": "2219654",
            },
            # 7. 4y Scorpion venom (T632) — MUST be excluded from T36–T50 drug poisonings
            {
                "N_AIH": "9900000000007",
                "COMPETENCIA": "2024-06",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "4",
                "IDADE": "4",
                "IDADE_ANOS": 4.0,
                "FAIXA_ETARIA": "1 to 4 years",
                "NASC": "20200606",
                "CEP": "39400006",
                "SEXO": "1",
                "DIAG_PRINC": "T632",
                "DIAGSEC1": "X220",
                "DIAGSEC2": "",
                "ESPEC": "07",
                "PROC_REA": "0308020030",
                "DIAS_PERM": 2,
                "IDENT": "1",
                "COBRANCA": "12",
                "CNES": "2219654",
            },
        ]
    )


def test_alias_and_clinical_plausibility_classification_and_sensitivity() -> None:
    assert build_epidemiological_analytics is compute_epidemiological_expansion
    df = _sample_cohort_df()

    assert evaluate_clinical_plausibility(df.iloc[0])["flag"] == "AGE_CLINICAL_ANOMALY"
    assert evaluate_clinical_plausibility(df.iloc[1])["flag"] == "AGE_CLINICAL_ANOMALY"
    assert evaluate_clinical_plausibility(df.iloc[2])["flag"] == "AGE_REVIEW_REQUIRED"
    assert evaluate_clinical_plausibility(df.iloc[3])["flag"] == "PLAUSIBLE"
    assert evaluate_clinical_plausibility(df.iloc[4])["flag"] == "PLAUSIBLE"

    plaus = analyze_clinical_plausibility(df, raw_dir=None)
    assert plaus["total_accepted_aihs"] == 7
    assert plaus["anomaly_count"] == 2
    assert plaus["review_required_count"] == 1
    assert plaus["total_flagged_count"] == 3

    sens = plaus["sensitivity_summary"]
    assert sens["chapter_v_raw"] == 2
    assert sens["chapter_v_plausible_only"] == 1
    assert sens["depressive_raw"] == 2
    assert sens["depressive_plausible_only"] == 1
    assert sens["self_harm_raw"] == 3
    assert sens["self_harm_plausible_only"] == 2
    assert sens["self_harm_excluding_review"] == 1


def test_bidirectional_self_harm_x60_x84_cross_check_without_double_counting() -> None:
    df = pd.DataFrame(
        [
            # Via 1: Cap. V principal + multiple secondary X60-X84 on same AIH -> counts once
            {
                "N_AIH": "8800000000001",
                "COMPETENCIA": "2024-05",
                "FAIXA_ETARIA": "15 to 17 years",
                "IDADE_ANOS": 16.0,
                "DIAG_PRINC": "F329",
                "DIAGSEC1": "X649",
                "DIAGSEC2": "X840",
                "DIAS_PERM": 4,
            },
            # Via 2: Non-Cap. V principal (T432) + X649 + multiple secondary F codes -> counts once
            {
                "N_AIH": "8800000000002",
                "COMPETENCIA": "2024-06",
                "FAIXA_ETARIA": "15 to 17 years",
                "IDADE_ANOS": 15.0,
                "DIAG_PRINC": "T432",
                "DIAGSEC1": "X649",
                "DIAGSEC2": "F322",
                "DIAGSEC3": "F411",
                "DIAS_PERM": 5,
            },
            # Group B: T432 + X649 without any Cap. V code
            {
                "N_AIH": "8800000000003",
                "COMPETENCIA": "2024-07",
                "FAIXA_ETARIA": "10 to 14 years",
                "IDADE_ANOS": 12.0,
                "DIAG_PRINC": "T432",
                "DIAGSEC1": "X649",
                "DIAGSEC2": "",
                "DIAS_PERM": 3,
            },
        ]
    )
    sh = analyze_self_harm_x60_x84(df)
    cc = sh["cross_check"]
    groups = {g["group"]: g["count"] for g in sh["groups"]}

    assert sh["total_self_harm_aihs"] == 3
    assert groups["A"] == 2
    assert groups["B"] == 1
    assert groups["C"] == 0
    assert cc["via1_primary_capv_with_secondary_x60_x84"] == 1
    assert cc["via2_non_capv_primary_with_x60_x84_and_capv_secondary"] == 1
    assert cc["total_x60_x84_linked_to_capv_unique_aihs"] == 2
    assert cc["recheck_partition_consistent"] is True


def test_secondary_surveillance_separates_y10_y34_and_t36_t50_from_t63_and_x60_x84() -> None:
    df = _sample_cohort_df()
    exp = compute_epidemiological_expansion(df, raw_dir=None)
    surv = exp["secondary_surveillance"]

    comp = surv["diagsec_completeness"]
    assert comp["total_aihs"] == 7
    assert comp["diagsec1_filled"] == 5
    assert comp["diagsec2_to_9_filled"] == 0
    assert comp["hospital_coding_limitation_detected"] is True

    ui = surv["undetermined_intent_y10_y34"]
    dp = surv["drug_poisoning_t36_t50"]
    assert ui["total_aihs"] == 1
    assert dp["total_aihs"] == 2  # T432 and T420 only; T632 scorpion excluded
    assert dp["excluded_animal_venom_t63_count"] == 1
    assert exp["self_harm_x60_x84"]["total_self_harm_aihs"] == 3
    assert exp["reconciliation"]["reconciliation_consistent"] is True


def test_lgpd_sanitization_strips_pii_from_public_payload_and_audit_doc(tmp_path: Path) -> None:
    df = _sample_cohort_df()
    exp = compute_epidemiological_expansion(df, raw_dir=None)
    sanitized = _sanitize_epidemio_for_public_snapshot(exp)
    dumped = json.dumps(sanitized, ensure_ascii=False)

    # Strict v4.1.0 two-environment isolation: strip N_AIH, NASC, CEP, nascYm, CNES & row arrays from public payload
    assert "9900000000001" not in dumped
    assert "20240515" not in dumped
    assert "39400000" not in dumped
    assert "2024-05" not in dumped
    assert sanitized["research_explorer_records"] == []
    assert sanitized["clinical_plausibility"]["flagged_records"] == []
    # LGPD/ECA v2.0.0: small flagged count (<5) must be masked in public sanitized payload (raw 3 stays in local audit)
    assert sanitized["clinical_plausibility"]["flagged_records_count_preserved"] == "<5"

    local_csv = tmp_path / "audit_local.csv"
    public_md = tmp_path / "audit_public.md"
    res = export_plausibility_audit_artifacts(
        df, local_csv_path=local_csv, public_md_path=public_md, raw_dir=None
    )
    assert res["total_flagged_count"] == 3
    assert local_csv.exists()
    md_text = public_md.read_text(encoding="utf-8")
    assert "9900000000001" not in md_text
    assert "20240515" not in md_text
    assert "39400000" not in md_text
    assert ("| `COBRANCA`" + " / `CNES` |") not in md_text
    assert "<5" in md_text

    # Also verify committed public audit report in docs/ has zero 13-digit N_AIH and zero masked birth months
    committed_md = Path("docs/clinical_plausibility_audit_2024.md")
    assert committed_md.exists()
    committed_txt = committed_md.read_text(encoding="utf-8")
    assert re.search(r"\b\d{13}\b", committed_txt) is None
    assert "202405" not in committed_txt
    assert ("| `COBRANCA`" + " / `CNES` |") not in committed_txt


def test_cli_audit_plausibility_subcommand(tmp_path: Path) -> None:
    df = _sample_cohort_df()
    val_dir = tmp_path / "validated"
    val_dir.mkdir(parents=True, exist_ok=True)
    df.to_parquet(val_dir / "RDMG2024_annual_validated.parquet", index=False)

    cfg = tmp_path / "cfg.yaml"
    cfg.write_text(
        f"acquisition:\n  validated_dir: '{val_dir.as_posix()}'\n  raw_dir: '{(tmp_path / 'raw').as_posix()}'\n  logs_dir: '{(tmp_path / 'logs').as_posix()}'\n",
        encoding="utf-8",
    )

    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "acquisition.cli",
            "--config",
            str(cfg),
            "audit-plausibility",
            "--year",
            "2024",
            "--uf",
            "MG",
            "--competency",
            "2024-09",
            "--flag",
            "AGE_CLINICAL_ANOMALY",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    out = json.loads(proc.stdout)
    assert len(out["flagged_records"]) == 1
    assert out["flagged_records"][0]["diagPrinc"] == "F328"


def test_dashboard_shortcuts_filter_modal_and_chart6_present() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    ws_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")

    assert "WS_NAV.navigateTo('research/epidemiology')" in html
    assert 'id="epiResearchFilterBar"' in html
    assert 'id="epiPlausibilityCard"' in html
    assert 'id="epiAuditModal"' in html
    assert "Secondary Surveillance, DIAGSEC Completeness & Plausibility" in ws_js


def test_cli_utf8_io_barrier_without_pythonioencoding(tmp_path: Path) -> None:
    """UTF8_IO_BARRIER: CLI stdout/stderr must emit UTF-8 (en-dashes, arrows) without PYTHONIOENCODING."""
    import os

    df = _sample_cohort_df()
    val_dir = tmp_path / "validated"
    val_dir.mkdir(parents=True, exist_ok=True)
    df.to_parquet(val_dir / "RDMG2024_annual_validated.parquet", index=False)

    cfg = tmp_path / "cfg_utf8.yaml"
    cfg.write_text(
        f"acquisition:\n  validated_dir: '{val_dir.as_posix()}'\n  raw_dir: '{(tmp_path / 'raw').as_posix()}'\n  logs_dir: '{(tmp_path / 'logs').as_posix()}'\n",
        encoding="utf-8",
    )

    clean_env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONIOENCODING"}
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "acquisition.cli",
            "--config",
            str(cfg),
            "audit-plausibility",
            "--year",
            "2024",
            "--uf",
            "MG",
        ],
        capture_output=True,
        env=clean_env,
        check=True,
    )
    out = json.loads(proc.stdout.decode("utf-8"))
    assert len(out["flagged_records"]) >= 1
