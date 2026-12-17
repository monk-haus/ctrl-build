import bpy

from kit import linear


def begin(name, into):
    if into is None:
        return Shader(name)
    into.surface = into.node("ShaderNodeBsdfPrincipled")
    return into


class Shader:
    def __init__(self, name):
        self.material = bpy.data.materials.new(name)
        self.material.use_nodes = True
        self.tree = self.material.node_tree
        self.surface = next(node for node in self.tree.nodes if node.type == "BSDF_PRINCIPLED")
        self.output = next(node for node in self.tree.nodes if node.type == "OUTPUT_MATERIAL")
        self.where = self.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def node(self, kind, **values):
        made = self.tree.nodes.new(kind)
        for key, value in values.items():
            if key in made.inputs:
                made.inputs[key].default_value = value
            else:
                setattr(made, key, value)
        return made

    def feed(self, socket, target):
        if isinstance(socket, str):
            target.default_value = linear(socket)
        elif isinstance(socket, (int, float)):
            target.default_value = socket
        elif isinstance(socket, tuple):
            target.default_value = socket
        else:
            self.tree.links.new(socket, target)

    def mapped(self, scale=(1, 1, 1), rotation=(0, 0, 0), source=None):
        made = self.node("ShaderNodeMapping")
        made.inputs["Scale"].default_value = scale
        made.inputs["Rotation"].default_value = rotation
        self.feed(source or self.where, made.inputs["Vector"])
        return made.outputs["Vector"]

    def noise(self, scale, detail=4.0, roughness=0.55, distortion=0.0, source=None, colour=False):
        made = self.node("ShaderNodeTexNoise", Scale=scale, Detail=detail, Roughness=roughness, Distortion=distortion)
        self.feed(source or self.where, made.inputs["Vector"])
        return made.outputs["Color" if colour else "Fac"]

    def voronoi(self, scale, source=None, output="Distance", randomness=1.0):
        made = self.node("ShaderNodeTexVoronoi", Scale=scale, Randomness=randomness)
        self.feed(source or self.where, made.inputs["Vector"])
        return made.outputs[output]

    def waves(self, scale, direction="Z", profile="SIN", distortion=0.0, detail=2.0, source=None, kind="BANDS"):
        made = self.node("ShaderNodeTexWave", Scale=scale, Distortion=distortion, Detail=detail)
        made.wave_type = kind
        if kind == "BANDS":
            made.bands_direction = direction
        else:
            made.rings_direction = direction
        made.wave_profile = profile
        self.feed(source or self.where, made.inputs["Vector"])
        return made.outputs["Fac"]

    def bricks(self, scale, width, height, mortar, source=None, offset=0.5, squash=1.0):
        made = self.node("ShaderNodeTexBrick", Scale=scale, **{"Mortar Size": mortar, "Brick Width": width, "Row Height": height})
        made.offset = offset
        made.squash = squash
        made.inputs["Color1"].default_value = (0, 0, 0, 1)
        made.inputs["Color2"].default_value = (1, 1, 1, 1)
        made.inputs["Mortar"].default_value = (0, 0, 0, 1)
        self.feed(source or self.where, made.inputs["Vector"])
        return made.outputs["Color"], made.outputs["Fac"]

    def math(self, operation, first, second=0.0, clamp=False):
        made = self.node("ShaderNodeMath")
        made.operation = operation
        made.use_clamp = clamp
        self.feed(first, made.inputs[0])
        self.feed(second, made.inputs[1])
        return made.outputs[0]

    def remap(self, value, low, high, to_low, to_high):
        made = self.node("ShaderNodeMapRange")
        made.inputs["From Min"].default_value = low
        made.inputs["From Max"].default_value = high
        made.inputs["To Min"].default_value = to_low
        made.inputs["To Max"].default_value = to_high
        self.feed(value, made.inputs["Value"])
        return made.outputs["Result"]

    def ramp(self, value, stops, interpolation="LINEAR"):
        made = self.node("ShaderNodeValToRGB")
        made.color_ramp.interpolation = interpolation
        elements = made.color_ramp.elements
        while len(elements) < len(stops):
            elements.new(0.5)
        for element, (position, colour) in zip(elements, stops):
            element.position = position
            element.color = linear(colour)
        self.feed(value, made.inputs["Fac"])
        return made.outputs["Color"]

    def mix(self, factor, first, second, blend="MIX"):
        made = self.node("ShaderNodeMix")
        made.data_type = "RGBA"
        made.blend_type = blend
        self.feed(factor, made.inputs[0])
        self.feed(first, made.inputs[6])
        self.feed(second, made.inputs[7])
        return made.outputs[2]

    def bump(self, height, strength, distance=0.01, normal=None):
        made = self.node("ShaderNodeBump", Strength=strength, Distance=distance)
        self.feed(height, made.inputs["Height"])
        if normal is not None:
            self.feed(normal, made.inputs["Normal"])
        return made.outputs["Normal"]

    def set(self, **values):
        for key, value in values.items():
            target = self.surface.inputs[key.replace("_", " ")]
            if isinstance(value, str):
                target.default_value = linear(value)
            else:
                self.feed(value, target)
        return self.material


