import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh
import bpy
from mathutils import Vector, noise

import kit
import surfaces

SEA_LEVEL = -24.0


def headland():
    bm = bmesh.new()
    size, steps = 420.0, 260
    grid = []
    for row in range(steps + 1):
        line = []
        for column in range(steps + 1):
            x = -size / 2 + size * column / steps
            y = -size / 2 + size * row / steps + 60
            line.append(bm.verts.new((x, y, height(x, y))))
        grid.append(line)
    for row in range(steps):
        for column in range(steps):
            bm.faces.new((grid[row][column], grid[row][column + 1], grid[row + 1][column + 1], grid[row + 1][column]))
    land = kit.mesh_object("headland", bm, None, smooth=True, angle=1.2)
    cliff = land.vertex_groups.new(name="cliff")
    for vert in land.data.vertices:
        beyond = vert.co.y - edge(vert.co.x)
        hills = min(1.0, max(0.0, -vert.co.y - 30) / 30) * 0.5
        weight = max(min(1.0, max(0.0, beyond + 0.5) / 2.5), hills)
        if weight > 0:
            cliff.add([vert.index], weight, "REPLACE")
    land.data.materials.append(ground())
    simple = land.modifiers.new("dense", "SUBSURF")
    simple.subdivision_type = "SIMPLE"
    simple.levels = simple.render_levels = 2
    blocks = bpy.data.textures.new("blocks", "VORONOI")
    blocks.noise_scale = 3.5
    blocks.distance_metric = "DISTANCE"
    relief = land.modifiers.new("blocks", "DISPLACE")
    relief.texture, relief.strength, relief.texture_coords, relief.mid_level = blocks, 1.6, "GLOBAL", 0.5
    relief.vertex_group = "cliff"
    kit.displaced(land, 1.4, 0.7, detail=6).modifiers[-1].vertex_group = "cliff"
    return land


def bushes(material, count=900, seed=4):
    random = kit.seeded(seed)
    shapes = []
    for index in range(4):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for vert in bm.verts:
            wobble = 1 + noise.noise(vert.co * 1.7 + Vector((index * 3.1, 0, 0))) * 0.35
            vert.co = Vector((vert.co.x * wobble, vert.co.y * wobble, max(-0.2, vert.co.z) * wobble * 0.62))
        shapes.append(kit.mesh_object("bush", bm, material, smooth=True, angle=3.1).data)
    for item in [thing for thing in bpy.data.objects if thing.name.startswith("bush")]:
        bpy.data.objects.remove(item)
    placed = 0
    while placed < count:
        x, y = random.uniform(-160, 160), random.uniform(-140, 34)
        if -27 < x < 28 and -15 < y < 18.5:
            continue
        if y > edge(x) - 1.5:
            continue
        size = random.uniform(0.35, 1.3) * (1.4 if y < -30 else 1.0)
        holder = kit.link(bpy.data.objects.new("bush", random.choice(shapes)))
        holder.location = (x, y, height(x, y) - 0.15)
        holder.scale = (size * random.uniform(0.8, 1.4), size, size * random.uniform(0.8, 1.2))
        holder.rotation_euler.z = random.uniform(0, 6.28)
        placed += 1


def olive(x, y, base, bark, leaves, seed):
    random = kit.seeded(seed)
    trunk = bpy.data.curves.new("trunk", "CURVE")
    trunk.dimensions, trunk.bevel_depth, trunk.bevel_resolution = "3D", 0.14, 6
    line = trunk.splines.new("NURBS")
    points = [(0, 0, 0), (0.15, 0.05, 0.7), (-0.1, 0.2, 1.4), (0.2, 0.1, 2.0), (0.05, -0.1, 2.5)]
    line.points.add(len(points) - 1)
    for point, (px, py, pz) in zip(line.points, points):
        point.co = (x + px, y + py, base + pz, 1)
    line.use_endpoint_u = True
    line.order_u = 3
    trunk.materials.append(bark)
    kit.link(bpy.data.objects.new("trunk", trunk))
    bm = bmesh.new()
    for index in range(46):
        centre = Vector((x + random.gauss(0, 1.0), y + random.gauss(0, 1.0), base + 2.6 + random.gauss(0, 0.45)))
        made = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=random.uniform(0.35, 0.7))
        for vert in made["verts"]:
            wobble = 1 + noise.noise(vert.co * 3.0 + centre) * 0.45
            vert.co = centre + Vector((vert.co.x, vert.co.y, vert.co.z * 0.7)) * wobble
    kit.mesh_object("canopy", bm, leaves, smooth=True, angle=3.1)


