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

## Verification Gates (Local)
- `scripts/verify_release_gates.py`: `7/7 PASS`
- `pytest -q -p no:cacheprovider`: `135/135 PASS` *(updated locally in Parte 5 — `fix/part5-text-science-final-audit`; historical Parte 2 `05e6a7d` ran `106/106`)*
- Scientific guardrails enforced: `AIH ≠ unique patient` · `X60–X84 ≠ confirmed suicide attempt` · `MUNIC_RES ≠ MUNIC_MOV` · `inpatient AIH count ≠ incidence/prevalence`.

## Publication Gate
Tagging `v5.7.0` and publishing a GitHub Release are intentionally paused pending explicit author authorization.
