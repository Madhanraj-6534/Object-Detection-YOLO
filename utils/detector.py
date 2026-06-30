"""
detector.py
Core YOLOv8 detection wrapper used across all modules
(Image, Video, Webcam detection).
"""

import os
import time
import cv2
import numpy as np
from ultralytics import YOLO

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")

_loaded_models = {}


def get_model_path(model_name: str = "yolov8n.pt") -> str:
    """Return local path to a model, downloading default weights via ultralytics if absent."""
    local_path = os.path.join(MODEL_DIR, model_name)
    return local_path if os.path.exists(local_path) else model_name


def load_model(model_name: str = "yolov8n.pt") -> YOLO:
    """Load (and cache) a YOLOv8 model by name."""
    if model_name not in _loaded_models:
        path = get_model_path(model_name)
        _loaded_models[model_name] = YOLO(path)
    return _loaded_models[model_name]


def detect_objects(image: np.ndarray, model_name: str = "yolov8n.pt", conf_threshold: float = 0.45):
    """
    Run YOLOv8 detection on a single BGR image (numpy array).

    Returns:
        annotated_image (np.ndarray): image with bounding boxes drawn
        detections (list[dict]): list of {label, confidence, box}
    """
    model = load_model(model_name)
    results = model.predict(image, conf=conf_threshold, verbose=False)
    result = results[0]

    detections = []
    annotated_image = image.copy()

    for box in result.boxes:
        cls_id = int(box.cls[0])
        label = model.names[cls_id]
        confidence = float(box.conf[0])
        x1, y1, x2, y2 = map(int, box.xyxy[0])

        detections.append({
            "label": label,
            "confidence": round(confidence, 4),
            "box": [x1, y1, x2, y2],
        })

        color = _color_for_class(cls_id)
        cv2.rectangle(annotated_image, (x1, y1), (x2, y2), color, 2)
        text = f"{label} {confidence:.2f}"
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(annotated_image, (x1, y1 - th - 10), (x1 + tw + 6, y1), color, -1)
        cv2.putText(annotated_image, text, (x1 + 3, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    return annotated_image, detections


def _color_for_class(cls_id: int):
    """Deterministic color per class id (BGR)."""
    np.random.seed(cls_id + 42)
    color = np.random.randint(50, 255, size=3).tolist()
    return tuple(color)


def process_video(input_path: str, output_path: str, model_name: str = "yolov8n.pt",
                   conf_threshold: float = 0.45, progress_callback=None):
    """
    Process an entire video file frame-by-frame with YOLOv8 detection,
    writing the annotated result to output_path (mp4).

    Returns: list of all detections aggregated across frames.
    """
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise ValueError("Could not open video file.")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    all_detections = []
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        annotated, detections = detect_objects(frame, model_name, conf_threshold)
        all_detections.extend(detections)
        writer.write(annotated)
        frame_idx += 1
        if progress_callback:
            progress_callback(min(frame_idx / total_frames, 1.0))

    cap.release()
    writer.release()
    return all_detections


class FPSCounter:
    """Simple FPS counter for webcam detection loop."""

    def __init__(self, smoothing: float = 0.9):
        self._last_time = time.time()
        self._fps = 0.0
        self._smoothing = smoothing

    def tick(self) -> float:
        now = time.time()
        elapsed = now - self._last_time
        self._last_time = now
        if elapsed > 0:
            instant_fps = 1.0 / elapsed
            self._fps = (self._smoothing * self._fps) + ((1 - self._smoothing) * instant_fps)
        return round(self._fps, 1)
