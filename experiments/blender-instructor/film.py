"""Build the OpenYoga instructor and her studio in Blender.

    blender -b --factory-startup --python-exit-code 1 -P film.py -- ASSETS OUTPUT

ASSETS is the open body data that ../realistic-instructor downloads. This writes
OUTPUT/scene.blend, ready to render. Nothing else is shared with that experiment.

DRAFT: a qualified yoga teacher has not reviewed this movement.
"""

import math
import pathlib
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import clothes  # noqa: E402
import hair  # noqa: E402
import looks  # noqa: E402
import movement  # noqa: E402
import room  # noqa: E402
from body import Body, add_group, make_object, normals, part, smooth  # noqa: E402

KNEE_SPARE = 1.5  # Degrees her weight shifts may move the front knee.


def bell(p, at, size):
    return np.exp(-((p - np.asarray(at)) ** 2).sum(1) / size ** 2)


def paint(body, p, way, head_share, scalp):
    """Where her skin is redder, and where her lips, nails, and hair are."""
    red = np.zeros(len(p))
    spots = [(body.points[i] * [s, 1, 1], 0.022, 0.34) for i in (11764,) for s in (1, -1)]  # Cheeks.
    spots += [(body.points[5054], 0.011, 0.30)] + [(body.points[12038] * [s, 1, 1], 0.022, 0.35) for s in (1, -1)]  # Nose, ears.
    spots += [(eye, 0.017, 0.38) for eye, _ in body.eyes]  # Lids.
    for s in "LR":
        spots += [(body.head[f"lowerarm01.{s}"] + [0, 0.03, 0], 0.030, 0.40), (body.head[f"foot.{s}"] + [0, 0.05, -0.05], 0.035, 0.40)]
        spots += [(body.head[f"finger{f}-{k}.{s}"], 0.009, 0.32) for f in range(1, 6) for k in (1, 2, 3)]
        spots += [(body.tail[f"finger{f}-3.{s}"], 0.010, 0.40) for f in range(1, 6)]
        spots += [(body.tail[b], 0.014, 0.42) for b in body.bones if b.startswith("toe") and b.endswith(f".{s}")]
    for at, size, strong in spots:
        red = np.maximum(red, strong * bell(p, at, size))

    at = body.points
    peak, low, corner = (at[362] + at[455]) / 2, at[496] * 0.35 + at[492] * 0.65, at[7189]
    u = abs(p[:, 0]) / abs(corner[0])
    arch = np.clip(1 - u ** 2, 0, 1)
    roof = corner[2] + (peak[2] - corner[2]) * arch ** 0.85 - 0.0012 * np.exp(-(u / 0.14) ** 2)
    base = corner[2] + (low[2] - corner[2]) * arch ** 0.7
    lips = np.clip(np.minimum(roof - p[:, 2], p[:, 2] - base) / 0.0014 + 0.5, 0, 1)
    lips *= (u < 1.02) * (p[:, 1] < corner[1] + 0.008) * head_share

    nails = np.zeros(len(p))
    for b in body.bones:
        finger, toe = b.startswith("finger") and b[7:9] == "-3", b.startswith("toe") and b[:6] in ("toe1-2", "toe2-3", "toe3-3", "toe4-3", "toe5-3")
        if not (finger or toe):
            continue
        s, tip, along = b[-1], body.tail[b], body.tail[b] - body.head[b]
        along = along / np.linalg.norm(along)
        if finger:
            wrist = body.head[f"wrist.{s}"]
            top = np.cross(body.head[f"finger2-1.{s}"] - wrist, body.head[f"finger5-1.{s}"] - wrist)
            top *= np.sign(top @ [1 if s == "L" else -1, 0, 1])
            if b[6] == "1":
                top = top + 1.2 * np.linalg.norm(top) * np.array([0, -1, 0])
        else:
            top = np.array([0, 0, 1.0])
        top = top - along * (top @ along)
        top /= np.linalg.norm(top)
        d = p - tip
        across = d @ np.cross(along, top)
        size = 0.0075 if b.startswith("toe1") else 0.0052
        oval = (across / size) ** 2 + ((d @ along + 0.0045) / (size * 1.25)) ** 2
        nails = np.maximum(nails, np.clip((1.15 - oval) * 3, 0, 1) * (way @ top > 0.35))
    cover = np.clip((scalp.inside(p) - 0.002) / 0.020, 0, 1) * (head_share > 0.5)
    cover *= ~scalp.on_ear(p)
    # Light passes too deep through her lids and ears, and tints them green.
    thin = np.maximum(sum(bell(p, eye, 0.020) * 1.6 for eye, _ in body.eyes).clip(0, 1), scalp.on_ear(p) * 0.6)
    return dict(red=red, thin=thin, lips=lips, nails=nails, scalp=cover)


