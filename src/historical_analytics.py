"""Multi-Year (2015–2025) Historical SIH/SUS Aggregation & Highlights Engine.

Aggregates all validated monthly competencies across a multi-year period (e.g.
132 months from Jan 2015 to Dec 2025) strictly from verified Extraction Harness
artifacts, preserving per-stage mathematical reconciliation and non-causal notes.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import pandas as pd

from acquisition.services.file_manager import read_execution_history
from src.annual_analytics import _rank_chapter_v_codes, _select_dominant_age_stratum
from src.epidemiological_analytics import (
    AGE_STRATA_ORDER,
    CHAPTER_V_SUBGROUPS,
    classify_chapter_v_subgroup,
    compute_epidemiological_expansion,
    is_chapter_v_code,
    normalize_icd10_code,
)

HISTORICAL_ANALYTICS_VERSION = "1.0.0"


def _pandemic_phase(year: int) -> Tuple[str, str, str]:
    if year <= 2019:
        return ("pre_pandemic", "Pre-Pandemic (2015–2019)", "Pré-Pandemia (2015–2019)")
    if year <= 2021:
        return ("pandemic", "Pandemic Period (2020–2021)", "Período Pandêmico (2020–2021)")
    return ("post_pandemic", "Post-Pandemic (2022–2025)", "Pós-Pandemia (2022–2025)")


def _latest_passing_runs_by_comp(
    logs_dir: Path,
    uf: str,
) -> Dict[str, Dict[str, Any]]:
    history = read_execution_history(Path(logs_dir))
    target_uf = uf.upper()
    out: Dict[str, Dict[str, Any]] = {}
    for event in history:
        status = str(event.get("validation_status", ""))
        if status not in {"PASSED", "PASSED_WITH_WARNINGS"}:
            continue
        if str(event.get("uf", target_uf)).upper() != target_uf:
            continue
        comp = str(event.get("competency", ""))
        if not comp:
            continue
        has_rec = bool((event.get("reconciliation") or {}).get("raw_rows"))
        if comp not in out:
            out[comp] = event
        elif not bool((out[comp].get("reconciliation") or {}).get("raw_rows")) and has_rec:
            out[comp] = event
    return out


def load_historical_analytics_from_disk(
    start_year: int = 2015,
    end_year: int = 2025,
    uf: str = "MG",
    logs_dir: Path = Path("logs"),
    validated_dir: Path = Path("data/validated"),
    raw_dir: Optional[Path] = Path("data/raw/sihsus"),
) -> Dict[str, Any]:
    """Compute complete multi-year (2015–2025) reconciliation, time series, and factorial highlights."""
    target_uf = str(uf).upper()
    passing_by_comp = _latest_passing_runs_by_comp(Path(logs_dir), target_uf)
    val_dir = Path(validated_dir)

    yearly_series: List[Dict[str, Any]] = []
    monthly_series: List[Dict[str, Any]] = []
    all_frames: List[pd.DataFrame] = []

    tot_raw = 0
    tot_moc = 0
    tot_acc = 0
    tot_s1 = 0
    tot_s2 = 0
    tot_s3 = 0
    tot_s4 = 0
    tot_tgt_rej = 0
    tot_uniq_rej = 0
    months_validated_total = 0
    all_reconciled = True

    for yr in range(start_year, end_year + 1):
        y_frames: List[pd.DataFrame] = []
        y_raw = 0
        y_moc = 0
        y_acc = 0
        y_s1 = 0
        y_s2 = 0
        y_s3 = 0
        y_s4 = 0
        y_tgt_rej = 0
        y_uniq_rej = 0
        y_capv = 0
        y_dep = 0
        y_mood = 0
        y_other_cv = 0
        y_x = 0
        y_months_ok = 0

        for mo in range(1, 13):
            comp = f"{yr:04d}-{mo:02d}"
            stem = f"RD{target_uf}{str(yr)[-2:]}{mo:02d}"
            pq_p = val_dir / f"{stem}_validated.parquet"
            csv_p = val_dir / f"{stem}_validated.csv"

            df_m: Optional[pd.DataFrame] = None
            if pq_p.exists():
                df_m = pd.read_parquet(pq_p)
            elif csv_p.exists():
                df_m = pd.read_csv(csv_p, dtype=str, low_memory=False)

            ev = passing_by_comp.get(comp)
            audit = (ev or {}).get("reconciliation") or {}

            if df_m is None:
                monthly_series.append(
                    {
                        "competency": comp,
                        "year": yr,
                        "month": mo,
                        "status": "PENDING",
                        "raw_rows": 0,
                        "after_munic_res": 0,
                        "accepted_aihs": 0,
                        "chapter_v_aihs": 0,
                        "depressive_episodes": 0,
                        "self_harm_x60_x84": 0,
                    }
                )
                continue

            y_months_ok += 1
            months_validated_total += 1
            df_copy = df_m.copy()
            df_copy["COMPETENCIA"] = comp
            df_copy["_COMPETENCY"] = comp
            y_frames.append(df_copy)
            all_frames.append(df_copy)

            acc_n = int(len(df_copy))
            m_raw = int(audit.get("raw_rows", acc_n))
            m_moc = int(audit.get("after_munic_res_filter", acc_n))
            m_s1 = int(audit.get("rejected_stage_1_geography", max(0, m_raw - m_moc)))
            m_s2 = int(audit.get("rejected_stage_2_age", max(0, m_moc - acc_n)))
            m_s3 = int(audit.get("rejected_stage_3_dates", 0))
            m_s4 = int(audit.get("rejected_stage_4_quality", 0))
            m_tgt = int(audit.get("rejected_target_municipality", m_s2 + m_s3 + m_s4))
            m_uniq = int(audit.get("rejected_rows", max(0, m_raw - acc_n)))
            if audit and audit.get("reconciliation_balanced") is False:
                all_reconciled = False

            diag_s = (
                df_copy["DIAG_PRINC"].apply(normalize_icd10_code)
                if "DIAG_PRINC" in df_copy.columns
                else pd.Series("", index=df_copy.index)
            )
            sub_s = diag_s.apply(classify_chapter_v_subgroup)
            m_capv = int(sub_s.notna().sum())
            m_dep = int((sub_s == "depressive_episodes").sum())
            m_mood = int((sub_s == "mood_disorders").sum())
            m_ocv = int((sub_s == "mental_behavioral_disorders").sum())

            # Quick month X60-X84 scan across principal & DIAGSEC1..9
            m_x_cnt = 0
            x_cols = [c for c in ["DIAG_PRINC", *[f"DIAGSEC{i}" for i in range(1, 10)], "DIAG_SECUN"] if c in df_copy.columns]
            if x_cols and acc_n > 0:
                x_mask = pd.Series(False, index=df_copy.index)
                for col in x_cols:
                    x_mask |= df_copy[col].fillna("").astype(str).str.strip().str.upper().str.match(r"^X(6[0-9]|7[0-9]|8[0-4])")
                m_x_cnt = int(x_mask.sum())

            y_raw += m_raw
            y_moc += m_moc
            y_acc += acc_n
            y_s1 += m_s1
            y_s2 += m_s2
            y_s3 += m_s3
            y_s4 += m_s4
            y_tgt_rej += m_tgt
            y_uniq_rej += m_uniq
            y_capv += m_capv
            y_dep += m_dep
            y_mood += m_mood
            y_other_cv += m_ocv
            y_x += m_x_cnt

            monthly_series.append(
                {
                    "competency": comp,
                    "year": yr,
                    "month": mo,
                    "status": "VALIDATED",
                    "raw_rows": m_raw,
                    "after_munic_res": m_moc,
                    "accepted_aihs": acc_n,
                    "chapter_v_aihs": m_capv,
                    "depressive_episodes": m_dep,
                    "self_harm_x60_x84": m_x_cnt,
                }
            )

        tot_raw += y_raw
        tot_moc += y_moc
        tot_acc += y_acc
        tot_s1 += y_s1
        tot_s2 += y_s2
        tot_s3 += y_s3
        tot_s4 += y_s4
        tot_tgt_rej += y_tgt_rej
        tot_uniq_rej += y_uniq_rej

        y_df = pd.concat(y_frames, ignore_index=True) if y_frames else pd.DataFrame()
        y_unique_n_aih = (
            int(y_df["N_AIH"].astype("string").str.strip().replace("", pd.NA).dropna().nunique())
            if len(y_df) > 0 and "N_AIH" in y_df.columns
            else y_acc
        )
        mean_los_cv = None
        mean_los_all = None
        if len(y_df) > 0 and "DIAS_PERM" in y_df.columns:
            dp_all = pd.to_numeric(y_df["DIAS_PERM"], errors="coerce")
            dp_all_v = dp_all[dp_all.notna() & (dp_all >= 0)]
            if len(dp_all_v) > 0:
                mean_los_all = round(float(dp_all_v.mean()), 2)
            if y_capv > 0:
                diag_y = y_df["DIAG_PRINC"].apply(normalize_icd10_code)
                dp_cv = dp_all[diag_y.apply(is_chapter_v_code) & dp_all.notna() & (dp_all >= 0)]
                if len(dp_cv) > 0:
                    mean_los_cv = round(float(dp_cv.mean()), 2)

        phase_key, phase_en, phase_pt = _pandemic_phase(yr)
        yearly_series.append(
            {
                "year": yr,
                "months_validated": y_months_ok,
                "months_expected": 12,
                "status": "VALIDATED" if y_months_ok == 12 else ("PARTIAL" if y_months_ok > 0 else "PENDING"),
                "pandemic_phase_key": phase_key,
                "pandemic_phase_en": phase_en,
                "pandemic_phase_pt": phase_pt,
                "raw_rows": y_raw,
                "after_munic_res": y_moc,
                "accepted_aihs": y_acc,
                "unique_n_aih": y_unique_n_aih,
                "chapter_v_aihs": y_capv,
                "chapter_v_share_pct": round((y_capv / y_acc) * 100.0, 2) if y_acc else 0.0,
                "depressive_episodes": y_dep,
                "mood_disorders": y_mood,
                "other_chapter_v": y_other_cv,
                "self_harm_x60_x84": y_x,
                "mean_los_cap_v": mean_los_cv,
                "mean_los_all": mean_los_all,
                "reconciliation_balanced": (y_raw == y_acc + y_uniq_rej),
            }
        )

    combined_df = pd.concat(all_frames, ignore_index=True) if all_frames else pd.DataFrame()
    if len(combined_df) > 0 and "N_AIH" in combined_df.columns:
        uniq_hist_n_aih = int(combined_df["N_AIH"].astype("string").str.strip().replace("", pd.NA).dropna().nunique())
        cross_dup = max(0, int(len(combined_df)) - uniq_hist_n_aih)
    else:
        uniq_hist_n_aih = tot_acc
        cross_dup = 0

    ep_hist = compute_epidemiological_expansion(combined_df, raw_dir=raw_dir)
    # Keep historical explorer snapshot compact if needed for browser responsiveness
    explorer = ep_hist.get("research_explorer_records") or []
    explorer_total = len(explorer)
    if explorer_total > 1800:
        priority = [
            r for r in explorer
            if r.get("plausibilityFlag") != "PLAUSIBLE"
            or any(d in (r.get("dimensions") or []) for d in ("x60_x84_linked_capv", "x60_x84_isolated", "y10_y34_undetermined", "capv_secondary", "t36_t50_drug_poisoning"))
        ]
        remainder = [r for r in explorer if r not in priority]
        ep_hist["research_explorer_records"] = (priority + remainder)[:1800]
        ep_hist["research_explorer_total_available"] = explorer_total
    else:
        ep_hist["research_explorer_total_available"] = explorer_total

    val_years = [y for y in yearly_series if y["months_validated"] > 0]
    val_months = [m for m in monthly_series if m["status"] == "VALIDATED"]
    peak_year_cv = max(val_years, key=lambda y: (y["chapter_v_aihs"], y["year"]), default=None)
    peak_year_all = max(val_years, key=lambda y: (y["accepted_aihs"], y["year"]), default=None)
    peak_month_cv = max(val_months, key=lambda m: (m["chapter_v_aihs"], m["competency"]), default=None)
    peak_month_all = max(val_months, key=lambda m: (m["accepted_aihs"], m["competency"]), default=None)

    cv_by_age = ep_hist["chapter_v_by_age"]
    dom_cv_age = _select_dominant_age_stratum(cv_by_age.get("age_totals") or {})

    if len(combined_df) > 0:
        diag_all = combined_df["DIAG_PRINC"].apply(normalize_icd10_code)
        df_capv_all = combined_df[diag_all.apply(is_chapter_v_code)]
        ov_rank = _rank_chapter_v_codes(df_capv_all)
        if dom_cv_age.get("ageEn"):
            df_dom = df_capv_all[df_capv_all["FAIXA_ETARIA"].astype(str) == dom_cv_age["ageEn"]]
            dom_rank = _rank_chapter_v_codes(df_dom)
        else:
            dom_rank = _rank_chapter_v_codes(combined_df.iloc[0:0])
    else:
        ov_rank = _rank_chapter_v_codes(combined_df)
        dom_rank = _rank_chapter_v_codes(combined_df)

    # Descriptive multi-period summary (non-causal)
    period_buckets: Dict[str, List[Dict[str, Any]]] = {"pre_pandemic": [], "pandemic": [], "post_pandemic": []}
    for y in val_years:
        period_buckets.setdefault(y["pandemic_phase_key"], []).append(y)
    period_summary = []
    for p_key, lbl_en, lbl_pt in [
        ("pre_pandemic", "Pre-Pandemic (2015–2019)", "Pré-Pandemia (2015–2019)"),
        ("pandemic", "Pandemic Period (2020–2021)", "Período Pandêmico (2020–2021)"),
        ("post_pandemic", "Post-Pandemic (2022–2025)", "Pós-Pandemia (2022–2025)"),
    ]:
        items = period_buckets.get(p_key, [])
        yrs_n = len(items)
        sum_acc = sum(i["accepted_aihs"] for i in items)
        sum_cv = sum(i["chapter_v_aihs"] for i in items)
        sum_dep = sum(i["depressive_episodes"] for i in items)
        period_summary.append(
            {
                "phaseKey": p_key,
                "labelEn": lbl_en,
                "labelPt": lbl_pt,
                "yearsCount": yrs_n,
                "accepted_aihs": sum_acc,
                "chapter_v_aihs": sum_cv,
                "depressive_episodes": sum_dep,
                "mean_annual_cap_v": round(sum_cv / yrs_n, 1) if yrs_n else 0.0,
                "chapter_v_share_pct": round((sum_cv / sum_acc) * 100.0, 2) if sum_acc else 0.0,
            }
        )

    expected_total = (end_year - start_year + 1) * 12
    balanced = (
        all_reconciled
        and (tot_raw == tot_moc + tot_s1)
        and (tot_moc == tot_acc + tot_tgt_rej)
        and (tot_raw == tot_acc + tot_uniq_rej)
    )

    return {
        "historical_analytics_version": HISTORICAL_ANALYTICS_VERSION,
        "uf": target_uf,
        "start_year": start_year,
        "end_year": end_year,
        "period_label": f"{start_year}-{end_year}",
        "months_expected": expected_total,
        "months_validated": months_validated_total,
        "full_series_complete": months_validated_total == expected_total,
        "yearly_series": yearly_series,
        "monthly_series": monthly_series,
        "reconciliation_historical": {
            "raw_rows": tot_raw,
            "rejected_stage_1_geography": tot_s1,
            "after_munic_res": tot_moc,
            "rejected_stage_2_age": tot_s2,
            "after_age_0_17": tot_moc - tot_s2,
            "rejected_stage_3_dates": tot_s3,
            "rejected_stage_4_quality": tot_s4,
            "final_validated": tot_acc,
            "unique_n_aih_across_series": uniq_hist_n_aih,
            "cross_month_repeated_n_aih_count": cross_dup,
            "rejected_target_municipality": tot_tgt_rej,
            "unique_rejected_records": tot_uniq_rej,
            "reconciliation_balanced": balanced,
        },
        "highlights_historical": {
            "peak_year_chapter_v": peak_year_cv,
            "peak_year_all_pediatric": peak_year_all,
            "peak_month_chapter_v": peak_month_cv,
            "peak_month_all_pediatric": peak_month_all,
            "dominant_age_group_chapter_v": dom_cv_age,
            "top_in_dominant_age_group_chapter_v": dom_rank,
            "overall_chapter_v_ranking": ov_rank,
            "pandemic_period_comparison": period_summary,
        },
        "epidemiological_historical": ep_hist,
    }
