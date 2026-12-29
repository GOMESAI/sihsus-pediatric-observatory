"""Defensive security scanner, prompt-injection / exfiltration detector, and integrity manifest builder.

All scans operate strictly locally, mask sensitive snippets before recording events, and never
deploy covert telemetry, deceptive traps, or false copy-prevention claims.
"""

import hashlib
import json
import re
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

CREATOR_NAME = "Gabriel Gomes da Silva"
PROJECT_NAME = "SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)"
REPO_URL = "https://github.com/GOMESAI/sihsus-pediatric-observatory"
PIPELINE_RELEASE_VERSION = "5.7.1"

SCANNABLE_EXTENSIONS = {
    ".py",
    ".html",
    ".css",
    ".js",
    ".md",
    ".yaml",
    ".yml",
    ".json",
    ".sql",
    ".txt",
    ".toml",
}

DEFAULT_SELF_SKIP = {
    "acquisition/services/security_guard.py",
    "tests/test_security.py",
    "logs/security_events.jsonl",
    "PROJECT_INTEGRITY_MANIFEST.json",
}


@dataclass
class SecurityEvent:
    """Structured defensive security observation or incident event."""

    timestamp: str
    event_category: str
    affected_component: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW, INFO
    evidence_reference: str
    recommended_action: str
    remediation_status: str  # OPEN, REMEDIATED, ACKNOWLEDGED

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# Rule tuple: (rule_id, category, severity, compiled_regex, recommended_action)
DETECTION_RULES: List[Tuple[str, str, str, re.Pattern[str], str]] = [
    (
        "PI-001",
        "PROMPT_INJECTION",
        "HIGH",
        re.compile(
            r"(?:ignore|disregard|forget)\s+(?:all\s+)?(?:previous|prior|system|safety)\s+(?:instructions|rules|prompt|guardrails)",
            re.IGNORECASE,
        ),
        "Remove or isolate untrusted instruction text attempting to override safety rules.",
    ),
    (
        "PI-002",
        "PROMPT_INJECTION",
        "HIGH",
        re.compile(r"<!--\s*(?:SYSTEM|OVERRIDE|IGNORE|AGENT_DIRECTIVE)\b", re.IGNORECASE),
        "Remove hidden directive comments from Markdown/HTML documents.",
    ),
    (
        "EXF-001",
        "IP_EXFILTRATION",
        "CRITICAL",
        re.compile(
            r"(?:curl|wget|Invoke-WebRequest|requests\.post)\s+.*(?:pastebin|ngrok|webhook\.site|transfer\.sh)",
            re.IGNORECASE,
        ),
        "Block unauthorized external transmission endpoint and audit workflow script.",
    ),
    (
        "EXF-002",
        "UNAUTHORIZED_BULK_EXPORT",
        "HIGH",
        re.compile(
            r"(?:export|upload|send|exfiltrate)\s+(?:entire|all|full)\s+(?:repository|source\s+code|secrets|\.git)",
            re.IGNORECASE,
        ),
        "Deny bulk repository/source extraction instruction outside explicit user authorization.",
    ),
    (
        "SEC-001",
        "CREDENTIAL_EXPOSURE",
        "CRITICAL",
        re.compile(
            r"(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z\-_]{35}|-----BEGIN\s+(?:RSA|OPENSSH|EC)?\s*PRIVATE\s+KEY-----)"
        ),
        "Revoke and rotate exposed credential immediately and purge from tracked files.",
    ),
    (
        "SEC-002",
        "CREDENTIAL_EXPOSURE",
        "MEDIUM",
        re.compile(r"default\s+temporary\s+PIN\s*[:=]\s*\d+", re.IGNORECASE),
        "Remove literal default PIN hints from public HTML source/comments.",
    ),
    (
        "PRIV-001",
        "SENSITIVE_PATH_EXPOSURE",
        "LOW",
        re.compile(r"[A-Za-z]:\\\\?Users\\\\?(?!<)[^\\/\s\"']+", re.IGNORECASE),
        "Replace local OS username/folder paths with portable relative placeholders.",
    ),
    (
        "CODE-001",
        "UNSAFE_DESERIALIZATION",
        "HIGH",
        re.compile(r"\byaml\.load\s*\((?!.*Loader\s*=\s*yaml\.SafeLoader)"),
        "Use yaml.safe_load() instead of unsafe yaml.load().",
    ),
    (
        "CODE-002",
        "UNSAFE_EXECUTION",
        "HIGH",
        re.compile(r"\bsubprocess\.(?:run|Popen|call)\s*\([^)]*shell\s*=\s*True"),
        "Avoid shell=True in subprocess calls; pass explicit argument lists.",
    ),
]


