"""Step 1: load the Olist CSV files from data/ into a SQLite database."""
import sqlite3
import pandas as pd

FILES = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "categories": "product_category_name_translation.csv",
}

with sqlite3.connect("olist.db") as con:
    for table, filename in FILES.items():
        df = pd.read_csv(f"data/{filename}")
        df.to_sql(table, con, if_exists="replace", index=False)
        print(f"{table}: {len(df):,} rows")
