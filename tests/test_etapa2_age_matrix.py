"""Tests for Etapa 2: 2D age-strata matrices, derivation attack solver, and P1 privacy fixes."""

from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from studies.etapa2_age_matrix import (
    run_derivation_attack,
    run_etapa2_age_matrices,
    run_niche_cross_matrix_attack,
    suppress_2d_matrix,
)
from studies.series_2015_2025 import _dedup_by_naih, _los_stats, suppress_count_map


def test_suppress_2d_matrix_blocks_row_col_and_bound_pinning() -> None:
    # Construct a 2D matrix where row '2024' has 2 small cells summing to 2 (1+1 -> pinned!)
    # and col '< 1 year' has 1 small cell (must trigger col complementary suppression).
    raw = {
        "2023": {"< 1 year": 10, "1 to 4 years": 20, "5 to 9 years": 30},
        "2024": {"< 1 year": 1, "1 to 4 years": 1, "5 to 9 years": 15},
        "2025": {"< 1 year": 12, "1 to 4 years": 8, "5 to 9 years": 25},
    }
    mat = suppress_2d_matrix(raw, ["2023", "2024", "2025"], ["< 1 year", "1 to 4 years", "5 to 9 years"])
    atk = run_derivation_attack(mat)
    assert atk["passed"] is True, f"Derivation attack leaked: {atk['leaks_found']}"


def test_derivation_attack_detects_synthetic_pinning_leak() -> None:
    bad_mat = {
        "row_keys": ["2024"],
        "col_keys": ["< 1 year", "1 to 4 years", "5 to 9 years"],
        "cells": {
            "2024": {
                "< 1 year": {"count": None, "display": "<5", "suppressed": True, "status": "suppressed_lt5"},
                "1 to 4 years": {"count": None, "display": "<5", "suppressed": True, "status": "suppressed_lt5"},
                "5 to 9 years": {"count": 10, "display": "10", "suppressed": False, "status": "available"},
            }
        },
        "row_totals": {
            # Total 12 - 10 = 2 across 2 suppressed cells => both pinned to 1!
            "2024": {"count": 12, "display": "12", "suppressed": False, "status": "available"}
        },
        "col_totals": {
            "< 1 year": {"count": None, "display": "<5", "suppressed": True, "status": "suppressed_lt5"},
            "1 to 4 years": {"count": None, "display": "<5", "suppressed": True, "status": "suppressed_lt5"},
            "5 to 9 years": {"count": 10, "display": "10", "suppressed": False, "status": "available"},
        },
        "grand_total": {"count": 12, "display": "12", "suppressed": False, "status": "available"},
    }
    atk = run_derivation_attack(bad_mat)
    assert atk["passed"] is False
    assert any("row_bound_pinned" in x for x in atk["leaks_found"])


def test_series_p1_fixes_los_n_and_interval_bound() -> None:
    small_df = pd.DataFrame({"DIAS_PERM": ["2", "3"]})
    los = _los_stats(small_df)
    assert los["n"] is None and los["n_display"] == "<5"
    assert los["median"] is None

    # 2 small cells summing to 2 (1+1) with a >=5 companion must trigger complementary suppression
    sup = suppress_count_map({"a": 1, "b": 1, "c": 10})
    assert sup["c"]["suppressed"] is True and sup["c"]["display"] == "supr."


def test_run_etapa2_age_matrices_synthetic_end_to_end(tmp_path: Path) -> None:
    rows = []
    # Study A (314330, F329) - 2 rows in <1y (must suppress safely) and 6 in 15-17y
    for i in range(2):
        rows.append({
            "N_AIH": f"100{i}", "MUNIC_RES": "314330", "MUNIC_MOV": "314330",
            "COD_IDADE": "2", "IDADE": "10", "IDADE_ANOS": 0.0, "FAIXA_ETARIA": "< 1 year",
            "SEXO": "3", "DT_INTER": "20240105", "DIAG_PRINC": "F329",
            **{f"DIAGSEC{k}": "" for k in range(1, 10)}, "_bronze_competency": "2024-01",
        })
    for i in range(6):
        rows.append({
            "N_AIH": f"110{i}", "MUNIC_RES": "314330", "MUNIC_MOV": "314330",
            "COD_IDADE": "4", "IDADE": "16", "IDADE_ANOS": 16.0, "FAIXA_ETARIA": "15 to 17 years",
            "SEXO": "3", "DT_INTER": "20240205", "DIAG_PRINC": "F329",
            **{f"DIAGSEC{k}": "" for k in range(1, 10)}, "_bronze_competency": "2024-02",
        })
    # Study B (T632) - 5 rows in 1-4y
    for i in range(5):
        rows.append({
            "N_AIH": f"200{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "310620",
            "COD_IDADE": "4", "IDADE": "3", "IDADE_ANOS": 3.0, "FAIXA_ETARIA": "1 to 4 years",
            "SEXO": "1", "DT_INTER": "20240305", "DIAG_PRINC": "T632",
            **{f"DIAGSEC{k}": "" for k in range(1, 10)}, "_bronze_competency": "2024-03",
        })
    # Study C (B342) - 5 rows in 2021
    for i in range(5):
        rows.append({
            "N_AIH": f"300{i}", "MUNIC_RES": "310620", "MUNIC_MOV": "310620",
            "COD_IDADE": "4", "IDADE": "8", "IDADE_ANOS": 8.0, "FAIXA_ETARIA": "5 to 9 years",
            "SEXO": "1", "DT_INTER": "20210405", "DIAG_PRINC": "B342",
            **{f"DIAGSEC{k}": "" for k in range(1, 10)}, "_bronze_competency": "2021-04",
        })

    pq_path = tmp_path / "synth_etapa2.parquet"
    pq.write_table(pa.Table.from_pandas(pd.DataFrame(rows), preserve_index=False), pq_path)

    res = run_etapa2_age_matrices(bronze_parquet=pq_path, out_path=tmp_path / "etapa2.json")
    assert res["bronze_boundary_audit"]["out_of_bounds_rows"] == 0
    for niche in ("study_a_montes_claros_f00_f99", "study_b_mg_t632", "study_c_mg_covid19"):
        for mat_name, atk in res[niche]["derivation_attacks"].items():
            assert atk["passed"] is True, f"{niche}.{mat_name} failed: {atk['leaks_found']}"
        assert res[niche]["cross_matrix_attack"]["passed"] is True
    assert res["study_c_mg_covid19"]["year_x_age"]["cells"]["2018"]["< 1 year"]["status"] == "structural_zero_pre_pandemic"