def edge(x):
    return 16.4 + max(0.0, noise.noise(Vector((x * 0.03, 0.4, 0.2)))) * 4 - max(0.0, abs(x) - 30) * 0.55


def height(x, y):
    if -21 < x < 27 and -15 < y < 16.6:
        return -2.8
    beyond = y - edge(x)
    rough = noise.fractal(Vector((x * 0.08, y * 0.08, 0.3)), 0.6, 2.0, 6)
    if beyond <= 0:
        rise = max(0.0, -y - 24) * 0.09
        return -0.06 + rise + rough * (0.05 + min(1.0, max(0.0, -y - 14) / 20) * 0.8)
    drop = min(-SEA_LEVEL + 6, beyond ** 1.18 * 2.6)
    ledges = noise.fractal(Vector((x * 0.15, y * 0.05, 1.7)), 0.7, 2.1, 6) * 2.2
    return -0.06 - drop + ledges * min(1.0, beyond / 3)


def ground():
    shader = surfaces.Shader("ground")
    shader.tree.nodes.remove(shader.surface)
    geometry = shader.node("ShaderNodeNewGeometry")
    separate = shader.node("ShaderNodeSeparateXYZ")
    shader.feed(geometry.outputs["Normal"], separate.inputs[0])
    patch = shader.noise(0.6, 4, 0.6)
    flat = shader.remap(shader.math("ADD", separate.outputs["Z"], shader.math("MULTIPLY", patch, 0.25)), 0.8, 0.92, 0.0, 1.0)
    mixer = shader.node("ShaderNodeMixShader")
    shader.feed(flat, mixer.inputs[0])
    surfaces.rock("cliff", "#857360", into=shader)
    shader.tree.links.new(shader.surface.outputs[0], mixer.inputs[1])
    surfaces.gravel("earth", "#9a8a6c", into=shader)
    shader.tree.links.new(shader.surface.outputs[0], mixer.inputs[2])
    shader.tree.links.new(mixer.outputs[0], shader.output.inputs["Surface"])
    return shader.material


def glazing(name, x_range, y, z_range, bronze, pane, spacing=2.4, depth=0.14):
    x0, x1 = x_range
    z0, z1 = z_range
    kit.box(name + "-glass", (x0, y - 0.01, z0), (x1, y + 0.01, z1), pane)
    count = max(1, round((x1 - x0) / spacing))
    for index in range(count + 1):
        x = x0 + (x1 - x0) * index / count
        kit.box(name + "-mullion", (x - 0.03, y - depth / 2, z0), (x + 0.03, y + depth / 2, z1), bronze)
    kit.box(name + "-head", (x0, y - depth / 2, z1 - 0.06), (x1, y + depth / 2, z1), bronze)
    kit.box(name + "-sill", (x0, y - depth / 2, z0), (x1, y + depth / 2, z0 + 0.05), bronze)


def lounger(x, y, frame, cushion, turn=0.0):
    pieces = [
        kit.box("lounger", (x - 0.35, y - 1.0, 0.0), (x + 0.35, y + 1.0, 0.28), frame, bevel=0.01),
        kit.box("cushion", (x - 0.33, y - 0.98, 0.28), (x + 0.33, y + 0.6, 0.4), cushion, bevel=0.05),
    ]
    back = kit.box("cushion", (x - 0.33, y + 0.5, 0.3), (x + 0.33, y + 0.62, 0.95), cushion, bevel=0.05)
    back.rotation_euler.x = math.radians(-28)
    back.location = (0, 0, 0)
    return pieces + [back]


