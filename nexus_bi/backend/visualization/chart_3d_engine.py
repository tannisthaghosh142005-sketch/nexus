"""
backend/visualization/chart_3d_engine.py
3D Plotly charts — scatter3d, surface, bubble3d.
Called when chart_type == '3d_scatter' or '3d_surface'.
"""
import plotly.graph_objects as go # type: ignore
import pandas as pd # type: ignore

DARK_THEME_3D = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    scene=dict(
        bgcolor="#0f131a",
        xaxis=dict(backgroundcolor="#0f131a", gridcolor="#1e2840", # type: ignore
                   showbackground=True, zerolinecolor="#1e2840"), # type: ignore
        yaxis=dict(backgroundcolor="#0f131a", gridcolor="#1e2840", # type: ignore
                   showbackground=True, zerolinecolor="#1e2840"), # type: ignore
        zaxis=dict(backgroundcolor="#0f131a", gridcolor="#1e2840", # type: ignore
                   showbackground=True, zerolinecolor="#1e2840"), # type: ignore
    ),
    font=dict(family="Space Grotesk, sans-serif", color="#94a3b8", size=11), # type: ignore
    margin=dict(l=0, r=0, t=40, b=0),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
)


class Chart3DEngine:

    def render(self, config: dict, df: pd.DataFrame) -> go.Figure:
        ctype = config.get("chart_type", "3d_scatter")
        if ctype == "3d_surface":
            return self._surface(config, df)
        return self._scatter3d(config, df)

    def _scatter3d(self, cfg: dict, df: pd.DataFrame) -> go.Figure:
        nums = df.select_dtypes(include="number").columns.tolist()
        texts = df.select_dtypes(exclude="number").columns.tolist()

        x_col = nums[0] if len(nums) > 0 else df.columns[0]
        y_col = nums[1] if len(nums) > 1 else df.columns[1]
        z_col = nums[2] if len(nums) > 2 else df.columns[-1]
        text  = df[texts[0]].astype(str) if texts else None

        fig = go.Figure(go.Scatter3d(
            x=df[x_col], y=df[y_col], z=df[z_col],
            mode="markers",
            text=text,
            marker=dict(
                size=8,
                color=df[z_col],
                colorscale=[[0,"#1a2030"],[0.4,"#4f8ef7"],[0.7,"#7c3aed"],[1,"#06b6d4"]],
                opacity=0.9,
                line=dict(width=0.5, color="#0a0d12"), # type: ignore
                showscale=True,
                colorbar=dict(tickfont=dict(color="#94a3b8")),
            ),
            hovertemplate=(
                f"<b>%{{text}}</b><br>"
                f"{x_col}: %{{x:,.2f}}<br>"
                f"{y_col}: %{{y:,.2f}}<br>"
                f"{z_col}: %{{z:,.2f}}<extra></extra>"
            ),
        ))
        fig.update_layout(
            **DARK_THEME_3D,
            title=dict(text=cfg.get("title",""), font=dict(size=13, color="#e2e8f0"), x=0), # type: ignore
        )
        fig.update_layout(scene=dict(
            xaxis_title=x_col, yaxis_title=y_col, zaxis_title=z_col
        ))
        return fig

    def _surface(self, cfg: dict, df: pd.DataFrame) -> go.Figure:
        """Render a 3D surface from a pivoted DataFrame."""
        nums = df.select_dtypes(include="number").columns.tolist()
        texts = df.select_dtypes(exclude="number").columns.tolist()

        if len(texts) >= 2 and nums:
            pivot = df.pivot_table(
                values=nums[0], index=texts[0], columns=texts[1], aggfunc="sum"
            ).fillna(0)
            fig = go.Figure(go.Surface(
                z=pivot.values,
                x=list(range(len(pivot.columns))),
                y=list(range(len(pivot.index))),
                colorscale=[[0,"#0f131a"],[0.5,"#4f8ef7"],[1,"#7c3aed"]],
                opacity=0.9,
            ))
        else:
            # Fallback to scatter3d
            return self._scatter3d(cfg, df)

        fig.update_layout(
            **DARK_THEME_3D,
            title=dict(text=cfg.get("title",""), font=dict(size=13, color="#e2e8f0")), # type: ignore
        )
        return fig
