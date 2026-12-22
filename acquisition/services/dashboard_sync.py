"""Automatic snapshot synchronization for the static Harness Demo tab in HTML dashboards.

Reads the latest real execution record from `logs/execution_history.jsonl`, the validated
CSV/Parquet dataset metrics (5 age strata & mutually exclusive ICD-10 groups), stage
reconciliation counts, and `config/project_config.yaml`, then updates
`DEFAULT_HARNESS_SNAPSHOT` inside `PAINEL_ESTUDOS.html` and `index.html`.
"""

import copy
import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import pandas as pd

from acquisition.services.coverage_checker import build_coverage_matrix
from acquisition.services.file_manager import read_execution_history
from acquisition.services.integrity_checker import compute_sha256
from src.annual_analytics import load_annual_analytics_from_disk
from src.epidemiological_analytics import compute_epidemiological_expansion
from src.extract_pilot import load_config
from src.historical_analytics import load_historical_analytics_from_disk
from src.privacy_filter import _sanitize_epidemio_block, apply_public_privacy_filter, find_global_snapshot_leaks

SNAPSHOT_START_MARKER = "// <HARNESS_SNAPSHOT_START>"
SNAPSHOT_END_MARKER = "// <HARNESS_SNAPSHOT_END>"

AGE_STRATA_SPEC = [
    ("< 1 year", "Menores de 1 ano"),
    ("1 to 4 years", "1 a 4 anos"),
    ("5 to 9 years", "5 a 9 anos"),
    ("10 to 14 years", "10 a 14 anos"),
    ("15 to 17 years", "15 a 17 anos"),
]

ICD10_GROUP_SPEC = [
    (
        "depressive_episodes",
        "Depressive episodes (F32–F33)",
        "Episódios depressivos (F32–F33)",
    ),
    (
        "mood_disorders",
        "Other mood disorders (F30–F31, F34–F39)",
        "Outros transtornos do humor (F30–F31, F34–F39)",
    ),
    (
        "mental_behavioral_disorders",
        "Other Chapter V disorders (F00–F29, F40–F99)",
        "Outros transtornos Cap. V (F00–F29, F40–F99)",
    ),
    (
        "intentional_self_harm",
        "Intentional self-harm (X60–X84 in DIAG_PRINC)",
        "Lesões autoprovocadas (X60–X84 em DIAG_PRINC)",
    ),
    (
        "other_or_unmapped",
        "Other pediatric hospitalizations (0–17)",
        "Demais internações pediátricas (0–17)",
    ),
]


def summarize_validated_dataframe(df: Optional[pd.DataFrame]) -> Dict[str, List[Dict[str, Any]]]:
    """Compute exact 5 age-stratum and mutually exclusive ICD-10 group counts."""
    age_counts = df["FAIXA_ETARIA"].astype(str).value_counts().to_dict() if df is not None and "FAIXA_ETARIA" in df.columns else {}
    icd_counts = df["GRUPO_CID10"].astype(str).value_counts().to_dict() if df is not None and "GRUPO_CID10" in df.columns else {}

    age_strata = [
        {"labelEn": label_en, "labelPt": label_pt, "count": int(age_counts.get(label_en, 0))}
        for label_en, label_pt in AGE_STRATA_SPEC
    ]
    icd10_groups = [
        {"labelEn": label_en, "labelPt": label_pt, "count": int(icd_counts.get(key, 0))}
        for key, label_en, label_pt in ICD10_GROUP_SPEC
    ]
    return {"age_strata": age_strata, "icd10_groups": icd10_groups}


def _load_validated_df(event: Dict[str, Any]) -> Optional[pd.DataFrame]:
    """Load the latest validated CSV or Parquet output referenced by an execution event."""
    validated_locs = (event.get("output_locations") or {}).get("validated") or {}
    csv_path = validated_locs.get("csv")
    pq_path = validated_locs.get("parquet")
    if csv_path and Path(csv_path).exists():
        return pd.read_csv(csv_path, dtype=str, low_memory=False)
    if pq_path and Path(pq_path).exists():
        return pd.read_parquet(pq_path)
    return None


