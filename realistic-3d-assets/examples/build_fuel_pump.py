"""Standalone example/test: realistic H-frame fuel pump (beveled steel, LCD glass, keypad, Bezier hose)."""
import math
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

import bpy

from scripts.geometry.uv_and_mesh import mesh_stats
from scripts.modeling.primitives import add_bezier_hose, add_box, add_cyl, get_or_create_collection
from scripts.materials.pbr_library import make_preset_material
from scripts.rendering.cycles_qa import build_studio_rig, configure_cycles, render_view
from scripts.optimization.game_ready import create_ucx_bbox, export_lods_gltf
from scripts.exporters.export_bundle import export_asset_bundle

OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve() / "fuel_pump_hframe"
OUT.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = get_or_create_collection("FuelPump")

m_body = make_preset_material("M_PumpBody", "steel", rgb_override=(0.76, 0.78, 0.80))
m_dark = make_preset_material("M_PumpDark", "dark_metal")
m_green = make_preset_material("M_PumpGreen", "plastic_matte", rgb_override=(0.01, 0.28, 0.05))
m_yellow = make_preset_material("M_PumpYellow", "plastic_matte", rgb_override=(0.82, 0.48, 0.01))
m_glass = make_preset_material("M_PumpGlass", "glass_ar")
m_rubber = make_preset_material("M_HoseRubber", "rubber")
m_red = make_preset_material("M_NozzleRed", "plastic_matte", rgb_override=(0.74, 0.08, 0.07))

objs = [
    add_box("Pump_Plinth", -0.52, -0.32, 0.0, 0.52, 0.32, 0.08, m_dark, col, bevel=0.012),
    add_box("Pump_BaseCabinet", -0.44, -0.25, 0.08, 0.44, 0.25, 0.92, m_body, col, bevel=0.015),
    add_box("Pump_PillarL", -0.46, -0.22, 0.92, -0.34, 0.22, 1.92, m_dark, col, bevel=0.010),
    add_box("Pump_PillarR", 0.34, -0.22, 0.92, 0.46, 0.22, 1.92, m_dark, col, bevel=0.010),
    add_box("Pump_Head", -0.48, -0.24, 1.48, 0.48, 0.24, 2.02, m_green, col, bevel=0.018),
    add_box("Pump_HeaderTrim", -0.49, -0.25, 1.96, 0.49, 0.25, 2.12, m_yellow, col, bevel=0.012),
    add_box("Pump_LCD_Back", -0.28, -0.245, 1.58, 0.28, -0.232, 1.84, m_dark, col),
    add_box("Pump_LCD_Glass", -0.27, -0.252, 1.59, 0.27, -0.246, 1.83, m_glass, col),
]

# 3D physical keypad buttons
for r in range(4):
    for c in range(3):
        bx = -0.14 + c * 0.065
        bz = 1.06 + r * 0.055
        objs.append(add_box(f"Pump_Key_{r}_{c}", bx - 0.02, -0.27, bz - 0.018, bx + 0.02, -0.248, bz + 0.018, m_dark, col, bevel=0.004))

# Side nozzle cradle + Bezier hose + nozzle spout
objs.append(add_box("Pump_Cradle", 0.46, -0.10, 1.02, 0.56, 0.10, 1.32, m_dark, col, bevel=0.008))
objs.append(add_cyl("Pump_NozzleHandle", (0.56, 0.0, 1.24), 0.028, 0.22, 14, m_red, col, rot=(0.0, math.radians(18), 0.0)))
objs.append(add_bezier_hose("Pump_Hose", [
    (0.42, 0.0, 1.90),
    (0.68, 0.06, 1.45),
    (0.72, 0.04, 0.65),
    (0.56, 0.0, 1.12),
], bevel_depth=0.018, mat=m_rubber, col=col))

create_ucx_bbox("FuelPump", objs)
configure_cycles(scene, 960, 720, samples=32, exposure=-0.15)
build_studio_rig(scene, size=2.8)
render_view(scene, (1.9, -2.5, 1.45), (0.05, 0.0, 1.05), OUT / "render_preview.png", lens=40.0)
bundle = export_asset_bundle(objs, OUT / "export", "fuel_pump_hframe", formats=("BLEND", "GLB", "GLTF_SEPARATE", "OBJ"))
lods = export_lods_gltf(objs, OUT / "export" / "lods", "fuel_pump_hframe")
print("FUEL_PUMP_TEST_OK:", mesh_stats(objs), "bundle_gltf_valid:", bundle.get("gltf_check", {}).get("valid"), "lods:", len(lods))
