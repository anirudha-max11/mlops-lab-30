import pandas as pd
import pytest
from hypothesis import given, settings, strategies as st

from loanrisk.clean import (
    VALID_REGIONS,
    clean,
    drop_invalid_rows,
    fill_missing,
    normalise_region,
    to_numbers,
)


def _sample_df():
    return pd.DataFrame(
        {
            "region": ["  north ", "SOUTH", "mars", "  East"],
            "age": [25, 40, 30, 50],
            "income": [50000.0, 60000.0, None, 70000.0],
            "employment_years": [2.0, None, 5.0, 8.0],
        }
    )


def test_normalise_region_strips_and_titles():
    df = pd.DataFrame({"region": ["  north ", "wEsT", "  CENTRAL  "]})
    out = normalise_region(df)
    assert out["region"].tolist() == ["North", "West", "Central"]


def test_clean_does_not_mutate_input():
    df = _sample_df()
    before = df.copy(deep=True)
    _ = clean(df)
    pd.testing.assert_frame_equal(df, before)


def test_normalise_region_unknown_values():
    df = pd.DataFrame({"region": ["Atlantis", "", None, "  mars "]})
    out = normalise_region(df)
    assert out["region"].tolist() == ["Unknown", "Unknown", "Unknown", "Unknown"]


def test_normalise_region_does_not_mutate_input():
    df = pd.DataFrame({"region": ["  north "]})
    _ = normalise_region(df)
    assert df["region"].iloc[0] == "  north "


def test_drop_invalid_rows_bounds():
    df = pd.DataFrame(
        {
            "age": [17, 18, 100, 101, 30, 40],
            "income": [1000, 2000, 3000, 4000, -1, 0],
        }
    )
    out = drop_invalid_rows(df)
    assert len(out) == 3
    assert out["age"].tolist() == [18, 100, 40]
    assert out["income"].tolist() == [2000, 3000, 0]


def test_drop_invalid_rows_resets_index():
    df = pd.DataFrame({"age": [10, 25, 120, 35], "income": [100, 200, 300, 400]})
    out = drop_invalid_rows(df)
    assert out.index.tolist() == [0, 1]


def test_fill_missing_uses_median_for_both_columns():
    df = pd.DataFrame(
        {
            "income": [100.0, 200.0, 900.0, None],
            "employment_years": [1.0, 3.0, 10.0, None],
        }
    )
    out = fill_missing(df)
    assert out["income"].isna().sum() == 0
    assert out["employment_years"].isna().sum() == 0
    assert out["income"].iloc[3] == pytest.approx(200.0)
    assert out["employment_years"].iloc[3] == pytest.approx(3.0)


def test_fill_missing_handles_string_values():
    df = pd.DataFrame(
        {
            "income": ["100", "200", "bad", "300"],
            "employment_years": ["1", "bad", "3", "5"],
        }
    )
    out = fill_missing(df)
    assert out["income"].isna().sum() == 0
    assert out["employment_years"].isna().sum() == 0
    assert out["income"].iloc[2] == pytest.approx(200.0)
    assert out["employment_years"].iloc[1] == pytest.approx(3.0)


def test_clean_pipeline_end_to_end():
    out = clean(_sample_df())
    assert len(out) == 4
    assert out["region"].tolist() == ["North", "South", "Unknown", "East"]
    assert out["income"].isna().sum() == 0
    assert out["employment_years"].isna().sum() == 0


@given(
    regions=st.lists(
        st.one_of(st.none(), st.text(max_size=15)),
        min_size=1,
        max_size=20,
    )
)
@settings(max_examples=50)
def test_normalise_region_property(regions):
    df = pd.DataFrame({"region": regions})
    out = normalise_region(df)
    assert set(out["region"]).issubset(VALID_REGIONS | {"Unknown"})
    assert len(out) == len(df)


def test_drop_invalid_rows_removes_bad_age_and_income():
    raw = pd.DataFrame(
        {
            "age": [17, 25, 101, 40, 60],
            "income": [10000, 20000, 30000, -1, 40000],
        }
    )
    out = drop_invalid_rows(raw)
    assert out["age"].tolist() == [25, 60]
    assert out["income"].tolist() == [20000, 40000]


def test_to_numbers_coerces_invalid_values_without_mutating_input():
    df = pd.DataFrame(
        {
            "age": ["forty", "52"],
            "income": ["52,300", "60000"],
            "employment_years": ["unknown", "5"],
        }
    )

    out = to_numbers(df)

    assert out.isna().sum().to_dict() == {
        "age": 1,
        "income": 1,
        "employment_years": 1,
    }
    assert df.iloc[0].tolist() == ["forty", "52,300", "unknown"]
