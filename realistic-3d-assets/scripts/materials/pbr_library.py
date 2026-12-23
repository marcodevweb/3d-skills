"""Reusable Principled BSDF PBR material library and physical presets for Blender 4.2+/5.2+."""
from pathlib import Path
import bpy


PBR_PRESETS = {
    "aluminum":     {"rgb": (0.82, 0.84, 0.87), "rough": 0.22, "metal": 0.94, "ior": 1.50, "trans": 0.0, "coat": 0.0},
    "steel":        {"rgb": (0.58, 0.60, 0.63), "rough": 0.32, "metal": 0.85, "ior": 1.50, "trans": 0.0, "coat": 0.0},
    "dark_metal":   {"rgb": (0.14, 0.15, 0.17), "rough": 0.36, "metal": 0.72, "ior": 1.50, "trans": 0.0, "coat": 0.10},
    "glass_ar":     {"rgb": (0.985, 0.998, 0.992), "rough": 0.025, "metal": 0.0, "ior": 1.48, "trans": 0.98, "spec": 0.14},
    "pet_clear":    {"rgb": (0.97, 0.992, 1.0), "rough": 0.022, "metal": 0.0, "ior": 1.47, "trans": 0.97, "coat": 0.45},
    "plastic_matte":{"rgb": (0.20, 0.22, 0.25), "rough": 0.46, "metal": 0.0, "ior": 1.46, "trans": 0.0, "coat": 0.0},
    "rubber":       {"rgb": (0.045, 0.045, 0.048), "rough": 0.68, "metal": 0.0, "ior": 1.52, "trans": 0.0, "coat": 0.0},
    "wood":         {"rgb": (0.42, 0.27, 0.14), "rough": 0.48, "metal": 0.0, "ior": 1.50, "trans": 0.0, "coat": 0.12},
    "concrete":     {"rgb": (0.55, 0.54, 0.52), "rough": 0.82, "metal": 0.0, "ior": 1.50, "trans": 0.0, "coat": 0.0},
    "asphalt":      {"rgb": (0.16, 0.16, 0.17), "rough": 0.86, "metal": 0.0, "ior": 1.50, "trans": 0.0, "coat": 0.0},
    "stone":        {"rgb": (0.48, 0.46, 0.44), "rough": 0.78, "metal": 0.0, "ior": 1.50, "trans": 0.0, "coat": 0.0},
    "soil":         {"rgb": (0.22, 0.15, 0.10), "rough": 0.92, "metal": 0.0, "ior": 1.50, "trans": 0.0, "coat": 0.0},
    "fabric":       {"rgb": (0.35, 0.38, 0.42), "rough": 0.88, "metal": 0.0, "ior": 1.50, "trans": 0.0, "coat": 0.0},
    "paper":        {"rgb": (0.88, 0.86, 0.82), "rough": 0.76, "metal": 0.0, "ior": 1.50, "trans": 0.0, "coat": 0.0},
    "cardboard":    {"rgb": (0.56, 0.42, 0.26), "rough": 0.84, "metal": 0.0, "ior": 1.50, "trans": 0.0, "coat": 0.0},
    "ceramic":      {"rgb": (0.90, 0.89, 0.86), "rough": 0.18, "metal": 0.0, "ior": 1.54, "trans": 0.0, "coat": 0.65},
    "water":        {"rgb": (0.95, 0.99, 1.0), "rough": 0.01, "metal": 0.0, "ior": 1.333, "trans": 0.985, "coat": 0.0},
    "vegetation":   {"rgb": (0.16, 0.34, 0.09), "rough": 0.46, "metal": 0.0, "ior": 1.45, "trans": 0.0, "sss": 0.25},
}


