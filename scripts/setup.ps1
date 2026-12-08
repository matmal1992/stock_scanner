$ErrorActionPreference = "Stop"

Write-Host "=== SETUP STARTED ===" -ForegroundColor Green

$timer = [System.Diagnostics.Stopwatch]::StartNew()

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot
$browserPath = Join-Path $projectRoot "browsers"
$resourcesPath = Join-Path $projectRoot "resources"
$nltkPath = Join-Path $resourcesPath "nltk_data"

# Python tooling
python -m pip install --upgrade pip
python -m pip install uv

# Project dependencies
python -m uv sync --all-extras

# Resource directories
New-Item -ItemType Directory -Force -Path $resourcesPath | Out-Null
New-Item -ItemType Directory -Force -Path $nltkPath | Out-Null

# Environment variables
$env:PLAYWRIGHT_BROWSERS_PATH = $browserPath
$env:NLTK_DATA = $nltkPath

# NLTK
python -m uv run python -c "import nltk; assert nltk.download('punkt_tab', download_dir=r'$nltkPath', quiet=True)"

# Playwright
python -m uv run playwright install chromium

# Git hooks
python -m uv run pre-commit install

$timer.Stop()

Write-Host ""
Write-Host "Setup finished in $($timer.Elapsed)"

