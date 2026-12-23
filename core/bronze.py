"""Neutral Bronze ingestion writer/loader (Layer A) preserving raw records before any study filter."""

from dataclasses import fields
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from acquisition.services.integrity_checker import compute_sha256, validate_dbc_file
from core.contracts import BronzeIngestionReceipt, enforce_pediatric_envelope, validate_bronze_schema
from core.dbc_adapter import read_dbc_neutral

BRONZE_SERIES_COLUMNS: tuple[str, ...] = (
    "N_AIH",
    "MUNIC_RES",
    "MUNIC_MOV",
    "COD_IDADE",
    "IDADE",
    "IDADE_ANOS",
    "FAIXA_ETARIA",
    "SEXO",
    "RACA_COR",
    "DT_INTER",
    "DT_SAIDA",
    "DIAG_PRINC",
    *[f"DIAGSEC{i}" for i in range(1, 10)],
    *[f"TPDISEC{i}" for i in range(1, 10)],
    "IDENT",
    "DIAS_PERM",
    "VAL_TOT",
    "MORTE",
    "CID_MORTE",
    "MARCA_UTI",
    "UTI_MES_TO",
    "VAL_UTI",
    "PROC_REA",
    "CAR_INT",
    "ESPEC",
    "CNES",
    "ANO_CMPT",
    "MES_CMPT",
    "_bronze_source_file",
    "_bronze_sha256",
    "_bronze_competency",
    "_bronze_uf",
    "_bronze_ingested_at",
)


def infer_competency_and_uf_from_filename(dbc_path: Path, default_uf: str = "MG") -> tuple[str, str]:
    """Infer YYYY-MM competency and UF from DATASUS RD<UF><YY><MM>.dbc filename."""
    stem = dbc_path.stem.upper()
    m = re.match(r"^RD([A-Z]{2})(\d{2})(\d{2})$", stem)
    if not m:
        return default_uf.upper(), "2024-01"
    uf = m.group(1)
    yy = int(m.group(2))
    mm = int(m.group(3))
    year = 2000 + yy if yy <= 79 else 1900 + yy
    return uf, f"{year:04d}-{mm:02d}"


