"""Headless Blender Cycles GPU (OPTIX/CUDA + OpenImageDenoise + AgX) QA rendering helpers."""
import math
from pathlib import Path
import bpy
from mathutils import Vector

from scripts.materials.pbr_library import make_preset_material


def configure_cycles(scene, res_x: int = 1280, res_y: int = 720, samples: int = 48, exposure: float = -0.15):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            if any(d.type == backend for d in prefs.devices):
                for d in prefs.devices:
                    d.use = (d.type in ("OPTIX", "CUDA"))
                scene.cycles.device = "GPU"
                break
        except Exception:
            continue
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 10
    scene.cycles.transparent_max_bounces = 10
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = exposure


def build_studio_rig(scene, size: float = 4.0, bg_strength: float = 0.90):
    """Add a neutral light-gray studio world, floor, and 3-point softbox lighting."""
    w = bpy.data.worlds.new("W_StudioQA")
    w.use_nodes = True
    wn, wl = w.node_tree.nodes, w.node_tree.links
    wn.clear()
    out = wn.new("ShaderNodeOutputWorld")
    bg = wn.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.86, 0.88, 0.90, 1.0)
    bg.inputs["Strength"].default_value = bg_strength
    wl.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    m_floor = make_preset_material("M_StudioFloor", "concrete", rgb_override=(0.84, 0.85, 0.87))
    bpy.ops.mesh.primitive_plane_add(size=size * 3.0, location=(0.0, 0.0, 0.0))
    fl = bpy.context.active_object
    fl.name = "StudioFloor"
    fl.data.materials.append(m_floor)

    lights = [
        ("KeySoftbox", (size * 0.65, -size * 0.45, size * 0.85), (math.radians(48), 0.0, math.radians(38)),
         size * 0.7, size * 0.5, 45.0 * (size ** 1.4), (1.0, 0.98, 0.95)),
        ("FillSoftbox", (-size * 0.55, -size * 0.55, size * 0.50), (math.radians(60), 0.0, math.radians(-42)),
         size * 0.8, size * 0.5, 18.0 * (size ** 1.4), (0.93, 0.97, 1.0)),
        ("RimLight", (-size * 0.5, size * 0.6, size * 0.65), (math.radians(52), 0.0, math.radians(-145)),
         size * 0.5, size * 0.5, 22.0 * (size ** 1.4), (1.0, 1.0, 1.0)),
    ]
    for nm, loc, rot, sx, sy, energy, col in lights:
        ld = bpy.data.lights.new(nm, "AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = col
        lo = bpy.data.objects.new(nm, ld)
        lo.location = loc
        lo.rotation_euler = rot
        lo.visible_camera = False
        scene.collection.objects.link(lo)


def render_view(scene, cam_loc, target, out_path: str | Path, lens: float = 40.0):
    cam_d = bpy.data.cameras.new("QACam")
    cam_d.lens = lens
    cam_d.clip_start = 0.02
    cam_d.clip_end = 200.0
    cam_o = bpy.data.objects.new("QACam", cam_d)
    cam_o.location = Vector(cam_loc)
    cam_o.rotation_euler = (Vector(target) - cam_o.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_o, do_unlink=True)
    bpy.data.cameras.remove(cam_d, do_unlink=True)
    return out
