"""Barreira 5 (MENU_ESPECIAL_GATE_BARRIER): Human-in-the-loop 'Revisar e Prosseguir' gate between Layer A Bronze and Layer B Studies."""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Callable, Dict, Optional
import uuid

import pandas as pd

from core.bronze import load_bronze_parquet
from core.contracts import (
    VALID_STUDY_PATHS,
    GateDecisionReceipt,
    StudyProtocolSpec,
    enforce_pediatric_envelope,
)
from core.duckdb_engine import summarize_bronze_parquet

VALID_GATE_ACTIONS = ("REVIEW_AND_PROCEED", "ABORT_AFTER_REVIEW")
StudyRunner = Callable[[pd.DataFrame, StudyProtocolSpec, Path], Dict[str, Any]]


def _append_gate_history(logs_dir: Path, receipt: GateDecisionReceipt) -> Path:
    logs_dir.mkdir(parents=True, exist_ok=True)
    history_path = logs_dir / "menu_especial_gate_history.jsonl"
    with history_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(receipt.to_dict(), ensure_ascii=False) + "\n")
    return history_path


def read_gate_history(logs_dir: Path | str = Path("logs")) -> list[Dict[str, Any]]:
    """Read immutable Menu Especial decision history from JSONL."""
    history_path = Path(logs_dir) / "menu_especial_gate_history.jsonl"
    if not history_path.exists():
        return []
    records: list[Dict[str, Any]] = []
    for line in history_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records


def prepare_menu_especial_preview(
    bronze_parquet_path: Path | str,
    spec: StudyProtocolSpec,
    output_base_dir: Path | str = Path("data/studies"),
) -> Dict[str, Any]:
    """Inspect Neutral Bronze + Barreira 1 (0–17) envelope without executing clinical filters."""
    bronze_df, bronze_receipt = load_bronze_parquet(bronze_parquet_path)
    duck_summary = summarize_bronze_parquet(bronze_parquet_path)
    pediatric_df, _, env_stats = enforce_pediatric_envelope(bronze_df)

    if spec.municipality_filter and "MUNIC_RES" in pediatric_df.columns:
        in_munic_0_17 = int(
            (pediatric_df["MUNIC_RES"].astype(str).str.strip() == str(spec.municipality_filter).strip()).sum()
        )
    else:
        in_munic_0_17 = int(len(pediatric_df))

    target_dir = (Path(output_base_dir) / spec.study_id).as_posix()
    return {
        "gate_state": "AWAITING_PROTOCOL_REVIEW",
        "study": spec.to_dict(),
        "bronze_summary": {
            "parquet_path": Path(bronze_parquet_path).as_posix(),
            "sha256": bronze_receipt.source_sha256 if bronze_receipt else "",
            "competency": bronze_receipt.competency if bronze_receipt else "",
            "uf": bronze_receipt.uf if bronze_receipt else "",
            "duckdb_check": duck_summary,
        },
        "pediatric_envelope_preview": {
            **env_stats,
            "target_territory_0_17_rows": in_munic_0_17,
        },
        "isolation_contract": {
            "shared_bronze_input": True,
            "isolated_output_namespace": target_dir,
            "mixes_denominators_with_other_studies": False,
        },
        "available_actions": list(VALID_GATE_ACTIONS),
    }


def execute_menu_especial_gate(
    bronze_parquet_path: Path | str,
    spec: StudyProtocolSpec,
    action: str,
    reviewer_note: str,
    runner: Optional[StudyRunner] = None,
    logs_dir: Path | str = Path("logs"),
    output_base_dir: Path | str = Path("data/studies"),
) -> GateDecisionReceipt:
    """MENU_ESPECIAL_GATE_BARRIER: Execute REVIEW_AND_PROCEED or clean ABORT_AFTER_REVIEW before Layer B runs."""
    normalized_action = str(action).strip().upper()
    if normalized_action not in VALID_GATE_ACTIONS:
        raise ValueError(f"Unsupported Menu Especial gate action '{action}'. Must be one of {VALID_GATE_ACTIONS}")
    if spec.study_id not in VALID_STUDY_PATHS:
        raise ValueError(f"Invalid study_id '{spec.study_id}'")
    if not str(reviewer_note).strip():
        raise ValueError("MENU_ESPECIAL_GATE_BARRIER requires a non-empty reviewer_note for auditability.")

    output_dir = Path(output_base_dir) / spec.study_id
    if output_dir.name != spec.study_id:
        raise PermissionError("Isolation violation: output directory must equal isolated study_id namespace.")

    bronze_df, bronze_receipt = load_bronze_parquet(bronze_parquet_path)
    pediatric_df, _, env_stats = enforce_pediatric_envelope(bronze_df)

    gate_id = f"gate-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:6]}"
    now_utc = datetime.now(timezone.utc).isoformat(timespec="seconds")
    sha = bronze_receipt.source_sha256 if bronze_receipt else ""

    if normalized_action == "ABORT_AFTER_REVIEW":
        receipt = GateDecisionReceipt(
            gate_execution_id=gate_id,
            timestamp_utc=now_utc,
            study_id=spec.study_id,
            action=normalized_action,
            reviewer_note=reviewer_note.strip(),
            bronze_parquet_path=Path(bronze_parquet_path).as_posix(),
            bronze_sha256=sha,
            raw_bronze_rows=env_stats["input_rows"],
            eligible_0_17_rows=env_stats["pediatric_0_17_rows"],
            rejected_adults_and_invalid_age=env_stats["rejected_adults_or_invalid_age"],
            rejected_adults_18_plus=env_stats.get("rejected_adults_18_plus", 0),
            rejected_invalid_age=env_stats.get("rejected_invalid_age", 0),
            rejected_unknown_age=env_stats.get("rejected_unknown_age", 0),
            output_namespace=output_dir.as_posix(),
            proceeded=False,
            summary={"status": "ABORTED_CLEANLY", "writes_performed": 0},
        )
        _append_gate_history(Path(logs_dir), receipt)
        return receipt

    if runner is None:
        raise ValueError("REVIEW_AND_PROCEED requires an isolated StudyRunner callable.")

    output_dir.mkdir(parents=True, exist_ok=True)
    study_summary = runner(pediatric_df, spec, output_dir)
    receipt = GateDecisionReceipt(
        gate_execution_id=gate_id,
        timestamp_utc=now_utc,
        study_id=spec.study_id,
        action=normalized_action,
        reviewer_note=reviewer_note.strip(),
        bronze_parquet_path=Path(bronze_parquet_path).as_posix(),
        bronze_sha256=sha,
        raw_bronze_rows=env_stats["input_rows"],
        eligible_0_17_rows=env_stats["pediatric_0_17_rows"],
        rejected_adults_and_invalid_age=env_stats["rejected_adults_or_invalid_age"],
        rejected_adults_18_plus=env_stats.get("rejected_adults_18_plus", 0),
        rejected_invalid_age=env_stats.get("rejected_invalid_age", 0),
        rejected_unknown_age=env_stats.get("rejected_unknown_age", 0),
        output_namespace=output_dir.as_posix(),
        proceeded=True,
        summary=study_summary,
    )
    _append_gate_history(Path(logs_dir), receipt)
    return receipt
