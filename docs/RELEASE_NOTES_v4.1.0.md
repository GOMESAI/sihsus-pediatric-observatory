# Release Notes — `v4.1.0`

**Release Date:** `2026-12-13`  
**Branch:** `v4.1.0-audit-privacy-semantic`

## Highlights
1. **Axis I — Semantic ICD-10 Chapter V (`F00–F99`) & `F01` Forensic Audit (`src/cid10_semantic.py`):**
   - Full 11-block WHO inventory across `46,134` validated AIHs (`715` Cap. V principal, `0` invalid F-codes), 4-band plausibility classification (`COMPATIVEL`, `ATIPICO`, `INCONSISTENCIA_PROVAVEL`), forensic `F01` audit (`17` `F012` AIHs in `2023–2025`, `9` in `2024`, `1` anonymized establishment, SIGTAP `0303170131` / `0303170140` — *counts masked with complementary suppression in public report*, `0` ETL bugs), co-occurrence separation (`X60–X84` kept separate), and explicit Unit of Analysis separation (`IDENT='1'`, `unique_patients_identifiable=False`).
2. **Axis II — Child & Adolescent Privacy Shield (`src/privacy_filter.py`):**
   - Enforces LGPD (`13.709/2018` Art. 14), ECA (`8.069/1990`), ECA Digital (`Lei 15.211/2025`), `Lei 15.352/2026`, and `CD/ANPD 1/2023`.
   - Completely strips `research_explorer_records`, `flagged_records`, `detail_rows`, `nascYm`, `cnes`, and `procRea` from public GitHub Pages HTML and public Markdown reports; applies `SMALL_CELL_THRESHOLD = 5` primary and 2D complementary suppression across contingency tables.
3. **Axis III & IV — Executive UX Refinement & 9-Stage Operational Harness Sandbox:**
   - Added standardized 6-Question Executive Summary (`renderExecutiveSixQSummary`) + 4-level progressive disclosure, dedicated `research/icd10` semantic view, Section 1.6 in Analytics, strict semantic status color governance, and an interactive 9-Stage Synthetic Extraction Harness Sandbox (`PASS_VALID`, `FAIL_CORRUPT_DBC`, `FAIL_DUP_SHA256`, `WARN_DATE_AGE`).
4. **Axis VI–VII — Auditable File Inventory & Author Development Diary:**
   - Added `src/audit_inventory.py` generating `manifests/auditable_files_inventory.json` and recovered factual author observations in `docs/AUTHOR_DEVELOPMENT_DIARY.md`.
