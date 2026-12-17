import math
import os

import bmesh
import bpy
from mathutils import Vector

from vector import clear, feature_edges, skipped

WIDTH = 1600


def settings():
    axis = os.environ.get("SECTION_AXIS", "x")
    at = float(os.environ.get("SECTION_AT", "0"))
    look = float(os.environ.get("SECTION_LOOK", "1"))
    depth = float(os.environ.get("SECTION_DEPTH", "40"))
    u0, z0, u1, z1 = (float(value) for value in os.environ["SECTION_BOUNDS"].split(","))
    return axis, at, look, depth, (u0, z0, u1, z1)


def export(folder, name):
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    axis, at, look, depth, (u0, z0, u1, z1) = settings()
    index = 0 if axis == "x" else 1
    other = 1 - index
    normal = Vector((1, 0, 0)) if axis == "x" else Vector((0, 1, 0))
    toward = normal * look

    def inside(point):
        return u0 <= point[other] <= u1 and z0 <= point.z <= z1

    def place(point):
        u = point[other] if (axis == "y") == (look > 0) else -point[other]
        return u, point.z

    def clip(a, b):
        low_u, high_u = (u0, u1) if (axis == "y") == (look > 0) else (-u1, -u0)
        start, end = 0.0, 1.0
        du, dz = b[0] - a[0], b[1] - a[1]
        for p, q in ((-du, a[0] - low_u), (du, high_u - a[0]), (-dz, a[1] - z0), (dz, z1 - a[1])):
            if abs(p) < 1e-9:
                if q < 0:
                    return None
                continue
            t = q / p
            if p < 0:
                start = max(start, t)
            else:
                end = min(end, t)
            if start > end:
                return None
        return (a[0] + du * start, a[1] + dz * start), (a[0] + du * end, a[1] + dz * end)

    def hidden(point):
        offset = (point[index] - at) * look
        if offset <= 0.01:
            return True
        origin = point.copy()
        origin[index] = at
        remaining = offset - 0.01
        for _ in range(6):
            hit, location, _, _, item, _ = scene.ray_cast(depsgraph, origin, toward, distance=remaining)
            if not hit:
                return False
            names = [slot.material.name for slot in item.material_slots if slot.material]
            if not clear(names):
                return True
            step = (location - origin).length + 0.002
            origin = location + toward * 0.002
            remaining -= step
            if remaining <= 0:
                return False
        return False

    cuts = []
    beyond = []
    for item in scene.objects:
        if item.type not in ("MESH", "CURVE") or skipped(item) or item.hide_render:
            continue
        evaluated = item.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        evaluated.to_mesh_clear()
        bm.transform(item.matrix_world)
        values = [vert.co[index] for vert in bm.verts]
        if not values:
            bm.free()
            continue
        if min(values) < at < max(values):
            sliced = bm.copy()
            co = Vector((0, 0, 0))
            co[index] = at
            result = bmesh.ops.bisect_plane(sliced, geom=sliced.verts[:] + sliced.edges[:] + sliced.faces[:], plane_co=co, plane_no=normal)
            for element in result["geom_cut"]:
                if isinstance(element, bmesh.types.BMEdge):
                    kept = clip(place(element.verts[0].co), place(element.verts[1].co))
                    if kept:
                        cuts.append(kept)
            sliced.free()
        eye = Vector((0, 0, 0))
        eye[index] = at - look * 1000
        for a, b in feature_edges(bm, eye, item.matrix_world.inverted() @ item.matrix_world):
            near = min((a[index] - at) * look, (b[index] - at) * look)
            if near > depth or max((a[index] - at) * look, (b[index] - at) * look) <= 0:
                continue
            if abs(a[other] - b[other]) < 1e-4 and abs(a.z - b.z) < 1e-4:
                continue
            steps = max(2, min(60, int((a - b).length / 0.1)))
            run = []
            for step in range(steps + 1):
                point = a.lerp(b, step / steps)
                if inside(point) and not hidden(point):
                    run.append(place(point))
                elif run:
                    beyond.append((run[0], run[-1]))
                    run = []
            if run:
                beyond.append((run[0], run[-1]))
        bm.free()

    points = [p for segment in cuts + beyond for p in segment]
    low_u = min(p[0] for p in points)
    high_u = max(p[0] for p in points)
    low_z = min(p[1] for p in points)
    high_z = max(p[1] for p in points)
    scale = WIDTH / (high_u - low_u)
    height = round((high_z - low_z) * scale)

    def flat(p):
        return (p[0] - low_u) * scale, (high_z - p[1]) * scale

    def path(segments):
        return "".join(
            f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}"
            for a, b in ((flat(a), flat(b)) for a, b in segments)
            if math.dist(a, b) > 0.6
        )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 {WIDTH + 40} {height + 40}" fill="none" stroke="currentColor" stroke-linecap="round">'
        f'<path class="section-beyond" stroke-width="0.7" d="{path(beyond)}"/>'
        f'<path class="section-cut" stroke-width="2.4" d="{path(cuts)}"/></svg>'
    )
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".svg"), "w") as handle:
        handle.write(svg)
    print(f"Section: {name} {len(cuts)} cut {len(beyond)} beyond {WIDTH}x{height}")