def ingest_dbc_to_neutral_bronze(
    dbc_path: Path | str,
    bronze_dir: Path | str = Path("data/bronze"),
    competency: Optional[str] = None,
    uf: Optional[str] = None,
    overwrite: bool = False,
) -> BronzeIngestionReceipt:
    """Ingest a DATASUS .dbc into study-agnostic Bronze Parquet with SHA-256 lineage metadata."""
    source = Path(dbc_path)
    integrity = validate_dbc_file(source, verify_decompress=True)
    if not integrity.valid:
        raise ValueError(integrity.error or f"DBC validation failed: {source}")

    inferred_uf, inferred_comp = infer_competency_and_uf_from_filename(source)
    resolved_uf = (uf or inferred_uf).upper()
    resolved_comp = competency or inferred_comp

    out_dir = Path(bronze_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = out_dir / f"{source.stem.upper()}_bronze.parquet"
    meta_path = out_dir / f"{source.stem.upper()}_bronze.meta.json"

    if parquet_path.exists() and meta_path.exists() and not overwrite:
        existing = json.loads(meta_path.read_text(encoding="utf-8"))
        if existing.get("source_sha256") == integrity.sha256:
            return BronzeIngestionReceipt(**existing)

    raw_df = read_dbc_neutral(source)
    ingested_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    bronze_df = raw_df.copy()
    bronze_df["_bronze_source_file"] = source.name
    bronze_df["_bronze_sha256"] = integrity.sha256
    bronze_df["_bronze_competency"] = resolved_comp
    bronze_df["_bronze_uf"] = resolved_uf
    bronze_df["_bronze_ingested_at"] = ingested_at

    bronze_df = validate_bronze_schema(bronze_df)
    bronze_df.to_parquet(parquet_path, index=False)

    receipt = BronzeIngestionReceipt(
        bronze_parquet_path=parquet_path.as_posix(),
        meta_json_path=meta_path.as_posix(),
        source_dbc_path=source.as_posix(),
        source_sha256=integrity.sha256,
        source_size_bytes=integrity.size_bytes,
        uf=resolved_uf,
        competency=resolved_comp,
        raw_row_count=int(len(bronze_df)),
        column_count=int(len(bronze_df.columns)),
        ingested_at_utc=ingested_at,
        schema_validated=True,
    )
    meta_path.write_text(json.dumps(receipt.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
    return receipt


def load_bronze_parquet(bronze_parquet_path: Path | str) -> tuple[pd.DataFrame, Optional[BronzeIngestionReceipt]]:
    """Load and validate an existing Bronze Parquet + optional sidecar receipt."""
    pq_path = Path(bronze_parquet_path)
    if not pq_path.exists():
        raise FileNotFoundError(f"Bronze Parquet not found: {pq_path}")
    df = pd.read_parquet(pq_path)
    df = validate_bronze_schema(df)

    meta_candidate = Path(str(pq_path).replace(".parquet", ".meta.json"))
    receipt: Optional[BronzeIngestionReceipt] = None
    if meta_candidate.exists():
        raw_meta = json.loads(meta_candidate.read_text(encoding="utf-8"))
        valid_keys = {f.name for f in fields(BronzeIngestionReceipt)}
        receipt = BronzeIngestionReceipt(**{k: v for k, v in raw_meta.items() if k in valid_keys})
    elif len(df) > 0:
        sha = str(df["_bronze_sha256"].iloc[0])
        comp = str(df["_bronze_competency"].iloc[0])
        receipt = BronzeIngestionReceipt(
            bronze_parquet_path=pq_path.as_posix(),
            meta_json_path="",
            source_dbc_path=str(df["_bronze_source_file"].iloc[0]),
            source_sha256=sha or compute_sha256(pq_path),
            source_size_bytes=int(pq_path.stat().st_size),
            uf=str(df.get("_bronze_uf", pd.Series(["MG"])).iloc[0]),
            competency=comp,
            raw_row_count=int(len(df)),
            column_count=int(len(df.columns)),
            ingested_at_utc=str(df.get("_bronze_ingested_at", pd.Series([""])).iloc[0]),
            schema_validated=True,
        )
    return df, receipt


def discover_raw_dbc_series(
    raw_dir: Path | str = Path("data/raw/sihsus"),
    uf: str = "MG",
    start_year: int = 2015,
    end_year: int = 2025,
) -> List[Path]:
    """Locate existing RD<UF><YY><MM>.dbc files across [start_year..end_year] without downloading/copying."""
    base = Path(raw_dir)
    if not base.exists():
        return []
    target_uf = uf.strip().upper()
    matched: Dict[str, Path] = {}
    for candidate in sorted(base.iterdir()):
        if not candidate.is_file() or candidate.suffix.lower() != ".dbc":
            continue
        m = re.match(rf"^RD{re.escape(target_uf)}(\d{{2}})(\d{{2}})$", candidate.stem.upper())
        if not m:
            continue
        yy = int(m.group(1))
        mm = int(m.group(2))
        year = 2000 + yy if yy <= 79 else 1900 + yy
        if start_year <= year <= end_year and 1 <= mm <= 12:
            matched[f"{year:04d}-{mm:02d}"] = candidate
    return [matched[k] for k in sorted(matched.keys())]


def ingest_repository_series_to_bronze(
    raw_dir: Path | str = Path("data/raw/sihsus"),
    uf: str = "MG",
    start_year: int = 2015,
    end_year: int = 2025,
    bronze_dir: Path | str = Path("data/bronze"),
    overwrite: bool = False,
    verify_decompress: bool = False,
) -> BronzeIngestionReceipt:
    """Stream existing multi-month .dbc repository into a single shared 0–17 Neutral Bronze Parquet.

    Zero raw DBC duplication or extra downloads: scans `raw_dir` once, applies Barreira 1
    (PEDIATRIC_ENVELOPE_0_17) while preserving all municipalities and ICD-10 codes so Studies
    A (Mental Health), B (Scorpionism), and C (COVID-19) run from one unified Bronze base.
    """
    target_uf = uf.strip().upper()
    dbc_files = discover_raw_dbc_series(raw_dir=raw_dir, uf=target_uf, start_year=start_year, end_year=end_year)
    if not dbc_files:
        raise FileNotFoundError(
            f"No RD{target_uf}YYMM.dbc files found in {raw_dir} for {start_year}–{end_year}."
        )

    out_dir = Path(bronze_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"RD{target_uf}_{start_year}_{end_year}_pediatric_bronze"
    parquet_path = out_dir / f"{stem}.parquet"
    meta_path = out_dir / f"{stem}.meta.json"

    series_fingerprint_src = "|".join(f"{p.name}:{p.stat().st_size}" for p in dbc_files)
    series_sha = hashlib.sha256(series_fingerprint_src.encode("utf-8")).hexdigest()

    if parquet_path.exists() and meta_path.exists() and not overwrite:
        raw_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if raw_meta.get("source_sha256") == series_sha:
            valid_keys = {f.name for f in fields(BronzeIngestionReceipt)}
            return BronzeIngestionReceipt(**{k: v for k, v in raw_meta.items() if k in valid_keys})

    writer: Optional[pq.ParquetWriter] = None
    arrow_schema = pa.schema(
        [
            (col, pa.float64() if col == "IDADE_ANOS" else pa.string())
            for col in BRONZE_SERIES_COLUMNS
        ]
    )

    total_raw_rows = 0
    total_ped_rows = 0
    total_rejected_adults = 0
    total_rejected_adults_18_plus = 0
    total_rejected_invalid_age = 0
    total_rejected_unknown_age = 0
    per_file_stats: List[Dict[str, Any]] = []
    ingested_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    try:
        for dbc_path in dbc_files:
            integrity = validate_dbc_file(dbc_path, verify_decompress=verify_decompress)
            if not integrity.valid:
                raise ValueError(integrity.error or f"Invalid DBC in repository: {dbc_path}")

            file_uf, file_comp = infer_competency_and_uf_from_filename(dbc_path, default_uf=target_uf)
            raw_df = read_dbc_neutral(dbc_path)
            total_raw_rows += int(len(raw_df))

            raw_df["_bronze_source_file"] = dbc_path.name
            raw_df["_bronze_sha256"] = integrity.sha256
            raw_df["_bronze_competency"] = file_comp
            raw_df["_bronze_uf"] = file_uf
            raw_df["_bronze_ingested_at"] = ingested_at

            raw_df = validate_bronze_schema(raw_df)
            ped_df, _, env_stats = enforce_pediatric_envelope(raw_df)
            total_ped_rows += int(env_stats["pediatric_0_17_rows"])
            total_rejected_adults += int(env_stats["rejected_adults_or_invalid_age"])
            total_rejected_adults_18_plus += int(env_stats.get("rejected_adults_18_plus", 0))
            total_rejected_invalid_age += int(env_stats.get("rejected_invalid_age", 0))
            total_rejected_unknown_age += int(env_stats.get("rejected_unknown_age", 0))

            for col in BRONZE_SERIES_COLUMNS:
                if col not in ped_df.columns:
                    ped_df[col] = ""
            out_chunk = ped_df[list(BRONZE_SERIES_COLUMNS)].copy()
            for col in BRONZE_SERIES_COLUMNS:
                if col == "IDADE_ANOS":
                    out_chunk[col] = pd.to_numeric(out_chunk[col], errors="coerce").astype("float64")
                else:
                    out_chunk[col] = out_chunk[col].fillna("").astype(str)

            table = pa.Table.from_pandas(out_chunk, schema=arrow_schema, preserve_index=False)
            if writer is None:
                writer = pq.ParquetWriter(parquet_path, arrow_schema, compression="snappy")
            writer.write_table(table)

            per_file_stats.append(
                {
                    "competency": file_comp,
                    "file": dbc_path.name,
                    "sha256": integrity.sha256,
                    "raw_rows": int(env_stats["input_rows"]),
                    "pediatric_0_17_rows": int(env_stats["pediatric_0_17_rows"]),
                    "rejected_18_plus_or_invalid": int(env_stats["rejected_adults_or_invalid_age"]),
                    "rejected_adults_18_plus": int(env_stats.get("rejected_adults_18_plus", 0)),
                    "rejected_invalid_age": int(env_stats.get("rejected_invalid_age", 0)),
                    "rejected_unknown_age": int(env_stats.get("rejected_unknown_age", 0)),
                }
            )
    finally:
        if writer is not None:
            writer.close()

    total_dbc_bytes = sum(p.stat().st_size for p in dbc_files)
    receipt = BronzeIngestionReceipt(
        bronze_parquet_path=parquet_path.as_posix(),
        meta_json_path=meta_path.as_posix(),
        source_dbc_path=Path(raw_dir).as_posix(),
        source_sha256=series_sha,
        source_size_bytes=int(total_dbc_bytes),
        uf=target_uf,
        competency=f"{start_year}-{end_year}",
        raw_row_count=total_ped_rows,
        column_count=len(BRONZE_SERIES_COLUMNS),
        ingested_at_utc=ingested_at,
        schema_validated=True,
        series_summary={
            "reused_single_raw_repository": Path(raw_dir).as_posix(),
            "zero_extra_downloads": True,
            "files_scanned": len(dbc_files),
            "raw_rows_scanned": total_raw_rows,
            "pediatric_0_17_retained": total_ped_rows,
            "rejected_adults_or_invalid_age": total_rejected_adults,
            "rejected_adults_18_plus": total_rejected_adults_18_plus,
            "rejected_invalid_age": total_rejected_invalid_age,
            "rejected_unknown_age": total_rejected_unknown_age,
            "supports_all_studies": ["study_a_pediatric_mh", "study_b_scorpionism", "study_c_covid19"],
            "per_file_receipts": per_file_stats,
        },
    )
    meta_path.write_text(json.dumps(receipt.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
    return receipt