def _summarize_rejected_csv(csv_path_str: Optional[str]) -> Optional[Dict[str, Any]]:
    """Compute stage-accurate unique rejection counts from *_rejected.csv."""
    if not csv_path_str:
        return None
    path = Path(csv_path_str)
    if not path.exists():
        return None

    available_cols = set(pd.read_csv(path, nrows=0).columns)
    usecols = [c for c in ("MUNIC_RES", "REJECTION_REASON", "REJECTION_STAGE", "ALL_REJECTION_REASONS", "REJECTION_RULE_COUNT") if c in available_cols]
    rej_df = pd.read_csv(path, usecols=usecols, dtype=str)
    total = int(len(rej_df))

    if "REJECTION_STAGE" in rej_df.columns:
        stage_counts = rej_df["REJECTION_STAGE"].astype(str).value_counts().to_dict()
        stage_1 = int(stage_counts.get("STAGE_1_GEOGRAPHY", 0))
        stage_2 = int(stage_counts.get("STAGE_2_AGE", 0))
        stage_3 = int(stage_counts.get("STAGE_3_DATES", 0))
    else:
        reasons = rej_df["REJECTION_REASON"].astype(str)
        stage_1 = int((reasons == "MUNIC_RES_MISMATCH").sum())
        stage_2 = int((reasons == "AGE_OUT_OF_RANGE_OR_INVALID").sum())
        stage_3 = int((reasons == "INVALID_OR_INCONSISTENT_DATES").sum())

    multi_total = (
        int((pd.to_numeric(rej_df["REJECTION_RULE_COUNT"], errors="coerce") > 1).sum())
        if "REJECTION_RULE_COUNT" in rej_df.columns
        else 0
    )
    return {
        "total_rejected": total,
        "rejected_stage_1_geography": stage_1,
        "rejected_stage_2_age": stage_2,
        "rejected_stage_3_dates": stage_3,
        "rejected_target_municipality": stage_2 + stage_3,
        "multiple_rejection_records_total": multi_total,
    }


def _read_source_metadata(source_path_str: str, default_uf: str) -> Dict[str, Any]:
    """Read SHA-256, byte size, UF, and URL from .meta.json or source file."""
    src_path = Path(source_path_str)
    meta_path = src_path.with_name(f"{src_path.name}.meta.json")
    info: Dict[str, Any] = {"size_bytes": 0, "sha256": "", "uf": default_uf, "source_url": None}
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            info["size_bytes"] = int(meta.get("size_bytes", 0))
            info["sha256"] = str(meta.get("sha256", ""))
            info["uf"] = str(meta.get("uf") or default_uf).upper()
            origin = str(meta.get("source_origin") or "")
            info["source_url"] = origin if origin.startswith(("ftp://", "http://", "https://")) else None
            return info
        except (OSError, json.JSONDecodeError, ValueError):
            pass

    if src_path.exists() and src_path.is_file():
        info["size_bytes"] = int(src_path.stat().st_size)
        info["sha256"] = compute_sha256(src_path)
    return info


PII_STRIP_KEYS = {"naih", "n_aih", "nasc", "cep", "cpf_aut"}


def _strip_sensitive_keys(obj: Any) -> Any:
    """Recursively remove raw administrative/PII identifiers from public static payloads."""
    if isinstance(obj, list):
        return [_strip_sensitive_keys(item) for item in obj]
    if isinstance(obj, dict):
        return {
            k: _strip_sensitive_keys(v)
            for k, v in obj.items()
            if str(k).lower() not in PII_STRIP_KEYS
        }
    return obj


