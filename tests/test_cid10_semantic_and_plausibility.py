"""Automated tests for Axis I: Semantic ICD-10 (F00–F99), 4-band plausibility, F01 & Unit of Analysis."""

import pandas as pd

from src.cid10_semantic import (
    CHAPTER_V_BLOCKS,
    analyze_diagnostic_cooccurrence,
    analyze_f01_and_organic_anomalies,
    analyze_unit_of_analysis,
    classify_chapter_v_official_block,
    classify_semantic_plausibility,
    compute_cid10_semantic_analysis,
)


def _semantic_sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "N_AIH": "9999000000001",
                "MUNIC_RES": "314330",
                "COD_IDADE": "4",
                "IDADE": 16,
                "IDADE_ANOS": 16.0,
                "SEXO": "3",
                "DIAG_PRINC": "F012",
                "DIAGSEC1": "",
                "CNES": "2140001",
                "PROC_REA": "0303170131",
                "ESPEC": "87",
                "VAL_TOT": 0.0,
                "DIAS_PERM": 5,
                "IDENT": "1",
                "SEQ_AIH5": "000",
                "COMPETENCIA": "2024-02",
            },
            {
                "N_AIH": "9999000000002",
                "MUNIC_RES": "314330",
                "COD_IDADE": "3",
                "IDADE": 4,
                "IDADE_ANOS": 0.0,
                "SEXO": "1",
                "DIAG_PRINC": "F328",
                "DIAGSEC1": "",
                "CNES": "2140002",
                "PROC_REA": "0303170131",
                "ESPEC": "87",
                "VAL_TOT": 100.0,
                "DIAS_PERM": 2,
                "IDENT": "1",
                "SEQ_AIH5": "000",
                "COMPETENCIA": "2024-03",
            },
            {
                "N_AIH": "9999000000003",
                "MUNIC_RES": "314330",
                "COD_IDADE": "4",
                "IDADE": 15,
                "SEXO": "3",
                "DIAG_PRINC": "F603",
                "DIAGSEC1": "W010",
                "CNES": "2140001",
                "PROC_REA": "0303170140",
                "ESPEC": "87",
                "VAL_TOT": 0.0,
                "DIAS_PERM": 4,
                "IDENT": "1",
                "SEQ_AIH5": "000",
                "COMPETENCIA": "2024-04",
            },
            {
                "N_AIH": "9999000000004",
                "MUNIC_RES": "314330",
                "COD_IDADE": "4",
                "IDADE": 8,
                "SEXO": "1",
                "DIAG_PRINC": "F900",
                "DIAGSEC1": "",
                "CNES": "2140003",
                "PROC_REA": "0303170093",
                "ESPEC": "87",
                "VAL_TOT": 250.0,
                "DIAS_PERM": 1,
                "IDENT": "1",
                "SEQ_AIH5": "000",
                "COMPETENCIA": "2024-05",
            },
            {
                "N_AIH": "9999000000005",
                "MUNIC_RES": "314330",
                "COD_IDADE": "4",
                "IDADE": 16,
                "SEXO": "3",
                "DIAG_PRINC": "T432",
                "DIAGSEC1": "X610",
                "CNES": "2140001",
                "PROC_REA": "0303010037",
                "ESPEC": "03",
                "VAL_TOT": 320.0,
                "DIAS_PERM": 3,
                "IDENT": "1",
                "SEQ_AIH5": "000",
                "COMPETENCIA": "2024-06",
            },
        ]
    )


def test_all_11_official_chapter_v_blocks_mapped() -> None:
    assert len(CHAPTER_V_BLOCKS) == 11
    expected = {
        "F012": "F00-F09",
        "F19": "F10-F19",
        "F200": "F20-F29",
        "F329": "F30-F39",
        "F411": "F40-F48",
        "F500": "F50-F59",
        "F603": "F60-F69",
        "F71": "F70-F79",
        "F840": "F80-F89",
        "F900": "F90-F98",
        "F99": "F99",
    }
    for code, blk in expected.items():
        assert classify_chapter_v_official_block(code) == blk


def test_four_band_semantic_plausibility_classification() -> None:
    assert classify_semantic_plausibility("F012", "15-17") == ("INCONSISTENCIA_PROVAVEL", "SEM_DEM_001")
    assert classify_semantic_plausibility("F328", "0-4") == ("INCONSISTENCIA_PROVAVEL", "SEM_UNDER5_002")
    assert classify_semantic_plausibility("F603", "5-9") == ("INCONSISTENCIA_PROVAVEL", "SEM_PERS_CHILD_003")
    assert classify_semantic_plausibility("F603", "15-17") == ("ATIPICO", "SEM_PERS_ADOL_004")
    assert classify_semantic_plausibility("F900", "5-9") == ("COMPATIVEL", "SEM_COMPAT_000")


def test_f01_audit_cooccurrence_and_unit_of_analysis() -> None:
    df = _semantic_sample_df()
    f01 = analyze_f01_and_organic_anomalies(df)
    assert f01["f01_total_series"] == 1
    assert f01["f01_2024_count"] == 1
    assert f01["f01_single_cnes_concentration"] is True
    assert f01["f01_classification"] == "INCONSISTENCIA_PROVAVEL"

    cooc = analyze_diagnostic_cooccurrence(df)
    assert cooc["cap_v_with_any_secondary"] == 1
    assert cooc["non_cap_v_with_x60_x84"] == 1

    unit = analyze_unit_of_analysis(df)
    assert unit["total_aih_records"] == 5
    assert unit["initial_aih_ident_1"] == 5
    assert unit["continuation_aih_ident_5"] == 0
    assert unit["unique_patients_identifiable"] is False
    assert unit["individual_readmission_rate_computable"] is False

    sem = compute_cid10_semantic_analysis(df)
    assert sem["chapter_v_total"] == 4
    assert sem["invalid_f_codes"] == {}
    assert sem["plausibility_levels_summary"]["INCONSISTENCIA_PROVAVEL"] == 2
    assert sem["plausibility_levels_summary"]["ATIPICO"] == 1
    assert sem["plausibility_levels_summary"]["COMPATIVEL"] == 1
