"""Tests for 2015-2025 Study B & C aggregation and strict <5 complementary suppression."""

import json
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from studies.series_2015_2025 import run_2015_2025_studies, suppress_count_map


def test_suppress_count_map_blocks_small_cells_and_applies_complementary() -> None:
    res = suppress_count_map({"a": 2, "b": 10, "c": 25})
    assert res["a"]["count"] is None and res["a"]["display"] == "<5"
    assert res["b"]["count"] is None and res["b"]["display"] == "supr."
    assert res["c"]["count"] == 25 and res["c"]["display"] == "25"


def test_run_2015_2025_studies_synthetic_end_to_end(tmp_path: Path) -> None:
    rows = []
    # 6 Study B T63.2 + X22 rows in 1-4 years, plus 2 in < 1 year (must trigger <5 + complementary)
    for i in range(6):
        rows.append({
            "N_AIH": f"800000{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "310620",
            "COD_IDADE": "4", "IDADE": "3", "IDADE_ANOS": 3.0, "FAIXA_ETARIA": "1 to 4 years",
            "SEXO": "1", "DT_INTER": "20240101", "DT_SAIDA": "20240103",
            "DIAG_PRINC": "T632", "DIAGSEC1": "X22",
            **{f"DIAGSEC{k}": "" for k in range(2, 10)},
            "DIAS_PERM": "2", "MORTE": "0", "CID_MORTE": "", "MARCA_UTI": "0", "UTI_MES_TO": "0",
            "PROC_REA": "030101", "_bronze_competency": "2024-01",
        })
    for i in range(2):
        rows.append({
            "N_AIH": f"800010{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "314330",
            "COD_IDADE": "3", "IDADE": "6", "IDADE_ANOS": 0.0, "FAIXA_ETARIA": "< 1 year",
            "SEXO": "3", "DT_INTER": "20240201", "DT_SAIDA": "20240204",
            "DIAG_PRINC": "T632", "DIAGSEC1": "",
            **{f"DIAGSEC{k}": "" for k in range(2, 10)},
            "DIAS_PERM": "3", "MORTE": "0", "CID_MORTE": "", "MARCA_UTI": "1", "UTI_MES_TO": "2",
            "PROC_REA": "030101", "_bronze_competency": "2024-02",
        })
    # 5 Study C B34.2 rows in 2021
    for i in range(5):
        rows.append({
            "N_AIH": f"900000{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "310620",
            "COD_IDADE": "4", "IDADE": "7", "IDADE_ANOS": 7.0, "FAIXA_ETARIA": "5 to 9 years",
            "SEXO": "1", "DT_INTER": "20210501", "DT_SAIDA": "20210506",
            "DIAG_PRINC": "B342", "DIAGSEC1": "",
            **{f"DIAGSEC{k}": "" for k in range(2, 10)},
            "DIAS_PERM": "5", "MORTE": "0", "CID_MORTE": "", "MARCA_UTI": "0", "UTI_MES_TO": "0",
            "PROC_REA": "030301", "_bronze_competency": "2021-05",
        })

    parquet_path = tmp_path / "synth_bronze.parquet"
    pq.write_table(pa.Table.from_pandas(pd.DataFrame(rows), preserve_index=False), parquet_path)

    out = run_2015_2025_studies(
        bronze_parquet=parquet_path,
        ibge_json="config/ibge_censo_2022_pediatric.json",
        out_dir_base=tmp_path / "studies",
    )

    # Verify zero 1..4 integer leaks in serialized JSONs
    for p in [
        tmp_path / "studies" / "study_b_scorpionism" / "study_b_2015_2025_summary.json",
        tmp_path / "studies" / "study_c_covid19" / "study_c_2015_2025_summary.json",
    ]:
        data = json.loads(p.read_text(encoding="utf-8"))
        stack = [data]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if "count" in cur and isinstance(cur["count"], int):
                    assert not (1 <= cur["count"] <= 4)
                stack.extend(cur.values())
            elif isinstance(cur, list):
                stack.extend(cur)

    b_strata = out["study_b"]["primary_t632_summary"]["age_strata"]
    assert b_strata["< 1 year"]["display"] == "<5"
    assert b_strata["1 to 4 years"]["display"] == "supr."
    assert out["study_c"]["coding_by_year"]["2018"]["pre_pandemic_structural_zero"] is True
    assert out["study_c"]["coding_by_year"]["2021"]["codes"]["b342"]["display"] == "5"