def travertine(name="travertine", tone="#d8c9ae", joints=None):
    shader = Shader(name)
    drift = shader.noise(0.7, 3, 0.5)
    veins = shader.noise(3.0, 8, 0.62, source=shader.mapped((0.06, 0.06, 4.0)))
    layered = shader.math("ADD", shader.math("MULTIPLY", veins, 0.65), shader.math("MULTIPLY", drift, 0.35))
    pores = shader.voronoi(38.0, source=shader.mapped((1, 1, 3.4)))
    holes = shader.remap(pores, 0.04, 0.13, 0.0, 1.0)
    colour = shader.ramp(layered, [(0.25, shade(tone, 0.9)), (0.48, tone), (0.62, shade(tone, 1.05)), (0.78, shade(tone, 0.93))])
    colour = shader.mix(shader.math("SUBTRACT", 1.0, holes), colour, "#a08a69")
    fine = shader.noise(140.0, 2, 0.6)
    normal = shader.bump(holes, 0.55, 0.004)
    normal = shader.bump(fine, 0.08, 0.002, normal)
    if joints:
        tiles, seams = shader.bricks(1.0, joints[0], joints[1], 0.004, offset=0.5)
        separate = shader.node("ShaderNodeSeparateColor")
        shader.feed(tiles, separate.inputs[0])
        colour = shader.mix(shader.math("MULTIPLY", separate.outputs[0], 0.12), colour, "#b39d7b")
        colour = shader.mix(shader.math("SUBTRACT", 1.0, seams), colour, "#8f7c61")
        normal = shader.bump(seams, 0.7, 0.004, normal)
    return shader.set(Base_Color=colour, Roughness=shader.remap(holes, 0, 1, 0.82, 0.62), Normal=normal)


def board_concrete(name="concrete", tone="#a39e95", board=0.15):
    shader = Shader(name)
    stretch = shader.mapped((1, 1, 0.31 / board))
    seams = shader.waves(1.0, "Z", "SAW", source=stretch)
    seam = shader.remap(seams, 0.93, 1.0, 0.0, 1.0)
    grain = shader.noise(9.0, 8, 0.62, source=shader.mapped((0.18, 0.18, 2.6)))
    blotch = shader.noise(0.9, 4, 0.6)
    pores = shader.remap(shader.voronoi(90.0), 0.0, 0.07, 1.0, 0.0)
    colour = shader.ramp(shader.math("ADD", shader.math("MULTIPLY", blotch, 0.7), shader.math("MULTIPLY", grain, 0.3)), [(0.3, "#8d887f"), (0.55, tone), (0.75, "#b8b3aa")])
    colour = shader.mix(shader.math("MULTIPLY", seam, 0.85), colour, "#5d5850")
    ties = shader.remap(shader.voronoi(1.0, source=shader.mapped((1.1, 1.1, 1.65)), randomness=0.0), 0.0, 0.035, 1.0, 0.0)
    colour = shader.mix(ties, colour, "#4e4a44")
    colour = shader.mix(shader.math("MULTIPLY", pores, 0.6), colour, "#77726a")
    normal = shader.bump(shader.math("ADD", shader.math("MULTIPLY", grain, 0.8), shader.math("MULTIPLY", seam, -1.0)), 0.5, 0.008)
    normal = shader.bump(ties, -0.8, 0.01, normal)
    normal = shader.bump(pores, -0.3, 0.002, normal)
    return shader.set(Base_Color=colour, Roughness=0.86, Normal=normal)


