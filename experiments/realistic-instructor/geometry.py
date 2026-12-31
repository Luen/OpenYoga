"""Mesh helpers: read OBJ faces, smooth, and write the film's binary format."""

import struct

import numpy as np
from scipy.sparse import coo_matrix, diags, vstack


def read_obj(path, groups=None):
    """Return texture coordinates, faces, and per-corner texture indices.

    `groups` limits the faces to the named OBJ groups.
    """
    uvs, faces, face_uvs, group = [], [], [], None
    for line in open(path, errors="replace"):
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "vt":
            uvs.append([float(x) for x in parts[1:3]])
        elif parts[0] == "g":
            group = " ".join(parts[1:])
        elif parts[0] == "f" and (groups is None or group in groups):
            corners = [x.split("/") for x in parts[1:]]
            faces.append([int(c[0]) - 1 for c in corners])
            face_uvs.append([int(c[1]) - 1 if len(c) > 1 and c[1] else 0 for c in corners])
    return np.array(uvs or [[0, 0]], float), faces, face_uvs


def compact(points, weights, faces):
    """Drop points that no face uses, and renumber the faces."""
    used = np.unique(sum(faces, []))
    new = {old: i for i, old in enumerate(used)}
    return points[used], weights[used], [[new[v] for v in face] for face in faces]


def _sparse(entries, shape):
    rows, cols, values = zip(*entries) if entries else ((), (), ())
    return coo_matrix((values, (rows, cols)), shape=shape).tocsr()


def smooth(points, weights, faces, uvs, face_uvs):
    """One Catmull-Clark step on points and bone weights. UVs stay linear."""
    n = len(points)
    edge_faces = {}
    for i, face in enumerate(faces):
        for a, b in zip(face, face[1:] + face[:1]):
            edge_faces.setdefault((min(a, b), max(a, b)), []).append(i)
    edge_id = {edge: i for i, edge in enumerate(edge_faces)}
    n_faces, n_edges = len(faces), len(edge_faces)

    face_points = _sparse([(i, v, 1 / len(q)) for i, q in enumerate(faces) for v in q], (n_faces, n))
    midpoints = _sparse([(i, v, 0.5) for edge, i in edge_id.items() for v in edge], (n_edges, n))

    keep = np.ones(n_edges)
    edge_from_faces = []
    border = set()
    for edge, i in edge_id.items():
        if len(edge_faces[edge]) == 2:
            keep[i] = 0.5
            edge_from_faces += [(i, q, 0.25) for q in edge_faces[edge]]
        else:
            border |= set(edge)
    edge_points = diags(keep) @ midpoints + _sparse(edge_from_faces, (n_edges, n_faces)) @ face_points

    near_edges = [[] for _ in range(n)]
    near_faces = [[] for _ in range(n)]
    border_next = [[] for _ in range(n)]
    for edge, i in edge_id.items():
        for v in edge:
            near_edges[v].append(i)
        if len(edge_faces[edge]) != 2:
            border_next[edge[0]].append(edge[1])
            border_next[edge[1]].append(edge[0])
    for i, face in enumerate(faces):
        for v in face:
            near_faces[v].append(i)

    from_points, from_faces, from_edges = [], [], []
    for v in range(n):
        k = len(near_faces[v])
        if k == 0 or v in border:
            if k and len(border_next[v]) == 2:
                from_points += [(v, v, 0.75)] + [(v, w, 0.125) for w in border_next[v]]
            else:
                from_points.append((v, v, 1.0))
            continue
        from_points.append((v, v, (k - 3) / k))
        from_faces += [(v, q, 1 / k / k) for q in near_faces[v]]
        from_edges += [(v, e, 2 / k / len(near_edges[v])) for e in near_edges[v]]
    vertex_points = (
        _sparse(from_points, (n, n))
        + _sparse(from_faces, (n, n_faces)) @ face_points
        + _sparse(from_edges, (n, n_edges)) @ midpoints
    )
    step = vstack([vertex_points, edge_points, face_points]).tocsr()

    new_uvs, uv_id = list(map(tuple, uvs)), {}

    def add_uv(uv):
        key = (round(uv[0], 7), round(uv[1], 7))
        if key not in uv_id:
            uv_id[key] = len(new_uvs)
            new_uvs.append(key)
        return uv_id[key]

    new_faces, new_face_uvs = [], []
    for i, (face, corner) in enumerate(zip(faces, face_uvs)):
        size = len(face)
        centre = add_uv(np.mean([uvs[x] for x in corner], 0))
        middle = [add_uv((np.array(uvs[corner[j]]) + uvs[corner[(j + 1) % size]]) / 2) for j in range(size)]
        for j in range(size):
            here, after, before = face[j], face[(j + 1) % size], face[j - 1]
            edge_out = edge_id[(min(here, after), max(here, after))]
            edge_in = edge_id[(min(here, before), max(here, before))]
            new_faces.append([here, n + edge_out, n + n_edges + i, n + edge_in])
            new_face_uvs.append([corner[j], middle[j], centre, middle[j - 1]])
    return step @ points, step @ weights, new_faces, np.array(new_uvs), new_face_uvs


def write_skinned(path, points, weights, faces, uvs, face_uvs, paint=None):
    """Write a triangle mesh with normals, UVs, colour, and eight bones per point.

    Layout, little endian: point count, index count, 11 floats per point
    (position, normal, uv, colour), indices, 8 bone ids per point, 8 weights.
    """
    tris, tri_uvs = [], []
    for face, corner in zip(faces, face_uvs):
        for j in range(1, len(face) - 1):
            tris.append([face[0], face[j], face[j + 1]])
            tri_uvs.append([corner[0], corner[j], corner[j + 1]])
    tris, tri_uvs = np.array(tris), np.array(tri_uvs)

    face_normals = np.cross(points[tris[:, 1]] - points[tris[:, 0]], points[tris[:, 2]] - points[tris[:, 0]])
    normals = np.zeros_like(points)
    for k in range(3):
        np.add.at(normals, tris[:, k], face_normals)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True) + 1e-12
    normals[np.linalg.norm(normals, axis=1) < 0.5] = [0, 1, 0]

    # A point on a texture seam needs one copy for each of its UVs.
    pairs, inverse = np.unique(np.stack([tris.ravel(), tri_uvs.ravel()], 1), axis=0, return_inverse=True)
    vi, ti = pairs[:, 0], pairs[:, 1]
    indices = inverse.reshape(-1, 3)
    bones = np.argsort(-weights[vi], 1)[:, :8]
    bone_weights = np.take_along_axis(weights[vi], bones, 1)
    bone_weights /= bone_weights.sum(1, keepdims=True)
    colour = np.ones((len(vi), 3)) if paint is None else paint[vi]
    with open(path, "wb") as out:
        out.write(struct.pack("<2I", len(vi), indices.size))
        out.write(np.concatenate([points[vi], normals[vi], uvs[ti][:, :2], colour], 1).astype("<f4").tobytes())
        out.write(indices.astype("<u4").tobytes())
        out.write(bones.astype("<u4").tobytes())
        out.write(bone_weights.astype("<f4").tobytes())
    print(f"{path.name}: {len(vi)} points, {len(indices)} triangles")