def _sanitize_epidemio_for_public_snapshot(ep: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Strip raw 13-digit N_AIH, row-level child records & quasi-identifiers; apply <5 small-cell suppression."""
    if not isinstance(ep, dict):
        return ep
    cleaned = _strip_sensitive_keys(copy.deepcopy(ep))
    return _sanitize_epidemio_block(cleaned)


def build_dashboard_snapshot(
    config_path: Path = Path("config/project_config.yaml"),
    logs_dir: Path = Path("logs"),
    event: Optional[Dict[str, Any]] = None,
    audit: Optional[Dict[str, Any]] = None,
    validated_df: Optional[pd.DataFrame] = None,
) -> Dict[str, Any]:
    """Build a structured snapshot dict with reconciled counts for HTML dashboards."""
    cfg = load_config(Path(config_path))
    acq_cfg = cfg.get("acquisition", {})
    default_uf = str(acq_cfg.get("default_uf", "MG")).upper()
    pilot_approved = bool(acq_cfg.get("pilot_approved", False))
    mode3_locked = not (pilot_approved and bool(acq_cfg.get("full_extraction_enabled", False)))

    if event is None:
        history = read_execution_history(Path(logs_dir))
        if not history:
            raise FileNotFoundError(f"No execution history found in {logs_dir / 'execution_history.jsonl'}")
        event = history[0]

    df = validated_df if validated_df is not None else _load_validated_df(event)
    distributions = summarize_validated_dataframe(df)
    epidemio_analytics = _sanitize_epidemio_for_public_snapshot(compute_epidemiological_expansion(df))
    validated_dir = Path(acq_cfg.get("validated_dir", Path(logs_dir).parent / "data" / "validated"))
    annual_year = int(acq_cfg.get("annual_pilot_year", 2024))
    annual_uf = str(acq_cfg.get("annual_pilot_uf") or default_uf).upper()
    annual_analytics = load_annual_analytics_from_disk(
        year=annual_year,
        uf=annual_uf,
        logs_dir=Path(logs_dir),
        validated_dir=validated_dir,
    )
    if isinstance(annual_analytics, dict) and isinstance(annual_analytics.get("epidemiological_annual"), dict):
        annual_analytics["epidemiological_annual"] = _sanitize_epidemio_for_public_snapshot(
            annual_analytics["epidemiological_annual"]
        )

    historical_analytics: Optional[Dict[str, Any]] = None
    start_yr = int(cfg.get("scope", {}).get("period_start_year", 2015))
    end_yr = int(cfg.get("scope", {}).get("period_end_year", 2025))
    if (validated_dir / f"RD{annual_uf}_{start_yr}_{end_yr}_validated.parquet").exists():
        historical_analytics = load_historical_analytics_from_disk(
            start_year=start_yr,
            end_year=end_yr,
            uf=annual_uf,
            logs_dir=Path(logs_dir),
            validated_dir=validated_dir,
            raw_dir=Path(acq_cfg.get("raw_dir", Path(logs_dir).parent / "data" / "raw" / "sihsus")),
        )
        if isinstance(historical_analytics.get("epidemiological_historical"), dict):
            historical_analytics["epidemiological_historical"] = _sanitize_epidemio_for_public_snapshot(
                historical_analytics["epidemiological_historical"]
            )

    warehouse_summary: Optional[Dict[str, Any]] = None
    wh_summary_path = Path(logs_dir) / "warehouse_summary.json"
    if wh_summary_path.exists():
        try:
            warehouse_summary = _strip_sensitive_keys(
                json.loads(wh_summary_path.read_text(encoding="utf-8"))
            )
        except (OSError, json.JSONDecodeError):
            warehouse_summary = None

    pilot_baseline = None
    if isinstance(annual_analytics, dict):
        for m_row in annual_analytics.get("monthly_series") or []:
            if str(m_row.get("competency")) == f"{annual_year:04d}-01" and m_row.get("status") == "VALIDATED":
                pilot_baseline = {
                    "competency": m_row.get("competency"),
                    "uf": annual_uf,
                    "raw_rows": int(m_row.get("raw_rows", 0)),
                    "after_munic_res": int(m_row.get("after_munic_res", 0)),
                    "accepted_aihs": int(m_row.get("accepted_aihs", 0)),
                    "chapter_v_aihs": int(m_row.get("chapter_v_aihs", 0)),
                    "depressive_episodes": int(m_row.get("depressive_episodes", 0)),
                    "mean_los_cap_v": m_row.get("mean_los_cap_v"),
                    "mean_los_all": m_row.get("mean_los_all"),
                }
                break

    source_file = str(event.get("source_file", "")).replace("\\", "/")
    src_meta = _read_source_metadata(str(event.get("source_file", "")), default_uf)

    records_read = int(event.get("records_read", 0))
    records_processed = int(event.get("records_processed", len(df) if df is not None else 0))

    ev_rec = event.get("reconciliation") if isinstance(event.get("reconciliation"), dict) else None
    if audit:
        rec = {
            "raw_rows": records_read,
            "rejected_stage_1_geography": int(audit.get("rejected_stage_1_geography", 0)),
            "after_munic_res": int(audit.get("after_munic_res_filter", records_processed)),
            "rejected_stage_2_age": int(audit.get("rejected_stage_2_age", 0)),
            "after_age_0_17": int(audit.get("after_age_0_17_filter", records_processed)),
            "rejected_stage_3_dates": int(audit.get("rejected_stage_3_dates", 0)),
            "after_date_validation": int(audit.get("after_date_validation", records_processed)),
            "rejected_stage_4_quality": int(audit.get("rejected_stage_4_quality", 0)),
            "final_validated": int(audit.get("final_validated_rows", records_processed)),
            "rejected_target_municipality": int(audit.get("rejected_target_municipality", 0)),
            "unique_rejected_records": int(audit.get("rejected_rows", max(0, records_read - records_processed))),
            "multiple_rejection_records_target": int(audit.get("multiple_rejection_records_target", 0)),
            "reconciliation_balanced": bool(audit.get("reconciliation_balanced", True)),
            "exclusion_categories": audit.get("exclusion_categories")
            or {
                "A_geography": int(audit.get("rejected_stage_1_geography", 0)),
                "B_age": int(audit.get("rejected_stage_2_age", 0)),
                "C_dates": int(audit.get("rejected_stage_3_dates", 0)),
                "D_data_integrity_quality": int(audit.get("rejected_stage_4_quality", 0)),
                "E_other_methodological": 0,
            },
        }
    elif ev_rec:
        rec = {
            "raw_rows": int(ev_rec.get("raw_rows", records_read)),
            "rejected_stage_1_geography": int(ev_rec.get("rejected_stage_1_geography", 0)),
            "after_munic_res": int(ev_rec.get("after_munic_res_filter", records_processed)),
            "rejected_stage_2_age": int(ev_rec.get("rejected_stage_2_age", 0)),
            "after_age_0_17": int(ev_rec.get("after_age_0_17_filter", records_processed)),
            "rejected_stage_3_dates": int(ev_rec.get("rejected_stage_3_dates", 0)),
            "after_date_validation": int(ev_rec.get("after_date_validation", records_processed)),
            "rejected_stage_4_quality": int(ev_rec.get("rejected_stage_4_quality", 0)),
            "final_validated": int(ev_rec.get("final_validated_rows", ev_rec.get("after_date_validation", records_processed))),
            "rejected_target_municipality": int(ev_rec.get("rejected_target_municipality", 0)),
            "unique_rejected_records": int(ev_rec.get("rejected_rows", max(0, records_read - records_processed))),
            "multiple_rejection_records_target": int(ev_rec.get("multiple_rejection_records_target", 0)),
            "reconciliation_balanced": bool(ev_rec.get("reconciliation_balanced", True)),
            "exclusion_categories": ev_rec.get("exclusion_categories")
            or {
                "A_geography": int(ev_rec.get("rejected_stage_1_geography", 0)),
                "B_age": int(ev_rec.get("rejected_stage_2_age", 0)),
                "C_dates": int(ev_rec.get("rejected_stage_3_dates", 0)),
                "D_data_integrity_quality": int(ev_rec.get("rejected_stage_4_quality", 0)),
                "E_other_methodological": 0,
            },
        }
    else:
        rejected_path = ((event.get("output_locations") or {}).get("rejected") or {}).get("csv")
        rej_summary = _summarize_rejected_csv(rejected_path)
        if rej_summary is not None:
            s1 = rej_summary["rejected_stage_1_geography"]
            s2 = rej_summary["rejected_stage_2_age"]
            s3 = rej_summary["rejected_stage_3_dates"]
            after_munic = records_processed + s2 + s3
            after_age = records_processed + s3
            balanced = (
                records_read == after_munic + s1
                and after_munic == after_age + s2
                and after_age == records_processed + s3
                and records_read == records_processed + rej_summary["total_rejected"]
            )
            rec = {
                "raw_rows": records_read,
                "rejected_stage_1_geography": s1,
                "after_munic_res": after_munic,
                "rejected_stage_2_age": s2,
                "after_age_0_17": after_age,
                "rejected_stage_3_dates": s3,
                "final_validated": records_processed,
                "rejected_target_municipality": s2 + s3,
                "unique_rejected_records": rej_summary["total_rejected"],
                "multiple_rejection_records_target": 0,
                "reconciliation_balanced": balanced,
            }
        else:
            rec = {
                "raw_rows": records_read,
                "rejected_stage_1_geography": 0,
                "after_munic_res": records_processed,
                "rejected_stage_2_age": 0,
                "after_age_0_17": records_processed,
                "rejected_stage_3_dates": 0,
                "final_validated": records_processed,
                "rejected_target_municipality": 0,
                "unique_rejected_records": max(0, records_read - records_processed),
                "multiple_rejection_records_target": 0,
                "reconciliation_balanced": True,
            }

    comp = str(event.get("competency", "unknown"))
    src_name = Path(source_file).name if source_file else "pilot.dbc"
    lock_note_en = (
        "Mode 3 stays locked until full-extraction phase authorization."
        if mode3_locked
        else "Mode 3 unlocked for authorized full extraction."
    )
    lock_note_pt = (
        "Modo 3 permanece bloqueado até autorização da etapa completa."
        if mode3_locked
        else "Modo 3 liberado para extração completa autorizada."
    )
    approval_en = "approved after human review" if pilot_approved else "executed and awaiting human sign-off"
    approval_pt = "homologado após revisão humana" if pilot_approved else "executado e aguardando homologação humana"

    coverage_rep = build_coverage_matrix(
        config_path=config_path,
        uf=str(event.get("uf") or src_meta["uf"]).upper(),
        check_remote=False,
        write_artifacts=False,
    )

    snapshot_payload = {
        "execution_id": str(event.get("execution_id", "")),
        "timestamp": str(event.get("timestamp", "")),
        "pipeline_version": str(event.get("pipeline_version", "1.1.0")),
        "rules_version": str(event.get("rules_version", "2024.1-pilot-verified")),
        "competency": comp,
        "uf": str(event.get("uf") or src_meta["uf"]).upper(),
        "source_file": source_file,
        "source_url": event.get("source_url") or src_meta["source_url"],
        "size_bytes": int(event.get("size_bytes") or src_meta["size_bytes"]),
        "sha256": str(event.get("source_sha256") or src_meta["sha256"]),
        "decompression_ok": bool(event.get("decompression_ok", True)),
        "validation_status": str(event.get("validation_status", "UNKNOWN")),
        "pilot_approved": pilot_approved,
        "mode3_locked": mode3_locked,
        "records_read": rec["raw_rows"],
        "after_munic_res": rec["after_munic_res"],
        "records_processed": rec["final_validated"],
        "rejected_rows": rec["unique_rejected_records"],
        "reconciliation": rec,
        "coverage_summary": {
            "period": coverage_rep["period"],
            "total_competencies": coverage_rep["total_competencies"],
            "full_series_complete": coverage_rep["full_series_complete"],
            "counts": coverage_rep["counts"],
            "validated_competencies": coverage_rep["validated_competencies"],
        },
        "age_strata": distributions["age_strata"],
        "icd10_groups": distributions["icd10_groups"],
        "pilot_baseline_2024_01": pilot_baseline,
        "epidemiological_analytics": epidemio_analytics,
        "annual_analytics": annual_analytics,
        "historical_analytics": historical_analytics,
        "warehouse_summary": warehouse_summary,
        "noteEn": (
            f"12-month cohort {annual_uf} {annual_year} ({annual_analytics['months_validated']}/12 months validated) · "
            f"Latest run {src_name} ({comp}) {approval_en}. {lock_note_en}"
        ),
        "notePt": (
            f"Coorte anual 12 meses {annual_uf} {annual_year} ({annual_analytics['months_validated']}/12 meses validados) · "
            f"Última execução {src_name} ({comp}) {approval_pt}. {lock_note_pt}"
        ),
    }
    pub = apply_public_privacy_filter(snapshot_payload)
    leaks = find_global_snapshot_leaks(pub)
    if leaks:
        raise PermissionError(f"PRIVACY_SHIELD_BARRIER blocked dashboard snapshot sync ({len(leaks)} leak(s)): {leaks[:5]}")
    return pub


def _format_js_snapshot_block(snapshot: Dict[str, Any]) -> str:
    """Format snapshot JSON indented to match the surrounding inline <script> block."""
    raw_json = json.dumps(snapshot, indent=2, ensure_ascii=False)
    indented = "\n".join(f"    {line}" if idx > 0 else line for idx, line in enumerate(raw_json.splitlines()))
    return f"    {SNAPSHOT_START_MARKER}\n    const DEFAULT_HARNESS_SNAPSHOT = {indented};\n    {SNAPSHOT_END_MARKER}"


def update_dashboard_html_snapshot(
    snapshot: Dict[str, Any],
    html_paths: Iterable[Path] = (Path("index.html"),),
) -> List[str]:
    """Update `DEFAULT_HARNESS_SNAPSHOT` in each existing HTML file cleanly."""
    replacement = _format_js_snapshot_block(snapshot)
    marker_pattern = re.compile(
        rf"[ \t]*{re.escape(SNAPSHOT_START_MARKER)}.*?{re.escape(SNAPSHOT_END_MARKER)}",
        re.DOTALL,
    )
    fallback_pattern = re.compile(
        r"[ \t]*const DEFAULT_HARNESS_SNAPSHOT = \{.*?\n[ \t]*\};",
        re.DOTALL,
    )

    updated: List[str] = []
    for candidate in html_paths:
        path = Path(candidate)
        if not path.exists() or not path.is_file():
            continue
        content = path.read_text(encoding="utf-8")
        if SNAPSHOT_START_MARKER in content and SNAPSHOT_END_MARKER in content:
            new_content, count = marker_pattern.subn(lambda _: replacement, content, count=1)
        else:
            new_content, count = fallback_pattern.subn(lambda _: replacement, content, count=1)
        if count != 1:
            raise ValueError(f"Could not locate DEFAULT_HARNESS_SNAPSHOT block in {path}")
        path.write_text(new_content, encoding="utf-8", newline="\n")
        updated.append(str(path))
    return updated


def sync_dashboard_from_latest(
    config_path: Path = Path("config/project_config.yaml"),
    logs_dir: Path = Path("logs"),
    html_paths: Iterable[Path] = (Path("index.html"),),
    event: Optional[Dict[str, Any]] = None,
    audit: Optional[Dict[str, Any]] = None,
    validated_df: Optional[pd.DataFrame] = None,
) -> Dict[str, Any]:
    """Build snapshot from latest execution (or provided event) and update HTML dashboards."""
    snapshot = build_dashboard_snapshot(
        config_path=config_path,
        logs_dir=logs_dir,
        event=event,
        audit=audit,
        validated_df=validated_df,
    )
    updated_files = update_dashboard_html_snapshot(snapshot, html_paths=html_paths)
    return {"snapshot": snapshot, "updated_files": updated_files}
