"""
backend/utils/query_executor.py
Safe SQL executor with injection / dangerous-command validation.
"""
import sqlite3, re
import pandas as pd # type: ignore

FORBIDDEN = re.compile(
    r"\b(DROP|DELETE|ALTER|UPDATE|INSERT|CREATE|TRUNCATE|REPLACE|ATTACH|DETACH)\b",
    re.IGNORECASE
)

MAX_ROWS = 5_000


class QueryExecutor:
    def validate(self, sql: str):
        """Raise ValueError on unsafe SQL commands."""
        match = FORBIDDEN.search(sql)
        if match:
            raise ValueError(
                f"Unsafe SQL command detected: '{match.group()}'. "
                "Only SELECT queries are permitted."
            )
        # Must be a SELECT
        stripped = sql.strip().lstrip(";").upper()
        if not stripped.startswith("SELECT") and not stripped.startswith("WITH"):
            raise ValueError("Only SELECT (or WITH … SELECT) queries are allowed.")

    def run(self, sql: str, db_path: str) -> pd.DataFrame:
        """Execute SQL and return a DataFrame (capped at MAX_ROWS)."""
        self.validate(sql)
        with sqlite3.connect(db_path) as conn:
            df = pd.read_sql_query(sql, conn)
        if len(df) > MAX_ROWS:
            df = df.head(MAX_ROWS)
        # Round all floats to 2 dp for clean display
        for col in df.select_dtypes(include="float").columns:
            df[col] = df[col].round(2)
        return df
