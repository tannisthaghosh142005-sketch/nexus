"""
backend/agents/insight_agent.py
LLM-powered insight generation using Gemini SDK
"""

import os
import re
import pandas as pd # type: ignore
import google.generativeai as genai # type: ignore
from dotenv import load_dotenv # type: ignore

load_dotenv()


INSIGHT_PROMPT = """
You are a senior business analyst reviewing a dataset result.

Generate exactly 5 concise business insights.

QUESTION ASKED: {question}
CHART TYPE: {chart_type}

DATA SUMMARY
------------
{data_summary}

STRICT RULES
------------
1. Each insight must be 1–2 sentences.
2. Use ONLY numbers present in the data summary.
3. Do NOT invent values.
4. Focus on:
   - top performer
   - growth or decline
   - anomaly
   - business risk
   - business opportunity
5. Start each insight with an emoji and bold keyword.
6. Return ONLY a numbered list.

FORMAT
1. ...
2. ...
3. ...
4. ...
5. ...
"""


class InsightAgent:

    def __init__(self):

        api_key = os.getenv("GOOGLE_API_KEY")

        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(
                model_name="gemini-1.5-flash"
            )
        else:
            self.model = None

    # -----------------------------
    # LLM CALL
    # -----------------------------
    def _call_llm(self, prompt: str) -> str:

        if not self.model:
            return "ERROR: Google AI Model not initialized (missing API key)"

        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.3,
                    "max_output_tokens": 512,
                },
            )
            if hasattr(response, "text") and response.text:
                return response.text

            if response.candidates:
                return response.candidates[0].content.parts[0].text

            return ""

        except Exception as e:
            return f"ERROR: {str(e)}"

    # -----------------------------
    # MAIN INSIGHT FUNCTION
    # -----------------------------
    def generate(self, question: str, df: pd.DataFrame, chart_type: str) -> list[str]:

        if df is None or df.empty:
            return [
                "⚠️ **No Data** Dataset returned no rows, preventing insight generation.",
                "📉 **Missing Information** The query produced an empty dataset.",
                "🔍 **Data Check Needed** Verify filters or query conditions.",
                "⚡ **Opportunity** Expand dataset or remove restrictive filters.",
                "🛠 **Action** Re-run query with broader parameters.",
            ]

        summary = self._summarize(df)

        prompt = INSIGHT_PROMPT.format(
            question=question,
            chart_type=chart_type,
            data_summary=summary
        )

        if not self.model:
            return [
                "⚠️ **Mock Insight** Top product performance is stable.",
                "📈 **Mock Insight** Significant growth in Northern region.",
                "🔍 **Mock Insight** Opportunity to optimize inventory.",
                "⚡ **Mock Insight** Customer retention remains high.",
                "🛠 **Mock Insight** Suggest expanding into new categories.",
            ]

        raw_output = self._call_llm(prompt)

        insights = self._parse(raw_output)

        if len(insights) < 5:
            insights += ["⚠️ **Insight Generation Issue** Model returned incomplete insights."]

        return insights[:5] # type: ignore

    # -----------------------------
    # DATAFRAME SUMMARY
    # -----------------------------
    @staticmethod
    def _summarize(df: pd.DataFrame) -> str:

        lines = []

        lines.append(f"Columns: {', '.join(df.columns)}")
        lines.append(f"Total Rows: {len(df)}")

        numeric_df = df.select_dtypes(include="number")

        if not numeric_df.empty:

            lines.append("\nNUMERIC STATISTICS")

            for col in numeric_df.columns[:5]: # type: ignore

                lines.append(
                    f"{col}: "
                    f"sum={numeric_df[col].sum():.2f}, "
                    f"mean={numeric_df[col].mean():.2f}, "
                    f"min={numeric_df[col].min():.2f}, "
                    f"max={numeric_df[col].max():.2f}"
                )

        categorical = df.select_dtypes(include=["object", "category"])

        if not categorical.empty:

            lines.append("\nTOP CATEGORIES")

            for col in categorical.columns[:3]: # type: ignore

                top_vals = df[col].value_counts().head(3)

                for idx, val in top_vals.items():
                    lines.append(f"{col}: {idx} -> {val}")

        lines.append("\nTOP ROWS")

        lines.append(df.head(5).to_string(index=False))

        return "\n".join(lines)

    # -----------------------------
    # PARSE MODEL OUTPUT
    # -----------------------------
    @staticmethod
    def _parse(raw: str) -> list[str]:

        if not raw:
            return []

        matches = re.findall(r"\d+\.\s*(.*)", raw)

        cleaned = []

        for m in matches:
            insight = m.strip()

            if insight:
                cleaned.append(insight)

        return cleaned[:5] # type: ignore