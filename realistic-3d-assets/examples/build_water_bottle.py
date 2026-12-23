"""Standalone example/test: realistic 400ml water bottle (PET + water + seamless 360 label + ribbed cap)."""
import math
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

import bpy
import bmesh

from scripts.geometry.uv_and_mesh import finalize_bmesh, mesh_stats
from scripts.modeling.primitives import add_lathe_to_bmesh, get_or_create_collection
from scripts.materials.pbr_library import make_clear_bottle_mat, make_image_label_mat, make_preset_material
from scripts.rendering.cycles_qa import build_studio_rig, configure_cycles, render_view
from scripts.optimization.game_ready import create_ucx_bbox, export_lods_gltf
from scripts.exporters.export_bundle import export_asset_bundle

OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve() / "water_bottle_400ml"
TEX = OUT / "textures"
TEX.mkdir(parents=True, exist_ok=True)

# Use pre-generated textures if passed, otherwise Blender-only fallback
lbl_path = TEX / "label_400ml.png"
cond_path = TEX / "condensation_normal.png"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = get_or_create_collection("WaterBottle")

m_pet = make_clear_bottle_mat("M_PET_400", cond_normal_path=cond_path if cond_path.exists() else None, cond_str=0.14)
m_liq = make_preset_material("M_Water_400", "water")
m_cap = make_preset_material("M_Cap_Sky", "plastic_matte", rgb_override=(0.075, 0.40, 0.74))
m_lbl = (make_image_label_mat("M_Label_400", lbl_path, normal_path=cond_path if cond_path.exists() else None)
         if lbl_path.exists() else make_preset_material("M_Label_400", "paper", rgb_override=(0.20, 0.56, 0.85)))

R, H = 0.0315, 0.186
vfs_pet = [0.0, 0.03, 0.095, 0.18, 0.27, 0.36, 0.421, 0.659, 0.72, 0.78, 0.84, 0.875, 0.89]
rfs_pet = [0.72, 0.94, 1.0, 0.97, 0.96, 0.94, 0.992, 0.992, 0.94, 0.80, 0.52, 0.535, 0.45]


def interp_r(vf, xs, ys):
    for i in range(len(xs) - 1):
        if xs[i] <= vf <= xs[i + 1]:
            t = (vf - xs[i]) / max(1e-6, xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def r_pet(vf, th):
    b = interp_r(vf, vfs_pet, rfs_pet)
    if vf < 0.095:
        return b * (1.0 + 0.042 * math.cos(5.0 * th) * math.sin(vf / 0.095 * math.pi))
    if 0.095 <= vf <= 0.415:
        env = math.sin((vf - 0.095) / 0.32 * math.pi) ** 0.55
        return b + 0.02 * math.sin((vf - 0.095) / 0.32 * 4.0 * math.tau) * env
    return b


objs = []
for key, mat, vfs, rfn, segs, ct, cb in [
    ("PET", m_pet, vfs_pet, r_pet, 32, False, True),
    ("Water", m_liq, [0.025, 0.12, 0.42, 0.66, 0.78, 0.805], lambda v, t: max(0.2, r_pet(v, t) - 0.04), 24, True, True),
    ("Label", m_lbl, [0.421, 0.54, 0.659], lambda v, t: 1.008, 32, False, False),
    ("Cap", m_cap, [0.886, 0.904, 0.912, 0.985, 1.0],
     lambda v, t: (0.50 * (1.0 + 0.018 * math.cos(36.0 * t)) if 0.91 <= v <= 0.986 else 0.51), 36, True, False),
]:
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    add_lathe_to_bmesh(bm, uvl, vfs, rfn, 0.0, 0.0, 0.0, R, H, segs=segs, cap_top=ct, cap_bot=cb)
    objs.append(finalize_bmesh(bm, f"Water400_{key}", material=mat, collection=col))

create_ucx_bbox("Water400", objs)
configure_cycles(scene, 960, 720, samples=32, exposure=-0.15)
build_studio_rig(scene, size=0.6)
render_view(scene, (0.36, -0.18, 0.14), (0.0, 0.0, 0.095), OUT / "render_preview.png", lens=50.0)
bundle = export_asset_bundle(objs, OUT / "export", "water_bottle_400ml", formats=("BLEND", "GLB", "GLTF_SEPARATE", "OBJ"))
lods = export_lods_gltf(objs, OUT / "export" / "lods", "water_bottle_400ml")
print("WATER_TEST_OK:", mesh_stats(objs), "bundle_gltf_valid:", bundle.get("gltf_check", {}).get("valid"), "lods:", len(lods))
