@echo off
ECHO ============================================
ECHO  Starting AI Object Detection System...
ECHO ============================================

IF EXIST venv\Scripts\activate.bat (
    CALL venv\Scripts\activate.bat
) ELSE (
    ECHO Virtual environment not found. Run setup.bat first.
)

streamlit run app.py

PAUSE
