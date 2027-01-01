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
from src.privacy_filter import audit_public_artifact_privacy, find_global_snapshot_leaks, find_interval_leaks
from src.suppression_authority import audit_built_artifacts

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
    # Named cache-bust exception (tour revert, 2027-01-01): rounds 1-3 of
    # the tour fix left a residual veil live, so the panel reverted to the
    # pre-tour dbc53a0 state. The guide JS and the three stylesheets ship
    # under ?v=<ver>-revert-tour1 (a query never used before) so browsers
    # cannot reuse the round-3 cached asset/CSS. Every other asset must
    # still carry exactly ?v=<ver>; fixed allowlist, exact suffix.
    cache_bust_allowlist = {
        "assets/js/panel-guide.js",
        "assets/css/index-core.css",
        "assets/css/design-system.css",
        "assets/css/workspace.css",
    }
    for ref in re.findall(r'(?:href|src)="(assets/[^"]+)"', html):
        path = ref.split("?", 1)[0]
        expected = f"?v={ver}-revert-tour1" if path in cache_bust_allowlist else f"?v={ver}"
        if not ref.endswith(expected):
            errs.append(f"index.html asset missing {expected}: {ref}")

    manifest_meta = json.loads((root / "PROJECT_INTEGRITY_MANIFEST.json").read_text(encoding="utf-8"))
    if manifest_meta.get("version") != ver:
        errs.append(f"PROJECT_INTEGRITY_MANIFEST.json version {manifest_meta.get('version')} != {ver}")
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
    """Generic repository-wide scan for unmasked <5 disclosures & structural leaks (no self-exclusions)."""
    errs: list[str] = []
    # Only PROJECT_INTEGRITY_MANIFEST.json is excluded because it holds SHA-256 hex digests only.
    manifest_only_skip = {"PROJECT_INTEGRITY_MANIFEST.json"}
    generic_patterns = (
        (r"self_harm_x60_x84(?:_aihs)?\s*:\s*[1-4]\b", "unmasked X60-X84 small cell"),
        (r"\b(?:One|Two|Three|Four)\s+pediatric\s+AIHs\s+carried\s+secondary\s+X60", "unmasked prose small count for X60-X84"),
        (r"<5`?\s*\(\s*`?[1-4]`?\s*\)", "exact small-cell integer disclosed beside <5"),
        (r"\|\s*`?<5`?\s*\|\s*`?\d+[.,]\d+%`?", "derivable percentage beside <5 in table"),
        (r"all_pediatric_deaths\s*:\s*[1-4]\b", "unmasked small pediatric death count"),
    )
    src_call_pat = re.compile(r"compute_poisson_rate_ci95\(\s*[1-4]\s*,")

    banner_raw_re = re.compile(r'Cap\.\s*V\s*=\s*\\?"\s*&\s*RawCnt\b', re.I)
    for p in _iter_repo_files(root, (".md", ".html", ".js", ".py", ".json", ".dax", ".bim", ".sql", ".yml", ".yaml")):
        rel = p.relative_to(root).as_posix()
        if rel in manifest_only_skip:
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errs.append(f"{rel}: invalid UTF-8 bytes detected (strict decode failed)")
            continue
        for pat, desc in generic_patterns:
            if re.search(pat, txt, re.I):
                errs.append(f"{rel}: matched forbidden small-cell pattern ({desc})")
        if rel.startswith("src/") and p.suffix.lower() == ".py" and src_call_pat.search(txt):
            errs.append(f"{rel}: raw <5 integer passed to compute_poisson_rate_ci95 in production src/")
        if rel in ("bi/dax_measures.dax", "bi/sihsus_analytics.SemanticModel/model.bim") and banner_raw_re.search(txt):
            errs.append(f"{rel}: guardrail banner concatenates unprotected RawCnt directly")

    # Validate DEFAULT_HARNESS_SNAPSHOT in index.html using the global checker + interval feasibility
    html_path = root / "index.html"
    if html_path.exists():
        html = html_path.read_text(encoding="utf-8")
        m_start = html.find("// <HARNESS_SNAPSHOT_START>")
        m_end = html.find("// <HARNESS_SNAPSHOT_END>")
        if m_start != -1 and m_end != -1:
            block = html[m_start:m_end]
            j_start = block.find("{")
            j_end = block.rfind("}")
            if j_start != -1 and j_end != -1:
                snap = json.loads(block[j_start : j_end + 1])
                global_leaks = find_global_snapshot_leaks(snap)
                for lk in global_leaks:
                    errs.append(f"Snapshot global leak [{lk['code']}] at {lk['path']}: {lk['reason']}")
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

    # Scan data/studies/**/*.json for any raw 1..4 small-cell counts
    studies_dir = root / "data" / "studies"
    if studies_dir.exists():
        def _scan_json_lt5(obj: object, path_str: str) -> None:
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if (k in ("count", "n", "total") or k.endswith("_aihs")) and isinstance(v, int) and 1 <= v <= 4:
                        errs.append(f"Small-cell 1..4 integer in {path_str}.{k}")
                    else:
                        _scan_json_lt5(v, f"{path_str}.{k}")
            elif isinstance(obj, list):
                for idx, item in enumerate(obj):
                    _scan_json_lt5(item, f"{path_str}[{idx}]")

        for jp in sorted(studies_dir.rglob("*.json")):
            try:
                _scan_json_lt5(json.loads(jp.read_text(encoding="utf-8")), str(jp.relative_to(root)))
            except Exception as exc:
                errs.append(f"Invalid JSON in {jp.relative_to(root)}: {exc}")

    # R1/R2/R3/R4/R5/R7: Single Suppression Authority audit across ALL built client artifacts
    if (root / "assets/js/thoth-wave-data.js").is_file() and (root / "assets/js/bc-series-data.js").is_file():
        sa_audit = audit_built_artifacts(root)
        for v in sa_audit.get("violations", []):
            errs.append(f"SuppressionAuthority [{v['rule']}:{v['code']}]: {v['detail']}")

    # Verify fail-closed diary PDF safety gate and bilingual PDF exports
    from scripts.export_diary_pdf import audit_diary_safety
    diary_p = root / "docs" / "AUTHOR_DEVELOPMENT_DIARY.md"
    if diary_p.exists():
        d_findings = audit_diary_safety(diary_p.read_bytes().decode("utf-8"))
        for df in d_findings:
            errs.append(f"Diary PDF safety gate failure: {df}")
        for pdf_name in ("AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf", "AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf"):
            pdf_p = root / "docs" / "exports" / pdf_name
            if not pdf_p.exists() or pdf_p.stat().st_size < 100_000:
                errs.append(f"Missing/invalid bilingual diary PDF: docs/exports/{pdf_name}")
    return errs


