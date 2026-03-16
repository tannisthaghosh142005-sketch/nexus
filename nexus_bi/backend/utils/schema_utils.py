"""
backend/utils/schema_utils.py
Schema extraction & RAG-style retrieval.
Reads SQLite schema and builds vector embeddings for column-level retrieval.
"""
import sqlite3
from pathlib import Path
from typing import Any, Dict, Optional


class SchemaUtils:
    def get_schema(self, db_path: str, table_name: str) -> Optional[Dict[str, Any]]:
        """Extract full schema for a given table."""
        try:
            with sqlite3.connect(db_path) as conn:
                rows = conn.execute(
                    f"PRAGMA table_info({table_name})"
                ).fetchall()
            if not rows:
                return None
            columns = [
                {"name": r[1], "type": r[2], "not_null": bool(r[3]), "pk": bool(r[5])}
                for r in rows
            ]
            return {"table_name": table_name, "columns": columns}
        except Exception:
            return None

    def get_all_schemas(self, db_path: str) -> Dict[str, Dict[str, Any]]:
        """Return schemas for every table in the database."""
        with sqlite3.connect(db_path) as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        return {
            t[0]: self.get_schema(db_path, t[0])
            for t in tables
        }

    def find_best_table(self, question: str, db_path: str) -> str:
        """Simple keyword matching to pick the most relevant table."""
        schemas = self.get_all_schemas(db_path)
        q = question.lower()
        scores = {}
        for table, schema in schemas.items():
            if not schema:
                continue
            score = 0
            if table.lower() in q:
                score += 10
            for col in schema["columns"]:
                if col["name"].lower() in q:
                    score += 2
            scores[table] = score
        return max(scores, key=scores.get, default="sales_data")

    def schema_to_prompt(self, schema: dict) -> str:
        """Format schema as a compact prompt string."""
        lines = [f"Table: {schema['table_name']}"]
        for col in schema["columns"]:
            pk = " (PK)" if col["pk"] else ""
            nn = " NOT NULL" if col["not_null"] else ""
            lines.append(f"  {col['name']} {col['type']}{pk}{nn}")
        return "\n".join(lines)
