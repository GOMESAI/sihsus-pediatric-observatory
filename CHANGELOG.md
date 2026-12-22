# Changelog

All notable changes to **SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)** *(formerly `Health Data Science & Engineering — SIH/SUS`)* are documented in this single chronological log. Detailed first-person provenance lives in [docs/AUTHOR_DEVELOPMENT_DIARY.md](./docs/AUTHOR_DEVELOPMENT_DIARY.md).

## [Unreleased — Local Branches, Pending Push/PR] *(Partes 1–5)*
### Fixed & Added (Strictly Local — Not Yet Pushed/Merged/Released)
- **Parte 1 — Correção Auditada (`fix/part1-privacy-p0-complementary`, `2026-12-21`):** Configured permanent Twin Judges (`.agent/rules/twin-judges-protocol.md` + `docs/TWIN_JUDGES_LEARNING_LOG.md`), upgraded `src/privacy_filter.py` to `v2.0.0` (distinct `"<5"` vs `"suppr."`, linear interval-feasibility checking across 1D/2D/time-series/factorial/CID-10/LOS surfaces, rebuilt `drilldown_rows` from masked matrices, zero raw `1–4` in `monthly_series` and `highlights`, cross-surface sync across `ms132`/`ms2024`/`pilot_baseline`/`highlights`, cleared derivable `mean_los_cap_v`/`pct`), fixed UI suppressed-cell display in `index.html`, closed derivation leaks across docs/tests/diary (`A1–A4`), added `3` new adversarial tests (`113` total), and recorded **Diary Entry 37**.
- **Parte 1 (`fix/part1-doc-privacy-hardening`, `44ffe1e`):** Primary `<5` + complementary `supr.` suppression, cleared derivable `%`/`DIAS_PERM` means, and removed rare individual alert codes across 18 public docs/JS files + `index.html` outside snapshot; added adversarial Markdown privacy test + **Diary Entry 30** with additive LGPD/ECA Errata (historical entries preserved verbatim).
- **Parte 2 (`fix/part2-ssot-semantics-bridge`, `05e6a7d`):** Unified official EN/PT-BR title (`index.html <title>`, `docTitle`, governance headers), SSOT version (`v5.7.0`), test/manifest/diary counts, fixed `"Peak Prevalence Months"` / `"Epidemiological Prevalence Highlights"` and deprecated active `"Quantum Research Workspace"` wording; prepared local unpublished `docs/legacy_pages_bridge/` (Option A chosen — no extra stub repo) and `docs/RELEASE_NOTES_v5.7.0.md` draft + **Diary Entry 31**.
- **Parte 3 (`fix/part3-live-ui-filters-a11y`, `525d30a`):** Live headless Edge CDP desktop/mobile QA fixed `375px` topbar hamburger/search overlap (`overlap: false`), localized PT-BR badges (`EXECUTIVO`, `TÉCNICO`), `.ws-save-pill` (`role="status"`), Executive cover copy + 3 quick-action pills, responsive `.epi-filter-grid` (`↺ Limpar / Reset`, `SEXO` privacy note, `2024 + F32 → n=55`), `depressão`/`depressao` search index keywords, `docs/WORKBENCH_VS_PUBLICATION_DECISION.md` + **Diary Entry 32**.
- **Parte 4 (`fix/part4-governance-provenance`, `90049c4`):** Added complete A/B/C provenance matrix (`docs/PROVENANCE_MATRIX_ABC.md`), executable governance/CodeQL/Dependabot routine (`docs/GOVERNANCE_AND_SECURITY_ROUTINE.md`), unpublished GitHub profile polish draft (`docs/GITHUB_PROFILE_POLISH_PLAN.md`), updated `CONTRIBUTING.md`, `SECURITY.md`, `.github/workflows/ci.yml` (`fix/**`), and **Diary Entry 33**.
- **Parte 5 (`feat/part5-scientific-increments-blueprints`):** Added isolated zero-dependency prototype module `src/scientific_increments.py` (exploratory intercensal `0–17y` denominators scaling `IBGE t/6579` with `2023` flagged missing, direct age standardization vs. MG Censo 2022, Mann-Kendall + Theil-Sen trend `S=43, Z=3.29, p=0.001003, +11.111 AIHs/yr`, and `Q1–Q4` Chi-square `χ²=21.218, p=0.000095` — all strictly non-causal), `docs/PART5_SCIENTIFIC_INCREMENTS_AND_BLOCKERS.md` (proving `132/132` raw DBCs `1,070.0 MB` are already local while `B/C 132m` remains paused for explicit authorization, `TABNET`/`SINAN`/`SIVEP-Gripe`/`SIM` external validation plan, and isolated `ICSAP/CSAP` `Portaria 221/2008` design), complementary `RACA_COR` suppression (`02 Preta = supr.`), `tests/test_part5_scientific_increments.py` (**`109`** pytest, **`158`** SHA-256 artifacts), and **Diary Entry 34**.

