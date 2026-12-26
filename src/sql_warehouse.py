"""Stage 2 SQL Relational Warehouse Builder, Power BI Exporter & SQL==Python Reconciler.

Loads validated SIH/SUS inpatient AIH DataFrames into a local SQLite Star Schema
(`sql/schema.sql` + `sql/views_powerbi.sql`), exports LGPD-sanitized Parquet & CSV
tables for Power BI Desktop, and verifies strict mathematical reconciliation
between SQL queries and Python `compute_epidemiological_expansion`.
"""

from datetime import datetime, timezone
import hashlib
import hmac
import os
from pathlib import Path
import secrets
import sqlite3
from typing import Any, Dict, Iterable, List, Optional, Tuple

import pandas as pd

from src.epidemiological_analytics import (
    ACTIVE_SECONDARY_COLUMNS,
    AGE_STRATA_ORDER,
    ASSOCIATED_DIAG_COLUMNS,
    CHAPTER_V_SUBGROUPS,
    TPDISEC_COLUMNS,
    classify_chapter_v_subgroup,
    classify_external_cause_group,
    compute_epidemiological_expansion,
    evaluate_clinical_plausibility,
    is_chapter_v_code,
    is_drug_poisoning_code,
    is_self_harm_code,
    is_undetermined_intent_code,
    normalize_icd10_code,
)

WAREHOUSE_VERSION = "1.0.0"

AGE_STRATUM_ID_MAP: Dict[str, int] = {
    label_en: idx + 1 for idx, (label_en, _) in enumerate(AGE_STRATA_ORDER)
}

STAR_SCHEMA_TABLES: Tuple[str, ...] = (
    "dim_calendar",
    "dim_age_stratum",
    "dim_icd10_group",
    "dim_aih_type",
    "dim_clinical_plausibility",
    "fact_aih_admissions",
    "fact_secondary_diagnoses",
)


DEFAULT_LOCAL_HMAC_KEY_PATH = Path("logs/.local_hmac_secret.key")


def _load_or_create_local_hmac_key(key_path: Path = DEFAULT_LOCAL_HMAC_KEY_PATH) -> bytes:
    """Resolve an unversioned local HMAC secret key (env SIHSUS_HMAC_KEY or .gitignore'd .key file)."""
    env_key = os.environ.get("SIHSUS_HMAC_KEY", "").strip()
    if env_key:
        return env_key.encode("utf-8")
    target = Path(key_path)
    if target.exists():
        raw_txt = target.read_text(encoding="utf-8").strip()
        if raw_txt:
            return bytes.fromhex(raw_txt) if len(raw_txt) == 64 else raw_txt.encode("utf-8")
    target.parent.mkdir(parents=True, exist_ok=True)
    generated = secrets.token_bytes(32)
    target.write_text(generated.hex(), encoding="utf-8")
    return generated


def pseudonymize_aih(n_aih_value: object, secret_key: Optional[bytes] = None) -> str:
    """Return deterministic 24-char HMAC-SHA256 pseudonymized AIH key using local non-versioned secret."""
    raw = str(n_aih_value or "").strip()
    key = secret_key if secret_key is not None else _load_or_create_local_hmac_key()
    return hmac.new(key, raw.encode("utf-8"), hashlib.sha256).hexdigest()[:24]


def _pandemic_phase(year: int) -> str:
    if year <= 2019:
        return "Pre-Pandemic (2015–2019)"
    if year <= 2021:
        return "Pandemic Peak (2020–2021)"
    return "Post-Pandemic (2022–2025)"


def _los_bucket_label(dias_perm: Optional[float]) -> str:
    if dias_perm is None or pd.isna(dias_perm) or dias_perm < 0:
        return "missing"
    if dias_perm == 0:
        return "0d"
    if dias_perm <= 3:
        return "1-3d"
    if dias_perm <= 7:
        return "4-7d"
    if dias_perm <= 14:
        return "8-14d"
    return "15+d"