def plaster(name="plaster", tone="#e8e1d5", depth=0.12):
    shader = Shader(name)
    mottle = shader.noise(1.6, 5, 0.62)
    trowel = shader.noise(4.0, 6, 0.7, distortion=1.4)
    colour = shader.ramp(shader.math("ADD", shader.math("MULTIPLY", mottle, 0.7), shader.math("MULTIPLY", trowel, 0.3)), [(0.35, shade(tone, 0.94)), (0.55, tone), (0.75, shade(tone, 1.03))])
    fine = shader.noise(220.0, 2, 0.5)
    normal = shader.bump(trowel, depth, 0.004)
    normal = shader.bump(fine, 0.06, 0.001, normal)
    return shader.set(Base_Color=colour, Roughness=0.9, Normal=normal)


def shade(hex_color, amount):
    channels = [min(255, int(int(hex_color[i:i + 2], 16) * amount)) for i in (1, 3, 5)]
    return "#" + "".join(f"{channel:02x}" for channel in channels)


def oak_planks(name="oak", tone="#a9825a", plank=0.18, length=1.6, rotate=0.0):
    shader = Shader(name)
    turned = shader.mapped((1, 1, 1), (0, 0, rotate))
    plan = shader.mapped((1, 1, 1), source=turned)
    colour_bricks, seams = shader.bricks(1.0, length, plank, 0.0025, source=plan, offset=0.37)
    variation = shader.math("MULTIPLY", shader.node("ShaderNodeSeparateColor").outputs[0], 1.0)
    separate = shader.tree.nodes[-1]
    shader.feed(colour_bricks, separate.inputs[0])
    grain_space = shader.mapped((0.6, 22.0, 22.0), source=turned)
    grain = shader.waves(1.2, "X", "SIN", distortion=9.0, detail=4.0, source=grain_space)
    figure = shader.noise(3.0, 5, 0.6, source=shader.mapped((0.25, 4.0, 4.0), source=turned))
    tone_mix = shader.math("ADD", shader.math("MULTIPLY", variation, 0.55), shader.math("MULTIPLY", grain, 0.25))
    tone_mix = shader.math("ADD", tone_mix, shader.math("MULTIPLY", figure, 0.2))
    colour = shader.ramp(tone_mix, [(0.15, shade(tone, 0.78)), (0.5, tone), (0.85, shade(tone, 1.12))])
    colour = shader.mix(shader.math("SUBTRACT", 1.0, seams), colour, shade(tone, 0.45))
    normal = shader.bump(seams, 0.5, 0.002)
    normal = shader.bump(grain, 0.06, 0.001, normal)
    return shader.set(Base_Color=colour, Roughness=shader.remap(grain, 0, 1, 0.42, 0.58), Normal=normal, Specular_IOR_Level=0.45)


