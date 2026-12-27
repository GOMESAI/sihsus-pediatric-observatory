# Release Notes — `v5.7.1`

**Title:** `v5.7.1 — P0 Privacy Hardening (<5 = 0–4 M1+M2), Luminous Framing & SSOT Sync (IN DEVELOPMENT)`  
**Tag:** `v5.7.1` (replaces `v5.6.0` as `Latest` on GitHub Releases; `v5.6.0` preserved intact as history)  
**Repository:** `https://github.com/GOMESAI/sihsus-pediatric-observatory`  
**Live Panel:** `https://gomesai.github.io/sihsus-pediatric-observatory/`  
**Seal Status:** **`IN DEVELOPMENT`** *(external validation started `2026-12-23` is ongoing — not peer review, not formal external validation, and not institutional endorsement)*

---

### Key Changes (`v5.7.1` since `v5.6.0`)

- **P0 Child Privacy Hardening (`<5 = 0–4`, `M1+M2` — `fix/p0-privacy-max-suppression`, `eea6685` → `0ebc54d` → `b0706f2`):** Enforced `lt5_includes_zero = true` (`<5` covers integer counts `0–4`, zero included beside suppressed neighbors) with full `[0, 4]` interval protection under both `M1` (`suppr. ≥ 0`) and `M2` (`suppr. ≥ 5`) across `src/privacy_filter.py`, `studies/thoth_wave_engine.py`, `core/residence.py`, `assets/js/thoth-wave-data.js`, `assets/js/bc-series-data.js`, `assets/js/thoth-wave-ui.js`, `assets/js/workspace-shell.js`, `assets/js/niche-icons.js`, `bi/dax_measures.dax`, `bi/sihsus_analytics.SemanticModel/model.bim`, and `index.html`. Closed cross-file derivations (`MAAT-P0-01`, `MAAT-NEW-P0-01`, `MAAT-R3-P1-01`), fixed `yr_row` ordering (`MAAT-R5-P1-01`), added disjoint `RACA_COR` blocks (all published cells `≥ 5`), removed `>96%` / `>99%` / *"True zeros verified"* bounds, documented forward-only `H1` threat model in `docs/HISTORICAL_EXPOSURE_SCOPE.md`, and cleared **6 blind independent audit rounds by `Ma'at`** (`APPROVE MERGE & PUSH`, `P0 = 0`, `P1 = 0`).
- **Residence × Occurrence, TabNetBD & Multi-Niche Integration (`v5.7.0` line):** Integrated shared `core/residence.py` separating MG occurrence from MG residents treated in MG (`A: 715` res vs. `851` `A_OCC`; `B: 5,485` res vs. `5,515` occ, `11.04/100k/yr`; `C` union: `3,967` res vs. `3,992` occ, `14.64/100k/yr`; `C` primary `DIAG_PRINC`: `3,798` res vs. `3,823` occ — explaining TabNetBD divergence from `2023` onward). Updated *Government Brief* headlines to audited multi-year resident rates.
- **Luminous Framing, Seal Lineage, Cache Busting & CI Maintenance (`24e95db`, `a2de308`, `3b187f7`):** Centered headers across 47 routes, continuous `360°` CSS-only neon borders, derived official `IN DEVELOPMENT` Triad seal PNG (`assets/brand/triad-seal-in-development.png`), structurally parallel `README.md` / `README.pt-BR.md` with local `28px` SVG version badges and refreshed `v5.7.1` screenshots, `?v=5.7.1` cache busting across all 14 CSS/JS assets plus HTML revalidation meta tags, Node 24-native CI actions (`actions/checkout@v6`, `actions/setup-python@v7`), pruned 5 obsolete remote branches, and Diary Entries `83–84` (`APPROVED_THROUGH_ENTRY = 81` preserved; Entries `82–84` pending author review).

### Verification

- **`pytest -q -p no:cacheprovider`:** `196 passed` (`rc = 0`, including coupled cross-file `M1+M2` solver and `MAAT-R5-P1-01` regression test).
- **`scripts/verify_release_gates.py`:** `7/7 release gates PASSED` (`222` SHA-256 artifacts, `0` CRLF/LF mismatches, `DIARY_SAFETY_OK: 0 findings`).
- **GitHub Actions & Security:** `CI — Quality, Privacy & Security` (`#102`, `0` warnings), `CodeQL` (`#87`, `0` warnings, `0` open alerts), and `pages build and deployment` (`#67`) all green; Dependabot/Secret Scanning `0` open alerts. Live panel verified with `0` console/JS errors.

### Known Open Items & Claim Boundaries

- **Scientific boundaries:** `AIH ≠ unique patient` · hospitalization ≠ incidence/prevalence · association ≠ causality · `MUNIC_RES ≠ MUNIC_MOV` · `X60–X84` never equated automatically to suicide attempts · `VAL_TOT` is nominal billing, not real hospital cost.
- **Threat model (`H1`, non-absolute guarantee):** Forward-only hardening does not erase public DATASUS/TabNetBD microdata, the `26` pre-`2026-12-20` `index.html` historical commits, third-party forks/caches, or auxiliary external data linkage risks (`docs/HISTORICAL_EXPOSURE_SCOPE.md`).
- **Pending author review:** Diary Entries `82–84` remain unsealed pending Gabriel's review; external Google Forms validation (started `2026-12-23`) remains ongoing; non-blocking residual caveats (`P2-3`, `P2-4`, `P3-1`, `P3-2`) and legacy branch `GOMESAI-patch-1` (`c30f9fe`) are documented transparently.
- **GitHub-managed warning:** `actions/upload-artifact@v4` inside GitHub's built-in `pages-build-deployment` workflow is outside repository control.
