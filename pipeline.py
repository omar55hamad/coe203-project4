import sqlite3
import pandas as pd
import numpy as np

# Raw messy dataset URL (Netflix Movies and TV Shows)
DATA_URL = (
    "https://raw.githubusercontent.com/"
    "prasertcbs/basic-dataset/master/netflix_titles.csv"
)

DB_PATH = "netflix.db"
PARQUET_PATH = "netflix_clean.parquet"

def fetch_raw_data(url: str) -> pd.DataFrame:
    """Downloads the raw messy dataset from a public URL."""
    print(f"Downloading raw dataset from {url}...")
    df = pd.read_csv(url)
    print(f"Raw dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns.")
    return df

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Applies 15 vectorized Pandas cleaning operations (no loops)."""
    cleaned = df.copy()

    # 1. Remove exact duplicate rows
    cleaned = cleaned.drop_duplicates()

    # 2. Remove duplicate titles with the same release year and type
    cleaned = cleaned.drop_duplicates(subset=["title", "type", "release_year"], keep="first")

    # 3. Strip leading/trailing whitespace across all string columns
    str_cols = cleaned.select_dtypes(include="object").columns
    cleaned[str_cols] = cleaned[str_cols].apply(lambda s: s.str.strip())

    # 4. Normalize multiple internal spaces in titles
    cleaned["title"] = cleaned["title"].str.replace(r"\s+", " ", regex=True)

    # 5. Standardize 'type' column capitalization and values
    cleaned["type"] = cleaned["type"].str.title().replace({"Tv Show": "TV Show"})

    # 6. Handle missing 'director' values with explicit placeholder
    cleaned["director"] = cleaned["director"].fillna("Unknown Director")

    # 7. Handle missing 'cast' values with explicit placeholder
    cleaned["cast"] = cleaned["cast"].fillna("Unknown Cast")

    # 8. Handle missing 'country' values and extract primary country
    cleaned["country"] = cleaned["country"].fillna("Unknown Country")
    cleaned["primary_country"] = cleaned["country"].str.split(",").str[0].str.strip()

    # 9. Parse messy 'date_added' strings into standard datetime objects
    cleaned["date_added"] = pd.to_datetime(cleaned["date_added"], errors="coerce")

    # 10. Extract 'year_added' and 'month_added' from parsed dates (keeping NaN where missing)
    cleaned["year_added"] = cleaned["date_added"].dt.year.astype("Int64")
    cleaned["month_added"] = cleaned["date_added"].dt.month_name().fillna("Unknown")

    # 11. Fix misplaced duration values inside the 'rating' column (e.g., '74 min')
    misplaced_mask = cleaned["rating"].str.contains("min", na=False)
    cleaned.loc[misplaced_mask, "duration"] = cleaned.loc[misplaced_mask, "rating"]
    cleaned.loc[misplaced_mask, "rating"] = "Not Rated"

    # 12. Standardize missing or invalid 'rating' values
    cleaned["rating"] = cleaned["rating"].fillna("Not Rated").replace({"UR": "Not Rated", "NR": "Not Rated"})

    # 13. Split mixed 'duration' into numeric 'duration_minutes' (for Movies) and 'seasons_count' (for TV Shows)
    is_movie = cleaned["type"] == "Movie"
    cleaned["duration_minutes"] = np.where(
        is_movie,
        pd.to_numeric(cleaned["duration"].str.extract(r"(\d+)")[0], errors="coerce"),
        np.nan,
    )
    cleaned["seasons_count"] = np.where(
        ~is_movie,
        pd.to_numeric(cleaned["duration"].str.extract(r"(\d+)")[0], errors="coerce"),
        np.nan,
    )

    # 14. Extract primary genre from comma-separated 'listed_in' column
    cleaned["listed_in"] = cleaned["listed_in"].fillna("Uncategorized")
    cleaned["primary_genre"] = cleaned["listed_in"].str.split(",").str[0].str.strip()

    # 15. Clean 'description' text and calculate description word count
    cleaned["description"] = cleaned["description"].fillna("No description available.").str.replace(r"\s+", " ", regex=True)
    cleaned["description_word_count"] = cleaned["description"].str.split().str.len()

    # Format date_added as ISO string for clean SQLite storage
    cleaned["date_added"] = cleaned["date_added"].dt.strftime("%Y-%m-%d").fillna("Unknown")

    print(f"Cleaning complete: {cleaned.shape[0]} rows, {cleaned.shape[1]} columns.")
    return cleaned

def save_to_sqlite(df: pd.DataFrame, db_path: str) -> None:
    """Stores cleaned DataFrame into an SQLite database."""
    with sqlite3.connect(db_path) as conn:
        df.to_sql("netflix_titles", conn, if_exists="replace", index=False)
    print(f"Saved cleaned data to SQLite database: {db_path}")

def save_to_parquet(df: pd.DataFrame, parquet_path: str) -> None:
    """Exports cleaned DataFrame to Apache Parquet format (Bonus requirement)."""
    df.to_parquet(parquet_path, engine="pyarrow", index=False)
    print(f"Saved cleaned data to Parquet file: {parquet_path}")

def run_pipeline() -> None:
    raw_df = fetch_raw_data(DATA_URL)
    clean_df = clean_data(raw_df)
    save_to_sqlite(clean_df, DB_PATH)
    save_to_parquet(clean_df, PARQUET_PATH)

if __name__ == "__main__":
    run_pipeline()
