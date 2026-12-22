# Statement on AI-Assisted Engineering, Provenance & Deterministic Verification (ICMJE / CRediT Aligned)

**Project:** SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025) *(formerly `Health Data Science & Engineering — SIH/SUS`)* (`Montes Claros/MG, Brazil`)  
**Sole Author & Guarantor:** Gabriel Gomes da Silva (`GOMESAI`)  
**Version:** `5.7.0` · **License:** Apache-2.0

---

## 1. Authorship Accountability & Non-Authorship of AI Systems

In strict accordance with international scientific publishing standards (**ICMJE**, **COPE**, **SciELO**, **Elsevier**, **PLOS**):

- **Gabriel Gomes da Silva** is the **sole author, study designer, domain guarantor, and repository maintainer** responsible for the conception, research delimitation, epidemiological rules, human data review, and all public scientific claims in this repository.
- Artificial intelligence coding assistants **are not co-authors**, hold no scientific accountability, and never independently approve data releases, clinical classifications, or epidemiological interpretations.

## 2. Scope of Computational & AI-Assisted Contributions (CRediT Taxonomy)

| CRediT / Engineering Dimension | Author Responsibility (Gabriel Gomes da Silva) | Assisted Software Generation (Supervised AI Agent) | Independent Verification Artifact |
| :--- | :--- | :--- | :--- |
| **Conceptualization & Public Health Methodology** | Formulated research scope (`0–17` yrs, `MUNIC_RES = 314330`, `2015–2025`), `AIH ≠ unique patient` safeguards, and `X60–X84` interpretive restrictions. | Structured rules into machine-readable specifications and documentation. | [docs/METHODOLOGY.md](./METHODOLOGY.md), [config/project_config.yaml](../config/project_config.yaml) |
| **Software Engineering & ETL Implementation** | Specified modular architecture (`acquisition/`, `src/`, `sql/`, `bi/`), approved CLI acquisition modes (`Mode 1–3`), and governed Git workflow. | Generated and refactored Python modules, SQL Star Schema DDL/views, DAX/Power Query scripts, and HTML/CSS/JS dashboard views under iterative review. | `136` automated `pytest` tests ([tests/](../tests/)), [PROJECT_INTEGRITY_MANIFEST.json](../PROJECT_INTEGRITY_MANIFEST.json) |
| **Data Acquisition, Audit & Validation** | Authorized controlled DATASUS FTP acquisition (`RDMG1501..RDMG2512`), performed manual pilot homologation, and identified the anomalous `<1y` depressive-episode coding record *(specific subcode omitted from public layer under LGPD/ECA)* and secondary self-harm gap. | Implemented non-destructive plausibility rules (`AGE_CLINICAL_ANOMALY` / `AGE_REVIEW_REQUIRED`), `DIAGSEC1..9` completeness audit, and factorial profiling. | [docs/historical_2015_2025_report.md](./historical_2015_2025_report.md), [docs/clinical_plausibility_audit_2015_2025.md](./clinical_plausibility_audit_2015_2025.md) |
| **Validation, Security & Privacy (LGPD)** | Enforced LGPD zero-PII boundaries for public web outputs and SQL/BI exports. | Implemented SHA-256 pseudonymization (`aih_hash_id`) and static `security_guard.py`. | `security-audit` (`0` Critical/High/Medium), `sql_vs_python_reconciled = True` (`10/10`) |

## 3. Deterministic Computation Proof (Zero LLM-Fabricated Statistics)

**All quantitative outputs reported by this project (`14,430,324` raw MG AIHs → `298,329` Montes Claros → `46,134` accepted pediatric `0–17` AIHs → `715` primary Chapter V AIHs) are deterministic outputs computed strictly from official DATASUS `RD*.dbc` microdata — zero statistical values were generated, estimated, or interpolated by any Large Language Model.**

Reproducibility relies on four independent verification layers:
1. **Cryptographic Raw Input Traceability:** All `132` source `.dbc` files (`2015-01`..`2025-12`) retain SHA-256 digests and FTP provenance inside local execution manifests (`logs/manifests/` and `logs/execution_history.jsonl`).
2. **Mathematical Reconciliation (`SQL == Python`):** Every stage balance (`raw = accepted + unique_rejected`, `after_munic_res = accepted + target_rejected`) and `10` core epidemiological indicators computed by Pandas (`src/epidemiological_analytics.py`) are independently verified by SQLite queries (`src/sql_warehouse.py`, `sql/views_powerbi.sql`, `sql/epidemiological_queries.sql`) with `10/10` exact agreement.
3. **Human Plausibility Preservation:** Anomalous clinical-age pairings (`29` flagged records across `2015–2025`: `23 HIGH`, `6 REVIEW`) are explicitly flagged and reported in sensitivity analyses without silently altering or deleting official government records.
4. **Repository Integrity Manifest:** Committed source, schema, documentation, and test artifacts are indexed by SHA-256 digest in [PROJECT_INTEGRITY_MANIFEST.json](../PROJECT_INTEGRITY_MANIFEST.json) across `27+` auditable Git commits.

## 4. Suggested Methods-Section Disclosure Sentence (For Peer-Reviewed Manuscripts)

> *"Software scaffolding, automated test generation, and bilingual documentation workflows in the project's public code repository were supported by an AI coding assistant operating under strict human supervision. All hospital microdata ingestion (`DATASUS SIH/SUS RD*.dbc`, 2015–2025), demographic/ICD-10 classifications, clinical-age plausibility checks, and statistical aggregations were executed deterministically using audited Python (Pandas) and SQLite pipelines, reconciled (`SQL == Python`), and independently reviewed by the human author (`GOMESAI`), who assumes full responsibility for the integrity of the code and reported findings."*
