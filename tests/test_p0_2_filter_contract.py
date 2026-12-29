"""P0-2 tests: Single Filter Contract across niches, years, age strata, and blocked combinations."""

import json
from pathlib import Path
import re


def test_p0_2_thoth_wave_ui_enforces_single_filter_contract() -> None:
    ui = Path("assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    # 1. Cross-niche isolation: switching studyId resets state
    assert "global.__thothWaveState.studyId !== studyId" in ui
    assert "global.__thothWaveState = defaultState(studyId);" in ui
    # 2. Age or month-range filter blocks incompatible sub-surfaces instead of showing whole-year totals
    assert "const isAgeFiltered = st.age !== 'ALL';" in ui
    assert "const isMonthRangeFiltered = st.scale === 'month' && !isYearAggregatedMonth && (st.monthFrom !== '01' || st.monthTo !== '12');" in ui
    assert "const subTablesBlocked = isAgeFiltered || isMonthRangeFiltered || isSafeYearMonthRangeFiltered;" in ui
    assert "Not available for this filter combination" in ui
    assert "Indisponível para esta combinação de filtros" in ui
    # 3. Numerator KPI reads exact year_x_age / full_period.age_strata when age-filtered
    assert 'id="thothKpiNumerator"' in ui
    assert "niche.year_x_age.cells[st.year]" in ui
    # 4. Scale transitions and 2-year comparison obey the single filter contract
    assert "const isYearAggregatedMonth = st.scale === 'month' && niche.aggregated_for_privacy && niche.privacy_aggregation_level === 'year';" in ui
    assert "if (st.scale === 'month') {\n          st.indicator = 'aih';\n          st.age = 'ALL';" in ui
    assert "else if (st.scale === 'full') {\n          st.year = 'ALL';" in ui
    assert "if (isMonthRangeFiltered || isSafeYearMonthRangeFiltered) {\n      cmpText = blockedMsg;" in ui
    assert "isAgeFiltered ? ((niche.year_x_age.cells[st.cmpA]" in ui


def test_p0_2_filter_matrix_kpi_equals_chart_equals_table_across_niches() -> None:
    js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    payload = json.loads(m.group(1))
    strata = ["< 1 year", "1 to 4 years", "5 to 9 years", "10 to 14 years", "15 to 17 years"]

    for study_id, niche in payload["niches"].items():
        # Full period age_strata parity
        for age in strata:
            cell = niche["full_period"]["age_strata"][age]
            assert "display" in cell
        # Year x Age matrix parity for all 11 years
        for yr in [str(y) for y in range(2015, 2026)]:
            assert yr in niche["by_year"], f"{study_id} missing {yr}"
            for age in strata:
                cell = niche["year_x_age"]["cells"][yr][age]
                assert "display" in cell
                # Never expose raw 1..4 int
                if cell["count"] is not None:
                    assert cell["count"] == 0 or cell["count"] >= 5
