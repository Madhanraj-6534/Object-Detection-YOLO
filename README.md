# 🎯 AI-Powered Real-Time Object Detection System using YOLOv8

A complete, production-ready final year project: a professional Streamlit dashboard for real-time object detection using **YOLOv8** (Ultralytics), **OpenCV**, and **PyTorch**, with SQLite-backed history, analytics, and PDF reporting.

![Python](https://img.shields.io/badge/python-3.10-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.37-red) ![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-purple)

---

## ✨ Features

| Module | Description |
|---|---|
| 🖼️ **Image Detection** | Upload an image, detect multiple objects, view bounding boxes & confidence scores, download result |
| 🎬 **Video Detection** | Upload a video, frame-by-frame detection, download processed video |
| 📷 **Webcam Detection** | Live real-time detection with Start/Stop and FPS counter (local use) |
| 🗂️ **Detection History** | All detections saved to SQLite with search & filter |
| 📊 **Analytics Dashboard** | Total detections, most detected object, trends, Plotly charts |
| 📄 **Report Generation** | Downloadable PDF report (image + objects + confidence + timestamp) |
| ⚙️ **Settings** | Confidence threshold slider, model selection, light/dark theme |

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **Backend:** Python 3.10
- **AI/ML:** YOLOv8 (Ultralytics)
- **Computer Vision:** OpenCV
- **Deep Learning:** PyTorch
- **Database:** SQLite
- **Charts:** Plotly
- **Reports:** FPDF2
- **Deployment:** Docker / Streamlit Cloud / Render

## 📁 Project Structure

```
Object_Detection_YOLO/
│
├── app.py                     # Main Streamlit entry point
├── requirements.txt           # Python dependencies
├── runtime.txt                # Python version pin
├── README.md
├── setup.bat                  # Windows setup script
├── run_project.bat            # Windows run script
│
├── models/                    # YOLOv8 weights (.pt)
├── dataset/sample_images/     # Sample images for quick testing
├── uploads/                   # Temp uploaded files
├── outputs/                   # Annotated images/videos
├── reports/                   # Generated PDF reports
├── database/detections.db     # SQLite database
│
├── utils/
│   ├── detector.py             # YOLOv8 inference wrapper
│   ├── database.py             # SQLite CRUD operations
│   ├── report_generator.py     # PDF report builder
│   ├── analytics.py            # Aggregation/statistics
│   └── helpers.py              # CSS theming, validation helpers
│
├── pages/
│   ├── Image_Detection.py
│   ├── Video_Detection.py
│   ├── Webcam_Detection.py
│   ├── Analytics.py
│   ├── History.py
│   └── Settings.py
│
├── assets/
│   ├── logo.png
│   └── screenshots/
│
├── documentation/
│   ├── Project_Report.docx
│   ├── SRS.pdf
│   ├── PPT.pptx
│   ├── UML_Diagrams/UseCase_Diagram.png
│   ├── Architecture_Diagram.png
│   ├── ER_Diagram.png
│   └── User_Manual.pdf
│
└── deployment/
    ├── Dockerfile
    ├── render.yaml
    └── streamlit_config/config.toml
```

## 🚀 Quick Start (Local)

### Option A — Windows (one-click)
```
1. Extract the ZIP
2. Double-click setup.bat   (installs Python deps into a venv)
3. Double-click run_project.bat
4. Browser opens automatically at http://localhost:8501
```

### Option B — Manual (Windows / macOS / Linux)
```bash
# 1. Create a virtual environment (Python 3.10 recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The app will be available at **http://localhost:8501**

> ℹ️ On first run, if `models/yolov8n.pt` is not present, Ultralytics will automatically download it (requires internet). For fully offline use, place `yolov8n.pt` manually inside `models/`.

## ☁️ Deployment

### Streamlit Cloud
1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io), connect your repo.
3. Set the main file path to `app.py`.
4. Deploy — `requirements.txt` and `runtime.txt` are auto-detected.

### Render
1. Push this repository to GitHub.
2. Create a new **Web Service** on [Render](https://render.com) using `deployment/render.yaml` (Blueprint deploy) or manually point it to `deployment/Dockerfile`.
3. Render will build the Docker image and expose port `8501`.

### Docker (any host)
```bash
docker build -t yolov8-object-detection -f deployment/Dockerfile .
docker run -p 8501:8501 yolov8-object-detection
```

## 🗄️ Database Schema

Table `detections`:

| Column | Type | Description |
|---|---|---|
| id | INTEGER (PK) | Auto-increment primary key |
| date_time | TEXT | Timestamp of detection |
| source_type | TEXT | Image / Video / Webcam |
| object_name | TEXT | Detected class label |
| confidence | REAL | Confidence score (0–1) |
| image_path | TEXT | Path to annotated image/video |
| model_used | TEXT | YOLOv8 model variant used |

## 📸 Notes on Webcam Detection

Webcam access requires a **local machine camera**. Cloud platforms (Streamlit Cloud, Render) do not expose physical webcams to server processes, so the Webcam Detection module should be used when running the app locally via `streamlit run app.py`.

## 📚 Documentation

Full project documentation is available in the `documentation/` folder:
- `Project_Report.docx` — Complete project report
- `SRS.pdf` — Software Requirements Specification
- `PPT.pptx` — Presentation slides
- `Architecture_Diagram.png`, `ER_Diagram.png`, `UML_Diagrams/` — Diagrams
- `User_Manual.pdf` — End-user manual

## 📄 License

This project is provided for academic/educational purposes as a final year project deliverable.

---
Built with ❤️ using Streamlit, YOLOv8, OpenCV, and PyTorch.
