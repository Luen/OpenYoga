"""Original hair: strands combed back over the skull into a low bun."""

import math
import struct

import numpy as np
from scipy.spatial import cKDTree

SCALP_ROOTS, STRANDS_PER_ROOT = 4200, 7
BUN_GUIDES, STRANDS_PER_BUN_GUIDE = 520, 10
STRAND_RADIUS = 0.000055


class Scalp:
    """Where hair grows, measured from the centre of the skull in metres."""

    def __init__(self, points, head_weight, surface):
        head = np.intersect1d(np.where(head_weight > 0.5)[0], surface)
        self.centre = np.array([0, points[head, 1].max() - 0.105, points[head, 2].mean() - 0.012])

    def inside(self, points):
        """Positive where hair grows. Zero is the hairline."""
        q = points - self.centre
        # High on the forehead and low at the nape, then curving down to the ear.
        forehead = (q[:, 1] - 0.052) * 0.80 - (q[:, 2] - 0.058) * 0.60
        temple = -(q[:, 2] + 0.034 - 1.35 * np.clip(q[:, 1], 0, None)) * 0.62
        return np.minimum(forehead, temple)

    def paint(self, points, head_weight):
        """Darken the skin beneath the hair so no scalp shows through."""
        cover = np.clip((self.inside(points) - 0.002) / 0.016, 0, 1)[:, None]
        return 1 - cover * (head_weight[:, None] > 0.5) * np.array([[0.84, 0.90, 0.93]])


def write_hair(path, scalp, points, head_weight, faces):
    rng = np.random.default_rng(7)
    centre = scalp.centre
    skull = points[head_weight > 0.5]
    ears = (abs(skull[:, 0]) > 0.062) & (skull[:, 1] < centre[1] + 0.02)
    skull = skull[(scalp.inside(skull) > -0.012) & ~ears]
    radius = np.linalg.norm(skull - centre, axis=1)
    tree = cKDTree((skull - centre) / radius[:, None])

    def skull_radius(direction):
        distance, i = tree.query(direction, k=40)
        near = np.exp(-((distance / 0.16) ** 2)) + 1e-9
        return (radius[i] * near).sum(-1) / near.sum(-1)

    # Scatter roots evenly over the scalp, thinning them towards the hairline.
    quads, areas = [], []
    for face in faces:
        quad = points[face]
        if quad.mean(0)[1] > centre[1] - 0.09 and head_weight[face].min() > 0.5:
            quads.append(quad)
            areas.append(np.linalg.norm(np.cross(quad[2] - quad[0], quad[3] - quad[1])) / 2)
    quads, areas = np.array(quads), np.array(areas)
    quad = quads[rng.choice(len(quads), 9000, p=areas / areas.sum())]
    s = rng.random((9000, 2, 1))
    roots = (quad[:, 0] * (1 - s[:, 0]) + quad[:, 1] * s[:, 0]) * (1 - s[:, 1]) + (
        quad[:, 3] * (1 - s[:, 0]) + quad[:, 2] * s[:, 0]
    ) * s[:, 1]
    inside = scalp.inside(roots)
    thinning = rng.random(len(roots)) < np.clip((inside + 0.002) / 0.010, 0.12, 1)
    roots = roots[(inside > -0.002) & thinning & (roots[:, 1] > centre[1] - 0.085)][:SCALP_ROOTS]

    back = np.array([0, 0.30, -1.0])
    back /= np.linalg.norm(back)
    bun = centre + back * (skull_radius(back[None])[0] + 0.024)
    guides = []
    for root in roots:
        direction = root - centre
        direction /= np.linalg.norm(direction)
        angle = math.acos(np.clip(direction @ back, -1, 1))
        path_points = []
        for k in range(12):
            t = k / 11
            aim = direction
            if angle > 1e-3:
                aim = (math.sin((1 - t) * angle) * direction + math.sin(t * angle) * back) / max(math.sin(angle), 1e-4)
            aim = aim / np.linalg.norm(aim)
            lift = (
                0.0008
                + 0.0060 * math.sin(math.pi * min(1, t * 1.15) * 0.5) * min(1, angle)
                + 0.006 * max(0, t - 0.8) / 0.2
            )
            path_points.append(centre + aim * (skull_radius(aim[None])[0] + lift))
        guides.append((np.array(path_points), STRANDS_PER_ROOT, 0.0022))

    side = np.cross(back, [1, 0, 0])
    side /= np.linalg.norm(side)
    other = np.cross(back, side)
    for _ in range(BUN_GUIDES):
        start = rng.random() * 2 * math.pi
        around = rng.random() * 2 * math.pi
        thick = 0.0105 * math.sqrt(rng.random() * 0.35 + 0.65)
        path_points = []
        for k in range(20):
            t = k / 19
            turn, twist = start + t * 2.6 * math.pi, around + t * 2.2
            ring = 0.0165 + thick * math.cos(twist)
            path_points.append(
                bun
                + (side * math.cos(turn) + other * math.sin(turn)) * ring
                + back * (thick * 1.25 * math.sin(twist))
            )
        guides.append((np.array(path_points), STRANDS_PER_BUN_GUIDE, 0.0016))
    _write_tubes(path, guides, centre, rng)


def _write_tubes(path, guides, centre, rng):
    """Grow strands around each guide and write them as three-sided tubes."""
    vertices, triangles, base = [], [], 0
    corner = np.arange(4) * 2 * math.pi / 3
    for points, strands, spread in guides:
        k = len(points)
        along = np.gradient(points, axis=0)
        along /= np.linalg.norm(along, axis=1, keepdims=True) + 1e-12
        outward = points - centre
        outward /= np.linalg.norm(outward, axis=1, keepdims=True)
        across = np.cross(along, outward)
        across /= np.linalg.norm(across, axis=1, keepdims=True) + 1e-9
        up = np.cross(along, across)
        length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
        length /= length[-1]
        for _ in range(strands):
            angle = rng.random() * 2 * math.pi
            offset = math.sqrt(rng.random()) * spread
            wave_a, wave_b = rng.normal(size=2) * 0.00035
            phase = rng.random() * 6.28
            middle = (
                points
                + (across * math.cos(angle) * offset + up * math.sin(angle) * offset * 0.45)
                * (1 - 0.35 * length)[:, None]
                + (across * wave_a + up * wave_b * 0.5) * np.sin(length * 7 + phase)[:, None]
            )
            radius = STRAND_RADIUS * rng.uniform(0.8, 1.25) * np.where(length > 0.95, 0.5, 1)
            normal = across[:, None] * np.cos(corner)[None, :, None] + up[:, None] * np.sin(corner)[None, :, None]
            tube = middle[:, None] + normal * radius[:, None, None]
            uv = np.stack(
                [np.broadcast_to(np.arange(4) / 3, (k, 4)), np.broadcast_to(length[:, None], (k, 4))], -1
            )
            vertices.append(np.concatenate([tube, normal, uv], -1).reshape(-1, 8).astype("<f4"))
            i = np.arange(k - 1)[:, None] * 4 + np.arange(3)[None] + base
            triangles.append(np.stack([i, i + 4, i + 1, i + 1, i + 4, i + 5], -1).reshape(-1, 3))
            base += k * 4
    vertices, triangles = np.concatenate(vertices), np.concatenate(triangles).astype("<u4")
    with open(path, "wb") as out:
        out.write(struct.pack("<2I", len(vertices), triangles.size))
        out.write(vertices.tobytes())
        out.write(triangles.tobytes())
    print(f"{path.name}: {sum(g[1] for g in guides)} strands, {len(triangles)} triangles")
