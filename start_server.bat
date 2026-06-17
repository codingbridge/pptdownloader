@echo off
cd /d "%~dp0"

IF NOT EXIST ".venv\Scripts\activate" (
    echo Setting up virtual environment...
    python -m venv .venv
    call .venv\Scripts\activate
    pip install -r requirements.txt
) ELSE (
    call .venv\Scripts\activate
)

python app.py
