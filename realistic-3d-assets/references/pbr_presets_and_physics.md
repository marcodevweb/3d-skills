# PBR Presets & Physical Properties

| Material | IOR | Roughness | Metallic | Transmission | Clearcoat / SSS |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Aluminum | 1.50 | 0.20–0.28 | 0.94 | 0.00 | — |
| Steel | 1.50 | 0.28–0.44 | 0.72–0.85 | 0.00 | — |
| Painted Metal (ACM) | 1.50 | 0.34–0.46 | 0.00 | 0.00 | `Specular IOR 0.22` |
| AR Tempered Glass | 1.48 | 0.025 | 0.00 | 0.98 | `Specular IOR 0.14` |
| Clear PET Bottle | 1.47 | 0.022 | 0.00 | 0.97 | `Coat 0.45` |
| Pure Water | 1.333 | 0.010 | 0.00 | 0.985 | Transparent shadow |
| Beer Amber / Gold | 1.34 | 0.030 | 0.00 | 0.40–0.55 | Absorbent color |
| Matte Plastic | 1.46 | 0.46 | 0.00 | 0.00 | — |
| Rubber | 1.52 | 0.68 | 0.00 | 0.00 | — |
| Wood | 1.50 | 0.48 | 0.00 | 0.00 | `Coat 0.12` |
| Concrete | 1.50 | 0.82 | 0.00 | 0.00 | — |
| Asphalt | 1.50 | 0.86 | 0.00 | 0.00 | — |
| Ceramic | 1.54 | 0.18 | 0.00 | 0.00 | `Coat 0.65` |
| Vegetation / Leaf | 1.45 | 0.46 | 0.00 | 0.00 | `SSS 0.25` |

## Color Management
- Use **AgX** with `AgX - Medium High Contrast` for accurate highlight roll-off and natural saturation.
- Avoid clipping `Base Color` to `(1, 1, 1)` on painted surfaces or `(0, 0, 0)` on dark metals/rubber.
