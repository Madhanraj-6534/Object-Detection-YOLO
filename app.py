"""
AI-Powered Real-Time Object Detection System using YOLOv8
Main Streamlit Application Entry Point
"""

import os
import sys
import streamlit as st

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.database import init_db
from utils.helpers import load_css, get_base64_image, ensure_directories

st.set_page_config(
    page_title="AI Object Detection System | YOLOv8",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

ensure_directories()
init_db()

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"
if "confidence_threshold" not in st.session_state:
    st.session_state.confidence_threshold = 0.45
if "selected_model" not in st.session_state:
    st.session_state.selected_model = "yolov8n.pt"

load_css(st.session_state.theme)

with st.sidebar:
    logo_path = os.path.join("assets", "logo.png")
    if os.path.exists(logo_path):
        st.image(logo_path, use_container_width=True)
    st.markdown(
        "<h2 style='text-align:center;'>🎯 YOLOv8 Detection</h2>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown(
        """
        ### Navigation
        Use the pages menu above (or sidebar links) to access:
        - 🖼️ Image Detection
        - 🎬 Video Detection
        - 📷 Webcam Detection
        - 📊 Analytics
        - 🗂️ History
        - ⚙️ Settings
        """
    )
    st.markdown("---")
    st.caption("Built with Streamlit + YOLOv8 + PyTorch")

st.markdown(
    """
    <div class="hero-banner">
        <h1>🎯 AI-Powered Real-Time Object Detection System</h1>
        <p>Powered by YOLOv8 · Ultralytics · OpenCV · PyTorch</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3, col4 = st.columns(4)
from utils.analytics import get_total_detections, get_most_detected_object, get_today_detections, get_unique_classes

with col1:
    st.metric("Total Detections", get_total_detections())
with col2:
    st.metric("Most Detected Object", get_most_detected_object())
with col3:
    st.metric("Detections Today", get_today_detections())
with col4:
    st.metric("Unique Classes Found", get_unique_classes())

st.markdown("---")

st.markdown(
    """
    ## Welcome 👋

    This is a complete **AI-Powered Real-Time Object Detection System** built using
    **YOLOv8** (You Only Look Once - version 8) from Ultralytics. The system allows you to:

    | Module | Description |
    |---|---|
    | 🖼️ **Image Detection** | Upload an image and detect objects with bounding boxes & confidence scores |
    | 🎬 **Video Detection** | Upload a video and process every frame for object detection |
    | 📷 **Webcam Detection** | Real-time live detection using your webcam with FPS counter |
    | 📊 **Analytics** | Visual dashboards showing detection trends and statistics |
    | 🗂️ **History** | Browse, search and filter all past detections stored in SQLite |
    | ⚙️ **Settings** | Configure confidence threshold, model selection and theme |

    ### Get Started
    Select a module from the **sidebar navigation** (top-left arrow `>` to expand) to begin.
    """
)

st.info("💡 Tip: Adjust detection confidence threshold and model from the **Settings** page.")
