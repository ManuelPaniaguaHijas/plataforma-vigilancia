# Crea el entorno del proyecto con un solo comando:
#   powershell -ExecutionPolicy Bypass -File .\setup.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv")) {
    Write-Host "Creando .venv con Python 3.11..."
    py -3.11 -m venv .venv
}

$py = ".\.venv\Scripts\python.exe"
& $py -m pip install --upgrade pip --quiet
& $py -m pip install -r requirements.txt --quiet

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Creado .env desde .env.example"
}

# Crea DATA_DIR y muestra el espacio libre
& $py -m src.config
# Pasa los tests
& $py -m pytest -q

Write-Host "Entorno listo. Para activarlo: .\.venv\Scripts\Activate.ps1"