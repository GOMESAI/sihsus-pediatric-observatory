# Release Notes & Delivery Report — `v2.5.0`

**Project:** Health Data Science & Engineering — SIH/SUS (`DATASUS`)  
**Owner:** Gabriel Gomes da Silva (`GOMESAI`)  
**Release Date:** `2026-12-13` · **Branch:** `v2.5.0-experience-redesign` · **License:** Apache-2.0

---

## 1. Technical Implementation Summary

Version `2.5.0` delivers a non-destructive UX, data-quality, and operational safety evolution over the validated `v2.4.x` pipeline:
- Added a clean bilingual **Project Cover** entry screen introducing the creator profile, transparent pending conceptual-origin note (omitting unverified age), `FINAL PROJECT RELEASE · COMING SOON` completion status backed by `12/132` real temporal coverage, and a two-path **Main Experience Directory**.
- Added **`01 — Executive Analysis`**, an accessible 8-section experience grounded in `README.md` (`01. The Project` through `08. What's Next`) featuring an interactive 6-stage pipeline explorer, a guided Harness transparency module distinguishing static client-side behavior from local Python execution, and 6 contextualized analytical visualizations with explicit Population, Period, Unit (`AIH ≠ unique patient`), and Denominator headers.
- Refined **`02 — Technical Analysis`**, preserving the entire engineering workbench (README, 4-week checklist, methodology, `10+3` dictionary, notebook, deliverables, epidemiological expansion, Harness sandbox, JSON/JSONL import, backup/restore, PIN lock, A4 PDF print) while adding a contextual breadcrumb header and mobile module switcher.
- Implemented an **RPG-inspired Codex & Bottom Journey Navigation System** with a discrete top scroll-reading bar, desktop sticky sidebar + mobile drawer, and fixed bottom progression bar (`Previous`, `Directory`, `Next`, explicit *"Navigation Progress"*) engineered with safe-area padding (`>= 120px` bottom container clearance vs `68px` bar height).

---

## 2. Files Created and Modified

### Created
- `assets/css/experience.css` — Modular dark-navy/cyan + light-theme CSS, Cover, Executive, Technical context bar, RPG bottom navigation bar, mobile-first breakpoints (`320px–1366px`), and `@media print` A4 overrides.
- `assets/js/project-profile.js` — Authoritative creator metadata, omitted optional fields (`age: null`, `projectOriginConception: null`), and single-source metric selector (`getSharedVerifiedMetrics`) reading strictly from the active `DEFAULT_HARNESS_SNAPSHOT` / imported log.
- `assets/js/executive-journey.js` — All 8 accessible bilingual sections, interactive 6-node pipeline diagram, 4-tier static-vs-local Harness clarity cards, guided walkthrough, 6 analytical charts with explicit denominators, limitations, and honest roadmap.
- `assets/js/journey-nav.js` — Orchestrates `cover` / `executive` / `technical` routing, bottom journey bar, scroll indicator, and `EN ↔ PT-BR` / `Dark ↔ Light` state preservation.
- `tests/test_platform_redesign.py` — `7` new automated regression, snapshot-sanitization, typography, and static security checks.
- `docs/RELEASE_NOTES_v2.5.0.md` — This Phase 11 delivery & audit document.

### Modified
- `src/epidemiological_analytics.py` — Fixed Portuguese label `"15 to 17 anos"` → `"15 a 17 anos"` in `AGE_STRATA_ORDER`.
- `acquisition/services/dashboard_sync.py` — Added `_sanitize_epidemio_for_public_snapshot()` stripping raw 13-digit `nAih` values from public HTML snapshots (replacing with non-identifying `recordRef` tokens `SH-01..`) and exposed `pilot_baseline_2024_01` from validated monthly series.
- `acquisition/services/security_guard.py` — Extended scanner coverage to `.css`/`.js`, added `assets/` to `PROJECT_INTEGRITY_MANIFEST.json`, and updated `PIPELINE_RELEASE_VERSION = "2.5.0"`.
- `.gitattributes` — Added `assets/** linguist-documentation` so frontend showcase assets do not dilute Python/SQL detection in GitHub Linguist.
- `index.html` & `PAINEL_ESTUDOS.html` — Integrated modular Cover/Executive/Technical views, hardened JSON/JSONL imports (`MAX_IMPORT_BYTES = 5 MB` + prototype-key stripping `safeJsonParse`), clarified PIN UI deterrence description, fixed dynamic LOS/X60–X84 captioning, removed stale `"35 tests"` text, and synced identical SHA-256 digests.
- `docs/annual_2024_report.md`, `README.md`, `PROJECT_ORIGIN.md`, `PROJECT_METADATA.json`, `PROJECT_INTEGRITY_MANIFEST.json`.

