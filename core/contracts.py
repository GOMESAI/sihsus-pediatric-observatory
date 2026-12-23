"""Contracts, Pandera structural schemas, and Barreira 1 (PEDIATRIC_ENVELOPE_0_17)."""

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import pandera.pandas as pa

from src.transform_clean import assign_age_stratum, normalize_sih_age_years

PEDIATRIC_AGE_MIN = 0
PEDIATRIC_AGE_MAX = 17
PEDIATRIC_AGE_STRATA: Tuple[str, ...] = (
    "< 1 year",
    "1 to 4 years",
    "5 to 9 years",
    "10 to 14 years",
    "15 to 17 years",
)
VALID_STUDY_PATHS: Tuple[str, ...] = (
    "study_a_pediatric_mh",
    "study_b_scorpionism",
    "study_c_covid19",
)

BRONZE_REQUIRED_COLUMNS: Tuple[str, ...] = (
    "N_AIH",
    "MUNIC_RES",
    "MUNIC_MOV",
    "COD_IDADE",
    "IDADE",
    "SEXO",
    "DT_INTER",
    "DT_SAIDA",
    "DIAG_PRINC",
    "IDENT",
    "DIAS_PERM",
    "VAL_TOT",
    "_bronze_source_file",
    "_bronze_sha256",
    "_bronze_competency",
)

BRONZE_STRUCTURAL_SCHEMA = pa.DataFrameSchema(
    columns={
        "N_AIH": pa.Column(str, nullable=False, coerce=True),
        "MUNIC_RES": pa.Column(str, nullable=False, coerce=True),
        "COD_IDADE": pa.Column(str, nullable=False, coerce=True),
        "IDADE": pa.Column(str, nullable=False, coerce=True),
        "DT_INTER": pa.Column(str, nullable=False, coerce=True),
        "DT_SAIDA": pa.Column(str, nullable=False, coerce=True),
        "DIAG_PRINC": pa.Column(str, nullable=False, coerce=True),
        "IDENT": pa.Column(str, nullable=False, coerce=True),
        "_bronze_source_file": pa.Column(str, nullable=False, coerce=True),
        "_bronze_sha256": pa.Column(str, pa.Check.str_length(min_value=64, max_value=64), nullable=False, coerce=True),
        "_bronze_competency": pa.Column(str, pa.Check.str_matches(r"^\d{4}-\d{2}$"), nullable=False, coerce=True),
    },
    strict=False,
)

PEDIATRIC_ENVELOPE_SCHEMA = pa.DataFrameSchema(
    columns={
        "N_AIH": pa.Column(str, nullable=False, coerce=True),
        "IDADE_ANOS": pa.Column(
            float,
            checks=pa.Check.in_range(min_value=float(PEDIATRIC_AGE_MIN), max_value=17.999999, include_min=True, include_max=True),
            nullable=False,
            coerce=True,
        ),
        "FAIXA_ETARIA": pa.Column(
            str,
            checks=pa.Check.isin(list(PEDIATRIC_AGE_STRATA)),
            nullable=False,
            coerce=True,
        ),
    },
    strict=False,
)


