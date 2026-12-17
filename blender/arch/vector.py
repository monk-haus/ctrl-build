import json
import math
import os

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

WIDTH, HEIGHT = 1600, 900
CREASE = math.radians(32)
SEE_THROUGH = ("glass", "pane", "window", "water", "pool")


def skipped(item):
    prefixes = ["atmosphere", *filter(None, os.environ.get("LINES_SKIP", "").split(","))]
    return any(item.name.startswith(prefix) for prefix in prefixes)


def clear(material_names):
    return any(word in name.lower() for name in material_names for word in SEE_THROUGH)


def visible(scene, depsgraph, eye, point):
    direction = point - eye
    distance = direction.length
    direction.normalize()
    origin = eye.copy()
    remaining = distance * 0.996 - 0.01
    for _ in range(6):
        hit, location, _, _, item, _ = scene.ray_cast(depsgraph, origin, direction, distance=remaining)
        if not hit:
            return True
        names = [slot.material.name for slot in item.material_slots if slot.material]
        if not clear(names):
            return False
        step = (location - origin).length + 0.002
        origin = location + direction * 0.002
        remaining -= step
        if remaining <= 0:
            return True
    return True


def project(scene, camera, point):
    view = world_to_camera_view(scene, camera, point)
    return view.x * WIDTH, (1 - view.y) * HEIGHT, view.z


def feature_edges(bm, eye, matrix):
    normal_matrix = matrix.to_3x3().inverted().transposed()
    for edge in bm.edges:
        faces = edge.link_faces
        a, b = matrix @ edge.verts[0].co, matrix @ edge.verts[1].co
        if len(faces) == 1:
            yield a, b
            continue
        if len(faces) != 2:
            continue
        n1 = (normal_matrix @ faces[0].normal).normalized()
        n2 = (normal_matrix @ faces[1].normal).normalized()
        if n1.angle(n2, 0) > CREASE:
            yield a, b
            continue
        middle = (a + b) / 2
        view = (eye - middle).normalized()
        if n1.dot(view) * n2.dot(view) < 0:
            yield a, b


def export(folder, name):
    scene = bpy.context.scene
    camera = scene.camera
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eye = camera.matrix_world.translation.copy()
    groups = []
    for item in scene.objects:
        if item.type not in ("MESH", "CURVE") or skipped(item) or item.hide_render:
            continue
        evaluated = item.evaluated_get(depsgraph)
        bm = bmesh.new()
        bm.from_mesh(evaluated.to_mesh())
        evaluated.to_mesh_clear()
        segments = []
        low = math.inf
        for a, b in feature_edges(bm, eye, item.matrix_world):
            pa, pb = project(scene, camera, a), project(scene, camera, b)
            if pa[2] <= 0 or pb[2] <= 0:
                continue
            span = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
            if span < 0.6:
                continue
            steps = max(2, min(90, int(span / 6)))
            run = []
            for index in range(steps + 1):
                t = index / steps
                point = a.lerp(b, t)
                screen = project(scene, camera, point)
                inside = -40 < screen[0] < WIDTH + 40 and -40 < screen[1] < HEIGHT + 40
                if inside and visible(scene, depsgraph, eye, point):
                    run.append(screen)
                    low = min(low, point.z)
                elif run:
                    segments.append((run[0], run[-1]))
                    run = []
            if run:
                segments.append((run[0], run[-1]))
        bm.free()
        segments = [segment for segment in segments if math.hypot(segment[0][0] - segment[1][0], segment[0][1] - segment[1][1]) > 0.8]
        if segments:
            groups.append((low, item.name, segments))
    groups.sort(key=lambda group: group[0])
    paths = []
    for low, label, segments in groups:
        commands = "".join(f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" for a, b in segments)
        paths.append(f'<path d="{commands}"/>')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" preserveAspectRatio="xMidYMid slice" '
        f'fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round">{"".join(paths)}</svg>'
    )
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".svg"), "w") as handle:
        handle.write(svg)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "marks.json")) as handle:
        marks = json.load(handle).get(name)
    if marks:
        placed = []
        for label, location in marks:
            x, y, depth = project(scene, camera, Vector(location))
            placed.append({"label": label, "x": round(x / WIDTH, 4), "y": round(y / HEIGHT, 4)})
        with open(os.path.join(folder, name + ".json"), "w") as handle:
            json.dump(placed, handle)
    print(f"Vector: {name} {len(paths)} paths")
