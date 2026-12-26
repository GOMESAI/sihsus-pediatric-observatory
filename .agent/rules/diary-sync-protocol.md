---
trigger: always_on
description: Mandatory post-verification synchronization of the Development Diary for all relevant project updates
---

# Permanent Continuous Development Diary Synchronization Rule

Whenever an agent or contributor performs a relevant technical, methodological, architectural, privacy, documentation, or quality update in this repository, it MUST evaluate historical relevance and synchronize `docs/AUTHOR_DEVELOPMENT_DIARY.md` (and `docs/BUILD_JOURNAL.md` for major releases/milestones) **AFTER** execution and deterministic verification, never before confirmation.

## 13 Mandatory Relevance Triggers
Evaluate and update the diary whenever any of the following occurs:
1. Creating or modifying a Python, SQL, Power BI, or frontend module (`src/`, `acquisition/`, `sql/`, `bi/`, `assets/`, `index.html`).
2. Changing system architecture or the ETL / acquisition pipeline.
3. Fixing a functional, mathematical, privacy, or UI/layout bug.
4. Implementing a new analytical, operational, or visualization feature.
5. Modifying public dashboards, workspace navigation, or interactive sandboxes.
6. Changing validation, plausibility, or reconciliation criteria.
7. Executing a new scientific, clinical, or epidemiological investigation.
8. Modifying schemas, SQLite warehouse structures, or Parquet/CSV exports.
9. Implementing or tightening child privacy, LGPD/ECA, or security controls.
10. Adding or running relevant automated test suites or headless browser QA.
11. Making or revising methodological decisions (never erasing superseded decisions).
12. Identifying new data limitations, coding anomalies, or operational risks.
13. Reorganizing repository documentation or governance manifests.

## Mandatory 10-Step Post-Verification Execution Protocol
1. **Identify what actually changed** (compare diffs, do not rely on intent alone).
2. **Verify files, modules, and commits involved** (use relative paths only; never expose local Windows usernames).
3. **Record context and motivation** (what problem or gap triggered the work).
4. **Document the concrete implementation** cleanly in plain, technically accurate language.
5. **Link verified tests and evidence** (`pytest` count, `security-audit`, `audit_public_artifact_privacy`, Edge CDP QA).
6. **Record actual observed outcomes** (distinguishing verified behavior from planned/partial items).
7. **Update `docs/AUTHOR_DEVELOPMENT_DIARY.md` in first person (`eu`)** preserving strict narrative integrity:
   - Never invent dates, quotes, personal experiences, or unverified claims.
   - Distinguish `[Registro original do autor]`, `[Registro técnico verificado]`, `[Reconstrução retrospectiva]`, and `[Limitação documental]`.
8. **Verify privacy compliance & file integrity:** run `audit_public_artifact_privacy(...) == []` (zero `N_AIH`, `NASC`, `nascYm`, `CNES`, `CEP`, `CPF_AUT`, or local host paths).
9. **Confirm repository consistency** across `README.md`, `index.html` (`sync-dashboard`), `PROJECT_METADATA.json`, `manifests/auditable_files_inventory.json`, and `PROJECT_INTEGRITY_MANIFEST.json`.
10. **Regenerate both bilingual chronological diary PDFs** via `python -m acquisition.cli export-diary-pdf --lang both` (enforces fail-closed PII/path/secret/anti-oracle checks and writes `docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf` and `_EN.pdf`) before running `build-manifest`.

**Strict Prohibition:** Never record a planned, partial, or unvalidated feature as completed in the Development Diary.

## Permanent Non-Negotiable Rule — `R-DIARY-01` (Mandatory First-Person Diary Gate)

Effective `2026-12-21` (instituted in Diary **Entry `42`**):
1. **Every verified change** affecting code, pipeline, UI, tests, CI/workflows, privacy, security, merges, governance rules, or release milestones **MUST** be rigorously documented in first person (`eu`) inside `docs/AUTHOR_DEVELOPMENT_DIARY.md`, following all 13 triggers and the 10-step post-verification protocol above.
2. **Release / closure gate:** No task, part, version bump, or merge cycle may be declared complete — nor approved by independent **`Ma'at (Auditor)`** (*Juiz Auditor*) — without the corresponding verified first-person diary entry (editorial custody: **`Thoth (Assinatura/Expansão/Evidência Pública)`**) and synchronized `diaryEntryCount` SSOT in `assets/js/project-profile.js` (plus tests).
3. **Immutable provenance & privacy:** Never rewrite past entries to hide mistakes (use additive entries/errata referencing earlier entries), preserve explicit provenance tags (`[Registro original do autor]`, `[Registro técnico verificado]`, `[Reconstrução retrospectiva]`, `[Limitação documental]`), and enforce zero PII, zero local usernames/paths, zero secrets/PINs, and zero derivable `1–4` cells.
4. **Twin Judges integration:** Cross-referenced in `.agent/rules/twin-judges-protocol.md`, `docs/DIARY_SYNC_PROTOCOL.md`, and `docs/TWIN_JUDGES_LEARNING_LOG.md`.
