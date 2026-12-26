"""Vectorized DuckDB OLAP query engine over neutral Bronze and study Parquet datasets."""

from pathlib import Path
from typing import Any, Dict, List

import duckdb


def _escaped_parquet_path(parquet_path: Path | str) -> str:
    return Path(parquet_path).as_posix().replace("'", "''")


def query_parquet(parquet_path: Path | str, sql_select: str) -> List[Dict[str, Any]]:
    """Execute a read-only SQL SELECT referencing placeholder `{tbl}` against a Parquet file."""
    escaped = _escaped_parquet_path(parquet_path)
    con = duckdb.connect(":memory:")
    try:
        con.execute("PRAGMA threads=4")
        query = sql_select.replace("{tbl}", f"read_parquet('{escaped}')")
        rel = con.execute(query)
        cols = [desc[0] for desc in rel.description]
        rows = rel.fetchall()
        return [dict(zip(cols, row)) for row in rows]
    finally:
        con.close()


def summarize_bronze_parquet(parquet_path: Path | str) -> Dict[str, Any]:
    """Compute neutral age-0–17 & territorial summary directly from Bronze Parquet using DuckDB."""
    escaped = _escaped_parquet_path(parquet_path)
    con = duckdb.connect(":memory:")
    try:
        con.execute("PRAGMA threads=4")
        row = con.execute(
            f"""
            SELECT
                COUNT(*) AS total_raw_rows,
                COUNT(DISTINCT MUNIC_RES) AS distinct_munic_res,
                SUM(
                    CASE
                        WHEN TRY_CAST(COD_IDADE AS INTEGER) = 2 THEN 1
                        WHEN TRY_CAST(COD_IDADE AS INTEGER) = 3
                             AND TRY_CAST(IDADE AS INTEGER) BETWEEN 0 AND 215 THEN 1
                        WHEN TRY_CAST(COD_IDADE AS INTEGER) = 4
                             AND TRY_CAST(IDADE AS INTEGER) BETWEEN 0 AND 17 THEN 1
                        ELSE 0
                    END
                ) AS estimated_pediatric_0_17_rows,
                SUM(CASE WHEN TRIM(CAST(MUNIC_RES AS VARCHAR)) = '314330' THEN 1 ELSE 0 END) AS montes_claros_rows
            FROM read_parquet('{escaped}')
            """
        ).fetchone()
        return {
            "engine": f"duckdb-{duckdb.__version__}",
            "bronze_parquet": Path(parquet_path).as_posix(),
            "total_raw_rows": int(row[0] or 0),
            "distinct_munic_res": int(row[1] or 0),
            "estimated_pediatric_0_17_rows": int(row[2] or 0),
            "montes_claros_rows": int(row[3] or 0),
        }
    finally:
        con.close()
