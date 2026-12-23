# Kaggle GPU Notes — Hunyuan3D-2mini (Tesla T4 16 GB)

- **Tested environment:** `2 × NVIDIA Tesla T4` (`14.9 GB` VRAM/GPU, Compute Capability `7.5`), Python `3.11`, `torch==2.6.0+cu124`, CUDA `12.4`.
- **Measured benchmarks (`shape-only`, FP16):**
  - `posto_br_aux_prop` (seed `77`): `191,590` verts / `383,176` tris, load `57.3 s`, gen `35.7 s`, total `225.1 s`, peak VRAM `4.19 GB`.
  - `posto_br_hero_pump_ai` (seed `2026`): `159,143` verts / `318,414` tris, load `60.4 s`, gen `36.3 s`, total `232.0 s`, peak VRAM `4.19 GB`.
- **Limitations:**
  - Outputs **dense shape-only** GLB meshes with **no UV maps or PBR textures**.
  - For hard-surface architecture, fuel pumps, coolers, bottles, and cans, procedural `bpy`/`bmesh` modeling gives far cleaner topology, exact metric scale, and crisp UVs.
- **Rules:**
  - Never run LLMs on Kaggle.
  - Never store API tokens or credentials inside the skill directory.
  - Check `kaggle quota` before submitting GPU runs.