def interior(stone, plaster, oak, sofa, rug, warm):
    kit.box("floor", (-13.6, -3.6, 0.0), (9.6, 3.9, 0.02), stone)
    kit.box("ceiling", (-13.6, -3.6, 3.5), (9.6, 3.9, 3.56), plaster)
    kit.box("back", (-13.6, -3.6, 0.0), (9.6, -3.55, 3.5), plaster)
    kit.box("sofa-base", (-7.0, -2.6, 0.02), (-2.6, -1.6, 0.42), sofa, bevel=0.08)
    kit.box("sofa-back", (-7.0, -2.75, 0.3), (-2.6, -2.45, 0.82), sofa, bevel=0.1)
    kit.box("sofa-arm", (-7.2, -2.75, 0.2), (-6.9, -1.6, 0.62), sofa, bevel=0.1)
    kit.cylinder("table", (-4.8, -0.4, 0.02), 0.7, 0.34, stone, bevel=0.03)
    kit.plane("rug", (-7.8, -2.9), (-1.8, 0.8), 0.025, rug)
    kit.box("dining", (1.0, -1.4, 0.72), (4.6, -0.3, 0.77), oak, bevel=0.005)
    for leg in ((1.2, -1.2), (4.4, -1.2), (1.2, -0.5), (4.4, -0.5)):
        kit.box("leg", (leg[0] - 0.03, leg[1] - 0.03, 0.02), (leg[0] + 0.03, leg[1] + 0.03, 0.72), oak)
    kit.box("bench", (5.5, -3.55, 0.02), (9.2, -3.0, 0.45), stone)
    for x in (-5.0, 2.8, 7.4):
        kit.area((x, -1.0, 3.45), (x, -1.0, 0), (1.4, 1.4), warm, color="#ffd2a1")


def build(dusk=False):
    stone = surfaces.travertine()
    paving = surfaces.travertine("paving", "#dccfb7", joints=(1.2, 0.6))
    plaster = surfaces.plaster("lime", "#ebe4d8")
    bronze = surfaces.metal("bronze", "#3a3027", 0.38)
    pane = surfaces.glass()
    pool = surfaces.pool("pool", "#3a8e96")
    oak = surfaces.oak_planks("oak", "#9c7752")
    sofa = surfaces.boucle("sofa", "#e6dfd2")
    rug = surfaces.linen("rug", "#d8cdb9", 0.0)
    cushion = surfaces.linen("cushion", "#efe9de", 0.0)
    scrub = surfaces.foliage("scrub", "#6f6a4a")
    headland()
    bushes(scrub)
    sea = kit.plane("sea", (-3000, -400), (3000, 4000), SEA_LEVEL, surfaces.sea("sea", "#0f3442"))

    kit.box("lower-west", (-14.0, -4.0, 0.0), (-13.6, 4.0, 3.6), stone)
    kit.box("lower-east", (9.6, -4.0, 0.0), (10.0, 4.0, 3.6), stone)
    kit.box("lower-back", (-14.0, -4.0, 0.0), (10.0, -3.6, 3.6), stone)
    kit.box("lower-roof", (-14.6, -4.6, 3.56), (10.6, 5.9, 4.0), stone)
    glazing("lower", (-13.6, 9.6), 3.9, (0.02, 3.56), bronze, pane)
    kit.box("upper-floor", (-4.0, -6.0, 4.0), (18.0, 1.6, 4.3), stone)
    kit.box("upper-back", (-4.0, -6.0, 4.3), (18.0, -5.6, 7.4), stone)
    kit.box("upper-west", (-4.0, -6.0, 4.3), (-3.6, 1.6, 7.4), stone)
    kit.box("upper-east", (17.6, -6.0, 4.3), (18.0, 1.6, 7.4), stone)
    kit.box("upper-roof", (-4.5, -6.5, 7.4), (18.5, 3.2, 7.75), stone)
    kit.box("upper-ceiling", (-3.6, -5.6, 7.32), (17.6, 1.4, 7.4), plaster)
    kit.box("upper-inner", (-3.6, -5.6, 4.3), (17.6, -5.5, 7.32), plaster)
    glazing("upper", (-3.6, 17.6), 1.4, (4.3, 7.32), bronze, pane, spacing=2.75)
    kit.box("stair-wall", (-22.0, -12.0, 0.0), (-14.0, -11.4, 1.1), stone)

    kit.box("terrace-west", (-20.0, 3.9, -0.4), (-12.6, 15.9, 0.0), paving)
    kit.box("terrace-east", (6.6, 3.9, -0.4), (26.0, 15.9, 0.0), paving)
    kit.box("terrace-front", (-12.6, 3.9, -0.4), (6.6, 6.4, 0.0), paving)
    kit.box("pool-floor", (-12.6, 6.4, -1.5), (6.6, 15.6, -1.4), surfaces.plaster("pool-render", "#c9dfdc", 0.05))
    kit.box("pool-wall-a", (-12.7, 6.3, -1.5), (-12.6, 15.9, 0.0), paving)
    kit.box("pool-wall-b", (6.6, 6.3, -1.5), (6.7, 15.9, 0.0), paving)
    kit.box("pool-edge", (-12.6, 15.6, -2.2), (6.6, 15.9, -0.09), paving)
    kit.box("pool-water", (-12.6, 6.4, -1.4), (6.6, 15.6, -0.07), pool)
    kit.box("catch", (-12.6, 15.9, -2.4), (6.6, 16.6, -2.2), paving)
    kit.box("back-paving", (-26.0, -14.0, -0.4), (26.0, -4.0, 0.0), surfaces.gravel())
    for x in (-10.5, -8.4):
        lounger(x + 4.5, 5.15, bronze, cushion)
    kit.box("bench", (-19.5, 15.4, 0.0), (-13.5, 16.0, 0.45), stone)
    kit.atmosphere(surfaces.haze("haze", 0.00035, "#e8edf2"), (-900, -300, -30), (900, 1400, 120))
    interior(stone, plaster, oak, sofa, rug, 120 if dusk else 25)
    kit.box("upper-bed", (8.0, -5.4, 4.3), (11.0, -3.0, 4.8), cushion, bevel=0.08)


