$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$PythonExe = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $PythonExe)) {
    throw "Project virtual environment not found. Create .venv and install dependencies first."
}

Set-Location -LiteralPath $ProjectRoot
& $PythonExe -m uvicorn data_analyst_agent.api.main:app --host 127.0.0.1 --port 8000 --reload
