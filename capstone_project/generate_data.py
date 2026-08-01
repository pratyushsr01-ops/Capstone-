"""
generate_data.py
-----------------
Generates synthetic e-commerce data entirely offline using the Faker library.
No internet connection or external dataset download required.

Produces 4 CSV files inside ./data/:
    customers.csv
    products.csv
    orders.csv
    order_items.csv

Run:
    python generate_data.py
"""
#imports
import csv
import os
import random
from datetime import datetime, timedelta

from faker import Faker

fake = Faker()
Faker.seed(42)
random.seed(42)

OUTPUT_DIR = "data"

NUM_CUSTOMERS = 200
NUM_PRODUCTS = 60
NUM_ORDERS = 1500
MAX_ITEMS_PER_ORDER = 4

CATEGORIES = [
    "Electronics", "Home & Kitchen", "Fashion", "Books",
    "Sports & Outdoors", "Beauty", "Toys", "Grocery"
]


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_customers():
    customers = []
    for customer_id in range(1, NUM_CUSTOMERS + 1):
        customers.append({
            "customer_id": customer_id,
            "name": fake.name(),
            "email": fake.unique.email(),
            "city": fake.city(),
            "signup_date": fake.date_between(start_date="-3y", end_date="-1y"),
        })
    return customers


def generate_products():
    products = []
    for product_id in range(1, NUM_PRODUCTS + 1):
        category = random.choice(CATEGORIES)
        products.append({
            "product_id": product_id,
            "product_name": f"{fake.word().capitalize()} {category[:-1] if category.endswith('s') else category}",
            "category": category,
            "unit_price": round(random.uniform(5, 500), 2),
        })
    return products


def generate_orders_and_items(customers, products):
    orders = []
    order_items = []
    order_item_id = 1

    start_date = datetime.now() - timedelta(days=365)

    for order_id in range(1, NUM_ORDERS + 1):
        customer = random.choice(customers)
        order_date = start_date + timedelta(days=random.randint(0, 365))

        num_items = random.randint(1, MAX_ITEMS_PER_ORDER)
        chosen_products = random.sample(products, num_items)

        order_total = 0.0
        for product in chosen_products:
            quantity = random.randint(1, 5)
            line_total = round(product["unit_price"] * quantity, 2)
            order_total += line_total

            order_items.append({
                "order_item_id": order_item_id,
                "order_id": order_id,
                "product_id": product["product_id"],
                "quantity": quantity,
                "line_total": line_total,
            })
            order_item_id += 1

        orders.append({
            "order_id": order_id,
            "customer_id": customer["customer_id"],
            "order_date": order_date.strftime("%Y-%m-%d"),
            "order_total": round(order_total, 2),
        })

    return orders, order_items


def write_csv(filename, rows, fieldnames):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"  wrote {len(rows):>5} rows -> {path}")


def main():
    print("Generating synthetic e-commerce dataset (offline, no downloads)...")
    ensure_output_dir()

    customers = generate_customers()
    products = generate_products()
    orders, order_items = generate_orders_and_items(customers, products)

    write_csv("customers.csv", customers, ["customer_id", "name", "email", "city", "signup_date"])
    write_csv("products.csv", products, ["product_id", "product_name", "category", "unit_price"])
    write_csv("orders.csv", orders, ["order_id", "customer_id", "order_date", "order_total"])
    write_csv("order_items.csv", order_items, ["order_item_id", "order_id", "product_id", "quantity", "line_total"])

    print("Done. Data is ready in ./data/")


if __name__ == "__main__":
    main()
