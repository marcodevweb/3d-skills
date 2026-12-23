$ErrorActionPreference = "Stop"
$SkillRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$OutDir = Join-Path $SkillRoot "_test_output"
New-Item -ItemType Directory -Path $OutDir -Force | Out-Null

# Locate Blender
$Blender = (Get-Command blender -ErrorAction SilentlyContinue).Source
if (-not $Blender) {
    $Blender = (Get-ChildItem "C:\Program Files\Blender Foundation" -Filter "blender.exe" -Recurse | Sort-Object FullName -Descending | Select-Object -First 1).FullName
}
if (-not $Blender) { throw "Blender not found!" }

# 1. Pre-generate water bottle label & condensation normal map with Python (no Blender needed)
$WaterTex = Join-Path $OutDir "water_bottle_400ml\textures"
New-Item -ItemType Directory -Path $WaterTex -Force | Out-Null
$pyCode = @"
import sys
sys.path.insert(0, r'$SkillRoot')
from scripts.textures.labels_and_signs import generate_seamless_bottle_label
from scripts.textures.normal_maps import generate_condensation_normal
generate_seamless_bottle_label(r'$WaterTex\label_400ml.png')
generate_condensation_normal(r'$WaterTex\condensation_normal.png')
print('TEX_OK')
"@
python -c $pyCode
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 2. Run all 3 standalone Blender tests
foreach ($script in @("build_water_bottle.py", "build_fuel_pump.py", "build_industrial_tank.py")) {
    Write-Host "=== RUNNING $script ==="
    & $Blender --background --python-exit-code 1 --python (Join-Path $SkillRoot "examples\$script") -- "$OutDir"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
Write-Host "ALL_3_SKILL_TESTS_PASSED"