def timber(name="larch", tone="#6b5440", weathered=0.4):
    shader = Shader(name)
    streak = shader.noise(3.0, 8, 0.65, source=shader.mapped((6.0, 6.0, 0.25)))
    grain = shader.waves(1.0, "X", "SIN", distortion=7.0, detail=4.0, source=shader.mapped((30.0, 30.0, 0.7)))
    patches = shader.noise(0.5, 3, 0.5)
    colour = shader.ramp(shader.math("ADD", shader.math("MULTIPLY", streak, 0.6), shader.math("MULTIPLY", grain, 0.4)), [(0.2, shade(tone, 0.7)), (0.55, tone), (0.85, shade(tone, 1.25))])
    colour = shader.mix(shader.math("MULTIPLY", patches, weathered), colour, "#8d8a84")
    normal = shader.bump(shader.math("ADD", streak, grain), 0.25, 0.003)
    return shader.set(Base_Color=colour, Roughness=0.78, Normal=normal)


def stone_paving(name="paving", tone="#cbbfab", size=0.9):
    shader = Shader(name)
    colour_bricks, seams = shader.bricks(1.0, size, size * 0.5, 0.006, offset=0.5)
    separate = shader.node("ShaderNodeSeparateColor")
    shader.feed(colour_bricks, separate.inputs[0])
    grain = shader.noise(18.0, 6, 0.6)
    mixed = shader.math("ADD", shader.math("MULTIPLY", separate.outputs[0], 0.5), shader.math("MULTIPLY", grain, 0.5))
    colour = shader.ramp(mixed, [(0.2, shade(tone, 0.88)), (0.5, tone), (0.8, shade(tone, 1.06))])
    colour = shader.mix(shader.math("SUBTRACT", 1.0, seams), colour, shade(tone, 0.55))
    normal = shader.bump(seams, 0.6, 0.004)
    normal = shader.bump(grain, 0.15, 0.002, normal)
    return shader.set(Base_Color=colour, Roughness=0.8, Normal=normal)


def rock(name="rock", tone="#8b7d6b", into=None):
    shader = begin(name, into)
    large = shader.noise(0.35, 6, 0.6)
    rough = shader.noise(4.0, 10, 0.7)
    blocks = shader.voronoi(1.2, output="Distance")
    occlusion = shader.node("ShaderNodeAmbientOcclusion", Distance=1.2)
    mixed = shader.math("ADD", shader.math("MULTIPLY", large, 0.55), shader.math("MULTIPLY", rough, 0.45))
    colour = shader.ramp(mixed, [(0.3, shade(tone, 0.72)), (0.5, tone), (0.68, shade(tone, 1.18)), (0.85, "#cbbfa9")])
    colour = shader.mix(shader.remap(occlusion.outputs["AO"], 0.2, 1.0, 1.0, 0.0), colour, shade(tone, 0.35))
    normal = shader.bump(shader.math("ADD", rough, shader.math("MULTIPLY", blocks, 0.6)), 0.7, 0.08)
    return shader.set(Base_Color=colour, Roughness=0.93, Normal=normal)


def gravel(name="gravel", tone="#b9ad9a", into=None):
    shader = begin(name, into)
    stones = shader.voronoi(70.0, output="Distance")
    tint = shader.voronoi(70.0, output="Color")
    separate = shader.node("ShaderNodeSeparateColor")
    shader.feed(tint, separate.inputs[0])
    colour = shader.ramp(separate.outputs[0], [(0.0, shade(tone, 0.7)), (0.5, tone), (1.0, shade(tone, 1.15))])
    colour = shader.mix(shader.remap(stones, 0.25, 0.5, 0.0, 1.0), colour, shade(tone, 0.5))
    normal = shader.bump(shader.math("SUBTRACT", 1.0, stones), 0.8, 0.01)
    return shader.set(Base_Color=colour, Roughness=0.9, Normal=normal)


def glass(name="glass", tint="#e6eef0"):
    shader = Shader(name)
    return shader.set(Base_Color=tint, Roughness=0.0, IOR=1.5, Transmission_Weight=1.0, Thin_Wall=True)


def metal(name="metal", tone="#2b2a28", roughness=0.4):
    shader = Shader(name)
    smudge = shader.noise(8.0, 4, 0.6)
    return shader.set(Base_Color=tone, Metallic=1.0, Roughness=shader.remap(smudge, 0, 1, roughness - 0.08, roughness + 0.08))


