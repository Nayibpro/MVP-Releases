$ErrorActionPreference = "Stop"

Set-ExecutionPolicy `
    -Scope Process `
    -ExecutionPolicy Bypass `
    -Force

& ".\.venv\Scripts\Activate.ps1"

python -m pip install --upgrade pyinstaller

pyinstaller `
    --noconfirm `
    --clean `
    --windowed `
    --name "MVP" `
    --icon "app\resources\icons\mvp.ico" `
    --add-data "app\ui\styles\theme.qss;app\ui\styles" `
    --add-data "app\resources\icons\mvp.png;app\resources\icons" `
    --add-data "app\resources\icons\mvp.ico;app\resources\icons" `
    --add-data "app\resources\icons\mvp.svg;app\resources\icons" `
    --collect-all "supabase" `
    --collect-all "postgrest" `
    --collect-all "realtime" `
    --collect-all "storage3" `
    --collect-all "gotrue" `
    --collect-all "keyring" `
    --hidden-import "keyring.backends.Windows" `
    main.py

Write-Host ""
Write-Host (
    "EXE creado en dist\MVP\MVP.exe"
) -ForegroundColor Green

Write-Host (
    "La configuración se creará en %APPDATA%\MVP."
) -ForegroundColor Cyan
