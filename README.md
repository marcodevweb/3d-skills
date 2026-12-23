# 3D Skills — Realistic 3D Assets for Codex

Repositório oficial da skill portátil **`realistic-3d-assets`** compatível com **OpenAI Codex** para criação procedural de objetos 3D realistas, materiais PBR, geração de texturas, renderização Cycles headless, validação visual, otimização (`LOD0..LOD3` + `UCX`) e exportação (`BLEND`, `GLB`, `GLTF`, `OBJ`, `FBX`).

## Download rápido
- Pacote portátil pronto para instalar: [`realistic-3d-assets.zip`](./realistic-3d-assets.zip)
- Código-fonte da skill: [`realistic-3d-assets/`](./realistic-3d-assets/)

## O que está incluído
- **`SKILL.md` e `agents/openai.yaml`**: instruções e metadados no padrão oficial de Agent Skills para Codex.
- **`scripts/modeling/primitives.py`**: modelagem procedural em `bpy`/`bmesh` (`add_box` com bevel, `add_cyl`, `add_sign_quad`, `add_bezier_hose`, `add_lathe_to_bmesh`, `add_grid_shell`).
- **`scripts/geometry/uv_and_mesh.py`**: projeção `box_uv` métrica, recálculo de normais, smooth shading e estatísticas.
- **`scripts/textures/`**: normal maps procedurais via Sobel (condensação, foil crinkle), rótulos 360° sem emenda, faixas de preço e downloader CC0 da Poly Haven (`1K/2K/4K`).
- **`scripts/materials/pbr_library.py`**: biblioteca Principled BSDF com presets físicos (alumínio, aço, vidro AR, PET, água, borracha, concreto, asfalto, madeira, cerâmica, vegetação) e correções de sombra transparente (`LightPath`).
- **`scripts/rendering/cycles_qa.py`**: Blender Cycles headless GPU (`OPTIX`/`CUDA` + `OPENIMAGEDENOISE` + `AgX`).
- **`scripts/optimization/game_ready.py`**: geração de `LOD0..LOD3` e colisores `UCX_*`.
- **`scripts/exporters/export_bundle.py`**: exportação `BLEND`, `GLB`, `GLTF_SEPARATE`, `OBJ`, `FBX` + validador glTF.
- **`scripts/kaggle/hunyuan_job.py`**: integração opcional com `Hunyuan3D-2mini` (*shape-only*) no Kaggle CLI (sem credenciais embutidas).
- **`references/`**: guias de troubleshooting, presets PBR, repositórios/licenças e notas do Kaggle.
- **`examples/` & `tests/`**: 3 testes independentes (`water_bottle_400ml`, `fuel_pump_hframe`, `industrial_pressure_tank`).

## Requisitos
- **Blender** 4.2+ / 5.2 LTS
- **Python** 3.10+ (`numpy`, `opencv-python`, `Pillow`, `requests`, `kaggle`)
- Opcional: GPU NVIDIA com OptiX/CUDA para renderização Cycles

## Instalação no OpenAI Codex
1. Baixe e extraia [`realistic-3d-assets.zip`](./realistic-3d-assets.zip).
2. Execute no PowerShell dentro da pasta extraída:
   ```powershell
   .\setup.ps1 -InstallCodex
   ```
   Ou copie manualmente para `%USERPROFILE%\.codex\skills\realistic-3d-assets`.
3. Inicie uma nova sessão do Codex e utilize `$realistic-3d-assets`.

## Testes incluídos
```powershell
.\realistic-3d-assets\tests\run_all_tests.ps1
```

## Licenças
- Código e scripts da skill: uso livre conforme este repositório.
- Texturas externas baixadas via Poly Haven: **CC0 1.0**.
- Ferramentas/modelos externos (Blender, NumPy, OpenCV, Pillow, Hunyuan3D-2): ver `realistic-3d-assets/references/repositories_and_licenses.md`.