def eyeballs(body, material):
    """Round eyes with a slight bulge over the iris."""
    points, faces, angle, spoke, groups = [], [], [], [], {}
    rings, spokes = 48, 64
    for (centre, radius), side in zip(body.eyes, "LR"):
        first = len(points)
        for r in range(rings + 1):
            a = math.pi * (r / rings) ** 1.4
            for s in range(spokes):
                b = 2 * math.pi * s / spokes
                way = np.array([math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)])
                points.append(centre + way * radius * (1 + 0.045 * math.exp(-(a / 0.36) ** 4)))
                angle.append(a)
                spoke.append([math.cos(b), math.sin(b), a * 0.5])
        for r in range(rings):
            for s in range(spokes):
                n = (s + 1) % spokes
                faces.append([first + r * spokes + s, first + r * spokes + n, first + (r + 1) * spokes + n, first + (r + 1) * spokes + s])
        share = np.zeros(2 * (rings + 1) * spokes)
        share[first:first + (rings + 1) * spokes] = 1
        groups[f"eye.{side}"] = share
    ob = make_object("Eyes", points, faces, groups)
    ob.data.materials.append(material)
    values(ob, angle=np.array(angle), spoke=np.array(spoke))
    return ob


def values(ob, **tables):
    for name, t in tables.items():
        vector = t.ndim == 2
        store = ob.data.attributes.new(name, "FLOAT_VECTOR" if vector else "FLOAT", "POINT")
        store.data.foreach_set("vector" if vector else "value", t.astype("f4").ravel())


def add_shape(ob, name, points):
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis")
    ob.shape_key_add(name=name).data.foreach_set("co", points.astype("f4").ravel())


def bind(ob, rig):
    mod = ob.modifiers.new("Skeleton", "ARMATURE")
    mod.object, mod.use_deform_preserve_volume = rig, True


def even_joints(ob, share, rounds=10):
    """Smooth the pinching that bending leaves at shoulders, hips, and knees."""
    add_group(ob, "Limbs", share)
    mod = ob.modifiers.new("Joints", "CORRECTIVE_SMOOTH")
    mod.factor, mod.iterations, mod.smooth_type, mod.vertex_group = 0.5, rounds, "LENGTH_WEIGHTED", "Limbs"


def filled(body, p):
    """Her body after breathing in: wider, deeper ribs."""
    chest = body.head["spine02"]
    rise = np.exp(-((p[:, 2] - chest[2]) / 0.12) ** 2) * np.clip((0.19 - abs(p[:, 0])) / 0.05, 0, 1)
    belly = np.exp(-((p[:, 2] - body.head["spine04"][2]) / 0.08) ** 2) * np.clip((0.19 - abs(p[:, 0])) / 0.05, 0, 1)
    front = np.clip((chest[1] - p[:, 1]) / 0.06 + 0.3, 0, 1)
    out = p.copy()
    out[:, 0] *= 1 + 0.030 * rise
    out[:, 1] -= front * (0.009 * rise + 0.006 * belly)
    out[:, 2] += 0.003 * rise
    return out


