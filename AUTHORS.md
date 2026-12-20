# Authors & Project Provenance

## Primary Creator and Owner
- **Name:** Gabriel Gomes da Silva
- **Role:** Project Creator, Lead Architect, Health Data Engineering & Epidemiological Pipeline Author
- **Project:** SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025) *(formerly `Health Data Science & Engineering — SIH/SUS`)*
- **Public Repository:** https://github.com/GOMESAI/sihsus-pediatric-observatory

## Independently Developed Components
The following architecture, software modules, analytical specifications, and bilingual interfaces were originally authored and integrated under the direction of **Gabriel Gomes da Silva**:
- Controlled Acquisition Layer & Extraction Harness (`acquisition/`): single-competency DATASUS acquisition, Mode 1/2/3 safety locks, SHA-256 provenance, crash-resilient execution manifests, 2015–2025 coverage matrix, and defensive prompt/secret security guardrails.
- Reproducible ETL, Reconciliation & Epidemiological Engine (`src/`): `COD_IDADE` pediatric age normalization, stage-by-stage reconciliation without double-counting, mutually exclusive Chapter V grouping, secondary `DIAGSEC1..9` parser, independent `X60–X84` dimension, and administrative `DIAS_PERM` analytics.
- Bilingual Interactive Study & Analytics Dashboard (`index.html`, `assets/`).
- Methodological, Security & Research Governance Documentation (`README.md`, `docs/`, `sql/`, `tests/`).

## Third-Party Software & Public Data Acknowledgment
- **Public Health Data:** Hospital Admission Authorizations (`RD*.dbc`) and layout specifications (`IT_SIHSUS_1603.pdf`) are publicly disseminated by **DATASUS / Ministério da Saúde (Brazil)** and remain public governmental data—never claimed as private intellectual property.
- **Open-Source Dependencies:** Python runtime (`pandas`, `pyyaml`, `pytest`, `pyarrow`, `pyreaddbc`, `dbfread`, `streamlit`, `requests`) remain the intellectual property of their respective authors and open-source licenses.