---

## 3. Data-Quality & Security Audit Findings

1. **Public Snapshot Privacy Hardening:** `DEFAULT_HARNESS_SNAPSHOT` previously serialized `<5` raw 13-digit `N_AIH` values inside `annual_analytics.epidemiological_annual.self_harm_x60_x84.detail_rows`. `dashboard_sync.py` now strips raw `nAih` keys from public static snapshots *(raw `N_AIH` value omitted from public release notes under LGPD Art. 14 / ECA)*.
2. **Portuguese Stratum Label Typo:** Corrected `"15 to 17 anos"` → `"15 a 17 anos"` across Python engine, annual report, and embedded snapshots.
3. **Analytical Note Accuracy (`index.html` / `PAINEL_ESTUDOS.html`):** Updated the `DIAS_PERM` caution text so switching between single-month pilot (`X60–X84 n=0`) and 2024 annual cohort (`X60–X84 n<5` Group B) reflects the actual active scope count dynamically under `<5` suppression.
4. **Raw Data & Reconciliation Integrity:** Verified `12/12` `2024` `.dbc` files match `.meta.json` byte sizes and SHA-256 checksums, `15/15` manifests are `COMPLETED`, `5,281` `2024` accepted rows hold `5,281` unique `N_AIH` and `0` missing `DIAS_PERM` or `IDADE_ANOS` outside `0–17`.
5. **Import & Client-Side Security Guardrails:** Enforced 5 MB file limit and `safeJsonParse` prototype-pollution stripping on browser JSON/JSONL uploads; kept classic `<script>` loading (no `type="module"`, zero external CDNs, intact CSP) and explicit client-side PIN deterrence wording.

---

## 4. Verification Results

- **Automated Test Suite (`pytest -v`):** **`44 passed` in `8.36s`** (`0` failed, `0` skipped), including all `37` existing Python/ETL/Harness/Security tests plus `7` new redesign tests.
- **Static Security Audit (`python -m acquisition.cli security-audit`):** `87` files scanned, `CRITICAL: 0`, `HIGH: 0`, `MEDIUM: 0` (`LOW: 2` only in untracked local `PONTO_DE_CONTINUACAO.md`).
- **Headless Microsoft Edge CDP Multi-Viewport Audit (`index.html` & `PAINEL_ESTUDOS.html`):**
  - Tested **`36` view/viewport states** across **`320px`, `375px`, `390px`, `430px`, `768px`, and `1366px`**.
  - **Horizontal overflow:** `0px` max overflow across all `36` checks.
  - **Bottom bar clearance:** `padBottom = 120px`, `barH = 68px` (`0` overlap defects).
  - **Journeys & Interactions:** Cover load, age omission, `exec-01..08` transitions, Section 04 interactive pipeline clicks, Section 05 guided walkthrough, `EN ↔ PT-BR` preservation on `exec-06`, Technical `analytics`/`harness`/`method` views, bottom `Next`/`Directory` navigation, and offline `file://` load of `PAINEL_ESTUDOS.html` all passed with **`0` console errors and `0` uncaught exceptions**.

---

## 5. Known Limitations & Remaining Work

- **Historical Coverage (`12/132`):** Only `2024-01`..`2024-12` (`12` competencies) are acquired and validated; `120` competencies (`2015–2023` and `2025`) remain pending, and **Mode 3 stays locked**.
- **`IDENT` Administrative Domain Check:** Cross-check against full *Manual Técnico Operacional do SIH/SUS* (`SISAIH01`) remains pending before multi-year aggregation.
- **SQL & Power BI:** Relational DDL/queries (`sql/`) are implemented but have not been executed against a live database instance; Power BI `.pbix` remains pending post-historical validation.
- **UI Persistence Note:** Browser verification ran over local `file://` URIs in Edge headless (`http://127.0.0.1` loopback HTTP requests were blocked by the local command sandbox; static HTML/CSS/JS asset paths resolve identically relative to root on GitHub Pages).

---

## 6. Deployment Instructions (GitHub Pull Request Workflow)

Because `main` enforces Pull Request merges (`protect-main-solo`), publish `v2.5.0-experience-redesign` via branch push + PR:

```powershell
cd "<path-to-repository>\Ciência de dados em saúde desenvolvida com suporte de IA"
git push -u origin v2.5.0-experience-redesign
```

Merge the Pull Request in GitHub (confirming CodeQL passes cleanly), then sync local `main`:

```powershell
git checkout main
git fetch --prune origin
git reset --hard origin/main
git branch -D v2.5.0-experience-redesign
git status
```
