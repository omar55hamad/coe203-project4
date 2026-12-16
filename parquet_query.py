import pandas as pd

PARQUET_PATH = "netflix_clean.parquet"

def query_parquet_subset() -> pd.DataFrame:
    """Reads only required columns and rows from the cleaned Parquet file."""
    selected_columns = ["title", "type", "release_year", "primary_country", "primary_genre", "duration_minutes"]
    df = pd.read_parquet(PARQUET_PATH, columns=selected_columns)
    recent_movies = df[(df["type"] == "Movie") & (df["release_year"] >= 2018)]
    print(f"Loaded {len(recent_movies)} recent movies with {len(selected_columns)} columns from Parquet.")
    return recent_movies

if __name__ == "__main__":
    result = query_parquet_subset()
    print(result.head(10))
