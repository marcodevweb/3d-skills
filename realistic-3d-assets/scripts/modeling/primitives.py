"""Generalized procedural 3D modeling primitives for Blender Python (bpy/bmesh)."""
import math
import bpy
import bmesh
from mathutils import Vector

from scripts.geometry.uv_and_mesh import box_uv, finalize_bmesh


def get_or_create_collection(name: str, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    return col


def put_in_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_box(name: str, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float,
            mat=None, col=None, tile_m: float = 2.0, bevel: float = 0.0, bevel_segs: int = 2):
    """Create a metric box with optional physical bevels and box UV projection."""
    cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=bevel_segs,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
        bm.to_mesh(obj.data)
        bm.free()
        for p in obj.data.polygons:
            p.use_smooth = True
    if mat is not None:
        obj.data.materials.append(mat)
    box_uv(obj, tile_m)
    if col is not None:
        put_in_collection(obj, col)
    return obj


def add_cyl(name: str, loc, radius: float, depth: float, segs: int = 24,
            mat=None, col=None, rot=(0.0, 0.0, 0.0), tile_m: float = 1.0, smooth: bool = True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    if mat is not None:
        obj.data.materials.append(mat)
    box_uv(obj, tile_m)
    if col is not None:
        put_in_collection(obj, col)
    return obj


def add_sign_quad(name: str, corners, mat=None, col=None, uv_rect=(0.0, 0.0, 1.0, 1.0)):
    """Single-pane quad (ideal for AR glass, signs, displays, price rails — avoids double-Fresnel)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(corners, [], [(0, 1, 2, 3)])
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    u0, v0, u1, v1 = uv_rect
    for li, uv in enumerate([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        uvl.data[li].uv = uv
    obj = bpy.data.objects.new(name, me)
    if mat is not None:
        obj.data.materials.append(mat)
    target = col if col is not None else bpy.context.scene.collection
    target.objects.link(obj)
    return obj


def add_bezier_hose(name: str, points, bevel_depth: float = 0.014, res: int = 12,
                    mat=None, col=None):
    """Create a smooth 3D Bezier tube/hose/cable from control points and convert to mesh."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = res
    cu.bevel_depth = bevel_depth
    cu.bevel_resolution = 6
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for i, pt in enumerate(points):
        bp = sp.bezier_points[i]
        bp.co = Vector(pt)
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    mesh_obj = bpy.context.active_object
    mesh_obj.name = name
    for p in mesh_obj.data.polygons:
        p.use_smooth = True
    if mat is not None:
        mesh_obj.data.materials.append(mat)
    box_uv(mesh_obj, 0.5)
    if col is not None:
        put_in_collection(mesh_obj, col)
    return mesh_obj


def add_lathe_to_bmesh(bm, uvl, vf_list, r_fn, cx: float, cy: float, z0: float,
                       max_r: float, height: float, yaw: float = 0.0, segs: int = 32,
                       uv_rect=(0.0, 0.0, 1.0, 1.0), cap_top: bool = False, cap_bot: bool = False,
                       bot_center_z=None, top_center_z=None):
    """Add a normalized UV-mapped surface of revolution (lathe) into an existing BMesh."""
    au0, av0, au1, av1 = uv_rect
    vf_min, vf_max = vf_list[0], vf_list[-1]
    vf_span = max(1e-5, vf_max - vf_min)
    rings = []
    for vf in vf_list:
        v_loc = (vf - vf_min) / vf_span
        z = z0 + height * vf
        row = []
        for s in range(segs + 1):
            u_t = s / float(segs)
            theta_local = (u_t - 0.5) * math.tau
            theta_world = theta_local + yaw
            r = max_r * r_fn(vf, theta_local)
            row.append((bm.verts.new((cx + math.cos(theta_world) * r,
                                      cy + math.sin(theta_world) * r, z)), u_t, v_loc))
        rings.append(row)
    for ri in range(len(rings) - 1):
        for s in range(segs):
            v00, u0, vf0 = rings[ri][s]
            v10, u1, _ = rings[ri][s + 1]
            v11, _, vf1 = rings[ri + 1][s + 1]
            v01, _, _ = rings[ri + 1][s]
            f = bm.faces.new([v00, v10, v11, v01])
            bu0, bu1 = au0 + (au1 - au0) * u0, au0 + (au1 - au0) * u1
            bv0, bv1 = av0 + (av1 - av0) * vf0, av0 + (av1 - av0) * vf1
            for loop, uv in zip(f.loops, [(bu0, bv0), (bu1, bv0), (bu1, bv1), (bu0, bv1)]):
                loop[uvl].uv = uv
    if cap_top:
        if top_center_z is not None:
            vc = bm.verts.new((cx, cy, z0 + height * top_center_z))
            for s in range(segs):
                f = bm.faces.new([rings[-1][s][0], rings[-1][s + 1][0], vc])
                for loop in f.loops:
                    loop[uvl].uv = (0.5 * (au0 + au1), av1)
        else:
            f = bm.faces.new([rings[-1][s][0] for s in range(segs)])
            for loop in f.loops:
                loop[uvl].uv = (0.5 * (au0 + au1), av1)
    if cap_bot:
        if bot_center_z is not None:
            vc = bm.verts.new((cx, cy, z0 + height * bot_center_z))
            for s in range(segs):
                f = bm.faces.new([rings[0][s + 1][0], rings[0][s][0], vc])
                for loop in f.loops:
                    loop[uvl].uv = (0.5 * (au0 + au1), av0)
        else:
            f = bm.faces.new([rings[0][s][0] for s in range(segs - 1, -1, -1)])
            for loop in f.loops:
                loop[uvl].uv = (0.5 * (au0 + au1), av0)


def add_grid_shell(bm, uvl, w: float, d: float, h: float, cx: float, cy: float, z0: float,
                   yaw: float, nx: int, nz: int, bulge_fn):
    """Add a closed puffed package/pouch shell with upright front UVs (ideal for bags, sleeves, packs)."""
    cs, sn = math.cos(yaw), math.sin(yaw)

    def xf(lx, ly, lz):
        return (cx + lx * cs - ly * sn, cy + lx * sn + ly * cs, z0 + lz)

    def grid_side(sign_y):
        vs = []
        for iz in range(nz + 1):
            vt = iz / nz
            row = []
            for ix in range(nx + 1):
                ut = ix / nx
                lx = (ut - 0.5) * w
                lz = vt * h
                ly = sign_y * bulge_fn(ut, vt, d)
                row.append(bm.verts.new(xf(lx, ly, lz)))
            vs.append(row)
        for iz in range(nz):
            for ix in range(nx):
                p00, p10 = vs[iz][ix], vs[iz][ix + 1]
                p11, p01 = vs[iz + 1][ix + 1], vs[iz + 1][ix]
                u0, u1 = ix / nx, (ix + 1) / nx
                v0, v1 = iz / nz, (iz + 1) / nz
                f = bm.faces.new([p00, p10, p11, p01] if sign_y < 0 else [p10, p00, p01, p11])
                for loop, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                    loop[uvl].uv = uv
        return vs

    vf = grid_side(-1.0)
    vb = grid_side(1.0)
    for iz in range(nz):
        for col_idx, flip in [(0, False), (nx, True)]:
            quad = ([vb[iz][col_idx], vf[iz][col_idx], vf[iz + 1][col_idx], vb[iz + 1][col_idx]]
                    if not flip else
                    [vf[iz][col_idx], vb[iz][col_idx], vb[iz + 1][col_idx], vf[iz + 1][col_idx]])
            f = bm.faces.new(quad)
            for loop in f.loops:
                loop[uvl].uv = (0.04 if col_idx == 0 else 0.96, 0.5)
    for ix in range(nx):
        for row_idx, flip in [(0, True), (nz, False)]:
            quad = ([vf[row_idx][ix], vf[row_idx][ix + 1], vb[row_idx][ix + 1], vb[row_idx][ix]]
                    if not flip else
                    [vb[row_idx][ix], vb[row_idx][ix + 1], vf[row_idx][ix + 1], vf[row_idx][ix]])
            f = bm.faces.new(quad)
            for loop in f.loops:
                loop[uvl].uv = (0.5, 0.03 if row_idx == 0 else 0.97)
