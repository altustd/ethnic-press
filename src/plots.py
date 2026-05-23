import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

_STATE_ABBREV = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
    "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
    "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN",
    "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE",
    "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
    "New Mexico": "NM", "New York": "NY", "North Carolina": "NC",
    "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR",
    "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC",
    "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT",
    "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}


def plot_state_choropleth(counts: pd.DataFrame, title: str) -> go.Figure:
    if counts.empty:
        return _empty("No newspapers found")

    df = counts.copy()
    df["abbrev"] = df["state"].map(_STATE_ABBREV)
    df = df.dropna(subset=["abbrev"])

    fig = px.choropleth(
        df,
        locations="abbrev",
        locationmode="USA-states",
        color="count",
        scope="usa",
        color_continuous_scale="Blues",
        title=title,
        labels={"count": "Newspapers"},
        hover_data={"state": True, "count": True, "abbrev": False},
    )
    fig.update_layout(margin={"r": 0, "t": 40, "l": 0, "b": 0})
    return fig


def plot_timeline(df: pd.DataFrame, title: str) -> go.Figure:
    if df.empty:
        return _empty("No data")

    fig = px.line(
        df,
        x="year",
        y="active_papers",
        title=title,
        labels={"year": "Year", "active_papers": "Active Newspapers"},
    )
    fig.update_traces(line_color="#1f77b4", line_width=2)
    fig.update_layout(hovermode="x unified")
    return fig


def plot_hits_bar(df: pd.DataFrame, title: str) -> go.Figure:
    if df.empty:
        return _empty("No results")

    by_year = df.groupby("year").size().reset_index(name="hits")
    fig = px.bar(
        by_year,
        x="year",
        y="hits",
        title=title,
        labels={"year": "Year", "hits": "Articles Found"},
    )
    return fig


def _empty(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(
        text=msg, xref="paper", yref="paper",
        x=0.5, y=0.5, showarrow=False, font_size=16,
    )
    return fig
