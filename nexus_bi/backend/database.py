"""
backend/database.py

SQLite database manager for the BI system.
Handles:
- database initialization
- schema creation
- sample data seeding
- dataframe storage
- schema inspection
"""

import sqlite3
import os
import pandas as pd # type: ignore
from pathlib import Path
from datetime import datetime, timedelta
import random


DB_PATH = Path(__file__).parent.parent / "data" / "nexus.db"


class DatabaseManager:

    def __init__(self, db_path: str | None = None):

        self.db_path = str(db_path or DB_PATH)

        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        self._init_db()

    # --------------------------------------------------
    # DATABASE INITIALIZATION
    # --------------------------------------------------
    def _init_db(self):

        with sqlite3.connect(self.db_path) as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS sales_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    region TEXT NOT NULL,
                    product TEXT NOT NULL,
                    category TEXT NOT NULL,
                    revenue REAL NOT NULL,
                    units INTEGER NOT NULL,
                    cost REAL NOT NULL,
                    profit REAL GENERATED ALWAYS AS (revenue - cost) VIRTUAL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    price REAL NOT NULL,
                    cost REAL NOT NULL,
                    margin REAL NOT NULL,
                    stock INTEGER NOT NULL
                )
            """)

            # Indexes for fast BI queries
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_sales_date ON sales_data(date)"
            )

            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_sales_region ON sales_data(region)"
            )

            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_sales_product ON sales_data(product)"
            )

            # Seed data if empty
            count = conn.execute(
                "SELECT COUNT(*) FROM sales_data"
            ).fetchone()[0]

            if count == 0:
                self._seed(conn)

    # --------------------------------------------------
    # SAMPLE DATA GENERATION
    # --------------------------------------------------
    def _seed(self, conn):

        random.seed(42)

        regions = ["North", "South", "East", "West", "Central"]

        products = [
            "Laptop Pro",
            "SmartPhone X",
            "Tablet Ultra",
            "Wireless Buds",
            "Running Shoes",
            "Sports Jacket",
            "Yoga Mat",
            "Coffee Maker",
            "Air Purifier",
            "Desk Lamp",
            "Face Serum",
            "Protein Powder",
        ]

        category_map = {
            "Laptop Pro": "Electronics",
            "SmartPhone X": "Electronics",
            "Tablet Ultra": "Electronics",
            "Wireless Buds": "Electronics",
            "Running Shoes": "Sports",
            "Sports Jacket": "Apparel",
            "Yoga Mat": "Sports",
            "Coffee Maker": "Home",
            "Air Purifier": "Home",
            "Desk Lamp": "Home",
            "Face Serum": "Beauty",
            "Protein Powder": "Sports",
        }

        price_map = {
            "Laptop Pro": 1200,
            "SmartPhone X": 800,
            "Tablet Ultra": 600,
            "Wireless Buds": 150,
            "Running Shoes": 120,
            "Sports Jacket": 90,
            "Yoga Mat": 45,
            "Coffee Maker": 80,
            "Air Purifier": 200,
            "Desk Lamp": 35,
            "Face Serum": 55,
            "Protein Powder": 40,
        }

        start_date = datetime(2023, 1, 1)

        rows = []

        for _ in range(500):

            date = start_date + timedelta(days=random.randint(0, 730))

            product = random.choice(products)

            price = price_map[product]

            quantity = random.randint(1, 50)

            revenue = float(price * quantity)

            cost = float(round(revenue * random.uniform(0.4, 0.65), 2)) # type: ignore

            rows.append(
                (
                    date.strftime("%Y-%m-%d"),
                    random.choice(regions),
                    product,
                    category_map[product],
                    revenue,
                    quantity,
                    cost,
                )
            )

        conn.executemany(
            """
            INSERT INTO sales_data
            (date, region, product, category, revenue, units, cost)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )

        product_rows = [
            ("Laptop Pro", "Electronics", 1299, 650, 50.0, 120),
            ("SmartPhone X", "Electronics", 799, 350, 56.2, 245),
            ("Tablet Ultra", "Electronics", 599, 280, 53.3, 88),
            ("Wireless Buds", "Electronics", 149, 55, 63.1, 400),
            ("Running Shoes", "Sports", 119, 45, 62.2, 310),
        ]

        conn.executemany(
            """
            INSERT INTO products
            (name, category, price, cost, margin, stock)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            product_rows,
        )

        conn.commit()

    # --------------------------------------------------
    # EXECUTE SQL QUERY
    # --------------------------------------------------
    def query(self, sql: str) -> pd.DataFrame:

        with sqlite3.connect(self.db_path) as conn:

            df = pd.read_sql_query(sql, conn)

        return df

    # --------------------------------------------------
    # STORE DATAFRAME
    # --------------------------------------------------
    def store_dataframe(self, df: pd.DataFrame, table_name: str):

        with sqlite3.connect(self.db_path) as conn:

            df.to_sql(
                table_name,
                conn,
                if_exists="append",
                index=False
            )

    # --------------------------------------------------
    # LIST TABLES
    # --------------------------------------------------
    def list_tables(self) -> list[str]:

        with sqlite3.connect(self.db_path) as conn:

            rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()

        return [r[0] for r in rows]

    # --------------------------------------------------
    # SCHEMA INSPECTION
    # --------------------------------------------------
    def get_schema(self) -> dict:

        schema = {}

        with sqlite3.connect(self.db_path) as conn:

            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()

            for table in tables:

                table_name = table[0]

                cols = conn.execute(
                    f"PRAGMA table_info({table_name})"
                ).fetchall()

                schema[table_name] = [
                    {
                        "name": col[1],
                        "type": col[2]
                    }
                    for col in cols
                ]

        return schema
