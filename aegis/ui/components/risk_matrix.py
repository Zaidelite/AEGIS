"""Streamlit risk matrix component."""

import streamlit as st
from aegis.output.charts import create_risk_heatmap


def render_risk_matrix_component():
    """Render Plotly risk heatmap grid in Streamlit."""
    fig = create_risk_heatmap()
    st.plotly_chart(fig, use_container_width=True)
