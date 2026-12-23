"""Tests for Layer A Bronze, DuckDB engine, Barreira 1 (0–17 universal), Menu Especial gate, and Studies A/B/C."""

import json
from pathlib import Path

import pandas as pd
import pytest

from core.bronze import discover_raw_dbc_series, ingest_repository_series_to_bronze, load_bronze_parquet
from core.contracts import StudyProtocolSpec, enforce_pediatric_envelope, validate_bronze_schema
from core.duckdb_engine import query_parquet, summarize_bronze_parquet
from core.protocol_gate import execute_menu_especial_gate, prepare_menu_especial_preview, read_gate_history
from studies.registry import get_study_runner, get_study_spec


def _make_synthetic_bronze_df() -> pd.DataFrame:
    rows = [
        # Study A pediatric MH (Montes Claros 314330, 15y, F329 + X600)
        {
            "N_AIH": "9999000000001", "MUNIC_RES": "314330", "MUNIC_MOV": "314330",
            "COD_IDADE": "4", "IDADE": "15", "SEXO": "3",
            "DT_INTER": "20240105", "DT_SAIDA": "20240108",
            "DIAG_PRINC": "F329", "DIAGSEC1": "X600", "IDENT": "1",
            "DIAS_PERM": "3", "VAL_TOT": "500.00", "MORTE": "0",
        },
        # Study B pediatric Scorpionism (BH 310620, 6y, T632 + X22)
        {
            "N_AIH": "9999000000002", "MUNIC_RES": "310620", "MUNIC_MOV": "310620",
            "COD_IDADE": "4", "IDADE": "6", "SEXO": "1",
            "DT_INTER": "20240110", "DT_SAIDA": "20240112",
            "DIAG_PRINC": "T632", "DIAGSEC1": "X22", "IDENT": "1",
            "DIAS_PERM": "2", "VAL_TOT": "410.00", "MORTE": "0",
        },
        # Study C pediatric COVID-19 (Contagem 311860, 4m -> COD_IDADE=3, B342)
        {
            "N_AIH": "9999000000003", "MUNIC_RES": "311860", "MUNIC_MOV": "311860",
            "COD_IDADE": "3", "IDADE": "4", "SEXO": "1",
            "DT_INTER": "20240115", "DT_SAIDA": "20240119",
            "DIAG_PRINC": "B342", "DIAGSEC1": "", "IDENT": "1",
            "DIAS_PERM": "4", "VAL_TOT": "800.00", "MORTE": "0",
        },
        # Adult 18+ T632 & B342 (MUST be rejected 100% by Barreira 1 PEDIATRIC_ENVELOPE_0_17)
        {
            "N_AIH": "9999000000004", "MUNIC_RES": "314330", "MUNIC_MOV": "314330",
            "COD_IDADE": "4", "IDADE": "42", "SEXO": "1",
            "DT_INTER": "20240118", "DT_SAIDA": "20240120",
            "DIAG_PRINC": "T632", "DIAGSEC1": "U071", "IDENT": "1",
            "DIAS_PERM": "2", "VAL_TOT": "900.00", "MORTE": "1",
        },
    ]
    df = pd.DataFrame(rows)
    df["_bronze_source_file"] = "RDMG2401_SYNTH.dbc"
    df["_bronze_sha256"] = "a" * 64
    df["_bronze_competency"] = "2024-01"
    df["_bronze_uf"] = "MG"
    df["_bronze_ingested_at"] = "2026-12-18T12:00:00+00:00"
    return df


def test_barreira1_pediatric_envelope_rejects_all_adults_across_ecosystem() -> None:
    """Barreira 1 guarantees 18+ adults never enter any study and StudyProtocolSpec refuses allow_adults=True."""
    bronze_df = validate_bronze_schema(_make_synthetic_bronze_df())
    assert len(bronze_df) == 4  # Bronze stays neutral (contains adult before gate)

    ped_df, rej_df, stats = enforce_pediatric_envelope(bronze_df)
    assert len(ped_df) == 3
    assert len(rej_df) == 1
    assert stats["adults_included_count"] == 0
    assert float(ped_df["IDADE_ANOS"].max()) <= 17.0

    with pytest.raises(ValueError, match="PEDIATRIC_ENVELOPE_0_17"):
        StudyProtocolSpec(
            study_id="study_b_scorpionism",
            title_en="Invalid adult test",
            title_pt="Teste inválido adulto",
            target_scope_label="Adults",
            icd10_inclusion_rules=["T632"],
            allow_adults=True,
        )


