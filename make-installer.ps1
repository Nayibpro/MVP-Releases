$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Text)
    Write-Host ""
    Write-Host "==================================================" -ForegroundColor DarkCyan
    Write-Host " $Text" -ForegroundColor Cyan
    Write-Host "==================================================" -ForegroundColor DarkCyan
}

function Find-InnoCompiler {
    $candidates = @(
        "$env:ProgramFiles(x86)\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
        "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
    )

    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path $candidate)) {
            return $candidate
        }
    }

    $commands = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($commands) {
        return $commands.Source
    }

    $registryPaths = @(
        "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1",
        "HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1",
        "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1"
    )

    foreach ($registryPath in $registryPaths) {
        if (Test-Path $registryPath) {
            $location = (Get-ItemProperty $registryPath).InstallLocation
            if ($location) {
                $candidate = Join-Path $location "ISCC.exe"
                if (Test-Path $candidate) {
                    return $candidate
                }
            }
        }
    }

    return $null
}

function Ensure-Python {
    if (-not (Get-Command py.exe -ErrorAction SilentlyContinue)) {
        throw "Python Launcher (py.exe) no está instalado."
    }
}

function Ensure-InnoSetup {
    $compiler = Find-InnoCompiler
    if ($compiler) {
        return $compiler
    }

    Write-Step "Instalando Inno Setup"

    if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) {
        throw "No se encontró winget. Instala Inno Setup manualmente."
    }

    winget install `
        --id JRSoftware.InnoSetup `
        -e `
        --accept-source-agreements `
        --accept-package-agreements

    if ($LASTEXITCODE -ne 0) {
        throw "Winget no pudo instalar Inno Setup."
    }

    $compiler = Find-InnoCompiler
    if (-not $compiler) {
        throw "Inno Setup se instaló, pero no se encontró ISCC.exe."
    }

    return $compiler
}


Set-Location $PSScriptRoot

$backendFile = ".\app\core\backend_config.py"
$backendText = Get-Content $backendFile -Raw

if (
    $backendText -match 'SUPABASE_URL\s*=\s*"test1"' -or
    $backendText -match 'SUPABASE_PUBLISHABLE_KEY\s*=\s*"test2"'
) {
    throw (
        "Antes de compilar, reemplaza test1 y test2 en " +
        "app\core\backend_config.py."
    )
}

Write-Step "Verificando herramientas"
Ensure-Python
$innoCompiler = Ensure-InnoSetup

Write-Host "Inno Setup: $innoCompiler" -ForegroundColor Green

Write-Step "Preparando entorno virtual"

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

Write-Step "Compilando MVP.exe"

if (Test-Path "build") {
    Remove-Item "build" -Recurse -Force
}

if (Test-Path "dist") {
    Remove-Item "dist" -Recurse -Force
}

if (Test-Path "MVP.spec") {
    Remove-Item "MVP.spec" -Force
}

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
    --collect-all "truststore" `
    --hidden-import "keyring.backends.Windows" `
    --hidden-import "truststore" `
    main.py

$exePath = Join-Path $PSScriptRoot "dist\MVP\MVP.exe"

if (-not (Test-Path $exePath)) {
    throw "No se generó dist\MVP\MVP.exe."
}

Write-Host "Ejecutable creado: $exePath" -ForegroundColor Green

Write-Step "Compilando instalador"

if (Test-Path "installer") {
    Remove-Item "installer" -Recurse -Force
}

& $innoCompiler ".\installer.iss"

if ($LASTEXITCODE -ne 0) {
    throw "Inno Setup no pudo compilar el instalador."
}

$setupPath = Join-Path $PSScriptRoot "installer\MVP-Setup.exe"

if (-not (Test-Path $setupPath)) {
    throw "No se generó installer\MVP-Setup.exe."
}

Write-Step "Instalador terminado"

Write-Host "Archivo final:" -ForegroundColor Green
Write-Host $setupPath -ForegroundColor White
Write-Host ""
Write-Host "Puedes abrir la carpeta con:" -ForegroundColor Cyan
Write-Host "explorer.exe `"$($setupPath | Split-Path)`"" -ForegroundColor Gray

Start-Process explorer.exe -ArgumentList "/select,`"$setupPath`""
