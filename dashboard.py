import os
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
from pipeline import DB_PATH, PARQUET_PATH, run_pipeline

st.set_page_config(page_title="Netflix Data Pipeline & Dashboard", layout="wide")

st.title("Netflix Movies & TV Shows: End-to-End Data Pipeline")
st.markdown("Interactive web dashboard showcasing the full pipeline: **Messy Data → Vectorized Cleaning → SQLite & Parquet → Visual Analytics**.")

if not os.path.exists(DB_PATH) or not os.path.exists(PARQUET_PATH):
    with st.spinner("Running ETL cleaning pipeline on raw dataset..."):
        run_pipeline()

@st.cache_data
def load_from_sqlite(db_path: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query("SELECT * FROM netflix_titles", conn)

@st.cache_data
def load_subset_from_parquet(parquet_path: str) -> pd.DataFrame:
    cols = ["title", "type", "release_year", "primary_country", "primary_genre", "duration_minutes", "seasons_count"]
    df_pq = pd.read_parquet(parquet_path, columns=cols)
    return df_pq[df_pq["release_year"] >= 2015]

df = load_from_sqlite(DB_PATH)
parquet_recent_df = load_subset_from_parquet(PARQUET_PATH)

tab_dashboard, tab_pipeline, tab_database = st.tabs([
    "Interactive Dashboard",
    "Pipeline & Cleaning Steps",
    "Database & Parquet Explorer"
])

with tab_dashboard:
    st.sidebar.header("Filter Options")
    content_type = st.sidebar.multiselect(
        "Content Type",
        options=df["type"].unique().tolist(),
        default=df["type"].unique().tolist()
    )
    year_range = st.sidebar.slider(
        "Release Year Range",
        int(df["release_year"].min()),
        int(df["release_year"].max()),
        (2000, int(df["release_year"].max()))
    )

    filtered_df = df[
        (df["type"].isin(content_type)) &
        (df["release_year"].between(year_range[0], year_range[1]))
    ]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Titles", f"{len(filtered_df):,}")
    col2.metric("Movies", f"{(filtered_df['type'] == 'Movie').sum():,}")
    col3.metric("TV Shows", f"{(filtered_df['type'] == 'TV Show').sum():,}")
    avg_dur = filtered_df["duration_minutes"].mean()
    col4.metric("Avg Movie Duration", f"{avg_dur:.1f} min" if pd.notna(avg_dur) else "N/A")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("1. Content Growth Over Time (Stacked Area)")
        yearly = filtered_df[filtered_df["year_added"].notna()].groupby(["year_added", "type"]).size().reset_index(name="count")
        fig_growth = px.area(yearly, x="year_added", y="count", color="type", markers=True)
        st.plotly_chart(fig_growth, use_container_width=True)

    with c2:
        st.subheader("2. Top 10 Producing Countries (Horizontal Bar)")
        top_countries = (
            filtered_df[filtered_df["primary_country"] != "Unknown Country"]["primary_country"]
            .value_counts()
            .head(10)
            .reset_index()
        )
        top_countries.columns = ["Country", "Titles"]
        fig_countries = px.bar(top_countries, x="Titles", y="Country", orientation="h", color="Titles")
        fig_countries.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_countries, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("3. Movie Duration Distribution by Genre (Box Plot)")
        movies_only = filtered_df[filtered_df["type"] == "Movie"].dropna(subset=["duration_minutes"])
        top_genres = movies_only["primary_genre"].value_counts().head(8).index
        fig_box = px.box(
            movies_only[movies_only["primary_genre"].isin(top_genres)],
            x="primary_genre",
            y="duration_minutes",
            color="primary_genre"
        )
        fig_box.update_layout(showlegend=False)
        st.plotly_chart(fig_box, use_container_width=True)

    with c4:
        st.subheader("4. Release Year vs. Movie Duration Density (Hexbin/Density Heatmap)")
        fig_density = px.density_heatmap(
            movies_only,
            x="release_year",
            y="duration_minutes",
            nbinsx=25,
            nbinsy=25,
            color_continuous_scale="Viridis"
        )
        st.plotly_chart(fig_density, use_container_width=True)

with tab_pipeline:
    st.header("End-to-End Pipeline Architecture")
    st.info("Raw Messy CSV → 15 Vectorized Pandas Fixes → SQLite (`netflix.db`) & Parquet (`netflix_clean.parquet`) → Streamlit Dashboard")
    if os.path.exists("CLEANING_REPORT.md"):
        with open("CLEANING_REPORT.md", "r", encoding="utf-8") as f:
            st.markdown(f.read())

with tab_database:
    st.header("SQLite & Parquet Storage Inspection")
    st.subheader("Sample Records from SQLite (`netflix.db`)")
    st.dataframe(df.head(20), use_container_width=True)

    st.subheader("Filtered Column Subset Loaded from Parquet (`release_year >= 2015`)")
    st.write(f"Loaded {len(parquet_recent_df):,} rows and {parquet_recent_df.shape[1]} selected columns directly from `{PARQUET_PATH}`.")
    st.dataframe(parquet_recent_df.head(20), use_container_width=True)