def test_duckdb_olap_and_menu_especial_abort_and_proceed_isolated(tmp_path: Path) -> None:
    """Verify DuckDB Parquet analytics and Menu Especial ABORT vs REVIEW_AND_PROCEED across Studies A, B, C."""
    bronze_pq = tmp_path / "bronze" / "RDMG2401_bronze.parquet"
    bronze_pq.parent.mkdir(parents=True, exist_ok=True)
    validate_bronze_schema(_make_synthetic_bronze_df()).to_parquet(bronze_pq, index=False)

    loaded_df, receipt = load_bronze_parquet(bronze_pq)
    assert len(loaded_df) == 4
    assert receipt is not None and receipt.competency == "2024-01"

    duck_sum = summarize_bronze_parquet(bronze_pq)
    assert duck_sum["total_raw_rows"] == 4
    assert duck_sum["estimated_pediatric_0_17_rows"] == 3
    assert duck_sum["montes_claros_rows"] == 2
    sql_rows = query_parquet(bronze_pq, "SELECT COUNT(*) AS n FROM {tbl} WHERE TRIM(DIAG_PRINC) = 'T632'")
    assert sql_rows == [{"n": 2}]  # Includes adult in Bronze before pediatric barrier

    studies_base = tmp_path / "studies"
    logs_dir = tmp_path / "logs"

    # 1. Preview only
    prev = prepare_menu_especial_preview(bronze_pq, get_study_spec("study_b_scorpionism"), output_base_dir=studies_base)
    assert prev["gate_state"] == "AWAITING_PROTOCOL_REVIEW"
    assert prev["pediatric_envelope_preview"]["pediatric_0_17_rows"] == 3
    assert not (studies_base / "study_b_scorpionism").exists()

    # 2. Abort cleanly at Menu Especial
    aborted = execute_menu_especial_gate(
        bronze_pq,
        spec=get_study_spec("study_b_scorpionism"),
        action="ABORT_AFTER_REVIEW",
        reviewer_note="Paused before study B filter to double-check dengue bias",
        logs_dir=logs_dir,
        output_base_dir=studies_base,
    )
    assert aborted.proceeded is False
    assert not (studies_base / "study_b_scorpionism").exists()

    # 3. Proceed across all 3 isolated paths -> ZERO adults & isolated namespaces
    for sid in ("study_a_pediatric_mh", "study_b_scorpionism", "study_c_covid19"):
        dec = execute_menu_especial_gate(
            bronze_pq,
            spec=get_study_spec(sid),
            action="REVIEW_AND_PROCEED",
            reviewer_note=f"Approved pediatric 0–17 {sid}",
            runner=get_study_runner(sid),
            logs_dir=logs_dir,
            output_base_dir=studies_base,
        )
        assert dec.proceeded is True
        assert dec.summary["pediatric_envelope"]["adults_included_count"] == 0

    study_a = json.loads((studies_base / "study_a_pediatric_mh" / "study_a_summary.json").read_text(encoding="utf-8"))
    study_b = json.loads((studies_base / "study_b_scorpionism" / "study_b_scorpionism_summary.json").read_text(encoding="utf-8"))
    study_c = json.loads((studies_base / "study_c_covid19" / "study_c_covid19_summary.json").read_text(encoding="utf-8"))

    assert study_a["accepted_pediatric_aihs"] == 1  # Adult excluded; non-MOC excluded
    assert study_a["principal_chapter_v_aihs"] == 1
    assert study_a["any_chapter_v_union_aihs"] == 1
    html = Path("index.html").read_text(encoding="utf-8")
    assert 'id="harnessMenuEspecialCard"' in html
    search_js = Path("assets/js/search-index.js").read_text(encoding="utf-8")
    assert "menu especial" in search_js.lower() and "escorpionismo" in search_js.lower()
    assert study_b["t632_primary_pediatric_aihs"] == 1  # Adult T632 excluded!
    assert study_b["x22_secondary_pediatric_aihs"] == 1
    assert study_c["b342_primary_pediatric_aihs"] == 1
    assert study_c["u071_u072_primary_or_secondary_aihs"] == 0  # Adult U071 rejected by 0–17 envelope!

    history = read_gate_history(logs_dir)
    assert len(history) == 4
    assert history[0]["action"] == "ABORT_AFTER_REVIEW"


