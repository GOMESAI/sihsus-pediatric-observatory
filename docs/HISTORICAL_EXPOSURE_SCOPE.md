# Historical Exposure Scope & Threat Model (`H1` — Forward-Only Hardening)

- **Date:** `2026-12-27`
- **Base Commit Audited:** `74a86e3de270655ea51b47f8f1edf33e7ed8cc4e`
- **Branch:** `fix/p0-privacy-max-suppression`
- **Origin:** External audit guided and reviewed by the developer (Gabriel Gomes da Silva) — **not** peer review, **not** formal external validation, and **not** institutional endorsement.
- **Seal Status:** **`IN DEVELOPMENT`** (`em desenvolvimento`)

---

## 1. Decision Adopted (`H1` — No Destructive History Rewrite)

Following the developer's Stage 0 decision (`2026-12-27`), the observatory applies **forward-only privacy hardening (`H1`)** at `HEAD` without rewriting public Git history (`git filter-repo` / force-push). Rationale:
- Rewriting `170` reachable commits across `56` branches and tag `v5.6.0` would invalidate every historical SHA cited in `PROJECT_INTEGRITY_MANIFEST.json`, the chronological diary, PDF exports, CI runs, and GitHub Actions logs, without removing public forks, browser caches, or external source records.
- No PDF, model, or instruction document is deleted solely because it predates this rule when its source code/Markdown line can be corrected and regenerated cleanly (`export_diary_pdf.py`, `dax_measures.dax`, `model.bim`, `METHODOLOGY.md`, `README.md`, `README.pt-BR.md`).

---

## 2. Historical Artifacts Audited (Opaque Record — Zero Exact Protected Values)

| Artifact / History Slice | Scope Observed at `74a86e3` | Status / Action |
| --- | --- | --- |
| **`index.html` (`69` commits)** | **`26` pre-hardening commits** (`1f0c6b2`, `2026-12-09` through `e4a9212`, `2026-12-19`) contained raw `1–4` integers in `DEFAULT_HARNESS_SNAPSHOT` across `27` JSON paths (before the `2026-12-20` `<5` shield). `HEAD` contains **`0`** raw `1–4` AIH counts. | **Out of scope for destructive rewrite (`H1`).** Documented transparently here; superseded by hardened `HEAD`. |
| **`assets/js/thoth-wave-data.js` (`6` commits)** | **`0`** commits with raw `1–4` AIH counts (`9f643ea`..`7c89b67`). Prior versions used `lt5_includes_zero = false` (`1–4` only). | **Superseded at `HEAD`** by `lt5_includes_zero = true` (`0–4`), full `[0, 4]` M1+M2 protection, and disjoint `RACA_COR` blocks. |
| **`assets/js/bc-series-data.js` (`5` commits)** | **`0`** commits with raw `1–4` AIH counts (`48ade2f`..`7c89b67`). Prior versions used `lt5_includes_zero = false`. | **Superseded at `HEAD`** by `lt5_includes_zero = true`. |
| **Claim *"exact count of 3 in a 9-AIH pilot"*** | **`0` commits** across all `170` reachable commits (`STRICT_9_AIH_COMMITS = 0`). Pilot `2024-01` contains `10` Chapter V AIHs with `F32–F33` suppressed (`supr.`) and other `F00–F99` masked (`<5`). | **`NOT REPRODUCED`** in repository history; `index.html:1181` adjacent `0` corrected to `<5`. |
| **Audit Markdown docs (`2026-12-12/13`)** | `EPIDEMIOLOGICAL_EXPANSION.md`, `clinical_plausibility_audit_2024.md`, and `clinical_plausibility_audit_2015_2025.md` displayed literal `0` beside `<5`/`supr.`. | **Corrected in-place** on `fix/p0-privacy-max-suppression`. |
| **Bilingual Diary PDFs (`docs/exports/*.pdf`)** | Regenerated deterministically from `docs/AUTHOR_DEVELOPMENT_DIARY.md` via `scripts/export_diary_pdf.py` (uses Chrome print-to-PDF; partial `zlib` scan found `0` legacy `lt5_includes_zero = false` / `>96%` leaks). | **Retained & hardened** via stricter `SAFETY_PATTERNS`; no deletion needed. |
| **Brand images (`assets/brand/*.png`, `*.jpg`)** | Visually inspected: `panel-cover-v2-neon.png`, `panel-niche-b-v2-neon.png`, `triad-seal-in-development.png`, `triad-seal-official-reference.jpg` contain **`0`** small cells (`0–4`). | **Retained intact.** Note: `triad-seal-official-reference.jpg` (`VERIFIED EVIDENCE`) is archival provenance only and is **not** rendered on the live panel. |
| **Official DATASUS Dictionary (`IT_SIHSUS_1603.pdf`)** | Public Ministry of Health layout dictionary (schema only, zero AIH counts). | **Retained intact.** |
| **Branches (`56`) & tag (`v5.6.0`)** | Existing remote refs remain intact under `H1`; pruning obsolete refs or executing `git filter-repo` requires a separate explicit authorization and backup bundle. | **Documented; untouched under `H1`.** |

---

## 3. Threat Model & Non-Absolute Guarantee (Amendment G)

- **What suppression protects:** every **current publication surface** served or exported by this observatory (`index.html`, JS payloads, SVG charts, CSV downloads, Power BI DAX/BIM, Markdown documentation, README PT/EN, and regenerated diary PDFs) enforces `<5` = `0–4` (`lt5_includes_zero = true`) and full `[0, 4]` protection under both `M1` (`suppr. ≥ 0`) and `M2` (`suppr. ≥ 5`).
- **What suppression CANNOT guarantee:**
  1. **Public primary source:** DATASUS `RDMG*.dbc` microdata and TabNetBD are openly published by the Brazilian Ministry of Health and may allow independent tabulations outside this observatory.
  2. **Pre-`2026-12-20` Git history & third-party copies:** historical commits (notably `26` commits of `index.html` from `2026-12-09` to `2026-12-19`), forks, web archives, screenshots, or previously downloaded copies are not erased by forward-only hardening (`H1`).
  3. **Absolute anonymization:** statistical disclosure control reduces indirect re-identification risk (`LGPD Art. 14`, `ECA`); it makes **no** claim of zero mathematical risk against external auxiliary data linkage.
  4. **Sparse multi-cell residual sums (`MAAT-P2-05`):** even when every individual `<5` cell retains full `[0, 4]` feasibility internally under `M1` and `M2`, several sparse multi-cell groups have small combined residuals (`≤4`–`6` across 2–11 suppressed cells): Study C deaths (`2023–2025`), Study C `2025` older strata (`10–14` + `15–17`), Study A `2020-Q1`, `2023` youngest strata (`<1` + `1–4` + `5–9`), `<1y` column (`2015–2025`), and `2017-Q4`. If an attacker held external exact counts for sibling cells in those sparse groups, the remaining suppressed value(s) could be narrowed. No raw `1–4` counts are published here.

---

## 4. Rollback & Alternative (`H2`)

- **Rollback of `fix/p0-privacy-max-suppression`:** `git checkout main && git branch -D fix/p0-privacy-max-suppression`.
- **Alternative `H2` (not executed):** surgical `git filter-repo` rewrite of the `26` pre-`2026-12-20` `index.html` commits + force-push + GitHub Support GC request. Requires separate explicit written approval from the developer, offline mirror backup, and full re-anchoring of manifests, tags, branches, and diary SHA citations.