def main():
    assets, output = map(pathlib.Path, sys.argv[sys.argv.index("--") + 1:][:2])
    output.mkdir(parents=True, exist_ok=True)
    cache = output.resolve() / "cache"
    cache.mkdir(exist_ok=True)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    bpy.context.scene.render.fps = movement.FPS

    body = Body(assets)
    rig = movement.make_rig(body)
    check = movement.animate(rig, body)
    print(f"front knee {check['knee'][0]:.2f} to {check['knee'][1]:.2f} degrees, ankles move {check['slide'] * 1000:.4f} mm")
    if max(abs(k - movement.FRONT_KNEE) for k in check["knee"]) > KNEE_SPARE or check["slide"] > 0.0001:
        raise SystemExit("error: the front knee misses its target, or her feet slide")

    # One level of smoothing is built in, so small details can be painted.
    cage, (open_points, shut_points, shares) = part(body.skin, body.points, body.shut, body.weights)
    skin, faces, (shares,) = smooth(open_points, cage, shares)
    shut, _, _ = smooth(shut_points, cage)
    way = normals(skin, faces)
    head_share = shares[:, body.bones.index("head")]
    far = [i for i, b in enumerate(body.bones) if b.startswith(("head", "neck", "eye", "finger", "toe", "wrist", "foot"))]
    limbs = np.clip(1 - 1.5 * shares[:, far].sum(1), 0, 1)

    # Cloth only needs a coarse body to rest on.
    solid_faces, (sp, sw) = part([f for f in body.skin if body.weights[f][:, far].sum(1).max() < 0.9], body.points, body.weights)
    sl = np.clip(1 - 1.5 * sw[:, far].sum(1), 0, 1)
    collider = make_object("Collider", sp, solid_faces)
    for i, b in enumerate(body.bones):
        if sw[:, i].max() > 0.001:
            add_group(collider, b, sw[:, i])
    add_shape(collider, "breath", filled(body, sp))
    bind(collider, rig)
    even_joints(collider, sl)
    movement.key_shapes(collider, breath=movement.breath)
    garment, frames, edge = clothes.make_top(body, rig, skin, faces, shares, collider)

    dark = looks.hair_material("Hair", 0.80, 0.45)
    scalp = hair.grow(body, rig, skin, faces, head_share, dark, looks.hair_material("Brow hair", 0.95, 0.1))
    marks = paint(body, skin, way, head_share, scalp)
    fit = clothes.Cut(body)
    hidden = (fit.leggings(skin) > 0.025) | (fit.top(skin) > 0.025)
    shown, (p, s, shut, limbs, *marked) = part([f for f in faces if not hidden[f].all()], skin, shares, shut, limbs, *marks.values())
    her = make_object("Skin", p, shown)
    her.data.materials.append(looks.skin_material())
    for i, b in enumerate(body.bones):
        if s[:, i].max() > 0.001:
            add_group(her, b, s[:, i])
    values(her, rest=p, **dict(zip(marks, marked)))
    add_shape(her, "breath", filled(body, p))
    add_shape(her, "blink", shut)
    # Halfway shut, lids bow outwards, or they cut through the round eye.
    step = shut - p
    eye = np.where(p[:, :1] > 0, body.eyes[0][0][None], body.eyes[1][0][None])
    out = (p + step / 2) - eye
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    add_shape(her, "bow", p + out * (step ** 2).sum(1, keepdims=True) / (2 * body.eyes[0][1]))
    bind(her, rig)
    even_joints(her, limbs)
    fine = her.modifiers.new("Smooth", "SUBSURF")
    fine.levels = fine.render_levels = 1
    movement.key_shapes(her, breath=movement.breath, blink=movement.blink, bow=lambda t: movement.blink(t) * (1 - movement.blink(t)))

    bind(eyeballs(body, looks.eye_material()), rig)
    lash = hair.lashes(body, looks.plain("Lashes", (0.012, 0.008, 0.007, 1), 0.5))
    bind(lash, rig)
    movement.key_shapes(lash, blink=movement.blink)

    jump = np.linalg.norm(frames[0] - frames[-1], axis=1).max() * 1000
    usual = np.linalg.norm(np.diff(frames, axis=0), axis=2).max() * 1000
    print(f"top: {len(edge)} points, {jump:.2f} mm between the last and first frames, at most {usual:.2f} mm elsewhere")
    clothes.add_top(garment, frames, edge, looks.fabric("Top", looks.srgb(190, 116, 98), 2600.0, 0.25, 0.014), cache, her)
    legs, limbs = clothes.make_leggings(body, rig, skin, faces, shares, looks.fabric("Leggings", looks.srgb(66, 88, 98), 3200.0, 0.12, 0.018, creases=True))
    even_joints(legs, limbs, 20)
    clothes.finish(legs, 1)
    movement.key_bend(legs.data.materials[0])

    room.build_room()
    room.light_room()
    room.add_cameras()
    room.set_render()
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 0, movement.FRAMES - 1
    scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve() / "scene.blend"), compress=True)
    print("saved scene.blend")


if __name__ == "__main__":
    main()
