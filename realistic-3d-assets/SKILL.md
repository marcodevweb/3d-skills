---
name: realistic-3d-assets
description: >
  End-to-end procedural 3D asset creation, PBR material authoring, texture generation,
  Cycles headless rendering, visual QA, LOD/UCX game-ready optimization, and multi-format
  export (BLEND, GLB, GLTF, OBJ, FBX) using Blender Python (bpy/bmesh), NumPy, OpenCV,
  Pillow, Poly Haven CC0 scans, and optional Kaggle GPU Hunyuan3D-2mini reconstruction.
  Use when asked to create a 3D object from reference images, build realistic game props
  or architecture, generate 1K-4K PBR materials/textures, improve realism of a model,
  create a Game Ready asset bundle, or run optional Kaggle 3D reconstruction.
---

# Realistic 3D Assets

Build production-quality, physically accurate, game-ready 3D assets directly with code — never stop at giving generic modeling advice.

## Mandatory Workflow

1. **Analyze references**: inspect provided images for parts, real-world dimensions (meters), silhouette profiles, surface materials, and details not visible in the photo (infer symmetrically or by domain standards).
2. **Choose the right technique**:
   - Hard-surface / architectural / commercial props → procedural `bpy`/`bmesh` (`scripts/modeling/primitives.py`) with physical bevels, hollow shells, and Bézier hoses/cables.
   - Bottles, cans, turned vessels → `lathe` profiles (`add_lathe`) with separated outer shell, inner liquid, wrap label, and ribbed cap.
   - Soft pouches / packages → grid shells deformed mathematically (`add_grid_shell`).
   - Organic or highly complex silhouettes (optional) → Kaggle GPU `Hunyuan3D-2mini` (*shape-only*) via `scripts/kaggle/hunyuan_job.py`, then re-topologize/decimate and UV/texture locally.
3. **Prepare textures & PBR maps**:
   - Prefer real CC0 photogrammetry scans from Poly Haven (`scripts/textures/polyhaven_fetch.py`) for asphalt, concrete, plaster, metal, wood, soil, and corrugated surfaces.
   - Generate crisp 2D labels, displays, and price rails with Pillow + NumPy (`scripts/textures/labels_and_signs.py`), using periodic sine waves (`sin(2π·k·x/W)`) for seamless 360° wraps.
   - Generate tangent-space normal maps (condensation droplets, foil crinkle, height→normal) via Sobel in `scripts/textures/normal_maps.py`.
   - Distinguish native resolution (1K/2K/4K/8K) from upscaled textures.
4. **Author physical PBR shaders** (`scripts/materials/pbr_library.py`):
   - Painted/clean metals: use **Roughness + Normal** micro-detail without multiplying rusty `Diffuse` over bright colors (`clean_painted_metal`).
   - Clear glass/PET: single-pane quads (avoid double-Fresnel boxes), `IOR 1.47–1.52`, `Roughness 0.02–0.05`, `Specular IOR Level ~0.14`, and `LightPath.Is Shadow Ray → Transparent BSDF`.
   - Clear liquids: `IOR 1.333`, `Roughness 0.01`, `Transmission Weight 0.985`, transparent shadow ray.
   - Hide bright emissive ceiling meshes from glossy reflections when shooting glass displays (`ob.visible_glossy = False`).
5. **Render & Visual QA** (`scripts/rendering/cycles_qa.py`):
   - Always render headlessly with Blender Cycles (`OPTIX` / `CUDA` + `OPENIMAGEDENOISE`, `AgX`).
   - Generate multi-view / studio turnaround / close-up / clay / wireframe renders as needed.
   - Open and inspect rendered images, compare against references, fix geometry/UV/material bugs, and re-render. Never declare an asset done solely because the script exited with code 0.
6. **Optimize & Export** (`scripts/optimization/game_ready.py`, `scripts/exporters/export_bundle.py`):
   - Generate `LOD0..LOD3` (preserving `LOD0` full quality) and simple `UCX_*` collision proxies.
   - Target `GTX 1650` (`4 GB` VRAM) for game-ready exports (`1K/2K` packed textures, clean draw-call batching).
   - Export `BLEND`, `GLTF_SEPARATE` / `GLB`, `OBJ`, and `FBX` (when supported) with `metadata.json`.

## Module Map

- `scripts/modeling/primitives.py` — `bmesh`/`bpy` builders: beveled boxes, cylinders, Bézier hoses, lathe profiles, deformed grid shells, collection helpers.
- `scripts/geometry/uv_and_mesh.py` — metric `box_uv`, smooth shading, normal recalculation, mesh statistics.
- `scripts/textures/normal_maps.py` — procedural condensation droplets, foil crinkle, Sobel height-to-normal generator.
- `scripts/textures/labels_and_signs.py` — seamless 360° bottle wrap label builder, price rail strip, digital display helper.
- `scripts/textures/polyhaven_fetch.py` — CC0 PBR downloader (`1k`/`2k`/`4k`) from Poly Haven public API.
- `scripts/materials/pbr_library.py` — Principled BSDF PBR builders + physical presets (`metal`, `aluminum`, `steel`, `glass`, `pet`, `rubber`, `concrete`, `asphalt`, `wood`, `water`, `ceramic`, etc.).
- `scripts/rendering/cycles_qa.py` — headless Cycles GPU setup (`OPTIX`/`CUDA` + OIDN + `AgX`), studio rig, turnaround/multi-view/wireframe/clay renders.
- `scripts/optimization/game_ready.py` — `LOD0..LOD3` Decimate pipeline and `UCX` collision box builder.
- `scripts/exporters/export_bundle.py` — `BLEND`, `GLTF_SEPARATE`, `GLB`, `OBJ`, `FBX` exporters + `metadata.json` + glTF integrity checker.
- `scripts/kaggle/hunyuan_job.py` — optional Kaggle CLI wrapper for `Hunyuan3D-2mini` (*shape-only*, Tesla T4 16 GB, no LLMs, no credentials stored).

## Deep References

- Read [references/pipeline_and_troubleshooting.md](references/pipeline_and_troubleshooting.md) when debugging milky glass, UV clipping, plastic-looking metals, or stretched textures.
- Read [references/pbr_presets_and_physics.md](references/pbr_presets_and_physics.md) for physical IOR, roughness, metallic, and transmission targets.
- Read [references/repositories_and_licenses.md](references/repositories_and_licenses.md) for verified repos, versions, and licenses (and what is *not* yet validated).
- Read [references/kaggle_hunyuan_notes.md](references/kaggle_hunyuan_notes.md) before launching any optional Kaggle 3D reconstruction job.

## Verification Checklist

- [ ] Scripts run standalone with `--python-exit-code 1` and zero hardcoded external project paths.
- [ ] Rendered images inspected visually (proportions, labels, glass clarity, grounding, shadows).
- [ ] Exported `.gltf`/`.glb` validated (`missing_images == 0`, `missing_buffers == 0`).
- [ ] Original quality master `.blend` preserved alongside game-ready `LOD0..3` + `UCX`.
