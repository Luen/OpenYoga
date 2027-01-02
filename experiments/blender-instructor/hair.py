"""Her hair, brows, and lashes, grown as real curves."""

import math

import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

from body import Body, make_object


class Scalp:
    def __init__(self, body):
        ids = Body.ids(body.skin)
        p = body.points[ids[body.weight(ids, "head") > 0.5]]
        self.centre = np.array([0, p[:, 1].mean() + 0.052, p[:, 2].max() - 0.105])
        d = p - self.centre
        x, y, z = abs(d[:, 0]), abs(d[:, 1] - 0.012), d[:, 2]
        ears = (y < 0.050) & (((x > 0.064) & (z < 0.022)) | ((x > 0.0715) & (z < 0.048)))
        # Her cheeks are left out too. Skin just below the hairline still counts.
        face = np.degrees(np.arctan2(x, -d[:, 1])) < 62
        q = p[~ears & (z > -0.10) & (~face | (self.inside(p) > -0.014))]
        self.radii = np.linalg.norm(q - self.centre, axis=1)
        self.ways = (q - self.centre) / self.radii[:, None]
        self.radii = self.radii / self.oval(self.ways)

    @staticmethod
    def oval(way):
        """A plain egg-shaped skull, narrower than it is long. Without it, the gaps
        left by her ears fill in too wide."""
        return 1 / np.linalg.norm(way / np.array([0.075, 0.100, 0.105]), axis=1)

    def inside(self, p):
        """Positive where hair grows. Zero is the hairline."""
        x, y, z = (np.asarray(p) - self.centre).T
        uneven = 0.0018 * np.sin(x * 260 + 1.0) + 0.0014 * np.sin(x * 610 + z * 300)
        # The hairline's height, going round from her forehead (0) to her nape
        # (180): a round brow, a dip at the temples, sideburns, and over the ears.
        round_to = np.degrees(np.arctan2(abs(x), -y))
        line = np.interp(round_to, (0, 20, 36, 50, 62, 70, 77, 84, 92, 112, 124, 140, 180),
                         (0.064, 0.065, 0.063, 0.050, 0.030, 0.008, -0.014, -0.004, 0.008, 0.002, -0.042, -0.074, -0.084))
        return (z - line) * 0.7 + uneven

    def on_ear(self, p):
        """Whether each point stands clear of her skull."""
        d = np.asarray(p) - self.centre
        low = (d[:, 2] < 0.036) & (abs(d[:, 0]) > 0.050) & (abs(d[:, 1] - 0.012) < 0.045)
        return low & (np.linalg.norm(d, axis=1) - self.radius(unit(d)) > 0.0022)

    def radius(self, way):
        """Smoothed distance from the middle of her skull to its surface."""
        out = []
        for w in np.array_split(way, max(1, len(way) // 4000)):
            near = np.exp(-(2 - 2 * w @ self.ways.T) / 0.008) + 1e-12
            out.append(near @ self.radii / near.sum(1))
        return np.concatenate(out) * self.oval(way)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def taper(strands, root, rng, tip=0.35):
    along = np.linspace(0, 1, strands.shape[1])
    return root * rng.uniform(0.75, 1.25, (len(strands), 1)) * (1 - (1 - tip) * along[None] ** 2)


def curves(name, groups, material, rig):
    """Hair curves that follow her head. `groups` holds (strands, radii) pairs."""
    data = bpy.data.hair_curves.new(name)
    data.add_curves([p.shape[1] for p, _ in groups for _ in range(len(p))])
    data.attributes["position"].data.foreach_set("vector", np.concatenate([p.reshape(-1, 3) for p, _ in groups]).astype("f4").ravel())
    radius = data.attributes.get("radius") or data.attributes.new("radius", "FLOAT", "POINT")
    radius.data.foreach_set("value", np.concatenate([r.ravel() for _, r in groups]).astype("f4"))
    data.materials.append(material)
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    bone = rig.data.bones["head"]
    ob.parent, ob.parent_type, ob.parent_bone = rig, "BONE", "head"
    ob.matrix_parent_inverse = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
    return ob


def scatter(points, faces, count, rng):
    """Even random spots on a mesh, and which way is out."""
    tris = np.array([t for f in faces for t in ([f[0], f[1], f[2]], [f[0], f[2], f[-1]])[:len(f) - 2]])
    a, b, c = points[tris[:, 0]], points[tris[:, 1]], points[tris[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    pick = rng.choice(len(tris), count, p=area / area.sum())
    u, v = np.sqrt(rng.random((count, 1))), rng.random((count, 1))
    return (1 - u) * a[pick] + u * (1 - v) * b[pick] + u * v * c[pick]


BACK = unit(np.array([0, 1.0, 0.34]))  # Towards her bun.


def combed(scalp, root, rng, length=1.0, steps=16):
    """Hairs that lie over the skull from `root` towards the bun."""
    way = unit(root - scalp.centre)
    angle = np.arccos(np.clip(way @ BACK, -1, 1))[:, None]
    t = np.linspace(0, 1, steps)[None, :] * np.broadcast_to(length, (len(root),))[:, None]
    s = np.maximum(np.sin(angle), 1e-3)
    aim = unit(way[:, None] * (np.sin((1 - t) * angle) / s)[..., None] + BACK * (np.sin(t * angle) / s)[..., None])
    # Locks: neighbouring hairs share the same gentle waves.
    lock = np.round(root / 0.007).astype(int) @ np.array([73, 179, 283])
    phase, strong = (lock * 0.618) % 1 * 2 * math.pi, 0.3 + (lock * 0.414) % 1
    side = unit(np.cross(aim, BACK + 1e-6))
    rise = 0.0004 + 0.0058 * np.sin(np.minimum(t * 1.1, 1) * math.pi / 2) * np.minimum(1, angle)
    rise = rise + 0.0011 * np.sin(t * 9 + phase[:, None]) * strong[:, None] * np.minimum(t * 5, 1)
    rise = rise + rng.uniform(0, 0.0028, (len(root), 1)) * np.minimum(t * 4, 1) + 0.022 * np.maximum(0, t - 0.82)
    reach = scalp.radius(aim.reshape(-1, 3)).reshape(aim.shape[:2])
    wander = rng.normal(0, 0.0010, (len(root), 1)) * np.sin(t * rng.uniform(3, 9, (len(root), 1)) + rng.uniform(0, 6, (len(root), 1)))
    path = scalp.centre + aim * (reach + rise)[..., None] + side * (wander * np.minimum(t * 4, 1))[..., None]
    path[:, 0] = root
    return path


def grow(body, rig, skin, skin_faces, head_share, material, brow_material):
    rng = np.random.default_rng(21)
    scalp = Scalp(body)
    top = [f for f in skin_faces if head_share[f].min() > 0.5 and skin[f, 2].mean() > scalp.centre[2] - 0.11]
    spots = scatter(skin, top, 190000, rng)
    inside = scalp.inside(spots)
    ear = scalp.on_ear(spots)
    thick = rng.random(len(spots)) < np.clip((inside + 0.001) / 0.020, 0.0, 1.0)
    roots = spots[thick & ~ear & (spots[:, 2] > scalp.centre[2] - 0.098)][:52000]
    main = combed(scalp, roots, rng)
    # Fine new growth softens the hairline.
    fringe = spots[(inside > -0.006) & (inside < 0.007) & ~ear][:2200]
    baby = combed(scalp, fringe, rng, rng.uniform(0.08, 0.30, len(fringe)), 7)
    # A few hairs have worked free.
    loose = main[rng.choice(len(main), 380, replace=False)].copy()
    t = np.linspace(0, 1, loose.shape[1])[None, :, None]
    lift = rng.gamma(2.0, 0.0022, (len(loose), 1, 1)) * np.sin(t * math.pi * rng.uniform(0.5, 1, (len(loose), 1, 1)))
    loose += unit(loose - scalp.centre) * lift + rng.normal(0, 0.003, (len(loose), 1, 3)) * t ** 2

    # The bun: hair wound around a soft ring.
    middle = scalp.centre + BACK * (scalp.radius(BACK[None])[0] + 0.021)
    across, other = np.array([1.0, 0, 0]), np.cross(BACK, [1.0, 0, 0])

    def wound(count, puff):
        begin, around = rng.uniform(0, 2 * math.pi, (2, count, 1))
        t = np.linspace(0, 1, 26)[None]
        a = begin + t * rng.uniform(1.4, 2.6, (count, 1)) * math.pi
        b = around + t * 2.6 + 0.35 * np.sin(3 * a)
        fat = 0.0150 * np.sqrt(rng.uniform(0.55, 1, (count, 1))) * puff
        ring = 0.0185 + fat * np.cos(b) + 0.0012 * np.sin(5 * a + around)
        return (middle + across * (np.cos(a) * ring)[..., None] + other * (np.sin(a) * ring)[..., None]
                + BACK * (fat * 1.15 * np.sin(b))[..., None] + rng.normal(0, 0.0005, (count, 1, 3)))

    groups = [(main, taper(main, 0.000046, rng)), (baby, taper(baby, 0.000026, rng, 0.1)), (loose, taper(loose, 0.000034, rng))]
    groups += [(g, taper(g, r, rng)) for g, r in ((wound(7500, 1.0), 0.000050), (wound(260, 1.13), 0.000034))]
    curves("Hair", groups, material, rig)
    curves("Brows", [brows(body, skin, skin_faces, rng)], brow_material, rig)
    return scalp


def brows(body, skin, skin_faces, rng):
    """Short hairs that sweep outwards along a gentle arch."""
    face = BVHTree.FromPolygons(skin.tolist(), skin_faces)
    strands = []
    for eye, _ in body.eyes:
        out = np.sign(eye[0])
        for _ in range(520):
            t, across = rng.random(), rng.normal(0, 0.24)
            wide = 0.0074 * min(1, 0.5 + t * 2.6) * (1 - 0.78 * t * t)
            x = abs(eye[0]) - 0.0170 + 0.0405 * t
            z = eye[2] + 0.0130 + 0.0052 * math.sin(math.pi * min(1, t * 0.80 + 0.02)) - 0.0035 * t * t + across * wide
            lean = math.radians(64 - 74 * min(1, t * 1.5) - across * 34 + rng.normal() * 8)
            long = rng.uniform(0.0050, 0.0080) * (1 - 0.3 * t)
            strand = []
            for d in np.linspace(0, 1, 6):
                px, pz = (x + math.cos(lean - 0.3 * d) * long * d) * out, z + math.sin(lean - 0.3 * d) * long * d
                hit, _, _, _ = face.ray_cast((px, eye[1] - 0.15, pz), (0, 1, 0))
                strand.append([px, hit.y - 0.0001 - 0.0008 * math.sin(math.pi * d * 0.7), pz])
            strands.append(strand)
    strands = np.array(strands)
    return strands, taper(strands, 0.000040, rng, 0.15)


def lashes(body, material):
    """Lashes as thin tubes, with a second shape for shut eyes."""
    rng = np.random.default_rng(13)
    shapes = {"open": [], "shut": []}
    for s, side in enumerate("lr"):
        eye = body.eyes[s][0]
        for strip, upper in (("1", False), ("2", True)):
            ids = Body.ids(body.groups[f"helper-{side}-eyelashes-{strip}"])
            line = lid_edge(body.points[ids], eye)
            if len(line) < 4:
                continue
            picks = [(rng.uniform(0, len(line) - 1.001), rng.uniform(0, 1), rng.normal(0, 0.08)) for _ in range(95 if upper else 45)]
            for name, points, shut in (("open", body.points, 0.0), ("shut", body.shut, 1.0)):
                edge = points[ids[line]]
                for spot, grow_by, fan in picks:
                    k = int(spot)
                    root = edge[k] + (edge[k + 1] - edge[k]) * (spot - k)
                    away = unit(root - eye)
                    root = root + away * 0.0011
                    long = 0.0052 + 0.0024 * grow_by if upper else 0.0026 + 0.0012 * grow_by
                    lift = np.array([0, 0, (1 - 1.3 * shut) if upper else -1.0])
                    fan_out = np.array([(root[0] - eye[0]) * 22 + fan, 0, 0])
                    d = np.linspace(0, 1, 6)[:, None]
                    shapes[name].append(root + away * long * d * (1 - 0.25 * d) + lift * long * 0.62 * d * d + fan_out * long * d)
    tubes = {k: np.array(v) for k, v in shapes.items()}
    ring = np.array([[math.cos(a), 0.3 * math.sin(a), math.sin(a)] for a in (0, 2.094, 4.189)])
    thick = 0.000065 * (1 - 0.8 * np.linspace(0, 1, 6))
    count = len(tubes["open"])
    solid = {k: (v[:, :, None] + ring[None, None] * thick[None, :, None, None]).reshape(-1, 3) for k, v in tubes.items()}
    faces = [[n * 18 + k * 3 + c, n * 18 + k * 3 + (c + 1) % 3, n * 18 + k * 3 + 3 + (c + 1) % 3, n * 18 + k * 3 + 3 + c]
             for n in range(count) for k in range(5) for c in range(3)]
    ob = make_object("Lashes", solid["open"], faces, {"head": np.ones(count * 18)})
    ob.data.materials.append(material)
    ob.shape_key_add(name="Basis")
    shut = ob.shape_key_add(name="blink")
    shut.data.foreach_set("co", solid["shut"].astype("f4").ravel())
    return ob


def lid_edge(strip, eye):
    """Which points of a lash strip touch the lid, in order across the eye."""
    slots = np.linspace(strip[:, 0].min() - 1e-6, strip[:, 0].max() + 1e-6, 10)
    near = np.linalg.norm(strip - eye, axis=1)
    out = []
    for low, high in zip(slots[:-1], slots[1:]):
        ids = np.flatnonzero((strip[:, 0] >= low) & (strip[:, 0] <= high))
        if len(ids):
            out.append(ids[near[ids].argmin()])
    # Past the corners only the overhanging tips are left, and they jut forward.
    first = last = len(out) // 2
    while first > 0 and strip[out[first - 1], 1] > strip[out[first], 1] - 0.0008:
        first -= 1
    while last + 1 < len(out) and strip[out[last + 1], 1] > strip[out[last], 1] - 0.0008:
        last += 1
    return np.array(out[first:last + 1])
