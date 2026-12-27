"""Tests for Thoth Wave Engine (Month/Quarter/Year/2015-2025, RACA_COR, VAL_TOT, 3-tier questions)."""

import json
from pathlib import Path
import re

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from studies.thoth_wave_engine import _scan_small_ints, run_thoth_wave_engine


def test_thoth_wave_engine_synthetic_and_anti_oracle(tmp_path: Path) -> None:
    rows = []
    # Study A: 2 rows in 2024-01 (<5 triggers quarter/year aggregation)
    for i in range(2):
        rows.append({
            "N_AIH": f"100{i}", "MUNIC_RES": "314330", "MUNIC_MOV": "314330",
            "FAIXA_ETARIA": "15 to 17 years", "SEXO": "3", "RACA_COR": "04",
            "DT_INTER": "20240110", "DIAG_PRINC": "F329", **{f"DIAGSEC{k}": "" for k in range(1, 10)},
            "DIAS_PERM": "5", "VAL_TOT": "450.00", "MORTE": "0", "MARCA_UTI": "0", "UTI_MES_TO": "0",
            "_bronze_competency": "2024-01",
        })
    # Study B: 6 rows in 2024-01 (safe month)
    for i in range(6):
        rows.append({
            "N_AIH": f"200{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "310620",
            "FAIXA_ETARIA": "1 to 4 years", "SEXO": "1", "RACA_COR": "01",
            "DT_INTER": "20240115", "DIAG_PRINC": "T632", "DIAGSEC1": "X22",
            **{f"DIAGSEC{k}": "" for k in range(2, 10)},
            "DIAS_PERM": "2", "VAL_TOT": "210.00", "MORTE": "0", "MARCA_UTI": "0", "UTI_MES_TO": "0",
            "_bronze_competency": "2024-01",
        })
    # Study C: 5 rows in 2021-05
    for i in range(5):
        rows.append({
            "N_AIH": f"300{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "310620",
            "FAIXA_ETARIA": "< 1 year", "SEXO": "1", "RACA_COR": "04",
            "DT_INTER": "20210505", "DIAG_PRINC": "B342", **{f"DIAGSEC{k}": "" for k in range(1, 10)},
            "DIAS_PERM": "4", "VAL_TOT": "1200.00", "MORTE": "0", "MARCA_UTI": "1", "UTI_MES_TO": "2",
            "_bronze_competency": "2021-05",
        })

    pq_path = tmp_path / "synth_wave.parquet"
    pq.write_table(pa.Table.from_pandas(pd.DataFrame(rows), preserve_index=False), pq_path)

    res = run_thoth_wave_engine(bronze_parquet=pq_path, out_path=tmp_path / "waves.json")
    assert res["anti_oracle_scan"]["passed"] is True
    assert _scan_small_ints(res) == []
    assert res["niches"]["study_a_pediatric_mh"]["aggregated_for_privacy"] is True
    assert res["niches"]["study_b_scorpionism"]["year_x_age_attack"]["passed"] is True
    assert res["niches"]["study_c_covid19"]["by_year"]["2018"]["structural_zero_pre_pandemic"] is True
    tiers = {q["tier"] for q in res["questions"]["study_b_scorpionism"]}
    assert tiers == {"answerable", "partially_answerable", "not_answerable"}


def test_thoth_wave_js_bundle_has_zero_small_ints() -> None:
    js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    payload = json.loads(m.group(1))
    assert _scan_small_ints(payload) == []
    assert payload["niches"]["study_b_scorpionism"]["full_period"]["total"]["count"] == 5515
    assert payload["niches"]["study_c_covid19"]["full_period"]["total"]["count"] == 3992
    # P0-1 + Decision 3 regression: official DATASUS RACACOR.CNV (03=Parda, 04=Amarela) in disjoint safe blocks (>=5, zero suppression)
    assert payload["niches"]["study_a_pediatric_mh"]["full_period"]["raca_cor"]["Brown (Parda)"]["count"] == 563
    assert payload["niches"]["study_a_pediatric_mh"]["full_period"]["raca_cor"]["Other declared (Black/Yellow/Indigenous)"]["count"] >= 5
    assert len(payload["niches"]["study_a_pediatric_mh"]["raca_cor_blocks"]) == 1
    assert len(payload["niches"]["study_b_scorpionism"]["raca_cor_blocks"]) == 2
    assert len(payload["niches"]["study_c_covid19"]["raca_cor_blocks"]) == 2
    assert payload["niches"]["study_b_scorpionism"]["full_period"]["raca_cor"]["Brown (Parda)"]["count"] == 3470
    assert payload["niches"]["study_b_scorpionism"]["full_period"]["raca_cor"]["Yellow"]["count"] == 73
    assert payload["niches"]["study_c_covid19"]["full_period"]["raca_cor"]["Brown (Parda)"]["count"] == 1949
    assert payload["niches"]["study_c_covid19"]["full_period"]["raca_cor"]["Yellow"]["count"] == 41
