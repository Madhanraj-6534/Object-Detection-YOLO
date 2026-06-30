"""
pages/History.py
Module 4 - Detection History: browse all saved detections (date/time,
object name, confidence, image) with search and filter capability.
"""

import os
import sys
from datetime import date, timedelta
import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.database import search_detections, delete_detection, clear_all_history
from utils.helpers import load_css, ensure_directories, format_confidence

st.set_page_config(page_title="Detection History | YOLOv8", page_icon="🗂️", layout="wide")
ensure_directories()

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

load_css(st.session_state.theme)

st.markdown(
    """
    <div class="hero-banner">
        <h1>🗂️ Detection History</h1>
        <p>Browse, search and filter all past object detections</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("🔍 Search & Filter", expanded=True):
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        keyword = st.text_input("Search object name", placeholder="e.g. person, car, dog")
    with col2:
        start_date = st.date_input("Start date", value=date.today() - timedelta(days=30))
    with col3:
        end_date = st.date_input("End date", value=date.today())
    with col4:
        min_conf = st.slider("Min confidence", 0.0, 1.0, 0.0, 0.05)

results = search_detections(
    keyword=keyword,
    start_date=str(start_date),
    end_date=str(end_date),
    min_confidence=min_conf,
)

st.markdown(f"### Found **{len(results)}** record(s)")

col_a, col_b = st.columns([3, 1])
with col_b:
    if st.button("🗑️ Clear All History", use_container_width=True):
        clear_all_history()
        st.success("History cleared.")
        st.rerun()

if results:
    table_rows = []
    for r in results:
        table_rows.append({
            "ID": r["id"],
            "Date & Time": r["date_time"],
            "Source": r["source_type"],
            "Object": r["object_name"],
            "Confidence": format_confidence(r["confidence"]),
            "Model": r["model_used"],
        })
    st.dataframe(table_rows, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("🖼️ Detection Images")
    image_records = [r for r in results if r["image_path"] and os.path.exists(r["image_path"])]
    if image_records:
        cols = st.columns(4)
        for i, r in enumerate(image_records[:20]):
            with cols[i % 4]:
                st.image(r["image_path"], caption=f"{r['object_name']} ({format_confidence(r['confidence'])})",
                          use_container_width=True)
    else:
        st.caption("No image previews available for these records.")

    st.markdown("---")
    st.subheader("🗑️ Delete a Record")
    del_id = st.number_input("Enter record ID to delete", min_value=0, step=1)
    if st.button("Delete Record"):
        if del_id:
            delete_detection(int(del_id))
            st.success(f"Record {del_id} deleted.")
            st.rerun()
else:
    st.info("No detection history found matching your filters. Run a detection to populate history.")
