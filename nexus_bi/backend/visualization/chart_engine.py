"""
backend/visualization/chart_engine.py
Plotly visualization engine — 2D charts (bar, line, pie, scatter, heatmap, histogram).
All charts use a unified dark theme matching the NEXUS UI.
"""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Any


DARK_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#0f131a",
    font=dict(family="Space Grotesk, sans-serif", color="#94a3b8", size=12),
    xaxis=dict(gridcolor="#1e2840", linecolor="#1e2840", zerolinecolor="#1e2840"),
    yaxis=dict(gridcolor="#1e2840", linecolor="#1e2840", zerolinecolor="#1e2840"),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#1e2840", borderwidth=1),
    margin=dict(l=40, r=20, t=50, b=40),
)

PALETTE = ["#4f8ef7","#7c3aed","#06b6d4","#10b981","#f59e0b","#ef4444","#a78bfa","#fb923c"]


class ChartEngine:

    def render(self, config: dict, df: pd.DataFrame) -> go.Figure:
        """Dispatch to the correct chart renderer."""
        ctype = config.get("chart_type", "bar")
        renderers = {
            "bar":      self._bar,
            "line":     self._line,
            "pie":      self._pie,
            "scatter":  self._scatter,
            "heatmap":  self._heatmap,
            "histogram":self._histogram,
            "funnel":   self._funnel,
        }
        fn = renderers.get(ctype, self._bar)
        fig = fn(config, df)
        fig.update_layout(**DARK_THEME, title=dict(
            text=config.get("title",""), font=dict(size=14, color="#e2e8f0"), x=0
        ))
        return fig

    def _bar(self, cfg: dict, df: pd.DataFrame) -> go.Figure:
        x, y = cfg["x"], cfg["y"]
        if x not in df.columns or y not in df.columns:
            x, y = df.columns[0], df.columns[-1]
        fig = go.Figure(go.Bar(
            x=df[x], y=df[y],
            marker=dict(
                color=df[y],
                colorscale=[[0,"#1a2030"],[0.5,"#4f8ef7"],[1,"#7c3aed"]],
                line=dict(width=0),
            ),
            hovertemplate=f"<b>%{{x}}</b><br>{y}: %{{y:,.2f}}<extra></extra>",
        ))
        fig.update_layout(bargap=0.3)
        return fig

    def _line(self, cfg: dict, df: pd.DataFrame) -> go.Figure:
        x, y = cfg["x"], cfg["y"]
        if x not in df.columns: x = df.columns[0]
        if y not in df.columns: y = df.columns[-1]
        fig = go.Figure(go.Scatter(
            x=df[x], y=df[y], mode="lines+markers",
            line=dict(color="#4f8ef7", width=2.5),
            marker=dict(color="#4f8ef7", size=6),
            fill="tozeroy",
            fillcolor="rgba(79,142,247,0.08)",
            hovertemplate=f"<b>%{{x}}</b><br>{y}: %{{y:,.2f}}<extra></extra>",
        ))
        # Add second series if present
        y2 = cfg.get("y2")
        if y2 and y2 in df.columns:
            fig.add_trace(go.Scatter(
                x=df[x], y=df[y2], mode="lines+markers",
                line=dict(color="#10b981", width=2),
                name=y2,
            ))
        return fig

    def _pie(self, cfg: dict, df: pd.DataFrame) -> go.Figure:
        label = cfg["x"]
        value = cfg["y"]
        if label not in df.columns: label = df.columns[0]
        if value not in df.columns: value = df.columns[-1]
        fig = go.Figure(go.Pie(
            labels=df[label], values=df[value],
            marker=dict(colors=PALETTE, line=dict(color="#0a0d12", width=2)),
            hole=0.4,
            hovertemplate="<b>%{label}</b><br>%{value:,.2f}<br>%{percent}<extra></extra>",
        ))
        fig.update_layout(legend=dict(orientation="v", x=1.05))
        return fig

    def _scatter(self, cfg: dict, df: pd.DataFrame) -> go.Figure:
        nums = df.select_dtypes(include="number").columns.tolist()
        x = nums[0] if len(nums) > 0 else df.columns[0]
        y = nums[1] if len(nums) > 1 else df.columns[-1]
        text_cols = df.select_dtypes(exclude="number").columns.tolist()
        text = df[text_cols[0]] if text_cols else None
        fig = go.Figure(go.Scatter(
            x=df[x], y=df[y],
            mode="markers",
            text=text,
            marker=dict(
                color=df[y],
                colorscale=[[0,"#1a2030"],[0.5,"#4f8ef7"],[1,"#7c3aed"]],
                size=10,
                opacity=0.8,
                line=dict(width=1, color="#0a0d12"),
            ),
            hovertemplate="<b>%{text}</b><br>"+f"{x}: %{{x:,.2f}}<br>{y}: %{{y:,.2f}}<extra></extra>",
        ))
        fig.update_layout(xaxis_title=x, yaxis_title=y)
        return fig

    def _heatmap(self, cfg: dict, df: pd.DataFrame) -> go.Figure:
        # Pivot for heatmap if possible
        cols = df.columns.tolist()
        nums = df.select_dtypes(include="number").columns.tolist()
        texts = df.select_dtypes(exclude="number").columns.tolist()
        if len(texts) >= 2 and nums:
            pivot = df.pivot_table(values=nums[0], index=texts[0], columns=texts[1], aggfunc="sum").fillna(0)
            fig = go.Figure(go.Heatmap(
                z=pivot.values, x=pivot.columns.tolist(), y=pivot.index.tolist(),
                colorscale=[[0,"#0f131a"],[0.5,"#4f8ef7"],[1,"#7c3aed"]],
                hovertemplate="<b>%{y} × %{x}</b><br>Value: %{z:,.2f}<extra></extra>",
            ))
        else:
            fig = self._bar(cfg, df)
        return fig

    def _histogram(self, cfg: dict, df: pd.DataFrame) -> go.Figure:
        nums = df.select_dtypes(include="number").columns.tolist()
        col = nums[0] if nums else df.columns[-1]
        fig = go.Figure(go.Histogram(
            x=df[col], nbinsx=20,
            marker=dict(color="#4f8ef7", line=dict(color="#0a0d12", width=1)),
        ))
        fig.update_layout(xaxis_title=col, yaxis_title="Count")
        return fig

    def _funnel(self, cfg: dict, df: pd.DataFrame) -> go.Figure:
        x, y = cfg["x"], cfg["y"]
        if x not in df.columns: x = df.columns[0]
        if y not in df.columns: y = df.columns[-1]
        fig = go.Figure(go.Funnel(
            y=df[x], x=df[y],
            marker=dict(color=PALETTE[:len(df)]),
        ))
        return fig
