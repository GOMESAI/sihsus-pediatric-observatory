"""Tests for Etapa 3: scientific/public question engine for Studies B & C."""

from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from studies.etapa3_questions_bc import run_etapa3_questions_bc


def test_etapa3_questions_bc_synthetic_end_to_end(tmp_path: Path) -> None:
    rows = []
    # Study B T63.2: 6 in 1-4y (1 with death, 1 with ICU -> must suppress <5 safely), 5 in 5-9y
    for i in range(6):
        rows.append({
            "N_AIH": f"500{i}", "MUNIC_RES": "314330", "MUNIC_MOV": "314330",
            "IDADE_ANOS": 3.0, "FAIXA_ETARIA": "1 to 4 years", "SEXO": "1",
            "DT_INTER": "20240105", "DIAG_PRINC": "T632", "DIAGSEC1": "X22" if i < 4 else "",
            **{f"DIAGSEC{k}": "" for k in range(2, 10)},
            "DIAS_PERM": "2", "MORTE": "1" if i == 0 else "0",
            "MARCA_UTI": "1" if i == 1 else "0", "UTI_MES_TO": "2" if i == 1 else "0",
            "_bronze_competency": "2024-01",
        })
    for i in range(5):
        rows.append({
            "N_AIH": f"510{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "310620",
            "IDADE_ANOS": 7.0, "FAIXA_ETARIA": "5 to 9 years", "SEXO": "3",
            "DT_INTER": "20240605", "DIAG_PRINC": "T632", "DIAGSEC1": "",
            **{f"DIAGSEC{k}": "" for k in range(2, 10)},
            "DIAS_PERM": "2", "MORTE": "0", "MARCA_UTI": "0", "UTI_MES_TO": "0",
            "_bronze_competency": "2024-06",
        })
    # Study C B34.2 (2021): 5 in <1y
    for i in range(5):
        rows.append({
            "N_AIH": f"600{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "310620",
            "IDADE_ANOS": 0.0, "FAIXA_ETARIA": "< 1 year", "SEXO": "1",
            "DT_INTER": "20210405", "DIAG_PRINC": "B342", "DIAGSEC1": "",
            **{f"DIAGSEC{k}": "" for k in range(2, 10)},
            "DIAS_PERM": "4", "MORTE": "0", "MARCA_UTI": "0", "UTI_MES_TO": "0",
            "_bronze_competency": "2021-04",
        })

    pq_path = tmp_path / "synth_etapa3.parquet"
    pq.write_table(pa.Table.from_pandas(pd.DataFrame(rows), preserve_index=False), pq_path)

    res = run_etapa3_questions_bc(bronze_parquet=pq_path, out_path=tmp_path / "etapa3.json")
    assert res["anti_oracle_small_int_scan"]["passed"] is True
    assert res["study_b_empirical"]["x22_by_year_attack"]["passed"] is True
    for k, atk in res["study_b_empirical"]["outcomes_by_age"]["attacks"].items():
        assert atk["passed"] is True, f"B.{k} leaked: {atk['leaks_found']}"
    for k, atk in res["study_c_empirical"]["outcomes_by_age_2020_2025"]["attacks"].items():
        assert atk["passed"] is True, f"C.{k} leaked: {atk['leaks_found']}"


def test_etapa3_catalog_marks_unanswerable_questions_honestly(tmp_path: Path) -> None:
    df = pd.DataFrame([{
        "N_AIH": "7001", "MUNIC_RES": "314330", "MUNIC_MOV": "314330",
        "IDADE_ANOS": 3.0, "FAIXA_ETARIA": "1 to 4 years", "SEXO": "1",
        "DT_INTER": "20240105", "DIAG_PRINC": "T632", "DIAGSEC1": "",
        **{f"DIAGSEC{k}": "" for k in range(2, 10)},
        "DIAS_PERM": "2", "MORTE": "0", "MARCA_UTI": "0", "UTI_MES_TO": "0",
        "_bronze_competency": "2024-01",
    }])
    pq_path = tmp_path / "synth_etapa3_min.parquet"
    pq.write_table(pa.Table.from_pandas(df, preserve_index=False), pq_path)
    res = run_etapa3_questions_bc(bronze_parquet=pq_path, out_path=tmp_path / "etapa3_min.json")
    assert res["anti_oracle_small_int_scan"]["passed"] is True
    unanswerable = [q["id"] for q in res["questions_catalog"] if q["sihsus_answerable"] == "not_answerable"]
    assert "B-Q6" in unanswerable and "C-Q4" in unanswerable
