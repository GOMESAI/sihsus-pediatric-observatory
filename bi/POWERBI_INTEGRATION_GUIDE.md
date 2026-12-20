# Power BI Integration Guide — SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)

*(Bilíngue EN / PT-BR — Follows strict LGPD & Epidemiological Safeguards)*

## 1. Architecture Overview / Visão Geral
Power BI Desktop connects directly to the **LGPD-sanitized Star Schema** exported in `data/warehouse/powerbi_export/` (no ODBC driver required; zero raw 13-digit `N_AIH`, birth day `NASC`, `CEP`, or `CPF_AUT` exposed).

```text
python -m acquisition.cli build-warehouse --historical
  └─► data/warehouse/sihsus_analytics.db (SQLite + 7 BI Views)
  └─► data/warehouse/powerbi_export/*.parquet & *.csv
        └─► Git-Native PBIP Project: bi/sihsus_analytics.pbip
              ├─► bi/sihsus_analytics.SemanticModel/model.bim (7 Star Schema tables, 6 relationships, <5 DAX)
              ├─► bi/sihsus_analytics.Report/report.json (4 analytical pages)
              └─► bi/dax_measures.dax + bi/power_query_m/load_star_schema.pq + bi/theme_quantum_sihsus.json
```

> **Opening in Microsoft Power BI Desktop (`bi/sihsus_analytics.pbip`):** The Git-native **Microsoft Power BI Project (`bi/sihsus_analytics.pbip`)** ships **pre-wired** with Power Query M `partitions` across all 8 tables (`dim_*`, `fact_*`, `_Measures`), all **26 DAX measures** (`<5` suppression + F01 + AIH boundary banner), the Quantum palette (`theme_quantum_sihsus.json`), and **20 starter visuals** across all 4 analytical pages (`visualContainers`). After running `build-warehouse --historical`, open `bi/sihsus_analytics.pbip` in **Power BI Desktop**, update parameter `pWarehouseFolder` (`Transform Data → Edit Parameters`) to `<your-local-repo>\data\warehouse\powerbi_export`, click **Refresh**, and optionally **Save As (`.pbix`)** locally.

---

## 2. Step-by-Step Connection in Power BI Desktop / Passo a Passo
1. Run `python -m acquisition.cli build-warehouse --historical` to build `data/warehouse/powerbi_export/`.
2. Open **Power BI Desktop → Manage Parameters → New Parameter**:
   - Name: `pWarehouseFolder` | Type: `Text`
   - Current Value: `<path-to-repo>\data\warehouse\powerbi_export`
3. Import each of the 7 Star Schema files (`dim_calendar`, `dim_age_stratum`, `dim_icd10_group`, `dim_aih_type`, `dim_clinical_plausibility`, `fact_aih_admissions`, `fact_secondary_diagnoses`) using `bi/power_query_m/load_star_schema.pq` (`Culture="en-US"` prevents PT-BR decimal separator issues).
4. **Model View Relationships (`1:*`, Single cross-filter direction):**
   - `dim_calendar[competency]` → `fact_aih_admissions[competency]` (`1:*`)
   - `dim_age_stratum[stratum_id]` → `fact_aih_admissions[age_stratum_id]` (`1:*`)
   - `dim_icd10_group[group_id]` → `fact_aih_admissions[icd10_group_id]` (`1:*`)
   - `dim_aih_type[ident_code]` → `fact_aih_admissions[ident_code]` (`1:*`)
   - `dim_clinical_plausibility[plausibility_flag]` → `fact_aih_admissions[plausibility_flag]` (`1:*`)
   - `fact_aih_admissions[record_pk]` → `fact_secondary_diagnoses[record_pk]` (`1:*`)
5. **Apply Quantum Theme:** `View → Themes → Browse for themes → bi/theme_quantum_sihsus.json`.
6. **Add Measures Table:** Create `_Measures` and paste all measures from `bi/dax_measures.dax`.

---

## 3. Four-Page Analytical Dashboard Blueprint / Blueprint das 4 Páginas
- **Page 1 — Executive Overview & `2015–2025` Coverage:** `[Accepted AIHs]`, `[Chapter V Primary AIHs]`, `[Chapter V Plausible AIHs]`, `[Series Coverage 2015-2025 %]`, monthly/annual timeline + `[Dynamic Methodological Guardrail Banner]`.
- **Page 2 — Chapter V × Age, Sex Inversion & Multi-Year Trends:** Stacked bar (`dim_age_stratum` × `dim_icd10_group`), `[Chapter V Female Share %]` breakdown by age, top `diag_princ` categories (`F32–F33` vs. `F00–F99`).
- **Page 3 — Independent Surveillance & Plausibility:** `[Self-Harm X60-X84 AIHs (Separate)]`, `[Undetermined Intent Y10-Y34 AIHs]`, `[Drug Poisoning T36-T50 AIHs]`, `[DIAGSEC1 Completeness %]`, and `dim_clinical_plausibility` sensitivity slicer (`PLAUSIBLE` vs. all accepted).
- **Page 4 — Length of Stay (`DIAS_PERM`), Care Flow & Governance:** `los_bucket` (`0d`, `1-3d`, `4-7d`, `8-14d`, `15+d`), `[Chapter V Urgency Share %]`, `[Local Care Retention %]`, `ward_specialty_code` (`ESPEC`), and `IDENT` filter (`dim_aih_type`).
