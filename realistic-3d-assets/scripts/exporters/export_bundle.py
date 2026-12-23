"""Multi-format exporter (BLEND, GLTF_SEPARATE, GLB, OBJ, FBX) + glTF integrity validator."""
import json
from pathlib import Path
import bpy


def validate_gltf(gltf_path: str | Path) -> dict:
    p = Path(gltf_path)
    data = json.loads(p.read_text(encoding="utf-8"))
    base = p.parent
    missing_images = [i.get("uri") for i in data.get("images", [])
                      if i.get("uri") and not i["uri"].startswith("data:") and not (base / i["uri"]).exists()]
    missing_buffers = [b.get("uri") for b in data.get("buffers", [])
                       if b.get("uri") and not b["uri"].startswith("data:") and not (base / b["uri"]).exists()]
    return {
        "valid": (len(missing_images) == 0 and len(missing_buffers) == 0),
        "images": len(data.get("images", [])),
        "missing_images": len(missing_images),
        "buffers": len(data.get("buffers", [])),
        "missing_buffers": len(missing_buffers),
    }


def export_asset_bundle(objs, out_dir: str | Path, name: str,
                        formats=("BLEND", "GLB", "GLTF_SEPARATE", "OBJ", "FBX")) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    if "BLEND" in formats:
        bp = out / f"{name}.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(bp))
        res["blend"] = str(bp)

    def _select():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            if o.type == "MESH":
                o.select_set(True)

    if "GLB" in formats:
        _select()
        gp = out / f"{name}.glb"
        bpy.ops.export_scene.gltf(filepath=str(gp), export_format="GLB", use_selection=True,
                                  export_apply=True, export_texcoords=True, export_normals=True,
                                  export_materials="EXPORT")
        res["glb"] = str(gp)
    if "GLTF_SEPARATE" in formats:
        _select()
        tp = out / f"{name}.gltf"
        bpy.ops.export_scene.gltf(filepath=str(tp), export_format="GLTF_SEPARATE", use_selection=True,
                                  export_apply=True, export_texcoords=True, export_normals=True,
                                  export_materials="EXPORT")
        res["gltf"] = str(tp)
        res["gltf_check"] = validate_gltf(tp)
    if "OBJ" in formats:
        _select()
        op = out / f"{name}.obj"
        try:
            bpy.ops.wm.obj_export(filepath=str(op), export_selected_objects=True)
            res["obj"] = str(op)
        except Exception as e:
            res["obj_error"] = str(e)
    if "FBX" in formats:
        _select()
        fp = out / f"{name}.fbx"
        try:
            bpy.ops.export_scene.fbx(filepath=str(fp), use_selection=True, apply_scale_options="FBX_SCALE_UNITS")
            res["fbx"] = str(fp)
        except Exception as e:
            res["fbx_error"] = str(e)
    return res