def _new_bsdf_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (700, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (320, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf, out


def make_preset_material(name: str, preset: str, rgb_override=None, emit=None, emit_str: float = 0.0):
    p = PBR_PRESETS[preset]
    mat, nt, bsdf, out = _new_bsdf_mat(name)
    rgb = rgb_override if rgb_override is not None else p["rgb"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = p["rough"]
    bsdf.inputs["Metallic"].default_value = p["metal"]
    bsdf.inputs["IOR"].default_value = p.get("ior", 1.5)
    if p.get("spec") is not None and "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = p["spec"]
    if p.get("coat", 0.0) > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = p["coat"]
    if p.get("sss", 0.0) > 0.0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = p["sss"]
        bsdf.inputs["Subsurface Scale"].default_value = 0.04
    if p.get("trans", 0.0) > 0.0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = p["trans"]
        # Transparent shadow ray so clear glass/water never casts solid black shadows
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.location = (520, 0)
        lp = nt.nodes.new("ShaderNodeLightPath")
        lp.location = (220, 260)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.location = (220, 80)
        tr.inputs["Color"].default_value = (min(1.0, rgb[0] * 0.5 + 0.5),
                                            min(1.0, rgb[1] * 0.5 + 0.5),
                                            min(1.0, rgb[2] * 0.5 + 0.5), 1.0)
        nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
        nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
        nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    if emit and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat


def make_clear_bottle_mat(name: str, rgb=(0.97, 0.992, 1.0), ior: float = 1.47, rough: float = 0.022,
                          trans: float = 0.97, cond_normal_path: str | Path | None = None, cond_str: float = 0.14):
    mat, nt, bsdf, out = _new_bsdf_mat(name)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["IOR"].default_value = ior
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = trans
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    if cond_normal_path and Path(cond_normal_path).exists():
        im = bpy.data.images.load(str(cond_normal_path), check_existing=True)
        im.colorspace_settings.name = "Non-Color"
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = im
        tn.location = (-240, -220)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = cond_str
        nm.location = (20, -220)
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.location = (520, 0)
    lp = nt.nodes.new("ShaderNodeLightPath")
    lp.location = (220, 260)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.location = (220, 80)
    tr.inputs["Color"].default_value = (min(1.0, rgb[0] * 0.5 + 0.5),
                                        min(1.0, rgb[1] * 0.5 + 0.5),
                                        min(1.0, rgb[2] * 0.5 + 0.5), 1.0)
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_image_label_mat(name: str, albedo_path: str | Path, normal_path: str | Path | None = None,
                         rough: float = 0.18, metal: float = 0.0, coat: float = 0.45, nrm_str: float = 0.12):
    mat, nt, bsdf, _ = _new_bsdf_mat(name)
    im = bpy.data.images.load(str(albedo_path), check_existing=True)
    im.colorspace_settings.name = "sRGB"
    tc = nt.nodes.new("ShaderNodeTexImage")
    tc.image = im
    tc.location = (-260, 140)
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    if normal_path and Path(normal_path).exists():
        nim = bpy.data.images.load(str(normal_path), check_existing=True)
        nim.colorspace_settings.name = "Non-Color"
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = nim
        tn.location = (-260, -180)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nrm_str
        nm.location = (20, -180)
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def clean_painted_metal(name: str, rgb, rough_min: float = 0.24, rough_max: float = 0.40,
                        metal: float = 0.65, rough_map: str | Path | None = None,
                        normal_map: str | Path | None = None, nrm_str: float = 0.08,
                        clearcoat: float = 0.0, spec_ior: float = 0.5):
    """Vibrant painted/brushed metal using ONLY Roughness+Normal micro-detail (no rusty Diffuse darkening)."""
    mat, nt, bsdf, _ = _new_bsdf_mat(name)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec_ior
    if clearcoat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = clearcoat
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    if rough_map and Path(rough_map).exists():
        im_r = bpy.data.images.load(str(rough_map), check_existing=True)
        im_r.colorspace_settings.name = "Non-Color"
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.image = im_r
        tr.location = (-260, 40)
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.location = (20, 40)
        mr.inputs["To Min"].default_value = rough_min
        mr.inputs["To Max"].default_value = rough_max
        nt.links.new(tr.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.5 * (rough_min + rough_max)
    if normal_map and Path(normal_map).exists() and nrm_str > 0.0:
        im_n = bpy.data.images.load(str(normal_map), check_existing=True)
        im_n.colorspace_settings.name = "Non-Color"
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = im_n
        tn.location = (-260, -220)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nrm_str
        nm.location = (20, -220)
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return mat
