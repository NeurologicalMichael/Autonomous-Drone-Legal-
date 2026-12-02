# Build a double-clickable Windows application in dist\Drone Vision.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
python scripts/create_icon.py
python -m PyInstaller --noconfirm --clean --windowed --name "Drone Vision" --icon "assets/drone_vision.ico" --add-data "config.yaml;." --add-data "assets;assets" --collect-all ultralytics app.py
Write-Host "Built: $root\dist\Drone Vision\Drone Vision.exe"