def painted(name, tone, roughness=0.5):
    shader = Shader(name)
    orange = shader.noise(300.0, 2, 0.5)
    return shader.set(Base_Color=tone, Roughness=roughness, Normal=shader.bump(orange, 0.05, 0.0005))


def linen(name="linen", tone="#e9e2d4", light=0.35):
    shader = Shader(name)
    weave = shader.waves(1.0, "X", "SIN", source=shader.mapped((400, 400, 400)))
    weft = shader.waves(1.0, "Z", "SIN", source=shader.mapped((400, 400, 400)))
    slub = shader.noise(30.0, 3, 0.6, source=shader.mapped((1, 1, 12)))
    colour = shader.ramp(slub, [(0.3, shade(tone, 0.93)), (0.7, tone)])
    normal = shader.bump(shader.math("MULTIPLY", weave, weft), 0.25, 0.0004)
    return shader.set(Base_Color=colour, Roughness=0.95, Normal=normal, Sheen_Weight=0.4, Subsurface_Weight=0.0, Transmission_Weight=light, Thin_Wall=True)


def boucle(name="boucle", tone="#ebe5da"):
    shader = Shader(name)
    loops = shader.voronoi(260.0, output="Distance")
    lumps = shader.noise(60.0, 4, 0.7)
    colour = shader.ramp(lumps, [(0.3, shade(tone, 0.9)), (0.7, tone)])
    normal = shader.bump(shader.math("ADD", shader.math("SUBTRACT", 1.0, loops), lumps), 0.6, 0.002)
    return shader.set(Base_Color=colour, Roughness=1.0, Normal=normal, Sheen_Weight=0.8, Sheen_Roughness=0.4)


def pool(name="pool", tone="#3f9aa0"):
    shader = Shader(name)
    ripples = shader.noise(1.6, 6, 0.6, source=shader.mapped((1, 1.4, 1)))
    caustic = shader.voronoi(3.0, output="Distance")
    colour = shader.mix(shader.remap(caustic, 0.0, 0.4, 0.35, 0.0), tone, shade(tone, 1.35))
    return shader.set(Base_Color=colour, Roughness=0.02, IOR=1.333, Specular_IOR_Level=0.6, Normal=shader.bump(ripples, 0.4, 0.05))


def water(name="water", deep="#1a5b66", absorption=0.6):
    shader = Shader(name)
    ripples = shader.noise(2.2, 6, 0.55, source=shader.mapped((1, 1.6, 1)))
    shader.set(Base_Color="#ffffff", Roughness=0.0, IOR=1.333, Transmission_Weight=1.0, Normal=shader.bump(ripples, 0.35, 0.06))
    volume = shader.node("ShaderNodeVolumeAbsorption", Density=absorption)
    volume.inputs["Color"].default_value = linear(deep)
    shader.tree.links.new(volume.outputs[0], shader.output.inputs["Volume"])
    return shader.material


def sea(name="sea", tone="#123845"):
    shader = Shader(name)
    swell = shader.noise(0.05, 8, 0.66, source=shader.mapped((1, 1.8, 1)))
    chop = shader.noise(0.6, 10, 0.7)
    normal = shader.bump(swell, 1.0, 0.6)
    normal = shader.bump(chop, 0.6, 0.08, normal)
    return shader.set(Base_Color=tone, Roughness=0.04, Specular_IOR_Level=0.6, Normal=normal)


def emission(name, tone, strength):
    shader = Shader(name)
    return shader.set(Base_Color="#000000", Emission_Color=tone, Emission_Strength=strength)


