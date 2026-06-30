"""
pages/Video_Detection.py
Module 2 - Upload a video, process every frame through YOLOv8,
display progress, and allow downloading the processed video.
"""

import os
import sys
import time
import tempfile
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.detector import process_video
from utils.database import insert_detections_bulk
from utils.helpers import load_css, ensure_directories, validate_file_extension, ALLOWED_VIDEO_TYPES, format_confidence

st.set_page_config(page_title="Video Detection | YOLOv8", page_icon="🎬", layout="wide")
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
        <h1>🎬 Video Object Detection</h1>
        <p>Upload a video for frame-by-frame YOLOv8 object detection</p>
    </div>
    """,
    unsafe_allow_html=True,
)

uploaded_video = st.file_uploader("Upload a video (mp4, avi, mov, mkv)", type=ALLOWED_VIDEO_TYPES)

conf = st.session_state.confidence_threshold
model_name = st.session_state.selected_model

if uploaded_video is not None:
    if not validate_file_extension(uploaded_video.name, ALLOWED_VIDEO_TYPES):
        st.error("❌ Invalid file type. Please upload a valid video file.")
    else:
        st.video(uploaded_video)

        if st.button("🚀 Start Video Detection", use_container_width=True):
            try:
                input_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4", dir="uploads")
                input_temp.write(uploaded_video.read())
                input_temp.close()

                output_filename = f"processed_{int(time.time())}.mp4"
                output_path = os.path.join("outputs", output_filename)

                progress_bar = st.progress(0, text="Initializing detection...")
                status_text = st.empty()

                def progress_callback(pct):
                    progress_bar.progress(pct, text=f"Processing video... {int(pct * 100)}%")

                start = time.time()
                with st.spinner("🔍 Processing video frames with YOLOv8..."):
                    detections = process_video(
                        input_temp.name, output_path, model_name, conf, progress_callback
                    )
                elapsed = time.time() - start

                progress_bar.progress(1.0, text="Done!")
                st.success(f"✅ Video processed in {elapsed:.2f} seconds — {len(detections)} total detection(s).")

                st.subheader("Processed Video")
                st.video(output_path)

                if detections:
                    insert_detections_bulk("Video", detections, image_path=output_path, model_used=model_name)
                    st.subheader("📋 Aggregate Detection Summary")
                    from collections import Counter
                    counts = Counter(d["label"] for d in detections)
                    summary = [{"Object": k, "Occurrences": v} for k, v in counts.most_common()]
                    st.dataframe(summary, use_container_width=True, hide_index=True)

                with open(output_path, "rb") as f:
                    st.download_button(
                        "⬇️ Download Processed Video",
                        data=f,
                        file_name=output_filename,
                        mime="video/mp4",
                        use_container_width=True,
                    )

                os.unlink(input_temp.name)

            except Exception as e:
                st.error(f"❌ Error processing video: {e}")
else:
    st.info("👆 Upload a video file to begin frame-by-frame detection.")
    st.warning("⚠️ Note: Video processing time depends on video length and resolution. Large videos may take a while.")
