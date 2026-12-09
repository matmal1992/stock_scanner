# Build EXE

$buildMode = $env:BUILD_MODE

if ([string]::IsNullOrWhiteSpace($buildMode)) {
    $buildMode = "RELEASE"
}

$buildMode = $buildMode.ToUpper()

if ($buildMode -notin @("DEBUG", "RELEASE")) {
    throw "Invalid BUILD_MODE: $buildMode"
}

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$browserPath = Join-Path $projectRoot "browsers"
$resourcesPath = Join-Path $projectRoot "resources"
$assetsPath = Join-Path $projectRoot "assets"

# Ustawienia zależne od trybu
if ($buildMode -eq "DEBUG") {
    $consoleMode = "--console"
    $debugArgs = @("--debug=all")
    $buildLabel = "DEBUG"
}
else {
    $consoleMode = "--noconsole"
    $debugArgs = @()
    $buildLabel = "RELEASE"
}

$timer = [System.Diagnostics.Stopwatch]::StartNew()

Write-Host "=== $buildLabel BUILD START ===" -ForegroundColor Green

# Czyszczenie builda
$buildPath = "build/$($buildLabel.ToLower())"

if (Test-Path $buildPath) {
    Write-Host "Cleaning build directory..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "$buildPath/*"
}

Write-Host "Building Stock Scanner..." -ForegroundColor Cyan

python -m uv run pyinstaller `
    --noconfirm `
    --onedir `
    $consoleMode `
    @debugArgs `
    --name stock_scanner `
    --add-data "$browserPath;browsers" `
    --add-data "$resourcesPath;resources" `
    --add-data "$assetsPath;assets" `
    --distpath $buildPath/dist `
    --workpath $buildPath/work `
    --specpath $buildPath/spec `
    src/main.py

if ($LASTEXITCODE -ne 0) {
    throw "Stock Scanner build failed!"
}

Write-Host "Building Watchdog..." -ForegroundColor Cyan

python -m uv run pyinstaller `
    --noconfirm `
    --onedir `
    --console `
    @debugArgs `
    --name watchdog `
    --paths "$projectRoot/src" `
    --distpath $buildPath/dist `
    --workpath $buildPath/work `
    --specpath b$buildPath/spec `
    src/watchdog.py

if ($LASTEXITCODE -ne 0) {
    throw "Watchdog build failed!"
}

$timer.Stop()

Write-Host "=== $buildLabel BUILD FINISHED ===" -ForegroundColor Green
Write-Host "Time: $($timer.Elapsed)" -ForegroundColor Green