@dataclass
class BronzeIngestionReceipt:
    """Auditable receipt generated when raw DATASUS DBC records enter neutral Bronze storage."""

    bronze_parquet_path: str
    meta_json_path: str
    source_dbc_path: str
    source_sha256: str
    source_size_bytes: int
    uf: str
    competency: str
    raw_row_count: int
    column_count: int
    ingested_at_utc: str
    schema_validated: bool = True
    series_summary: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class StudyProtocolSpec:
    """Isolated Layer B protocol specification constrained strictly to 0–17 pediatric care."""

    study_id: str
    title_en: str
    title_pt: str
    target_scope_label: str
    icd10_inclusion_rules: List[str]
    secondary_cause_rules: List[str] = field(default_factory=list)
    municipality_filter: Optional[str] = None
    age_min: int = PEDIATRIC_AGE_MIN
    age_max: int = PEDIATRIC_AGE_MAX
    allow_adults: bool = False
    output_subdir: str = ""

    def __post_init__(self) -> None:
        if self.study_id not in VALID_STUDY_PATHS:
            raise ValueError(f"Unsupported study_id '{self.study_id}'. Allowed: {VALID_STUDY_PATHS}")
        if self.allow_adults or self.age_min < PEDIATRIC_AGE_MIN or self.age_max > PEDIATRIC_AGE_MAX:
            raise ValueError(
                f"PEDIATRIC_ENVELOPE_0_17 violation in {self.study_id}: "
                f"studies in this ecosystem must remain strictly 0–17 years (adults excluded)."
            )
        if not self.output_subdir:
            self.output_subdir = f"data/studies/{self.study_id}"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class GateDecisionReceipt:
    """Auditable decision record for Menu Especial ('Revisar e Prosseguir')."""

    gate_execution_id: str
    timestamp_utc: str
    study_id: str
    action: str
    reviewer_note: str
    bronze_parquet_path: str
    bronze_sha256: str
    raw_bronze_rows: int
    eligible_0_17_rows: int
    rejected_adults_and_invalid_age: int
    output_namespace: str
    proceeded: bool
    summary: Dict[str, Any] = field(default_factory=dict)
    rejected_adults_18_plus: int = 0
    rejected_invalid_age: int = 0
    rejected_unknown_age: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def validate_bronze_schema(df: pd.DataFrame) -> pd.DataFrame:
    """Validate structural Bronze columns using Pandera without imposing clinical/study filters."""
    missing = [col for col in BRONZE_REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Neutral Bronze missing required structural columns: {missing}")
    working = df.copy()
    for col in ("N_AIH", "MUNIC_RES", "COD_IDADE", "IDADE", "DT_INTER", "DT_SAIDA", "DIAG_PRINC", "IDENT"):
        working[col] = working[col].fillna("").astype(str).str.strip()
    return BRONZE_STRUCTURAL_SCHEMA.validate(working)


def enforce_pediatric_envelope(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """Barreira 1 (PEDIATRIC_ENVELOPE_0_17): Deterministically admit only 0–17 years and reject 18+/invalid."""
    working = df.copy()
    age_series = normalize_sih_age_years(working)
    working["IDADE_ANOS"] = pd.to_numeric(age_series, errors="coerce")
    valid_mask = working["IDADE_ANOS"].notna() & (working["IDADE_ANOS"] >= PEDIATRIC_AGE_MIN) & (working["IDADE_ANOS"] <= PEDIATRIC_AGE_MAX)

    pediatric_df = working.loc[valid_mask].copy()
    rejected_df = working.loc[~valid_mask].copy()
    ages = pediatric_df["IDADE_ANOS"].astype(float)
    pediatric_df["FAIXA_ETARIA"] = pd.cut(
        ages,
        bins=[-0.001, 0.999999, 4.999999, 9.999999, 14.999999, 17.999999],
        labels=list(PEDIATRIC_AGE_STRATA),
    ).astype(str)
    pediatric_df["IDADE_ANOS"] = ages

    if len(pediatric_df) > 0:
        validate_pediatric_study_frame(pediatric_df)

    adults_mask = working["IDADE_ANOS"].notna() & (working["IDADE_ANOS"] > PEDIATRIC_AGE_MAX)
    non_adult_rejected_mask = ~valid_mask & ~adults_mask

    raw_idade = (
        working["IDADE"].astype(str).str.strip()
        if "IDADE" in working.columns
        else pd.Series("", index=working.index)
    )
    raw_cod = (
        working["COD_IDADE"].astype(str).str.strip()
        if "COD_IDADE" in working.columns
        else pd.Series("", index=working.index)
    )
    unknown_tokens = {"", "nan", "None", "NA", "NaN", "<NA>"}
    unknown_mask = non_adult_rejected_mask & (
        raw_idade.isin(unknown_tokens) | raw_cod.isin(unknown_tokens | {"0", "9"})
    )
    invalid_mask = non_adult_rejected_mask & ~unknown_mask

    rejected_adults_18_plus = int(adults_mask.sum())
    rejected_unknown_age = int(unknown_mask.sum())
    rejected_invalid_age = int(invalid_mask.sum())

    stats = {
        "barrier": "PEDIATRIC_ENVELOPE_0_17",
        "input_rows": int(len(working)),
        "pediatric_0_17_rows": int(len(pediatric_df)),
        "rejected_adults_or_invalid_age": int(len(rejected_df)),
        "rejected_adults_18_plus": rejected_adults_18_plus,
        "rejected_invalid_age": rejected_invalid_age,
        "rejected_unknown_age": rejected_unknown_age,
        "adults_included_count": 0,
    }
    return pediatric_df, rejected_df, stats


def validate_pediatric_study_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Pandera contract check guaranteeing 0–17 pediatric bounds and valid stratum labels."""
    return PEDIATRIC_ENVELOPE_SCHEMA.validate(df)
