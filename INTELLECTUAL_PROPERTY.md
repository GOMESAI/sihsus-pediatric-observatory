# Intellectual Property Protection Strategy & Legal Roadmap

- **Creator & Primary Owner:** Gabriel Gomes da Silva
- **Project:** SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025) *(formerly `Health Data Science & Engineering — SIH/SUS`)*
- **Scope:** Technical roadmap for formal registration and authorship evidence — *informational engineering guidance requiring review by qualified Brazilian intellectual property counsel before filing.*

---

## 1. Applicable Legal Mechanisms in Brazil

| Instrument | Legal Basis | What It Protects in This Project | Important Boundary |
| :--- | :--- | :--- | :--- |
| **Software Copyright & INPI Registration** | **Lei nº 9.609/1998** (Software Law) + **Lei nº 9.610/1998** (Copyright Law) | Protects original Python modules (`src/`, `acquisition/`), SQL scripts (`sql/`), automated tests (`tests/`), and static HTML/CSS/JS application code from unauthorized reproduction. Registration at **INPI** creates formal legal proof of priority date and authorship. | Copyright & INPI software registration protect the *expression/code*, not abstract epidemiological ideas, mathematical formulas, or public DATASUS data. **Software copyright/INPI registration does NOT grant a patent.** |
| **Literary & Technical Documentation Copyright** | **Lei nº 9.610/1998** | Protects original bilingual manuals, [README.md](./README.md), [CREATOR_GLOSSARY.md](./CREATOR_GLOSSARY.md), architectural diagrams, and methodological reports. | Independent of third-party open-source dependencies and public government manuals (`IT_SIHSUS_1603.pdf`). |
| **Trademark Registration (Optional)** | **Lei nº 9.279/1996** (Industrial Property Law — INPI) | Could protect a distinctive commercial or institutional project name/logo if adopted publicly in the future. | Requires formal Nice classification search before use or filing. |
| **Trade Secrets / Confidential Assets** | Contractual / internal NDA & private repositories | Applies only to non-public private analytical models, proprietary institutional connectors, or unreleased assets **never published to public GitHub**. | Anything committed to a public GitHub repository is publicly disclosed and cannot retroactively be treated as a trade secret. |
| **Patents (Exceptional Eligibility Check)** | **Lei nº 9.279/1996** (Art. 10 excludes computer programs *per se*) | Software *per se* is **not** patentable in Brazil. Only a genuinely novel, non-obvious, industrially applicable technical process solving a specific technical problem (a computer-implemented invention evaluated by patent counsel) can even be assessed for patentability. | No patentability is claimed automatically for this pipeline or dashboard. |

## 2. Project Assets Documented for Authorship & INPI Evidence
1. Modular Extraction Harness orchestrator (`acquisition/services/acquisition_service.py`, `coverage_checker.py`, `dashboard_sync.py`, `security_guard.py`).
2. Epidemiological ETL & Analytics Engine (`src/extract_pilot.py`, `src/transform_clean.py`, `src/validate_data.py`, `src/epidemiological_analytics.py`).
3. Bilingual Interactive Study & Analytics Dashboard (`index.html`, `assets/`).
4. Structured bilingual specification & terminology corpus ([CREATOR_GLOSSARY.md](./CREATOR_GLOSSARY.md), `docs/`).

## 3. Evidence Checklist for Establishing Authorship & Priority
- [x] Complete **Git commit history** from `Initial commit` (`d41e92a`) through current release commit, preserving author timestamps and incremental architectural decisions.
- [x] **Cryptographic SHA-256 Integrity Manifest** ([PROJECT_INTEGRITY_MANIFEST.json](./PROJECT_INTEGRITY_MANIFEST.json)) hashing all original repository artifacts cleanly. *(Note: SHA-256 proves file integrity and timestamped snapshot correspondence; signed Git tags `git tag -s` can further anchor future releases.)*
- [x] Explicit exclusion of third-party packages ([requirements.txt](./requirements.txt)) and public DATASUS microdata ([AUTHORS.md](./AUTHORS.md), [COPYRIGHT.md](./COPYRIGHT.md)).
- [ ] Prepare encrypted archive (`tar.gz` / `.zip`) + INPI e-Software hash summary (`SHA-512` required by INPI's *Pedido de Registro de Programa de Computador*) if formal INPI software registration is elected with counsel.
- [ ] Optional signed Git release tag (`git tag -s v2.3.0 -m "Release v2.3.0"`) using the creator's private GPG key stored strictly outside the repository.
