"""
analytics.py
Aggregation helpers used by the Analytics dashboard and home page metrics.
"""

import pandas as pd
from datetime import datetime
from utils.database import fetch_all_detections


def _to_dataframe() -> pd.DataFrame:
    data = fetch_all_detections()
    if not data:
        return pd.DataFrame(columns=["id", "date_time", "source_type", "object_name",
                                      "confidence", "image_path", "model_used"])
    df = pd.DataFrame(data)
    df["date_time"] = pd.to_datetime(df["date_time"])
    return df


def get_total_detections() -> int:
    return len(fetch_all_detections())


def get_most_detected_object() -> str:
    df = _to_dataframe()
    if df.empty:
        return "N/A"
    return df["object_name"].value_counts().idxmax()


def get_today_detections() -> int:
    df = _to_dataframe()
    if df.empty:
        return 0
    today = datetime.now().date()
    return int((df["date_time"].dt.date == today).sum())


def get_unique_classes() -> int:
    df = _to_dataframe()
    if df.empty:
        return 0
    return int(df["object_name"].nunique())


def get_class_distribution() -> pd.DataFrame:
    df = _to_dataframe()
    if df.empty:
        return pd.DataFrame(columns=["object_name", "count"])
    return df["object_name"].value_counts().reset_index().rename(
        columns={"index": "object_name", "object_name": "count"}
    ) if pd.__version__ < "2.0" else (
        df["object_name"].value_counts().rename_axis("object_name").reset_index(name="count")
    )


def get_detection_trend(freq: str = "D") -> pd.DataFrame:
    """Detections grouped over time. freq: 'D' day, 'H' hour, 'M' month."""
    df = _to_dataframe()
    if df.empty:
        return pd.DataFrame(columns=["period", "count"])
    grouped = df.set_index("date_time").resample(freq).size().reset_index(name="count")
    grouped = grouped.rename(columns={"date_time": "period"})
    return grouped


def get_confidence_stats() -> dict:
    df = _to_dataframe()
    if df.empty:
        return {"average": 0, "max": 0, "min": 0}
    return {
        "average": round(df["confidence"].mean(), 3),
        "max": round(df["confidence"].max(), 3),
        "min": round(df["confidence"].min(), 3),
    }


def get_source_type_distribution() -> pd.DataFrame:
    df = _to_dataframe()
    if df.empty:
        return pd.DataFrame(columns=["source_type", "count"])
    return df["source_type"].value_counts().rename_axis("source_type").reset_index(name="count")