def check_privacy(root: Path) -> list[str]:
    """LGPD Art. 14 / ECA Digital identifier scan across .md/.js/.css/.html/.dax/.sql/.py/.json/.bim/.yml/.yaml files."""
    errs: list[str] = []
    for p in _iter_repo_files(root, (".md", ".js", ".css", ".html", ".dax", ".sql", ".py", ".json", ".bim", ".yml", ".yaml")):
        rel = p.relative_to(root).as_posix()
        if rel == "PROJECT_INTEGRITY_MANIFEST.json":
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errs.append(f"{rel}: invalid UTF-8 bytes detected (strict decode failed)")
            continue
        findings = audit_public_artifact_privacy(txt)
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
    for name in ("README.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "P0_AUDIT_AND_ERRATA_2026_12_23.md"):
        p = root / name
        if p.exists():
            md_files.append(p)
    docs_dir = root / "docs"
    if docs_dir.exists():
        md_files.extend(_iter_repo_files(docs_dir, (".md",)))
    rx = re.compile(r"\[[^\]]+\]\((\./[^)#\s]+|\.\./[^)#\s]+|docs/[^)#\s]+)\)")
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
    tracked_paths = {item.get("path") for item in arts}
    required_core = (
        "scripts/verify_release_gates.py",
        "requirements.lock",
        "CITATION.cff",
        "CHANGELOG.md",
        "PROJECT_METADATA.json",
        "P0_AUDIT_AND_ERRATA_2026_12_23.md",
        "manifests/datasus_132_dbc_hashes.json",
    )
    for req_p in required_core:
        if (root / req_p).exists() and req_p not in tracked_paths:
            errs.append(f"Manifest missing core governance/gate/lock artifact: {req_p}")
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
        ("3. Small-cell (<5) & structural leak scan (md/html/js/py/json/dax/bim/sql/yml/yaml)", check_small_cell_and_derivation),
        ("4. Child privacy IDs (LGPD/ECA: md/js/css/html/dax/sql/py/json/bim/yml/yaml)", check_privacy),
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
