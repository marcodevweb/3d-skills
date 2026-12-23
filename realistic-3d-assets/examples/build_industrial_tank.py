"""Standalone example/test: industrial pressurized air tank (new asset NOT from gas station project)."""
import math
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

import bpy
import bmesh

from scripts.geometry.uv_and_mesh import finalize_bmesh, mesh_stats
from scripts.modeling.primitives import add_box, add_cyl, add_lathe_to_bmesh, get_or_create_collection
from scripts.materials.pbr_library import make_preset_material
from scripts.rendering.cycles_qa import build_studio_rig, configure_cycles, render_view
from scripts.optimization.game_ready import create_ucx_bbox, export_lods_gltf
from scripts.exporters.export_bundle import export_asset_bundle

OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve() / "industrial_pressure_tank"
OUT.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = get_or_create_collection("IndustrialTank")

m_blue = make_preset_material("M_TankBlue", "steel", rgb_override=(0.06, 0.24, 0.50))
m_steel = make_preset_material("M_ValveSteel", "aluminum")
m_dark = make_preset_material("M_SkidDark", "dark_metal")
m_red = make_preset_material("M_ValveWheel", "plastic_matte", rgb_override=(0.76, 0.08, 0.06))
m_glass = make_preset_material("M_GaugeGlass", "glass_ar")

objs = []

# Vertical cylindrical pressure vessel with domed top/bottom caps via lathe
bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
vfs = [0.0, 0.03, 0.08, 0.14, 0.18, 0.78, 0.84, 0.91, 0.97, 1.0]
rfs = [0.15, 0.55, 0.86, 0.98, 1.0, 1.0, 0.96, 0.82, 0.50, 0.14]
add_lathe_to_bmesh(bm, uvl, vfs, lambda v, t: dict(zip(vfs, rfs))[v], 0.0, 0.0, 0.14, 0.34, 1.48, segs=32, cap_top=True, cap_bot=True)
objs.append(finalize_bmesh(bm, "Tank_Vessel", material=m_blue, collection=col))

# Steel floor skid frame + 4 legs
objs.append(add_box("Tank_SkidBase", -0.38, -0.38, 0.0, 0.38, 0.38, 0.04, m_dark, col, bevel=0.008))
for sx in (-0.28, 0.28):
    for sy in (-0.28, 0.28):
        objs.append(add_box(f"Tank_Leg_{sx}_{sy}", sx - 0.03, sy - 0.03, 0.04, sx + 0.03, sy + 0.03, 0.32, m_dark, col, bevel=0.005))

# Top flanged collar, bolts, riser pipe, pressure gauge, and red valve handwheel
objs.append(add_cyl("Tank_TopFlange", (0.0, 0.0, 1.63), 0.14, 0.035, 24, m_steel, col))
for bi in range(8):
    ang = bi * (math.tau / 8.0)
    objs.append(add_cyl(f"Tank_Bolt_{bi}", (math.cos(ang) * 0.105, math.sin(ang) * 0.105, 1.66), 0.012, 0.028, 6, m_dark, col, smooth=False))
objs.append(add_cyl("Tank_RiserPipe", (0.0, 0.0, 1.76), 0.032, 0.24, 18, m_steel, col))
objs.append(add_cyl("Tank_GaugeBody", (0.12, 0.0, 1.79), 0.062, 0.042, 24, m_dark, col, rot=(0.0, math.pi * 0.5, 0.0)))
objs.append(add_cyl("Tank_GaugeGlass", (0.143, 0.0, 1.79), 0.056, 0.006, 24, m_glass, col, rot=(0.0, math.pi * 0.5, 0.0)))
objs.append(add_cyl("Tank_ValveStem", (0.0, 0.0, 1.91), 0.018, 0.10, 14, m_steel, col))
objs.append(add_cyl("Tank_ValveWheel", (0.0, 0.0, 1.96), 0.12, 0.022, 24, m_red, col))

create_ucx_bbox("IndustrialTank", objs)
configure_cycles(scene, 960, 720, samples=32, exposure=-0.15)
build_studio_rig(scene, size=2.4)
render_view(scene, (1.6, -2.0, 1.35), (0.0, 0.0, 0.95), OUT / "render_preview.png", lens=40.0)
bundle = export_asset_bundle(objs, OUT / "export", "industrial_pressure_tank", formats=("BLEND", "GLB", "GLTF_SEPARATE", "OBJ"))
lods = export_lods_gltf(objs, OUT / "export" / "lods", "industrial_pressure_tank")
print("INDUSTRIAL_TANK_TEST_OK:", mesh_stats(objs), "bundle_gltf_valid:", bundle.get("gltf_check", {}).get("valid"), "lods:", len(lods))
