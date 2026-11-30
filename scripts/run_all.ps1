# FleetAssist: run the whole pipeline step by step in this terminal.
# Usage (from the project root, in PowerShell):   .\scripts\run_all.ps1
# Add -NoApp to stop before starting the chat app.
param([switch]$NoApp)

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$py = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "No .venv found. First run:  py -3.12 -m venv .venv ; .\.venv\Scripts\python -m pip install -r requirements.txt" -ForegroundColor Red
    exit 1
}

function Step($title) { Write-Host "`n=== $title ===" -ForegroundColor Cyan }

Step "1/4  Python and packages"
& $py --version
& $py -c "import streamlit, sentence_transformers, sklearn; print('streamlit', streamlit.__version__, '| sentence-transformers', sentence_transformers.__version__)"

Step "2/4  Build the search index (load, chunk, embed, save)"
& $py pipelines\build_index.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Step "3/4  Run the tests"
& $py -m pytest -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Step "4/4  Run the evaluation on all 36 test questions (results: data\eval\results\*local_check*)"
& $py pipelines\run_eval.py --name local_check --split all
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if (-not $NoApp) {
    Step "Starting the chat app - open http://localhost:8501 (Ctrl+C to stop)"
    & .\.venv\Scripts\streamlit.exe run app\Home.py
}
