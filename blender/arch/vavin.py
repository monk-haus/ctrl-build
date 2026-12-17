import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh
import bpy
from mathutils import Matrix, Vector

import kit
import surfaces

WIDTH, DEPTH, HEIGHT = 7.2, 5.6, 3.3
WINDOWS = (-1.75, 1.75)


def herringbone(tone):
    random = kit.seeded(11)
    length, width, gap = 0.6, 0.1, 0.0015
    turn = Matrix.Rotation(math.radians(45), 3, "Z")
    for name, horizontal, grain in (("planks-a", True, 0.785), ("planks-b", False, -0.785)):
        bm = bmesh.new()
        layer = bm.faces.layers.float.new("tone")
        for column in range(-14, 15):
            for k in range(-70, 71):
                origin = Vector((column * length + k * width, -column * length + k * width, 0))
                if horizontal:
                    low, high = origin, origin + Vector((length, width, 0))
                else:
                    low = origin + Vector((length, width - length, 0))
                    high = origin + Vector((length + width, width, 0))
                centre = turn @ ((low + high) / 2)
                if abs(centre.x) > WIDTH / 2 + 0.4 or abs(centre.y) > DEPTH / 2 + 0.6:
                    continue
                made = bmesh.ops.create_cube(bm, size=1.0)
                size = high - low
                value = random.random()
                for vert in made["verts"]:
                    local = Vector((vert.co.x * (size.x - gap), vert.co.y * (size.y - gap), vert.co.z * 0.02 - 0.01))
                    vert.co = turn @ (local + (low + high) / 2)
                for face in {face for vert in made["verts"] for face in vert.link_faces}:
                    face[layer] = value
        kit.mesh_object(name, bm, surfaces.herringbone_oak(name, tone, grain))


def room(plaster, trim, oak, stone_dark, mirror_surface, glass, outside):
    herringbone("#a27b52")
    kit.box("ceiling", (-WIDTH / 2, -DEPTH / 2, HEIGHT), (WIDTH / 2, DEPTH / 2, HEIGHT + 0.2), plaster)
    kit.box("wall-back", (-WIDTH / 2, -DEPTH / 2 - 0.2, 0), (WIDTH / 2, -DEPTH / 2, HEIGHT), plaster)
    kit.box("wall-left", (-WIDTH / 2 - 0.2, -DEPTH / 2, 0), (-WIDTH / 2, DEPTH / 2, HEIGHT), plaster)
    kit.box("wall-right", (WIDTH / 2, -DEPTH / 2, 0), (WIDTH / 2 + 0.2, DEPTH / 2, HEIGHT), plaster)
    front = DEPTH / 2
    opening = 0.66
    edges = [-WIDTH / 2]
    for centre in WINDOWS:
        edges += [centre - opening, centre + opening]
    edges.append(WIDTH / 2)
    for left, right in zip(edges[::2], edges[1::2]):
        kit.box("pier", (left, front, 0), (right, front + 0.45, HEIGHT), plaster)
    for centre in WINDOWS:
        kit.box("lintel", (centre - opening, front, 2.85), (centre + opening, front + 0.45, HEIGHT), plaster)
        kit.box("sill", (centre - opening, front, 0), (centre + opening, front + 0.45, 0.02), plaster)
        window(centre, opening, front + 0.3, trim, glass)
    for x0, x1 in ((-WIDTH / 2, WIDTH / 2),):
        kit.box("skirting", (x0, -DEPTH / 2, 0), (x1, -DEPTH / 2 + 0.02, 0.16), trim)
    kit.box("skirting-l", (-WIDTH / 2, -DEPTH / 2, 0), (-WIDTH / 2 + 0.02, DEPTH / 2, 0.16), trim)
    kit.box("skirting-r", (WIDTH / 2 - 0.02, -DEPTH / 2, 0), (WIDTH / 2, DEPTH / 2, 0.16), trim)
    cornice(trim)
    panels(trim)
    fireplace(stone_dark, mirror_surface, trim)
    street(outside)


