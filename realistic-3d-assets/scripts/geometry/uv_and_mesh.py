"""Reusable metric UV mapping and mesh utilities for Blender Python."""
import bpy
import bmesh


def box_uv(obj, tile_m: float = 3.0):
    """Apply world-space triplanar box UV projection at metric tile scale."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    mw = obj.matrix_world
    inv = 1.0 / max(1e-4, tile_m)
    for poly in me.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            v = mw @ me.vertices[me.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                uv[li].uv = (v.x * inv, v.y * inv)
            elif ax >= ay:
                uv[li].uv = (v.y * inv, v.z * inv)
            else:
                uv[li].uv = (v.x * inv, v.z * inv)


def finalize_bmesh(bm: bmesh.types.BMesh, name: str, material=None, collection=None, smooth: bool = True):
    """Recalculate normals, convert BMesh to a Blender Object, assign material and collection."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    if smooth:
        for poly in obj.data.polygons:
            poly.use_smooth = True
    if material is not None:
        obj.data.materials.append(material)
    target = collection if collection is not None else bpy.context.scene.collection
    target.objects.link(obj)
    return obj


def mesh_stats(objs):
    """Return total vertex and triangle counts across mesh objects."""
    verts = 0
    tris = 0
    for o in objs:
        if o.type == "MESH":
            verts += len(o.data.vertices)
            tris += sum(max(len(p.vertices) - 2, 0) for p in o.data.polygons)
    return {"objects": len([o for o in objs if o.type == "MESH"]), "vertices": verts, "triangles": tris}
