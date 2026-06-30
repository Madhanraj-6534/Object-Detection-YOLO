"""
pages/Settings.py
Module 7 - Settings: confidence threshold slider, model selection,
and light/dark theme switch.
"""

import os
import sys
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.helpers import load_css, ensure_directories
from utils.database import clear_all_history

st.set_page_config(page_title="Settings | YOLOv8", page_icon="⚙️", layout="wide")
ensure_directories()

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"
if "confidence_threshold" not in st.session_state:
    st.session_state.confidence_threshold = 0.45
if "selected_model" not in st.session_state:
    st.session_state.selected_model = "yolov8n.pt"

load_css(st.session_state.theme)

st.markdown(
    """
    <div class="hero-banner">
        <h1>⚙️ Settings</h1>
        <p>Configure detection behavior, model and appearance</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.subheader("🎯 Detection Settings")
new_conf = st.slider(
    "Confidence Threshold",
    min_value=0.05, max_value=0.95,
    value=st.session_state.confidence_threshold, step=0.05,
    help="Objects detected below this confidence score will be ignored.",
)
st.session_state.confidence_threshold = new_conf
st.caption(f"Current threshold: **{new_conf * 100:.0f}%**")

st.markdown("---")
st.subheader("🧠 Model Selection")
model_options = {
    "YOLOv8n (Nano - Fastest)": "yolov8n.pt",
    "YOLOv8s (Small - Balanced)": "yolov8s.pt",
    "YOLOv8m (Medium - Accurate)": "yolov8m.pt",
}
selected_label = st.selectbox(
    "Select YOLOv8 model variant",
    list(model_options.keys()),
    index=0,
)
st.session_state.selected_model = model_options[selected_label]
st.info(
    "ℹ️ Nano (`yolov8n.pt`) is bundled by default for fast CPU inference. "
    "Larger variants (`s`, `m`) offer higher accuracy but will be auto-downloaded "
    "by Ultralytics on first use and require more compute."
)

st.markdown("---")
st.subheader("🎨 Appearance")
theme_choice = st.radio("Theme", ["Dark", "Light"], index=0 if st.session_state.theme == "Dark" else 1, horizontal=True)
if theme_choice != st.session_state.theme:
    st.session_state.theme = theme_choice
    st.rerun()

st.markdown("---")
st.subheader("🗄️ Database Management")
col1, col2 = st.columns(2)
with col1:
    st.caption("Database location: `database/detections.db`")
with col2:
    if st.button("🗑️ Clear All Detection History", use_container_width=True):
        clear_all_history()
        st.success("✅ All detection history cleared.")

st.markdown("---")
st.subheader("ℹ️ About")
st.markdown(
    """
    **AI-Powered Real-Time Object Detection System using YOLOv8**

    - Frontend: Streamlit
    - AI/ML: YOLOv8 (Ultralytics)
    - Computer Vision: OpenCV
    - Deep Learning: PyTorch
    - Database: SQLite
    - Version: 1.0.0
    """
)
