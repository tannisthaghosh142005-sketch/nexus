"""
backend/agents/text_to_sql_agent.py
High-accuracy Text-to-SQL with schema-aware prompt engineering.
"""
import os, re, sqlite3
from typing import Any, Dict, List, Optional, Tuple, Union
import pandas as pd # type: ignore
from pathlib import Path
from dotenv import load_dotenv # type: ignore
import google.generativeai as genai # type: ignore

load_dotenv()

FORBIDDEN = re.compile(
    r"\b(DROP|DELETE|ALTER|UPDATE|INSERT|CREATE|TRUNCATE)\b", re.IGNORECASE
)


class TextToSQLAgent:
    def __init__(self):
        self.key = os.getenv("GOOGLE_API_KEY", "")
        if self.key:
            genai.configure(api_key=self.key)
            self.model = genai.GenerativeModel("gemini-1.5-flash")
        else:
            self.model = None

    def get_rich_schema(self, db_path: str, table_name: str) -> Dict[str, Any]:
        """
        Extract full schema WITH sample values and data types.
        """
        with sqlite3.connect(db_path) as conn:
            # Column info
            cols = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
            if not cols:
                return {}

            schema_dict: Dict[str, Any] = {"table_name": table_name, "columns": []}
            for col in cols:
                col_name = col[1]
                col_type = col[2]

                # Get sample distinct values (top 8) for non-numeric columns
                samples: List[str] = []
                try:
                    rows = conn.execute(
                        f"SELECT DISTINCT [{col_name}] FROM [{table_name}] "
                        f"WHERE [{col_name}] IS NOT NULL LIMIT 8"
                    ).fetchall()
                    samples = [str(r[0]) for r in rows if r[0] is not None]
                except:
                    pass

                # Get min/max for numeric columns
                stats: Dict[str, Any] = {}
                try:
                    row = conn.execute(
                        f"SELECT MIN([{col_name}]), MAX([{col_name}]), "
                        f"COUNT(DISTINCT [{col_name}]) FROM [{table_name}]"
                    ).fetchone()
                    if row:
                        stats = {"min": row[0], "max": row[1], "distinct": row[2]}
                except:
                    pass

                schema_dict["columns"].append({ # type: ignore
                    "name": col_name,
                    "type": col_type,
                    "samples": samples,
                    "stats": stats,
                })

            # Row count
            schema_dict["row_count"] = conn.execute(
                f"SELECT COUNT(*) FROM [{table_name}]"
            ).fetchone()[0]

        return schema_dict

    def schema_to_prompt_str(self, schemas: Union[Dict[str, Any], Any]) -> str:
        """Convert rich schema to a detailed prompt string."""
        lines: List[str] = []
        # Support both single schema dict and dict of schemas
        items: Dict[str, Any]
        if isinstance(schemas, dict) and ("table_name" in schemas or "table" in schemas):
            tname = schemas.get("table_name") or schemas.get("table", "unknown")
            items = {str(tname): schemas}
        else:
            items = schemas # type: ignore

        for tname_key in items: # type: ignore
            schema = items.get(tname_key)
            if not isinstance(schema, dict):
                continue
            lines.append(f"\nTable: {tname_key} ({schema.get('row_count', '?')} rows)")
            for col in schema.get("columns", []):
                name    = col.get("name", "unknown")
                typ     = col.get("type", "unknown")
                samples = col.get("samples", [])
                stats   = col.get("stats", {})

                line = f"  - {name} ({typ})"
                if samples:
                    line += f" | sample values: {', '.join(samples[:6])}"
                if stats.get("min") is not None:
                    line += f" | range: {stats['min']} to {stats['max']}"
                lines.append(line)
        return "\n".join(lines)

    def detect_date_column(self, schema: dict) -> Optional[str]:
        """Auto-detect which column is the date column."""
        date_keywords = ["date", "time", "created", "updated", "order", "sale", "at"]
        for col in schema.get("columns", []):
            name_lower = col["name"].lower()
            if any(kw in name_lower for kw in date_keywords):
                return col["name"]
        return None

    def detect_numeric_columns(self, schema: dict) -> list:
        """Return all numeric column names."""
        numeric_types = ["real","float","integer","int","numeric","double","number"]
        return [
            col["name"] for col in schema.get("columns", [])
            if any(t in col["type"].lower() for t in numeric_types)
        ]

    def detect_category_columns(self, schema: dict) -> list:
        """Return likely categorical text columns."""
        skip = ["id","date","time","name","description","notes"]
        result = []
        for col in schema.get("columns", []):
            name_lower = col["name"].lower()
            is_text = "text" in col["type"].lower() or col["type"] == ""
            is_skip = any(s in name_lower for s in skip)
            has_few_values = col.get("stats", {}).get("distinct", 999) <= 50
            if is_text and not is_skip and has_few_values:
                result.append(col["name"])
        return result

    def build_sql_prompt(self, question: str, schemas: Dict[str, Any], last_sql: str, context: str) -> str:
        # 1. Detect Intent separately (Mental Model)
        schema_summary = self.schema_to_prompt_str(schemas)
        intent_prompt = f"""Analyze the user question and detect SQL intent:
        QUESTION: {question}
        CONTEXT: {context}
        SCHEMA: {schema_summary}
        
        DETECT: DIMENSION, METRIC, FILTER, SORT, LIMIT.
        Output ONLY a JSON-like summary."""
        
        intent_raw = ""
        if self.model:
            try:
                intent_raw = self.model.generate_content(intent_prompt, generation_config={"temperature": 0.0}).text.strip()
            except: pass

        # 2. Build Final Prompt
        last_sql_block = f"\nPREVIOUS SQL (modify for follow-ups):\n{last_sql}\n" if last_sql else ""

        return f"""You are an elite SQLite engineer.
        Target: Correct, executable SQLite SQL queries.

        AVAILABLE SCHEMAS (with sample values):
        {schema_summary}

        DETECTED INTENT:
        {intent_raw}
        {last_sql_block}

        STRICT RULES:
        1. ALWAYS wrap column and table names in square brackets: [table], [column]
        2. Temperature 0.0. RAW SQL ONLY. No markdown, no explanation.
        3. Do NOT group by date unless asked for trend/time series.
        4. For follow-ups like "filter to X", modify the previous SQL minimally.
        5. SQLite dates: use strftime('%Y-%m', [date_col]) for grouping.
        6. Q3 filter: strftime('%m', [date_col]) BETWEEN '07' AND '09'.
        7. Only use columns shown in the schema.

        QUESTION: {question}
        SQL:"""

    def generate(self, question: str, schemas: Dict[str, Any], last_sql: str = "", context: str = "") -> str:
        """Main function — generate SQL from question + rich schema."""
        if not self.model:
            # Fallback demo SQL
            items = schemas # type: ignore
            tname = ""
            if isinstance(items, dict):
                if items.get("table_name"):
                    tname = str(items["table_name"])
                elif items:
                    tname = list(items.keys())[0]
            
            first_table = tname or "sales_data"
            return f"SELECT * FROM [{first_table}] LIMIT 20"

        try:
            prompt = self.build_sql_prompt(question, schemas, last_sql, context)
            r = self.model.generate_content(
                prompt,
                generation_config={"temperature": 0.0, "max_output_tokens": 512}
            ).text.strip()
            # Clean output
            sql = re.sub(r"```sql|```", "", r, flags=re.IGNORECASE).strip()
            sql = re.sub(r"^sql\s+", "", sql, flags=re.IGNORECASE).strip()
            return sql
        except Exception:
            # Safe fallback
            return "SELECT * FROM [sales_data] LIMIT 10"

    def validate(self, sql: str, schemas: dict) -> Tuple[bool, str]:
        """
        Validate SQL before execution.
        """
        if FORBIDDEN.search(sql):
            return False, "Unsafe SQL command detected."

        stripped = sql.strip().upper()
        if not (stripped.startswith("SELECT") or stripped.startswith("WITH")):
            return False, "Only SELECT queries are allowed."

        # Check tables referenced actually exist
        tname = schemas.get("table_name") or schemas.get("table")
        if tname:
            table_names = {str(tname)}
        else:
            table_names = set(schemas.keys())
            
        found_tables = re.findall(r"FROM\s+\[?(\w+)\]?|JOIN\s+\[?(\w+)\]?", sql, re.IGNORECASE)
        for t1, t2 in found_tables:
            ref = (t1 or t2).lower()
            if ref and ref not in [t.lower() for t in table_names]:
                return False, f"Table '{ref}' not found in database."

        return True, ""

    def get_all_rich_schemas(self, db_path: str) -> dict:
        """Get rich schemas for all tables."""
        with sqlite3.connect(db_path) as conn:
            tables = [r[0] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()]
        return {t: self.get_rich_schema(db_path, t) for t in tables}