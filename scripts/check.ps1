$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$PythonExe = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $PythonExe)) {
    throw "Project virtual environment not found."
}

Set-Location -LiteralPath $ProjectRoot
& $PythonExe -m pip check
& $PythonExe -m ruff check src tests
& $PythonExe -m pytest -q
