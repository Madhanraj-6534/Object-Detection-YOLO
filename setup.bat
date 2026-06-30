@echo off
ECHO ============================================
ECHO  AI Object Detection System - Setup Script
ECHO ============================================

ECHO Checking Python installation...
python --version
IF %ERRORLEVEL% NEQ 0 (
    ECHO Python not found. Please install Python 3.10 from https://www.python.org/downloads/
    PAUSE
    EXIT /B 1
)

ECHO Creating virtual environment...
python -m venv venv

ECHO Activating virtual environment...
CALL venv\Scripts\activate.bat

ECHO Upgrading pip...
python -m pip install --upgrade pip

ECHO Installing project dependencies from requirements.txt...
pip install -r requirements.txt

ECHO Creating required folders...
IF NOT EXIST uploads MKDIR uploads
IF NOT EXIST outputs MKDIR outputs
IF NOT EXIST reports MKDIR reports
IF NOT EXIST database MKDIR database
IF NOT EXIST models MKDIR models

ECHO ============================================
ECHO  Setup Complete!
ECHO  Run "run_project.bat" to start the application.
ECHO ============================================
PAUSE
