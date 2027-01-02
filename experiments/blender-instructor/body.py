"""Her body and skeleton, shaped from MakeHuman's open (CC0) data.

Everything here is turned to Blender's axes: metres, Z up, and she faces -Y.
Her left is +X.
"""

import gzip
import json
import pathlib

import bpy
import numpy as np

SHAPE = dict(age=0.74, muscle=0.62, weight=0.44, height=0.52, proportions=0.72)
FACE = {
    "mpfb/targets/cheek/l-cheek-bones-incr.target.gz": 0.35, "mpfb/targets/cheek/r-cheek-bones-incr.target.gz": 0.35,
    "mpfb/targets/chin/chin-width-decr.target.gz": 0.15, "mpfb/targets/neck/neck-scale-horiz-decr.target.gz": 0.15,
    "mpfb/targets/nose/nose-scale-horiz-decr.target.gz": 0.12,
}
SMILE = dict(mouthSmileLeft=0.30, mouthSmileRight=0.30, browInnerUp=0.28, browOuterUpLeft=0.12,
             browOuterUpRight=0.12, cheekSquintLeft=0.08, cheekSquintRight=0.08)
# Face, tongue, and chest joints add detail this film does not animate.
DETAIL = ("jaw", "special", "oris", "levator", "temporalis", "risorius", "oculi", "orbicularis", "tongue", "breast")


def up(p):
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def text(path):
    raw = path.read_bytes()
    return (gzip.decompress(raw) if path.suffix == ".gz" else raw).decode()


def levels(value, low, names):
    at = np.clip((value - low) / (1 - low), 0, 1) * (len(names) - 1)
    first = min(int(at), len(names) - 2)
    return [(names[first], 1 - at + first), (names[first + 1], at - first)]


def shape_files(shape):
    """The MakeHuman files that blend into an adult woman of this shape."""
    top, out = "mpfb/targets/macrodetails", {}
    sizes = ("minmuscle", "averagemuscle", "maxmuscle"), ("minweight", "averageweight", "maxweight")
    for age, a in levels(shape["age"], 1 / 3, ("child", "young", "old")):
        for origin in ("african", "asian", "caucasian"):
            out[f"{top}/{origin}-female-{age}.target.gz"] = a / 3
        for muscle, m in levels(shape["muscle"], 0, sizes[0]):
            for weight, w in levels(shape["weight"], 0, sizes[1]):
                name = f"female-{age}-{muscle}-{weight}"
                out[f"{top}/universal-{name}.target.gz"] = a * m * w
                for h, k in levels(shape["height"], 0, ("minheight", "maxheight")):
                    out[f"{top}/height/{name}-{h}.target.gz"] = a * m * w * k
                for p, k in levels(shape["proportions"], 0, ("idealproportions", "uncommonproportions")):
                    out[f"{top}/proportions/{name}-{p}.target.gz"] = a * m * w * k
    return {path: k for path, k in out.items() if k > 0}


