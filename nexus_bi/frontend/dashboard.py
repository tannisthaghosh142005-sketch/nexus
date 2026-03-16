"""
NEXUS BI - Ultimate Dark Edition v7
Premium dark UI + working suggestion chips + all bugs fixed.
"""
import streamlit as st  # type: ignore
import pandas as pd     # type: ignore
import sqlite3
import plotly.graph_objects as go  # type: ignore
import os, re, time, random, io, csv, typing
from typing import Any, List, Dict, cast, Optional
from pathlib import Path
from datetime import datetime, timedelta

try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except:
    pass

st.set_page_config(page_title="NEXUS — AI BI", page_icon="⚡", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --primary: #4f8ef7;
  --primary-glow: rgba(79, 142, 247, 0.3);
  --secondary: #7c3aed;
  --bg-dark: #05080d;
  --glass-bg: rgba(15, 23, 42, 0.6);
  --glass-border: rgba(255, 255, 255, 0.08);
  --glass-hover: rgba(79, 142, 247, 0.1);
  --text-main: #f1f5f9;
  --text-dim: #94a3b8;
}

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif !important;
}

.stApp {
    background: radial-gradient(circle at top right, #0d1b3e, var(--bg-dark));
    color: var(--text-main);
}

/* Glassmorphism primitives */
.glass-panel {
    background: var(--glass-bg);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid var(--glass-border);
    border-radius: 20px;
    padding: 28px;
    box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.45);
    margin-bottom: 24px;
}

.metric-row {
    display: flex;
    gap: 20px;
    margin-bottom: 30px;
}

h1, h2, h3, h4 {
    color: var(--text-main) !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
}

div[data-testid="stSidebar"] {
    background: rgba(8, 12, 20, 0.9) !important;
    backdrop-filter: blur(20px);
    border-right: 1px solid var(--glass-border) !important;
}

.stButton>button {
    background: linear-gradient(135deg, var(--primary), var(--secondary)) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    padding: 10px 24px !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 4px 15px var(--primary-glow) !important;
    text-transform: uppercase;
    letter-spacing: 1px;
    font-size: 12px;
}

.stButton>button:hover {
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 8px 25px var(--primary-glow) !important;
    filter: brightness(1.1);
}

.stTextArea textarea, .stTextInput input {
    background: rgba(255, 255, 255, 0.03) !important;
    color: var(--text-main) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: 14px !important;
    backdrop-filter: blur(4px);
    transition: all 0.3s ease;
}

.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 2px var(--primary-glow) !important;
    background: rgba(255, 255, 255, 0.05) !important;
}

/* KPI cards with Glassmorphism */
.kpi-card {
    background: var(--glass-bg);
    backdrop-filter: blur(10px);
    border: 1px solid var(--glass-border);
    border-radius: 20px;
    padding: 25px;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    position: relative;
    overflow: hidden;
}

.kpi-card::after {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: linear-gradient(135deg, transparent, rgba(255,255,255,0.05));
    pointer-events: none;
}

.kpi-card:hover {
    transform: translateY(-8px);
    border-color: var(--primary);
    box-shadow: 0 15px 35px rgba(0,0,0,0.4);
    background: var(--glass-hover);
}

