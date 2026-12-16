import duckdb
from pathlib import Path
from helpers import show, export_to_excel

BASE_DIR = Path(__file__).parent.parent
con = duckdb.connect(str(BASE_DIR / "mercedes.duckdb"), read_only=True)

queries = {
    # Q1: Units and list-price revenue per year, with year-on-year growth
    "Q1 Yearly growth": """
        WITH yearly AS (
            SELECT year, COUNT(*) AS units, SUM(base_price_usd)::BIGINT AS revenue_usd
            FROM sales
            GROUP BY year
        )
        SELECT
            year, units, revenue_usd,
            ROUND(100.0 * (units - LAG(units) OVER (ORDER BY year))
                  / LAG(units) OVER (ORDER BY year), 1) AS units_yoy_pct,
            ROUND(100.0 * (revenue_usd - LAG(revenue_usd) OVER (ORDER BY year))
                  / LAG(revenue_usd) OVER (ORDER BY year), 1) AS revenue_yoy_pct
        FROM yearly
        ORDER BY year
    """,
    # Q2: Fuel type share of units sold each year (is there an electrification trend?)
    "Q2 Fuel mix": """
        SELECT year, fuel_type, COUNT(*) AS units,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY year), 1) AS share_pct
        FROM sales
        GROUP BY year, fuel_type
        ORDER BY year, fuel_type
    """,
    # Q3: Do prices and horsepower make sense by model? (the synthetic-data check)
    "Q3 Model check": """
        SELECT model, COUNT(*) AS units,
            ROUND(AVG(base_price_usd)) AS avg_price,
            ROUND(AVG(horsepower)) AS avg_hp
        FROM sales
        GROUP BY model
        ORDER BY avg_price
    """,
    # Q4: Top 3 models by units sold within each year (RANK in a CTE)
    "Q4 Top 3 models per year": """
        WITH model_year AS (
            SELECT year, model, COUNT(*) AS units
            FROM sales
            GROUP BY year, model
        ),
        ranked AS (
            SELECT *, RANK() OVER (PARTITION BY year ORDER BY units DESC) AS rnk
            FROM model_year
        )
        SELECT year, rnk, model, units
        FROM ranked
        WHERE rnk <= 3
        ORDER BY year, rnk
    """,
    # Q5: Price bands with CASE WHEN: how is the market split by price?
    "Q5 Price bands": """
        SELECT
            CASE
                WHEN base_price_usd < 50000  THEN '1. Under 50k'
                WHEN base_price_usd < 100000 THEN '2. 50k-100k'
                WHEN base_price_usd < 200000 THEN '3. 100k-200k'
                ELSE '4. 200k+'
            END AS price_band,
            COUNT(*) AS units,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
        FROM sales
        GROUP BY price_band
        ORDER BY price_band
    """,
    # Q6: Does turbo carry a premium in horsepower and price?
    "Q6 Turbo premium": """
        SELECT turbo, COUNT(*) AS units,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct,
            ROUND(AVG(horsepower)) AS avg_hp,
            ROUND(AVG(base_price_usd)) AS avg_price
        FROM sales
        GROUP BY turbo
    """,
    # Q7: Average price by fuel type, per year (does electric cost more?)
    "Q7 Price by fuel": """
        SELECT year,
            ROUND(AVG(base_price_usd) FILTER (WHERE fuel_type = 'Petrol'))   AS petrol,
            ROUND(AVG(base_price_usd) FILTER (WHERE fuel_type = 'Diesel'))   AS diesel,
            ROUND(AVG(base_price_usd) FILTER (WHERE fuel_type = 'Hybrid'))   AS hybrid,
            ROUND(AVG(base_price_usd) FILTER (WHERE fuel_type = 'Electric')) AS electric
        FROM sales
        GROUP BY year
        ORDER BY year
    """,
}

for name, sql in queries.items():
    print(name)
    show(con, sql)

rows = con.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
label = "full" if rows > 1_000_000 else "sample" # The sample has 100k rows and the full data 12M, so 1M cleanly separates them
out_path = BASE_DIR / "output" / f"{label}_mercedes_analysis.xlsx"
out_path.parent.mkdir(exist_ok=True)

export_to_excel(con, queries, out_path)
print(f"Saved {out_path.name}")
