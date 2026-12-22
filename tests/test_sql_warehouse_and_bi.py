"""Tests for Stage 2 SQLite Star Schema, Stage 3 Power BI package, Factorial profile, Mode 3 gates & English repo naming."""

import json
from pathlib import Path
import sqlite3
import sys

import pandas as pd
import pytest

from acquisition.cli import main as cli_main
from acquisition.services.acquisition_service import FULL_EXTRACTION_CONFIRM_PHRASE, run_full_extraction
from src.epidemiological_analytics import analyze_factorial_profile
from src.sql_warehouse import STAR_SCHEMA_TABLES, build_sql_warehouse, pseudonymize_aih


def _make_synthetic_validated_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "N_AIH": "9999100000001",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "4",
                "IDADE": "16",
                "IDADE_ANOS": 16.0,
                "FAIXA_ETARIA": "15 to 17 years",
                "SEXO": "3",
                "DIAG_PRINC": "F329",
                "GRUPO_CID10": "depressive_episodes",
                "DIAGSEC1": "Z915",
                "TPDISEC1": "2",
                "DT_INTER": "20240110",
                "DT_SAIDA": "20240115",
                "DIAS_PERM": 5,
                "VAL_TOT": 850.50,
                "IDENT": "1",
                "CAR_INT": "02",
                "ESPEC": "87",
                "CNES": "2149999",
                "MORTE": "0",
                "NASC": "20070514",
                "CEP": "39400000",
                "CPF_AUT": "12345678901",
                "COMPETENCIA": "2024-01",
                "MES_CMPT": "01",
            },
            {
                "N_AIH": "9999100000002",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "4",
                "IDADE": "3",
                "IDADE_ANOS": 3.0,
                "FAIXA_ETARIA": "1 to 4 years",
                "SEXO": "1",
                "DIAG_PRINC": "F328",
                "GRUPO_CID10": "depressive_episodes",
                "DIAGSEC1": "",
                "TPDISEC1": "",
                "DT_INTER": "20240905",
                "DT_SAIDA": "20240907",
                "DIAS_PERM": 2,
                "VAL_TOT": 420.00,
                "IDENT": "1",
                "CAR_INT": "02",
                "ESPEC": "07",
                "CNES": "2148888",
                "MORTE": "0",
                "NASC": "20210202",
                "CEP": "39401000",
                "CPF_AUT": "99999999999",
                "COMPETENCIA": "2024-09",
                "MES_CMPT": "09",
            },
            {
                "N_AIH": "9999100000003",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "310620",
                "COD_IDADE": "4",
                "IDADE": "14",
                "IDADE_ANOS": 14.0,
                "FAIXA_ETARIA": "10 to 14 years",
                "SEXO": "3",
                "DIAG_PRINC": "T432",
                "GRUPO_CID10": "other_or_unmapped",
                "DIAGSEC1": "X619",
                "TPDISEC1": "2",
                "DT_INTER": "20241101",
                "DT_SAIDA": "20241104",
                "DIAS_PERM": 3,
                "VAL_TOT": 510.00,
                "IDENT": "1",
                "CAR_INT": "02",
                "ESPEC": "07",
                "CNES": "2147777",
                "MORTE": "0",
                "NASC": "20100115",
                "CEP": "39402000",
                "CPF_AUT": "88888888888",
                "COMPETENCIA": "2024-11",
                "MES_CMPT": "11",
            },
            {
                "N_AIH": "9999100000004",
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "COD_IDADE": "3",
                "IDADE": "6",
                "IDADE_ANOS": 0.5,
                "FAIXA_ETARIA": "< 1 year",
                "SEXO": "1",
                "DIAG_PRINC": "J189",
                "GRUPO_CID10": "other_or_unmapped",
                "DIAGSEC1": "",
                "TPDISEC1": "",
                "DT_INTER": "20240520",
                "DT_SAIDA": "20240526",
                "DIAS_PERM": 6,
                "VAL_TOT": 1100.00,
                "IDENT": "1",
                "CAR_INT": "01",
                "ESPEC": "07",
                "CNES": "2149999",
                "MORTE": "1",
                "NASC": "20231110",
                "CEP": "39403000",
                "CPF_AUT": "77777777777",
                "COMPETENCIA": "2024-05",
                "MES_CMPT": "05",
            },
        ]
    )


