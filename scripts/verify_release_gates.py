"""Unified automated release-gate verifier (local & GitHub Actions CI).

Checks 7 deterministic risk controls in a single command:
1. Single Source of Truth version across metadata, JS, Python, CITATION.cff & HTML cache-busting
2. Zero outdated 'Outlier' mentions in active UI files
3. Zero unmasked small-cell (<5) JSON/prose patterns in public artifacts
4. LGPD Art. 14 / ECA Digital child-privacy scan (`audit_public_artifact_privacy`)
5. Defensive repository security audit (`audit_repository_security`)
6. Broken local Markdown link scan across README.md and docs/*.md
7. SHA-256 verification of all artifacts tracked in PROJECT_INTEGRITY_MANIFEST.json
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from acquisition.services.security_guard import PIPELINE_RELEASE_VERSION, audit_repository_security
from src.audit_inventory import VERSION as INVENTORY_VERSION
from src.privacy_filter import audit_public_artifact_privacy


def check_ssot_version(root: Path) -> list[str]:
    errs: list[str] = []
    ver = json.loads((root / "PROJECT_METADATA.json").read_text(encoding="utf-8"))["version"]
    if PIPELINE_RELEASE_VERSION != ver:
        errs.append(f"security_guard.py version {PIPELINE_RELEASE_VERSION} != {ver}")
    if INVENTORY_VERSION != ver:
        errs.append(f"audit_inventory.py version {INVENTORY_VERSION} != {ver}")
    prof = (root / "assets/js/project-profile.js").read_text(encoding="utf-8")
    if f"releaseVersion: 'v{ver}'" not in prof:
        errs.append(f"project-profile.js missing releaseVersion: 'v{ver}'")
    cff = (root / "CITATION.cff").read_text(encoding="utf-8")
    if f"version: {ver}" not in cff:
        errs.append(f"CITATION.cff missing version: {ver}")
    html = (root / "index.html").read_text(encoding="utf-8")
    for ref in re.findall(r'(?:href|src)="(assets/[^"]+)"', html):
        if not ref.endswith(f"?v={ver}"):
            errs.append(f"index.html asset missing ?v={ver}: {ref}")
    return errs


def check_active_ui_hygiene(root: Path) -> list[str]:
    errs: list[str] = []
    for rel in ("assets/js/workspace-shell.js", "assets/js/navigation-schema.js", "assets/js/search-index.js"):
        txt = (root / rel).read_text(encoding="utf-8")
        if "outlier" in txt.lower():
            errs.append(f"Outdated 'Outlier' mention in active UI file: {rel}")
    html = (root / "index.html").read_text(encoding="utf-8")
    for pat, desc in (
        (r"self_harm_x60_x84_aihs:\s*[1-4]\b", "unmasked X60-X84 small cell in JS receipt"),
        (r"\b37\s+(?:pytest|tests?|testes?|verifica)", "stale 37 tests claim"),
        (r"Three pediatric AIHs carried secondary X60", "unmasked prose count 'Three' for X60-X84"),
    ):
        if re.search(pat, html, re.I):
            errs.append(f"index.html matched forbidden pattern ({desc})")
    ws = (root / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    if "Three pediatric AIHs carried secondary X60" in ws:
        errs.append("workspace-shell.js contains unmasked prose count 'Three' for X60-X84")
    for stale_label in ("6-Question Standard", "Padrão em 6 Perguntas", "Axis I & II", "Symmetric Niche Navigation", "Quantum Research Workspace"):
        if stale_label in ws:
            errs.append(f"workspace-shell.js contains internal/deprecated label: {stale_label}")
    if "Painel de Estudos & Engenharia de Dados" in html:
        errs.append("index.html contains legacy PT-BR docTitle")
    readme = (root / "README.md").read_text(encoding="utf-8")
    if "Peak Prevalence Months" in readme:
        errs.append("README.md contains mislabeled 'Peak Prevalence Months'")
    if "gomesai.github.io/refactored" in readme.lower():
        errs.append("README.md contains legacy broken Pages URL")
    return errs


def check_privacy(root: Path) -> list[str]:
    errs: list[str] = []
    targets = (
        "index.html",
        "README.md",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "docs/AUTHOR_DEVELOPMENT_DIARY.md",
        "docs/BUILD_JOURNAL.md",
        "docs/SCIENTIFIC_REVALIDATION_P1.md",
        "docs/RISK_REGISTER_AND_MITIGATIONS.md",
        "assets/js/workspace-shell.js",
        "assets/js/niche-icons.js",
    )
    for rel in targets:
        p = root / rel
        if not p.exists():
            continue
        findings = audit_public_artifact_privacy(p.read_text(encoding="utf-8"))
        if findings:
            errs.append(f"Privacy violation(s) in {rel}: {len(findings)}")
    return errs


def check_security(root: Path) -> list[str]:
    rep = audit_repository_security(root)
    if rep["finding_count"] != 0:
        return [f"security_guard reported {rep['finding_count']} finding(s): {rep['severity_counts']}"]
    return []


def check_markdown_links(root: Path) -> list[str]:
    errs: list[str] = []
    md_files = [root / "README.md"] + sorted((root / "docs").glob("*.md"))
    rx = re.compile(r"\[[^\]]+\]\((\./[^)#\s]+|\.\./[^)#\s]+)\)")
    for md in md_files:
        if not md.exists():
            continue
        txt = md.read_text(encoding="utf-8")
        for rel_target in rx.findall(txt):
            resolved = (md.parent / rel_target).resolve()
            if not resolved.exists():
                errs.append(f"Broken relative link in {md.relative_to(root)}: {rel_target}")
    return errs


def check_manifest(root: Path) -> list[str]:
    errs: list[str] = []
    m = json.loads((root / "PROJECT_INTEGRITY_MANIFEST.json").read_text(encoding="utf-8"))
    for item in m.get("artifacts", []):
        p = root / item["path"]
        if not p.exists():
            errs.append(f"Manifest artifact missing: {item['path']}")
            continue
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != item["sha256"]:
            errs.append(f"SHA-256 mismatch: {item['path']}")
    return errs


def main() -> int:
    checks = [
        ("SSOT version", check_ssot_version),
        ("Active UI & <5 hygiene", check_active_ui_hygiene),
        ("Child privacy (LGPD/ECA)", check_privacy),
        ("Security guard", check_security),
        ("Local Markdown links", check_markdown_links),
        ("SHA-256 manifest", check_manifest),
    ]
    all_errs: list[str] = []
    for name, fn in checks:
        errs = fn(ROOT)
        status = "PASS" if not errs else f"FAIL ({len(errs)})"
        print(f"[{status}] {name}")
        for e in errs:
            print(f"   - {e}")
        all_errs.extend(errs)
    return 1 if all_errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
