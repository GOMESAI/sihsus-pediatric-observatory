# Security Audit Report — SIH/SUS Pediatric Hospitalization Observatory (baseline v2.3.0; updated v5.7.0 Parte 4)

- **Audited Repository:** `sihsus-pediatric-observatory` *(formerly `refactored--Data-science-in-healthcare-Project-`)*
- **Project Owner / Author:** Gabriel Gomes da Silva (`GOMESAI`)
- **Audit Date:** 2026-12-12 *(Parte 3 / `B3` open-export: 2026-12-21 · Parte 4 / `B7–B9` CSP/XSS/Lockfile/7-gate update: 2026-12-21)*
- **Scope:** Public GitHub repository, static GitHub Pages bundle (`index.html` / `PAINEL_ESTUDOS.html`), Python acquisition harness (`acquisition/`), ETL & epidemiological analytics (`src/`), YAML configuration (`config/`), Git commit history, logs, and dependencies (`requirements.txt`).
- **Automated Scanner:** [acquisition/services/security_guard.py](../acquisition/services/security_guard.py) (`python -m acquisition.cli security-audit`)

---

## 1. Executive Summary

A full defensive audit was executed across workspace source files, HTML/JavaScript dashboard bundles, Python acquisition/ETL modules, and Git commit history prior to finalizing v2.3.0.

- **Critical Findings in Current `HEAD`:** `0` (`0` cloud/Git tokens, `0` private keys, `0` hardcoded FTP credentials, `0` raw DATASUS microdata committed to Git).
- **Remediated Issues (`HEAD` v2.3.0 baseline + v5.7.0 updates):** `5` baseline issues (`2` Medium, `3` Low/Hardening) fixed in v2.3.0; `2` additional register entries (`SEC-AUD-06..07`) added in `v5.7.0` Partes 3–4 (open Apache-2.0 exports, XSS/CSP hardening, lockfile CI).
- **Historical & Architectural Residual Risks:** `2` legacy artifacts present in earlier public Git commits (`5f339e6`, `6dbf915`) and inherent public static client limitations on GitHub Pages (public visibility, client-side JavaScript inspectability).

---

## 2. Vulnerability & Risk Register

