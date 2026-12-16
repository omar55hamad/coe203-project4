# Netflix Movies & TV Shows Data Pipeline & Dashboard (Project 4)

An end-to-end Python data engineering and visualization project that ingests a messy real-world Netflix dataset, applies 15 vectorized Pandas cleaning operations, stores the cleaned records in SQLite and Apache Parquet, and visualizes insights through an interactive web dashboard.

## Repository Structure

- `pipeline.py`: Downloads the raw dataset, executes 15 vectorized Pandas cleaning steps (zero `for` loops), saves the output to `netflix.db` (SQLite), and exports `netflix_clean.parquet`.
- `dashboard.py`: Streamlit web application displaying the full pipeline overview, cleaning documentation, database inspector, and 4 interactive Plotly charts.
- `parquet_query.py`: Standalone script demonstrating selective column and row loading from `netflix_clean.parquet`.
- `CLEANING_REPORT.md`: Detailed step-by-step documentation of all 15 data issues and their fixes.
- `requirements.txt`: Python package dependencies.
- `contributions/`: Individual team member contribution reports.

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the data cleaning and storage pipeline:
   ```bash
   python pipeline.py
   ```

3. Query the Parquet file (optional standalone verification):
   ```bash
   python parquet_query.py
   ```

4. Launch the interactive web dashboard:
   ```bash
   streamlit run dashboard.py
   ```
