$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$PythonExe = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $PythonExe)) {
    throw "Project virtual environment not found. Create .venv and install dependencies first."
}

Set-Location -LiteralPath $ProjectRoot
$env:DATA_ANALYST_API_URL = "http://127.0.0.1:8000"
& $PythonExe -m streamlit run src\data_analyst_agent\web\app.py
