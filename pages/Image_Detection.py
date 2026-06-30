"""
pages/Image_Detection.py
Module 1 - Upload an image, run YOLOv8 detection, display bounding boxes,
confidence scores, and allow downloading the annotated image.
"""

import os
import sys
import time
import cv2
import numpy as np
from PIL import Image
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.detector import detect_objects
from utils.database import insert_detections_bulk
from utils.helpers import load_css, ensure_directories, validate_file_extension, ALLOWED_IMAGE_TYPES, format_confidence
from utils.report_generator import generate_pdf_report

st.set_page_config(page_title="Image Detection | YOLOv8", page_icon="🖼️", layout="wide")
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
        <h1>🖼️ Image Object Detection</h1>
        <p>Upload an image to detect multiple objects with bounding boxes and confidence scores</p>
    </div>
    """,
    unsafe_allow_html=True,
)

uploaded_file = st.file_uploader(
    "Upload an image (jpg, jpeg, png, bmp, webp)",
    type=ALLOWED_IMAGE_TYPES,
)

conf = st.session_state.confidence_threshold
model_name = st.session_state.selected_model

if uploaded_file is not None:
    if not validate_file_extension(uploaded_file.name, ALLOWED_IMAGE_TYPES):
        st.error("❌ Invalid file type. Please upload a valid image file.")
    else:
        try:
            file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            if image is None:
                raise ValueError("Could not decode image. The file may be corrupted.")

            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Original Image")
                st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_container_width=True)

            with st.spinner("🔍 Running YOLOv8 detection..."):
                start = time.time()
                annotated_image, detections = detect_objects(image, model_name, conf)
                elapsed = time.time() - start

            with col2:
                st.subheader("Detected Objects")
                st.image(cv2.cvtColor(annotated_image, cv2.COLOR_BGR2RGB), use_container_width=True)

            st.success(f"✅ Detection completed in {elapsed:.2f} seconds — {len(detections)} object(s) found.")

            if detections:
                st.subheader("📋 Detection Results")
                table_data = [
                    {"No.": i + 1, "Object": d["label"], "Confidence": format_confidence(d["confidence"])}
                    for i, d in enumerate(detections)
                ]
                st.dataframe(table_data, use_container_width=True, hide_index=True)
            else:
                st.warning("No objects detected. Try lowering the confidence threshold in Settings.")

            output_filename = f"detected_{int(time.time())}.jpg"
            output_path = os.path.join("outputs", output_filename)
            cv2.imwrite(output_path, annotated_image)

            if detections:
                insert_detections_bulk("Image", detections, image_path=output_path, model_used=model_name)

            col_a, col_b = st.columns(2)
            with col_a:
                with open(output_path, "rb") as f:
                    st.download_button(
                        "⬇️ Download Detected Image",
                        data=f,
                        file_name=output_filename,
                        mime="image/jpeg",
                        use_container_width=True,
                    )
            with col_b:
                if st.button("📄 Generate PDF Report", use_container_width=True):
                    with st.spinner("Generating report..."):
                        pdf_path = generate_pdf_report(output_path, detections, model_name)
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            "⬇️ Download PDF Report",
                            data=f,
                            file_name=os.path.basename(pdf_path),
                            mime="application/pdf",
                            use_container_width=True,
                        )

        except Exception as e:
            st.error(f"❌ Error processing image: {e}")
else:
    st.info("👆 Upload an image to get started.")
    sample_dir = os.path.join("dataset", "sample_images")
    if os.path.exists(sample_dir):
        samples = [f for f in os.listdir(sample_dir) if f.lower().endswith((".jpg", ".png", ".jpeg"))]
        if samples:
            st.markdown("### 📁 Or try a sample image")
            cols = st.columns(min(4, len(samples)))
            for i, s in enumerate(samples[:4]):
                with cols[i]:
                    st.image(os.path.join(sample_dir, s), caption=s, use_container_width=True)
