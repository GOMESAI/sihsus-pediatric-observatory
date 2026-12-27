# Auditoria de Plausibilidade Clínico-Etária / Clinical-Age Plausibility Audit (Privacy-Filtered Public Summary)

> **LGPD / ECA / ECA Digital (Leis 13.709/2018, 8.069/1990, 15.211/2025, 15.352/2026 & CD/ANPD 1/2023):** Este relatório público versionado contém apenas **sumários agregados por regra** com supressão de pequenas células (`<5`). Registros individuais, `N_AIH`, `NASC`, `CEP`, `CPF_AUT`, `CNES` e pareamentos com `PROC_REA` foram integralmente removidos do pacote público e mantidos apenas no **Ambiente Interno Local** (`data/validated/`).

## 1. Resumo de Sensibilidade / Sensitivity Summary

| Indicador / Indicator | Bruto Aceito (Raw Accepted) | Clinicamente Plausível (Plausible) | Sinalizados (Anomalia / Revisão) |
| :--- | ---: | ---: | ---: |
| Capítulo V Primário (`F00–F99`) | 115 | supr. | `<5` anomalia · `<5` revisão |
| Episódios Depressivos (`F32–F33`) | 55 | supr. | `<5` anomalia · `<5` revisão |
| Lesões Autoprovocadas (`X60–X84`) | `<5` | `<5` | `<5` anomalia · `<5` revisão |

## 2. Distribuição Agregada por Regra / Rule-Level Aggregated Summary (`<5` Suppressed)

| Regra / Rule ID | Classificação / Flag | Severidade | Ocorrências Públicas (`n`) | Critério / Justification |
| :--- | :--- | :--- | ---: | :--- |
| `CPA_SELFHARM_5_TO_9` | `AGE_REVIEW_REQUIRED` | `MEDIUM` | `<5` | Código X60–X84 registrado entre 5 e 9 anos — requer revisão humano-epidemiológica quanto a erro de codificação ou situação de vulnerabilidade. |
| `CPA_CAPV_UNDER5` | `AGE_CLINICAL_ANOMALY` | `HIGH` | `<5` | Diagnóstico principal de transtorno do humor/depressão (F30–F39), uso de substâncias (F10–F19) ou psicose (F20–F29) registrado em menor de 5 anos — provável erro de digitação do ano de nascimento ou troca de prontuário mãe/lactente no SIH/SUS. |
| `CPA_SELFHARM_UNDER5` | `AGE_CLINICAL_ANOMALY` | `HIGH` | `<5` | Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil. |

## 3. Inspeção Local Restrita / Restricted Internal Environment

- Para investigação caso a caso em ambiente local autorizado (sem publicação web): `python -m acquisition.cli audit-plausibility --uf MG --historical --export-local-csv`