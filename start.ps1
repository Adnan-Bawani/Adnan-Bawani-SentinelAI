Write-Host "===============================================================================" -ForegroundColor Cyan
Write-Host "SENTINELAI: AUTONOMOUS PREDICTIVE CYBER DEFENSE PLATFORM" -ForegroundColor Green
Write-Host "===============================================================================" -ForegroundColor Cyan

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

if (Test-Path "$ScriptDir\venv\Scripts\python.exe") {
    & "$ScriptDir\venv\Scripts\python.exe" "$ScriptDir\run_platform.py"
} else {
    Write-Host "[ERROR] Virtual environment not found at .\venv" -ForegroundColor Red
}