| ID | Severity | Component / File | Description | Potential Impact | Evidence (Redacted / Safe) | Remediation Applied | Verification Procedure |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `SEC-AUD-01` | **MEDIUM** | `PAINEL_ESTUDOS.html`, `index.html`, Git commit `6dbf915` | Plaintext default numeric PIN hint embedded inside a JavaScript source comment near `SECURITY_PIN_SHA256`. | Any visitor viewing HTML source or raw GitHub files could infer the temporary UI PIN immediately, defeating the convenience lock. | Legacy HTML comment next to `SECURITY_PIN_SHA256` constant (resolved in `HEAD`; retained in immutable commit `6dbf915`). Literal hint **omitted** per secret-redaction policy. | Removed plaintext hint comment completely from `PAINEL_ESTUDOS.html` and `index.html`; updated `SECURITY_CHANGELOG.md` and `README.md` without exposing PIN values. Users rotating the PIN compute SHA-256 directly via Python/PowerShell. | `pytest tests/test_security.py::test_html_dashboards_have_csp_attribution_and_no_plaintext_pin_hint` (`PASSED`) + `security-audit` rule `SEC-002` (`0` hits). |
| `SEC-AUD-02` | **MEDIUM** | `PAINEL_ESTUDOS.html`, `index.html` | Missing Content Security Policy (`CSP`) meta header and unescaped `state.lastSavedAt` interpolated into the save badge DOM node (`DOM-XSS` defense-in-depth gap). | If malformed JSON state imported into `localStorage` carried HTML/script characters in `lastSavedAt` (or third-party script injection occurred), unsanitized markup could enter the DOM. | Absence of `<meta http-equiv="Content-Security-Policy">` before v2.3.0; template literal rendering inside `updateSaveBadge()`. | Added `<meta http-equiv="Content-Security-Policy" content="default-src 'self' https://fonts.googleapis.com https://fonts.gstatic.com; ...">` and sanitized `lastSavedAt` strictly in `updateSaveBadge()` using `escapeHtml()`. | Headless Edge DOM inspection confirming strict CSP meta element & `pytest tests/test_security.py` (`PASSED`). |
| `SEC-AUD-03` | **LOW** | `README.md` (`L292`), `PONTO_DE_CONTINUACAO.md`, Git commit `5f339e6` | Hardcoded local Windows user folder path exposed in public CLI examples. | Reveals local OS username and directory hierarchy (`OSINT` workstation metadata exposure). | `README.md` before v2.3.0 contained local Windows profile folder path (verified in commit `5f339e6`). | Replaced with portable `<path-to-repository>` placeholder in `README.md`; added `PONTO_DE_CONTINUACAO.md` to `.gitignore`; added `PRIV-001` regex check to `security_guard.py`. | `python -m acquisition.cli security-audit` scans workspace markdown & HTML for local `Users` path patterns. |
| `SEC-AUD-04` | **LOW** | `acquisition/ui/local_interface.py` | Manual Streamlit `.dbc` upload used `uploaded.name` directly when constructing temporary staging path. | Defense-in-depth path handling risk if a crafted multipart filename included directory traversal separators (`../`). | Line handling temporary file staging inside `local_interface.py` Mode 1 tab. | Normalized uploaded filename with `Path(uploaded.name).name` (strip directory segments) prior to writing temp buffer and invoking `import_dbc_file()`. | Code inspection + `pytest tests/test_acquisition.py` & `tests/test_security.py`. |
| `SEC-AUD-05` | **LOW** | `.gitignore` (repository root) | Untracked local backup archives (`PAINEL_ESTUDOS_INTERATIVO.zip`, `PAINEL_ESTUDOS_ZIP.zip`, `PAINEL_ESTUDOS_PARA_GOOGLE_DRIVE/`, `PONTO_DE_CONTINUACAO.md`) were not ignored by Git. | Accidental `git add .` could publish redundant offline archive bundles or personal continuation notes to the public remote repository. | Pre-v2.3.0 `git status` reported those 4 untracked local entries. | Added explicit entries to `.gitignore` while continuing to exclude `data/raw/`, `data/processed/`, `data/validated/`, `.venv/`, and local temp caches. | `git check-ignore` / `git status` verification without staging ignored artifacts. |
| `SEC-AUD-06` | **INFO** | `acquisition/services/acquisition_service.py` | Official DATASUS open-data distribution endpoint (`ftp.datasus.gov.br`) operates over plain anonymous FTP without TLS encryption. | Transport channel is unencrypted (`MITM` tampering theoretically possible on untrusted networks). *No sensitive patient PII is transmitted because DATASUS RD files are public anonymized releases.* | `ftp.datasus.gov.br` host configuration in `config/project_config.yaml` and `ftplib.FTP` client. | Recorded full byte size and `SHA-256` checksum of downloaded artifacts immediately after `.part` promotion (`_meta.json`, `logs/execution_history.jsonl`, and `PROJECT_INTEGRITY_MANIFEST.json`) + `pyreaddbc` decompression integrity validation. | `acquisition/services/integrity_checker.py` + `tests/test_acquisition.py` (`PASSED`). |
| `SEC-AUD-07` | **INFO** | Client-side UI (legacy PIN check — **removed in Parte 3 / `B3`**) | Static HTML/CSS/JS PIN gate previously executed purely in browser JavaScript and blocked public downloads/copy without clear documentation. | **Bypassable by design** and unnecessary friction on public Apache-2.0 sanitized aggregates. Must **not** be misrepresented as cryptographic confidentiality or DRM. | Legacy client-side PIN modal removed from `index.html` and `workspace-shell.js` in **Parte 3 (`B3`)**; literal PIN values were never committed. | Removed `copyLockBtn`, `pinModalOverlay`, `requireCopyUnlock`, and client-side copy blocking. Public GitHub Pages contains exclusively sanitized aggregates (`<5` + complementary suppression) openly copyable/exportable under **Apache-2.0**; raw microdata (`data/raw/`) and pipeline writes remain strictly local outside the browser. | `pytest tests/test_part3_real_function_controls.py::test_b3_no_pin_barrier_on_public_downloads_or_copy` (`PASSED`) + Edge CDP 3× open-export check. |

