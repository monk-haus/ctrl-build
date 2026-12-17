import json
import math
import os
import sys
import urllib.request
import zipfile

import bpy

sys.path.append(os.path.dirname(__file__))

from kit import area, arguments, box, camera, linear, reset, sun

LIBRARY = os.path.join(os.path.dirname(__file__), "..", "textures")
AGENT = {"User-Agent": "texture-fetch"}

SAMPLES = {
    "alba-travertine": {"source": "ambientcg", "id": "Travertine001", "size": 1.2, "depth": 0.03, "relief": 0.25},
    "alba-honed": {"source": "ambientcg", "id": "Travertine009", "size": 1.2, "depth": 0.03, "relief": 0.12, "rough": 0.7},
    "alba-bronze": {"source": "ambientcg", "id": "Metal008", "size": 0.8, "depth": 0.008, "relief": 0.2, "rough": 1.8, "tint": "#a27a45", "sheen": True},
    "vavin-oak": {"source": "polyhaven", "id": "herringbone_parquet", "size": 2.4, "depth": 0.022, "relief": 0.35},
    "vavin-walnut": {"source": "polyhaven", "id": "walnut_veneer", "depth": 0.025, "relief": 0.2, "rough": 0.85, "tint": "#8a6448"},
    "vavin-wool": {"source": "polyhaven", "id": "poly_wool_herringbone", "size": 0.6, "depth": 0.012, "relief": 0.8, "tint": "#e6d9c2"},
    "marren-concrete": {"source": "polyhaven", "id": "wood_textured_concrete", "depth": 0.05, "relief": 0.7},
    "marren-oak": {"source": "polyhaven", "id": "white_oak_veneer", "depth": 0.022, "relief": 0.2, "rough": 0.85},
    "marren-spruce": {"source": "polyhaven", "id": "wood_planks_grey", "depth": 0.025, "relief": 0.5},
    "sennhof-gneiss": {"source": "polyhaven", "id": "castle_wall_slates", "size": 1.6, "depth": 0.07, "relief": 1.0, "tint": "#8f8b84"},
    "sennhof-wet": {"source": "polyhaven", "id": "stone_tiles_02", "depth": 0.04, "relief": 0.7, "wet": True, "sheen": True},
    "sennhof-larch": {"source": "polyhaven", "id": "japanese_cedar_planks", "depth": 0.025, "relief": 0.3, "rough": 1.3},
}

ROLES = {
    "polyhaven": {"color": ["Diffuse"], "normal": ["nor_gl"], "rough": ["Rough", "arm"], "height": ["Displacement"], "metal": ["Metal"]},
    "ambientcg": {"color": ["Color"], "normal": ["NormalGL"], "rough": ["Roughness"], "height": ["Displacement"], "metal": ["Metalness"]},
}


def fetch(url, path):
    request = urllib.request.Request(url, headers=AGENT)
    with urllib.request.urlopen(request) as response, open(path, "wb") as file:
        file.write(response.read())


def polyhaven(asset):
    folder = os.path.join(LIBRARY, asset)
    os.makedirs(folder, exist_ok=True)
    index = os.path.join(folder, "files.json")
    if not os.path.exists(index):
        fetch(f"https://api.polyhaven.com/files/{asset}", index)
        fetch(f"https://api.polyhaven.com/info/{asset}", os.path.join(folder, "info.json"))
    files = json.load(open(index))
    maps = {}
    for role, keys in ROLES["polyhaven"].items():
        for key in keys:
            if key in files and "2k" in files[key]:
                url = files[key]["2k"]["jpg"]["url"]
                path = os.path.join(folder, os.path.basename(url))
                if not os.path.exists(path):
                    fetch(url, path)
                maps[role] = (path, key)
                break
    width = json.load(open(os.path.join(folder, "info.json"))).get("dimensions", [1000])[0] / 1000
    return maps, width


def ambientcg(asset):
    folder = os.path.join(LIBRARY, asset)
    archive = os.path.join(folder, "maps.zip")
    if not os.path.exists(archive):
        os.makedirs(folder, exist_ok=True)
        fetch(f"https://ambientcg.com/get?file={asset}_2K-JPG.zip", archive)
        zipfile.ZipFile(archive).extractall(folder)
    maps = {}
    for role, keys in ROLES["ambientcg"].items():
        for key in keys:
            path = os.path.join(folder, f"{asset}_2K-JPG_{key}.jpg")
            if os.path.exists(path):
                maps[role] = (path, key)
    return maps, None


