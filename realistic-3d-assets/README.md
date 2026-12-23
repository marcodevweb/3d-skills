# realistic-3d-assets

Portable, Codex-compatible Agent Skill for procedural 3D modeling, PBR material authoring, texture generation, Cycles headless rendering, visual QA, LOD/UCX optimization, and multi-format export (`BLEND`, `GLB`, `GLTF`, `OBJ`, `FBX`).

## Requirements
- **Blender** 4.2+ / 5.2 LTS
- **Python** 3.10+ (`numpy`, `opencv-python`, `Pillow`, `requests`, `kaggle`)
- Optional: NVIDIA GPU with OptiX/CUDA for faster Cycles rendering (`OPENIMAGEDENOISE` supported)

## Install in Codex (User Scope)
```powershell
.\setup.ps1 -InstallCodex
```
Or copy the entire `realistic-3d-assets` folder to:
```text
%USERPROFILE%\.codex\skills\realistic-3d-assets
```

## Example Usage Prompts in Codex
- *"Use $realistic-3d-assets to create a realistic 400ml water bottle from this reference image."*
- *"Create a Game Ready fuel pump with LOD0-LOD3, UCX collision, and glTF export."*
- *"Generate a 2K seamless PBR material and an industrial pressure tank prop for DirectX 12."*

## Run Built-in Validation Tests
```powershell
.\tests\run_all_tests.ps1
```
Generates and exports 3 standalone assets inside `_test_output/`:
1. `water_bottle_400ml` (lathe, clear PET, water core, ribbed cap, 360° seamless label)
2. `fuel_pump_hframe` (hard-surface beveled H-frame, LCD glass, 3D keypad, Bézier hose, nozzle)
3. `industrial_pressure_tank` (new industrial prop: steel tank, hemispherical domes, flanged collar, pressure gauge, valve wheel, steel skid frame)

## Updating on Another Machine
1. Unzip `realistic-3d-assets.zip`.
2. Run `.\setup.ps1 -InstallCodex`.
3. Restart or start a new Codex session so the skill is discovered automatically.
