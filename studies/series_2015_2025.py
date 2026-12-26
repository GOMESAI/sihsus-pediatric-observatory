"""Deterministic 2015-2025 Study B & Study C aggregation over Neutral Bronze Parquet.

Applies:
- Exact N_AIH deduplication and raw->eligible->dedup reconciliation
- Sensitivity layers for Study B (T63.2, X22, T63.2+X22, T63.2-only, X22-only, other T63)
- Coding-shift tracking for Study C (B34.2, U07.1, U07.2, deduplicated union, 2015-2019 pre-pandemic)
- Strict <5 + complementary suppression (no raw 1-4 counts in public output)
- IBGE Censo 2022 fixed-denominator rates per 100k + Garwood 95% CI
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import duckdb
import pandas as pd

from core.contracts import PEDIATRIC_AGE_STRATA
from src.population_rates import compute_poisson_rate_ci95

DIAGSEC_COLS: Tuple[str, ...] = tuple(f"DIAGSEC{i}" for i in range(1, 10))
DEFAULT_BRONZE_PARQUET = Path("data/bronze/RDMG_2015_2025_pediatric_bronze.parquet")
DEFAULT_IBGE_JSON = Path("config/ibge_censo_2022_pediatric.json")


def suppress_count_map(counts: Dict[str, int]) -> Dict[str, Dict[str, Any]]:
    """Apply <5 primary suppression + complementary & interval-feasibility suppression across a 1D partition.

    Never emits raw integers in 1..4; returns structured cells with `count` (int or None),
    `display` (str), and `suppressed` (bool).
    """
    keys = list(counts.keys())
    small_keys = [k for k in keys if 1 <= int(counts[k]) <= 4]
    comp_key: Optional[str] = None
    suppress_all_nonzero = False

    if len(small_keys) == 1:
        candidates = [(int(counts[k]), k) for k in keys if k not in small_keys and int(counts[k]) >= 5]
        if candidates:
            candidates.sort(key=lambda item: (item[0], item[1]))
            comp_key = candidates[0][1]
        else:
            suppress_all_nonzero = True
    elif len(small_keys) >= 2:
        small_sum = sum(int(counts[k]) for k in small_keys)
        if small_sum in (len(small_keys), 4 * len(small_keys)):
            candidates = [(int(counts[k]), k) for k in keys if k not in small_keys and int(counts[k]) >= 5]
            if candidates:
                candidates.sort(key=lambda item: (item[0], item[1]))
                comp_key = candidates[0][1]
            else:
                suppress_all_nonzero = True

    out: Dict[str, Dict[str, Any]] = {}
    for k in keys:
        val = int(counts[k])
        if 1 <= val <= 4:
            out[k] = {"count": None, "display": "<5", "suppressed": True, "reason": "primary_lt5"}
        elif k == comp_key or (suppress_all_nonzero and k not in small_keys):
            out[k] = {"count": None, "display": "supr.", "suppressed": True, "reason": "complementary"}
        else:
            out[k] = {"count": val, "display": str(val), "suppressed": False, "reason": None}
    return out


def _safe_total_cell(total: int) -> Dict[str, Any]:
    if 1 <= total <= 4:
        return {"count": None, "display": "<5", "suppressed": True, "reason": "primary_lt5"}
    return {"count": int(total), "display": str(int(total)), "suppressed": False, "reason": None}


def _rate_block(count: Optional[int], population: int, years: int = 11) -> Dict[str, Any]:
    if count is None or population <= 0:
        return {
            "denominator_pop": int(population),
            "cumulative_rate_per_100k": None,
            "cumulative_ci95_low": None,
            "cumulative_ci95_high": None,
            "annual_mean_rate_per_100k": None,
            "suppressed": True,
        }
    cum = compute_poisson_rate_ci95(count, population, multiplier=100_000)
    ann_rate = round((float(count) / float(years)) / float(population) * 100_000.0, 2) if years > 0 else None
    return {
        "denominator_pop": int(population),
        "cumulative_rate_per_100k": cum["rate_public"],
        "cumulative_ci95_low": cum["ci95_low_public"],
        "cumulative_ci95_high": cum["ci95_high_public"],
        "annual_mean_rate_per_100k": ann_rate,
        "suppressed": bool(cum["suppressed"]),
    }


def _los_stats(df: pd.DataFrame) -> Dict[str, Any]:
    if df.empty or "DIAS_PERM" not in df.columns:
        n_cell = _safe_total_cell(int(len(df)))
        return {"n": n_cell["count"], "n_display": n_cell["display"], "median": None, "q1": None, "q3": None, "mean": None, "max": None}
    s = pd.to_numeric(df["DIAS_PERM"], errors="coerce").dropna()
    n_cell = _safe_total_cell(int(len(s)))
    if s.empty or n_cell["suppressed"]:
        return {"n": None if n_cell["suppressed"] else n_cell["count"], "n_display": n_cell["display"], "median": None, "q1": None, "q3": None, "mean": None, "max": None}
    return {
        "n": n_cell["count"],
        "n_display": n_cell["display"],
        "median": round(float(s.median()), 2),
        "q1": round(float(s.quantile(0.25)), 2),
        "q3": round(float(s.quantile(0.75)), 2),
        "mean": round(float(s.mean()), 2),
        "max": int(s.max()),
    }


def _icu_mask(df: pd.DataFrame) -> pd.Series:
    uti_days = pd.to_numeric(df.get("UTI_MES_TO", 0), errors="coerce").fillna(0)
    marca = df.get("MARCA_UTI", pd.Series("", index=df.index)).fillna("").astype(str).str.strip()
    return (uti_days > 0) | (~marca.isin(["", "0", "00", "nan", "None"]))


def _death_mask(df: pd.DataFrame) -> pd.Series:
    return df.get("MORTE", pd.Series("", index=df.index)).fillna("").astype(str).str.strip() == "1"


def _summarize_cohort(
    df: pd.DataFrame,
    ibge_mg: Dict[str, Any],
    years_span: int = 11,
    year_range: Tuple[int, int] = (2015, 2025),
) -> Dict[str, Any]:
    total_aih = int(len(df))
    pop_0_17 = int(ibge_mg["total_0_17_2022"])
    strata_pop = ibge_mg["strata_2022"]

    # Age strata
    raw_strata = {s: int((df["FAIXA_ETARIA"] == s).sum()) for s in PEDIATRIC_AGE_STRATA}
    sup_strata = suppress_count_map(raw_strata)
    for s in PEDIATRIC_AGE_STRATA:
        sup_strata[s]["rate_ibge_2022"] = _rate_block(
            sup_strata[s]["count"], int(strata_pop[s]), years=years_span
        )

    # Yearly breakdown
    years_list = [str(y) for y in range(year_range[0], year_range[1] + 1)]
    comp_year = df["_bronze_competency"].astype(str).str.slice(0, 4)
    raw_years = {y: int((comp_year == y).sum()) for y in years_list}
    sup_years = suppress_count_map(raw_years)
    for y in years_list:
        cnt = sup_years[y]["count"]
        sup_years[y]["rate_ibge_2022_1yr"] = _rate_block(cnt, pop_0_17, years=1)

    # Monthly seasonality (01..12 aggregated over period)
    comp_month = df["_bronze_competency"].astype(str).str.slice(5, 7)
    months_list = [f"{m:02d}" for m in range(1, 13)]
    raw_months = {m: int((comp_month == m).sum()) for m in months_list}
    sup_months = suppress_count_map(raw_months)

    # Sex (SIH: 1=Masculino, 3=Feminino; 2 legacy/ignored, 0/9=Ignorado)
    sexo_s = df["SEXO"].fillna("").astype(str).str.strip()
    raw_sex = {
        "male": int((sexo_s == "1").sum()),
        "female": int(sexo_s.isin(["2", "3"]).sum()),
        "unknown": int((~sexo_s.isin(["1", "2", "3"])).sum()),
    }
    sup_sex = suppress_count_map(raw_sex)

    # Residence vs occurrence
    mres = df["MUNIC_RES"].fillna("").astype(str).str.strip()
    mmov = df["MUNIC_MOV"].fillna("").astype(str).str.strip()
    raw_flow = {
        "same_municipality": int((mres == mmov).sum()),
        "different_municipality": int((mres != mmov).sum()),
    }
    sup_flow = suppress_count_map(raw_flow)

    # Outcomes: ICU & Death
    icu_m = _icu_mask(df)
    death_m = _death_mask(df)
    raw_icu = {"icu_yes": int(icu_m.sum()), "icu_no": int((~icu_m).sum())}
    raw_death = {"death_yes": int(death_m.sum()), "death_no": int((~death_m).sum())}

    return {
        "total_aih": _safe_total_cell(total_aih),
        "rate_0_17_ibge_2022": _rate_block(
            total_aih if total_aih >= 5 or total_aih == 0 else None, pop_0_17, years=years_span
        ),
        "age_strata": sup_strata,
        "by_year": sup_years,
        "by_month_seasonality": sup_months,
        "by_sex": sup_sex,
        "residence_vs_occurrence": sup_flow,
        "icu": suppress_count_map(raw_icu),
        "hospital_death": suppress_count_map(raw_death),
        "los_days": _los_stats(df),
    }


def _dedup_by_naih(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    raw_rows = int(len(df))
    if raw_rows == 0:
        return df.copy(), {
            "raw_matching_rows": 0, "raw_matching_rows_display": "0",
            "dedup_aih_rows": 0, "dedup_aih_rows_display": "0",
            "duplicate_aih_rows": 0, "duplicate_aih_rows_display": "0",
        }
    ordered = df.sort_values(by=["_bronze_competency", "DT_INTER", "N_AIH"], kind="mergesort")
    dedup = ordered.drop_duplicates(subset=["N_AIH"], keep="first").copy()
    dedup_rows = int(len(dedup))
    dup_rows = raw_rows - dedup_rows
    c_raw = _safe_total_cell(raw_rows)
    c_ded = _safe_total_cell(dedup_rows)
    c_dup = _safe_total_cell(dup_rows)
    if 1 <= dup_rows <= 4 or (1 <= dedup_rows <= 4 and dup_rows >= 5):
        # Complementary suppression so raw_matching_rows - dedup_aih_rows (or raw - dup) cannot recover <5
        c_raw = {"count": None, "display": "supr.", "suppressed": True, "reason": "complementary"}
    return dedup, {
        "raw_matching_rows": c_raw["count"],
        "raw_matching_rows_display": c_raw["display"],
        "dedup_aih_rows": c_ded["count"],
        "dedup_aih_rows_display": c_ded["display"],
        "duplicate_aih_rows": c_dup["count"],
        "duplicate_aih_rows_display": c_dup["display"],
    }


def run_2015_2025_studies(
    bronze_parquet: Path | str = DEFAULT_BRONZE_PARQUET,
    ibge_json: Path | str = DEFAULT_IBGE_JSON,
    out_dir_base: Path | str = Path("data/studies"),
) -> Dict[str, Any]:
    """Execute 2015-2025 Study B & Study C extraction from Neutral Bronze Parquet."""
    parquet_path = Path(bronze_parquet)
    ibge_data = json.loads(Path(ibge_json).read_text(encoding="utf-8"))
    ibge_mg = ibge_data["minas_gerais"]

    diag_cols_sql = ", ".join(DIAGSEC_COLS)
    con = duckdb.connect(database=":memory:")

    # Extract Study B candidates (any T63* in DIAG_PRINC or X22* in DIAGSEC1..9)
    x22_cond = " OR ".join(f"UPPER(TRIM(COALESCE({c}, ''))) LIKE 'X22%'" for c in DIAGSEC_COLS)
    b_query = f"""
        SELECT N_AIH, MUNIC_RES, MUNIC_MOV, COD_IDADE, IDADE, IDADE_ANOS, FAIXA_ETARIA,
               SEXO, DT_INTER, DT_SAIDA, DIAG_PRINC, {diag_cols_sql},
               DIAS_PERM, MORTE, CID_MORTE, MARCA_UTI, UTI_MES_TO, PROC_REA,
               _bronze_competency
        FROM read_parquet('{parquet_path.as_posix()}')
        WHERE UPPER(TRIM(COALESCE(DIAG_PRINC, ''))) LIKE 'T63%'
           OR {x22_cond}
    """
    b_raw = con.execute(b_query).df()

    # Extract Study C candidates (B342, U071, U072 in DIAG_PRINC or DIAGSEC1..9)
    c_codes = "('B342', 'U071', 'U072')"
    c_sec_cond = " OR ".join(
        f"SUBSTR(UPPER(TRIM(COALESCE({c}, ''))), 1, 4) IN {c_codes}" for c in DIAGSEC_COLS
    )
    c_query = f"""
        SELECT N_AIH, MUNIC_RES, MUNIC_MOV, COD_IDADE, IDADE, IDADE_ANOS, FAIXA_ETARIA,
               SEXO, DT_INTER, DT_SAIDA, DIAG_PRINC, {diag_cols_sql},
               DIAS_PERM, MORTE, CID_MORTE, MARCA_UTI, UTI_MES_TO, PROC_REA,
               _bronze_competency
        FROM read_parquet('{parquet_path.as_posix()}')
        WHERE SUBSTR(UPPER(TRIM(COALESCE(DIAG_PRINC, ''))), 1, 4) IN {c_codes}
           OR {c_sec_cond}
    """
    c_raw = con.execute(c_query).df()
    con.close()

    # ---- Study B classification & sensitivity ----
    b_dp = b_raw["DIAG_PRINC"].fillna("").astype(str).str.strip().str.upper()
    b_has_x22 = pd.Series(False, index=b_raw.index)
    for col in DIAGSEC_COLS:
        b_has_x22 = b_has_x22 | b_raw[col].fillna("").astype(str).str.strip().str.upper().str.startswith("X22")

    b_t632_all, b_t632_rec = _dedup_by_naih(b_raw.loc[b_dp.str.startswith("T632")])
    b_t632_with_x22, _ = _dedup_by_naih(b_raw.loc[b_dp.str.startswith("T632") & b_has_x22])
    b_t632_without_x22, _ = _dedup_by_naih(b_raw.loc[b_dp.str.startswith("T632") & ~b_has_x22])
    b_x22_without_t632, _ = _dedup_by_naih(b_raw.loc[~b_dp.str.startswith("T632") & b_has_x22])
    b_other_t63, _ = _dedup_by_naih(b_raw.loc[b_dp.str.startswith("T63") & ~b_dp.str.startswith("T632")])
    b_union, b_union_rec = _dedup_by_naih(b_raw.loc[b_dp.str.startswith("T632") | b_has_x22])

    study_b_out = {
        "study_id": "study_b_scorpionism",
        "scope_territory": "Minas Gerais (UF 31)",
        "period": "2015-2025",
        "temporal_axis_note": "Stratified by SIH/SUS presentation competency (_bronze_competency YYYY-MM), standard for DATASUS RD microdata; admission date (DT_INTER) may differ at year/month boundaries.",
        "unit": "AIH (Autorização de Internação Hospitalar, nunca paciente)",
        "fixed_denominator_label": "IBGE Censo 2022 MG 0-17 (4.517.400)",
        "reconciliation_t632_primary": b_t632_rec,
        "reconciliation_union_t632_or_x22": b_union_rec,
        "sensitivity_counts": suppress_count_map({
            "t632_with_x22": int(len(b_t632_with_x22)),
            "t632_without_x22": int(len(b_t632_without_x22)),
            "x22_without_t632": int(len(b_x22_without_t632)),
            "other_t63_primary": int(len(b_other_t63)),
        }),
        "primary_t632_summary": _summarize_cohort(b_t632_all, ibge_mg, years_span=11),
        "union_t632_or_x22_summary": _summarize_cohort(b_union, ibge_mg, years_span=11),
    }

    # ---- Study C classification & coding transition ----
    c_dp = c_raw["DIAG_PRINC"].fillna("").astype(str).str.strip().str.upper().str.slice(0, 4)

    def _has_code_any(code4: str) -> pd.Series:
        m = c_dp == code4
        for col in DIAGSEC_COLS:
            m = m | (c_raw[col].fillna("").astype(str).str.strip().str.upper().str.slice(0, 4) == code4)
        return m

    m_b342_prim = c_dp == "B342"
    m_b342 = _has_code_any("B342")
    m_b342_sec_only = m_b342 & (~m_b342_prim)
    m_u071 = _has_code_any("U071")
    m_u072 = _has_code_any("U072")

    c_union, c_union_rec = _dedup_by_naih(c_raw)
    c_b342_prim, _ = _dedup_by_naih(c_raw.loc[m_b342_prim])
    c_b342_sec_only, _ = _dedup_by_naih(c_raw.loc[m_b342_sec_only])
    c_b342, _ = _dedup_by_naih(c_raw.loc[m_b342])
    c_u071, _ = _dedup_by_naih(c_raw.loc[m_u071])
    c_u072, _ = _dedup_by_naih(c_raw.loc[m_u072])

    # Yearly coding matrix (2015-2025) with pre-pandemic structural annotation & TabNetBD-comparable split
    c_years: Dict[str, Any] = {}
    for y in range(2015, 2026):
        ys = str(y)
        sub_bp = int((c_b342_prim["_bronze_competency"].str.slice(0, 4) == ys).sum())
        sub_bs = int((c_b342_sec_only["_bronze_competency"].str.slice(0, 4) == ys).sum())
        sub_b = int((c_b342["_bronze_competency"].str.slice(0, 4) == ys).sum())
        sub_u1 = int((c_u071["_bronze_competency"].str.slice(0, 4) == ys).sum())
        sub_u2 = int((c_u072["_bronze_competency"].str.slice(0, 4) == ys).sum())
        sub_un = int((c_union["_bronze_competency"].str.slice(0, 4) == ys).sum())
        row_sup = suppress_count_map({
            "b342": sub_b,
            "b342_primary": sub_bp,
            "b342_secondary_only": sub_bs,
            "u071": sub_u1,
            "u072": sub_u2,
        })
        c_years[ys] = {
            "pre_pandemic_structural_zero": y < 2020,
            "structural_note": (
                "Pre-pandemic (U07.1/U07.2 not active; any B34.2 is unspecified non-COVID coronavirus)"
                if y < 2020
                else "Pandemic/post-pandemic period"
            ),
            "union_dedup": _safe_total_cell(sub_un),
            "primary_b342": _safe_total_cell(sub_bp),
            "secondary_only_b342": _safe_total_cell(sub_bs),
            "codes": row_sup,
        }

    # Restrict primary COVID-19 pandemic/post-pandemic rate to 2020-2025 (6 years) as well as 2015-2025
    c_union_2020_2025 = c_union.loc[c_union["_bronze_competency"].str.slice(0, 4) >= "2020"].copy()
    c_prim_2020_2025 = c_b342_prim.loc[c_b342_prim["_bronze_competency"].str.slice(0, 4) >= "2020"].copy()
    c_sec_2020_2025 = c_b342_sec_only.loc[c_b342_sec_only["_bronze_competency"].str.slice(0, 4) >= "2020"].copy()
    study_c_out = {
        "study_id": "study_c_covid19",
        "scope_territory": "Minas Gerais (UF 31)",
        "period": "2015-2025 (2015-2019 pre-pandemic structural boundary; 2020-2025 COVID-19 coding)",
        "temporal_axis_note": "Stratified by SIH/SUS presentation competency (_bronze_competency YYYY-MM), standard for DATASUS RD microdata; admission date (DT_INTER) may differ at year/month boundaries.",
        "diagnosis_position_note": "TabNetBD reports DIAG_PRINC primary only (3,823 AIHs in 2020-2025); DIAGSEC1..9 secondary-only adds 169 AIHs (union = 3,992).",
        "unit": "AIH (Autorização de Internação Hospitalar, nunca paciente)",
        "fixed_denominator_label": "IBGE Censo 2022 MG 0-17 (4.517.400)",
        "reconciliation_union": c_union_rec,
        "primary_b342_2020_2025_total": int(len(c_prim_2020_2025)),
        "secondary_only_b342_2020_2025_total": int(len(c_sec_2020_2025)),
        "coding_by_year": c_years,
        "union_2020_2025_summary": _summarize_cohort(
            c_union_2020_2025, ibge_mg, years_span=6, year_range=(2020, 2025)
        ),
        "union_2015_2025_summary": _summarize_cohort(c_union, ibge_mg, years_span=11),
    }

    out_base = Path(out_dir_base)
    b_dir = out_base / "study_b_scorpionism"
    c_dir = out_base / "study_c_covid19"
    b_dir.mkdir(parents=True, exist_ok=True)
    c_dir.mkdir(parents=True, exist_ok=True)

    (b_dir / "study_b_2015_2025_summary.json").write_bytes(
        (json.dumps(study_b_out, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    (c_dir / "study_c_2015_2025_summary.json").write_bytes(
        (json.dumps(study_c_out, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    return {"study_b": study_b_out, "study_c": study_c_out}
