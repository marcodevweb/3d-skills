"""Game-ready optimization: LOD0..LOD3 Decimate generator and UCX collision proxy builder."""
from pathlib import Path
import bpy
from mathutils import Vector

from scripts.modeling.primitives import add_box, get_or_create_collection
from scripts.materials.pbr_library import make_preset_material


def create_ucx_bbox(name: str, objs, col_name: str = "Collision"):
    """Create a simple axis-aligned UCX collision box wrapping the supplied mesh objects."""
    pts = []
    for o in objs:
        if o.type == "MESH":
            for c in o.bound_box:
                pts.append(o.matrix_world @ Vector(c))
    if not pts:
        return None
    x0, y0, z0 = min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)
    x1, y1, z1 = max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)
    col = get_or_create_collection(col_name)
    mat = make_preset_material(f"M_{name}_Col", "plastic_matte", rgb_override=(0.2, 0.8, 0.2))
    box = add_box(f"UCX_{name}", x0, y0, z0, x1, y1, z1, mat=mat, col=col, tile_m=1.0)
    box.hide_render = True
    return box


def export_lods_gltf(objs, out_dir: str | Path, prefix: str, ratios=(1.0, 0.55, 0.30, 0.14)):
    """Export LOD0..LOD3 glTF files using temporary non-destructive Decimate modifiers."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    report = []
    for li, ratio in enumerate(ratios):
        path = out / f"{prefix}_LOD{li}.gltf"
        mods = []
        if li > 0:
            for o in objs:
                if o.type == "MESH" and len(o.data.polygons) > 36:
                    md = o.modifiers.new("TmpLOD", "DECIMATE")
                    md.ratio = max(0.08, ratio)
                    mods.append((o, md))
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            if o.type == "MESH":
                o.select_set(True)
        bpy.ops.export_scene.gltf(
            filepath=str(path),
            export_format="GLTF_SEPARATE",
            use_selection=True,
            export_apply=True,
            export_texcoords=True,
            export_normals=True,
            export_materials="EXPORT",
        )
        for o, md in mods:
            o.modifiers.remove(md)
        report.append({"lod": f"LOD{li}", "ratio": ratio, "path": str(path), "bytes": path.stat().st_size})
    return report