## [5.7.0] — 2026-12-19 *(merged PR #25, `592bc3c`)*
### Changed
- **Global Backlit Editorial Design System (`design-system.css` & `workspace.css`):** Extended ambient backlighting, crisp gradient hairlines, radial halos, balanced larger headings, and smooth hover depth to `.q-card`, `.q-card.glow`, `.kpi-tile`, `.ws-page-header`, and `.pub-card` (`.is-cyan/amber/emerald/indigo/violet/rose`) across all **47** routes.
- **Government Brief Upgrade (`overview/government-brief`):** Adopted the full `.pub-shell` / `.pub-hero` / `.pub-card` layout with dynamic SSOT counts (`104` tests, `29` diary entries), crisp numbered decision cards `01–08`, and backlit 5-minute briefing script.
- **Five Dedicated Technical/Audit/Docs Pages (P1-4 Fix):** Replaced the stale generic fallback card (which had hardcoded `136` artifacts and `102` tests) with dedicated, evidence-linked pages for **`engineering/validation`**, **`engineering/qa`**, **`engineering/integrity`**, **`docs/technical-docs`**, and **`audit/exports`** (`145` SHA-256 artifacts, `104` Pytest checks).
- **Editorial & Casing Fixes:** Removed mid-sentence ALL-CAPS (`NÃO`/`NOT`) across Study A, Study C, Government Brief, and `index.html` checklist hints; fixed `"Série Mensal, SQL & Prevalência Anual"` (`index.html:1504`); synced stale `102 tests` → `104` and `v5.5.0` fallbacks; appended **Entry 29** to `docs/AUTHOR_DEVELOPMENT_DIARY.md` (`01–28` preserved intact).

## [5.6.1] — 2026-12-19 *(merged PR #24, `d776774`)*
### Changed
- **Families & Public Page Editorial & Backlit UI (`overview/public-plain`):** Removed `(Linguagem Simples)` / `(Plain Language)` suffix from route titles/buttons; fixed mid-sentence uppercase `"NÃO"` (`"O que estes números não significam"`); upgraded numbered section headings (`01 · Principais achados de 2024`, `02 · Limites e interpretação correta`, `03 · Impacto social e rede de apoio`) with larger, cleaner typography and pure-CSS ambient backlighting (`.pub-hero`, `.pub-card.is-cyan/amber/emerald`, `.pub-help-grid` for `188 · CVV`, `UBS / CAPS`, `192 · SAMU`); bumped SSOT cache-busting to `v5.6.1`; recorded **Entry 28** in `docs/AUTHOR_DEVELOPMENT_DIARY.md`.

## [5.6.0] — 2026-12-19 *(merged PR #23, `4be0bef`; Release `v5.6.0`)*
### Fixed (P0 Privacy & Link Audit)
- **P0-1 Real Embedded Snapshot Privacy Leak:** Sanitized **`DEFAULT_HARNESS_SNAPSHOT`** inside `index.html` (`623` primary `<5` + `25` nested `cid10_semantic` `<5` cells masked to `"<5"`, **`20` complementary cells (`>=5`)** masked to `"suppr."` including `2024-04`, `2019 F32–F33`, and `2024 5–9y` age total to block `1+1=2` deduction, and **`411` sibling percentages/rates** cleared to `null`). Sanitized hardcoded JS Sandbox arrays (`3`, `1`, `1`, `3` → `null`) and fixed neutral dashed bar widths so height never reveals magnitude. Added `tests/test_adversarial_privacy_audit.py`.
- **P0-2 Old Pages URL (`HTTP 404`):** Confirmed `https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/` returns `HTTP 404 Site not found` while `https://gomesai.github.io/sihsus-pediatric-observatory/` returns `200 OK` and GitHub profile Website is already correct; documented optional bridge-repo strategy awaiting explicit authorization.
### Fixed (P1 Filters, SSOT, Language & Semantics)
- **P1-1 Working Aggregated Filters & Accent-Insensitive Search:** Added Unicode NFD `foldText()` to `assets/js/search-index.js` and `renderAnalytics()`; wired `epiFilterDim`, `epiFilterAge`, `epiFilterYear`, and `epiFilterQuery` directly to aggregated public matrices (showing exact matched denominator, e.g. `F32–F33: n=55`, never `115`); honestly disabled `epiFilterPlaus` in row-stripped public mode with explanation; unified `fmtPub()`/`fmtPct()` with PT-BR decimal commas and `.` thousands.
- **P1-2 SSOT & Scientific Semantics:** Bumped SSOT to `5.6.0` (`103` automated `pytest` tests); fixed stale footer `v4.1.0`, `99 pytest` in `government-brief`, `Pre-Git → v5.2.0` in `build-journal`, diary H1 `→ v5.4.0`, and removed `"Prevalence Highlights"` / `"Mês de Maior Prevalência"` / `"Grupo Etário de Maior Incidência"` in favor of hospital AIH volume labels.
- **P1-5 Diary Provenance:** Added **Entry 27** to [docs/AUTHOR_DEVELOPMENT_DIARY.md](./docs/AUTHOR_DEVELOPMENT_DIARY.md) preserving Entries `01–26` verbatim.