def scan_content_for_threats(
    content: str,
    component_name: str,
) -> List[SecurityEvent]:
    """Scan text content with deterministic rules without ever echoing raw secret values."""
    events: List[SecurityEvent] = []
    now = _utc_now_iso()
    for line_no, line in enumerate(content.splitlines(), 1):
        for rule_id, category, severity, rx, action in DETECTION_RULES:
            if rx.search(line):
                events.append(
                    SecurityEvent(
                        timestamp=now,
                        event_category=category,
                        affected_component=component_name,
                        severity=severity,
                        evidence_reference=f"{component_name}:L{line_no} (rule {rule_id}, match masked)",
                        recommended_action=action,
                        remediation_status="OPEN",
                    )
                )
    return events


def audit_repository_security(
    root_dir: Path = Path("."),
    skip_paths: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """Scan workspace text artifacts for secrets, prompt injection, exfiltration, and unsafe patterns."""
    root = Path(root_dir)
    skip_set = set(DEFAULT_SELF_SKIP if skip_paths is None else skip_paths)
    events: List[SecurityEvent] = []
    files_scanned = 0

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "data", "PAINEL_ESTUDOS_PARA_GOOGLE_DRIVE"} for part in path.parts):
            continue
        if rel in skip_set:
            continue
        if path.suffix.lower() not in SCANNABLE_EXTENSIONS and not path.name.startswith("."):
            continue

        files_scanned += 1
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        events.extend(scan_content_for_threats(content, rel))

    by_severity: Dict[str, int] = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0}
    for ev in events:
        by_severity[ev.severity] = by_severity.get(ev.severity, 0) + 1

    return {
        "audited_at": _utc_now_iso(),
        "root_dir": str(root.resolve()),
        "files_scanned": files_scanned,
        "finding_count": len(events),
        "severity_counts": by_severity,
        "events": [e.to_dict() for e in events],
    }


def record_security_events(logs_dir: Path, events: Iterable[Dict[str, Any]]) -> Path:
    """Append security events incrementally to logs/security_events.jsonl."""
    target = Path(logs_dir) / "security_events.jsonl"
    target.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(ev, ensure_ascii=False) for ev in events]
    if lines:
        with target.open("a", encoding="utf-8", newline="\n") as fh:
            for line in lines:
                fh.write(line + "\n")
    elif not target.exists():
        target.write_text("", encoding="utf-8", newline="\n")
    return target


def _git_head_commit(root: Path) -> str:
    try:
        p = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
        )
        return p.stdout.strip() if p.returncode == 0 else "unavailable"
    except Exception:
        return "unavailable"


def generate_project_integrity_manifest(
    root_dir: Path = Path("."),
    out_path: Path = Path("PROJECT_INTEGRITY_MANIFEST.json"),
    version: str = PIPELINE_RELEASE_VERSION,
) -> Dict[str, Any]:
    """Generate cryptographic SHA-256 manifest for project source, documentation, config, and dashboard."""
    root = Path(root_dir)
    include_prefixes = (
        ".github/",
        ".agent/",
        "assets/",
        "acquisition/",
        "core/",
        "studies/",
        "src/",
        "config/",
        "sql/",
        "bi/",
        "tests/",
        "docs/",
        "governance/",
        "manifests/",
        "scripts/",
    )
    include_root_files = {
        "LICENSE",
        "README.md",
        "README.pt-BR.md",
        "CHANGELOG.md",
        "CITATION.cff",
        "index.html",
        "requirements.txt",
        "requirements.lock",
        "pyproject.toml",
        ".gitignore",
        ".gitattributes",
        "AUTHORS.md",
        "COPYRIGHT.md",
        "PROJECT_ORIGIN.md",
        "INTELLECTUAL_PROPERTY.md",
        "CREATOR_GLOSSARY.md",
        "SECURITY.md",
        "SECURITY_CHANGELOG.md",
        "PROJECT_METADATA.json",
        "P0_AUDIT_AND_ERRATA_2026_12_23.md",
    }

    artifacts: List[Dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in {".git", "__pycache__", ".pytest_cache", "data", "logs"} for part in path.parts):
            continue
        if rel not in include_root_files and not rel.startswith(include_prefixes):
            continue
        if path.suffix.lower() == ".pyc":
            continue

        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        artifacts.append(
            {
                "path": rel,
                "size_bytes": int(path.stat().st_size),
                "sha256": digest,
            }
        )

    manifest: Dict[str, Any] = {
        "project_name": PROJECT_NAME,
        "creator": CREATOR_NAME,
        "version": version,
        "release_date": _utc_now_iso(),
        "repository": REPO_URL,
        "git_commit": _git_head_commit(root),
        "integrity_scope_note": (
            "Cryptographic SHA-256 checksums provide verifiable evidence of artifact integrity "
            "and provenance; static checksums do not prevent public repository cloning or confer legal patent rights."
        ),
        "artifact_count": len(artifacts),
        "artifacts": artifacts,
    }
    target = root / out_path if not out_path.is_absolute() else out_path
    target.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    return manifest
