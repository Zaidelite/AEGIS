"""Plotly trade-off radar chart and risk heatmap generator."""

from typing import Dict, List, Optional
import plotly.graph_objects as go
from aegis.voting.schema import Vote


def create_radar_chart(
    speeches: Optional[Dict[str, str]] = None,
    category_weights: Optional[Dict[str, float]] = None,
) -> go.Figure:
    """Generate Plotly trade-off radar (spider) chart across bench domains based on speech evaluation."""
    weights = category_weights or {
        "cost": 0.2,
        "structural": 0.2,
        "manufacturing": 0.15,
        "maintenance": 0.15,
        "sustainability": 0.15,
        "risk": 0.15,
    }
    categories = [k for k in weights.keys() if k != "devils_advocate"]

    scores = []
    speeches_dict = speeches or {}
    for cat in categories:
        text = speeches_dict.get(cat, "").lower()
        if "fact" in text or "metric" in text or "logic" in text:
            scores.append(85.0)
        elif text:
            scores.append(70.0)
        else:
            scores.append(60.0)

    # Close the polygon loop
    r_vals = scores + [scores[0]]
    theta_vals = [c.capitalize() for c in categories] + [categories[0].capitalize()]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=r_vals,
            theta=theta_vals,
            fill="toself",
            name="Parliamentary Fact & Logic Score",
            line_color="#00CC96",
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        title="AEGIS Domain Fact & Logic Rigor Radar",
    )
    return fig



def create_risk_heatmap() -> go.Figure:
    """Generate 3x3 Risk Heatmap grid (Likelihood vs. Severity)."""
    z = [[1, 2, 3], [2, 4, 6], [3, 6, 9]]
    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=["Low", "Medium", "High"],
            y=["Low", "Medium", "High"],
            colorscale="Reds",
        )
    )
    fig.update_layout(
        title="AEGIS Risk Matrix (Likelihood vs. Severity)",
        xaxis_title="Severity",
        yaxis_title="Likelihood",
    )
    return fig
