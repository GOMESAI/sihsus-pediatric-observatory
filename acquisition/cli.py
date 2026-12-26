"""PowerShell / Terminal CLI entry point for the Health Data Acquisition Manager.

Invokes the exact same backend services in `acquisition.services` as the local GUI.

Examples:
    python -m acquisition.cli import-dbc --file C:\\caminho\\RDMG2401.dbc --competency 2024-01
    python -m acquisition.cli check-remote --uf MG --year 2024 --month 1
    python -m acquisition.cli download-pilot --uf MG --year 2024 --month 1
    python -m acquisition.cli run-pilot --file data/raw/sihsus/RDMG2401.dbc --competency 2024-01
    python -m acquisition.cli history
"""

import argparse
import json
import sys
from pathlib import Path

from acquisition.services.acquisition_service import (
    MODE_MANUAL,
    MODE_PILOT_DOWNLOAD,
    check_remote_availability,
    download_pilot_competency,
    run_annual_cohort_extraction,
    run_full_extraction,
    run_pilot_extraction,
)
from acquisition.services.coverage_checker import build_coverage_matrix
from acquisition.services.dashboard_sync import sync_dashboard_from_latest
from acquisition.services.file_manager import (
    find_interrupted_executions,
    import_manual_dbc,
    list_raw_dbc_files,
    read_execution_history,
)
from acquisition.services.security_guard import (
    audit_repository_security,
    generate_project_integrity_manifest,
    record_security_events,
)
from src.annual_analytics import load_annual_analytics_from_disk
from src.epidemiological_analytics import analyze_clinical_plausibility, export_plausibility_audit_artifacts
from src.extract_pilot import load_config
from src.sql_warehouse import build_sql_warehouse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="acquisition.cli",
        description="HEALTH DATA ACQUISITION MANAGER — Terminal Interface",
    )
    parser.add_argument("--config", default="config/project_config.yaml", help="Path to YAML config")
    sub = parser.add_subparsers(dest="command", required=True)

    p_imp = sub.add_parser("import-dbc", help="Mode 1: Validate and import a local .dbc file")
    p_imp.add_argument("--file", required=True, help="Local path to .dbc file")
    p_imp.add_argument("--competency", default="unknown", help="Competency label (e.g. 2024-01)")

    p_chk = sub.add_parser("check-remote", help="Check availability of ONE competency on DATASUS")
    p_chk.add_argument("--uf", default="MG", help="2-letter UF code (default: MG)")
    p_chk.add_argument("--year", type=int, required=True, help="4-digit year (e.g. 2024)")
    p_chk.add_argument("--month", type=int, required=True, help="Month 1..12")

    p_dl = sub.add_parser("download-pilot", help="Mode 2: Download ONE selected competency .dbc")
    p_dl.add_argument("--uf", default="MG", help="2-letter UF code (default: MG)")
    p_dl.add_argument("--year", type=int, required=True, help="4-digit year (e.g. 2024)")
    p_dl.add_argument("--month", type=int, required=True, help="Month 1..12")

    p_run = sub.add_parser("run-pilot", help="Extract, transform, validate & report ONE pilot .dbc")
    p_run.add_argument("--file", required=True, help="Path to .dbc inside data/raw/sihsus/")
    p_run.add_argument("--competency", required=True, help="Competency label (e.g. 2024-01)")
    p_run.add_argument("--mode", default=MODE_MANUAL, choices=[MODE_MANUAL, MODE_PILOT_DOWNLOAD])
    p_run.add_argument("--formats", nargs="+", default=["csv", "parquet"], help="Output formats")
    p_run.add_argument(
        "--no-sync-dashboard",
        action="store_true",
        help="Skip auto-updating DEFAULT_HARNESS_SNAPSHOT in index.html",
    )
    p_run.add_argument(
        "--prevent-duplicate",
        action="store_true",
        help="Abort if identical SHA-256 + competency + pipeline_version already succeeded",
    )

    p_sync = sub.add_parser(
        "sync-dashboard",
        help="Update DEFAULT_HARNESS_SNAPSHOT in HTML dashboards from latest execution log",
    )
    p_sync.add_argument(
        "--html",
        nargs="+",
        default=["index.html"],
        help="Dashboard HTML files to update",
    )

    sub.add_parser("list-raw", help="List .dbc files currently stored in data/raw/sihsus/")
    sub.add_parser("history", help="Show execution history from logs/execution_history.jsonl")
    sub.add_parser("interrupted", help="List any manifests left in RUNNING state")
    p_cov = sub.add_parser("coverage-matrix", help="Audit 2015–2025 monthly competency coverage matrix")
    p_cov.add_argument("--uf", default="MG", help="2-letter UF code (default: MG)")
    p_cov.add_argument("--remote", action="store_true", help="Also query DATASUS FTP directory listing (no file download)")
    sub.add_parser("security-audit", help="Run defensive prompt-injection, secret & exfiltration audit")
    sub.add_parser("build-manifest", help="Generate SHA-256 PROJECT_INTEGRITY_MANIFEST.json")
    p_ann = sub.add_parser("run-annual", help="Run controlled 12-month single-year cohort extraction & analytics")
    p_ann.add_argument("--uf", default="MG", help="2-letter UF code (default: MG)")
    p_ann.add_argument("--year", type=int, default=2024, help="4-digit reference year (default: 2024)")
    p_ann.add_argument("--download-missing", action="store_true", help="Download missing months of the selected year from DATASUS FTP")
    p_ann.add_argument("--force", action="store_true", help="Reprocess even if competency already passed in logs")
    p_ann.add_argument("--no-sync-dashboard", action="store_true", help="Skip HTML dashboard sync")

    p_ann_rep = sub.add_parser("annual-summary", help="Print JSON summary of validated months & highlights for a year")
    p_ann_rep.add_argument("--uf", default="MG")
    p_ann_rep.add_argument("--year", type=int, default=2024)

    p_plaus = sub.add_parser(
        "audit-plausibility",
        help="Audit clinical-age plausibility alerts and export local CSV / sanitized Markdown",
    )
    p_plaus.add_argument("--uf", default="MG", help="2-letter UF code (default: MG)")
    p_plaus.add_argument("--year", type=int, default=2024, help="4-digit reference year (default: 2024)")
    p_plaus.add_argument("--competency", default=None, help="Optional competency filter (e.g. 2024-09)")
    p_plaus.add_argument(
        "--flag",
        default="ALL",
        choices=["ALL", "AGE_CLINICAL_ANOMALY", "AGE_REVIEW_REQUIRED"],
        help="Optional plausibility flag filter",
    )
    p_plaus.add_argument(
        "--export-local-csv",
        action="store_true",
        help="Write local-only audit CSV inside gitignored data/validated/",
    )
    p_plaus.add_argument(
        "--write-public-md",
        action="store_true",
        help="Write LGPD-sanitized Markdown audit report in docs/",
    )
    p_plaus.add_argument(
        "--historical",
        action="store_true",
        help="Audit consolidated 2015–2025 historical dataset instead of single year",
    )

    p_wh = sub.add_parser(
        "build-warehouse",
        help="Load validated SIH/SUS dataset into SQLite Star Schema, export Power BI tables & reconcile SQL==Python",
    )
    p_wh.add_argument("--uf", default="MG", help="2-letter UF code (default: MG)")
    p_wh.add_argument("--year", type=int, default=2024, help="Single reference year if not --historical")
    p_wh.add_argument("--historical", action="store_true", help="Build warehouse from 2015–2025 consolidated Parquet")
    p_wh.add_argument("--start-year", type=int, default=2015)
    p_wh.add_argument("--end-year", type=int, default=2025)

    p_full = sub.add_parser("full-extract", help="Mode 3: Full 2015–2025 extraction & warehouse integration")
    p_full.add_argument("--uf", default="MG")
    p_full.add_argument("--start-year", type=int, default=2015)
    p_full.add_argument("--end-year", type=int, default=2025)
    p_full.add_argument("--download-missing", action="store_true", help="Download missing months from DATASUS FTP")
    p_full.add_argument("--force", action="store_true", help="Reprocess already-validated months")
    p_full.add_argument("--no-warehouse", action="store_true", help="Skip building SQLite/Power BI warehouse")
    p_full.add_argument("--no-sync-dashboard", action="store_true", help="Skip HTML dashboard sync")
    p_full.add_argument("--confirm", default="", help="Explicit confirmation phrase (AUTHORIZE_FULL_2015_2025)")

    p_bronze = sub.add_parser("bronze-ingest", help="Layer A: Ingest single .dbc OR reuse existing 2015–2025 raw repository into Neutral Bronze")
    p_bronze.add_argument("--dbc", default=None, help="Path to single source .dbc file")
    p_bronze.add_argument("--raw-dir", default=None, help="Existing raw DBC repository folder (reused without copying)")
    p_bronze.add_argument("--scope", default="single", choices=["single", "year", "historical"], help="Repository reuse scope")
    p_bronze.add_argument("--uf", default="MG", help="2-letter UF code (default: MG)")
    p_bronze.add_argument("--year", type=int, default=2024, help="Reference year for --scope year")
    p_bronze.add_argument("--start-year", type=int, default=2015, help="Start year for --scope historical")
    p_bronze.add_argument("--end-year", type=int, default=2025, help="End year for --scope historical")
    p_bronze.add_argument("--bronze-dir", default="data/bronze", help="Output Neutral Bronze directory")
    p_bronze.add_argument("--competency", default=None, help="Optional YYYY-MM override")
    p_bronze.add_argument("--overwrite", action="store_true", help="Overwrite existing Bronze Parquet")

    p_gate = sub.add_parser("gate-review", help="Barreira 5: Menu Especial ('Revisar e Prosseguir') multi-study gate (0–17)")
    p_gate.add_argument("--bronze", required=True, help="Path to Neutral Bronze Parquet")
    p_gate.add_argument(
        "--study",
        required=True,
        choices=["study_a_pediatric_mh", "study_b_scorpionism", "study_c_covid19", "all"],
        help="Target isolated 0–17 study path (or 'all' to run each study in its isolated namespace)",
    )
    p_gate.add_argument(
        "--action",
        default="PREVIEW_ONLY",
        choices=["PREVIEW_ONLY", "REVIEW_AND_PROCEED", "ABORT_AFTER_REVIEW"],
        help="Menu Especial human gate decision",
    )
    p_gate.add_argument("--reviewer-note", default="Interactive CLI inspection before filtering", help="Reviewer rationale logged in gate history")
    p_gate.add_argument("--output-dir", default="data/studies", help="Base isolated study directory")

    p_srv = sub.add_parser("serve-dashboard", help="Serve the local static dashboard with gzip compression (avoids large-file Windows loopback stalls)")
    p_srv.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    p_srv.add_argument("--port", type=int, default=8766, help="Bind port (default: 8766)")
    p_srv.add_argument("--directory", default=".", help="Directory to serve (default: repo root)")

    p_dp = sub.add_parser("export-diary-pdf", help="Audit AUTHOR_DEVELOPMENT_DIARY.md (fail-closed) and export bilingual chronological PDFs (PT-BR & EN companion)")
    p_dp.add_argument("--lang", choices=("pt", "en", "both"), default="both", help="Language edition to export (default: both)")
    p_dp.add_argument("--check", action="store_true", help="Run safety audit only without regenerating PDFs")
    return parser


