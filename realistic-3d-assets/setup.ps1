param(
    [switch]$InstallCodex
)
$ErrorActionPreference = "Stop"
$SkillRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "Checking Python..."
python --version
python -m pip install -r (Join-Path $SkillRoot "requirements.txt") --quiet

Write-Host "Checking Blender..."
$blender = Get-Command blender -ErrorAction SilentlyContinue
if (-not $blender) {
    $cand = Get-ChildItem "C:\Program Files\Blender Foundation" -Filter "blender.exe" -Recurse -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
    if ($cand) {
        Write-Host "Found Blender: $($cand.FullName)"
    } else {
        Write-Warning "Blender not found in PATH or Program Files. Install Blender 4.2+/5.2 LTS."
    }
} else {
    Write-Host "Found Blender in PATH: $($blender.Source)"
}

if ($InstallCodex) {
    $dest = Join-Path $env:USERPROFILE ".codex\skills\realistic-3d-assets"
    if (-not (Test-Path (Split-Path $dest -Parent))) {
        New-Item -ItemType Directory -Path (Split-Path $dest -Parent) -Force | Out-Null
    }
    if (Test-Path $dest) {
        Remove-Item $dest -Recurse -Force
    }
    Copy-Item -Path $SkillRoot -Destination $dest -Recurse -Force
    Write-Host "Installed skill to: $dest"
}
Write-Host "Setup complete."
