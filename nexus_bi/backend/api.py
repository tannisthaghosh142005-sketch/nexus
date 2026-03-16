"""
backend/api.py

FastAPI REST API orchestrating the BI agent pipeline.

Pipeline:
Natural Language → SQL → Execute → Chart → Insights
"""

from fastapi import FastAPI, UploadFile, File, HTTPException # type: ignore
from fastapi.middleware.cors import CORSMiddleware # type: ignore
from pydantic import BaseModel # type: ignore
import pandas as pd # type: ignore
import time
import io

from .database import DatabaseManager # type: ignore
from .agents.text_to_sql_agent import TextToSQLAgent # type: ignore
from .agents.chart_selector_agent import ChartSelectorAgent # type: ignore
from .agents.insight_agent import InsightAgent # type: ignore
from .utils.schema_utils import SchemaUtils # type: ignore
from .utils.query_executor import QueryExecutor # type: ignore


# --------------------------------------------------
# APP INITIALIZATION
# --------------------------------------------------

app = FastAPI(
    title="NEXUS BI API",
    version="1.0.0",
    description="Conversational Business Intelligence API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# AGENT INITIALIZATION
# --------------------------------------------------

db_manager = DatabaseManager()
sql_agent = TextToSQLAgent()
chart_agent = ChartSelectorAgent()
insight_agent = InsightAgent()
schema_utils = SchemaUtils()
executor = QueryExecutor()


# --------------------------------------------------
# REQUEST / RESPONSE MODELS
# --------------------------------------------------

class QueryRequest(BaseModel):
    question: str
    table_name: str = "sales_data"


class QueryResponse(BaseModel):
    success: bool
    question: str
    sql: str
    data: list
    columns: list
    chart_type: str
    chart_config: dict
    insights: list[str]
    execution_time: float
    row_count: int
    error: str = ""


# --------------------------------------------------
# BASIC ENDPOINTS
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "status": "NEXUS BI API running",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "pipeline": [
            "text_to_sql",
            "query_execution",
            "chart_selection",
            "insight_generation"
        ]
    }


# --------------------------------------------------
# MAIN QUERY PIPELINE
# --------------------------------------------------

@app.post("/query", response_model=QueryResponse)
async def run_query(req: QueryRequest):

    start = time.time()

    try:

        # 1️⃣ Retrieve schema (RAG grounding)
        schema = schema_utils.get_schema(
            db_manager.db_path,
            req.table_name
        )

        if not schema:
            raise HTTPException(
                status_code=400,
                detail=f"Table '{req.table_name}' not found."
            )

        # 2️⃣ Natural language → SQL
        sql = sql_agent.generate(req.question, schema)

        # 3️⃣ SQL validation
        executor.validate(sql)

        # 4️⃣ Execute query
        df = executor.run(sql, db_manager.db_path)

        # Limit returned rows for API safety
        if len(df) > 5000:
            df = df.head(5000)

        # 5️⃣ Chart selection
        chart_type = chart_agent.select(req.question, df)

        chart_config = chart_agent.build_config(
            chart_type,
            df,
            req.question
        )

        # 6️⃣ Insight generation
        insights = insight_agent.generate(
            req.question,
            df,
            chart_type
        )

        return QueryResponse( # type: ignore
            success=True, # type: ignore
            question=req.question, # type: ignore
            sql=sql, # type: ignore
            data=df.to_dict("records"), # type: ignore
            columns=list(df.columns), # type: ignore
            chart_type=chart_type, # type: ignore
            chart_config=chart_config, # type: ignore
            insights=insights, # type: ignore
            execution_time=round(time.time() - start, 3), # type: ignore
            row_count=len(df) # type: ignore
        )

    except Exception as e:

        return QueryResponse( # type: ignore
            success=False, # type: ignore
            question=req.question, # type: ignore
            sql="", # type: ignore
            data=[], # type: ignore
            columns=[], # type: ignore
            chart_type="none", # type: ignore
            chart_config={}, # type: ignore
            insights=[], # type: ignore
            execution_time=round(time.time() - start, 3), # type: ignore
            row_count=0, # type: ignore
            error=str(e) # type: ignore
        )


# --------------------------------------------------
# CSV UPLOAD
# --------------------------------------------------

@app.post("/upload")
async def upload_csv(file: UploadFile = File(...)):

    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported."
        )

    contents = await file.read()

    try:
        df = pd.read_csv(
            io.StringIO(contents.decode("utf-8"))
        )
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid CSV format."
        )

    if len(df) == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded CSV is empty."
        )

    # Sanitize table name
    table_name = (
        file.filename
        .replace(".csv", "")
        .replace(" ", "_")
        .lower()
    )

    db_manager.store_dataframe(df, table_name)

    schema = schema_utils.get_schema(
        db_manager.db_path,
        table_name
    )

    return {
        "success": True,
        "table_name": table_name,
        "rows": len(df),
        "columns": list(df.columns),
        "schema": schema
    }


# --------------------------------------------------
# DATABASE EXPLORATION
# --------------------------------------------------

@app.get("/tables")
def list_tables():
    return {
        "tables": db_manager.list_tables()
    }


@app.get("/schema/{table_name}")
def get_schema(table_name: str):

    schema = schema_utils.get_schema(
        db_manager.db_path,
        table_name
    )

    if not schema:
        raise HTTPException(
            status_code=404,
            detail=f"Table '{table_name}' not found."
        )

    return {
        "table_name": table_name,
        "schema": schema
    }
