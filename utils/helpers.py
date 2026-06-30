"""
helpers.py
Shared helper functions: directory setup, CSS theming, file validation,
and small reusable utilities used throughout the app.
"""

import os
import base64
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ALLOWED_IMAGE_TYPES = ["jpg", "jpeg", "png", "bmp", "webp"]
ALLOWED_VIDEO_TYPES = ["mp4", "avi", "mov", "mkv"]


def ensure_directories():
    """Create all required runtime directories if missing."""
    for folder in ["uploads", "outputs", "reports", "database", "models",
                    "dataset/sample_images", "assets/screenshots"]:
        os.makedirs(os.path.join(BASE_DIR, folder), exist_ok=True)


def get_base64_image(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def validate_file_extension(filename: str, allowed_types: list) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in allowed_types


def load_css(theme: str = "Dark"):
    """Inject the dashboard's custom CSS (blue + purple gradient theme)."""
    if theme == "Light":
        bg = "#f5f6fb"
        card_bg = "#ffffff"
        text_color = "#1f2230"
        sidebar_bg = "linear-gradient(180deg,#6366f1,#8b5cf6)"
    else:
        bg = "#0f1020"
        card_bg = "#181a2e"
        text_color = "#f1f1f8"
        sidebar_bg = "linear-gradient(180deg,#1e1b4b,#4c1d95)"

    css = f"""
    <style>
    .stApp {{
        background-color: {bg};
        color: {text_color};
    }}
    section[data-testid="stSidebar"] {{
        background: {sidebar_bg};
    }}
    section[data-testid="stSidebar"] * {{
        color: #ffffff !important;
    }}
    .hero-banner {{
        background: linear-gradient(135deg, #4338ca, #7c3aed, #2563eb);
        padding: 2.2rem 2rem;
        border-radius: 18px;
        text-align: center;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 30px rgba(76, 29, 149, 0.35);
    }}
    .hero-banner h1 {{
        font-size: 2.1rem;
        margin-bottom: 0.3rem;
    }}
    .hero-banner p {{
        font-size: 1.05rem;
        opacity: 0.9;
    }}
    div[data-testid="stMetric"] {{
        background: {card_bg};
        border: 1px solid rgba(124, 58, 237, 0.35);
        padding: 1rem;
        border-radius: 14px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.15);
    }}
    .stButton>button {{
        background: linear-gradient(135deg, #4f46e5, #7c3aed);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.55rem 1.4rem;
        font-weight: 600;
        transition: 0.2s ease-in-out;
    }}
    .stButton>button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(124, 58, 237, 0.45);
    }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px;
    }}
    .stTabs [data-baseweb="tab"] {{
        background: {card_bg};
        border-radius: 10px 10px 0 0;
        padding: 8px 18px;
    }}
    .block-container {{
        padding-top: 2rem;
    }}
    @media (max-width: 768px) {{
        .hero-banner h1 {{ font-size: 1.4rem; }}
        .hero-banner p {{ font-size: 0.85rem; }}
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def show_loading_spinner(message: str = "Processing..."):
    return st.spinner(message)


def format_confidence(value: float) -> str:
    return f"{value * 100:.2f}%"