## [5.5.0] — 2026-12-19 *(Scientific Repositioning & Repository Rename)*
### Changed
- Adopted scientific repository name & slug **`sihsus-pediatric-observatory`** — **EN:** *SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)* · **PT-BR:** *Observatório Pediátrico de Internações SIH/SUS (0–17 anos, 2015–2025)* — replacing the legacy `refactored--Data-science-in-healthcare-Project-` slug across `PROJECT_METADATA.json`, `CITATION.cff`, `README.md`, `index.html`, `assets/js/project-profile.js`, `assets/js/workspace-shell.js`, `acquisition/services/security_guard.py`, `src/epidemiological_analytics.py`, `AUTHORS.md`, `COPYRIGHT.md`, and `docs/SECURITY_AUDIT.md`.
- Upgraded `pyyaml>=6.0.5` (`CVE-2026-142207`) and `pyreaddbc>=2.0.4`, restored `duckdb>=1.4.4,<2.0.0`, and set `open-pull-requests-limit: 0` for routine Dependabot version-bump PRs (`v5.4.3`, `95eb3ce`) to preserve SHA-256 manifest parity while keeping security alerts active.
- Bumped SSOT version to `5.5.0` (including `?v=5.5.0` cache-busting) and recorded **Entry 26** in [docs/AUTHOR_DEVELOPMENT_DIARY.md](./docs/AUTHOR_DEVELOPMENT_DIARY.md).

## [5.4.0] — 2026-12-19 *(merged PR #8, `6ac1629`; hardened in `feat/v5.4.1-risk-hardening`)*
### Added (Risk Hardening — `feat/v5.4.1-risk-hardening`)
- Fixed CI clean-clone failure in `tests/test_coverage.py` (`has_local_raw` guard), removed duplicate `.github/workflows/codeql.yml` (keeping GitHub Default CodeQL Setup), added `requirements.lock`, `scripts/verify_release_gates.py`, and `docs/RISK_REGISTER_AND_MITIGATIONS.md` (`R1–R10`).
### Added (P1 Scientific Revalidation, Government Brief & Public Plain-Language Layer)
- **Official IBGE Censo 2022 Pediatric Denominators (`config/ibge_censo_2022_pediatric.json`):** Montes Claros `97,905` (`0–17y`) & Minas Gerais `4,517,400` (`0–17y`) retrieved from official SIDRA API (`t/9514` & `t/6579`).
- **Exact Garwood Poisson 95% CI Rate Engine (`src/population_rates.py`):** Zero external scientific dependencies, strict `<5` suppression of both counts and rates/CIs (`11.75/10k` MOC Cap. V, `43.67/10k` `15–17y`, `9.21/100k` MG Scorpionism, `3.32/100k` MG COVID-19).
- **Bronze `RACA_COR` Equity Support (`core/bronze.py`) & Scientific Report (`docs/SCIENTIFIC_REVALIDATION_P1.md`):** Year-by-year completeness (`RACA_COR` `72.5% → 100.0%`; `DIAGSEC1` `8.5%–12.7%`), nominal `VAL_TOT` (`R$ 133.84` vs `R$ 1,545.13`), residence vs occurrence (`>99%` Cap. V; outside-municipality `<5` & complementary `suppr.` protected), external validation plan (`SINAN`/`SIVEP-Gripe`/`SIM`), `ICSAP/CSAP` separation, and CEP waiver basis.
- **Two New Bilingual Pages:** `overview/government-brief` (`<60s`, 8 decision questions, 5-min briefing script, printable A4) and `overview/public-plain` (zero-jargon family guide + free public help lines `CVV 188`, `CAPS`, `UBS`, `SAMU 192`).
- **Tests:** `tests/test_p1_ibge_rates_and_pages.py` (`102` total `pytest` checks).

