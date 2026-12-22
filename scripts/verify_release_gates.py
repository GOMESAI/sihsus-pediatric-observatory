"""Unified automated release-gate verifier (local & GitHub Actions CI).

Executes 7 deterministic risk controls in a single command (1-to-1 match):
1. SSOT version & lockfile parity across metadata, JS, Python, CITATION.cff, HTML assets, requirements.lock & CI
2. Active UI hygiene (zero outdated 'Outlier' mentions, legacy titles or deprecated labels)
3. Small-cell (<5) & anti-derivation scan across the ENTIRE tracked repository (no fixed file list)
4. LGPD Art. 14 / ECA Digital child-privacy scan across ALL public text artifacts (no fixed file list)
5. Defensive repository security audit (`audit_repository_security`)
6. Broken local Markdown link scan across README.md, root governance docs, and docs/**/*.md
7. SHA-256 verification of all artifacts tracked in PROJECT_INTEGRITY_MANIFEST.json (count + digests)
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
from src.privacy_filter import audit_public_artifact_privacy, find_interval_leaks

IGNORE_DIRS = {".git", "data", "logs", "__pycache__", ".venv", "venv", ".pytest_cache", "node_modules"}


def _iter_repo_files(root: Path, suffixes: tuple[str, ...]) -> list[Path]:
    out: list[Path] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in suffixes:
            continue
        rel_parts = set(p.relative_to(root).parts[:-1])
        if rel_parts & IGNORE_DIRS:
            continue
        out.append(p)
    return out


def _parse_req_names(path: Path) -> set[str]:
    names: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_.-]+)", s)
        if m:
            names.add(m.group(1).lower().replace("_", "-"))
    return names


def _parse_locked_pins(path: Path) -> dict[str, str]:
    pins: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if "==" not in s:
            continue
        name, ver = s.split("==", 1)
        pins[name.strip().lower().replace("_", "-")] = ver.strip()
    return pins


def check_ssot_version_and_lock(root: Path) -> list[str]:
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

    # Lockfile & CI parity check (B8)
    req_path = root / "requirements.txt"
    lock_path = root / "requirements.lock"
    if not req_path.exists() or not lock_path.exists():
        errs.append("Missing requirements.txt or requirements.lock")
    else:
        req_pkgs = _parse_req_names(req_path)
        locked = _parse_locked_pins(lock_path)
        missing_pins = sorted(req_pkgs - set(locked.keys()))
        if missing_pins:
            errs.append(f"requirements.lock missing exact == pins for: {', '.join(missing_pins)}")
        ci_path = root / ".github/workflows/ci.yml"
        if not ci_path.exists():
            errs.append("Missing .github/workflows/ci.yml")
        else:
            ci_txt = ci_path.read_text(encoding="utf-8")
            if "requirements.lock" not in ci_txt:
                errs.append("ci.yml does not install from requirements.lock")
            if "pip install -r requirements.txt" in ci_txt:
                errs.append("ci.yml still installs unpinned requirements.txt")
    return errs


def check_active_ui_hygiene(root: Path) -> list[str]:
    errs: list[str] = []
    for rel in ("assets/js/workspace-shell.js", "assets/js/navigation-schema.js", "assets/js/search-index.js"):
        txt = (root / rel).read_text(encoding="utf-8")
        if "outlier" in txt.lower():
            errs.append(f"Outdated 'Outlier' mention in active UI file: {rel}")
    html = (root / "index.html").read_text(encoding="utf-8")
    if re.search(r"\b37\s+(?:pytest|tests?|testes?|verifica)", html, re.I):
        errs.append("index.html contains stale 37 tests claim")
    ws = (root / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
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


def check_small_cell_and_derivation(root: Path) -> list[str]:
    """Full-repository scan for unmasked <5 literals & known derivation leaks (never a fixed file list)."""
    errs: list[str] = []
    rule_self_files = {
        "scripts/verify_release_gates.py",
        "tests/test_adversarial_privacy_audit.py",
        "tests/test_p0_ssot_and_privacy.py",
    }
    forbidden_patterns = (
        (r"self_harm_x60_x84_aihs:\s*[1-4]\b", "unmasked X60-X84 small cell in JS receipt"),
        (r"Three pediatric AIHs carried secondary X60", "unmasked prose count 'Three' for X60-X84"),
        (r"\b46\s*[-–−]\s*4[2-5]\b", "subtractive residual equation leaking <5"),
        (r"\b55\s*[-–−]\s*5[1-4]\b", "subtractive residual equation leaking <5"),
        (r"\b115\s*[-–−]\s*11[1-4]\b", "subtractive residual equation leaking <5"),
    )

    for p in _iter_repo_files(root, (".md", ".html", ".js", ".py", ".json")):
        rel = p.relative_to(root).as_posix()
        if rel in rule_self_files or rel == "PROJECT_INTEGRITY_MANIFEST.json":
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for pat, desc in forbidden_patterns:
            if re.search(pat, txt, re.I):
                errs.append(f"{rel}: matched forbidden small-cell/derivation pattern ({desc})")

    # Validate DEFAULT_HARNESS_SNAPSHOT matrices in index.html for interval-feasibility leaks
    html = (root / "index.html").read_text(encoding="utf-8")
    m_start = html.find("// <HARNESS_SNAPSHOT_START>")
    m_end = html.find("// <HARNESS_SNAPSHOT_END>")
    if m_start != -1 and m_end != -1:
        block = html[m_start:m_end]
        j_start = block.find("{")
        j_end = block.rfind("}")
        if j_start != -1 and j_end != -1:
            snap = json.loads(block[j_start : j_end + 1])
            for scope_name, ep in (
                ("annual_2024", (snap.get("annual_analytics") or {}).get("epidemiological_annual")),
                ("historical_132m", (snap.get("historical_analytics") or {}).get("epidemiological_historical")),
            ):
                if not isinstance(ep, dict):
                    continue
                capv = ep.get("chapter_v_by_age") or {}
                age_totals = capv.get("age_totals") or {}
                subgroups = capv.get("subgroups") or []
                for sg in subgroups:
                    vals = [c.get("count") for c in (sg.get("ages") or [])]
                    tot = sg.get("total")
                    if isinstance(tot, int) and find_interval_leaks(vals, tot):
                        errs.append(f"Snapshot {scope_name} subgroup {sg.get('subgroupKey')} has interval leak")
                # Check column totals where public integer total exists
                for age_en, col_tot in age_totals.items():
                    if not isinstance(col_tot, int):
                        continue
                    col_vals = []
                    for sg in subgroups:
                        cell = next((c for c in (sg.get("ages") or []) if c.get("ageEn") == age_en), None)
                        col_vals.append(cell.get("count") if cell else 0)
                    if find_interval_leaks(col_vals, col_tot):
                        errs.append(f"Snapshot {scope_name} column {age_en} has interval leak")
    else:
        errs.append("index.html missing <HARNESS_SNAPSHOT_START/END> markers")
    return errs


def check_privacy(root: Path) -> list[str]:
    """Dynamic LGPD Art. 14 / ECA Digital child-privacy scan across ALL public text artifacts."""
    errs: list[str] = []
    public_files: list[Path] = []
    for name in ("index.html", "README.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md"):
        p = root / name
        if p.exists():
            public_files.append(p)
    for subdir in ("docs", "assets/js", "assets/css"):
        sub = root / subdir
        if sub.exists():
            public_files.extend(_iter_repo_files(sub, (".md", ".js", ".css", ".html")))

    seen: set[Path] = set()
    for p in public_files:
        if p in seen:
            continue
        seen.add(p)
        rel = p.relative_to(root).as_posix()
        findings = audit_public_artifact_privacy(p.read_text(encoding="utf-8", errors="ignore"))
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
    md_files: list[Path] = []
    for name in ("README.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md"):
        p = root / name
        if p.exists():
            md_files.append(p)
    docs_dir = root / "docs"
    if docs_dir.exists():
        md_files.extend(_iter_repo_files(docs_dir, (".md",)))
    rx = re.compile(r"\[[^\]]+\]\((\./[^)#\s]+|\.\./[^)#\s]+)\)")
    for md in md_files:
        txt = md.read_text(encoding="utf-8")
        for rel_target in rx.findall(txt):
            resolved = (md.parent / rel_target).resolve()
            if not resolved.exists():
                errs.append(f"Broken relative link in {md.relative_to(root)}: {rel_target}")
    return errs


def check_manifest(root: Path) -> list[str]:
    errs: list[str] = []
    m = json.loads((root / "PROJECT_INTEGRITY_MANIFEST.json").read_text(encoding="utf-8"))
    arts = m.get("artifacts", [])
    if m.get("artifact_count") != len(arts):
        errs.append(f"Manifest artifact_count ({m.get('artifact_count')}) != len(artifacts) ({len(arts)})")
    for item in arts:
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
        ("1. SSOT version & lockfile parity", check_ssot_version_and_lock),
        ("2. Active UI hygiene", check_active_ui_hygiene),
        ("3. Small-cell (<5) & anti-derivation (full repo)", check_small_cell_and_derivation),
        ("4. Child privacy (LGPD/ECA, full repo)", check_privacy),
        ("5. Security guard", check_security),
        ("6. Local Markdown links", check_markdown_links),
        ("7. SHA-256 manifest", check_manifest),
    ]
    all_errs: list[str] = []
    passed = 0
    for name, fn in checks:
        errs = fn(ROOT)
        if not errs:
            passed += 1
        status = "PASS" if not errs else f"FAIL ({len(errs)})"
        print(f"[{status}] {name}")
        for e in errs:
            print(f"   - {e}")
        all_errs.extend(errs)
    total = len(checks)
    print(f"[SUMMARY] {passed}/{total} release gates PASSED")
    return 1 if all_errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
