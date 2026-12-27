$ErrorActionPreference = "Stop"

Write-Host "=== SETUP STARTED ===" -ForegroundColor Green

$timer = [System.Diagnostics.Stopwatch]::StartNew()

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot
$browserPath = Join-Path $projectRoot "browsers"

# Python tooling
python -m pip install --upgrade pip
python -m pip install uv

# Project dependencies
python -m uv sync --all-extras

# Environment variables
$env:PLAYWRIGHT_BROWSERS_PATH = $browserPath

# Playwright
python -m uv run playwright install chromium

# Git hooks
python -m uv run pre-commit install

$timer.Stop()

Write-Host ""
Write-Host "Setup finished in $($timer.Elapsed)"

