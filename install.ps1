[CmdletBinding()]
param(
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPath = Join-Path $ProjectRoot ".venv"
$Python = Join-Path $VenvPath "Scripts\python.exe"

Write-Host "Initialisation du Copilote administratif..." -ForegroundColor Cyan

if (-not (Get-Command py -ErrorAction SilentlyContinue) -and -not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python 3 est requis. Installez-le depuis https://www.python.org/downloads/windows/ puis relancez ce script."
}

if (-not (Test-Path $VenvPath)) {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3 -m venv $VenvPath
    } else {
        & python -m venv $VenvPath
    }
}

if (-not (Test-Path $Python)) {
    throw "La création de l'environnement virtuel a échoué : $Python introuvable."
}

if (-not $SkipInstall) {
    & $Python -m pip install --upgrade pip
    & $Python -m pip install -e $ProjectRoot
}

Write-Host "Installation terminée." -ForegroundColor Green
Write-Host "Pour lancer les tests : .\.venv\Scripts\python.exe -m unittest discover -s tests -v"
