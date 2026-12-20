# Security Policy

## Scope & Defensive Posture
This repository (**SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)**, formerly *Health Data Science & Engineering — SIH/SUS*) processes **exclusively public, anonymized DATASUS hospital admission microdata** (`RD*.dbc`) and runs as a **local Python pipeline + static client-side GitHub Pages dashboard**.

### Implemented Security Controls
1. **Local Execution Isolation:** Static GitHub Pages (`index.html`) never connects to DATASUS FTP or executes server-side Python; all `.dbc` acquisition and processing occur locally under `acquisition/` with Mode 3 (`2015–2025` full extraction) disabled by default.
2. **File & Artifact Integrity:** SHA-256 verification on `.dbc` imports/downloads, atomic `.part` transfer checks, fail-closed `pyreaddbc` decompression validation, and reproducible `PROJECT_INTEGRITY_MANIFEST.json`.
3. **XSS & Transport Hardening (Dashboard):** Strict `Content-Security-Policy` (`default-src 'self'; object-src 'none'; form-action 'none'`), HTML output escaping (`escapeHtml`), sanitized timestamps, schema validation (`validateImportedHarnessPayload`), and removal of plaintext PIN hints from comments.
4. **Defensive Prompt & Exfiltration Guardrail:** Local automated scanner (`python -m acquisition.cli security-audit`) detecting prompt injection comments/strings, credential patterns, unsafe YAML/subprocess calls, and bulk repository exfiltration patterns cleanly without covert telemetry.
5. **Path Sanitization & Safe YAML:** Local Streamlit file upload sanitizes filenames via `Path(...).name`; configuration loading uses `yaml.safe_load()` strictly.

## Explicit Threat Model Boundaries
- **Public Repository Cloning:** Once published on public GitHub, repository cloning, forking, or downloading cannot be technically prevented or reliably attributed to specific visitors.
- **Client-Side Copy Lock (`SECURITY_PIN_SHA256`):** Intended solely as casual UX deterrence against accidental clipboard copy in shared previews—never relied upon as server-grade access control or secret protection.

## CodeQL & Dependency Update Governance
- **CodeQL:** Runs via **GitHub Default CodeQL Setup** (duplicate `.github/workflows/codeql.yml` was intentionally removed in `v5.4.1`).
- **Dependabot & `requirements.lock`:** Routine bot bump PRs are disabled (`open-pull-requests-limit: 0`) so SHA-256 manifest checks are not broken; Dependabot **security alerts** remain active and follow the monthly/48h critical-CVE routine in [docs/GOVERNANCE_AND_SECURITY_ROUTINE.md](./docs/GOVERNANCE_AND_SECURITY_ROUTINE.md).

## Reporting a Security Concern
Do not disclose unpatched vulnerabilities, personal credentials, or sensitive paths in public issues. Inspect logs in `logs/security_events.jsonl` locally, rotate any exposed secret immediately, and follow [docs/SECURITY_AUDIT.md](./docs/SECURITY_AUDIT.md) remediation steps.