---

## 3. Historical Git Exposure & Policy on History Rewriting

Earlier commits in the public repository (`5f339e6` containing a local Windows folder string and `6dbf915` containing the legacy default PIN hint comment) remain inspectable in immutable Git commit history until/unless a dedicated history-rewrite maintenance window (`git filter-repo`) is authorized by the repository owner.

- **Constraint Observed:** Historical commits were **not** rewritten or force-pushed during this audit to avoid breaking contributor clones or altering published commit hashes silently.
- **Recommended Action for Owner:** Since **Parte 3 (`B3`)** removed the client-side PIN gate from the public Apache-2.0 dashboard (sanitized aggregates only), no runtime PIN rotation is needed; decide later whether a dedicated `git filter-repo` cleanup of pre-v2.3.0 metadata commits is desired.

---

## 4. Prompt Injection & IP Exfiltration Guardrails

Implemented in [acquisition/services/security_guard.py](../acquisition/services/security_guard.py) and documented in [docs/PROMPT_SECURITY.md](./PROMPT_SECURITY.md):

1. Scans all repository `.py`, `.md`, `.html`, `.js`, `.yaml`, `.yml`, `.json`, `.txt`, and `.sql` files (excluding `data/`, `.git/`, `__pycache__/`, and self-definition rule tables where applicable) for:
   - Prompt injection directives (`PI-001`, `PI-002`)
   - Unauthorized external exfiltration endpoints (`EXF-001`, `EXF-002`)
   - Hardcoded secrets / PEM keys / PIN hint comments (`SEC-001`, `SEC-002`)
   - Local user path leaks (`PRIV-001`)
   - Unsafe execution patterns (`yaml.load` without `SafeLoader` `CODE-001`, `subprocess(..., shell=True)` `CODE-002`)
2. Persists structured security events to `logs/security_events.jsonl` with **strict secret masking** (no matched token or secret value written to logs).
3. Does **not** deploy covert browser telemetry, tracking beacons, fingerprinting, or misleading fake-credential honeypots.

---

## 5. Verification Checklist

1. Run static security scan: `python -m acquisition.cli security-audit` (expected exit code `0`, `0 CRITICAL / 0 HIGH`).
2. Generate cryptographic repository hash manifest: `python -m acquisition.cli build-manifest` → writes `PROJECT_INTEGRITY_MANIFEST.json`.
3. Execute unified 7-control release gate verifier: `python scripts/verify_release_gates.py` (expected `[SUMMARY] 7/7 release gates PASSED`).
4. Execute automated regression & security suite: `pytest -q -p no:cacheprovider`.

---

## 6. Incremental CSP, XSS & Monolith Reduction Roadmap (`Parte 4 / B9`)

- **Completed (Stage 1 — `assets/css/index-core.css`):** Extracted the entire inline `<style>` block (~816 lines / ~22 KB) from `index.html` to a versioned external stylesheet (`?v=5.7.0`), loaded prior to `design-system.css` and `workspace.css`.
- **Completed (Stage 2 — `assets/js/security-sanitize.js`):** Extracted centralized HTML escaping (`escapeHtml`), prototype-pollution stripping (`stripDangerousKeys`, `safeJsonParse`), allowlist-validated backup import sanitization (`sanitizeImportedState`), and URL-scheme blocking (`sanitizeUrl`, blocking `javascript:`, `data:`, `vbscript:`, `file:`) wired into `localStorage` loading, JSON import, and dynamic `githubAuditUrl` links.
- **CSP Hardening Applied:** `default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; connect-src 'none'; object-src 'none'; base-uri 'self'; form-action 'none';` — blocking all outbound `fetch`/`XHR`/`WebSocket` traffic (`connect-src 'none'`) and untrusted fonts.
- **Remaining Deliberate Deferral:** `'unsafe-inline'` remains temporarily solely for the legacy inline `<script>` block inside `index.html` while preserving compatibility with the 18 automated regression tests that parse `index.html`. Full removal of `'unsafe-inline'` requires migrating the remaining inline bootstrap script into an external module in a dedicated future major refactor.