def window(centre, opening, y, trim, glass):
    inner = opening - 0.02
    kit.box("frame-l", (centre - inner, y - 0.04, 0.02), (centre - inner + 0.06, y + 0.04, 2.83), trim)
    kit.box("frame-r", (centre + inner - 0.06, y - 0.04, 0.02), (centre + inner, y + 0.04, 2.83), trim)
    kit.box("frame-m", (centre - 0.035, y - 0.04, 0.02), (centre + 0.035, y + 0.04, 2.83), trim)
    kit.box("frame-t", (centre - inner, y - 0.04, 2.77), (centre + inner, y + 0.04, 2.85), trim)
    for z in (0.95, 1.6, 2.2):
        kit.box("bar", (centre - inner, y - 0.02, z - 0.015), (centre + inner, y + 0.02, z + 0.015), trim)
    kit.box("rail", (centre - inner, y - 0.04, 0.02), (centre + inner, y + 0.04, 0.2), trim)
    kit.box("glass", (centre - inner, y - 0.004, 0.02), (centre + inner, y + 0.004, 2.83), glass)
    kit.box("balcony", (centre - opening - 0.1, y + 0.45, 0.95), (centre + opening + 0.1, y + 0.5, 1.0), surfaces.metal("iron", "#1d1c1a", 0.5))
    for index in range(15):
        x = centre - opening + index * (2 * opening) / 14
        kit.box("baluster", (x - 0.008, y + 0.45, 0.02), (x + 0.008, y + 0.48, 0.95), bpy.data.materials["iron"])


def cornice(trim):
    for depth, height in ((0.04, 0.22), (0.08, 0.14), (0.12, 0.07)):
        kit.box("cornice-b", (-WIDTH / 2, -DEPTH / 2, HEIGHT - height), (WIDTH / 2, -DEPTH / 2 + depth, HEIGHT), trim)
        kit.box("cornice-l", (-WIDTH / 2, -DEPTH / 2, HEIGHT - height), (-WIDTH / 2 + depth, DEPTH / 2, HEIGHT), trim)
        kit.box("cornice-r", (WIDTH / 2 - depth, -DEPTH / 2, HEIGHT - height), (WIDTH / 2, DEPTH / 2, HEIGHT), trim)
        kit.box("cornice-f", (-WIDTH / 2, DEPTH / 2 - depth, HEIGHT - height), (WIDTH / 2, DEPTH / 2, HEIGHT), trim)


def frame(name, low, high, axis, offset, trim, bar=0.035):
    (a0, z0), (a1, z1) = low, high
    def piece(p0, p1):
        if axis == "y":
            return kit.box(name, (p0[0], offset, p0[1]), (p1[0], offset + 0.02, p1[1]), trim)
        return kit.box(name, (offset, p0[0], p0[1]), (offset + 0.02, p1[0], p1[1]), trim)
    piece((a0, z0), (a1, z0 + bar))
    piece((a0, z1 - bar), (a1, z1))
    piece((a0, z0), (a0 + bar, z1))
    piece((a1 - bar, z0), (a1, z1))


def panels(trim):
    back = -DEPTH / 2 + 0.005
    for x0, x1 in ((-3.3, -1.75), (1.75, 3.3)):
        frame("panel", (x0, 0.35), (x1, 0.95), "y", back, trim)
        frame("panel", (x0, 1.15), (x1, 2.75), "y", back, trim)
    side = WIDTH / 2 - 0.025
    for y0, y1 in ((-2.4, -0.6), (-0.3, 1.5)):
        frame("panel", (y0, 0.35), (y1, 0.95), "x", side, trim)
        frame("panel", (y0, 1.15), (y1, 2.75), "x", side, trim)
    door_x = -WIDTH / 2
    kit.box("door", (door_x, 0.6, 0.0), (door_x + 0.06, 1.9, 2.6), trim)
    frame("door-panel", (0.75, 1.4), (1.75, 2.45), "x", door_x + 0.06, trim)
    frame("door-panel", (0.75, 0.2), (1.75, 1.2), "x", door_x + 0.06, trim)
    kit.box("architrave", (door_x, 0.48, 0.0), (door_x + 0.08, 2.02, 2.72), trim)


def fireplace(stone, mirror_surface, trim):
    back = -DEPTH / 2
    kit.box("mantel-l", (-0.75, back, 0), (-0.55, back + 0.28, 1.05), stone)
    kit.box("mantel-r", (0.55, back, 0), (0.75, back + 0.28, 1.05), stone)
    kit.box("mantel-top", (-0.85, back, 1.05), (0.85, back + 0.34, 1.12), stone)
    kit.box("hearth", (-0.85, back, 0), (0.85, back + 0.5, 0.025), stone)
    kit.box("firebox", (-0.55, back, 0.02), (0.55, back + 0.05, 0.85), surfaces.painted("soot", "#141210", 0.9))
    kit.box("mirror", (-0.78, back + 0.01, 1.2), (0.78, back + 0.03, 2.75), mirror_surface)
    frame("mirror-frame", (-0.8, 1.18), (0.8, 2.77), "y", back + 0.03, trim, 0.05)


