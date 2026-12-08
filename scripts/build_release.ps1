# Build EXE

$ErrorActionPreference = "Stop"

$timer = [System.Diagnostics.Stopwatch]::StartNew()

Write-Host "=== RELEASE BUILD START ===" -ForegroundColor Green

# # Czyszczenie builda
# if (Test-Path build/release) {
#     Write-Host "Cleaning build directory..." -ForegroundColor Yellow
#     Remove-Item -Recurse -Force build/release/* -ErrorAction SilentlyContinue
# }

# # Sprawdzenie czy browsers istnieją
# if (-Not (Test-Path "browsers")) {
#     Write-Host "ERROR: 'browsers' directory not found!" -ForegroundColor Red
#     Write-Host "Run Setup Environment first." -ForegroundColor Red
#     exit 1
# }

# # Sprawdzenie czy resources istnieją
# if (-Not (Test-Path "resources")) {
#     Write-Host "ERROR: 'resources' directory not found!" -ForegroundColor Red
#     Write-Host "Run Setup Environment first." -ForegroundColor Red
#     exit 1
# }

Write-Host "Building Stock Scanner..." -ForegroundColor Cyan

python -m uv run pyinstaller `
    --onedir `
    --noconsole `
    --name stock_scanner `
    --add-data "$browserPath;browsers" `
    --add-data "$resourcesPath;resources" `
    --add-data "$projectRoot/assets;assets" `
    --distpath build/release/dist `
    --workpath build/release/work `
    --specpath build/release/spec `
    src/main.py

Write-Host "Building Watchdog..." -ForegroundColor Cyan

python -m uv run pyinstaller `
    --onedir `
    --console `
    --name watchdog `
    --paths "$projectRoot/src" `
    --distpath build/release/dist `
    --workpath build/release/work `
    --specpath build/release/spec `
    src/watchdog.py

$timer.Stop()

Write-Host "=== BUILD RELEASE FINISHED ===" -ForegroundColor Green
Write-Host "Time: $($timer.Elapsed)" -ForegroundColor Green