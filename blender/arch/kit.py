import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Vector


def linear(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels], 1.0)


def arguments():
    values = sys.argv[sys.argv.index("--") + 1:]
    folder, width, samples, *shots = values
    return folder, int(width), int(samples), shots


def reset(width, height, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    preferences = bpy.context.preferences.addons["cycles"].preferences
    preferences.compute_device_type = "METAL"
    preferences.get_devices()
    for device in preferences.devices:
        device.use = True
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.volume_bounces = 1
    scene.cycles.sample_clamp_indirect = 8
    scene.cycles.blur_glossy = 1.0
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene["base"] = (width, height)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "AgX"
    scene.render.use_persistent_data = True
    return scene


def no_sun():
    for old in [item for item in bpy.data.objects if item.type == "LIGHT" and item.data.type == "SUN"]:
        bpy.data.objects.remove(old)


def sky(elevation, rotation, strength=1.0, altitude=40, air=1.0, dust=1.0):
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    background = next(node for node in nodes if node.type == "BACKGROUND")
    texture = nodes.new("ShaderNodeTexSky")
    texture.sky_type = "MULTIPLE_SCATTERING"
    texture.sun_disc = False
    texture.sun_elevation = math.radians(elevation)
    texture.sun_rotation = math.radians(rotation)
    texture.altitude = altitude
    texture.air_density = air
    texture.aerosol_density = dust
    links.new(texture.outputs["Color"], background.inputs["Color"])
    background.inputs["Strength"].default_value = strength
    return world


def towards(elevation, rotation):
    up, around = math.radians(elevation), math.radians(rotation)
    return Vector((math.sin(around) * math.cos(up), math.cos(around) * math.cos(up), math.sin(up)))


def sun(elevation, rotation, strength, angle=0.6, color="#fff2e2"):
    for old in [item for item in bpy.data.objects if item.type == "LIGHT" and item.data.type == "SUN"]:
        bpy.data.objects.remove(old)
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy = strength
    lamp.angle = math.radians(angle)
    lamp.color = linear(color)[:3]
    holder = bpy.data.objects.new("sun", lamp)
    bpy.context.scene.collection.objects.link(holder)
    holder.rotation_euler = towards(elevation, rotation).to_track_quat("Z", "Y").to_euler()
    return holder


def area(location, target, size, power, color="#ffe2bf", shape="RECTANGLE"):
    lamp = bpy.data.lights.new("area", "AREA")
    lamp.shape = shape
    lamp.size, lamp.size_y = size
    lamp.energy = power
    lamp.color = linear(color)[:3]
    holder = bpy.data.objects.new("area", lamp)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = location
    holder.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    return holder


def point(location, power, radius=0.05, color="#ffd6a3"):
    lamp = bpy.data.lights.new("point", "POINT")
    lamp.energy = power
    lamp.shadow_soft_size = radius
    lamp.color = linear(color)[:3]
    holder = bpy.data.objects.new("point", lamp)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = location
    return holder


def camera(location, target, lens=35, shift=(0.0, 0.0), focus=None, fstop=None):
    data = bpy.data.cameras.new("camera")
    data.lens = lens
    data.sensor_width = 36
    data.shift_x, data.shift_y = shift
    data.clip_start = 0.05
    data.clip_end = 6000
    if focus:
        data.dof.use_dof = True
        data.dof.focus_distance = focus
        data.dof.aperture_fstop = fstop or 8
    holder = bpy.data.objects.new("camera", data)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = location
    direction = Vector(target) - Vector(location)
    flat = Vector((direction.x, direction.y, 0))
    yaw = math.atan2(-flat.x, flat.y)
    pitch = math.atan2(direction.z, flat.length)
    holder.rotation_euler = Euler((math.pi / 2 + pitch, 0, yaw))
    bpy.context.scene.camera = holder
    return holder


def exposure(value):
    bpy.context.scene.view_settings.exposure = value


def drawing():
    scene = bpy.context.scene
    if scene.get("drawing"):
        return
    scene["drawing"] = True
    skipped = ["atmosphere", *filter(None, os.environ.get("LINES_SKIP", "").split(","))]
    for item in list(bpy.data.objects):
        if any(item.name.startswith(prefix) for prefix in skipped):
            bpy.data.objects.remove(item)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0.0
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    scene.render.line_thickness = max(1.0, scene.render.resolution_x / 1500)
    hold = bpy.data.materials.new("hold")
    hold.use_nodes = True
    nodes = hold.node_tree.nodes
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    holdout = nodes.new("ShaderNodeHoldout")
    hold.node_tree.links.new(holdout.outputs[0], output.inputs["Surface"])
    layer = bpy.context.view_layer
    layer.material_override = hold
    settings = layer.freestyle_settings
    settings.crease_angle = math.radians(140)
    lineset = settings.linesets[0] if settings.linesets else settings.linesets.new("ink")
    lineset.select_by_visibility = True
    lineset.select_by_edge_types = True
    lineset.select_silhouette = True
    lineset.select_border = True
    lineset.select_crease = True
    lineset.select_external_contour = True
    style = lineset.linestyle or bpy.data.linestyles.new("ink")
    lineset.linestyle = style
    style.color = (0.06, 0.055, 0.05)
    style.thickness = 1.0
    style.chaining = "PLAIN"


def render(folder, name):
    if os.environ.get("VECTOR"):
        import vector

        vector.export(folder, name)
        return
    if os.environ.get("LINES"):
        drawing()
    path = os.path.join(folder, name + ".png")
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def film(folder, name, setup):
    scene = bpy.context.scene
    landscape()
    setup()
    frames = int(os.environ.get("FILM_FRAMES", "96"))
    push = float(os.environ.get("FILM_PUSH", "1.2"))
    slide = float(os.environ.get("FILM_SLIDE", "0.0"))
    rise = float(os.environ.get("FILM_RISE", "0.0"))
    holder = scene.camera
    matrix = holder.matrix_world.to_3x3()
    forward = matrix @ Vector((0, 0, -1))
    side = matrix @ Vector((1, 0, 0))
    start = holder.location.copy()
    end = start + forward * push + side * slide + Vector((0, 0, rise))
    scene.frame_start = 1
    scene.frame_end = frames
    scene.render.fps = 24
    holder.location = start
    holder.keyframe_insert("location", frame=1)
    holder.location = end
    holder.keyframe_insert("location", frame=frames)
    for curve in holder.animation_data.action.fcurves if hasattr(holder.animation_data.action, "fcurves") else []:
        for key in curve.keyframe_points:
            key.interpolation = "SINE"
            key.easing = "EASE_IN_OUT"
    target = os.path.join(folder, name)
    os.makedirs(target, exist_ok=True)
    scene.render.filepath = os.path.join(target, "frame-")
    bpy.ops.render.render(animation=True)


def shoot(folder, shots, wanted):
    if os.environ.get("PLAN"):
        import plan

        plan.export(folder, os.environ["PLAN"])
        return
    if os.environ.get("SECTION"):
        import section

        section.export(folder, os.environ["SECTION"])
        return
    if os.environ.get("FILM"):
        name = os.environ["FILM"]
        film(folder, name, shots[name])
        return
    for name, setup in shots.items():
        if wanted and name not in wanted:
            continue
        landscape()
        setup()
        render(folder, name)


def landscape():
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = scene["base"]


def portrait():
    scene = bpy.context.scene
    width = scene["base"][0] * 3 // 5
    scene.render.resolution_x = width
    scene.render.resolution_y = width * 5 // 4


def link(item):
    bpy.context.scene.collection.objects.link(item)
    return item


def mesh_object(name, bm, material, smooth=False, angle=0.5):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=angle)
    if material:
        mesh.materials.append(material)
    return link(bpy.data.objects.new(name, mesh))