def street(outside):
    kit.box("facade", (-40, 24, -12), (40, 25, 11), outside)
    kit.box("roofs", (-40, 25, 11), (40, 30, 14.5), surfaces.metal("zinc", "#6f7476", 0.45))
    glazing = surfaces.painted("dark-glass", "#2b2f31", 0.15)
    for row in range(5):
        for column in range(-10, 11):
            x, z = column * 3.4, -10 + row * 4.2
            kit.box("opposite", (x - 0.65, 23.9, z), (x + 0.65, 24.0, z + 2.6), glazing)


def arc_extrusion(name, radius, sweep, profile, material, centre, z):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    spline = curve.splines.new("POLY")
    steps = 48
    spline.points.add(steps)
    for index, point in enumerate(spline.points):
        angle = -sweep / 2 + sweep * index / steps
        point.co = (centre[0] + math.sin(angle) * radius, centre[1] - math.cos(angle) * radius, z, 1)
    shape = bpy.data.curves.new(name + "-profile", "CURVE")
    shape.dimensions = "2D"
    outline = shape.splines.new("POLY")
    outline.points.add(len(profile) - 1)
    for point, (px, py) in zip(outline.points, profile):
        point.co = (px, py, 0, 1)
    outline.use_cyclic_u = True
    holder = kit.link(bpy.data.objects.new(name + "-profile", shape))
    curve.bevel_mode = "OBJECT"
    curve.bevel_object = holder
    curve.use_fill_caps = True
    curve.materials.append(material)
    item = kit.link(bpy.data.objects.new(name, curve))
    bpy.context.view_layer.objects.active = item
    return item


def rounded(width, height, radius, steps=8):
    points = []
    corners = ((width / 2 - radius, height / 2 - radius, 0), (-width / 2 + radius, height / 2 - radius, 90), (-width / 2 + radius, -height / 2 + radius, 180), (width / 2 - radius, -height / 2 + radius, 270))
    for cx, cy, start in corners:
        for step in range(steps + 1):
            angle = math.radians(start + 90 * step / steps)
            points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
    return points


def furniture(boucle, travertine, walnut, ceramic, wool, linen, canvas):
    arc_extrusion("seat", 2.6, math.radians(84), rounded(0.95, 0.42, 0.16), boucle, (0.25, 1.75), 0.22)
    arc_extrusion("back", 3.15, math.radians(88), rounded(0.32, 0.8, 0.14), boucle, (0.25, 1.75), 0.46)
    rug = kit.box("rug", (-2.6, -1.9, 0.0), (2.0, 1.2, 0.018), wool, bevel=0.008)
    kit.cylinder("table", (0.25, 0.45, 0.0), 0.58, 0.36, travertine, bevel=0.025)
    fluted_table((2.75, 0.55), walnut)
    vase((0.1, 0.5, 0.36), ceramic, 0.11, 0.34)
    vase((0.45, 0.3, 0.36), ceramic, 0.07, 0.2)
    book = kit.box("book", (0.25, 0.63, 0.36), (0.6, 0.9, 0.4), surfaces.painted("cloth", "#2f2a25", 0.7), bevel=0.003)
    leaning = kit.box("art", (2.4, -DEPTH / 2 + 0.06, 0.16), (3.4, -DEPTH / 2 + 0.1, 1.4), canvas)
    leaning.rotation_euler.x = math.radians(-6)
    for centre in WINDOWS:
        curtain(centre + 0.82, linen)
        curtain(centre - 0.82, linen)


def fluted_table(position, walnut):
    bm = bmesh.new()
    made = bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=0.21, radius2=0.21, depth=0.52)
    for vert in made["verts"]:
        angle = math.atan2(vert.co.y, vert.co.x)
        depth = 1 - 0.07 * (0.5 + 0.5 * math.cos(angle * 16))
        vert.co.x *= depth
        vert.co.y *= depth
        vert.co.z += 0.26
    bmesh.ops.translate(bm, vec=Vector((position[0], position[1], 0)), verts=bm.verts)
    kit.mesh_object("fluted", bm, walnut, smooth=True, angle=1.0)
    kit.cylinder("fluted-top", (position[0], position[1], 0.52), 0.26, 0.03, walnut, bevel=0.01)


