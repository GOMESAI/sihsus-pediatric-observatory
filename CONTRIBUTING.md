# Contributing — Pediatric SIH/SUS Observatory

Thank you for your interest in improving this reproducible public-health data engineering project.

## Non-Negotiable Principles
1. **Strict Pediatric Scope (`0–17` years):** Adults (`18+`) must never be mixed into active study outputs.
2. **Child Privacy First (`LGPD Art. 14` / `ECA Digital`):** Never commit `N_AIH`, `NASC`, `CEP`, `CNES`, local user paths, or unmasked cells of `1–4` (`<5` must be suppressed).
3. **Methodological Honesty:** Keep `AIH ≠ admission episode ≠ unique patient`, `X60–X84 ≠ suicide attempt`, and `T63.2 ≠ SINAN`.
4. **No Fabricated Evidence:** Every published number must reconcile against real DATASUS source files or explicitly labeled synthetic fixtures.
5. **Post-Verification Diary Sync:** Follow [docs/DIARY_SYNC_PROTOCOL.md](./docs/DIARY_SYNC_PROTOCOL.md) when a PR changes pipeline logic, validation, privacy, UI, or documented results.

## Pull Request Checklist
1. Create a feature branch (direct pushes to `main` are blocked by repository rules).
2. Run locally before opening a PR:
   ```bash
   python -m acquisition.cli build-manifest
   python scripts/verify_release_gates.py
   pytest -q -p no:cacheprovider
   ```
3. Fill out `.github/pull_request_template.md` completely.
4. For data lineage & dependency/CVE routines, consult [docs/PROVENANCE_MATRIX_ABC.md](./docs/PROVENANCE_MATRIX_ABC.md) and [docs/GOVERNANCE_AND_SECURITY_ROUTINE.md](./docs/GOVERNANCE_AND_SECURITY_ROUTINE.md).