## [5.3.0] — 2026-12-19 *(branch `feat/v5.3-p0-credibility-privacy`)*
### Fixed (P0 Credibility, Privacy & Mobile UX)
- **Strict `<5` Small-Cell Suppression:** Masked March 2024 Cap. V (`4 → <5` in bar + tooltip), 2024 `<1y` and `1–4y` Cap. V age counts (removing back-calculable `%`), `X60–X84` (`3 → <5` in Chart 4 prose/bar and Sandbox funnel/JSON receipt), and Chart 6 small counts.
- **Single Source of Truth:** Removed stale `37 tests` references from `index.html`, bumped all active files + `?v=5.3.0` cache-busting to `5.3.0`, and added `tests/test_p0_ssot_and_privacy.py`.
- **Outlier Errata & Cleanup:** Removed outdated `Outlier` from active UI bio/cards, search keywords, and navigation metadata; preserved historical diary entries intact with an additive Errata (`2026-12-19`).
- **Mobile PT-BR Topbar Fix:** Fixed `16px` horizontal overflow (`⚙ Ferramentas ▾`) at `375×812` and increased sticky topbar opacity so text does not bleed through.
- **Workbench vs. Publication:** Added clear `localStorage`-only Internal Workbench banners to checklists/deliverables and read-only official clickable links (`DATASUS`, `IBGE`, `WHO ICD-10`, `LGPD`, `ECA`, `SVSA/MS`) in Sources.
- **Navigation, Search & Chart Count:** Root URL without `#hash` always opens the official Cover (shared links unaffected by `localStorage`), fixed EN+PT duplication in search excerpts, updated `"Six/Seis"` → `"Eight/Oito"` analytical charts, and replaced generic `"No records"` with an honest child-privacy explanation when row-level records are withheld.
### Added (CI & Governance)
- Added `.github/workflows/ci.yml` (`pytest`, `security-audit`, privacy check), `.github/workflows/codeql.yml`, `.github/dependabot.yml`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `CITATION.cff`, and this unified `CHANGELOG.md`.

## [5.2.0] — 2026-12-18 *(branch `feat/v5.2-lens-niche-sandbox`)*
- Lens switcher (`Executive / Technical`) above the 3 Niche Cards, clean Executive prose with `.ws-method-highlight`, per-niche Menu Especial Sandbox (`preserveLens: true`), `?v=5.2.0` cache-busting, `951 → 715` fix, Study A pilot age fix (`5–9y: 1, 10–14y: 3`), honest B/C `PENDING_LOCAL_BATCH_132_DBCS` notices, and Diary Entries 17–19.

## [5.1.0] — 2026-12-18 *(merged PR #7, `ce5865b`)*
- Luminous observatory Cover, CSP-safe international SVG symbols (`assets/js/niche-icons.js`), and symmetric 6-section Study A/B/C hub routes.

## [5.0.0] — 2026-12-18 *(merged PR #6, `c932bc8`)*
- 7 deterministic preventive barriers, shared `core/` Neutral Bronze (`DuckDB 1.5.6`, `Pandera 0.37.1`), `studies/` A/B/C (`0–17y` strictly), Menu Especial checkpoint, pre-wired `bi/sihsus_analytics.pbip` (`8` M partitions, `26` DAX, `20` visuals), and gzip local preview server.

## [4.1.0 – 4.1.2] — 2026-12-14
- 11-block ICD-10 semantics & forensic `F012` SIGTAP audit, Two-Environment child privacy (`<5`), `AUTHOR_DEVELOPMENT_DIARY.md` + permanent 13-trigger sync protocol, Git-native `.pbip`, formal readmission boundary, and Executive↔Harness↔Audit navigation fix.

## [4.0.0 – 4.0.1] — 2026-12-13
- 100% English repo structure (bilingual UI intact), SQLite Star Schema (`SQL == Python`, `10/10`), factorial profile, full `2015–2025` (`132/132` months, `46,134` AIHs, `715` Cap. V), and `BUILD_JOURNAL.md`.
