import streamlit as st
import pandas as pd
from src.api import LANGUAGES, US_STATES
from src.models import newspapers_df, active_by_year, state_counts, pages_df
from src.plots import plot_state_choropleth, plot_timeline, plot_hits_bar

st.set_page_config(page_title="Ethnic Press Atlas", page_icon="📰", layout="wide")
st.title("Ethnic Press Atlas")
st.caption("Immigrant newspapers in America, 1770–1963 — Chronicling America / Library of Congress")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Filters")
    language_name = st.selectbox("Language", list(LANGUAGES.keys()), index=0)
    language_code = LANGUAGES[language_name]

    state_options = ["All States"] + US_STATES
    state_sel = st.selectbox("State", state_options)
    state = "" if state_sel == "All States" else state_sel

    year_range = st.slider("Year Range", 1770, 1963, (1870, 1930))

    with st.expander("Help"):
        st.write(
            "Select a language and state to explore where immigrant communities "
            "published newspapers. The Timeline tab shows how many papers were "
            "active each year — watch for collapses during WWI (German press, "
            "1917–18) and WWII (1941–45). Snippet Explorer searches article text."
        )


# ── Cached loaders ────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Scanning archive for newspapers... (first run takes ~30s)")
def load_newspapers(state: str, language: str) -> pd.DataFrame:
    return newspapers_df(state=state, language=language)


@st.cache_data(show_spinner="Searching articles...")
def load_pages(
    terms: str, state: str, language: str, y0: int, y1: int
) -> pd.DataFrame:
    return pages_df(terms=terms, language=language, state=state,
                    year_start=y0, year_end=y1)


@st.cache_data(show_spinner="Loading Texas German newspapers...")
def load_texas_german() -> pd.DataFrame:
    return newspapers_df(state="Texas", language="german")


# ── Main tabs ─────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["Map", "Timeline", "Snippets", "Texas German"])

df = load_newspapers(state, language_code)

with tab1:
    st.subheader(f"{language_name} newspapers by state")
    counts = state_counts(df)
    st.plotly_chart(
        plot_state_choropleth(counts, f"{language_name}-language newspapers — all years"),
        width='stretch',
    )
    if not counts.empty:
        st.dataframe(counts, width='stretch', hide_index=True)

with tab2:
    st.subheader(f"Active {language_name} newspapers per year")
    if not df.empty:
        timeline = active_by_year(df, year_range[0], year_range[1])
        st.plotly_chart(
            plot_timeline(
                timeline,
                f"Active {language_name} newspapers {year_range[0]}–{year_range[1]}",
            ),
            width='stretch',
        )
        if not timeline.empty:
            peak = timeline.loc[timeline["active_papers"].idxmax()]
            st.metric("Peak year", int(peak["year"]), f"{int(peak['active_papers'])} papers")
    else:
        st.info("No newspapers found for this filter.")

with tab3:
    st.subheader("Snippet Explorer")
    search_terms = st.text_input("Search terms", placeholder="e.g. immigration railroad Auswanderer")
    if search_terms:
        pages = load_pages(search_terms, state, language_code, year_range[0], year_range[1])
        if not pages.empty:
            st.plotly_chart(
                plot_hits_bar(pages, f"'{search_terms}' hits by year"),
                width='stretch',
            )
            st.write(f"**{len(pages)} articles found** (showing first 20)")
            for _, row in pages.head(20).iterrows():
                label = f"{row['title'][:60]} — {row['date']} ({row['city']}, {row['state']})"
                if row["url"]:
                    st.markdown(f"- [{label}]({row['url']})")
                else:
                    st.markdown(f"- {label}")
        else:
            st.info("No articles found.")

with tab4:
    st.subheader("Texas German Press")
    st.write(
        "German immigrants settled Central Texas heavily from the 1840s onward — "
        "New Braunfels (1845), Fredericksburg (1846), and communities along the "
        "Guadalupe and Brazos rivers. McLennan County (Waco area) saw German "
        "settlers by the 1850s. This tab shows their press footprint in the archive."
    )

    tx_df = load_texas_german()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Texas German newspapers", len(tx_df))
    if not tx_df.empty:
        with col2:
            st.metric("Earliest", int(tx_df["start_year"].min()))
        with col3:
            last = tx_df["end_year"].dropna()
            st.metric("Latest active", int(last.max()) if not last.empty else "ongoing")

        st.dataframe(
            tx_df[["title", "city", "start_year", "end_year", "url"]].sort_values("start_year"),
            width='stretch',
            hide_index=True,
        )

        timeline_tx = active_by_year(tx_df, 1840, 1963)
        st.plotly_chart(
            plot_timeline(
                timeline_tx,
                "Active German-language newspapers in Texas, 1840–1963",
            ),
            width='stretch',
        )
    else:
        st.info("No Texas German newspapers found in archive.")
