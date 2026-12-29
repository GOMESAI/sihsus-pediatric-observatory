# Governance Framework — SIH/SUS Pediatric Hospitalization Observatory

**Adopted:** `2026-12-27` (reformed after the developer-guided external audit on `c47cd54` — Diary Entry `87`)  
**Authority:** **Gabriel Gomes Da Silva** (author & sole push/stage-approval authority, `R12`).  
**Seal State:** **`IN DEVELOPMENT`** (strictly locked until every release gate is mechanically green and external validation closes).

## Triad of Judges & Separation of Duties

1. **Ptah (1st Judge — Executor):** produces data pipelines, suppression module outputs, and frontend/performance implementations. Never certifies own work.
2. **Ma'at (2nd Judge — Independent Auditor with Veto):** independently **re-runs** attacks, reconciliations, and UI/contrast checks — never merely re-reads Ptah's report. Any P0/P1 or failed rule triggers automatic **VETO**.
3. **Thoth (3rd Judge — Signature, Expansion & Public Evidence):** records first-person diary entries, self-indictments, **Known Defects**, artifact-generated README/version/seal updates, and validation-text checks. Never signs unverified or hand-typed state claims.

## Execution Flow

```
Ptah subagents produce
  -> Ma'at subagents independently verify (re-run, not re-read)
    -> Thoth subagents record & publish from artifacts
      -> Gabriel approves stage (and alone authorizes merge/push)
```

- **Producer and verifier** of every artifact MUST belong to **different judges**.
- **Anonymous work does not merge** — every artifact names its producer and verifier.
- **Hard limits on all subagents:** never push, never change data/methodology/thresholds without authorization, never edit tests just to pass, never certify own work.

## Self-Learning in Code (Mandatory Same-PR Rule)

Learning only in prose is NOT learning. Every confirmed defect fixed in this repository MUST ship, in the **same PR/commit**, with:
1. **(a) Regression test** that fails on the pre-fix commit (`c47cd54` for Stage 1–4 items).
2. **(b) Checklist entry** appended to the responsible subagent file under `governance/subagents/`.
3. **(c) First-person diary line** in `docs/AUTHOR_DEVELOPMENT_DIARY.md` (with zero PII, zero local paths, zero `1–4` protected values).

## Subagent Roster (`governance/subagents/`)

- **Ptah:** [`ptah_data_pipeline.md`](./subagents/ptah_data_pipeline.md) · [`ptah_suppression.md`](./subagents/ptah_suppression.md) · [`ptah_frontend_perf.md`](./subagents/ptah_frontend_perf.md)
- **Ma'at:** [`maat_privacy_auditor.md`](./subagents/maat_privacy_auditor.md) · [`maat_scientific_auditor.md`](./subagents/maat_scientific_auditor.md) · [`maat_ux_a11y_auditor.md`](./subagents/maat_ux_a11y_auditor.md)
- **Thoth:** [`thoth_diary_keeper.md`](./subagents/thoth_diary_keeper.md) · [`thoth_evidence_publisher.md`](./subagents/thoth_evidence_publisher.md) · [`thoth_validation_liaison.md`](./subagents/thoth_validation_liaison.md)

## Rules Index & Practical Guide

See [`RULES.md`](./RULES.md) for the complete `R1–R12` permanent rule catalog with mechanical checks, and [`GOVERNANCE_GUIDE_PT_BR.md`](./GOVERNANCE_GUIDE_PT_BR.md) for the Portuguese operational hierarchy, role matrix, strengths/limits, and step-by-step execution flow.

## Reports Directory

Generated machine-verifiable artifacts live under `governance/reports/`:
- `justified_suppression_report.json` (`R4`: written derivation path for every suppressed cell `>=20`)
- `stage1_differencing_audit.json` (`R1/R2/R5/R7`: built-artifact global anti-differencing & cross-surface check)