def test_sql_warehouse_reconciles_and_strips_pii(tmp_path: Path) -> None:
    df = _make_synthetic_validated_df()
    db_path = tmp_path / "warehouse" / "sihsus_test.db"
    export_dir = tmp_path / "warehouse" / "powerbi_export"

    summary = build_sql_warehouse(
        df,
        db_path=db_path,
        export_dir=export_dir,
        validated_competencies=["2024-01", "2024-05", "2024-09", "2024-11"],
    )

    assert db_path.exists()
    assert summary["sql_vs_python_reconciled"] is True
    assert summary["queries_verified"] == 10
    assert summary["table_counts"]["fact_aih_admissions"] == 4
    assert summary["table_counts"]["fact_secondary_diagnoses"] == 2
    assert summary["exported_file_count"] == len(STAR_SCHEMA_TABLES) * 2

    conn = sqlite3.connect(db_path)
    try:
        for view_name in summary["bi_views"]:
            rows = conn.execute(f"SELECT * FROM {view_name}").fetchall()
            assert isinstance(rows, list)

        fact_cols = {r[1].upper() for r in conn.execute("PRAGMA table_info(fact_aih_admissions)").fetchall()}
        for pii_col in ("N_AIH", "NASC", "CEP", "CPF_AUT"):
            assert pii_col not in fact_cols
    finally:
        conn.close()

    for tbl in STAR_SCHEMA_TABLES:
        csv_text = (export_dir / f"{tbl}.csv").read_text(encoding="utf-8")
        assert "9999100000001" not in csv_text
        assert "12345678901" not in csv_text
        assert (export_dir / f"{tbl}.parquet").exists()


def test_factorial_profile_computes_sex_urgency_flow_and_los_buckets() -> None:
    df = _make_synthetic_validated_df()
    fp = analyze_factorial_profile(df)
    assert fp["sex_distribution"]["all_pediatric"]["female_pct"] == 50.0
    assert fp["sex_distribution"]["chapter_v"]["total"] == 2
    assert fp["care_urgency"]["chapter_v"]["urgency_pct"] == 100.0
    assert fp["territorial_flow"]["chapter_v"]["in_munic_pct"] == 100.0
    assert fp["mortality"]["all_pediatric_deaths"] == 1
    assert fp["mortality"]["chapter_v_deaths"] == 0
    assert len(fp["quarterly_seasonality"]["quarters"]) == 4


