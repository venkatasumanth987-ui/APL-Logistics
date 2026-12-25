@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto dependencies
for %%V in (3.12 3.13 3.11) do (
  py -%%V -V >nul 2>&1
  if not errorlevel 1 (
    py -%%V -m venv .venv
    if exist ".venv\Scripts\python.exe" goto dependencies
  )
)
python -m venv .venv
if errorlevel 1 goto problem
:dependencies
".venv\Scripts\python.exe" -c "import streamlit,plotly,pandas,numpy;assert streamlit.__version__=='1.52.2'" >nul 2>&1
if not errorlevel 1 goto launch
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto problem
:launch
".venv\Scripts\python.exe" -m streamlit run app.py --server.address localhost --server.headless false
if errorlevel 1 goto problem
exit /b 0
:problem
echo Setup failed. Check Python 3.12 and internet access, then see README.md.
pause
exit /b 1
