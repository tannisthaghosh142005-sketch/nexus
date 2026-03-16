# ⚡ NEXUS — AI Business Intelligence Platform

> Natural language → SQL → Interactive 3D Dashboard · Powered by Gemini AI + LangChain

---

## 🏗️ Architecture

```
User Prompt
    ↓
Intent Detection Agent (Gemini)
    ↓
Schema Retrieval (RAG / SQLite PRAGMA)
    ↓
Text-to-SQL Agent (LangChain + Gemini 1.5 Flash)
    ↓
SQL Validator (blocklist: DROP/DELETE/ALTER...)
    ↓
Database Execution (SQLite / pandas)
    ↓
Chart Selection Agent (keyword + heuristic rules)
    ↓
Visualization Engine (Plotly 2D + 3D)
    ↓
Insight Generation Agent (Gemini)
    ↓
Dashboard Renderer (Streamlit)
```

---

## 🚀 Quick Start (Windows PowerShell)

### 1. Clone / create the project

```powershell
cd C:\Users\YourName\Projects
# (copy the nexus_bi folder here)
cd nexus_bi
```

### 2. Create a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Set your Gemini API key

Create a `.env` file in the project root:

```
GOOGLE_API_KEY=your_gemini_api_key_here
```

Get your free API key at: https://aistudio.google.com/app/apikey

### 5. Run the dashboard

```powershell
streamlit run app.py
```

Open your browser to: **http://localhost:8501**

---

## 📁 Project Structure

```
nexus_bi/
├── app.py                          # Entry point
├── requirements.txt
├── .env                            # Your API keys (don't commit!)
├── README.md
│
├── backend/
│   ├── api.py                      # FastAPI REST API
│   ├── database.py                 # SQLite manager + seeder
│   │
│   ├── agents/
│   │   ├── text_to_sql_agent.py    # LangChain + Gemini SQL gen
│   │   ├── chart_selector_agent.py # Auto chart type selection
│   │   └── insight_agent.py        # AI-generated insights
│   │
│   ├── visualization/
│   │   ├── chart_engine.py         # Plotly 2D charts
│   │   └── chart_3d_engine.py      # Plotly 3D charts
│   │
│   └── utils/
│       ├── schema_utils.py         # Schema extraction (RAG)
│       └── query_executor.py       # Safe SQL executor
│
├── frontend/
│   └── dashboard.py                # Streamlit UI
│
└── data/
    └── nexus.db                    # Auto-created SQLite database
```

---

## 🔌 Optional: Run FastAPI backend separately

```powershell
uvicorn backend.api:app --reload --port 8000
```

API docs: http://localhost:8000/docs

---

## 💡 Example Queries

| Complexity | Query |
|---|---|
| Simple | "Show total revenue by region" |
| Medium | "Monthly sales trend for Q3 2024 broken down by category" |
| Complex | "Compare revenue vs units sold across all products — show as 3D scatter" |
| Follow-up | "Now filter that to the North region only" |

---

## 🧩 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Backend API | FastAPI |
| Database | SQLite |
| LLM | Google Gemini 1.5 Flash |
| AI Framework | LangChain |
| Visualization | Plotly (2D + 3D) |
| Language | Python 3.11+ |

---

## ⚠️ Troubleshooting

**`GOOGLE_API_KEY not set`** → Create `.env` file with your key.

**`ModuleNotFoundError`** → Run `pip install -r requirements.txt` again.

**PowerShell execution policy error** →
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Port already in use** →
```powershell
streamlit run app.py --server.port 8502
```
