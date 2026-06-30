"""
pages/Analytics.py
Module 5 - Analytics Dashboard with total detections, most detected object,
detection trends, and Plotly charts.
"""

import os
import sys
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.analytics import (
    get_total_detections, get_most_detected_object, get_unique_classes,
    get_class_distribution, get_detection_trend, get_confidence_stats,
    get_source_type_distribution,
)
from utils.helpers import load_css, ensure_directories

st.set_page_config(page_title="Analytics | YOLOv8", page_icon="📊", layout="wide")
ensure_directories()

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

load_css(st.session_state.theme)

st.markdown(
    """
    <div class="hero-banner">
        <h1>📊 Analytics Dashboard</h1>
        <p>Visual insights into all object detection activity</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3, col4 = st.columns(4)
conf_stats = get_confidence_stats()
with col1:
    st.metric("Total Detections", get_total_detections())
with col2:
    st.metric("Most Detected Object", get_most_detected_object())
with col3:
    st.metric("Unique Classes", get_unique_classes())
with col4:
    st.metric("Average Confidence", f"{conf_stats['average'] * 100:.1f}%")

st.markdown("---")

class_df = get_class_distribution()

if class_df.empty:
    st.info("No detections recorded yet. Run a detection in Image, Video, or Webcam module first.")
else:
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Trends", "🥧 Class Distribution", "📊 Source Breakdown", "🎯 Confidence"])

    with tab1:
        freq_label = st.selectbox("Group by", ["Daily", "Hourly", "Monthly"], index=0)
        freq_map = {"Daily": "D", "Hourly": "H", "Monthly": "ME"}
        trend_df = get_detection_trend(freq_map[freq_label])
        fig = px.line(
            trend_df, x="period", y="count", markers=True,
            title="Detection Trend Over Time",
            color_discrete_sequence=["#7c3aed"],
        )
        fig.update_layout(template="plotly_dark" if st.session_state.theme == "Dark" else "plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        col_a, col_b = st.columns(2)
        with col_a:
            fig_pie = px.pie(
                class_df.head(10), names="object_name", values="count",
                title="Top 10 Detected Object Classes",
                color_discrete_sequence=px.colors.sequential.Purples_r,
                hole=0.4,
            )
            fig_pie.update_layout(template="plotly_dark" if st.session_state.theme == "Dark" else "plotly_white")
            st.plotly_chart(fig_pie, use_container_width=True)
        with col_b:
            fig_bar = px.bar(
                class_df.head(15), x="object_name", y="count",
                title="Detection Count by Object",
                color="count",
                color_continuous_scale="Purp",
            )
            fig_bar.update_layout(template="plotly_dark" if st.session_state.theme == "Dark" else "plotly_white")
            st.plotly_chart(fig_bar, use_container_width=True)

    with tab3:
        source_df = get_source_type_distribution()
        fig_source = px.bar(
            source_df, x="source_type", y="count", color="source_type",
            title="Detections by Source Type (Image / Video / Webcam)",
            color_discrete_sequence=["#4f46e5", "#7c3aed", "#2563eb"],
        )
        fig_source.update_layout(template="plotly_dark" if st.session_state.theme == "Dark" else "plotly_white")
        st.plotly_chart(fig_source, use_container_width=True)

    with tab4:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=conf_stats["average"] * 100,
            title={"text": "Average Confidence Score (%)"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#7c3aed"},
                "steps": [
                    {"range": [0, 50], "color": "#ede9fe"},
                    {"range": [50, 80], "color": "#c4b5fd"},
                    {"range": [80, 100], "color": "#7c3aed"},
                ],
            },
        ))
        fig_gauge.update_layout(template="plotly_dark" if st.session_state.theme == "Dark" else "plotly_white")
        st.plotly_chart(fig_gauge, use_container_width=True)
        c1, c2, c3 = st.columns(3)
        c1.metric("Min Confidence", f"{conf_stats['min']*100:.1f}%")
        c2.metric("Avg Confidence", f"{conf_stats['average']*100:.1f}%")
        c3.metric("Max Confidence", f"{conf_stats['max']*100:.1f}%")

    st.markdown("---")
    st.subheader("📋 Class Distribution Table")
    st.dataframe(class_df, use_container_width=True, hide_index=True)
