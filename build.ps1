# Builds dist\MermaidForge.exe (single file, no console). Run: powershell -File build.ps1
Set-Location $PSScriptRoot
python make_icon.py
python -m PyInstaller --noconfirm --onefile --noconsole --name MermaidForge --icon app.ico --add-data "web;web" app.py
Write-Host "dist\MermaidForge.exe"