def test_p0_mixed_bound_and_cross_matrix_and_dedup_protection() -> None:
    # P0-A: 2 cells <5 (=1,1) + 1 companion (=5) -> min_sum=7 == residual=7 -> MUST break pinning!
    raw = {
        "2023": {"< 1 year": 10, "1 to 4 years": 20, "5 to 9 years": 30, "10 to 14 years": 40},
        "2024": {"< 1 year": 1, "1 to 4 years": 1, "5 to 9 years": 5, "10 to 14 years": 10},
        "2025": {"< 1 year": 12, "1 to 4 years": 8, "5 to 9 years": 25, "10 to 14 years": 35},
    }
    mat = suppress_2d_matrix(raw, ["2023", "2024", "2025"], ["< 1 year", "1 to 4 years", "5 to 9 years", "10 to 14 years"])
    atk = run_derivation_attack(mat)
    assert atk["passed"] is True, f"Mixed bound leak: {atk['leaks_found']}"

    # P0-B: cross-matrix attack catches unsynchronized col_totals AND interior-to-marginal reconstruction via cells
    fake_niche = {
        "year_x_age": {
            "row_keys": ["2024"],
            "col_totals": {"< 1 year": {"suppressed": True}},
            "cells": {"2024": {"< 1 year": {"suppressed": True}}},
        },
        "sex_x_age": {
            "row_keys": ["male"],
            "col_totals": {"< 1 year": {"suppressed": False}},
            "cells": {"male": {"< 1 year": {"suppressed": False}}},
        },
        "flow_x_age": {
            "row_keys": ["same_municipality"],
            "col_totals": {"< 1 year": {"suppressed": True}},
            "cells": {"same_municipality": {"< 1 year": {"suppressed": False}}},
        },
        "lt1_sub_strata": {
            "row_keys": ["neonatal_0_27d"],
            "col_totals": {"< 1 year": {"suppressed": True}},
            "cells": {"neonatal_0_27d": {"< 1 year": {"suppressed": True}}},
            "grand_total": {"suppressed": True},
        },
    }
    cross = run_niche_cross_matrix_attack(fake_niche)
    assert cross["passed"] is False
    assert any("cross_matrix_interior_reconstruction:flow_x_age" in x for x in cross["leaks_found"])

    # P1-A: _dedup_by_naih suppresses raw_matching_rows when 1 <= dup <= 4
    dup_df = pd.DataFrame([
        {"N_AIH": "A1", "_bronze_competency": "2024-01", "DT_INTER": "20240101"},
        {"N_AIH": "A1", "_bronze_competency": "2024-01", "DT_INTER": "20240101"},
        {"N_AIH": "A2", "_bronze_competency": "2024-01", "DT_INTER": "20240102"},
        {"N_AIH": "A3", "_bronze_competency": "2024-01", "DT_INTER": "20240103"},
        {"N_AIH": "A4", "_bronze_competency": "2024-01", "DT_INTER": "20240104"},
        {"N_AIH": "A5", "_bronze_competency": "2024-01", "DT_INTER": "20240105"},
    ])
    _, rec = _dedup_by_naih(dup_df)
    assert rec["duplicate_aih_rows"] is None and rec["duplicate_aih_rows_display"] == "<5"
    assert rec["raw_matching_rows"] is None and rec["raw_matching_rows_display"] == "supr."

