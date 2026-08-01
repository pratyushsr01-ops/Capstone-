# E-Commerce Sales Analytics — Local ETL + Dashboard

A fully self-contained, offline end-to-end data engineering project.
No external accounts, API keys, downloads, or live connections required —
everything runs on your laptop with a few commands.

## What it does

1. **Generate data** — creates synthetic customers, products, orders, and
   order items using the `Faker` library (no internet needed).
2. **ETL pipeline** — extracts the raw CSVs, cleans/validates them with
   pandas, and loads them into a local SQLite database (`sales.db`).
3. **Aggregation queries** — runs analytics: top products by revenue,
   monthly revenue trend, top customers, revenue by category.
4. **Optimization demo** — benchmarks a query with and without a database
   index to show a measurable performance improvement.
5. **Dashboard** — a local Streamlit app visualizing the results.

## Project structure

```
capstone_project/
├── generate_data.py      # Step 1: creates synthetic data as CSVs
├── etl_pipeline.py        # Step 2: Extract -> Transform -> Load into SQLite
├── aggregate_queries.py   # Step 3: analytics queries + index benchmark
├── dashboard.py            # Step 4: Streamlit dashboard
├── data/                   # generated CSVs (created after step 1)
├── sales.db                 # generated SQLite database (created after step 2)
└── README.md
```

## How to run

```bash
# 1. Install dependencies
pip install faker pandas streamlit

# 2. Generate synthetic data
python generate_data.py

# 3. Run the ETL pipeline (loads data into sales.db)
python etl_pipeline.py

# 4. Run the analytics queries + optimization benchmark (prints to console)
python aggregate_queries.py

# 5. Launch the dashboard
streamlit run dashboard.py
```

The dashboard opens automatically in your browser at `http://localhost:8501`.

## Database schema

- **customers** (customer_id PK, name, email, city, signup_date)
- **products** (product_id PK, product_name, category, unit_price)
- **orders** (order_id PK, customer_id FK → customers, order_date, order_total)
- **order_items** (order_item_id PK, order_id FK → orders, product_id FK → products, quantity, line_total)

Relationships:
- customers 1—m orders
- orders 1—m order_items
- products 1—m order_items

## Notes for the report

- This local version stands in for a production deployment. In the report's
  "Deployment Flow" section, describe how this would map to the cloud:
  EC2/Compute Engine to run the pipeline, RDS/Cloud SQL in place of SQLite,
  S3/Cloud Storage for raw file staging, and a scheduler (Airflow/Cloud
  Composer) in place of running the scripts manually in sequence.
- The "Feature Development Process" optimization example is the index
  benchmark in `aggregate_queries.py` (`benchmark_index_effect`), which
  prints an actual before/after timing comparison.
