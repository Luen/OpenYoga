"""The studio: room, daylight, cameras, and render settings."""

import bpy
from mathutils import Vector

from looks import mat_material, oak_material, plain, srgb


def add(name, data, material=None):
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    if material:
        data.materials.append(material)
    return ob


def box(name, size, at, material, round_by=0.0, turn=0.0):
    x, y, z = (s / 2 for s in size)
    mesh = bpy.data.meshes.new(name)
    corners = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    mesh.from_pydata(corners, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    ob = add(name, mesh, material)
    ob.location = at
    ob.rotation_euler.z = turn
    if round_by:
        edge = ob.modifiers.new("Edges", "BEVEL")
        edge.width, edge.segments = round_by, 4
        mesh.shade_smooth()
        ob.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return ob


def build_room():
    wall = plain("Plaster", srgb(222, 216, 206), 0.85, 0.0012, 55.0)
    trim = plain("Trim", srgb(240, 237, 231), 0.45)
    back = 1.75
    box("Floor", (12, 9, 0.1), (0, -2.0, -0.058), oak_material())
    box("Back wall", (12, 0.1, 3.6), (0, back + 0.05, 1.75), wall)
    box("Skirting", (12, 0.016, 0.12), (0, back - 0.008, 0.052), trim, 0.004)
    box("Ceiling", (12, 9, 0.1), (0, -2.0, 3.4), wall)
    box("Right wall", (0.1, 9, 3.6), (4.2, -2.0, 1.75), wall)
    box("Mat", (1.98, 0.70, 0.006), (0, 0, -0.003), mat_material(), 0.0018)

    # Props on the far side, slightly out of focus.
    cork = plain("Cork", srgb(178, 146, 114), 0.9, 0.003, 160.0)
    box("Block 1", (0.23, 0.15, 0.075), (-1.62, 1.38, 0.030), cork, 0.006, 0.12)
    box("Block 2", (0.23, 0.15, 0.075), (-1.60, 1.39, 0.106), cork, 0.006, -0.10)


def light(name, kind, at, look, energy, colour, **settings):
    data = bpy.data.lights.new(name, kind)
    data.energy, data.color = energy, colour
    for key, value in settings.items():
        setattr(data, key, value)
    ob = add(name, data)
    ob.location = at
    ob.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return ob


def light_room():
    world = bpy.data.worlds.new("Daylight")
    bpy.context.scene.world = world
    if not world.node_tree:
        world.use_nodes = True
    sky = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    sky.inputs[0].default_value = (0.86, 0.93, 1.0, 1.0)
    sky.inputs[1].default_value = 0.10
    # Sky light from tall windows on her right, and a little from behind the camera.
    light("Window", "AREA", (-3.7, -2.3, 1.95), (0.2, 0.1, 0.95), 165, (1.0, 0.97, 0.93), shape="RECTANGLE", size=1.6, size_y=2.2)
    light("Far window", "AREA", (2.6, -5.2, 2.3), (0, 0.4, 0.9), 16, (0.88, 0.94, 1.0), shape="RECTANGLE", size=2.6, size_y=2.0)
    # Sun through a further window, slanting across the wall behind her. Only the
    # wall with the window in it blocks the sun, and the camera never sees it.
    light("Sun", "SUN", (-9, -5.2, 3.2), (-9 + 1, -5.2 + 0.80, 3.2 - 0.30), 11.0, (1.0, 0.88, 0.72), angle=0.014)
    shade = plain("Shade", (0.8, 0.78, 0.75, 1))
    at, low, high, near, far = -4.3, 0.95, 3.15, -2.05, -0.20
    middle = (near + far) / 2
    bars = [((near - 9) / 2, 1.5, near + 9, 5), ((far + 4) / 2, 1.5, 4 - far, 5), (middle, low - 1.5, far - near, 3),
            (middle, high + 1.5, far - near, 3), (middle, 2.0, 0.07, 2.4), (middle, 2.15, far - near, 0.07)]
    for i, (y, z, wide, tall) in enumerate(bars):
        box(f"Window wall {i}", (0.06, wide, tall), (at, y, z), shade)


def add_cameras():
    """The film camera, and one on her face for checking."""
    for name, at, look, lens, stop in (
        ("Camera", (0.42, -5.1, 1.32), (0.0, 0.0, 0.83), 55, 2.8),
        ("Close", (0.42, -1.25, 1.62), (0.0, 0.0, 1.50), 70, 5.6),
    ):
        data = bpy.data.cameras.new(name)
        camera = add(name, data)
        camera.location = at
        aim = Vector(look) - Vector(at)
        camera.rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()
        data.lens = lens
        data.dof.use_dof = True
        data.dof.focus_distance, data.dof.aperture_fstop = aim.length - (0.11 if name == "Close" else 0), stop
    bpy.context.scene.camera = bpy.data.objects["Camera"]


def set_render():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 24  # Denoised, this matched 96 samples by eye.
    scene.cycles.adaptive_min_samples = 12
    scene.cycles.auto_scrambling_distance = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.10
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_use_gpu = True
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.sample_clamp_indirect = 4.0
    scene.cycles.caustics_reflective = scene.cycles.caustics_refractive = False
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.5
    scene.render.use_persistent_data = True
    scene.render.fps = 30
    scene.render.resolution_x, scene.render.resolution_y = (1280, 720)
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.3
