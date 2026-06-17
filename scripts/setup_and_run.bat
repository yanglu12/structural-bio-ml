@echo off
cd /d "%~dp0.."
if not exist .venv python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -q --upgrade pip
python -m pip install -q -e ".[dev]"
python -m pytest tests/ -q
echo.
echo Quick start:
echo   sbml pipeline run -c config/benchmark.example.yaml
echo   python scripts/run_pipeline.py -c config/benchmark.example.yaml