def foliage(name="foliage", tone="#3c4a35"):
    shader = Shader(name)
    clumps = shader.noise(4.0, 6, 0.7)
    leaves = shader.voronoi(45.0, output="Distance")
    colour = shader.ramp(clumps, [(0.3, shade(tone, 0.55)), (0.6, tone), (0.85, shade(tone, 1.3))])
    colour = shader.mix(shader.remap(leaves, 0.0, 0.5, 0.6, 0.0), colour, shade(tone, 0.35))
    normal = shader.bump(shader.math("ADD", clumps, shader.math("SUBTRACT", 1.0, leaves)), 0.9, 0.04)
    return shader.set(Base_Color=colour, Roughness=0.7, Normal=normal, Transmission_Weight=0.15, Thin_Wall=True)


def model_card(name="card", tone="#f1eee8"):
    shader = Shader(name)
    fibres = shader.noise(160.0, 3, 0.6)
    return shader.set(Base_Color=tone, Roughness=0.92, Normal=shader.bump(fibres, 0.08, 0.0005))


def haze(name="haze", density=0.0012, tone="#dfe6ee"):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.remove(next(node for node in nodes if node.type == "BSDF_PRINCIPLED"))
    output = next(node for node in nodes if node.type == "OUTPUT_MATERIAL")
    volume = nodes.new("ShaderNodeVolumePrincipled")
    volume.inputs["Density"].default_value = density
    volume.inputs["Color"].default_value = linear(tone)
    volume.inputs["Anisotropy"].default_value = 0.55
    material.node_tree.links.new(volume.outputs[0], output.inputs["Volume"])
    return material


def herringbone_oak(name="herringbone", tone="#a27b52", turn=0.785):
    shader = Shader(name)
    attribute = shader.node("ShaderNodeAttribute")
    attribute.attribute_name = "tone"
    grain_space = shader.mapped((0.7, 26.0, 26.0), (0, 0, turn))
    grain = shader.waves(1.2, "X", "SIN", distortion=8.0, detail=4.0, source=grain_space)
    figure = shader.noise(4.0, 5, 0.6, source=shader.mapped((0.3, 5.0, 5.0), (0, 0, turn)))
    mixed = shader.math("ADD", shader.math("MULTIPLY", attribute.outputs["Fac"], 0.5), shader.math("MULTIPLY", grain, 0.3))
    mixed = shader.math("ADD", mixed, shader.math("MULTIPLY", figure, 0.2))
    colour = shader.ramp(mixed, [(0.15, shade(tone, 0.72)), (0.5, tone), (0.85, shade(tone, 1.14))])
    normal = shader.bump(grain, 0.05, 0.001)
    coat = shader.noise(25.0, 3, 0.5)
    return shader.set(Base_Color=colour, Roughness=shader.remap(coat, 0, 1, 0.28, 0.42), Normal=normal, Specular_IOR_Level=0.5)


def marble(name="marble", tone="#ebe7e1", vein="#8d8579"):
    shader = Shader(name)
    warp = shader.noise(1.2, 8, 0.65, colour=True)
    veins = shader.waves(0.9, "X", "SIN", distortion=9.0, detail=6.0, source=shader.mapped((1, 1, 1), source=warp))
    thin = shader.remap(veins, 0.0, 0.035, 0.7, 0.0)
    colour = shader.mix(thin, tone, vein)
    cloud = shader.noise(3.0, 4, 0.5)
    colour = shader.mix(shader.math("MULTIPLY", cloud, 0.12), colour, shade(tone, 0.9))
    return shader.set(Base_Color=colour, Roughness=0.14, Subsurface_Weight=0.2, Subsurface_Radius=(0.1, 0.1, 0.1))


def walnut(name="walnut", tone="#4e3627"):
    shader = Shader(name)
    grain = shader.waves(1.0, "Z", "SIN", distortion=6.0, detail=4.0, source=shader.mapped((30.0, 30.0, 0.8)))
    colour = shader.ramp(grain, [(0.2, shade(tone, 0.7)), (0.6, tone), (1.0, shade(tone, 1.35))])
    return shader.set(Base_Color=colour, Roughness=0.42, Normal=shader.bump(grain, 0.08, 0.001), Coat_Weight=0.3, Coat_Roughness=0.2)


