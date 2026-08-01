"""
etl_pipeline.py
-----------------
A simple, self-contained ETL pipeline.

    Extract  -> reads the CSV files produced by generate_data.py
    Transform -> cleans/validates data using pandas
    Load     -> writes clean tables into a local SQLite database (sales.db)

No network connection, external DB server, or scheduler is required.
This script models what an Airflow DAG (extract_task >> transform_task >> load_task)
would orchestrate in a production setting; here the same steps run sequentially
as plain Python functions/classes so the whole project runs with one command.

Run:
    python etl_pipeline.py
"""

import os
import sqlite3

import pandas as pd

DATA_DIR = "data"
DB_PATH = "sales.db"


class Extractor:
    """Reads raw CSV files into pandas DataFrames."""

    def __init__(self, data_dir: str = DATA_DIR):
        self.data_dir = data_dir

    def extract(self) -> dict:
        print("[Extract] Reading CSV files...")
        customers = pd.read_csv(os.path.join(self.data_dir, "customers.csv"))
        products = pd.read_csv(os.path.join(self.data_dir, "products.csv"))
        orders = pd.read_csv(os.path.join(self.data_dir, "orders.csv"))
        order_items = pd.read_csv(os.path.join(self.data_dir, "order_items.csv"))
        print(f"  customers: {len(customers)} rows")
        print(f"  products:  {len(products)} rows")
        print(f"  orders:    {len(orders)} rows")
        print(f"  order_items: {len(order_items)} rows")
        return {
            "customers": customers,
            "products": products,
            "orders": orders,
            "order_items": order_items,
        }


class Transformer:
    """Cleans and validates the raw data before loading."""

    def transform(self, raw: dict) -> dict:
        print("[Transform] Cleaning and validating data...")

        customers = raw["customers"].drop_duplicates(subset="customer_id").copy()
        customers["email"] = customers["email"].str.lower().str.strip()
        customers["signup_date"] = pd.to_datetime(customers["signup_date"])

        products = raw["products"].drop_duplicates(subset="product_id").copy()
        products = products[products["unit_price"] > 0]

        orders = raw["orders"].drop_duplicates(subset="order_id").copy()
        orders["order_date"] = pd.to_datetime(orders["order_date"])
        orders = orders.dropna(subset=["customer_id", "order_date"])

        order_items = raw["order_items"].drop_duplicates(subset="order_item_id").copy()
        order_items = order_items[order_items["quantity"] > 0]

        # Referential integrity: drop order_items pointing to non-existent orders/products
        order_items = order_items[order_items["order_id"].isin(orders["order_id"])]
        order_items = order_items[order_items["product_id"].isin(products["product_id"])]

        print(f"  clean customers: {len(customers)}")
        print(f"  clean products:  {len(products)}")
        print(f"  clean orders:    {len(orders)}")
        print(f"  clean order_items: {len(order_items)}")

        return {
            "customers": customers,
            "products": products,
            "orders": orders,
            "order_items": order_items,
        }


class Loader:
    """Loads clean DataFrames into a local SQLite database."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path

    def load(self, clean: dict):
        print(f"[Load] Writing tables into {self.db_path} ...")
        conn = sqlite3.connect(self.db_path)
        try:
            clean["customers"].to_sql("customers", conn, if_exists="replace", index=False)
            clean["products"].to_sql("products", conn, if_exists="replace", index=False)
            clean["orders"].to_sql("orders", conn, if_exists="replace", index=False)
            clean["order_items"].to_sql("order_items", conn, if_exists="replace", index=False)

            cur = conn.cursor()
            cur.execute("CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_items_order ON order_items(order_id)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_items_product ON order_items(product_id)")
            conn.commit()
            print("  tables + indexes created successfully.")
        finally:
            conn.close()


def run_pipeline():
    extractor = Extractor()
    transformer = Transformer()
    loader = Loader()

    raw = extractor.extract()
    clean = transformer.transform(raw)
    loader.load(clean)

    print("\nETL pipeline finished. sales.db is ready for querying.")


if __name__ == "__main__":
    run_pipeline()
