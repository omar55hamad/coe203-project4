# Data Cleaning Report

## Dataset Overview
- **Source:** Netflix Movies and TV Shows Dataset (`netflix_titles.csv`).
- **Description:** Contains metadata on movies and TV shows available on Netflix, including titles, directors, cast, countries, release years, ratings, durations, genres, and descriptions.

## Step-by-Step Cleaning Issues & Fixes (15 Transformations)

1. **Exact Duplicate Rows:**
   - **Problem:** Identical records inflating total counts.
   - **Fix:** Applied `df.drop_duplicates()` to remove full-row duplicates.
2. **Duplicate Titles (Same Type & Release Year):**
   - **Problem:** Repeated entries for the same title released in the same year.
   - **Fix:** Applied `df.drop_duplicates(subset=["title", "type", "release_year"], keep="first")`.
3. **Leading and Trailing Whitespace:**
   - **Problem:** Extra spaces around strings causing grouping mismatches (e.g., `" India"` vs `"India"`).
   - **Fix:** Used vectorized `.str.strip()` across all object/string columns.
4. **Multiple Internal Spaces in Titles:**
   - **Problem:** Irregular spacing inside show titles.
   - **Fix:** Normalized whitespace using regex `.str.replace(r"\s+", " ", regex=True)`.
5. **Inconsistent Capitalization in `type`:**
   - **Problem:** Mixed casing such as `"Tv Show"` vs `"TV Show"`.
   - **Fix:** Standardized with `.str.title()` and `.replace({"Tv Show": "TV Show"})`.
6. **Missing `director` Values:**
   - **Problem:** Roughly 30% of rows lacked director names (`NaN`), breaking group-by queries.
   - **Fix:** Imputed missing values with `"Unknown Director"` rather than dropping valid titles.
7. **Missing `cast` Values:**
   - **Problem:** Null values in the `cast` column.
   - **Fix:** Imputed with `"Unknown Cast"` to preserve dataset completeness.
8. **Missing `country` & Multi-Country Lists:**
   - **Problem:** Missing country entries and comma-separated lists (e.g., `"United States, India, France"`).
   - **Fix:** Filled nulls with `"Unknown Country"` and extracted `primary_country` using `.str.split(",").str[0].str.strip()`.
9. **Unparsed String Dates in `date_added`:**
   - **Problem:** Dates stored as inconsistent strings with leading spaces (e.g., `" September 9, 2019"`).
   - **Fix:** Converted to datetime objects using `pd.to_datetime(..., errors="coerce")`.
10. **Extracting Temporal Features (`year_added`, `month_added`):**
    - **Problem:** Need year and month aggregations while keeping genuinely missing dates as null (not `0`).
    - **Fix:** Extracted `.dt.year` using nullable integer dtype `"Int64"` and `.dt.month_name().fillna("Unknown")`.
11. **Misplaced Duration Values Inside `rating`:**
    - **Problem:** Data shift anomaly where movie durations (e.g., `"74 min"`) were entered into the `rating` column.
    - **Fix:** Detected rows containing `"min"` in `rating`, moved them to `duration`, and set `rating` to `"Not Rated"`.
12. **Missing and Unstandardized Maturity Ratings:**
    - **Problem:** Null values and redundant labels (`"UR"` and `"NR"`).
    - **Fix:** Filled missing values and unified `"UR"`/`"NR"` into `"Not Rated"`.
13. **Mixed Units in `duration` (Minutes vs. Seasons):**
    - **Problem:** Single text column mixing `"90 min"` for movies and `"2 Seasons"` for TV shows, preventing numerical aggregation.
    - **Fix:** Extracted numeric digits via regex `.str.extract(r"(\d+)")` and split into two separate numeric columns: `duration_minutes` and `seasons_count` using `np.where()`.
14. **Multi-Genre Lists in `listed_in`:**
    - **Problem:** Multiple comma-separated genres per title.
    - **Fix:** Extracted `primary_genre` using `.str.split(",").str[0].str.strip()`.
15. **Messy Whitespace in `description` & Feature Engineering:**
    - **Problem:** Irregular spacing in text descriptions and lack of text length metrics.
    - **Fix:** Normalized spaces and computed `description_word_count` via `.str.split().str.len()`.
