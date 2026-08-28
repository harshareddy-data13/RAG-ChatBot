$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

$pythonPath = Join-Path $scriptDir ".venv\Scripts\python.exe"
if (-not (Test-Path $pythonPath)) {
    Write-Error "Virtual environment not found. Create it or activate the correct .venv folder first."
    exit 1
}

Write-Host "Starting backend with: $pythonPath -m uvicorn backend.app:app --host 127.0.0.1 --port 8000"
& $pythonPath -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
