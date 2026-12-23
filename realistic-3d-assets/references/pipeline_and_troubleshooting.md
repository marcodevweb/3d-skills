# Pipeline & Troubleshooting (Lessons Learned)

Real issues encountered during production in Blender 5.2 Cycles + glTF export and their verified fixes:

## 1. Milky / Hazy Glass Doors
- **Cause:** A 2-face cube glass pane creates double-Fresnel reflection, compounded by bright emissive ceiling panels and giant interior Area lights facing the camera.
- **Fix:**
  - Use a single-pane quad (`add_sign_quad`) instead of a 2-face box.
  - Set `IOR = 1.48`, `Roughness = 0.025`, `Metallic = 0.0`, `Transmission Weight = 0.98`, `Specular IOR Level = 0.14`.
  - Route `LightPath.Is Shadow Ray` to `Transparent BSDF` so clear glass never casts dark shadows.
  - Set `ob.visible_glossy = False` on bright emissive ceiling fixtures and place slender vertical `4500 K` Area strips inside mullions with `visible_camera = False` and `visible_glossy = False`.

## 2. Clipped Labels on Lathe Bottles
- **Cause:** Mapping absolute height fraction `vf` (e.g. `0.11..0.46`) directly inside an atlas slot crops 60% of the logo.
- **Fix:** Normalize `v_loc = (vf - vf_min) / (vf_max - vf_min)` inside `add_lathe_to_bmesh`.

## 3. Stretched Price Rails & Signs
- **Cause:** Mapping an `8:1` texture with `U = 0..1` across a `163:1` shelf strip stretches digits horizontally.
- **Fix:** Repeat `U = 0..14` or `0..16` proportional to strip length, and center text inside each card using `textbbox`.

## 4. Painted Metals Looking Dark / Rusty
- **Cause:** Multiplying a rusty `Diffuse` scan over bright green/yellow/silver ACM paint darkens and muddies the color under `AgX`.
- **Fix:** Use `clean_painted_metal()`: keep a calibrated solid `Base Color` and plug in **only** `Roughness` (remapped via `ShaderNodeMapRange`) and `Normal` micro-detail from `metal_plate_02`.

## 5. Blender 5.2 Newly Created Material Nodes
- Always set `mat.use_nodes = True` and explicitly create `ShaderNodeOutputMaterial` + `ShaderNodeBsdfPrincipled` instead of assuming `.nodes.get("Principled BSDF")` is non-None.

## 6. Storage Deduplication
- When exporting `master`, `modules`, and `game_ready` with `GLTF_SEPARATE`, identical 4K PNG textures duplicate across folders. Use SHA-256-verified NTFS hardlinks to deduplicate losslessly with zero broken glTF URIs.
