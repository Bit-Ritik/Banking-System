# Banking System - Start Backend and Frontend
# Run this script from the banking-system folder

param(
    [switch]$Help,
    [switch]$NoOpen
)

if ($Help) {
    Write-Host "Usage: .\start.ps1 [OPTIONS]"
    Write-Host ""
    Write-Host "Options:"
    Write-Host "  -NoOpen   Don't automatically open the browser"
    Write-Host "  -Help     Show this help message"
    exit
}

Write-Host ""
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  Banking System - Starting Backend & Frontend" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host ""

# Get the directory where this script is located
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Check if backend exists
if (!(Test-Path "$scriptDir\backend")) {
    Write-Host "Error: Backend folder not found!" -ForegroundColor Red
    exit 1
}

if (!(Test-Path "$scriptDir\frontend")) {
    Write-Host "Error: Frontend folder not found!" -ForegroundColor Red
    exit 1
}

# Start Backend
Write-Host "Starting Backend on port 5000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$scriptDir\backend'; python run.py" -WindowStyle Normal -PassThru | Out-Null

# Wait for backend to start
Write-Host "Waiting for backend to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Start Frontend
Write-Host "Starting Frontend on port 3000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$scriptDir\frontend'; npm start" -WindowStyle Normal -PassThru | Out-Null

Write-Host ""
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  ✓ Backend:  http://localhost:5000" -ForegroundColor Green
Write-Host "  ✓ Frontend: http://localhost:3000" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Waiting for servers to start (30 seconds)..." -ForegroundColor Yellow
Write-Host ""

# Wait for servers to start
Start-Sleep -Seconds 30

# Open browser
if (!$NoOpen) {
    Write-Host "Opening browser..." -ForegroundColor Cyan
    Start-Process http://localhost:3000
}

Write-Host ""
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  ✓ System running! Check your browser." -ForegroundColor Green
Write-Host "  ✓ Close both terminal windows to stop." -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host ""