def _resolve_competency_str(row: pd.Series) -> str:
    for col in ("COMPETENCIA", "_COMPETENCY"):
        val = str(row.get(col) or "").strip()
        if val and val.lower() not in {"nan", "none", "unknown"}:
            return val
    ano = str(row.get("ANO_CMPT") or "").strip()
    mes = str(row.get("MES_CMPT") or "").strip()
    if ano.isdigit() and mes.isdigit():
        return f"{int(ano):04d}-{int(mes):02d}"
    return "2024-01"


def _split_sql_statements(sql_text: str) -> List[str]:
    lines = [ln for ln in sql_text.splitlines() if not ln.strip().startswith("--")]
    cleaned = "\n".join(lines)
    return [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]


def build_sql_warehouse(
    df: pd.DataFrame,
    db_path: Path = Path("data/warehouse/sihsus_analytics.db"),
    export_dir: Path = Path("data/warehouse/powerbi_export"),
    schema_path: Path = Path("sql/schema.sql"),
    views_path: Path = Path("sql/views_powerbi.sql"),
    queries_path: Optional[Path] = Path("sql/epidemiological_queries.sql"),
    validated_competencies: Optional[Iterable[str]] = None,
    raw_dir: Optional[Path] = Path("data/raw/sihsus"),
) -> Dict[str, Any]:
    """Load validated AIHs into SQLite Star Schema, export BI tables, and reconcile SQL == Python."""
    db_target = Path(db_path)
    db_target.parent.mkdir(parents=True, exist_ok=True)
    if db_target.exists():
        db_target.unlink()

    exp_dir = Path(export_dir)
    exp_dir.mkdir(parents=True, exist_ok=True)

    schema_sql = Path(schema_path).read_text(encoding="utf-8")
    views_sql = Path(views_path).read_text(encoding="utf-8")

    # Python baseline for strict SQL == Python verification
    py_exp = compute_epidemiological_expansion(df, raw_dir=raw_dir)
    py_rec = py_exp["reconciliation"]
    py_sens = py_exp["clinical_plausibility"]["sensitivity_summary"]
    py_dep_cnt = next(
        (s["total"] for s in py_exp["chapter_v_by_age"]["subgroups"] if s["subgroupKey"] == "depressive_episodes"),
        0,
    )
    py_ds1_cnt = py_exp["secondary_surveillance"]["diagsec_completeness"]["diagsec1_filled"]
    py_mean_los_capv = (
        py_exp["length_of_stay"].get("cohorts", {}).get("principal_chapter_v", {}).get("mean_days")
    )

    all_sec_cols = [c for c in ACTIVE_SECONDARY_COLUMNS + ASSOCIATED_DIAG_COLUMNS if c in df.columns]
    if "DIAG_SECUN" in df.columns and "DIAG_SECUN" not in all_sec_cols:
        all_sec_cols.append("DIAG_SECUN")

    comp_series = (
        df.apply(_resolve_competency_str, axis=1)
        if len(df) > 0
        else pd.Series(dtype="string")
    )
    observed_comps = set(comp_series.unique().tolist())
    if validated_competencies is not None:
        observed_comps |= set(validated_competencies)

    min_yr = min([int(c[:4]) for c in observed_comps if c[:4].isdigit()] or [2015])
    max_yr = max([int(c[:4]) for c in observed_comps if c[:4].isdigit()] or [2025])
    cal_start = min(2015, min_yr)
    cal_end = max(2025, max_yr)

    calendar_rows: List[Tuple[Any, ...]] = []
    for yr in range(cal_start, cal_end + 1):
        for mo in range(1, 13):
            c_str = f"{yr:04d}-{mo:02d}"
            q_lbl = f"Q{(mo - 1) // 3 + 1}"
            s_lbl = "H1" if mo <= 6 else "H2"
            status = "VALIDATED" if c_str in observed_comps else "PENDING"
            calendar_rows.append((c_str, yr, mo, q_lbl, s_lbl, _pandemic_phase(yr), status))

    age_rows = [
        (idx + 1, label_en, label_pt, idx + 1)
        for idx, (label_en, label_pt) in enumerate(AGE_STRATA_ORDER)
    ]

    icd_group_rows = [
        (
            "depressive_episodes",
            "Depressive episodes (F32–F33)",
            "Episódios depressivos (F32–F33)",
            "ICD-10 Chapter V mood disorder subgroup F32–F33.",
        ),
        (
            "mood_disorders",
            "Other mood disorders (F30–F31, F34–F39)",
            "Outros transtornos do humor (F30–F31, F34–F39)",
            "Mood disorders excluding depressive episodes F32–F33.",
        ),
        (
            "mental_behavioral_disorders",
            "Other Chapter V disorders (F00–F29, F40–F99)",
            "Outros transtornos Cap. V (F00–F29, F40–F99)",
            "Remaining ICD-10 Chapter V behavioral/organic/developmental categories.",
        ),
        (
            "intentional_self_harm",
            "Intentional self-harm in DIAG_PRINC (X60–X84)",
            "Lesões autoprovocadas em DIAG_PRINC (X60–X84)",
            "External cause dimension; never equated automatically to suicide attempts.",
        ),
        (
            "other_or_unmapped",
            "Other pediatric inpatient admissions (0–17)",
            "Demais internações pediátricas (0–17)",
            "Non-Chapter V pediatric inpatient hospitalizations.",
        ),
    ]

    ident_rows = [
        ("1", "Normal AIH (initial/main admission billing)", "AIH Normal (internação inicial/principal)"),
        ("5", "Long-stay continuation AIH (type 5 per IT_SIHSUS_1603)", "AIH Longa Permanência / Continuação (tipo 5)"),
        ("0", "Unspecified / Other administrative IDENT", "Outro / Não especificado"),
    ]

    plaus_rows = [
        (
            "PLAUSIBLE",
            "OK",
            "Clinically plausible age and diagnostic pairing.",
            "Pareamento clínico-etário plausível.",
        ),
        (
            "AGE_CLINICAL_ANOMALY",
            "HIGH",
            "Affective/psychotic/substance or X60–X84 code under 5 years (likely DOB/coding anomaly).",
            "CID afetivo/psicótico/substância ou X60–X84 em menor de 5 anos (provável erro de digitação/codificação).",
        ),
        (
            "AGE_REVIEW_REQUIRED",
            "MEDIUM",
            "Depressive F32–F33 or X60–X84 recorded between 5 and 9 years; requires human verification.",
            "F32–F33 ou X60–X84 entre 5 e 9 anos; requer conferência humano-epidemiológica.",
        ),
    ]

    fact_rows: List[Tuple[Any, ...]] = []
    sec_rows: List[Tuple[Any, ...]] = []

    for row_idx, (_, row) in enumerate(df.iterrows()):
        comp = comp_series.iloc[row_idx]
        yr = int(comp[:4]) if comp[:4].isdigit() else 2024
        mo = int(comp[5:7]) if len(comp) >= 7 and comp[5:7].isdigit() else 1
        q_lbl = f"Q{(mo - 1) // 3 + 1}"

        n_aih_val = row.get("N_AIH") if "N_AIH" in df.columns else f"ROW_{row_idx}"
        aih_hash = pseudonymize_aih(n_aih_val)
        record_pk = f"{aih_hash}-{row_idx}"

        munic_res = str(row.get("MUNIC_RES") or "").strip()[:6]
        munic_mov = str(row.get("MUNIC_MOV") or "").strip()[:6] or None
        in_muni = 1 if munic_mov == munic_res else 0

        dp = normalize_icd10_code(row.get("DIAG_PRINC"))
        cat3 = dp[:3] if dp else ""
        is_capv = 1 if is_chapter_v_code(dp) else 0
        is_dep = 1 if dp.startswith(("F32", "F33")) else 0

        grp_id = str(row.get("GRUPO_CID10") or "").strip()
        if grp_id not in {g[0] for g in icd_group_rows}:
            grp_id = classify_chapter_v_subgroup(dp) or (
                "intentional_self_harm" if is_self_harm_code(dp) else "other_or_unmapped"
            )

        sexo = str(row.get("SEXO") or "").strip() or "0"
        sex_lbl = "Male" if sexo == "1" else ("Female" if sexo in {"2", "3"} else "Other")
        cod_id = str(row.get("COD_IDADE") or "").strip() or None
        idade_num = pd.to_numeric(row.get("IDADE_ANOS"), errors="coerce")
        idade_anos = float(idade_num) if not pd.isna(idade_num) else 0.0
        faixa_str = str(row.get("FAIXA_ETARIA") or "").strip()
        age_id = AGE_STRATUM_ID_MAP.get(faixa_str, 1)

        dt_i = str(row.get("DT_INTER") or "").strip()[:10]
        dt_s = str(row.get("DT_SAIDA") or "").strip()[:10]
        adm_yr = int(dt_i[:4]) if len(dt_i) >= 4 and dt_i[:4].isdigit() else yr

        dp_num = pd.to_numeric(row.get("DIAS_PERM"), errors="coerce")
        dias_perm = int(round(float(dp_num))) if not pd.isna(dp_num) and dp_num >= 0 else None
        los_bkt = _los_bucket_label(dp_num if not pd.isna(dp_num) else None)

        vt_num = pd.to_numeric(row.get("VAL_TOT"), errors="coerce")
        val_tot = round(float(vt_num), 2) if not pd.isna(vt_num) else None

        ident = str(row.get("IDENT") or "1").strip()
        if ident not in {"1", "5", "0"}:
            ident = "0"
        car_int = str(row.get("CAR_INT") or "").strip().zfill(2) or None
        espec = str(row.get("ESPEC") or "").strip().zfill(2) or None
        cnes = str(row.get("CNES") or "").strip() or None
        morte = 1 if str(row.get("MORTE") or "").strip() == "1" else 0

        plaus = evaluate_clinical_plausibility(row, diag_cols=all_sec_cols)

        # Extract secondary/associated codes
        sec_pairs: List[Tuple[str, str, Optional[str]]] = []
        for col in all_sec_cols:
            code = normalize_icd10_code(row.get(col))
            if not code:
                continue
            tp_val: Optional[str] = None
            if col.startswith("DIAGSEC") and col[-1].isdigit():
                tp_col = f"TPDISEC{col[-1]}"
                if tp_col in df.columns:
                    raw_tp = str(row.get(tp_col) or "").strip()
                    if raw_tp and raw_tp not in {"", "0", "nan", "None"}:
                        tp_val = raw_tp
            sec_pairs.append((col, code, tp_val))

        all_row_codes = ([dp] if dp else []) + [c for _, c, _ in sec_pairs]
        has_any_sec = 1 if sec_pairs else 0
        has_sec_capv = 1 if any(is_chapter_v_code(c) for _, c, _ in sec_pairs) else 0
        has_x = 1 if any(is_self_harm_code(c) for c in all_row_codes) else 0
        has_y = 1 if any(is_undetermined_intent_code(c) for c in all_row_codes) else 0
        is_drug_p = 1 if any(is_drug_poisoning_code(c) for c in all_row_codes) else 0

        fact_rows.append(
            (
                record_pk,
                aih_hash,
                comp,
                yr,
                mo,
                q_lbl,
                munic_res,
                munic_mov,
                in_muni,
                dp,
                cat3,
                grp_id,
                is_capv,
                is_dep,
                sexo,
                sex_lbl,
                cod_id,
                idade_anos,
                age_id,
                dt_i,
                dt_s,
                adm_yr,
                dias_perm,
                los_bkt,
                val_tot,
                ident,
                car_int,
                espec,
                cnes,
                morte,
                plaus["flag"],
                plaus["rule_id"] or None,
                has_any_sec,
                has_sec_capv,
                has_x,
                has_y,
                is_drug_p,
            )
        )

        for col, code, tp_val in sec_pairs:
            sec_rows.append(
                (
                    record_pk,
                    aih_hash,
                    comp,
                    col,
                    code,
                    tp_val,
                    1 if is_chapter_v_code(code) else 0,
                    1 if is_self_harm_code(code) else 0,
                    1 if is_undetermined_intent_code(code) else 0,
                    classify_external_cause_group(code),
                )
            )

    conn = sqlite3.connect(str(db_target))
    try:
        conn.executescript(schema_sql)
        conn.executemany(
            "INSERT OR REPLACE INTO dim_calendar VALUES (?, ?, ?, ?, ?, ?, ?)",
            calendar_rows,
        )
        conn.executemany(
            "INSERT OR REPLACE INTO dim_age_stratum VALUES (?, ?, ?, ?)",
            age_rows,
        )
        conn.executemany(
            "INSERT OR REPLACE INTO dim_icd10_group VALUES (?, ?, ?, ?)",
            icd_group_rows,
        )
        conn.executemany(
            "INSERT OR REPLACE INTO dim_aih_type VALUES (?, ?, ?)",
            ident_rows,
        )
        conn.executemany(
            "INSERT OR REPLACE INTO dim_clinical_plausibility VALUES (?, ?, ?, ?)",
            plaus_rows,
        )
        conn.executemany(
            f"INSERT INTO fact_aih_admissions VALUES ({', '.join(['?'] * 37)})",
            fact_rows,
        )
        conn.executemany(
            "INSERT INTO fact_secondary_diagnoses "
            "(record_pk, aih_hash_id, competency, diag_position, icd10_code, tpdisec_code, is_chapter_v, is_x60_x84, is_y10_y34, external_cause_group) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            sec_rows,
        )
        conn.executescript(views_sql)
        conn.commit()

        # Verify all analytical queries run without SQL error
        queries_executed = 0
        if queries_path and Path(queries_path).exists():
            q_sql = Path(queries_path).read_text(encoding="utf-8")
            for stmt in _split_sql_statements(q_sql):
                conn.execute(stmt).fetchall()
                queries_executed += 1

        # Export all 7 Star Schema tables cleanly for Power BI Desktop (Parquet + CSV)
        table_counts: Dict[str, int] = {}
        exported_files: List[str] = []
        for tbl in STAR_SCHEMA_TABLES:
            tbl_df = pd.read_sql_query(f"SELECT * FROM {tbl}", conn)
            table_counts[tbl] = int(len(tbl_df))
            pq_out = exp_dir / f"{tbl}.parquet"
            csv_out = exp_dir / f"{tbl}.csv"
            tbl_df.to_parquet(pq_out, index=False)
            tbl_df.to_csv(csv_out, index=False, encoding="utf-8")
            exported_files.extend([pq_out.as_posix(), csv_out.as_posix()])

        # Strict SQL == Python reconciliation check
        sql_tot = int(conn.execute("SELECT COUNT(*) FROM fact_aih_admissions").fetchone()[0])
        sql_capv = int(
            conn.execute("SELECT COALESCE(SUM(is_chapter_v_primary), 0) FROM fact_aih_admissions").fetchone()[0]
        )
        sql_dep = int(
            conn.execute("SELECT COALESCE(SUM(is_depressive_f32_f33), 0) FROM fact_aih_admissions").fetchone()[0]
        )
        sql_plaus_capv = int(
            conn.execute(
                "SELECT COALESCE(SUM(is_chapter_v_primary), 0) FROM fact_aih_admissions WHERE plausibility_flag != 'AGE_CLINICAL_ANOMALY'"
            ).fetchone()[0]
        )
        surv_row = conn.execute("SELECT * FROM vw_bi_secondary_surveillance").fetchone()
        sql_sec_capv = int(surv_row[0] or 0)
        sql_x = int(surv_row[3] or 0)
        sql_y = int(surv_row[4] or 0)
        sql_t = int(surv_row[5] or 0)

        comp_row = conn.execute("SELECT * FROM vw_bi_diagsec_completeness").fetchone()
        sql_comp_total = int(comp_row[0] or 0)
        sql_ds1 = int(comp_row[1] or 0)
        vw_fact_cnt, vw_fact_distinct = conn.execute(
            "SELECT COUNT(*), COUNT(DISTINCT record_pk) FROM vw_bi_fact_aih"
        ).fetchone()
        sql_mean_los_row = conn.execute(
            "SELECT AVG(dias_perm) FROM fact_aih_admissions WHERE is_chapter_v_primary = 1 AND dias_perm IS NOT NULL"
        ).fetchone()[0]
        sql_mean_los = round(float(sql_mean_los_row), 2) if sql_mean_los_row is not None else None

        reconciliation_checks = [
            {"metric": "accepted_aihs", "sql": sql_tot, "python": int(py_rec["total_accepted_aihs"]), "match": sql_tot == int(py_rec["total_accepted_aihs"])},
            {"metric": "sql_cardinality_gate_diagsec_view", "sql": sql_comp_total, "python": int(py_rec["total_accepted_aihs"]), "match": sql_comp_total == int(py_rec["total_accepted_aihs"])},
            {"metric": "sql_cardinality_gate_fact_view", "sql": int(vw_fact_cnt), "python": int(vw_fact_distinct), "match": int(vw_fact_cnt) == int(vw_fact_distinct) == sql_tot},
            {"metric": "chapter_v_primary", "sql": sql_capv, "python": int(py_rec["principal_chapter_v_aihs"]), "match": sql_capv == int(py_rec["principal_chapter_v_aihs"])},
            {"metric": "depressive_f32_f33", "sql": sql_dep, "python": int(py_dep_cnt), "match": sql_dep == int(py_dep_cnt)},
            {"metric": "chapter_v_plausible", "sql": sql_plaus_capv, "python": int(py_sens["chapter_v_plausible_only"]), "match": sql_plaus_capv == int(py_sens["chapter_v_plausible_only"])},
            {"metric": "secondary_cap_v", "sql": sql_sec_capv, "python": int(py_rec["secondary_chapter_v_aihs"]), "match": sql_sec_capv == int(py_rec["secondary_chapter_v_aihs"])},
            {"metric": "self_harm_x60_x84", "sql": sql_x, "python": int(py_rec["self_harm_x60_x84_aihs"]), "match": sql_x == int(py_rec["self_harm_x60_x84_aihs"])},
            {"metric": "undetermined_y10_y34", "sql": sql_y, "python": int(py_rec["undetermined_intent_y10_y34_aihs"]), "match": sql_y == int(py_rec["undetermined_intent_y10_y34_aihs"])},
            {"metric": "drug_poisoning_t36_t50", "sql": sql_t, "python": int(py_rec["drug_poisoning_t36_t50_aihs"]), "match": sql_t == int(py_rec["drug_poisoning_t36_t50_aihs"])},
            {"metric": "diagsec1_filled", "sql": sql_ds1, "python": int(py_ds1_cnt), "match": sql_ds1 == int(py_ds1_cnt)},
            {
                "metric": "mean_los_chapter_v",
                "sql": sql_mean_los,
                "python": py_mean_los_capv,
                "match": (
                    (sql_mean_los is None and py_mean_los_capv is None)
                    or (sql_mean_los is not None and py_mean_los_capv is not None and abs(sql_mean_los - py_mean_los_capv) <= 0.01)
                ),
            },
        ]
        all_matched = all(c["match"] for c in reconciliation_checks)
    finally:
        conn.close()

    return {
        "warehouse_version": WAREHOUSE_VERSION,
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "db_path": db_target.as_posix(),
        "export_dir": exp_dir.as_posix(),
        "lgpd_pseudonymized": True,
        "table_counts": table_counts,
        "bi_views": [
            "vw_bi_fact_aih",
            "vw_bi_monthly_series",
            "vw_bi_chapter_v_by_age",
            "vw_bi_plausibility_sensitivity",
            "vw_bi_secondary_surveillance",
            "vw_bi_diagsec_completeness",
            "vw_bi_factorial_profile",
        ],
        "queries_verified": queries_executed,
        "sql_vs_python_reconciled": all_matched,
        "reconciliation_checks": reconciliation_checks,
        "exported_file_count": len(exported_files),
    }
