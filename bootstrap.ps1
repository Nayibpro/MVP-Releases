$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv")) {
    py -3.12 -m venv .venv
}

Set-ExecutionPolicy `
    -Scope Process `
    -ExecutionPolicy Bypass `
    -Force

& ".\.venv\Scripts\Activate.ps1"

python -m pip install --upgrade pip
pip install -r requirements.txt

Write-Host ""
Write-Host "MVP listo." -ForegroundColor Green
Write-Host "Ejecuta: .\run.ps1" -ForegroundColor Cyan
Write-Host (
    "En el primer inicio aparecerá el asistente de configuración."
) -ForegroundColor Yellow
