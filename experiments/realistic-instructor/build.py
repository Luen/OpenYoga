"""Build the original OpenYoga test instructor from CC0 MakeHuman data.

Usage: python build.py ASSETS OUTPUT

ASSETS is the folder made by fetch_assets.sh. Units are metres, with Y up and
the instructor facing +Z.
"""

import sys
from pathlib import Path

import anny
import numpy as np
import torch
from PIL import Image

from geometry import compact, read_obj, smooth, write_skinned
from hair import Scalp, write_hair
from warrior2 import write_motion

# An adult woman. In Anny, an age of 0.67 is a young adult and 1.0 is elderly.
BODY = dict(gender=1.0, age=0.74, muscle=0.62, weight=0.44, height=0.52, proportions=0.72)
FACE = {
    "l-cheek-bones-incr": 0.35,
    "r-cheek-bones-incr": 0.35,
    "chin-width-incr": -0.15,
    "neck-scale-horiz-incr": -0.15,
    "nose-scale-horiz-incr": -0.12,
}
EXPRESSION = {
    "mouthSmileLeft": 0.30,
    "mouthSmileRight": 0.30,
    "browInnerUp": 0.28,
    "browOuterUpLeft": 0.12,
    "browOuterUpRight": 0.12,
    "cheekSquintLeft": 0.08,
    "cheekSquintRight": 0.08,
}


def y_up(a):
    return np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)


class Body:
    def __init__(self):
        model = anny.Anny(topology="anny-quads-full", local_changes="all", facial_actions="all").to(dtype=torch.float32)
        rest = model(
            pose_parameters=torch.eye(4)[None, None].repeat(1, model.bone_count, 1, 1),
            phenotype_kwargs=BODY,
            local_changes_kwargs=FACE,
            facial_actions=EXPRESSION,
        )
        self.points = y_up(rest["rest_vertices"][0].double().numpy())
        self.heads = y_up(rest["rest_bone_heads"][0].double().numpy())
        self.bone = {name: i for i, name in enumerate(model.bone_labels)}
        self.parents = list(model.bone_parents)
        self.faces = model.faces.numpy()
        self.uvs = model.texture_coordinates.double().numpy()
        self.face_uvs = model.face_texture_coordinate_indices.numpy()
        self.weights = np.zeros((len(self.points), model.bone_count))
        rows = np.arange(len(self.points))[:, None]
        np.add.at(self.weights, (rows, model.vertex_bone_indices.numpy()), model.vertex_bone_weights.numpy())
        self.weights /= self.weights.sum(1, keepdims=True)
        self.surface = np.unique(self.faces)
        floor = self.points[self.surface, 1].min()
        self.points[:, 1] -= floor
        self.heads[:, 1] -= floor

    def fit(self, mhclo):
        """Fit a MakeHuman item. Return its points, weights, and hidden skin."""
        scale, rows, hidden, mode = {}, [], [], None
        for line in open(mhclo, errors="replace").read().splitlines():
            p = line.split()
            if not p:
                continue
            if p[0] in ("x_scale", "y_scale", "z_scale"):
                axis = "xyz".index(p[0][0])
                scale[axis] = abs(self.points[int(p[1]), axis] - self.points[int(p[2]), axis]) / float(p[3])
            elif p[0] == "verts":
                mode = "points"
            elif p[0] == "delete_verts":
                mode = "hidden"
            elif mode == "points" and p[0].lstrip("-").isdigit():
                rows.append(p)
            elif mode == "points":
                mode = None
            elif mode == "hidden":
                i = 0
                while i < len(p):
                    if i + 2 < len(p) and p[i + 1] == "-":
                        hidden += range(int(p[i]), int(p[i + 2]) + 1)
                        i += 3
                    else:
                        hidden.append(int(p[i]))
                        i += 1
        points, weights = [], []
        for row in rows:
            if len(row) == 1:
                points.append(self.points[int(row[0])])
                weights.append(self.weights[int(row[0])])
                continue
            corners = [int(x) for x in row[:3]]
            share = np.array([float(x) for x in row[3:6]])
            offset = np.array([float(x) for x in row[6:9]]) if len(row) > 8 else np.zeros(3)
            points.append(share @ self.points[corners] + offset * [scale.get(k, 0.1) for k in range(3)])
            positive = np.clip(share, 0, None)
            weights.append((positive / positive.sum()) @ self.weights[corners])
        return np.array(points), np.array(weights), hidden


def write_eyes(out, body, mhclo, obj, texture):
    """Keep the eyeball and drop its clear outer layer, which hides the iris."""
    points, weights, _ = body.fit(mhclo)
    uvs, faces, face_uvs = read_obj(obj)
    alpha = np.array(Image.open(texture).convert("RGBA"))[..., 3]
    size = alpha.shape[0] - 1
    solid = [
        i
        for i, face in enumerate(face_uvs)
        if np.mean([alpha[int((1 - uvs[k, 1]) * size), int(uvs[k, 0] * size)] for k in face]) > 128
    ]
    points, weights, faces = compact(points, weights, [faces[i] for i in solid])
    write_skinned(out, points, weights, faces, uvs, [face_uvs[i] for i in solid])