def vase(position, material, radius, height):
    bm = bmesh.new()
    profile = [(0.0, 0.0), (radius * 0.7, 0.0), (radius, height * 0.3), (radius * 0.85, height * 0.75), (radius * 0.45, height * 0.92), (radius * 0.5, height)]
    rings = []
    for px, pz in profile:
        rings.append([bm.verts.new((position[0] + math.cos(a) * px, position[1] + math.sin(a) * px, position[2] + pz)) for a in [i * math.tau / 40 for i in range(40)]])
    for lower, upper in zip(rings, rings[1:]):
        for index in range(40):
            bm.faces.new((lower[index], lower[(index + 1) % 40], upper[(index + 1) % 40], upper[index]))
    kit.mesh_object("vase", bm, material, smooth=True, angle=1.2)


def curtain(x, linen):
    bm = bmesh.new()
    columns, rows = 60, 30
    grid = []
    for row in range(rows + 1):
        z = 0.02 + (3.0 - 0.02) * row / rows
        line = []
        for column in range(columns + 1):
            offset = -0.22 + 0.44 * column / columns
            y = DEPTH / 2 - 0.12 + math.sin(column / columns * math.tau * 4.5) * 0.06
            line.append(bm.verts.new((x + offset, y, z)))
        grid.append(line)
    for row in range(rows):
        for column in range(columns):
            bm.faces.new((grid[row][column], grid[row][column + 1], grid[row + 1][column + 1], grid[row + 1][column]))
    kit.mesh_object("curtain", bm, linen, smooth=True, angle=3.1)


def build():
    plaster = surfaces.plaster("wall", "#ebe5da", 0.06)
    trim = surfaces.painted("trim", "#e8e2d6", 0.55)
    oak = surfaces.herringbone_oak()
    stone_dark = surfaces.marble("mantel", "#e4ded5", "#9c9183")
    mirror_surface = surfaces.mirror()
    glass = surfaces.glass("pane", "#f2f4f3")
    outside = surfaces.travertine("street-stone", "#d9ccb6")
    room(plaster, trim, oak, stone_dark, mirror_surface, glass, outside)
    furniture(surfaces.boucle("boucle", "#ece6da"), surfaces.travertine("table-stone", "#d5c4a6"), surfaces.walnut(), surfaces.ceramic(), surfaces.wool("rug", "#d4c8b4"), surfaces.linen("curtain", "#efe8dc", 0.55), surfaces.canvas())
    if os.environ.get("DUST"):
        kit.atmosphere(surfaces.haze("dust", 0.006, "#fff6ea"), (-WIDTH / 2, -DEPTH / 2, 0), (WIDTH / 2, DEPTH / 2 + 0.5, HEIGHT))
    kit.sky(34.0, 18, 0.7, dust=0.6)
    kit.sun(34.0, 18, 10.0, 0.5, "#ffe4c2")
    kit.exposure(0.9)


def shots(folder, wanted):
    def wide():
        kit.camera((-3.3, -2.5, 1.4), (0.9, 1.0, 1.05), 17, shift=(0.0, 0.03))

    def windows():
        kit.camera((-0.2, -2.2, 1.5), (0.1, 3.0, 1.45), 24, shift=(0.0, 0.08))

    def detail():
        kit.camera((-1.3, 1.9, 0.75), (0.3, 0.4, 0.3), 40, focus=2.1, fstop=2.8)

    def mantel():
        kit.camera((2.9, 2.2, 1.5), (-0.3, -DEPTH / 2, 1.3), 26)

    def curtain():
        kit.portrait()
        kit.camera((-0.4, 1.5, 1.35), (-0.93, 2.8, 1.65), 50, focus=1.4, fstop=2.8)

    def floor():
        kit.portrait()
        kit.camera((-1.1, -1.2, 1.7), (-1.3, 1.1, 0.0), 28)

    def cornice():
        kit.portrait()
        kit.camera((1.9, -0.2, 1.6), (3.6, 2.8, 3.3), 28)

    kit.shoot(folder, {"vavin-wide": wide, "vavin-windows": windows, "vavin-detail": detail, "vavin-mantel": mantel, "vavin-curtain": curtain, "vavin-floor": floor, "vavin-cornice": cornice}, wanted)


if __name__ == "__main__":
    folder, width, samples, wanted = kit.arguments()
    kit.reset(width, width * 9 // 16, samples)
    build()
    shots(folder, wanted)
