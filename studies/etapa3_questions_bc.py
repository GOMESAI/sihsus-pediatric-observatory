"""Etapa 3: Scientific & public question-answering engine for Studies B and C (2015-2025 MG).

Computes age-stratified outcomes (ICU, hospital death, LOS), <=7y/<=10y scorpionism
vulnerability indicators, X22 coding completeness, top-municipality concentration (with
tail grouping and <5 suppression), and a structured RECORD-aligned catalog of answerable
vs. non-answerable questions.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import duckdb
import pandas as pd

from core.contracts import PEDIATRIC_AGE_STRATA
from studies.etapa2_age_matrix import run_derivation_attack, suppress_2d_matrix
from studies.series_2015_2025 import _death_mask, _icu_mask, _los_stats, suppress_count_map

DIAGSEC_COLS: Tuple[str, ...] = tuple(f"DIAGSEC{i}" for i in range(1, 10))
DEFAULT_BRONZE_PARQUET = Path("data/bronze/RDMG_2015_2025_pediatric_bronze.parquet")


def _dedup(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    ordered = df.sort_values(by=["_bronze_competency", "DT_INTER", "N_AIH"], kind="mergesort")
    return ordered.drop_duplicates(subset=["N_AIH"], keep="first").copy()


def _top_municipalities(series: pd.Series, top_n: int = 10) -> Dict[str, Dict[str, Any]]:
    clean = series.fillna("").astype(str).str.strip()
    vc = clean.value_counts()
    top_items = vc.head(top_n)
    raw_map: Dict[str, int] = {str(k): int(v) for k, v in top_items.items()}
    tail = int(vc.iloc[top_n:].sum()) if len(vc) > top_n else 0
    if tail > 0 or len(raw_map) > 0:
        raw_map["other_municipalities"] = tail
    return suppress_count_map(raw_map)


def _age_outcome_matrices(df: pd.DataFrame) -> Dict[str, Any]:
    strata = list(PEDIATRIC_AGE_STRATA)
    icu_m = _icu_mask(df)
    death_m = _death_mask(df)

    icu_raw = {
        s: {
            "icu_yes": int(((df["FAIXA_ETARIA"] == s) & icu_m).sum()),
            "icu_no": int(((df["FAIXA_ETARIA"] == s) & ~icu_m).sum()),
        }
        for s in strata
    }
    death_raw = {
        s: {
            "death_yes": int(((df["FAIXA_ETARIA"] == s) & death_m).sum()),
            "death_no": int(((df["FAIXA_ETARIA"] == s) & ~death_m).sum()),
        }
        for s in strata
    }

    icu_mat = suppress_2d_matrix(icu_raw, strata, ["icu_yes", "icu_no"])
    death_mat = suppress_2d_matrix(death_raw, strata, ["death_yes", "death_no"])

    los_by_age = {s: _los_stats(df.loc[df["FAIXA_ETARIA"] == s]) for s in strata}

    return {
        "icu_by_age": icu_mat,
        "death_by_age": death_mat,
        "los_by_age": los_by_age,
        "attacks": {
            "icu_by_age": run_derivation_attack(icu_mat),
            "death_by_age": run_derivation_attack(death_mat),
        },
    }


def _scan_any_small_ints(obj: Any, path: str = "root") -> List[str]:
    leaks: List[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("count", "n", "total") and isinstance(v, int) and 1 <= v <= 4:
                leaks.append(f"{path}.{k}={v}")
            leaks.extend(_scan_any_small_ints(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            leaks.extend(_scan_any_small_ints(v, f"{path}[{i}]"))
    return leaks


def run_etapa3_questions_bc(
    bronze_parquet: Path | str = DEFAULT_BRONZE_PARQUET,
    out_path: Path | str = Path("data/studies/etapa3_questions_bc_2015_2025.json"),
) -> Dict[str, Any]:
    """Compute empirical answers and catalog of respondable/non-respondable questions for Studies B & C."""
    pq_path = Path(bronze_parquet).as_posix()
    diag_cols = ", ".join(DIAGSEC_COLS)
    con = duckdb.connect(database=":memory:")

    b_df = _dedup(con.execute(f"""
        SELECT N_AIH, MUNIC_RES, MUNIC_MOV, IDADE_ANOS, FAIXA_ETARIA, SEXO,
               DT_INTER, DIAG_PRINC, {diag_cols}, DIAS_PERM, MORTE, MARCA_UTI, UTI_MES_TO,
               _bronze_competency
        FROM read_parquet('{pq_path}')
        WHERE UPPER(TRIM(COALESCE(DIAG_PRINC, ''))) LIKE 'T632%'
    """).df())

    c_codes = "('B342', 'U071', 'U072')"
    c_sec = " OR ".join(f"SUBSTR(UPPER(TRIM(COALESCE({c}, ''))), 1, 4) IN {c_codes}" for c in DIAGSEC_COLS)
    c_df = _dedup(con.execute(f"""
        SELECT N_AIH, MUNIC_RES, MUNIC_MOV, IDADE_ANOS, FAIXA_ETARIA, SEXO,
               DT_INTER, DIAG_PRINC, {diag_cols}, DIAS_PERM, MORTE, MARCA_UTI, UTI_MES_TO,
               _bronze_competency
        FROM read_parquet('{pq_path}')
        WHERE (SUBSTR(UPPER(TRIM(COALESCE(DIAG_PRINC, ''))), 1, 4) IN {c_codes} OR {c_sec})
          AND SUBSTR(_bronze_competency, 1, 4) >= '2020'
    """).df())
    con.close()

    # ---- Study B empirical details ----
    b_age_num = pd.to_numeric(b_df["IDADE_ANOS"], errors="coerce")
    b_le7 = int((b_age_num <= 7).sum())
    b_le10 = int((b_age_num <= 10).sum())
    b_tot = int(len(b_df))

    b_x22 = pd.Series(False, index=b_df.index)
    for col in DIAGSEC_COLS:
        b_x22 = b_x22 | b_df[col].fillna("").astype(str).str.strip().str.upper().str.startswith("X22")

    b_years = [str(y) for y in range(2015, 2026)]
    b_cy = b_df["_bronze_competency"].astype(str).str.slice(0, 4)
    b_x22_raw = {
        y: {
            "with_x22": int(((b_cy == y) & b_x22).sum()),
            "without_x22": int(((b_cy == y) & ~b_x22).sum()),
        }
        for y in b_years
    }
    b_x22_mat = suppress_2d_matrix(b_x22_raw, b_years, ["with_x22", "without_x22"])

    b_cm = b_df["_bronze_competency"].astype(str).str.slice(5, 7)
    dec_mar = int(b_cm.isin(["12", "01", "02", "03"]).sum())
    apr_nov = int((~b_cm.isin(["12", "01", "02", "03"])).sum())

    b_outcomes = _age_outcome_matrices(b_df)
    b_emp = {
        "vulnerability_le_7_years": suppress_count_map({"le_7": b_le7, "gt_7": b_tot - b_le7}),
        "vulnerability_le_10_years": suppress_count_map({"le_10": b_le10, "gt_10": b_tot - b_le10}),
        "seasonality_dec_mar_vs_apr_nov": suppress_count_map({"dec_to_mar": dec_mar, "apr_to_nov": apr_nov}),
        "x22_by_year": b_x22_mat,
        "x22_by_year_attack": run_derivation_attack(b_x22_mat),
        "outcomes_by_age": b_outcomes,
        "top_municipalities_res": _top_municipalities(b_df["MUNIC_RES"]),
        "top_municipalities_mov": _top_municipalities(b_df["MUNIC_MOV"]),
    }

    # ---- Study C empirical details (2020-2025) ----
    c_outcomes = _age_outcome_matrices(c_df)
    c_emp = {
        "outcomes_by_age_2020_2025": c_outcomes,
        "top_municipalities_res_2020_2025": _top_municipalities(c_df["MUNIC_RES"]),
        "top_municipalities_mov_2020_2025": _top_municipalities(c_df["MUNIC_MOV"]),
    }

    # ---- Question Catalog (B & C) ----
    questions_catalog: List[Dict[str, Any]] = [
        {
            "id": "B-Q1",
            "niche": "study_b_scorpionism",
            "source_of_question": "SES-MG / Ministério da Saúde (Manual de Controle de Escorpiões) / Jornal de Pediatria",
            "question_pt": "Quais idades concentram as internações por escorpionismo (T63.2) em MG e como variou entre 2015 e 2025?",
            "question_en": "Which age groups concentrate scorpionism hospitalizations (T63.2) in MG and how did volume evolve in 2015–2025?",
            "sihsus_answerable": "yes",
            "variable_and_denominator": "DIAG_PRINC=T63.2 (N_AIH deduplicada); denominador fixo IBGE Censo 2022 MG 0–17 (4.517.400)",
            "limit_pt": "Mede AIHs hospitalares no SUS, não acidentes leves atendidos em UPA/ambulatório ou rede privada.",
            "limit_en": "Measures SUS hospital AIHs, not mild outpatient/ED visits or private hospitals.",
            "recommended_visual": "Barras por faixa etária canônica + série anual 2015–2025 + indicador suplementar <=7a e <=10a",
        },
        {
            "id": "B-Q2",
            "niche": "study_b_scorpionism",
            "source_of_question": "SES-MG Vigilância Epidemiológica / RESS",
            "question_pt": "Há sazonalidade mensal (pico primavera-verão) e picos anuais nas internações por T63.2?",
            "question_en": "Is there monthly seasonality (warm/rainy season) and annual peaks in T63.2 hospitalizations?",
            "sihsus_answerable": "yes",
            "variable_and_denominator": "Competência _bronze_competency (mês 01–12 e ano 2015–2025); AIHs T63.2",
            "limit_pt": "Competência de apresentação/faturamento pode diferir da data exata da picada ou internação (DT_INTER).",
            "limit_en": "Presentation competency may lag slightly behind bite or admission date (DT_INTER).",
            "recommended_visual": "Curva sazonal mensal agregada + linha anual 2015–2025",
        },
        {
            "id": "B-Q3",
            "niche": "study_b_scorpionism",
            "source_of_question": "Gestão Regional SUS-MG / CSP",
            "question_pt": "Residência (MUNIC_RES) e ocorrência (MUNIC_MOV) diferem? Quais municípios concentram AIHs?",
            "question_en": "Do residence (MUNIC_RES) and hospital occurrence (MUNIC_MOV) differ, and which municipalities concentrate AIHs?",
            "sihsus_answerable": "yes",
            "variable_and_denominator": "MUNIC_RES vs MUNIC_MOV; top municípios >=5 AIHs com agrupamento de cauda",
            "limit_pt": "Fluxo reflete regionalização de leitos pediátricos e disponibilidade de soro; municípios <5 são agrupados por LGPD.",
            "limit_en": "Flow reflects pediatric bed regionalization and antivenom availability; <5 municipalities are grouped.",
            "recommended_visual": "Comparativo mesmo vs outro município + tabela top-10 com cauda agrupada",
        },
        {
            "id": "B-Q4",
            "niche": "study_b_scorpionism",
            "source_of_question": "SBP / Ministério da Saúde (UTI e óbito pediátrico)",
            "question_pt": "Sexo, permanência, uso de UTI e óbito hospitalar variam por faixa etária em T63.2?",
            "question_en": "Do sex, length of stay, ICU admission, and in-hospital death vary by age stratum in T63.2?",
            "sihsus_answerable": "yes",
            "variable_and_denominator": "SEXO, DIAS_PERM, MARCA_UTI/UTI_MES_TO, MORTE estratificados por FAIXA_ETARIA (supressão 2D)",
            "limit_pt": "Óbito no SIH registra apenas óbito intra-hospitalar em AIH SUS; óbito antes da internação pertence ao SIM/SINAN.",
            "limit_en": "SIH captures in-hospital SUS deaths only; pre-hospital deaths belong to SIM/SINAN.",
            "recommended_visual": "Tabela estratificada por faixa etária com supressão 2D",
        },
        {
            "id": "B-Q5",
            "niche": "study_b_scorpionism",
            "source_of_question": "RECORD Statement / Auditoria de Codificação SIH/SUS",
            "question_pt": "Em que proporção T63.2 aparece pareado com X22 (causa externa) e o que significa a ausência de X22?",
            "question_en": "How often is T63.2 paired with external-cause code X22, and what does missing X22 mean?",
            "sihsus_answerable": "yes",
            "variable_and_denominator": "DIAG_PRINC=T63.2 com vs sem X22 em DIAGSEC1..9",
            "limit_pt": "Ausência de X22 indica sub-registro da causa externa secundária na AIH, não ausência de picada de escorpião.",
            "limit_en": "Missing X22 reflects secondary external-cause under-coding, not absence of scorpion sting.",
            "recommended_visual": "Barras empilhadas anuais T63.2+X22 vs T63.2 sem X22",
        },
        {
            "id": "B-Q6",
            "niche": "study_b_scorpionism",
            "source_of_question": "Vigilância Epidemiológica / SINAN & SIM",
            "question_pt": "O SIH/SUS mede todos os acidentes escorpiônicos, tempo até soroterapia, número de ampolas e óbitos fora do hospital?",
            "question_en": "Does SIH/SUS capture all scorpion stings, time-to-antivenom, vial counts, or out-of-hospital deaths?",
            "sihsus_answerable": "not_answerable",
            "variable_and_denominator": "Não respondível neste recorte (exige triangulação com SINAN e SIM)",
            "limit_pt": "SIH/SUS enxerga apenas internações SUS; casos leves/ambulatoriais, soro fora da AIH e óbitos pré-hospitalares exigem SINAN/SIM.",
            "limit_en": "SIH/SUS sees SUS hospitalizations only; mild/outpatient stings, pre-admission antivenom, and pre-hospital deaths require SINAN/SIM.",
            "recommended_visual": "Cartão explícito 'Não respondível neste recorte' com sistemas externos requeridos",
        },
        {
            "id": "C-Q1",
            "niche": "study_c_covid19",
            "source_of_question": "SIVEP-Gripe / Fiocruz InfoGripe / RESS",
            "question_pt": "Como B34.2, U07.1 e U07.2 variaram por ano e idade em MG (2015–2025) e o que explica U07.1=0?",
            "question_en": "How did B34.2, U07.1, and U07.2 vary by year and age in MG (2015–2025), and why is U07.1=0?",
            "sihsus_answerable": "yes",
            "variable_and_denominator": "DIAG_PRINC e DIAGSEC1..9 (B34.2, U07.1, U07.2); 2015–2019 pré-pandemia estrutural=0",
            "limit_pt": "No faturamento SIH/SUS brasileiro, B34.2 concentrou 100% dos registros MG 0–17; U07.1=0 reflete regra de faturamento AIH, não ausência de confirmação laboratorial no SIVEP-Gripe.",
            "limit_en": "In Brazilian SIH/SUS billing, B34.2 captured 100% of MG 0–17 records; U07.1=0 reflects AIH billing rules rather than lack of lab confirmation in SIVEP-Gripe.",
            "recommended_visual": "Série anual 2015–2025 com faixa pré-pandêmica 2015–2019 + nota de codificação",
        },
        {
            "id": "C-Q2",
            "niche": "study_c_covid19",
            "source_of_question": "Jornal de Pediatria / SBP / Lancet Child & Adolescent Health",
            "question_pt": "Lactentes (<1 ano) e adolescentes (10–17) tiveram padrões distintos de internação, permanência, UTI e óbito hospitalar?",
            "question_en": "Did infants (<1y) and adolescents (10–17y) show distinct hospitalization, LOS, ICU, and in-hospital death patterns?",
            "sihsus_answerable": "yes",
            "variable_and_denominator": "FAIXA_ETARIA × (DIAS_PERM, UTI_MES_TO/MARCA_UTI, MORTE) em 2020–2025 com supressão 2D",
            "limit_pt": "Sem ajuste para comorbidades crônicas nem confirmação laboratorial individual (exige SIVEP-Gripe).",
            "limit_en": "Unadjusted for chronic comorbidities or individual lab confirmation (requires SIVEP-Gripe).",
            "recommended_visual": "Barras horizontais por faixa etária + tabela de permanência/UTI/óbito",
        },
        {
            "id": "C-Q3",
            "niche": "study_c_covid19",
            "source_of_question": "Gestão Regional SUS-MG / BMJ Open",
            "question_pt": "Há diferença entre município de residência e de ocorrência nas internações B34.2 em MG?",
            "question_en": "Is there a residence vs. occurrence difference in MG B34.2 hospitalizations?",
            "sihsus_answerable": "yes",
            "variable_and_denominator": "MUNIC_RES vs MUNIC_MOV em 2020–2025; top-10 municípios >=5 com cauda agrupada",
            "limit_pt": "Concentração em polos reflete referência hospitalar pediátrica e leitos de UTI.",
            "limit_en": "Hub concentration reflects pediatric hospital referral networks and ICU capacity.",
            "recommended_visual": "Fluxo mesmo vs outro município + tabela top-10",
        },
        {
            "id": "C-Q4",
            "niche": "study_c_covid19",
            "source_of_question": "OMS / RECORD Statement / SIVEP-Gripe & SI-PNI",
            "question_pt": "O painel pode medir incidência populacional, letalidade geral, efeito de vacina ou impacto de variante?",
            "question_en": "Can this dashboard measure population incidence, overall case fatality, vaccine effectiveness, or variant impact?",
            "sihsus_answerable": "not_answerable",
            "variable_and_denominator": "Não respondível neste recorte (exige vínculo com SIVEP-Gripe, e-SUS Notifica, SIM e SI-PNI)",
            "limit_pt": "SIH/SUS não possui estado vacinal, sequenciamento de variante nem casos leves/não hospitalizados; associação temporal ≠ causalidade.",
            "limit_en": "SIH/SUS lacks vaccination status, variant sequencing, and non-hospitalized cases; temporal association ≠ causality.",
            "recommended_visual": "Cartão explícito 'Não respondível neste recorte' + matriz de triangulação externa",
        },
    ]

    result = {
        "period": "2015-2025",
        "scope_territory": "Minas Gerais (UF 31)",
        "unit": "AIH (nunca paciente)",
        "study_b_empirical": b_emp,
        "study_c_empirical": c_emp,
        "questions_catalog": questions_catalog,
    }
    leaks = _scan_any_small_ints(result)
    result["anti_oracle_small_int_scan"] = {"passed": len(leaks) == 0, "leaks": leaks}

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_bytes((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return result