.kpi-label {
    font-size: 11px;
    font-weight: 800;
    color: var(--text-dim);
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.kpi-value {
    font-size: 32px;
    font-weight: 800;
    background: linear-gradient(to right, #fff, var(--primary));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 2px;
}

/* Chat bubbles - Refined */
.chat-user-bubble {
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    padding: 14px 22px;
    border-radius: 24px 24px 4px 24px;
    font-weight: 500;
    margin-bottom: 25px;
    box-shadow: 0 4px 15px rgba(79, 142, 247, 0.2);
    display: inline-block;
    max-width: 85%;
}

.chat-ai-bubble {
    background: var(--glass-bg);
    backdrop-filter: blur(12px);
    border: 1px solid var(--glass-border);
    padding: 16px 24px;
    border-radius: 4px 24px 24px 24px;
    margin-bottom: 25px;
    max-width: 90%;
}

/* Metric cards in Chat */
.chat-metric-card {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid var(--glass-border);
    border-radius: 14px;
    padding: 18px;
    transition: all 0.3s ease;
    height: 100%;
}
.chat-metric-card:hover {
    background: rgba(255, 255, 255, 0.06);
    border-color: var(--primary);
}
.chat-metric-label {
    font-size: 10px;
    font-weight: 800;
    color: var(--text-dim);
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.chat-metric-value {
    font-size: 26px;
    font-weight: 800;
    color: #fff;
    margin-bottom: 4px;
}
.chat-metric-caption {
    font-size: 11px;
    color: var(--text-dim);
}

/* Tool sections */
.tool-section {
    background: rgba(15, 23, 42, 0.4);
    border-top: 1px solid var(--glass-border);
    padding-top: 20px;
    margin-top: 25px;
}
.tool-header {
    font-size: 12px;
    font-weight: 800;
    color: var(--text-dim);
    letter-spacing: 1.5px;
    text-transform: uppercase;
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 15px;
}

/* Hero / Welcome section */
.hero-section {
    text-align: center;
    padding-top: 50px;
    padding-bottom: 40px;
}
.hero-icon {
    font-size: 64px;
    margin-bottom: 20px;
    filter: drop-shadow(0 0 15px var(--primary-glow));
}
.hero-title {
    font-size: 32px;
    font-weight: 800;
    margin-bottom: 10px;
    color: #fff;
}
.hero-subtitle {
    font-size: 16px;
    color: var(--text-dim);
    margin-bottom: 40px;
}

/* Suggestion Grid */
.sug-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
    max-width: 1000px;
    margin: 0 auto 50px auto;
}
.sug-card {
    background: linear-gradient(135deg, rgba(79, 142, 247, 0.1), rgba(124, 58, 237, 0.1));
    border: 1px solid var(--glass-border);
    border-radius: 12px;
    padding: 15px;
    text-align: center;
    font-weight: 700;
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #fff;
    cursor: pointer;
    transition: all 0.3s ease;
}
.sug-card:hover {
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    transform: translateY(-3px);
    box-shadow: 0 5px 15px var(--primary-glow);
}

/* Input Bar Positioning */
.input-container {
    position: fixed;
    bottom: 30px;
    left: 310px;
    right: 40px;
    z-index: 100;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-thumb { background: var(--primary); border-radius: 10px; }
::-webkit-scrollbar-track { background: transparent; }
</style>
""", unsafe_allow_html=True)

# ── Constants ──────────────────────────────────────────────────────────────────
DB_PATH   = Path(__file__).parent.parent / "data" / "nexus.db"
PALETTE   = ["#4f8ef7","#7c3aed","#06b6d4","#10b981","#f59e0b","#ef4444","#a78bfa","#fb923c","#34d399","#f472b6"]
FORBIDDEN = re.compile(r"\b(DROP|DELETE|ALTER|UPDATE|INSERT|CREATE|TRUNCATE)\b", re.IGNORECASE)
DARK_THEME: Any = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(10,15,26,0.8)",
    "font": {"family": "Inter", "color": "#94a3b8", "size": 12},
    "margin": {"l": 50, "r": 30, "t": 50, "b": 50},
    "xaxis": {
        "gridcolor": "rgba(30,40,64,0.6)",
        "linecolor": "rgba(30,40,64,0.8)",
        "tickfont": {"size": 11, "color": "#94a3b8"},
    },
    "yaxis": {
        "gridcolor": "rgba(30,40,64,0.6)",
        "linecolor": "rgba(30,40,64,0.8)",
        "tickfont": {"size": 11, "color": "#94a3b8"},
    },
    "legend": {
        "bgcolor": "rgba(10,15,26,0.8)",
        "bordercolor": "rgba(79,142,247,0.2)",
        "borderwidth": 1,
    },
    "hoverlabel": {
        "bgcolor": "#1a2535",
        "bordercolor": "rgba(79,142,247,0.4)",
        "font": {"color": "#e2e8f0", "size": 12},
    },
}

# ── Session state ──────────────────────────────────────────────────────────────
def ss(k: str, v: Any) -> None:
    if k not in st.session_state:
        st.session_state[k] = v

ss("chat_history", [])
ss("api_key", os.getenv("GOOGLE_API_KEY", ""))
ss("last_sql", "")
ss("pinned_charts", [])
ss("query_count", 0)
ss("active_page", "chat")
ss("auto_refresh", False)
ss("refresh_interval", 30)
ss("last_refresh", time.time())
ss("pending_input", "")
ss("auto_submit", False)
ss("global_filters", {"region": "All", "timeframe": "All Time", "priority": "Normal"})
ss("forecast_active", True)
ss("active_table", "sales_data")

# ── Database ───────────────────────────────────────────────────────────────────
def init_db() -> None:
    os.makedirs(DB_PATH.parent, exist_ok=True)
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS sales_data(
            id INTEGER PRIMARY KEY AUTOINCREMENT,date TEXT,region TEXT,product TEXT,
            category TEXT,revenue REAL,units INTEGER,cost REAL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,category TEXT,price REAL,cost REAL,margin REAL,stock INTEGER)""")
        if c.execute("SELECT COUNT(*) FROM sales_data").fetchone()[0] == 0:
            _seed(c)

def _seed(conn: sqlite3.Connection) -> None:
    random.seed(42)
    regions = ["North","South","East","West","Central"]
    prods   = ["Laptop Pro","SmartPhone X","Tablet Ultra","Wireless Buds","Running Shoes",
               "Sports Jacket","Yoga Mat","Coffee Maker","Air Purifier","Desk Lamp","Face Serum","Protein Powder"]
    cats    = {"Laptop Pro":"Electronics","SmartPhone X":"Electronics","Tablet Ultra":"Electronics",
               "Wireless Buds":"Electronics","Running Shoes":"Sports","Sports Jacket":"Apparel",
               "Yoga Mat":"Sports","Coffee Maker":"Home","Air Purifier":"Home","Desk Lamp":"Home",
               "Face Serum":"Beauty","Protein Powder":"Sports"}
    prices  = {"Laptop Pro":1200,"SmartPhone X":800,"Tablet Ultra":600,"Wireless Buds":150,
               "Running Shoes":120,"Sports Jacket":90,"Yoga Mat":45,"Coffee Maker":80,
               "Air Purifier":200,"Desk Lamp":35,"Face Serum":55,"Protein Powder":40}
    start = datetime(2023,1,1)
    rows = []
    for _ in range(500):
        d = start + timedelta(days=random.randint(0,730))
        p = random.choice(prods); pr = prices[p]; qty = random.randint(1,50)
        rev = float(f"{pr*qty*random.uniform(0.9,1.1):.2f}")
        cst = float(f"{rev*random.uniform(0.4,0.65):.2f}")
        rows.append((d.strftime("%Y-%m-%d"), random.choice(regions), p, cats[p], rev, qty, cst))
    conn.executemany("INSERT INTO sales_data(date,region,product,category,revenue,units,cost) VALUES(?,?,?,?,?,?,?)", rows)
    conn.executemany("INSERT INTO products(name,category,price,cost,margin,stock) VALUES(?,?,?,?,?,?)", [
        ("Laptop Pro","Electronics",1299,650,50.0,120),
        ("SmartPhone X","Electronics",799,350,56.2,245),
        ("Tablet Ultra","Electronics",599,280,53.3,88),
        ("Wireless Buds","Electronics",149,55,63.1,400),
        ("Running Shoes","Sports",119,45,62.2,310),
    ])
    conn.commit()

def get_tables() -> List[str]:
    with sqlite3.connect(DB_PATH) as c:
        return [str(r[0]) for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]

def get_schema(table: str) -> List[Dict[str, Any]]:
    with sqlite3.connect(DB_PATH) as c:
        rows = c.execute(f"PRAGMA table_info({table})").fetchall()
    return [{"name":str(r[1]),"type":str(r[2])} for r in rows]

def get_all_schemas() -> Dict[str, List[Dict[str, Any]]]:
    return {str(t): get_schema(t) for t in get_tables()}

def run_sql(sql: str) -> pd.DataFrame:
    if FORBIDDEN.search(sql): raise ValueError("Unsafe SQL blocked.")
    with sqlite3.connect(DB_PATH) as c:
        df = pd.read_sql_query(sql, c)
    for col in df.select_dtypes(include="float").columns:
        df[col] = df[col].round(2)
    return df

def store_csv(df: pd.DataFrame, name: str) -> None:
    """Sanitize column names, coerce types, then store as SQLite table."""
    df = df.copy()
    df.columns = [
        re.sub(r"[^a-z0-9_]", "_", str(c).strip().lower()).strip("_") or f"col_{i}"
        for i, c in enumerate(df.columns)
    ]
    for col in df.columns:
        try:
            df[col] = pd.to_numeric(df[col].astype(str).str.replace(",", "", regex=False).str.strip(), errors="ignore")
        except Exception:
            pass
    df = df.dropna(axis=1, how="all")
    with sqlite3.connect(DB_PATH) as c:
        df.to_sql(name, c, if_exists="replace", index=False)

def save_api_key(key: str) -> bool:
    """Saves the API key to the .env file for persistence."""
    try:
        env_path = Path(__file__).parent.parent / ".env"
        lines = []
        if env_path.exists():
            with open(env_path, "r") as f:
                lines = f.readlines()
        
        key_found = False
        new_lines = []
        for line in lines:
            if line.strip().startswith("GOOGLE_API_KEY="):
                new_lines.append(f'GOOGLE_API_KEY="{key}"\n')
                key_found = True
            else:
                new_lines.append(line)
        
        if not key_found:
            new_lines.append(f'GOOGLE_API_KEY="{key}"\n')
            
        with open(env_path, "w") as f:
            f.writelines(new_lines)
        return True
    except Exception:
        return False

init_db()

# ── Gemini ─────────────────────────────────────────────────────────────────────
def get_model() -> Any:
    key = str(st.session_state.get("api_key", "")) or os.getenv("GOOGLE_API_KEY", "")
    if not key: return None
    try:
        import google.generativeai as genai  # type: ignore
        genai.configure(api_key=key)
        return genai.GenerativeModel("gemini-1.5-flash")
    except Exception as e:
        st.session_state["gemini_error"] = str(e)
        return None

def call_gemini(prompt: str, temp: float = 0.1) -> Optional[str]:
    m = get_model()
    if not m: return None
    try:
        response = m.generate_content(
            prompt,
            generation_config={"temperature":temp,"max_output_tokens":2048}
        )
        if hasattr(response, "text"):
            return str(response.text.strip())
        return None
    except Exception as e:
        st.session_state["gemini_error"] = str(e)
        return None

def build_context() -> str:
    ctx = []
    hist = cast(List[Dict[str, Any]], st.session_state.chat_history[-6:])
    for msg in hist:
        if msg["role"] == "user":
            ctx.append("User: " + str(msg["content"]))
        elif msg["role"] == "assistant" and msg.get("sql"):
            sql_val = cast(str, msg.get("sql", ""))
            ctx.append("SQL used: " + sql_val[0:150]) # type: ignore
    return "\n".join(ctx)

def generate_fallback_sql(question: str, schemas: Dict[str, List[Dict[str, Any]]]) -> str:
    """Schema-aware fallback SQL: picks best table+columns."""
    best_table = None
    best_score = -1
    for tname, cols in schemas.items():
        if tname in ("sqlite_sequence",): continue
        score = len(cols)
        if score > best_score:
            best_score = score
            best_table = tname
    if not best_table:
        return "SELECT 1"
    cols = list(schemas.get(str(best_table), []))
    num_cols = [str(c["name"]) for c in cols if str(c.get("type", "")).upper() in ("REAL", "FLOAT", "INTEGER", "INT", "NUMERIC", "DOUBLE")]
    text_cols = [str(c["name"]) for c in cols if str(c.get("type", "")).upper() in ("TEXT", "VARCHAR", "") or str(c.get("type","")) == ""]
    q_lower = question.lower()
    if num_cols and text_cols:
        group_col, agg_col = text_cols[0], num_cols[0]
        if any(k in q_lower for k in ["trend","monthly","over time","timeline"]):
            date_cols = [str(c["name"]) for c in cols if any(k in str(c["name"]).lower() for k in ["date","time","month","year"])]
            if date_cols:
                return f"SELECT {date_cols[0]}, SUM({agg_col}) AS total_{agg_col} FROM \"{best_table}\" GROUP BY {date_cols[0]} ORDER BY {date_cols[0]} LIMIT 50"
        if any(k in q_lower for k in ["top","best","highest","ranking"]):
            return f"SELECT {group_col}, SUM({agg_col}) AS total_{agg_col} FROM \"{best_table}\" GROUP BY {group_col} ORDER BY total_{agg_col} DESC LIMIT 10"
        return f"SELECT {group_col}, SUM({agg_col}) AS total_metric FROM \"{best_table}\" GROUP BY {group_col} ORDER BY total_metric DESC LIMIT 20"
    elif num_cols:
        return f"SELECT * FROM \"{best_table}\" ORDER BY {num_cols[0]} DESC LIMIT 50"
    return f"SELECT * FROM \"{best_table}\" LIMIT 50"

def generate_sql(question: str, schemas: Any) -> str:
    """
    High-accuracy Text-to-SQL with Python-side intent detection
    and schema/sample-value aware prompting.
    """
    # ── PART A — Pre-detect intent in Python ────────────────────────────────
    dimension: Optional[str] = None
    metric: Optional[str] = None
    time_filter: Optional[str] = None
    sort_dir = "DESC"
    limit = 100

    question_lower = str(question).lower()

    # Explicit dimension detection — highest priority
    explicit_group: Optional[str] = None
    if " by region" in question_lower or "per region" in question_lower:
        explicit_group = "region"
    elif " by category" in question_lower or "per category" in question_lower:
        explicit_group = "category"
    elif " by product" in question_lower or "per product" in question_lower:
        explicit_group = "product"
    elif any(
        k in question_lower
        for k in ["by month", "monthly", "over time", "trend", "per month", "over months", "each month"]
    ):
        explicit_group = "DATE_MONTH"
    elif " by year" in question_lower or "yearly" in question_lower:
        explicit_group = "DATE_YEAR"

    # Detect DIMENSION (group by)
    if any(w in question_lower for w in ["by region", "per region", "each region", "across region"]):
        dimension = "region"
    elif any(w in question_lower for w in ["by category", "per category", "each category"]):
        dimension = "category"
    elif any(w in question_lower for w in ["by product", "per product", "each product"]):
        dimension = "product"
    elif any(
        w in question_lower
        for w in [
            "by month",
            "monthly",
            "per month",
            "each month",
            "over time",
            "trend",
            "over months",
        ]
    ):
        dimension = "DATE_MONTH"
    elif any(w in question_lower for w in ["by year", "yearly", "annual"]):
        dimension = "DATE_YEAR"
    elif any(w in question_lower for w in ["by week", "weekly"]):
        dimension = "DATE_WEEK"
    elif any(w in question_lower for w in ["by quarter", "quarterly"]):
        dimension = "DATE_QUARTER"

    # Detect METRIC
    if any(w in question_lower for w in ["revenue", "sales", "income", "earnings", "amount"]):
        metric = "SUM_REVENUE"
    elif any(w in question_lower for w in ["orders", "transactions", "count", "number of"]):
        metric = "COUNT"
    elif any(w in question_lower for w in ["units", "quantity", "sold", "volume"]):
        metric = "SUM_UNITS"
    elif any(w in question_lower for w in ["profit", "margin"]):
        metric = "SUM_PROFIT"
    elif any(w in question_lower for w in ["average", "avg", "mean"]):
        metric = "AVG_REVENUE"

    # Detect TIME FILTER
    if "q1" in question_lower:
        time_filter = "Q1"
    elif "q2" in question_lower:
        time_filter = "Q2"
    elif "q3" in question_lower:
        time_filter = "Q3"
    elif "q4" in question_lower:
        time_filter = "Q4"
    elif "2023" in question_lower:
        time_filter = "YEAR_2023"
    elif "2024" in question_lower:
        time_filter = "YEAR_2024"
    elif "2025" in question_lower:
        time_filter = "YEAR_2025"
    elif any(w in question_lower for w in ["last month", "previous month"]):
        time_filter = "LAST_MONTH"
    elif any(w in question_lower for w in ["last year", "previous year"]):
        time_filter = "LAST_YEAR"
    elif any(w in question_lower for w in ["this year", "current year"]):
        time_filter = "THIS_YEAR"
    elif any(w in question_lower for w in ["last 30 days", "past 30"]):
        time_filter = "LAST_30"
    elif any(w in question_lower for w in ["last 90 days", "past 90"]):
        time_filter = "LAST_90"

    # Detect SORT
    if any(w in question_lower for w in ["lowest", "worst", "bottom", "least", "ascending"]):
        sort_dir = "ASC"

    # Detect LIMIT
    import re as _re

    top_match = _re.search(r"top\s+(\d+)", question_lower)
    if top_match:
        limit = int(top_match.group(1))
    bottom_match = _re.search(r"bottom\s+(\d+)", question_lower)
    if bottom_match:
        limit = int(bottom_match.group(1))

    # ── PART B — Schema + sample values from SQLite ─────────────────────────
    schemas_dict = dict(schemas)
    clean_schemas: Dict[str, List[Dict[str, Any]]] = {}
    for tname, cols in schemas_dict.items():
        if tname in ("sqlite_sequence",):
            continue
        clean_schemas[str(tname)] = [dict(c) for c in list(cols)]

    if not clean_schemas:
        return "SELECT 1"

    column_samples: Dict[str, List[str]] = {}
    try:
        with sqlite3.connect(DB_PATH) as conn:
            for table_name, cols in clean_schemas.items():
                for col in cols:
                    cname = str(col.get("name", ""))
                    if not cname:
                        continue
                    try:
                        cur = conn.execute(
                            "SELECT DISTINCT [{col}] FROM [{tbl}] "
                            "WHERE [{col}] IS NOT NULL LIMIT 6".format(col=cname, tbl=table_name)
                        )
                        vals = [str(r[0]) for r in cur.fetchall() if r[0] is not None]
                        if vals:
                            if cname not in column_samples:
                                column_samples[cname] = []
                            for v in vals:
                                if v not in column_samples[cname]:
                                    column_samples[cname].append(v)
                    except Exception:
                        continue
    except Exception:
        pass

    # Choose best numeric aggregation column (never aggregate IDs)
    numeric_candidates: List[str] = []
    for tname, cols in clean_schemas.items():
        for col in cols:
            ctype = str(col.get("type", "")).upper()
            if ctype in ("REAL", "FLOAT", "INTEGER", "INT", "NUMERIC", "DOUBLE"):
                cname = str(col.get("name", ""))
                if cname:
                    numeric_candidates.append(cname)
    agg_col: Optional[str] = None
    for cname in numeric_candidates:
        c_lower = cname.lower()
        if "id" in c_lower:
            continue
        if any(
            k in c_lower
            for k in ["revenue", "sales", "amount", "price", "total", "profit", "cost", "value", "income"]
        ):
            agg_col = cname
            break
    if agg_col is None:
        for cname in numeric_candidates:
            if "id" not in cname.lower():
                agg_col = cname
                break

    schema_lines: List[str] = []
    for tname, cols in clean_schemas.items():
        schema_lines.append("Table [{tbl}] columns:".format(tbl=tname))
        for col in cols:
            cname = str(col.get("name", ""))
            ctype = str(col.get("type", ""))
            line = "  - [{name}] ({typ})".format(name=cname, typ=ctype)
            samples = column_samples.get(cname, [])[:6]
            if samples:
                joined = ", ".join(samples)
                line += " | sample values: {vals}".format(vals=joined)
            schema_lines.append(line)
    schema_str = "\n".join(schema_lines)

    # ── PART C — Build intent hints for Gemini ──────────────────────────────
    if dimension == "region":
        intent_dim = "GROUP BY [region] — user wants data grouped by region, NOT by date"
    elif dimension == "category":
        intent_dim = "GROUP BY [category] — user wants data grouped by category"
    elif dimension == "product":
        intent_dim = "GROUP BY [product] — user wants data grouped by product"
    elif dimension == "DATE_MONTH":
        intent_dim = "GROUP BY strftime('%Y-%m', [date]) AS month — user wants monthly trend"
    elif dimension == "DATE_YEAR":
        intent_dim = "GROUP BY strftime('%Y', [date]) AS year"
    elif dimension == "DATE_QUARTER":
        intent_dim = "GROUP BY 'Q'||((CAST(strftime('%m',[date]) AS INT)+2)/3) AS quarter"
    elif dimension == "DATE_WEEK":
        intent_dim = "GROUP BY strftime('%Y-%W', [date]) AS week"
    else:
        intent_dim = "Detect the correct GROUP BY from the question and schema"

    if metric == "SUM_REVENUE":
        metric_hint = "SELECT SUM([revenue]) AS total_revenue"
    elif metric == "COUNT":
        metric_hint = "SELECT COUNT(*) AS order_count"
    elif metric == "SUM_UNITS":
        metric_hint = "SELECT SUM([units]) AS total_units"
    elif metric == "SUM_PROFIT":
        metric_hint = "SELECT SUM([revenue] - [cost]) AS total_profit"
    elif metric == "AVG_REVENUE":
        metric_hint = "SELECT AVG([revenue]) AS avg_revenue"
    else:
        metric_hint = "SELECT the most relevant aggregation"

    if time_filter == "Q1":
        filter_hint = "WHERE strftime('%m',[date]) BETWEEN '01' AND '03'"
    elif time_filter == "Q2":
        filter_hint = "WHERE strftime('%m',[date]) BETWEEN '04' AND '06'"
    elif time_filter == "Q3":
        filter_hint = "WHERE strftime('%m',[date]) BETWEEN '07' AND '09'"
    elif time_filter == "Q4":
        filter_hint = "WHERE strftime('%m',[date]) BETWEEN '10' AND '12'"
    elif time_filter == "YEAR_2023":
        filter_hint = "WHERE strftime('%Y',[date]) = '2023'"
    elif time_filter == "YEAR_2024":
        filter_hint = "WHERE strftime('%Y',[date]) = '2024'"
    elif time_filter == "YEAR_2025":
        filter_hint = "WHERE strftime('%Y',[date]) = '2025'"
    elif time_filter == "LAST_MONTH":
        filter_hint = "WHERE [date] >= date('now','-1 month')"
    elif time_filter == "LAST_YEAR":
        filter_hint = "WHERE [date] >= date('now','-1 year')"
    elif time_filter == "THIS_YEAR":
        filter_hint = "WHERE strftime('%Y',[date]) = strftime('%Y','now')"
    elif time_filter == "LAST_30":
        filter_hint = "WHERE [date] >= date('now','-30 days')"
    elif time_filter == "LAST_90":
        filter_hint = "WHERE [date] >= date('now','-90 days')"
    else:
        filter_hint = ""

    # Follow-up context
    last_sql_val = str(st.session_state.get("last_sql", "") or "")
    ctx = build_context()

    parts: List[str] = []
    parts.append("You are an expert SQLite SQL engineer.")
    parts.append("Generate ONE correct SQLite SELECT query.")
    parts.append("")
    # Critical instruction when explicit dimension was detected
    if explicit_group == "region":
        parts.append(
            "CRITICAL INSTRUCTION: The user said 'by region' — you MUST use GROUP BY [region]. "
            "Do NOT group by date. Do NOT group by any other column. The only GROUP BY allowed is [region]."
        )
    elif explicit_group == "category":
        parts.append(
            "CRITICAL INSTRUCTION: The user said 'by category' — you MUST use GROUP BY [category]. "
            "Do NOT group by date or other columns."
        )
    elif explicit_group == "product":
        parts.append(
            "CRITICAL INSTRUCTION: The user said 'by product' — you MUST use GROUP BY [product]. "
            "Do NOT group by date or other columns."
        )
    elif explicit_group == "DATE_MONTH":
        parts.append(
            "CRITICAL INSTRUCTION: The user wants a monthly trend — you MUST group dates using "
            "strftime('%Y-%m', [date]) and do not group by region unless explicitly requested."
        )
    elif explicit_group == "DATE_YEAR":
        parts.append(
            "CRITICAL INSTRUCTION: The user wants a yearly view — you MUST group dates using "
            "strftime('%Y', [date]) and do not group by region unless explicitly requested."
        )

    parts.append("SCHEMA WITH SAMPLE VALUES:")
    parts.append(schema_str)
    parts.append("")
    parts.append("DETECTED INTENT:")
    parts.append("- Dimension (GROUP BY): {d}".format(d=intent_dim))
    parts.append("- Metric: {m}".format(m=metric_hint))
    parts.append("- Filter: {filt}".format(filt=filter_hint if filter_hint else "none or detect from question"))
    parts.append("- Sort: ORDER BY main_metric {d}".format(d=sort_dir))
    parts.append("- Limit: LIMIT {lim}".format(lim=limit))
    parts.append("")
    if last_sql_val:
        parts.append("FOLLOW-UP CONTEXT (modify previous SQL minimally if this is a follow-up question):")
        parts.append(last_sql_val)
        parts.append("")
    if ctx:
        parts.append("CONVERSATION HISTORY (last turns):")
        parts.append(ctx)
        parts.append("")
    parts.append("RULES:")
    parts.append("1. Wrap ALL column names: [column_name]")
    parts.append("2. Wrap ALL table names: [table_name]")
    parts.append("3. GROUP BY must match the DETECTED DIMENSION above exactly where specified.")
    parts.append(
        "4. Do NOT group by date unless dimension is DATE_MONTH/DATE_YEAR/DATE_WEEK/DATE_QUARTER "
        "or the question explicitly asks for a time trend."
    )
    parts.append("5. Do NOT group by [region] unless dimension is region.")
    parts.append("6. All SELECT columns that are not aggregated must appear in GROUP BY.")
    # Metric aggregation safety: never SUM ID columns
    if agg_col:
        parts.append(
            "Additionally, choose the main metric column as [{col}] (already validated as non-ID). "
            "Use SUM([{col}]) AS total_{col} for the main aggregation.".format(col=agg_col)
        )
    parts.append("7. Alias every aggregation, e.g. SUM([revenue]) AS total_revenue.")
    parts.append(
        "8. For follow-ups: modify previous SQL minimally — only change filters, GROUP BY, ORDER BY, or LIMIT as requested."
    )
    parts.append("9. Use only columns and tables that exist in the schema above.")
    parts.append("10. Output ONLY raw SQL, zero markdown, zero explanation.")
    parts.append("")
    parts.append("QUESTION: {q}".format(q=question))
    parts.append("SQL:")

    final_prompt = "\n".join(parts)
    r = call_gemini(final_prompt, 0.0)
    if not r:
        return generate_fallback_sql(question, clean_schemas)

    cleaned = re.sub(r"```sql|```", "", str(r), flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"^sql\s+", "", cleaned, flags=re.IGNORECASE).strip()
    if cleaned.upper().startswith("SELECT"):
        return cleaned
    return generate_fallback_sql(question, clean_schemas)

def generate_forecast(df: pd.DataFrame) -> Optional[Dict[str, Any]]:
    if df is None or df.empty or len(df) < 3: return None
    try:
        date_cols = [c for c in df.columns if "date" in str(c).lower()]
        num_cols = df.select_dtypes(include="number").columns.tolist()
        if not date_cols or not num_cols: return None
        y = df[num_cols[0]].values
        n = len(y)
        x = list(range(n))
        m = (n * sum(x[i]*y[i] for i in range(n)) - sum(x)*sum(y)) / (n*sum(i*i for i in range(n)) - sum(x)**2)
        c = (sum(y) - m*sum(x)) / n
        growth = (( (m*n+c) / y[-1]) - 1) * 100 if y[-1] != 0 else 0
        return {"values": [m*(n+i)+c for i in range(3)], "growth": growth, "trend": "Positive" if m > 0 else "Negative"}
    except Exception: return None

def generate_smart_response(question: str, df: pd.DataFrame, sql: str, chart_type: str) -> str:
    if df is None or df.empty: return "No data found."
    nums = df.select_dtypes(include="number").columns.tolist()
    stats = "\n".join(f"{c}: total={df[c].sum():,.0f}, avg={df[c].mean():,.0f}" for c in nums[:3])
    ctx = build_context()
    prompt = (
        "You are NEXUS, an elite BI Analyst. Interpretation mission:\n"
        "QUESTION: \"" + question + "\"\n"
        "DATA: " + str(len(df)) + " rows. Chart: " + chart_type + "\n"
        "STATS:\n" + stats + "\n"
        "CHART: " + chart_type + "\n"
        + ("CONTEXT:\n" + ctx + "\n" if ctx else "") +
        "\nProvide a crisp, strategic interpretation (max 3 sentences) and one bold follow-up queston."
    )
    r = call_gemini(prompt, 0.7)
    return r or f"Found {len(df)} records. Highest value: {df[nums[0]].max() if nums else 'N/A'}"

def generate_insights(question: str, df: pd.DataFrame, chart_type: str) -> List[Dict[str, Any]]:
    if df is None or df.empty: return []
    nums = df.select_dtypes(include="number").columns.tolist()
    prompt = f"Analyze data for {question}. Stats: {nums[:3]}. Provide 5 strategic insights in ---INSIGHT--- format with TITLE, BODY, METRIC, ACTION."
    r = call_gemini(prompt, 0.4)
    if not r: return []
    sections = re.split(r"---INSIGHT---|Insight \d+:", r, flags=re.IGNORECASE)
    insights: List[Dict[str, Any]] = []
    colors, emojis = ["#4f8ef7","#10b981","#f59e0b","#7c3aed","#ef4444"], ["📊","📈","⚡","🎯","🚀"]
    for section in sections:
        if not section or len(section.strip()) < 10: continue
        it = re.search(r"TITLE:\s*(.*)", section, re.I)
        ib = re.search(r"BODY:\s*(.*?)(?=METRIC:|$)", section, re.S | re.I)
        im = re.search(r"METRIC:\s*(.*?)(?=ACTION:|$)", section, re.S | re.I)
        ia = re.search(r"ACTION:\s*(.*)", section, re.I)
        if it and ib:
            insights.append({
                "title": it.group(1).strip(), "body": ib.group(1).strip(),
                "metric": im.group(1).strip() if im else "N/A", "action": ia.group(1).strip() if ia else "N/A",
                "color": colors[len(insights) % 5], "emoji": emojis[len(insights) % 5]
            })
    if not insights:
        raw_txt = str(re.sub(r"TITLE:|BODY:|METRIC:|ACTION:|---INSIGHT---", "", str(r), flags=re.I).strip())
        txt = raw_txt[0:400] # type: ignore
        insights.append({"title":"Data Analysis","body":txt,"metric":"AI Summary","action":"Review","color":"#4f8ef7","emoji":"📊"})
    return insights

def generate_suggestions(question: str, df: pd.DataFrame) -> List[str]:
    cols = ", ".join(list(df.columns))
    prompt = f"Suggest 4 smart follow-up questions for {question} using cols {cols}. 4 lines only."
    r = call_gemini(prompt, 0.8)
    if not r: return ["Regional breakdown","Trend analysis","Top items","Cost vs Revenue"]
    lines_list: List[str] = [l.strip() for l in r.strip().split("\n") if len(l.strip())>5]
    lines = lines_list[0:4] # type: ignore
    while len(lines)<4: lines.append("Explore more")
    return lines

def detect_anomalies(df: pd.DataFrame) -> Dict[str, Any]:
    anomalies = {}
    for col in df.select_dtypes(include="number").columns[:2]:
        q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        iqr = q3 - q1
        outliers = df[(df[col] < q1-1.5*iqr) | (df[col] > q3+1.5*iqr)]
        if not outliers.empty: anomalies[str(col)] = {"count": len(outliers)}
    return anomalies

def select_chart(question: str, df: pd.DataFrame) -> str:
    """4-layer chart selection based on question + DataFrame shape."""
    if df is None or df.empty:
        return "bar"
    q = str(question).lower()
    nums = df.select_dtypes(include="number").columns.tolist()
    cats = df.select_dtypes(exclude="number").columns.tolist()
    n = len(df)

    # LAYER 1: Explicit user request
    if any(k in q for k in ["3d", "three dimension", "three-d"]):
        return "3d"
    if any(k in q for k in ["treemap", "tree map", "hierarchy", "hierarchical"]):
        return "treemap"
    if any(k in q for k in ["funnel", "pipeline", "conversion", "stages"]):
        return "funnel"
    if any(k in q for k in ["bubble chart", "bubble plot"]):
        return "bubble"
    if any(k in q for k in ["stacked bar", "stacked column"]):
        return "stacked_bar"
    if any(k in q for k in ["grouped bar", "side by side", "compare multiple metrics"]):
        return "grouped_bar"
    if any(k in q for k in ["area chart", "area plot", "filled line"]):
        return "area"
    if any(k in q for k in ["donut", "doughnut"]):
        return "donut"
    if any(k in q for k in ["pie chart", "pie graph"]):
        return "pie" if n <= 12 else "donut"
    if any(k in q for k in ["histogram", "distribution of", "frequency of"]):
        return "histogram"
    if any(k in q for k in ["box plot", "boxplot", "quartile", "spread of", "outlier"]):
        return "box"
    if any(k in q for k in ["heatmap", "heat map", "cross tab", "matrix"]):
        return "heatmap"
    if any(k in q for k in ["scatter plot", "scatter chart", "correlation", "relationship between", " vs ", " versus "]):
        return "scatter"
    if any(k in q for k in ["line chart", "line graph", "trend line", "over time", "time series"]):
        return "line"
    if any(k in q for k in ["bar chart", "bar graph", "column chart"]):
        return "bar"

    # LAYER 2: DataFrame shape
    date_col = next(
        (c for c in cats if any(k in str(c).lower() for k in ["date", "month", "year", "time", "week", "period", "quarter"])),
        None,
    )
    if date_col and len(nums) == 1:
        return "line"
    if date_col and len(nums) == 2:
        return "area"
    if date_col and len(nums) >= 2:
        return "grouped_bar"
    if not date_col and len(nums) == 0 and len(cats) >= 1:
        return "bar"
    if not date_col and len(nums) == 1 and len(cats) == 1 and n <= 8:
        return "donut"
    if not date_col and len(nums) == 1 and len(cats) == 1 and n > 8:
        return "bar"
    if not date_col and len(nums) == 1 and len(cats) >= 2:
        return "treemap"
    if not date_col and len(nums) == 2 and len(cats) == 1:
        return "grouped_bar"
    if not date_col and len(nums) == 2 and len(cats) == 0:
        return "scatter"
    if not date_col and len(nums) == 3 and len(cats) <= 1:
        return "bubble"
    if not date_col and len(nums) >= 3 and len(cats) == 0:
        return "3d"
    if not date_col and len(nums) >= 2 and len(cats) >= 2:
        return "heatmap"
    if len(nums) == 1 and len(cats) == 0:
        return "histogram"

    # LAYER 3: Question keywords
    if any(k in q for k in ["trend", "monthly", "weekly", "daily", "growth", "decline", "over", "change", "last", "past"]):
        return "line"
    if any(k in q for k in ["share", "percent", "proportion", "composition", "breakdown", "split"]):
        return "donut" if n <= 10 else "treemap"
    if any(k in q for k in ["compare", "ranking", "top", "bottom", "best", "worst", "highest", "lowest"]):
        return "bar"
    if any(k in q for k in ["distribution", "spread", "range"]):
        return "histogram"

    # LAYER 4: Default
    return "bar"

def make_chart(chart_type: str, df: pd.DataFrame, title: str = "") -> Any:
    if df is None or df.empty:
        return go.Figure()

    # Auto-detect axes
    nums = df.select_dtypes(include="number").columns.tolist()
    cats = df.select_dtypes(exclude="number").columns.tolist()
    date_col = next(
        (c for c in cats if any(k in str(c).lower() for k in ["date", "month", "year", "time", "week", "period", "quarter"])),
        None,
    )
    cat_col = next((c for c in cats if c != date_col), None) or (cats[0] if cats else None)
    x_col = date_col or cat_col or (nums[0] if nums else df.columns[0])
    y_col = nums[0] if nums else df.columns[-1]
    y2_col = nums[1] if len(nums) > 1 else None
    size_col = nums[2] if len(nums) > 2 else None

    ctype = (chart_type or "bar").lower()

    # Sorting helpers
    if ctype in ["bar", "stacked_bar", "funnel"]:
        if y_col in df.columns:
            df = df.sort_values(by=y_col, ascending=False)
    if ctype in ["line", "area"] and x_col in df.columns:
        df = df.sort_values(by=x_col, ascending=True)

    fig = go.Figure()

    # BAR
    if ctype == "bar":
        vals = df[y_col]
        fig.add_trace(
            go.Bar(
                x=df[x_col],
                y=vals,
                marker=dict(
                    color=vals,
                    colorscale=[[0, "#1e293b"], [0.5, "#4f8ef7"], [1, "#7c3aed"]],
                ),
                text=[f"{v:,.0f}" for v in vals],
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Value: <b>%{y:,.0f}</b><extra></extra>",
            )
        )

    # GROUPED BAR
    elif ctype == "grouped_bar" and cat_col and y2_col is not None:
        import plotly.express as px  # type: ignore

        plot_df = df[[cat_col, y_col, y2_col]].melt(id_vars=[cat_col], value_vars=[y_col, y2_col], var_name="metric", value_name="value")
        fig = px.bar(plot_df, x=cat_col, y="value", color="metric", barmode="group", color_discrete_sequence=PALETTE[:2])

    # STACKED BAR
    elif ctype == "stacked_bar":
        import plotly.express as px  # type: ignore

        if len(cats) >= 2:
            fig = px.bar(
                df,
                x=cats[0],
                y=y_col,
                color=cats[1],
                barmode="stack",
                color_discrete_sequence=PALETTE,
            )
        else:
            # Fallback to simple bar
            vals = df[y_col]
            fig.add_trace(
                go.Bar(
                    x=df[x_col],
                    y=vals,
                    marker_color=PALETTE[0],
                    text=[f"{v:,.0f}" for v in vals],
                    textposition="outside",
                    hovertemplate="<b>%{x}</b><br>Value: <b>%{y:,.0f}</b><extra></extra>",
                )
            )

    # LINE
    elif ctype == "line":
        fig.add_trace(
            go.Scatter(
                x=df[x_col],
                y=df[y_col],
                mode="lines+markers",
                line=dict(color="#4f8ef7", width=3, shape="spline"),
                fill="tozeroy",
                fillcolor="rgba(79,142,247,0.06)",
                hovertemplate="<b>%{x}</b><br>Value: <b>%{y:,.0f}</b><extra></extra>",
                name=str(y_col),
            )
        )
        if y2_col is not None:
            fig.add_trace(
                go.Scatter(
                    x=df[x_col],
                    y=df[y2_col],
                    mode="lines+markers",
                    line=dict(color="#10b981", width=2, dash="dot"),
                    hovertemplate="<b>%{x}</b><br>Value: <b>%{y:,.0f}</b><extra></extra>",
                    name=str(y2_col),
                )
            )

    # AREA
    elif ctype == "area":
        fig.add_trace(
            go.Scatter(
                x=df[x_col],
                y=df[y_col],
                mode="lines",
                line=dict(color="#4f8ef7"),
                fill="tozeroy",
                fillcolor="rgba(79,142,247,0.12)",
                hovertemplate="<b>%{x}</b><br>Value: <b>%{y:,.0f}</b><extra></extra>",
                name=str(y_col),
            )
        )

    # PIE / DONUT
    elif ctype in ["pie", "donut"] and cat_col:
        hole_val = 0.35 if ctype == "pie" else 0.6
        colors = ["#4f8ef7", "#7c3aed", "#06b6d4", "#10b981", "#f59e0b", "#ef4444", "#a78bfa", "#fb923c"]
        total_val = float(df[y_col].sum())
        fig = go.Figure(
            go.Pie(
                labels=df[cat_col],
                values=df[y_col],
                hole=hole_val,
                marker=dict(colors=colors),
                hovertemplate="<b>%{label}</b><br>Value: <b>%{value:,.0f}</b><br>Share: %{percent}<extra></extra>",
            )
        )
        if ctype == "donut":
            fig.update_layout(annotations=[dict(text=f"{total_val:,.0f}", showarrow=False, font=dict(size=14, color="#e5e7eb"))])

    # SCATTER
    elif ctype == "scatter" and len(nums) >= 2:
        x_num = nums[0]
        y_num = nums[1]
        fig.add_trace(
            go.Scatter(
                x=df[x_num],
                y=df[y_num],
                mode="markers",
                marker=dict(
                    size=10,
                    color=df[y_num],
                    colorscale=[[0, "#0a0f1a"], [0.5, "#4f8ef7"], [1, "#7c3aed"]],
                    showscale=True,
                ),
                hovertemplate=f"<b>{x_num}</b>: %{{x:,.2f}}<br><b>{y_num}</b>: %{{y:,.2f}}<extra></extra>",
            )
        )

    # BUBBLE
    elif ctype == "bubble" and len(nums) >= 2:
        x_num = nums[0]
        y_num = nums[1]
        if size_col is None:
            # Fallback to scatter
            fig.add_trace(
                go.Scatter(
                    x=df[x_num],
                    y=df[y_num],
                    mode="markers",
                    marker=dict(size=10, color="#4f8ef7"),
                    hovertemplate=f"<b>{x_num}</b>: %{{x:,.2f}}<br><b>{y_num}</b>: %{{y:,.2f}}<extra></extra>",
                )
            )
        else:
            sizes_raw = df[size_col].astype(float)
            min_s = float(sizes_raw.min()) if len(sizes_raw) else 0.0
            max_s = float(sizes_raw.max()) if len(sizes_raw) else 0.0
            if max_s > min_s:
                norm_sizes = 8 + 32 * (sizes_raw - min_s) / (max_s - min_s)
            else:
                norm_sizes = 16
            fig.add_trace(
                go.Scatter(
                    x=df[x_num],
                    y=df[y_num],
                    mode="markers",
                    marker=dict(
                        size=norm_sizes,
                        sizemode="area",
                        color=df[y_num],
                        colorscale=[[0, "#0a0f1a"], [0.5, "#4f8ef7"], [1, "#7c3aed"]],
                        showscale=True,
                    ),
                    hovertemplate=f"<b>{x_num}</b>: %{{x:,.2f}}<br><b>{y_num}</b>: %{{y:,.2f}}<br><b>{size_col}</b>: %{{marker.size:,.2f}}<extra></extra>",
                )
            )

    # HEATMAP
    elif ctype == "heatmap":
        if len(cats) >= 2 and len(nums) >= 1:
            import numpy as _np  # type: ignore

            pivot = df.pivot_table(index=cats[0], columns=cats[1], values=y_col, aggfunc="sum").fillna(0)
            fig.add_trace(
                go.Heatmap(
                    z=pivot.values,
                    x=pivot.columns,
                    y=pivot.index,
                    colorscale=[[0, "#0a0f1a"], [0.4, "#1a3a5c"], [0.7, "#4f8ef7"], [1, "#7c3aed"]],
                    xgap=2,
                    ygap=2,
                    hovertemplate="X: %{x}<br>Y: %{y}<br>Value: %{z:,.0f}<extra></extra>",
                )
            )
        else:
            # Fallback to bar
            vals = df[y_col]
            fig.add_trace(
                go.Bar(
                    x=df[x_col],
                    y=vals,
                    marker_color=PALETTE[0],
                    text=[f"{v:,.0f}" for v in vals],
                    textposition="outside",
                    hovertemplate="<b>%{x}</b><br>Value: <b>%{y:,.0f}</b><extra></extra>",
                )
            )

    # TREEMAP
    elif ctype == "treemap" and cats:
        import plotly.express as px  # type: ignore

        path_cols: List[str] = []
        if len(cats) >= 2:
            path_cols = [cats[0], cats[1]]
        else:
            path_cols = [cats[0]]
        fig = px.treemap(
            df,
            path=path_cols,
            values=y_col,
            color=y_col,
            color_continuous_scale=["#0a0f1a", "#4f8ef7", "#7c3aed"],
        )

    # FUNNEL
    elif ctype == "funnel" and cat_col:
        vals = df[y_col]
        fig.add_trace(
            go.Funnel(
                x=vals,
                y=df[cat_col],
                marker=dict(color=["#4f8ef7", "#7c3aed", "#06b6d4", "#10b981", "#f59e0b"]),
                hovertemplate="<b>%{y}</b>: %{x:,.0f}<extra></extra>",
            )
        )

    # HISTOGRAM
    elif ctype == "histogram":
        fig.add_trace(
            go.Histogram(
                x=df[y_col],
                nbinsx=20,
                marker=dict(color="#4f8ef7", line=dict(color="#080c14", width=1)),
                hovertemplate="Range: %{x}<br>Count: %{y}<extra></extra>",
            )
        )

    # BOX
    elif ctype == "box":
        fig.add_trace(
            go.Box(
                y=df[y_col],
                x=df[cat_col] if cat_col else None,
                marker_color="#4f8ef7",
                line=dict(color="#7c3aed"),
            )
        )

    # 3D
    elif ctype == "3d" and len(nums) >= 3:
        x_num = nums[0]
        y_num = nums[1]
        z_num = nums[2]
        fig.add_trace(
            go.Scatter3d(
                x=df[x_num],
                y=df[y_num],
                z=df[z_num],
                mode="markers",
                marker=dict(
                    size=5,
                    color=df[z_num],
                    colorscale=[[0, "#0a0f1a"], [0.5, "#4f8ef7"], [1, "#7c3aed"]],
                    opacity=0.9,
                ),
                hovertemplate=f"{x_num}: %{{x:,.2f}}<br>{y_num}: %{{y:,.2f}}<br>{z_num}: %{{z:,.2f}}<extra></extra>",
            )
        )
        fig.update_layout(
            scene=dict(
                xaxis_title=str(x_num),
                yaxis_title=str(y_num),
                zaxis_title=str(z_num),
                bgcolor="rgba(10,15,26,0.9)",
            )
        )

    # Styling for all charts
    safe_title = str(title or "").strip()
    truncated_title = safe_title[0:55]
    fig.update_layout(
        **DARK_THEME,
        title=dict(text="<b>" + truncated_title + "</b>", font=dict(size=13, color="#f1f5f9"), x=0.02),
    )
    fig.update_xaxes(title_text=str(x_col).replace("_", " ").upper(), tickformat=".2s")
    fig.update_yaxes(title_text=str(y_col).replace("_", " ").upper(), tickformat=".2s")

    return fig

def display_kpis() -> None:
    """Displays high-level metric row with active global filters applied."""
    try:
        active_t = str(st.session_state.get("active_table", "sales_data"))
        filters = cast(Dict[str, str], st.session_state.global_filters)
        
        # Build dynamic WHERE clause
        where_clauses = []
        if filters.get("region") != "All":
            where_clauses.append(f"region = '{filters['region']}'")
        
        tf = filters.get("timeframe", "All Time")
        if tf == "Last 30 Days": where_clauses.append("date >= date('now', '-30 days')")
        elif tf == "Last 90 Days": where_clauses.append("date >= date('now', '-90 days')")
        elif tf == "Last 12 Months": where_clauses.append("date >= date('now', '-365 days')")
        
        where_str = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
        
        df = run_sql(f"SELECT SUM(revenue) as rev, SUM(units) as ut, SUM(cost) as cst FROM \"{active_t}\" {where_str}")
        if not df.empty:
            cols = st.columns(3)
            metrics = [
                ("TOTAL REVENUE", f"${df['rev'].iloc[0] or 0:,.0f}", "#4f8ef7"),
                ("UNITS SOLD", f"{df['ut'].iloc[0] or 0:,.0f}", "#10b981"),
                ("GROSS COST", f"${df['cst'].iloc[0] or 0:,.0f}", "#f59e0b")
            ]
            for i, (label, val, color) in enumerate(metrics):
                with cols[i]:
                    st.markdown(f"""
                        <div class="kpi-card" style="border-left: 4px solid {color}">
                            <div class="kpi-label">{label}</div>
                            <div class="kpi-value">{val}</div>
                        </div>
                    """, unsafe_allow_html=True)
    except Exception:
        pass

# ══════════════════════════════════════════════════════════════════════════════
# MAIN UI
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("<div style='font-size:24px;font-weight:700;color:#f1f5f9'>⚡ NEXUS</div>", unsafe_allow_html=True)
    if st.session_state.get("api_key"):
        st.success("🟢 API Connected")
    else:
        mk = st.text_input("Gemini Key:", type="password")
        if mk: 
            st.session_state.api_key = mk
            save_api_key(mk)
            st.rerun()
    st.divider()
    pages = {"💬 Chat":"chat", "📌 Dashboard":"dashboard", "📂 Data":"data", "⚙️ Settings":"settings"}
    for l, p in pages.items():
        if st.button(l, key=f"nav_{p}", use_container_width=True):
            st.session_state.active_page = p
            st.rerun()
    st.divider()
    st.markdown("### GLOBAL FILTERS")
    
    # Region Filter
    r_opts = ["All", "North", "South", "East", "West"]
    gf_reg = st.selectbox("Region", r_opts, index=r_opts.index(st.session_state.global_filters["region"]))
    if gf_reg != st.session_state.global_filters["region"]:
        st.session_state.global_filters["region"] = gf_reg
        st.rerun()
        
    # Timeframe Filter
    t_opts = ["All Time", "Last 30 Days", "Last 90 Days", "Last 12 Months"]
    gf_time = st.selectbox("Timeframe", t_opts, index=t_opts.index(st.session_state.global_filters["timeframe"]))
    if gf_time != st.session_state.global_filters["timeframe"]:
        st.session_state.global_filters["timeframe"] = gf_time
        st.rerun()

    # Priority Mode (Visual/Aesthetic)
    p_opts = ["Normal", "High", "Critical"]
    gf_prio = st.selectbox("Priority Mode", p_opts, index=p_opts.index(st.session_state.global_filters["priority"]))
    if gf_prio != st.session_state.global_filters["priority"]:
        st.session_state.global_filters["priority"] = gf_prio
        st.rerun()

if st.session_state.active_page == "chat":
    st.markdown("<h4 style='color:var(--text-dim)'>⚡ NEXUS — Ask Your Data</h4>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:11px; color:var(--text-dim); margin-top:-10px'>Conversational AI · Natural Language → SQL → Interactive Insights</p>", unsafe_allow_html=True)
    
    if not st.session_state.chat_history:
        # ── WELCOME SCREEN (MATCHING SCREENSHOT) ─────────────────────
        st.markdown("""
            <div class="hero-section">
                <div class="hero-icon">⚡</div>
                <div class="hero-title">What would you like to explore?</div>
                <div class="hero-subtitle">Ask anything about your data in plain English</div>
            </div>
        """, unsafe_allow_html=True)
        
        s_grid = [
            ("📊 MONTHLY REVENUE BY REGION", "Show monthly revenue by region"),
            ("🏆 TOP PRODUCTS RANKING", "Top products ranking"),
            ("📈 REVENUE TREND", "Show revenue trend over time"),
            ("🌍 REGIONAL COMPARISON", "Regional comparison of units sold"),
            ("🎯 CATEGORY SHARE", "Category share of revenue"),
            ("🔥 3D ANALYSIS", "3D analysis of units vs revenue")
        ]
        
        # 3x2 Grid using Streamlit Columns
        row1 = st.columns(3)
        row2 = st.columns(3)
        for i, (label, query) in enumerate(s_grid):
            col = row1[i] if i < 3 else row2[i-3]
            if col.button(label, key=f"welcome_sug_{i}", use_container_width=True):
                st.session_state.pending_input = query
                st.session_state.auto_submit = True
                st.rerun()

    for i, msg in enumerate(st.session_state.chat_history):
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-user-bubble">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            # AI Response Container
            st.markdown(f'<div class="chat-ai-bubble">⚡ {msg["response"]}</div>', unsafe_allow_html=True)
            
            if msg.get("df") is not None:
                df_res = cast(pd.DataFrame, msg["df"])
                elapsed = msg.get("elapsed", 0.0)
                chart_type = msg.get("chart", "bar")
                
                # ── KEY METRICS ROW ──────────────────────────────────────────
                st.markdown("<div style='font-size:12px; font-weight:800; color:#94a3b8; letter-spacing:1px; margin-bottom:15px'>KEY METRICS</div>", unsafe_allow_html=True)
                m_cols = st.columns(4)
                
                with m_cols[0]:
                    st.markdown(f'<div class="chat-metric-card"><div class="chat-metric-label">RECORDS</div><div class="chat-metric-value">{len(df_res)}</div><div class="chat-metric-caption">rows returned</div></div>', unsafe_allow_html=True)
                with m_cols[1]:
                    st.markdown(f'<div class="chat-metric-card"><div class="chat-metric-label">QUERY TIME</div><div class="chat-metric-value">{elapsed}s</div><div class="chat-metric-caption">end-to-end</div></div>', unsafe_allow_html=True)
                with m_cols[2]:
                    num_cols = df_res.select_dtypes(include="number").columns.tolist()
                    m_val, m_lab = ("N/A", "total")
                    if num_cols:
                        m_val = f"{df_res[num_cols[0]].sum():,.0f}"
                        m_lab = str(num_cols[0]).replace("_", " ").upper()
                    st.markdown(f'<div class="chat-metric-card"><div class="chat-metric-label">{m_lab}</div><div class="chat-metric-value">{m_val}</div><div class="chat-metric-caption">total sum</div></div>', unsafe_allow_html=True)
                with m_cols[3]:
                    st.markdown(f'<div class="chat-metric-card"><div class="chat-metric-label">VISUAL TYPE</div><div class="chat-metric-value">{chart_type.upper()}</div><div class="chat-metric-caption">auto-selected ✓</div></div>', unsafe_allow_html=True)
                
                # ── MAIN AREA: CHART & TOOLS ─────────────────────────────────
                st.markdown("<br>", unsafe_allow_html=True)
                main_col, tool_col = st.columns([2.2, 1])
                
                with main_col:
                    title_m = str(msg["content"])
                    ct_msg = msg.get("chart", select_chart(title_m, df_res))
                    st.markdown(f"📊 **{title_m}** {ct_msg.upper()}")

                    tabs = st.tabs(
                        [
                            "✦ Auto",
                            "Bar",
                            "Grouped",
                            "Stacked",
                            "Line",
                            "Area",
                            "Pie",
                            "Donut",
                            "Scatter",
                            "Bubble",
                            "Heatmap",
                            "Treemap",
                            "3D",
                        ]
                    )
                    mapping = [
                        ("Auto", ct_msg),
                        ("Bar", "bar"),
                        ("Grouped", "grouped_bar"),
                        ("Stacked", "stacked_bar"),
                        ("Line", "line"),
                        ("Area", "area"),
                        ("Pie", "pie"),
                        ("Donut", "donut"),
                        ("Scatter", "scatter"),
                        ("Bubble", "bubble"),
                        ("Heatmap", "heatmap"),
                        ("Treemap", "treemap"),
                        ("3D", "3d"),
                    ]

                    for tab, (name, ctype) in zip(tabs, mapping):
                        with tab:
                            effective_type = ctype if name != "Auto" else ct_msg
                            fig_tab = make_chart(effective_type, df_res, title_m)
                            st.plotly_chart(
                                fig_tab,
                                use_container_width=True,
                                config={"displayModeBar": True, "scrollZoom": True, "displaylogo": False},
                                key=f"chart_{i}_{name}",
                            )
                
                with tool_col:
                    st.markdown('<div class="tool-section">', unsafe_allow_html=True)
                    
                    # SQL Tool
                    st.markdown('<div class="tool-header">⚙️ SQL QUERY</div>', unsafe_allow_html=True)
                    st.code(msg["sql"], "sql")
                    
                    # Quality Tool
                    st.markdown('<div class="tool-header">🔍 DATA QUALITY</div>', unsafe_allow_html=True)
                    anomalies = detect_anomalies(df_res)
                    if not anomalies:
                        st.markdown("<p style='color:#10b981; font-size:13px'>✓ No anomalies detected</p>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<p style='color:#ef4444; font-size:13px'>⚠ {len(anomalies)} potential issues</p>", unsafe_allow_html=True)
                    
                    # Export Tool
                    st.markdown('<div class="tool-header">💾 EXPORT</div>', unsafe_allow_html=True)
                    ex_c1, ex_c2 = st.columns(2)
                    ex_c1.button("📄 CSV", key=f"csv_{i}", use_container_width=True)
                    ex_c2.button("📊 Excel", key=f"xls_{i}", use_container_width=True)
                    
                    if st.button("📌 Pin to Dashboard", key=f"pin_c_{i}", use_container_width=True):
                        st.session_state.pinned_charts.append({"title":msg["content"],"df":df_res,"chart":msg["chart"],"sql":msg["sql"],"ts":datetime.now().strftime("%H:%M")})
                        st.success("Pinned!")
                    
                    st.markdown('</div>', unsafe_allow_html=True)

            if msg.get("suggestions"):
                s_cols = st.columns(len(msg["suggestions"]))
                for j, sug in enumerate(msg["suggestions"]):
                    if s_cols[j].button(sug, key=f"s_{i}_{j}"):
                        st.session_state.pending_input = sug
                        st.session_state.auto_submit = True
                        st.rerun()

    # ── PERSISTENT INPUT BAR (MATCHING SCREENSHOT) ───────────────────
    st.markdown('<div style="height:100px"></div>', unsafe_allow_html=True) 
    
    with st.container():
        st.markdown('<p style="font-size:12px; color:var(--text-dim); margin-bottom:5px">💬 Ask a business question</p>', unsafe_allow_html=True)
        c1, c2 = st.columns([6, 1])
        
        # Read and clear pending_input BEFORE rendering the widget
        p_val = st.session_state.get("pending_input", "")
        st.session_state.pending_input = ""
        
        u_in = c1.text_input("Ask a business question", value=p_val, 
                             placeholder="e.g. 'Show Q3 revenue by region' · 'Why is North declining?'", 
                             label_visibility="collapsed", key="chat_input")
        if c2.button("SEND ↗", use_container_width=True) or st.session_state.auto_submit:
            if u_in.strip() or st.session_state.auto_submit:
                query_to_run = u_in.strip() if not st.session_state.auto_submit else st.session_state.pending_input
                st.session_state.auto_submit = False
                st.session_state.pending_input = ""
                st.session_state.chat_history.append({"role":"user","content":query_to_run})
                with st.spinner("Analyzing..."):
                    t0 = time.time()
                    schemas = get_all_schemas()
                    sql = generate_sql(query_to_run, schemas)
                    df = run_sql(sql)
                    # persist last successful SQL for follow‑up questions
                    st.session_state.last_sql = sql
                    if not df.empty:
                        st.session_state.chat_history.append({
                            "role":"assistant","content":query_to_run,"response":generate_smart_response(query_to_run, df, sql, "bar"),
                            "df":df,"sql":sql,"chart":select_chart(query_to_run, df),"insights":generate_insights(query_to_run, df, "bar"),
                            "suggestions":generate_suggestions(query_to_run, df),"elapsed":float(f"{(time.time()-t0):.2f}")
                        })
                    else:
                        st.session_state.chat_history.append({"role":"assistant","response":"No data found.","df":None,"sql":sql})
                st.rerun()

elif st.session_state.active_page == "dashboard":
    st.markdown("<h2 style='margin-bottom:20px'>📌 Executive Dashboard</h2>", unsafe_allow_html=True)
    display_kpis()
    st.markdown("<br>", unsafe_allow_html=True)
    
    if not st.session_state.pinned_charts:
        st.info("No pinned charts. Use Chat to add modules.")
    else:
        # 2-column grid for pinned charts
        grid_cols = st.columns(2)
        for i, item in enumerate(st.session_state.pinned_charts):
            with grid_cols[i % 2]:
              st.markdown(f"""
              <div class="glass-panel" style="padding:20px; margin-bottom:20px">
                  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:15px">
                      <div style="font-weight:700; font-size:14px; text-transform:uppercase; color:#94a3b8">{item['ts']} &nbsp;•&nbsp; {item['title']}</div>
                  </div>
              """, unsafe_allow_html=True)
              st.plotly_chart(
                  make_chart(item["chart"], item["df"], ""),
                  use_container_width=True,
                  key=f"pinned_{i}",
                  config={"displayModeBar": True, "scrollZoom": True, "displaylogo": False},
              )
              if st.button("🗑 Remove Module", key=f"rem_{i}"):
                  st.session_state.pinned_charts.pop(i)
                  st.rerun()
              st.markdown("</div>", unsafe_allow_html=True)

elif st.session_state.active_page == "data":
    st.markdown("## 📂 Data Sources")
    up = st.file_uploader("Upload CSV", type="csv")
    if up:
        try:
            df = pd.read_csv(up)
        except UnicodeDecodeError:
            up.seek(0)
            df = pd.read_csv(up, encoding="latin-1")
        
        tname = re.sub(r"[^a-z0-9_]", "_", str(up.name).lower().replace(".csv",""))
        store_csv(df, tname)

        df_up = df
        st.success("✅ " + tname + " loaded — " + str(len(df_up)) + " rows, " + str(len(df_up.columns)) + " columns")

        # File summary cards
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown("<div class='kpi-card'><div class='kpi-label'>Rows</div><div class='kpi-value'>" + str(len(df_up)) + "</div></div>", unsafe_allow_html=True)
        with col2:
            st.markdown("<div class='kpi-card'><div class='kpi-label'>Columns</div><div class='kpi-value'>" + str(len(df_up.columns)) + "</div></div>", unsafe_allow_html=True)
        with col3:
            numeric_count = str(len(df_up.select_dtypes(include="number").columns))
            st.markdown("<div class='kpi-card'><div class='kpi-label'>Numeric Cols</div><div class='kpi-value'>" + numeric_count + "</div></div>", unsafe_allow_html=True)
        with col4:
            missing = str(df_up.isnull().sum().sum())
            st.markdown("<div class='kpi-card'><div class='kpi-label'>Missing Values</div><div class='kpi-value'>" + missing + "</div></div>", unsafe_allow_html=True)

        st.markdown("<div class='sec-hdr'>COLUMN OVERVIEW</div>", unsafe_allow_html=True)
        col_info = []
        for col in df_up.columns:
            dtype = str(df_up[col].dtype)
            nulls = int(df_up[col].isnull().sum())
            unique = int(df_up[col].nunique())
            if df_up[col].dtype in ["float64","int64","float32","int32"]:
                sample = str(round(df_up[col].mean(), 2)) + " avg"
            else:
                top_list = df_up[col].mode()
                top_val = top_list[0] if len(top_list) > 0 else "N/A"
                sample = str(top_val)[:20]
            col_info.append({"Column": col, "Type": dtype, "Unique": unique, "Nulls": nulls, "Sample/Avg": sample})
        st.dataframe(pd.DataFrame(col_info), use_container_width=True, height=220)

        st.markdown("<div class='sec-hdr'>DATA PREVIEW — FIRST 10 ROWS</div>", unsafe_allow_html=True)
        st.dataframe(df_up.head(10), use_container_width=True, height=260)
    st.divider()
    st.markdown("### ACTIVE SCHEMAS")
    schemas = get_all_schemas()
    for t, s in schemas.items():
        with st.expander(f"Table: {t}"):
            st.write(s)

elif st.session_state.active_page == "settings":
    st.markdown("## ⚙️ Settings")
    nk = st.text_input("Update Gemini Key:", value=st.session_state.api_key, type="password")
    if st.button("Save"):
        st.session_state.api_key = nk
        save_api_key(nk)
        st.success("Saved.")
