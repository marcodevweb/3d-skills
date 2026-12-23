# Verified Repositories, Libraries & Licenses

## Actively Used in Production Pipeline
| Name | Official URL | Verified Version | License | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Blender | https://github.com/blender/blender | `5.2.0 LTS` | GPL v3+ | Procedural modeling, Cycles GPU (`OPTIX`+OIDN), glTF export |
| NumPy | https://github.com/numpy/numpy | `2.5.3` | BSD-3 | Periodic waves, heightmaps, arrays |
| OpenCV | https://github.com/opencv/opencv | `5.1.0` | Apache 2.0 | Sobel height→normal, GaussianBlur |
| Pillow | https://github.com/python-pillow/Pillow | `13.0.0` | HPND | Labels, price rails, atlas packing |
| Poly Haven | https://polyhaven.com/ | CC0 scans/HDRIs | CC0 1.0 | Real 2K/4K PBR photogrammetry sets & HDRIs |
| Kaggle CLI | https://github.com/Kaggle/kaggle-cli | `2.2.5` | Apache 2.0 | Optional remote GPU job orchestration |

## Tested Separately (Optional AI Shape-Only Reconstruction)
| Name | Official URL | License | Status |
| :--- | :--- | :--- | :--- |
| Hunyuan3D-2 / 2mini | https://github.com/Tencent-Hunyuan/Hunyuan3D-2 | Tencent Hunyuan Community License | Tested on Kaggle Dual Tesla T4 (`~4.2 GB` VRAM, ~`36 s` gen); outputs dense shape-only GLB without UVs |

## Researched — NOT Validated as Working in This Pipeline
- `Microsoft TRELLIS V1` / `TRELLIS.2`
- `Espalier`
- `Material Palette`
- `Texture Matters`
- `Real-ESRGAN`

Do not claim these unvalidated tools are active in the pipeline without running and verifying them first.