class Body:
    def __init__(self, assets):
        self.assets = pathlib.Path(assets)
        points, self.groups = self.read_base()
        files = {**shape_files(SHAPE), **FACE}
        files.update({f"faceunits01/targets/faceunits/{n}.target": k for n, k in SMILE.items()})
        for path, amount in files.items():
            self.shift(points, path, amount)
        shut = points.copy()
        for side in ("Left", "Right"):
            self.shift(shut, f"faceunits01/targets/faceunits/eyeBlink{side}.target", 1.0)
        self.skin = self.close_chest(self.groups["body"])
        floor = points[self.ids(self.skin), 1].min()
        for p in (points, shut):
            p[:, 1] -= floor
        self.points, self.shut = up(points), up(shut)
        self.read_rig()
        self.eyes = []
        for side in "lr":
            ball = self.points[self.ids(self.groups[f"helper-{side}-eye"])]
            low, high = ball.min(0), ball.max(0)
            self.eyes.append(((low + high) / 2, (high[0] - low[0]) / 2))

    def read_base(self):
        points, groups, faces = [], {}, None
        for line in text(self.assets / "mpfb/3dobjs/base.obj").splitlines():
            w = line.split()
            if len(w) < 2:
                continue
            if w[0] == "v":
                points.append([float(x) * 0.1 for x in w[1:4]])  # It measures in decimetres.
            elif w[0] == "g":
                faces = groups.setdefault(w[1], [])
            elif w[0] == "f":
                faces.append([int(c.split("/")[0]) - 1 for c in w[1:]])
        return np.array(points), groups

    def shift(self, points, path, amount):
        rows = [line.split() for line in text(self.assets / path).splitlines() if line and line[0] != "#"]
        table = np.array([r for r in rows if len(r) == 4], float).reshape(-1, 4)  # Some files change nothing.
        points[table[:, 0].astype(int)] += table[:, 1:] * 0.1 * amount

    @staticmethod
    def ids(faces):
        return np.unique(np.concatenate([np.array(f) for f in faces]))

    @staticmethod
    def close_chest(faces):
        """Remove chest detail that clothes always cover, and close the surface.

        The closing table comes from Anny (https://github.com/naver/anny),
        copyright NAVER, Apache-2.0.
        """
        gone = set(range(1778, 1794)) | set(range(8450, 8466))
        return [f for f in faces if not gone & set(f)] + [
            [8437, 8438, 8439, 8440], [8436, 8437, 8440, 8441], [8435, 8436, 8441, 8442], [8434, 8435, 8442, 8443],
            [8449, 8434, 8443, 8444], [8448, 8449, 8444, 8445], [8447, 8448, 8445, 8446],
            [1762, 1771, 1770, 1763], [1763, 1770, 1769, 1764], [1764, 1769, 1768, 1765], [1765, 1768, 1767, 1766],
            [1762, 1777, 1772, 1771], [1777, 1776, 1773, 1772], [1776, 1775, 1774, 1773],
        ]

    def read_rig(self):
        rig = json.loads(text(self.assets / "mpfb/rigs/standard/rig.default.json"))
        rig = rig.get("bones", rig)

        def place(spot):
            if spot["strategy"] == "CUBE":
                ids = self.ids(self.groups[spot["cube_name"]])
            else:
                ids = spot.get("vertex_indices") or [spot["vertex_index"]]
            return self.points[ids].mean(0)

        self.parent, self.head, self.tail, owner = {}, {}, {}, {}

        def walk(parent, above):
            for name, bone in rig.items():
                if (bone.get("parent") or "") != parent:
                    continue
                here = above
                if not name.startswith(DETAIL):
                    self.parent[name], here = above, name
                    self.head[name], self.tail[name] = place(bone["head"]), place(bone["tail"])
                owner[name] = here  # A detail joint gives its skin to the joint above.
                walk(name, here)

        walk("", None)
        # MakeHuman puts the root on the skin of her back. Move it between the hips.
        self.head["root"] = (self.head["upperleg01.L"] + self.head["upperleg01.R"]) / 2
        self.bones = list(self.head)
        index = {b: i for i, b in enumerate(self.bones)}
        self.weights = np.zeros((len(self.points), len(self.bones)))
        table = json.loads(text(self.assets / "mpfb/rigs/standard/weights.default.json"))["weights"]
        for name, pairs in table.items():
            if owner.get(name) and pairs:
                ids, shares = np.array(pairs).T
                np.add.at(self.weights[:, index[owner[name]]], ids.astype(int), shares)
        self.weights /= np.maximum(self.weights.sum(1, keepdims=True), 1e-9)

    def weight(self, ids, *starts):
        """How much of each point follows the bones whose names begin with `starts`."""
        return self.weights[ids][:, [b.startswith(starts) for b in self.bones]].sum(1)


def make_object(name, points, faces, groups=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.asarray(points, float), [], [list(map(int, f)) for f in faces], shade_flat=False)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    for group, values in (groups or {}).items():
        add_group(ob, group, values)
    return ob


def add_group(ob, name, values):
    group = ob.vertex_groups.new(name=name)
    values = np.round(np.asarray(values, float), 4)
    for v in np.unique(values[values > 0]):
        group.add(np.flatnonzero(values == v).tolist(), float(v), "REPLACE")


def part(faces, *tables):
    """Keep only the points that `faces` use, and renumber them."""
    ids = Body.ids(faces)
    new = np.full(ids.max() + 1, -1)
    new[ids] = np.arange(len(ids))
    return [[new[i] for i in f] for f in faces], [t[ids] for t in tables]


def smooth(points, faces, *tables, levels=1):
    """Catmull-Clark smoothing. `tables` are values carried along with the points."""
    ob = make_object("Smooth", points, faces)
    for i, t in enumerate(tables):
        for c in range(t.shape[1]):
            ob.data.attributes.new(f"t{i}_{c}", "FLOAT", "POINT").data.foreach_set("value", t[:, c].astype("f4"))
    mod = ob.modifiers.new("Smooth", "SUBSURF")
    mod.levels = levels
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    at = coords(done)
    out = []
    for i, t in enumerate(tables):
        cols = []
        for c in range(t.shape[1]):
            v = np.empty(len(at), "f4")
            done.attributes[f"t{i}_{c}"].data.foreach_get("value", v)
            cols.append(v)
        out.append(np.stack(cols, 1).astype(float))
    new_faces = [list(p.vertices) for p in done.polygons]
    bpy.data.objects.remove(ob)
    return at, new_faces, out


def coords(mesh):
    out = np.empty(len(mesh.vertices) * 3, "f4")
    mesh.vertices.foreach_get("co", out)
    return out.reshape(-1, 3).astype(float)


def normals(points, faces):
    mesh = bpy.data.meshes.new("Normals")
    mesh.from_pydata(np.asarray(points, float), [], [list(map(int, f)) for f in faces])
    out = np.empty(len(points) * 3, "f4")
    mesh.vertex_normals.foreach_get("vector", out)
    bpy.data.meshes.remove(mesh)
    return out.reshape(-1, 3).astype(float)