def test_cli_build_warehouse_executes_cleanly(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    df = _make_synthetic_validated_df()
    val_dir = tmp_path / "val"
    raw_dir = tmp_path / "raw"
    logs_dir = tmp_path / "logs"
    val_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    pq = val_dir / "RDMG_2015_2025_validated.parquet"
    df.to_parquet(pq, index=False)

    db_path = tmp_path / "cli_wh.db"
    exp_dir = tmp_path / "cli_pbi"
    cfg_path = tmp_path / "cli_cfg.yaml"
    cfg_path.write_text(
        "\n".join(
            [
                "scope:",
                "  period_start_year: 2015",
                "  period_end_year: 2025",
                "acquisition:",
                "  default_uf: MG",
                f"  raw_dir: {raw_dir.as_posix()}",
                f"  validated_dir: {val_dir.as_posix()}",
                f"  logs_dir: {logs_dir.as_posix()}",
                f"  warehouse_db: {db_path.as_posix()}",
                f"  powerbi_export_dir: {exp_dir.as_posix()}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "acquisition.cli",
            "--config",
            str(cfg_path),
            "build-warehouse",
            "--uf",
            "MG",
            "--historical",
        ],
    )
    rc = cli_main()
    assert rc == 0
    out = capsys.readouterr().out
    payload = json.loads(out)
    assert payload["sql_vs_python_reconciled"] is True
    assert payload["table_counts"]["fact_aih_admissions"] == 4
    assert (logs_dir / "warehouse_summary.json").exists()


def test_mode3_confirmation_phrase_gate_even_when_yaml_enabled(tmp_path: Path) -> None:
    cfg_path = tmp_path / "cfg.yaml"
    cfg_path.write_text(
        "\n".join(
            [
                "scope:",
                "  period_start_year: 2024",
                "  period_end_year: 2024",
                "acquisition:",
                "  default_uf: MG",
                "  pilot_approved: true",
                "  full_extraction_enabled: true",
                f"  raw_dir: {(tmp_path / 'raw').as_posix()}",
                f"  validated_dir: {(tmp_path / 'val').as_posix()}",
                f"  logs_dir: {(tmp_path / 'logs').as_posix()}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    with pytest.raises(PermissionError):
        run_full_extraction(
            config_path=cfg_path,
            confirm_authorized=True,
            confirmation_phrase="WRONG_PHRASE",
            download_missing=False,
        )


def test_powerbi_package_and_english_repo_standardization() -> None:
    for rel in (
        "bi/dax_measures.dax",
        "bi/power_query_m/load_star_schema.pq",
        "bi/theme_quantum_sihsus.json",
        "bi/POWERBI_INTEGRATION_GUIDE.md",
        "sql/schema.sql",
        "sql/views_powerbi.sql",
        "sql/epidemiological_queries.sql",
        "docs/study_plan/schedule.md",
        "docs/study_plan/resources.md",
        "docs/study_plan/notes/week-01.md",
        "docs/study_plan/notes/week-02.md",
        "docs/study_plan/notes/week-03.md",
        "docs/study_plan/notes/week-04.md",
        "index.html",
    ):
        assert Path(rel).exists(), f"Missing expected v4.0.0 artifact: {rel}"

    theme = json.loads(Path("bi/theme_quantum_sihsus.json").read_text(encoding="utf-8"))
    assert "dataColors" in theme and len(theme["dataColors"]) >= 5

    # Ensure retired Portuguese filenames & duplicate HTML are gone
    assert not Path("PAINEL_ESTUDOS.html").exists()
    assert not Path("docs/study_plan/anotacoes").exists()
    assert not Path("docs/study_plan/cronograma.md").exists()
    assert not Path("docs/study_plan/recursos.md").exists()
    assert FULL_EXTRACTION_CONFIRM_PHRASE == "AUTHORIZE_FULL_2015_2025"


def test_build_journal_and_ai_disclosure_integrated() -> None:
    journal = Path("docs/BUILD_JOURNAL.md").read_text(encoding="utf-8")
    disclosure = Path("docs/AI_DISCLOSURE_AND_PROVENANCE.md").read_text(encoding="utf-8")
    nav_js = Path("assets/js/navigation-schema.js").read_text(encoding="utf-8")
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")

    assert "2026-11-28" in journal and "2026-12-03" in journal
    assert "ZKOVRE3L" in journal and "xtYnZWyVqN" in journal
    assert "A2" in journal
    assert "ICMJE" in disclosure and "CRediT" in disclosure
    assert "46,134" in disclosure and "SQL == Python" in disclosure
    assert "docs/build-journal" in nav_js
    assert "key === 'build-journal'" in shell_js
    assert "AUTHORIZE_FULL_2015_2025" not in shell_js


def test_sql_cardinality_gate_prevents_diagsec_fanout_and_uses_hmac(tmp_path: Path) -> None:
    """SQL_CARDINALITY_GATE & non-public HMAC salt regression test."""
    import hashlib

    df = _make_synthetic_validated_df().copy()
    # Force one AIH to carry two DIAGSEC slots (triggers 1:N join fan-out if unaggregated)
    df.loc[0, "DIAGSEC1"] = "X600"
    df.loc[0, "DIAGSEC2"] = "F411"

    db_path = tmp_path / "wh_fanout.db"
    export_dir = tmp_path / "pbi_fanout"
    summary = build_sql_warehouse(
        df,
        db_path=db_path,
        export_dir=export_dir,
        validated_competencies=["2024-01", "2024-05", "2024-09", "2024-11"],
    )
    assert summary["sql_vs_python_reconciled"] is True
    checks = {c["metric"]: c for c in summary["reconciliation_checks"]}
    assert checks["sql_cardinality_gate_diagsec_view"]["match"] is True
    assert checks["sql_cardinality_gate_fact_view"]["match"] is True

    conn = sqlite3.connect(db_path)
    try:
        tot_diagsec = conn.execute("SELECT SUM(total_accepted_aihs) FROM vw_bi_diagsec_completeness").fetchone()[0]
        assert int(tot_diagsec) == len(df)
        tot_fact = conn.execute("SELECT COUNT(*) FROM vw_bi_fact_aih").fetchone()[0]
        assert int(tot_fact) == len(df)
    finally:
        conn.close()

    # Verify HMAC pseudonymization does NOT equal legacy fixed public salt SHA-256
    legacy_hash = hashlib.sha256(b"SIHSUS_MOC_AIH::9999100000001").hexdigest()[:24]
    assert pseudonymize_aih("9999100000001") != legacy_hash
    assert len(pseudonymize_aih("9999100000001")) == 24