def write_texture(out, source, name):
    """Split a texture into a colour image and a separate opacity image."""
    image = Image.open(source).convert("RGBA")
    colour = np.array(image.convert("RGB")).astype(float)
    alpha = image.getchannel("A")
    if name == "eye":  # turn the red iris brown
        amount = np.clip((colour.max(-1) - colour.min(-1) - 30) / 40, 0, 1)[..., None]
        light = colour.max(-1, keepdims=True)
        colour = colour * (1 - amount) + amount * light * np.array([1.0, 0.62, 0.36])
    if name == "brow":  # soften
        alpha = alpha.point(lambda x: int(x * 0.8))
    Image.fromarray(colour.clip(0, 255).astype("uint8")).save(out / f"{name}.png")
    Image.merge("RGB", (alpha, alpha, alpha)).save(out / f"{name}_a.png")


def main(assets, out):
    out.mkdir(parents=True, exist_ok=True)
    system, top = assets / "makehuman_system_assets", assets / "shirts01/clothes/toigo_camisole_top"
    skin = assets / "skins01/skins/onlytheghosts_middle_aged_eurasian_female/middleage_eurasian_female_diffuse.png"
    brows, lashes = system / "eyebrows/eyebrow001/eyebrow001", system / "eyelashes/eyelashes01/eyelashes01"
    eyes, iris = system / "eyes/high-poly/high-poly", system / "eyes/materials/brown_eye.png"

    body = Body()
    points, weights = body.points, body.weights
    waist = body.heads[body.bone["upperleg01.L"], 1] + 0.155
    hem = body.heads[body.bone["foot.L"], 1] + 0.055

    # Leggings come from the tights shape in the MakeHuman base mesh.
    base_mesh = Path(anny.__file__).parent / "data/mpfb2/3dobjs/base.obj"
    uvs, faces, face_uvs = read_obj(base_mesh, ["helper-tights"])
    legs = [
        i
        for i, face in enumerate(faces)
        if hem < points[face, 1].mean() < waist and abs(points[face, 0].mean()) < 0.32
    ]
    leg_mesh = compact(points, weights, [faces[i] for i in legs])
    write_skinned(out / "leggings.bin", *smooth(*leg_mesh, uvs, [face_uvs[i] for i in legs]))

    top_points, top_weights, under_top = body.fit(top / "toigo_camisole_top.mhclo")
    uvs, faces, face_uvs = read_obj(top / "camisole_top.obj")
    write_skinned(out / "top.bin", *smooth(top_points, top_weights, faces, uvs, face_uvs))

    # Remove skin under the clothes, and the body's own plain eyeballs.
    hidden = np.zeros(len(points), bool)
    hidden[under_top] = True
    hidden |= (points[:, 1] < waist - 0.02) & (points[:, 1] > hem + 0.02) & (abs(points[:, 0]) < 0.32)
    eyeball = weights[:, [body.bone["eye.L"], body.bone["eye.R"]]].sum(1) > 0.5
    shown = [i for i, face in enumerate(body.faces) if not hidden[face].all() and not eyeball[face].all()]
    head = body.bone["head"]
    scalp = Scalp(points, weights[:, head], body.surface)
    skin_points, skin_weights, faces, uvs, face_uvs = smooth(
        points, weights, [list(body.faces[i]) for i in shown], body.uvs, [list(body.face_uvs[i]) for i in shown]
    )
    paint = scalp.paint(skin_points, skin_weights[:, head])
    write_skinned(out / "body.bin", skin_points, skin_weights, faces, uvs, face_uvs, paint)
    write_hair(out / "hairmesh.bin", scalp, skin_points, skin_weights[:, head], faces)

    write_eyes(out / "eyes.bin", body, eyes.with_suffix(".mhclo"), eyes.with_suffix(".obj"), iris)
    for name, item in (("brows", brows), ("lashes", lashes)):
        item_points, item_weights, _ = body.fit(item.with_suffix(".mhclo"))
        uvs, faces, face_uvs = read_obj(item.with_suffix(".obj"))
        write_skinned(out / f"{name}.bin", item_points, item_weights, faces, uvs, face_uvs)

    write_motion(out / "motion.bin", body.heads, body.bone, body.parents)
    Image.open(skin).convert("RGB").save(out / "skin.png")
    for name, source in (
        ("eye", iris),
        ("brow", brows.with_suffix(".png")),
        ("lash", lashes.with_suffix(".png")),
        ("top", top / "CamisoleTop.png"),
    ):
        write_texture(out, source, name)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