def box(name, low, high, material, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    size = Vector(high) - Vector(low)
    middle = (Vector(high) + Vector(low)) / 2
    for vert in bm.verts:
        vert.co = Vector((vert.co.x * size.x, vert.co.y * size.y, vert.co.z * size.z)) + middle
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, profile=0.5, affect="EDGES")
    return mesh_object(name, bm, material, smooth=bool(bevel), angle=0.6)


def cylinder(name, centre, radius, height, material, segments=64, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=height)
    bmesh.ops.translate(bm, vec=Vector(centre) + Vector((0, 0, height / 2)), verts=bm.verts)
    if bevel:
        rims = [edge for edge in bm.edges if abs(edge.verts[0].co.z - edge.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=rims, offset=bevel, segments=3, profile=0.5, affect="EDGES")
    return mesh_object(name, bm, material, smooth=True, angle=0.7)


def plane(name, low, high, z, material, cuts=0):
    bm = bmesh.new()
    corners = [bm.verts.new((x, y, z)) for x, y in ((low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1]))]
    face = bm.faces.new(corners)
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    return mesh_object(name, bm, material)


def displaced(item, scale, strength, detail=6, midlevel=0.5, seed=0):
    texture = bpy.data.textures.new("relief", "CLOUDS")
    texture.noise_scale = scale
    texture.noise_depth = detail
    texture.noise_basis = "BLENDER_ORIGINAL"
    modifier = item.modifiers.new("relief", "DISPLACE")
    modifier.texture = texture
    modifier.strength = strength
    modifier.mid_level = midlevel
    modifier.texture_coords = "GLOBAL"
    return item


def subdivided(item, levels=2):
    modifier = item.modifiers.new("smooth", "SUBSURF")
    modifier.levels = levels
    modifier.render_levels = levels
    return item


def seeded(seed):
    random.seed(seed)
    return random


def atmosphere(material, low, high):
    return box("atmosphere", low, high, material)
