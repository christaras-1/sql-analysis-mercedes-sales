import duckdb
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
full = BASE_DIR / "dataset" / "mercedes_benz_sales_2020_2025.csv"
sample = BASE_DIR / "dataset" / "sample_mercedes_sales.csv"

source = sample   # change from sample to full in order to run on the whole 12M-row dataset which needs to be downloaded from Kaggle.

con = duckdb.connect(str(BASE_DIR / "mercedes.duckdb"))

# Build the 100k-row sample only if it doesn't exist yet and the full file is available.
# Anyone cloning the repo already has the sample, so this step is skipped for them.
if not sample.exists() and full.exists():
    duckdb.sql(f"""
        COPY (
            SELECT * FROM '{full.as_posix()}'
            USING SAMPLE 100000 ROWS (reservoir, 42)
        ) TO '{sample.as_posix()}' (HEADER)
    """)

con.sql(f"""
    CREATE OR REPLACE TABLE sales AS
    SELECT
        "Model"             AS model,
        "Year"              AS year,
        "Region"            AS region,
        "Color"             AS color,
        "Fuel Type"         AS fuel_type,
        "Base Price (USD)"  AS base_price_usd,
        "Horsepower"        AS horsepower,
        "Sales Volume"      AS sales_volume,
        "Turbo"             AS turbo
    FROM '{source.as_posix()}'
""")

# Summary tables before we move on to the main analysis
print(con.sql("SELECT COUNT(*) AS total_rows FROM sales"))
print(con.sql("DESCRIBE sales"))
print(con.sql("SUMMARIZE sales"))
