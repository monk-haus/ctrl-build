import math
import os

import bmesh
import bpy
from mathutils import Vector

from vector import feature_edges, skipped

WIDTH = 1600


def bounds():
    x0, y0, x1, y1 = (float(value) for value in os.environ["PLAN_BOUNDS"].split(","))
    return x0, y0, x1, y1


def covered(scene, depsgraph, point, cut):
    origin = Vector((point.x, point.y, cut))
    height = cut - point.z - 0.01
    if height <= 0:
        return False
    hit, *_ = scene.ray_cast(depsgraph, origin, Vector((0, 0, -1)), distance=height)
    return hit


def export(folder, name):
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    cut = float(os.environ.get("PLAN_CUT", "1.2"))
    x0, y0, x1, y1 = bounds()
    scale = WIDTH / (x1 - x0)
    height = round((y1 - y0) * scale)

    def place(point):
        return (point.x - x0) * scale, (y1 - point.y) * scale

    sections = []
    below = []
    for item in scene.objects:
        if item.type not in ("MESH", "CURVE") or skipped(item) or item.hide_render:
            continue
        evaluated = item.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        evaluated.to_mesh_clear()
        bm.transform(item.matrix_world)
        low = min((vert.co.z for vert in bm.verts), default=0)
        high = max((vert.co.z for vert in bm.verts), default=0)
        if low < cut < high:
            sliced = bm.copy()
            result = bmesh.ops.bisect_plane(sliced, geom=sliced.verts[:] + sliced.edges[:] + sliced.faces[:], plane_co=(0, 0, cut), plane_no=(0, 0, 1))
            for element in result["geom_cut"]:
                if isinstance(element, bmesh.types.BMEdge):
                    sections.append((place(element.verts[0].co), place(element.verts[1].co)))
            sliced.free()
        eye = Vector((0, 0, 1000))
        for a, b in feature_edges(bm, eye, item.matrix_world.inverted() @ item.matrix_world):
            if a.z >= cut and b.z >= cut:
                continue
            if abs(a.x - b.x) < 1e-4 and abs(a.y - b.y) < 1e-4:
                continue
            steps = max(2, min(60, int((a - b).length / 0.08)))
            run = []
            for index in range(steps + 1):
                point = a.lerp(b, index / steps)
                if point.z < cut and not covered(scene, depsgraph, point, cut):
                    run.append(place(point))
                elif run:
                    below.append((run[0], run[-1]))
                    run = []
            if run:
                below.append((run[0], run[-1]))
        bm.free()

    def path(segments):
        return "".join(f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" for a, b in segments if math.dist(a, b) > 0.6)

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" fill="none" stroke="currentColor" stroke-linecap="round">'
        f'<path class="plan-below" stroke-width="0.7" d="{path(below)}"/>'
        f'<path class="plan-cut" stroke-width="2.4" d="{path(sections)}"/></svg>'
    )
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".svg"), "w") as handle:
        handle.write(svg)
    print(f"Plan: {name} {len(sections)} cut {len(below)} below")
