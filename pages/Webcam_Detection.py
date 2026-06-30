"""
pages/Webcam_Detection.py
Module 3 - Real-time live webcam object detection with Start/Stop
controls and an FPS counter.
"""

import os
import sys
import cv2
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.detector import detect_objects, FPSCounter
from utils.database import insert_detections_bulk
from utils.helpers import load_css, ensure_directories

st.set_page_config(page_title="Webcam Detection | YOLOv8", page_icon="📷", layout="wide")
ensure_directories()

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"
if "confidence_threshold" not in st.session_state:
    st.session_state.confidence_threshold = 0.45
if "selected_model" not in st.session_state:
    st.session_state.selected_model = "yolov8n.pt"
if "webcam_running" not in st.session_state:
    st.session_state.webcam_running = False

load_css(st.session_state.theme)

st.markdown(
    """
    <div class="hero-banner">
        <h1>📷 Live Webcam Object Detection</h1>
        <p>Real-time YOLOv8 detection from your webcam with live FPS tracking</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.warning(
    "⚠️ Webcam access requires running this app **locally** (Streamlit Cloud / Render do not expose "
    "server-side cameras). Use `streamlit run app.py` on your machine for this module."
)

conf = st.session_state.confidence_threshold
model_name = st.session_state.selected_model

col1, col2 = st.columns([1, 3])
with col1:
    cam_index = st.number_input("Camera Index", min_value=0, max_value=5, value=0, step=1)
    start_btn = st.button("▶️ Start Webcam", use_container_width=True, disabled=st.session_state.webcam_running)
    stop_btn = st.button("⏹️ Stop Webcam", use_container_width=True, disabled=not st.session_state.webcam_running)
    fps_placeholder = st.empty()
    detection_count_placeholder = st.empty()

with col2:
    frame_placeholder = st.empty()

if start_btn:
    st.session_state.webcam_running = True
if stop_btn:
    st.session_state.webcam_running = False

if st.session_state.webcam_running:
    cap = cv2.VideoCapture(int(cam_index))
    fps_counter = FPSCounter()
    detection_total = 0

    if not cap.isOpened():
        st.error("❌ Could not access the webcam. Check the camera index or permissions.")
        st.session_state.webcam_running = False
    else:
        while st.session_state.webcam_running:
            ret, frame = cap.read()
            if not ret:
                st.error("❌ Failed to read frame from webcam.")
                break

            annotated_frame, detections = detect_objects(frame, model_name, conf)
            fps = fps_counter.tick()
            detection_total += len(detections)

            cv2.putText(annotated_frame, f"FPS: {fps}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

            frame_placeholder.image(
                cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB),
                channels="RGB",
                use_container_width=True,
            )
            fps_placeholder.metric("FPS", fps)
            detection_count_placeholder.metric("Objects Detected (session)", detection_total)

            if detections:
                insert_detections_bulk("Webcam", detections, image_path=None, model_used=model_name)

            # Re-check the stop button state each loop iteration
            if not st.session_state.get("webcam_running", False):
                break

        cap.release()
else:
    st.info("Click **Start Webcam** to begin live detection.")
