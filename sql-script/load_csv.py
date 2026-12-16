import duckdb
from pathlib import Path

BASE_DIR = Path(__file__).parent
full = BASE_DIR / "data" / "mercedes_benz_sales_2020_2025.csv"
sample = BASE_DIR / "data" / "sample_mercedes_sales.csv"

source = sample   # change to `full` to run on the whole 12M-row dataset
con = duckdb.connect(str(BASE_DIR / "mercedes.duckdb"))

# This script will create a sample dataset from the original 12m record dataset containing just 100k rows for testing
duckdb.sql(f"""
    COPY (
        SELECT * FROM '{full.as_posix()}'
        USING SAMPLE 100000 ROWS (reservoir, 42)
    ) TO '{source.as_posix()}' (HEADER)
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
    FROM '{sample.as_posix()}'
""")

# The below will create 3 summary tables before we move on to our main analysis
print(con.sql("SELECT COUNT(*) AS total_rows FROM sales"))
print(con.sql("DESCRIBE sales"))
print(con.sql("SUMMARIZE sales"))
