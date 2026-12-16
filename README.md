# SQL Analysis: Mercedes-Benz Sales (2020-2025)

SQL analysis of 12 million synthetic Mercedes-Benz sales records using DuckDB and Python, with the results exported to Excel.

The aim of this project is to demonstrate SQL technique (aggregation, CTEs, window functions, conditional logic) on a dataset too large for Excel to open.

## The data

- **Source:** [Mercedes-Benz sales 2020-2025 on Kaggle](https://www.kaggle.com/datasets/dhrubangtalukdar/mercedes-global-car-sales-2020-2025)
- **Size:** about 12.1 million rows (543 MB). Each row is one car sold.
- **Columns:** model, year, region, colour, fuel type, base price (USD), horsepower, sales volume, turbo.
- **Important:** the dataset is synthetic. Fuel mix and price tiers are set by the generator, so the findings below show what the queries do, not real market behaviour.
- 'base_price_usd' is a list price, so "revenue" here means list-price revenue.

The full file is too large for GitHub, so the repo includes a 100,000-row random sample in 'dataset/'.

## Questions answered

| # | Question | SQL techniques |
|---|---|---|
| Q1 | Units and revenue per year, with year-on-year growth | CTE, `LAG()` |
| Q2 | Fuel type share of units each year | `SUM() OVER (PARTITION BY)` |
| Q3 | Do prices and horsepower make sense by model? | `GROUP BY`, `AVG` |
| Q4 | Top 3 models by units in each year | CTE, `RANK()` |
| Q5 | How is the market split by price band? | `CASE WHEN`, window total |
| Q6 | Does turbo carry a price or horsepower premium? | `GROUP BY` on a boolean |
| Q7 | Average price by fuel type, per year | `FILTER` (conditional aggregation) |

## Findings (full 12M-row data)

- **Q1:** units peaked in 2023 (2.30M) and 2025 is about 17% below that. List-price revenue grew from $169.6bn in 2020 to $242.9bn in 2023. Revenue growth outpaces unit growth in up years, in line with the built-in annual price inflation.
- **Q2:** electric goes from no sales in 2020 to 30% of units in 2025, while diesel falls from 30% to 10%. The shares are suspiciously round (30/2/68, 28/2/8/62, and so on), which shows the generator fixes the mix per year.
- **Q3:** average price falls into three tiers (about $68k, $114k and $256k) and every model in a tier has almost the same average price. An A-Class costs the same as a CLS, so price is driven by tier, not by model. Horsepower does vary sensibly by model.
- **Q4:** GLC is the best-selling model in every year, with A-Class, C-Class and GLE filling the other top-3 places.
- **Q5:** 56% of units sit in the $50k-$100k band and 8.6% are above $200k.
- **Q6:** 85% of cars are turbo. Turbo adds only about 6 hp and about $5.7k to the average price.
- **Q7:** average price is virtually identical across fuel types in every year, so there is no electric price premium. The only upward drift is the built-in inflation.

## Repository structure

```
sql-analysis-mercedes-sales/
├── dataset/
│   └── sample_mercedes_sales.csv      100k-row random sample
├── output/
│   ├── full_mercedes_analysis.xlsx    results from all 12M rows
│   └── sample_mercedes_analysis.xlsx  results from the sample
├── sql-script/
│   ├── load_csv.py                    loads the CSV into DuckDB
│   ├── analysis.py                    the SQL queries, printed and exported to Excel
│   └── helpers.py                     console formatting and Excel export
└── README.md
```

## How to run

1. Install the libraries:

   ```
   pip install duckdb pandas openpyxl
   ```

2. Run the loader, then helpers and analysis:

   ```
   python sql-script/load_csv.py
   python sql-script/helpers.py
   python sql-script/analysis.py
   ```

3. Open the workbook in 'output/' (one sheet per question).

By default this runs on the sample, so results will be roughly 1/120th of the full-data totals and the percentages will differ slightly. Close any open copy of the workbook before re-running, or Windows will block the overwrite.

### Running on the full dataset

1. Download the full CSV from Kaggle (link above) and save it as 'dataset/mercedes_benz_sales_2020_2025.csv'.
2. In 'sql-script/load_csv.py', change 'source = sample' to 'source = full'.
3. Run the three scripts as above. The output is saved as 'full_mercedes_analysis.xlsx'.

## Tools

Python, DuckDB (SQL engine that queries CSVs directly, with no server to install), pandas and openpyxl (Excel export).
