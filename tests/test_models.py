import pandas as pd
import pytest
from src.models import active_by_year, state_counts, _safe_int


def test_active_by_year_counts_correctly():
    df = pd.DataFrame([
        {"start_year": 1880.0, "end_year": 1920.0},
        {"start_year": 1900.0, "end_year": float("nan")},
    ])
    result = active_by_year(df, 1880, 1963)
    assert result.loc[result["year"] == 1880, "active_papers"].iloc[0] == 1
    assert result.loc[result["year"] == 1910, "active_papers"].iloc[0] == 2
    assert result.loc[result["year"] == 1930, "active_papers"].iloc[0] == 1


def test_active_by_year_empty():
    result = active_by_year(pd.DataFrame(), 1880, 1920)
    assert result.empty


def test_state_counts_basic():
    df = pd.DataFrame([
        {"state": "Texas"},
        {"state": "Texas"},
        {"state": "Wisconsin"},
    ])
    result = state_counts(df)
    assert result.loc[result["state"] == "Texas", "count"].iloc[0] == 2
    assert result.loc[result["state"] == "Wisconsin", "count"].iloc[0] == 1


def test_state_counts_empty():
    assert state_counts(pd.DataFrame()).empty


def test_safe_int_handles_none():
    import math
    assert math.isnan(_safe_int(None))
    assert _safe_int("1920") == 1920.0
