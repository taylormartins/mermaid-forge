# Removes the per-user .mmd / .mermaid file association made by MermaidForge.
# The app itself is portable: delete MermaidForge.exe when done.
$ErrorActionPreference = "SilentlyContinue"

foreach ($ext in ".mmd", ".mermaid") {
    $key = "HKCU:\Software\Classes\$ext"
    $cur = (Get-ItemProperty -Path $key)."(default)"
    if ($cur -eq "MermaidForge.Diagram") { Remove-Item -Path $key -Recurse -Force }
}
Remove-Item -Path "HKCU:\Software\Classes\MermaidForge.Diagram" -Recurse -Force
Remove-Item -Path "$env:LOCALAPPDATA\MermaidForge\registered.v1" -Force
Write-Host "MermaidForge file associations removed."
