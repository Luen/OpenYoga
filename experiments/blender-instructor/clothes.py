"""Her tank top and leggings, folded by Blender's cloth simulation."""

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from body import add_group, coords, make_object, part, smooth
from movement import FRAMES, SETTLE


def soft(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def outside(x, z, wide, tall):
    """Distance from the edge of an ellipse-shaped hole, positive on the cloth."""
    return (np.hypot(x / wide, z / tall) - 1) * min(wide, tall)


class Cut:
    """Where each garment ends on her body. Positive is cloth, and zero its edge."""

    def __init__(self, body):
        head = body.head
        self.hip, self.knee = head["upperleg01.L"], head["lowerleg01.L"]
        self.waist, self.hem = self.hip[2] + 0.155, head["foot.L"][2] + 0.055
        self.shoulder, self.neck = head["upperarm01.L"], head["neck01"]

    def leggings(self, p):
        return np.minimum(np.minimum(p[:, 2] - self.hem, self.waist - p[:, 2]), 0.34 - abs(p[:, 0]))

    def armhole(self, p):
        return outside(abs(p[:, 0]) - self.shoulder[0] - 0.010, p[:, 2] - self.shoulder[2] + 0.010, 0.074, 0.106)

    def top(self, p):
        x = abs(p[:, 0])
        arm = np.minimum(self.armhole(p), self.shoulder[0] + 0.004 - x)
        rise = p[:, 2] - self.neck[2] - 0.045
        front = soft((self.neck[1] - p[:, 1]) / 0.02 + 0.5)
        neck = outside(x, rise, 0.090, 0.130) * front + outside(x, rise, 0.090, 0.085) * (1 - front)
        tall = np.minimum(p[:, 2] - self.waist + 0.055, self.neck[2] + 0.06 - p[:, 2])
        return np.minimum(np.minimum(arm, neck), tall)


def cut(points, faces, inside):
    """Cut a mesh along `inside` = 0, moving its edge points onto the line."""
    value = inside(points)
    faces = [f for f in faces if value[f].mean() > 0]
    faces, (points,) = part(largest(faces), points)
    edge = list(rim(faces))
    for _ in range(4):
        p = points[edge]
        v = inside(p)
        slope = np.stack([(inside(p + d) - inside(p - d)) / 2e-3 for d in np.eye(3) * 1e-3], 1)
        step = -v[:, None] * slope / np.maximum((slope ** 2).sum(1, keepdims=True), 0.2)
        size = np.linalg.norm(step, axis=1, keepdims=True)
        points[edge] = p + step * np.minimum(1, 0.012 / np.maximum(size, 1e-9))
    return points, faces


def rim(faces):
    seen = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            key = (min(a, b), max(a, b))
            seen[key] = seen.get(key, 0) + 1
    return {i for key, n in seen.items() if n == 1 for i in key}


def largest(faces):
    """Keep only the biggest piece, without loose scraps."""
    up = {}

    def find(i):
        while up.setdefault(i, i) != i:
            up[i] = up[up[i]]
            i = up[i]
        return i

    for f in faces:
        for i in f[1:]:
            up[find(i)] = find(f[0])
    homes = [find(f[0]) for f in faces]
    best = max(set(homes), key=homes.count)
    return [f for f, h in zip(faces, homes) if h == best]


def settle(points, faces, skin, skin_faces, gap, loose, rounds=12):
    """Rest cloth `gap` off the skin where `loose` is 0. Where it is 1, only keep it outside."""
    tree = BVHTree.FromPolygons(skin.tolist(), skin_faces)
    near = [set() for _ in points]
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            near[a].add(b)
            near[b].add(a)
    fixed = rim(faces)
    points = points.copy()
    for turn in range(rounds):
        if turn < rounds - 2:
            mean = np.array([points[list(n)].mean(0) for n in near])
            share = np.array([0.0 if i in fixed else 0.45 for i in range(len(points))])
            points += (mean - points) * share[:, None]
        for i, p in enumerate(points):
            spot, way, _, _ = tree.find_nearest(p)
            off = float((p - np.array(spot)) @ np.array(way))
            want = gap if off < gap else off + (gap - off) * (1 - loose[i])
            points[i] = p + np.array(way) * (want - off)
    return points


def borrow_weights(points, skin, weights):
    """Give each cloth point the bone weights of the skin around it."""
    tree = KDTree(len(skin))
    for i, p in enumerate(skin):
        tree.insert(p, i)
    tree.balance()
    out = np.zeros((len(points), weights.shape[1]))
    for i, p in enumerate(points):
        for _, j, far in tree.find_n(p, 10):
            out[i] += weights[j] / (far + 0.004) ** 2
    return out / out.sum(1, keepdims=True)


def follow(ob, rig, body, weights):
    for i, b in enumerate(body.bones):
        if weights[:, i].max() > 0.001:
            add_group(ob, b, weights[:, i])
    mod = ob.modifiers.new("Skeleton", "ARMATURE")
    mod.object, mod.use_deform_preserve_volume = rig, True


def tights_shape(body):
    faces, (shape,) = part(body.groups["helper-tights"], body.points)
    shape, faces, _ = smooth(shape, faces, levels=1)
    return shape, faces


def make_top(body, rig, skin, skin_faces, skin_weights, collider):
    """Simulate the top. Returns its faces, looping frames, and distance from the edge."""
    fit = Cut(body)
    arm = [i for i, b in enumerate(body.bones) if b.startswith(("upperarm", "lowerarm", "wrist", "finger"))]
    is_arm = (skin_weights[:, arm].sum(1) > 0.25) & (skin[:, 2] < fit.shoulder[2] - 0.02)
    points, faces = cut(*tights_shape(body), fit.top)
    edge = fit.top(points)
    below, hole = fit.shoulder[2] - points[:, 2], fit.armhole(points)
    points = settle(points, faces, skin, [f for f in skin_faces if not is_arm[f].any()], 0.0055,
                    soft((below + 0.03) / 0.10) * soft(hole / 0.07))
    # Held at the straps and armholes, and free from below the chest to the hem.
    pin = 1 - 0.97 * soft((below - 0.04) / 0.17) * soft((hole - 0.015) / 0.09)
    ob = make_object("Top sim", points, faces, {"Pin": pin})
    follow(ob, rig, body, borrow_weights(points, skin[~is_arm], skin_weights[~is_arm]))
    cloth = ob.modifiers.new("Cloth", "CLOTH")
    s, c = cloth.settings, cloth.collision_settings
    s.quality, s.mass = 8, 0.14
    s.tension_stiffness = s.compression_stiffness = 14
    s.shear_stiffness, s.bending_stiffness = 6, 0.25
    s.tension_damping = s.compression_damping = s.shear_damping = 12
    s.bending_damping, s.air_damping = 1.0, 2.0
    s.vertex_group_mass, s.pin_stiffness = "Pin", 1.0
    s.shrink_min = -0.035  # Cut wider than her body. Without spare width it cannot fold.
    c.distance_min, c.collision_quality, c.use_self_collision = 0.003, 3, False
    last = 2 * FRAMES - 1
    cloth.point_cache.frame_start, cloth.point_cache.frame_end = -SETTLE, last
    assert cloth.point_cache.frame_start == -SETTLE, "Blender refused the cloth's start frame"
    collider.modifiers.new("Collision", "COLLISION")
    collider.collision.thickness_outer = 0.003  # Leaves room for the leggings.
    collider.collision.cloth_friction, collider.collision.damping = 12, 0.6

    seen = []
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = -SETTLE, last
    for f in range(-SETTLE, last + 1):
        scene.frame_set(f)
        if f >= 0:
            seen.append(coords(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data))
    bpy.data.objects.remove(ob)
    bpy.data.objects.remove(collider)
    first, second = np.stack(seen[:FRAMES]), np.stack(seen[FRAMES:])
    # Keep the second pass, and ease its end into the end of the first, which
    # leads into the second. The loop then closes without a jump.
    share = soft((np.arange(FRAMES) - (FRAMES - 31)) / 30)[:, None, None]
    loop = second * (1 - share) + first * share
    # Take out flutter that lasts only a frame or two.
    loop = sum(w * np.roll(loop, k, 0) for k, w in ((-2, 0.1), (-1, 0.2), (0, 0.4), (1, 0.2), (2, 0.1)))
    return faces, iron(loop, faces), edge


def iron(frames, faces, rounds=3):
    """Smooth small kinks. Edges are only smoothed along themselves."""
    edges = {(min(a, b), max(a, b)) for f in faces for a, b in zip(f, f[1:] + f[:1])}
    edge = rim(faces)
    pairs = np.array([(a, b) for a, b in edges if (a in edge) == (b in edge)])
    count = np.bincount(pairs.ravel(), minlength=frames.shape[1])[None, :, None]
    out = frames.copy()
    for _ in range(rounds):
        total = np.zeros_like(out)
        for a, b in (pairs.T, pairs.T[::-1]):
            for axis in range(3):
                for f in range(len(out)):
                    total[f, :, axis] += np.bincount(a, out[f, b, axis], out.shape[1])
        out += 0.4 * (total / np.maximum(count, 1) - out) * (count > 0)
    return out


def make_leggings(body, rig, skin, skin_faces, skin_weights, material):
    """Leggings that stretch with her, and crease where she bends.

    Cloth simulation made these jitter: behind a bent knee, tight cloth is
    squeezed between two parts of the leg.
    """
    fit = Cut(body)
    points, faces = cut(*tights_shape(body), fit.leggings)
    points, faces, _ = smooth(points, faces, levels=1)
    points = settle(points, faces, skin, skin_faces, 0.0022, np.zeros(len(points)), 6)
    edge = fit.leggings(points)
    weights = borrow_weights(points, skin, skin_weights)
    x, y, z = points.T
    side = abs(x) - fit.knee[0]
    wander = 0.8 * np.sin(side * 55 + z * 21) + 0.5 * np.sin(y * 80 + 1.3)

    def ridges(length, slant=0.0):
        """Uneven bands around the leg, sharper at the top like real creases."""
        wave = np.sin(2 * np.pi * (z + slant * abs(x)) / length + 2.2 * wander + 3 * np.sign(x))
        return (0.5 + 0.5 * wave) ** 1.8 * (0.6 + 0.4 * np.sin(side * 90 + y * 70 + z * 40))

    behind = soft((y - fit.knee[1]) / 0.05 + 0.45)
    knee = np.exp(-((z - fit.knee[2] - 0.005) / 0.060) ** 2) * (0.25 + 0.75 * behind)
    groin = np.exp(-((z - fit.hip[2] + 0.005 - 0.35 * (abs(x) - 0.08)) / 0.050) ** 2) * soft((fit.hip[1] - y) / 0.05 + 0.6)
    ankle = np.exp(-((z - fit.hem - 0.030) / 0.028) ** 2)
    always = 0.0008 * knee * ridges(0.030) + 0.0016 * ankle * ridges(0.017) + 0.0005 * groin * ridges(0.055, 0.9)
    bent = (0.0042 * knee * ridges(0.026) + 0.0016 * groin * ridges(0.055, 0.9)) * np.where(x > 0, 1.0, 0.25)
    hold = soft(edge / 0.02)
    ob = make_object("Leggings", points, faces)
    ob.data.materials.append(material)
    keep(ob, points, edge, always=always * hold, bent=bent * hold)
    follow(ob, rig, body, weights)
    return ob, np.ones(len(points))


def keep(ob, rest, edge, **more):
    """Remember where each point started, so fabric patterns move with it."""
    ob.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rest.astype("f4").ravel())
    for key, values in dict(edge=edge, **more).items():
        ob.data.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", values.astype("f4"))


