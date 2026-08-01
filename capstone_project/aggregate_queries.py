"""
aggregate_queries.py
-----------------------
Runs analytics queries against sales.db and prints results.

Also includes a small benchmark that demonstrates the performance impact
of adding an index -- this is the "optimization" evidence for the
Feature Development Process section of the report.

Run:
    python aggregate_queries.py
"""

import sqlite3
import time

import pandas as pd

DB_PATH = "sales.db"


class Aggregator:
    def __init__(self, db_path: str = DB_PATH):
        self.conn = sqlite3.connect(db_path)

    def top_products_by_revenue(self, limit: int = 10) -> pd.DataFrame:
        query = """
            SELECT p.product_name, p.category, SUM(oi.line_total) AS total_revenue
            FROM order_items oi
            JOIN products p ON p.product_id = oi.product_id
            GROUP BY p.product_id
            ORDER BY total_revenue DESC
            LIMIT ?
        """
        return pd.read_sql_query(query, self.conn, params=(limit,))

    def revenue_by_month(self) -> pd.DataFrame:
        query = """
            SELECT strftime('%Y-%m', order_date) AS month, SUM(order_total) AS total_revenue
            FROM orders
            GROUP BY month
            ORDER BY month
        """
        return pd.read_sql_query(query, self.conn)

    def top_customers_by_spend(self, limit: int = 10) -> pd.DataFrame:
        query = """
            SELECT c.name, c.city, SUM(o.order_total) AS total_spent
            FROM orders o
            JOIN customers c ON c.customer_id = o.customer_id
            GROUP BY c.customer_id
            ORDER BY total_spent DESC
            LIMIT ?
        """
        return pd.read_sql_query(query, self.conn, params=(limit,))

    def revenue_by_category(self) -> pd.DataFrame:
        query = """
            SELECT p.category, SUM(oi.line_total) AS total_revenue
            FROM order_items oi
            JOIN products p ON p.product_id = oi.product_id
            GROUP BY p.category
            ORDER BY total_revenue DESC
        """
        return pd.read_sql_query(query, self.conn)

    def close(self):
        self.conn.close()


def benchmark_index_effect(db_path: str = DB_PATH, iterations: int = 50):
    """
    Demonstrates the optimization: query time on order_items.product_id
    WITHOUT an index vs WITH an index.

    This is the before/after evidence referenced in the report's
    'Feature Development Process' section.
    """
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    query = "SELECT * FROM order_items WHERE product_id = ?"
    sample_product_id = 5

    # --- WITHOUT index ---
    cur.execute("DROP INDEX IF EXISTS idx_items_product")
    conn.commit()

    start = time.perf_counter()
    for _ in range(iterations):
        cur.execute(query, (sample_product_id,))
        cur.fetchall()
    no_index_time = time.perf_counter() - start

    # --- WITH index ---
    cur.execute("CREATE INDEX idx_items_product ON order_items(product_id)")
    conn.commit()

    start = time.perf_counter()
    for _ in range(iterations):
        cur.execute(query, (sample_product_id,))
        cur.fetchall()
    with_index_time = time.perf_counter() - start

    conn.close()

    improvement = (no_index_time - with_index_time) / no_index_time * 100 if no_index_time > 0 else 0

    print(f"Query run {iterations} times (WHERE product_id = {sample_product_id}):")
    print(f"  Without index: {no_index_time:.4f} sec")
    print(f"  With index:    {with_index_time:.4f} sec")
    print(f"  Improvement:   {improvement:.1f}% faster")


def main():
    agg = Aggregator()

    print("=== Top 10 Products by Revenue ===")
    print(agg.top_products_by_revenue().to_string(index=False))

    print("\n=== Revenue by Month ===")
    print(agg.revenue_by_month().to_string(index=False))

    print("\n=== Top 10 Customers by Spend ===")
    print(agg.top_customers_by_spend().to_string(index=False))

    print("\n=== Revenue by Category ===")
    print(agg.revenue_by_category().to_string(index=False))

    agg.close()

    print("\n=== Index Optimization Benchmark ===")
    benchmark_index_effect()


if __name__ == "__main__":
    main()