def ceramic(name="ceramic", tone="#3a332c"):
    shader = Shader(name)
    speckle = shader.voronoi(120.0, output="Distance")
    glaze = shader.noise(6.0, 4, 0.6)
    colour = shader.mix(shader.remap(speckle, 0.0, 0.08, 0.7, 0.0), tone, "#cbbfae")
    colour = shader.mix(shader.math("MULTIPLY", glaze, 0.25), colour, shade(tone, 1.4))
    return shader.set(Base_Color=colour, Roughness=shader.remap(glaze, 0, 1, 0.3, 0.6), Normal=shader.bump(glaze, 0.1, 0.002))


def mirror(name="mirror"):
    shader = Shader(name)
    return shader.set(Base_Color="#d8d6d0", Metallic=1.0, Roughness=0.02)


def canvas(name="canvas"):
    shader = Shader(name)
    strokes = shader.noise(2.2, 10, 0.68, distortion=1.5, source=shader.mapped((1, 1, 3.5)))
    colour = shader.ramp(strokes, [(0.25, "#8a5a3c"), (0.45, "#b7865e"), (0.6, "#d8c3a2"), (0.8, "#5f4535")])
    weave = shader.noise(300.0, 2, 0.5)
    return shader.set(Base_Color=colour, Roughness=0.85, Normal=shader.bump(shader.math("ADD", strokes, weave), 0.25, 0.002))


def wool(name="wool", tone="#d9cfbf"):
    shader = Shader(name)
    pile = shader.noise(120.0, 4, 0.7)
    patch = shader.noise(2.0, 3, 0.5)
    colour = shader.ramp(shader.math("ADD", shader.math("MULTIPLY", pile, 0.4), shader.math("MULTIPLY", patch, 0.6)), [(0.3, shade(tone, 0.9)), (0.7, tone)])
    return shader.set(Base_Color=colour, Roughness=1.0, Sheen_Weight=0.6, Normal=shader.bump(pile, 0.5, 0.003))


def layered_stone(name="gneiss", tone="#5b5750"):
    shader = Shader(name)
    courses, seams = shader.bricks(1.0, 1.4, 0.07, 0.003, offset=0.37, squash=1.0, source=shader.mapped((1, 1, 1), (1.5708, 0, 0)))
    side, side_seams = shader.bricks(1.0, 1.4, 0.07, 0.003, offset=0.37, source=shader.mapped((1, 1, 1), (1.5708, 0, 1.5708)))
    separate = shader.node("ShaderNodeSeparateColor")
    shader.feed(courses, separate.inputs[0])
    grain = shader.noise(5.0, 5, 0.55)
    mixed = shader.math("ADD", shader.math("MULTIPLY", separate.outputs[0], 0.55), shader.math("MULTIPLY", grain, 0.45))
    colour = shader.ramp(mixed, [(0.2, shade(tone, 0.7)), (0.5, tone), (0.8, shade(tone, 1.3))])
    joint = shader.math("MINIMUM", seams, side_seams)
    colour = shader.mix(shader.math("SUBTRACT", 1.0, joint), colour, shade(tone, 0.35))
    normal = shader.bump(joint, 0.8, 0.006)
    normal = shader.bump(grain, 0.08, 0.002, normal)
    return shader.set(Base_Color=colour, Roughness=shader.remap(grain, 0, 1, 0.55, 0.8), Normal=normal)


def wet_stone(name="wet", tone="#3f3c37"):
    shader = Shader(name)
    grain = shader.noise(14.0, 6, 0.6)
    puddles = shader.noise(1.2, 4, 0.5)
    colour = shader.ramp(grain, [(0.3, shade(tone, 0.8)), (0.7, shade(tone, 1.2))])
    return shader.set(Base_Color=colour, Roughness=shader.remap(puddles, 0.3, 0.7, 0.08, 0.45), Normal=shader.bump(grain, 0.2, 0.002))
