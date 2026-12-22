# Release Notes Draft — `v5.7.0` *(Awaiting Tag/Release Authorization)*

**Status:** **DRAFT PREPARED — NO TAG OR GITHUB RELEASE PUBLISHED YET.**  
**Repository:** `https://github.com/GOMESAI/sihsus-pediatric-observatory`  
**Live Panel:** `https://gomesai.github.io/sihsus-pediatric-observatory/`  
**Project Name:** SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)

## Summary of Changes Included Since `v5.6.0`
1. **`v5.6.1` (merged PR #24, `d776774`):** Backlit editorial redesign of *Para Famílias e Público* (`overview/public-plain`), removed `(Linguagem Simples)` suffix, fixed mid-sentence `NÃO`.
2. **`v5.7.0` (merged PR #25, `592bc3c`):** Global backlit editorial design across all 47 routes, upgraded *Government Brief*, 5 dedicated technical/audit/docs pages (`engineering/validation`, `engineering/qa`, `engineering/integrity`, `docs/technical-docs`, `audit/exports`).
3. **Parte 1 (`fix/part1-doc-privacy-hardening`, `44ffe1e`):** P0 public documentation & UI privacy hardening (`<5` primary + `supr.` complementary suppression, cleared derivable `%` and `DIAS_PERM` means, removed rare individual ICD-10 alert codes across 18 public docs/JS + `index.html` outside snapshot, added adversarial Markdown test, Diary Entry 30 + LGPD/ECA Additive Errata).
4. **Parte 2 (`fix/part2-ssot-semantics-bridge`):** Unified SSOT version (`v5.7.0`), test count (`106`), diary entry count (`31`), official title (`SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)` / PT-BR equivalent) across HTML `<title>`, `docTitle`, `README.md`, `BUILD_JOURNAL.md`, `AI_DISCLOSURE_AND_PROVENANCE.md`, and governance headers; fixed `"Peak Prevalence Months"` / `"Epidemiological Prevalence Highlights"` and unverified `"Quantum Research Workspace"` active jargon; added ready-to-deploy `docs/legacy_pages_bridge/` kit (not deployed without authorization).

## Audited Remediation Milestone — `2026-12-21` *(Merged on `main` `3e37025` · Local Release Record)*
Recorded locally for inclusion in the next tag/release update (no tag or GitHub Release published yet):
1. **[PR #29](https://github.com/GOMESAI/sihsus-pediatric-observatory/pull/29) (`b751e23`) — Parte 1 (`A1–A4`):** Privacy filter `v2.0.0` (strict `"<5"` primary vs `"suppr."` complementary suppression, linear interval-feasibility checking, rebuilt `drilldown_rows`, zero raw `1–4` payloads, cross-surface anti-derivation parity across JSON/Markdown/Diary).
2. **[PR #30](https://github.com/GOMESAI/sihsus-pediatric-observatory/pull/30) (`8092792`) — Partes 2–5 (`A2, A5–A8, B1–B10, C1–C5` + `P2-1`):**
   - `2024-01` newest-first log reconciliation (`14,430,324 / 298,329 / 46,134`), `MOC 314330` scope, niche parity & SSOT (`36f6083`).
   - Real Sandbox controls, integrated filters, open Apache-2.0 exports, distinct pages & clean bilingual search (`3de95b6`).
   - `7/7` dynamic repo-wide release gates, CI `requirements.lock`, CSS/XSS extraction, hardened CSP & WCAG AA (`6a1b548`).
   - Hero legibility (dark/light × PT/EN), bilingual concordance (`132` localized `.toLocaleString()`), mobile perf (`animatedElements 18→4`, `heroOverlaysActive true→false`), `docs/legacy_pages_bridge/README.md` Option A decision & final 23-item inventory (`62bb561`).
   - Formal author acceptance of intentional residual **`B9`** (`c3b5326`) & CI YAML step-name quoting fix + `yaml.safe_load()` test hardening (`4bc8af5`).
3. **[PR #31](https://github.com/GOMESAI/sihsus-pediatric-observatory/pull/31) (`3e37025`) — Pós-Merge Live Pages Fix:** Aligned Quality Assurance UI release-gates badge & copy (`6/6 → 7/7`, `Six/Seis → Seven/Sete`, `SSOT, Lockfile & Active UI Hygiene`) in `assets/js/workspace-shell.js` with regression assertion in `tests/test_part4_engineering_gates_a11y.py`.
4. **Twin Judges Post-Merge Cryptographic Audit (`main` `3e37025`):**
   - Verdict: **`APROVADO`** (`0` P0 · `0` P1 · rubric **`9.7–10.0/10`** across all 7 dimensions).
   - Parity confirmed: `local main == origin/main == GitHub API == Live Pages` (`3e37025952eecfde4426f3aa2d5298c3cb3f23a0`, tree `f88d27f7a67bdb2dd4f74fcf11b2e94f7bd66fa6`, `181/181` tracked files, `168/168` SHA-256 manifest hashes, `9/9` `raw.githubusercontent.com` + `5/5` `gomesai.github.io` byte-for-byte matches, zero microdata/secrets).
   - GitHub Actions `3/3` `completed / success`: `CI — Quality, Privacy & Security` (`50961780060`), `Push on main`/CodeQL (`50961778808`), and `pages build and deployment` (`50961778723`).
   - Inventory (`docs/FINAL_AUDIT_INVENTORY_2026_12_21.md`): **`22` CLOSED · `1` INTENTIONAL PARTIAL ACCEPTED (`B9`) · `0` UNVERIFIED**.
   - First-person historic milestone recorded in `docs/AUTHOR_DEVELOPMENT_DIARY.md` (**`MARCO HISTÓRICO DO OBSERVATÓRIO` / Entrada `42`** — including Twin Judges learning Q&A, structural AI-agent readiness vision, and permanent blocking rule **`R-DIARY-01`** across `.agent/rules/diary-sync-protocol.md`, `.agent/rules/twin-judges-protocol.md`, `docs/DIARY_SYNC_PROTOCOL.md`, and `docs/TWIN_JUDGES_LEARNING_LOG.md`, totaling `31` permanent rules).
   - **Chronological Triad Evolution (Entrada `43` / Twin Judges Entry `09`):** Integrated permanent **3rd Judge** (`.agent/rules/triad-harness-designer-judge.md`: `Juiz Harness & Design Científico` for deterministic micro/macro public-health data + accessible luminous scientific web design), upgraded Judges 1 & 2 (`.agent/rules/twin-judges-protocol.md`), documented 10 peer-reviewed/institutional standards + 6 senior open-source references (`docs/SCIENTIFIC_AND_ENGINEERING_FOUNDATIONS_TRIAD.md`), and added `+7` permanent rules (`R-DATA-01..03`, `R-VIZ-01..03`, `R-TRIAD-01` → **`38` permanent rules**, **`43`** diary entries, **`170`** SHA-256 artifacts).
5. **Backlog Recorded for Future Version (`P2`):** Expand `generate_project_integrity_manifest()` allowlist in `acquisition/services/security_guard.py` (`scripts/`, `requirements.lock`, `CHANGELOG.md`, `CITATION.cff`, `CONTRIBUTING.md`) and plan modular extraction of the legacy inline `<script>` bootstrap to remove `'unsafe-inline'` (`B9`).

## Verification Gates (Local & `main` `3e37025`)
- `scripts/verify_release_gates.py`: `7/7 PASS`
- `pytest -q -p no:cacheprovider`: `135/135 PASS` *(merged on `main` `3e37025`; historical Parte 2 `05e6a7d` ran `106/106`)*
- Scientific guardrails enforced: `AIH ≠ unique patient` · `X60–X84 ≠ confirmed suicide attempt` · `MUNIC_RES ≠ MUNIC_MOV` · `inpatient AIH count ≠ incidence/prevalence`.

## Publication Gate
Tagging `v5.7.0` (or `v5.7.1`) and publishing a GitHub Release are intentionally paused pending explicit author authorization.

> **Update (`2026-12-22`, local branch `docs/etapa0-external-audit-diary`):** Following the external guided audit (`Muse`, 21–22/12/2026) and blind refutation, **`Ma'at (Auditor)`** placed an active **`VETO ABSOLUTO`** (`D1=0`, `D5=0`, `D7=0`) against closing, broad disclosure, release, or displaying any `VERIFIED EVIDENCE` seal until P0/P1 findings are remediated. Official Triad identities adopted: **`Ptah (Executor)`**, **`Ma'at (Auditor)`**, and **`Thoth (Assinatura/Expansão/Evidência Pública)`**.
