"""
backend/agents/chart_selector_agent.py
Accurate chart selection based on BOTH question keywords AND DataFrame shape.
"""
import pandas as pd # type: ignore


class ChartSelectorAgent:
    def select(self, question: str, df: pd.DataFrame) -> str:
        """
        4-Layer Elite Chart Selection.
        """
        if df is None or df.empty: return "bar"
        q = question.lower()
        cols = df.columns.tolist()
        nums = df.select_dtypes(include="number").columns.tolist()
        cats = df.select_dtypes(exclude="number").columns.tolist()
        has_date = any("date" in str(c).lower() or "time" in str(c).lower() or "month" in str(c).lower() for c in cols)

        # Layer 1: Explicit Request
        request_map = {
            "donut": ["donut"],
            "pie": ["pie", "share", "proportion"],
            "bar": ["bar", "column"],
            "grouped_bar": ["grouped", "side by side", "compare multiple"],
            "stacked_bar": ["stacked"],
            "line": ["line", "trend", "over time", "monthly", "weekly"],
            "area": ["area"],
            "scatter": ["scatter", "correlation"],
            "bubble": ["bubble"],
            "heatmap": ["heatmap", "matrix", "cross"],
            "treemap": ["treemap", "hierarchy", "breakdown"],
            "funnel": ["funnel", "pipeline", "stages", "conversion"],
            "histogram": ["histogram", "distribution"],
            "box": ["box plot", "quartile", "spread"],
            "3d_scatter": ["3d", "three dimension"]
        }
        for c_type, keywords in request_map.items():
            if any(k in q for k in keywords):
                return c_type

        # Layer 2: Shape
        if has_date:
            if len(nums) >= 2: return "area"
            return "line"
        
        if len(cats) == 1 and len(nums) == 1:
            if len(df) <= 8: return "donut"
            return "bar"
        
        if len(cats) == 1 and len(nums) >= 2:
            return "grouped_bar"
        
        if len(cats) >= 2 and len(nums) >= 1:
            return "treemap"
        
        if len(nums) == 2: return "scatter"
        if len(nums) == 3: return "bubble"
        if len(nums) == 1 and not cats: return "histogram"

        # Layer 3: Keywords
        if any(k in q for k in ["compare", "vs", "against", "difference"]): return "grouped_bar"
        if any(k in q for k in ["trend", "over", "growth", "decline", "increase"]): return "line"
        if any(k in q for k in ["top", "ranking", "best", "worst", "highest", "lowest"]): return "bar"
        if any(k in q for k in ["breakdown", "drill"]): return "treemap"

        return "bar"

    def build_config(self, chart_type: str, df: pd.DataFrame, question: str) -> dict:
        """
        Build robust axis configuration.
        """
        if df is None or df.empty:
            return {"x": None, "y": None, "y2": None, "z": None}

        cols = df.columns.tolist()
        num_cols = df.select_dtypes(include="number").columns.tolist()
        text_cols = df.select_dtypes(exclude="number").columns.tolist()
        
        date_axis = next((c for c in cols if any(k in str(c).lower() for k in ["date", "month", "year", "time", "period"])), None)
        
        x = date_axis if date_axis and chart_type in ["line", "area"] else (text_cols[0] if text_cols else cols[0])
        y = num_cols[0] if num_cols else (cols[-1] if len(cols)>1 else cols[0])
        y2 = num_cols[1] if len(num_cols) > 1 else None
        z  = num_cols[2] if len(num_cols) > 2 else y2

        return {
            "type": chart_type,
            "x": x,
            "y": y,
            "y2": y2,
            "z": z,
            "label": text_cols[0] if text_cols else x
        }