def finish(ob, levels):
    even = ob.modifiers.new("Smooth", "SUBSURF")
    even.levels = even.render_levels = levels
    thick = ob.modifiers.new("Thickness", "SOLIDIFY")
    thick.thickness, thick.offset = 0.0013, 1.0


def add_top(faces, frames, edge, material, cache, skin):
    """The top, playing back its simulated frames."""
    ob = make_object("Top", frames[0], faces)
    ob.data.materials.append(material)
    keep(ob, frames[0], edge)
    # The extra last sample is frame 0, so motion blur also loops.
    path = cache / "top.pc2"
    with path.open("wb") as out:
        out.write(b"POINTCACHE2\0" + np.array([1, len(edge)], "<i4").tobytes() + np.array([0, 1], "<f4").tobytes())
        out.write(np.array([len(frames) + 1], "<i4").tobytes())
        out.write(np.concatenate([frames, frames[:1]]).astype("<f4").tobytes())
    play = ob.modifiers.new("Folds", "MESH_CACHE")
    play.cache_format, play.filepath, play.frame_start = "PC2", str(path), 0
    # Keep the neckline and armholes from dipping into her skin.
    add_group(ob, "Rim", 1 - soft((edge - 0.012) / 0.020))
    rest = ob.modifiers.new("Rest on skin", "SHRINKWRAP")
    rest.target, rest.wrap_mode, rest.offset, rest.vertex_group = skin, "OUTSIDE", 0.0022, "Rim"
    finish(ob, 2)
