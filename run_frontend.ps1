$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

# Run the React (Vite) frontend. Requires Node.js and npm to be installed.
$frontendDir = Join-Path $scriptDir "frontend"
if (-not (Test-Path (Join-Path $frontendDir "package.json"))) {
    Write-Error "Frontend not found. Ensure the React frontend exists in the frontend/ folder."
    exit 1
}

Write-Host "Installing frontend dependencies (npm install)"
Push-Location $frontendDir
try {
    npm install
    Write-Host "Starting Vite dev server (npm run dev)"
    npm run dev
} finally {
    Pop-Location
}