def _configure_utf8_stdio() -> None:
    """UTF8_IO_BARRIER: ensure Windows console/pipe subprocesses emit UTF-8 without cp1252 failures."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def main() -> int:
    _configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args()
    cfg = load_config(Path(args.config))
    acq_cfg = cfg.get("acquisition", {})
    raw_dir = Path(acq_cfg.get("raw_dir", "data/raw/sihsus"))
    logs_dir = Path(acq_cfg.get("logs_dir", "logs"))

    if args.command == "import-dbc":
        res = import_manual_dbc(Path(args.file), raw_dir, competency=args.competency)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "check-remote":
        res = check_remote_availability(
            args.uf,
            args.year,
            args.month,
            host=acq_cfg.get("official_ftp_host", "ftp.datasus.gov.br"),
            directory=acq_cfg.get("official_ftp_dir", "/dissemin/publicos/SIHSUS/200801_/Dados"),
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("available") else 1

    if args.command == "download-pilot":
        res = download_pilot_competency(
            args.uf,
            args.year,
            args.month,
            raw_dir=raw_dir,
            host=acq_cfg.get("official_ftp_host", "ftp.datasus.gov.br"),
            directory=acq_cfg.get("official_ftp_dir", "/dissemin/publicos/SIHSUS/200801_/Dados"),
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "run-pilot":
        target_htmls = None if args.no_sync_dashboard else (Path("index.html"),)
        res = run_pilot_extraction(
            Path(args.file),
            competency=args.competency,
            mode=args.mode,
            config_path=Path(args.config),
            output_formats=args.formats,
            dashboard_paths=target_htmls,
            prevent_duplicate=args.prevent_duplicate,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["validation"]["status"] != "FAILED" else 1

    if args.command == "sync-dashboard":
        sync_res = sync_dashboard_from_latest(
            config_path=Path(args.config),
            logs_dir=logs_dir,
            html_paths=[Path(p) for p in args.html],
        )
        print(json.dumps(sync_res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "list-raw":
        print(json.dumps(list_raw_dbc_files(raw_dir), indent=2, ensure_ascii=False))
        return 0

    if args.command == "history":
        print(json.dumps(read_execution_history(logs_dir), indent=2, ensure_ascii=False))
        return 0

    if args.command == "interrupted":
        print(json.dumps(find_interrupted_executions(logs_dir), indent=2, ensure_ascii=False))
        return 0

    if args.command == "coverage-matrix":
        cov = build_coverage_matrix(
            config_path=Path(args.config),
            uf=args.uf,
            check_remote=args.remote,
            write_artifacts=True,
        )
        summary = {k: v for k, v in cov.items() if k != "entries"}
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    if args.command == "security-audit":
        rep = audit_repository_security(Path("."))
        if rep["events"]:
            record_security_events(logs_dir, rep["events"])
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0 if (rep["severity_counts"].get("CRITICAL", 0) == 0 and rep["severity_counts"].get("HIGH", 0) == 0) else 1

    if args.command == "build-manifest":
        man = generate_project_integrity_manifest(Path("."))
        print(json.dumps({k: v for k, v in man.items() if k != "artifacts"}, indent=2, ensure_ascii=False))
        return 0

    if args.command == "run-annual":
        target_htmls = None if args.no_sync_dashboard else (Path("index.html"),)
        res = run_annual_cohort_extraction(
            uf=args.uf,
            year=args.year,
            download_missing=args.download_missing,
            force_reprocess=args.force,
            config_path=Path(args.config),
            dashboard_paths=target_htmls,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "annual-summary":
        res = load_annual_analytics_from_disk(
            year=args.year,
            uf=args.uf,
            logs_dir=logs_dir,
            validated_dir=Path(acq_cfg.get("validated_dir", "data/validated")),
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "audit-plausibility":
        import pandas as pd

        uf_code = str(args.uf).upper()
        val_dir = Path(acq_cfg.get("validated_dir", "data/validated"))
        if getattr(args, "historical", False):
            pq_file = val_dir / f"RD{uf_code}_2015_2025_validated.parquet"
            csv_file = val_dir / f"RD{uf_code}_2015_2025_validated.csv"
            stem_out = f"RD{uf_code}_2015_2025"
            md_out = Path("docs/clinical_plausibility_audit_2015_2025.md")
        else:
            pq_file = val_dir / f"RD{uf_code}{args.year:04d}_annual_validated.parquet"
            csv_file = val_dir / f"RD{uf_code}{args.year:04d}_annual_validated.csv"
            stem_out = f"RD{uf_code}{args.year:04d}"
            md_out = Path(f"docs/clinical_plausibility_audit_{args.year:04d}.md")
        if pq_file.exists():
            df_val = pd.read_parquet(pq_file)
        elif csv_file.exists():
            df_val = pd.read_csv(csv_file, dtype=str, low_memory=False)
        else:
            raise FileNotFoundError(f"Validated dataset not found at {pq_file}")

        export_info: dict = {}
        if args.export_local_csv or args.write_public_md:
            local_csv = val_dir / f"{stem_out}_plausibility_audit.csv" if args.export_local_csv else None
            public_md = md_out if args.write_public_md else None
            export_info = export_plausibility_audit_artifacts(
                df_val,
                local_csv_path=local_csv,
                public_md_path=public_md,
                raw_dir=raw_dir,
            )

        plaus = analyze_clinical_plausibility(df_val, raw_dir=raw_dir)
        records = plaus.get("flagged_records", [])
        if args.competency:
            records = [r for r in records if r.get("competency") == args.competency]
        if args.flag != "ALL":
            records = [r for r in records if r.get("flag") == args.flag]

        payload = {
            "uf": uf_code,
            "year": args.year,
            "competency_filter": args.competency,
            "flag_filter": args.flag,
            "total_accepted_aihs": plaus.get("total_accepted_aihs", 0),
            "anomaly_count": plaus.get("anomaly_count", 0),
            "review_required_count": plaus.get("review_required_count", 0),
            "sensitivity_summary": plaus.get("sensitivity_summary", {}),
            "exported": {
                "local_csv_path": export_info.get("local_csv_path"),
                "public_md_path": export_info.get("public_md_path"),
            },
            "flagged_records": records,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    if args.command == "build-warehouse":
        import pandas as pd

        uf_code = str(args.uf).upper()
        val_dir = Path(acq_cfg.get("validated_dir", "data/validated"))
        if args.historical:
            pq_file = val_dir / f"RD{uf_code}_{args.start_year:04d}_{args.end_year:04d}_validated.parquet"
        else:
            pq_file = val_dir / f"RD{uf_code}{args.year:04d}_annual_validated.parquet"
        if not pq_file.exists():
            raise FileNotFoundError(f"Validated dataset not found at {pq_file}")
        df_src = pd.read_parquet(pq_file)
        summary = build_sql_warehouse(
            df_src,
            db_path=Path(acq_cfg.get("warehouse_db", "data/warehouse/sihsus_analytics.db")),
            export_dir=Path(acq_cfg.get("powerbi_export_dir", "data/warehouse/powerbi_export")),
            raw_dir=raw_dir,
        )
        logs_dir.mkdir(parents=True, exist_ok=True)
        (logs_dir / "warehouse_summary.json").write_text(
            json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0 if summary["sql_vs_python_reconciled"] else 1

    if args.command == "full-extract":
        try:
            res = run_full_extraction(
                Path(args.config),
                confirm_authorized=bool(args.confirm),
                confirmation_phrase=args.confirm,
                uf=args.uf,
                start_year=args.start_year,
                end_year=args.end_year,
                download_missing=args.download_missing,
                force_reprocess=args.force,
                build_warehouse=not args.no_warehouse,
                sync_dashboard=not args.no_sync_dashboard,
            )
            print(
                json.dumps(
                    {
                        "uf": res["uf"],
                        "period": f"{res['start_year']}-{res['end_year']}",
                        "months_processed_or_reused": res["months_processed_or_reused"],
                        "error_count": len(res["errors"]),
                        "errors": res["errors"],
                        "reconciliation_historical": res["reconciliation_historical"],
                        "historical_report_path": res["historical_report_path"],
                        "warehouse_sql_reconciled": (res.get("warehouse_summary") or {}).get("sql_vs_python_reconciled"),
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )
            return 0 if not res["errors"] else 1
        except (PermissionError, NotImplementedError) as exc:
            print(f"[LOCKED] {exc}")
            return 2

    if args.command == "bronze-ingest":
        from core.bronze import ingest_dbc_to_neutral_bronze, ingest_repository_series_to_bronze
        from core.duckdb_engine import summarize_bronze_parquet

        if args.scope in {"year", "historical"} or not args.dbc:
            repo_dir = Path(args.raw_dir) if args.raw_dir else raw_dir
            sy = args.year if args.scope == "year" else args.start_year
            ey = args.year if args.scope == "year" else args.end_year
            receipt = ingest_repository_series_to_bronze(
                raw_dir=repo_dir,
                uf=args.uf,
                start_year=sy,
                end_year=ey,
                bronze_dir=Path(args.bronze_dir),
                overwrite=args.overwrite,
            )
        else:
            receipt = ingest_dbc_to_neutral_bronze(
                args.dbc,
                bronze_dir=Path(args.bronze_dir),
                competency=args.competency,
                overwrite=args.overwrite,
            )
        duck_sum = summarize_bronze_parquet(receipt.bronze_parquet_path)
        print(json.dumps({"receipt": receipt.to_dict(), "duckdb_summary": duck_sum}, indent=2, ensure_ascii=False))
        return 0

    if args.command == "gate-review":
        from core.protocol_gate import execute_menu_especial_gate, prepare_menu_especial_preview
        from studies.registry import STUDY_REGISTRY, get_study_runner, get_study_spec

        target_studies = list(STUDY_REGISTRY.keys()) if args.study == "all" else [args.study]
        results = []
        for sid in target_studies:
            spec = get_study_spec(sid)
            if args.action == "PREVIEW_ONLY":
                results.append(prepare_menu_especial_preview(args.bronze, spec, output_base_dir=Path(args.output_dir)))
            else:
                runner = get_study_runner(sid) if args.action == "REVIEW_AND_PROCEED" else None
                decision = execute_menu_especial_gate(
                    args.bronze,
                    spec=spec,
                    action=args.action,
                    reviewer_note=args.reviewer_note,
                    runner=runner,
                    logs_dir=logs_dir,
                    output_base_dir=Path(args.output_dir),
                )
                results.append(decision.to_dict())
        print(json.dumps(results[0] if len(results) == 1 else {"studies": results}, indent=2, ensure_ascii=False))
        return 0

    if args.command == "export-diary-pdf":
        from scripts.export_diary_pdf import DIARY_MD, audit_diary_safety, export_diary_pdfs
        findings = audit_diary_safety(DIARY_MD.read_bytes().decode("utf-8"))
        if findings:
            print(json.dumps({"status": "FAIL", "findings": findings}, ensure_ascii=False))
            return 1
        if args.check:
            print(json.dumps({"status": "OK", "check_only": True, "findings": []}, ensure_ascii=False))
            return 0
        outputs = export_diary_pdfs(lang=args.lang)
        print(json.dumps({"status": "OK", "outputs": outputs}, indent=2, ensure_ascii=False))
        return 0

    if args.command == "serve-dashboard":
        serve_dashboard_http(directory=Path(args.directory), host=args.host, port=args.port)
        return 0
    return 0


def serve_dashboard_http(directory: Path = Path("."), host: str = "127.0.0.1", port: int = 8766) -> None:
    """Serve static dashboard assets with transparent gzip compression and TCP_NODELAY."""
    import functools
    import gzip
    import http.server
    import socket

    serve_dir = str(Path(directory).resolve())

    class GzipStaticHandler(http.server.SimpleHTTPRequestHandler):
        def setup(self):
            super().setup()
            try:
                self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            except OSError:
                pass

        def do_GET(self):
            path_fs = Path(self.translate_path(self.path))
            if path_fs.is_dir():
                idx = path_fs / "index.html"
                if idx.exists():
                    path_fs = idx
            if path_fs.is_file() and path_fs.suffix.lower() in {".html", ".js", ".css", ".json"} and "gzip" in self.headers.get("Accept-Encoding", ""):
                raw = path_fs.read_bytes()
                gz = gzip.compress(raw, compresslevel=9)
                self.send_response(200)
                self.send_header("Content-Type", self.guess_type(str(path_fs)))
                self.send_header("Content-Encoding", "gzip")
                self.send_header("Content-Length", str(len(gz)))
                self.send_header("Vary", "Accept-Encoding")
                self.send_header("Connection", "close")
                self.end_headers()
                mv = memoryview(gz)
                for idx in range(0, len(mv), 16384):
                    self.wfile.write(mv[idx : idx + 16384])
                    self.wfile.flush()
                return
            super().do_GET()

    handler = functools.partial(GzipStaticHandler, directory=serve_dir)
    httpd = http.server.ThreadingHTTPServer((host, port), handler)
    print(f"Serving {serve_dir} with gzip at http://{host}:{port}/index.html", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
