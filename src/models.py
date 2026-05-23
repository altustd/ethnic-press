import pandas as pd
from .api import fetch_newspapers, fetch_pages


def newspapers_df(state: str = "", language: str = "") -> pd.DataFrame:
    raw = fetch_newspapers(language=language)
    if not raw:
        return pd.DataFrame()

    df = pd.DataFrame(raw)

    # Normalize state strings (API returns lowercase, e.g. "texas")
    if state:
        df = df[df["state"].str.lower() == state.lower()]

    return df.reset_index(drop=True)


def active_by_year(df: pd.DataFrame, year_start: int, year_end: int) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["year", "active_papers"])

    rows = []
    for yr in range(year_start, year_end + 1):
        active = df[
            (df["start_year"].fillna(9999) <= yr) &
            (df["end_year"].isna() | (df["end_year"] >= yr))
        ]
        rows.append({"year": yr, "active_papers": len(active)})
    return pd.DataFrame(rows)


def state_counts(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    return (
        df.groupby("state")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )


def pages_df(
    terms: str,
    language: str = "",
    state: str = "",
    year_start: int = 1770,
    year_end: int = 1963,
) -> pd.DataFrame:
    raw = fetch_pages(terms=terms, language=language,
                      year_start=year_start, year_end=year_end)
    if not raw:
        return pd.DataFrame()

    rows = []
    for item in raw:
        states = item.get("location_state") or []
        cities = item.get("location_city") or []
        date_str = item.get("date", "")
        year = int(str(date_str)[:4]) if date_str and len(str(date_str)) >= 4 else None

        partof = (item.get("partof_title") or [None])[0]
        title = partof or item.get("title", "")

        rows.append({
            "title": title[:80],
            "date": date_str,
            "year": year,
            "state": states[0] if states else "",
            "city": cities[0] if cities else "",
            "url": item.get("url", ""),
        })

    df = pd.DataFrame(rows)

    if state and not df.empty:
        df = df[df["state"].str.lower() == state.lower()]

    return df.reset_index(drop=True)