def image(nodes, links, coords, path, data):
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(path, check_existing=True)
    texture.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
    texture.projection = "BOX"
    texture.projection_blend = 0.15
    links.new(coords, texture.inputs["Vector"])
    return texture


def material(name, spec):
    maps, width = (polyhaven if spec["source"] == "polyhaven" else ambientcg)(spec["id"])
    width = spec.get("size") or width or 1.0
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    surface = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    where = nodes.new("ShaderNodeTexCoord").outputs["Object"]
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1 / width,) * 3
    mapping.inputs["Location"].default_value = (0.31, 0.17, 0.0)
    links.new(where, mapping.inputs["Vector"])
    coords = mapping.outputs["Vector"]
    colour = image(nodes, links, coords, maps["color"][0], False).outputs["Color"]
    if spec.get("wet"):
        darker = nodes.new("ShaderNodeMix")
        darker.data_type = "RGBA"
        darker.blend_type = "MULTIPLY"
        darker.inputs["Factor"].default_value = 0.55
        links.new(colour, darker.inputs["A"])
        darker.inputs["B"].default_value = linear("#5d5a55")
        colour = darker.outputs["Result"]
        surface.inputs["Coat Weight"].default_value = 1.0
        surface.inputs["Coat Roughness"].default_value = 0.04
    if spec.get("tint"):
        tinted = nodes.new("ShaderNodeMix")
        tinted.data_type = "RGBA"
        tinted.blend_type = "MULTIPLY"
        tinted.inputs["Factor"].default_value = 1.0
        links.new(colour, tinted.inputs["A"])
        tinted.inputs["B"].default_value = linear(spec["tint"])
        colour = tinted.outputs["Result"]
    links.new(colour, surface.inputs["Base Color"])
    if "rough" in maps:
        path, key = maps["rough"]
        rough = image(nodes, links, coords, path, True)
        value = rough.outputs["Color"]
        if key == "arm":
            split = nodes.new("ShaderNodeSeparateColor")
            links.new(value, split.inputs["Color"])
            value = split.outputs["Green"]
        scale = nodes.new("ShaderNodeMath")
        scale.operation = "MULTIPLY"
        scale.use_clamp = True
        scale.inputs[1].default_value = spec.get("rough", 1.0) * (0.35 if spec.get("wet") else 1.0)
        links.new(value, scale.inputs[0])
        links.new(scale.outputs[0], surface.inputs["Roughness"])
    if "metal" in maps:
        links.new(image(nodes, links, coords, maps["metal"][0], True).outputs["Color"], surface.inputs["Metallic"])
    normal = None
    if "normal" in maps:
        mapper = nodes.new("ShaderNodeNormalMap")
        links.new(image(nodes, links, coords, maps["normal"][0], True).outputs["Color"], mapper.inputs["Color"])
        normal = mapper.outputs["Normal"]
    if "height" in maps:
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = spec["relief"]
        bump.inputs["Distance"].default_value = 0.002
        links.new(image(nodes, links, coords, maps["height"][0], True).outputs["Color"], bump.inputs["Height"])
        if normal:
            links.new(normal, bump.inputs["Normal"])
        normal = bump.outputs["Normal"]
    if normal:
        links.new(normal, surface.inputs["Normal"])
    return made


def stage(sheen):
    scene = bpy.context.scene
    scene.render.film_transparent = True
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = linear("#e9e4da")
    background.inputs["Strength"].default_value = 1.0
    scene.world = world
    bpy.ops.mesh.primitive_plane_add(size=6)
    ground = bpy.context.active_object
    ground.is_shadow_catcher = True
    sun(26, 232, 3.6, angle=5.0, color="#fff0dc")
    if sheen:
        area((0.0, 0.75, 0.95), (0.0, 0.0, 0.0), (1.4, 0.9), 14, color="#fff6ea")
    camera((0.0, -0.62, 0.78), (0.0, 0.0, 0.0), lens=72)


def sample(folder, name, spec):
    reset(1200, 1500, int(os.environ.get("SAMPLES", "128")))
    stage(spec.get("sheen", False))
    made = material(name, spec)
    depth = spec["depth"]
    block = box(name, (-0.15, -0.15, 0.0), (0.15, 0.15, depth), made, bevel=min(0.0015, depth / 6))
    block.rotation_euler = (0, 0, math.radians(-8))
    bpy.context.scene.render.filepath = os.path.join(folder, name + ".png")
    bpy.ops.render.render(write_still=True)


folder, width, samples, wanted = arguments()
os.environ["SAMPLES"] = str(samples)
for name, spec in SAMPLES.items():
    if wanted and name not in wanted:
        continue
    sample(folder, name, spec)