def golden():
    kit.sky(19.0, 58, 0.32, air=1.0, dust=0.9)
    kit.sun(19.0, 58, 7.5, 0.6, "#ffd8ad")
    kit.exposure(-0.35)


def shots(folder, width, wanted):
    def hero():
        kit.camera((-19.0, 9.5, 0.62), (20.0, 15.0, 0.2), 24, shift=(0.0, 0.1))

    def dusk():
        golden_off = [thing for thing in bpy.data.objects if thing.name.startswith(("sun", "area"))]
        for thing in golden_off:
            if thing.name.startswith("sun"):
                thing.data.energy = 0.0
            else:
                thing.data.energy *= 9
        kit.sky(-2.0, 58, 0.9, air=1.0, dust=1.2)
        kit.exposure(0.9)
        kit.camera((-2.0, 30.0, 1.3), (-1.0, 0.0, 2.6), 30, shift=(0.0, 0.06))

    def terrace():
        kit.camera((-14.8, 16.6, 1.55), (6.0, 1.0, 1.0), 22, shift=(0.0, 0.02))

    def inside():
        kit.camera((-11.8, -2.9, 1.45), (4.0, 6.0, 1.1), 20)

    def detail():
        kit.camera((24.0, 6.0, 1.6), (15.0, -1.0, 5.4), 45)

    def stone():
        kit.portrait()
        kit.camera((12.4, 3.4, 1.1), (10.4, 1.2, 4.2), 45)

    def pool_edge():
        kit.portrait()
        kit.camera((-3.0, 7.6, 1.35), (-2.0, 30.0, -3.2), 30)

    def bedroom():
        kit.camera((14.6, -4.9, 5.6), (3.0, 1.6, 5.3), 22)

    def shadow():
        kit.portrait()
        kit.camera((-9.5, 2.6, 1.15), (-8.6, -1.4, 0.1), 28)

    kit.shoot(folder, {"alba-hero": hero, "alba-terrace": terrace, "alba-inside": inside, "alba-detail": detail, "alba-dusk": dusk, "alba-stone": stone, "alba-pool": pool_edge, "alba-bedroom": bedroom, "alba-shadow": shadow}, wanted)


if __name__ == "__main__":
    folder, width, samples, wanted = kit.arguments()
    kit.reset(width, width * 9 // 16, samples)
    build()
    if os.environ.get("CLEAR"):
        bpy.data.objects.remove(bpy.data.objects["atmosphere"])
    golden()
    shots(folder, width, wanted)