def test_shared_repository_series_reuses_raw_dbcs_without_duplication(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure Layer A reuses the same multi-year raw DBC repository folder for Studies A, B & C."""
    raw_dir = tmp_path / "raw_sihsus"
    raw_dir.mkdir(parents=True, exist_ok=True)
    for fname in ("RDMG1501.dbc", "RDMG2401.dbc", "RDMG2512.dbc", "README.txt"):
        (raw_dir / fname).write_bytes(b"DBC_HEADER")

    discovered = discover_raw_dbc_series(raw_dir=raw_dir, uf="MG", start_year=2015, end_year=2025)
    assert [p.name for p in discovered] == ["RDMG1501.dbc", "RDMG2401.dbc", "RDMG2512.dbc"]

    from acquisition.services.integrity_checker import IntegrityResult

    sample_df = _make_synthetic_bronze_df().drop(
        columns=["_bronze_source_file", "_bronze_sha256", "_bronze_competency", "_bronze_uf", "_bronze_ingested_at"]
    )
    monkeypatch.setattr(
        "core.bronze.validate_dbc_file",
        lambda p, verify_decompress=False: IntegrityResult(True, str(p), 10, "b" * 64, None),
    )
    monkeypatch.setattr("core.bronze.read_dbc_neutral", lambda p: sample_df.copy())

    bronze_dir = tmp_path / "bronze_out"
    receipt = ingest_repository_series_to_bronze(
        raw_dir=raw_dir, uf="MG", start_year=2015, end_year=2025, bronze_dir=bronze_dir
    )
    assert receipt.series_summary is not None
    assert receipt.series_summary["files_scanned"] == 3
    assert receipt.series_summary["zero_extra_downloads"] is True
    assert receipt.series_summary["pediatric_0_17_retained"] == 9  # 3 pediatric rows * 3 files
    assert receipt.series_summary["rejected_adults_or_invalid_age"] == 3  # 1 adult row * 3 files

    studies_dir = tmp_path / "studies_series"
    logs_dir = tmp_path / "logs_series"
    for sid in ("study_a_pediatric_mh", "study_b_scorpionism", "study_c_covid19"):
        dec = execute_menu_especial_gate(
            receipt.bronze_parquet_path,
            spec=get_study_spec(sid),
            action="REVIEW_AND_PROCEED",
            reviewer_note="Multi-year shared repo reuse test",
            runner=get_study_runner(sid),
            logs_dir=logs_dir,
            output_base_dir=studies_dir,
        )
        assert dec.proceeded is True
        assert dec.summary["pediatric_envelope"]["adults_included_count"] == 0


def test_barreira1_age_boundaries_and_rejection_partition() -> None:
    """Verify exact 0-17 boundary mapping and partition into 18+ adults, invalid age, and unknown age."""
    base = {
        "MUNIC_RES": "310620", "MUNIC_MOV": "310620", "SEXO": "1",
        "DT_INTER": "20240110", "DT_SAIDA": "20240112", "DIAG_PRINC": "T632",
        "IDENT": "1", "DIAS_PERM": "2", "VAL_TOT": "100.00",
        "_bronze_source_file": "SYNTH.dbc", "_bronze_sha256": "c" * 64,
        "_bronze_competency": "2024-01", "_bronze_uf": "MG",
        "_bronze_ingested_at": "2026-12-22T00:00:00+00:00",
    }
    cases = [
        ("9901", "2", "15", "< 1 year"),       # 15 days -> 0y
        ("9902", "3", "11", "< 1 year"),       # 11 months -> 0y
        ("9903", "4", "0", "< 1 year"),        # 0y
        ("9904", "4", "1", "1 to 4 years"),    # 1y
        ("9905", "4", "4", "1 to 4 years"),    # 4y
        ("9906", "4", "5", "5 to 9 years"),    # 5y
        ("9907", "4", "9", "5 to 9 years"),    # 9y
        ("9908", "4", "10", "10 to 14 years"), # 10y
        ("9909", "4", "14", "10 to 14 years"), # 14y
        ("9910", "4", "15", "15 to 17 years"), # 15y
        ("9911", "4", "17", "15 to 17 years"), # 17y
        ("9912", "4", "18", None),             # 18y -> adult 18+
        ("9913", "5", "2", None),              # 102y -> adult 18+
        ("9914", "4", "-3", None),             # negative -> invalid age
        ("9915", "8", "10", None),             # bad COD_IDADE -> invalid age
        ("9916", "9", "99", None),             # unknown COD_IDADE='9' -> unknown age
        ("9917", "4", "", None),               # blank IDADE -> unknown age
    ]
    rows = [{**base, "N_AIH": nid, "COD_IDADE": cod, "IDADE": age} for nid, cod, age, _ in cases]
    df = validate_bronze_schema(pd.DataFrame(rows))
    ped_df, rej_df, stats = enforce_pediatric_envelope(df)

    expected_ped = {nid: stratum for nid, _, _, stratum in cases if stratum is not None}
    assert len(ped_df) == len(expected_ped) == 11
    for nid, stratum in expected_ped.items():
        actual = ped_df.loc[ped_df["N_AIH"] == nid, "FAIXA_ETARIA"].iloc[0]
        assert actual == stratum

    assert len(rej_df) == 6
    assert stats["rejected_adults_18_plus"] == 2
    assert stats["rejected_invalid_age"] == 2
    assert stats["rejected_unknown_age"] == 2
    assert (
        stats["rejected_adults_18_plus"] + stats["rejected_invalid_age"] + stats["rejected_unknown_age"]
        == stats["rejected_adults_or_invalid_age"]
        == 6
    )


