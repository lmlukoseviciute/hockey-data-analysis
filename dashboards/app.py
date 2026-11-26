"""Live PostgreSQL dashboard. No fabricated fallback data."""

import pandas as pd
import plotly.express as px
import streamlit as st
from scraper.load import connect

st.set_page_config(page_title="Ice Ledger | Hockey Analytics", page_icon="🏒", layout="wide")
st.markdown(
    "<p style='color:#5eead4;letter-spacing:3px'>ICE LEDGER / HISTORICAL HOCKEY</p>", unsafe_allow_html=True
)
st.title("Every season tells a story.")
st.caption("Explore team performance, scoring patterns and the reliability of the pipeline behind them.")


@st.cache_data(ttl=30)
def read_data():
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM marts.fct_team_seasons ORDER BY season_year, team_name")
            facts = pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description])
            cur.execute("SELECT * FROM ops.pipeline_runs ORDER BY started_at DESC LIMIT 30")
            runs = pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description])
    for col in ["win_pct", "previous_season_win_pct", "win_pct_change_pp"]:
        facts[col] = pd.to_numeric(facts[col])
    return facts, runs


try:
    data, runs = read_data()
except Exception:
    st.info("The analytical tables are not available yet. Run the pipeline, then refresh this page.")
    st.code("docker compose run --rm pipeline")
    if st.button("Try again"):
        st.cache_data.clear()
        st.rerun()
    st.stop()

if data.empty:
    st.warning("The current dataset is empty. Check the latest pipeline run.")
    st.stop()
with st.sidebar:
    st.header("Explore the archive")
    years = sorted(data.season_year.unique())
    selected_years = (
        st.select_slider("Season range", options=years, value=(years[0], years[-1]))
        if len(years) > 1
        else (years[0], years[0])
    )
    teams = st.multiselect("Teams", sorted(data.team_name.unique()), placeholder="All teams")
    if st.button("Refresh data"):
        st.cache_data.clear()
        st.rerun()
    st.caption("Source: Scrape This Site. Historical source labels, not verified franchise identities.")
view = data[data.season_year.between(*selected_years)]
if teams:
    view = view[view.team_name.isin(teams)]
if view.empty:
    st.info("No observations match these filters.")
    st.stop()
a, b, c, d = st.columns(4)
a.metric("Team-season observations", len(view))
b.metric("Teams", view.team_name.nunique())
c.metric("Seasons", view.season_year.nunique())
d.metric("Average season win %", f"{view.win_pct.mean():.1%}")
if not runs.empty and runs.iloc[0].pipeline_status != "succeeded":
    st.warning(
        "The latest pipeline did not finish successfully. Tables may be partially refreshed; inspect Pipeline health."
    )
overview, performance, health = st.tabs(["Season overview", "Team performance", "Pipeline health"])
with overview:
    season = st.selectbox("Compare one season", sorted(view.season_year.unique(), reverse=True))
    season_data = view[view.season_year == season].sort_values("win_pct")
    left, right = st.columns(2)
    left.plotly_chart(
        px.bar(
            season_data,
            x="win_pct",
            y="team_name",
            orientation="h",
            title=f"{season} · Ranked by win percentage",
            color_discrete_sequence=["#5eead4"],
            labels={"win_pct": "Win proportion", "team_name": "Team"},
        ),
        use_container_width=True,
    )
    right.plotly_chart(
        px.scatter(
            season_data,
            x="goals_for",
            y="goals_against",
            color="win_pct",
            hover_name="team_name",
            title="Scoring and conceding",
            color_continuous_scale="Teal",
        ),
        use_container_width=True,
    )
    st.caption("Win-percentage ranks are analytical comparisons, not official league standings.")
with performance:
    chosen = st.selectbox("Team history", sorted(view.team_name.unique()))
    history = view[view.team_name == chosen].sort_values("season_year")
    st.plotly_chart(
        px.line(
            history,
            x="season_year",
            y="win_pct",
            markers=True,
            title=chosen,
            color_discrete_sequence=["#5eead4"],
        ),
        use_container_width=True,
    )
    summary = (
        view.groupby("team_name")
        .agg(seasons=("season_year", "count"), average=("win_pct", "mean"), variability=("win_pct", "std"))
        .reset_index()
    )
    minimum = st.number_input("Minimum observed seasons for consistency comparison", 1, 100, 5)
    eligible = summary[summary.seasons >= minimum]
    if eligible.empty:
        st.info("No teams meet this minimum for the selected range.")
    else:
        st.plotly_chart(
            px.scatter(
                eligible,
                x="variability",
                y="average",
                size="seasons",
                hover_name="team_name",
                title="Consistency and strength",
            ),
            use_container_width=True,
        )
    st.caption(
        "Lower variability means more consistent results, not necessarily better results. Season averages are unweighted."
    )
with health:
    st.subheader("Pipeline execution history")
    st.caption(
        "Records loaded is the extraction snapshot size. A fresh scrape is not a new sporting observation."
    )
    st.dataframe(runs, hide_index=True, use_container_width=True)
    st.caption("Models update individually. A failed dbt build can leave mixed model versions.")
st.subheader("Explore the underlying observations")
st.dataframe(view, hide_index=True, use_container_width=True)
st.download_button("Download filtered CSV", view.to_csv(index=False), "hockey_filtered.csv", "text/csv")
st.caption(
    "Overtime blanks remain missing. Ties are not supplied; do not reconstruct games played from the available result counts."
)
