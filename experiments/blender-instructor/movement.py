"""Movement: a wide stance into Warrior II and back, over 8 seconds.

DRAFT: a qualified yoga teacher has not reviewed this movement.
"""

import math

import bpy
import numpy as np
from bpy_extras import anim_utils
from mathutils import Matrix, Quaternion, Vector

FPS, FRAMES = 30, 240
FRONT_KNEE = 101.0  # Degrees.
SETTLE = 40  # Frames that ease from the rest pose, so cloth can settle first.
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def ease(t):
    x = min(max(t, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def depth(t):
    """How far into the pose she is: 0 standing, 1 Warrior II."""
    t %= 8.0
    return ease((t - 1.0) / 2.6) if t < 5.2 else 1 - ease((t - 5.2) / 2.2)


def breath(t):
    """How full her lungs are. She breathes in as her arms rise."""
    u = ((t + 3.0) / 4.0) % 1.0
    return 0.5 - 0.5 * math.cos(math.pi * u / 0.42) if u < 0.42 else 0.5 + 0.5 * math.cos(math.pi * (u - 0.42) / 0.58)


def blink(t):
    most = 0.0
    for start in (0.50, 2.20, 6.05):
        x = t % 8.0 - start
        if 0 <= x <= 0.34:
            most = max(most, ease(x / 0.10) if x < 0.12 else 1 - ease((x - 0.12) / 0.22))
    return most


def drift(t, seed):
    """A tiny, never-still wander between -1 and 1 that repeats every 8 s."""
    w = 2 * math.pi * t / 8.0
    return (math.sin(w + seed) + 0.6 * math.sin(2 * w + 2.3 * seed) + 0.4 * math.sin(5 * w + 4.1 * seed)) / 2


def spin(axis, degrees):
    return Quaternion(axis, math.radians(degrees))


def part_of(q, share):
    return Quaternion().slerp(q, share)


def frame(along, side):
    """A rotation whose X is `along` and whose Y leans towards `side`."""
    a = along.normalized()
    b = (side - a * side.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def turn(from_along, from_side, to_along, to_side):
    return (frame(to_along, to_side) @ frame(from_along, from_side).transposed()).to_quaternion()


class Mover:
    """Works out how every bone is turned from rest, in world space."""

    def __init__(self, body):
        self.body = body
        self.at = {b: Vector(p) for b, p in body.head.items()}
        at = self.at
        self.thigh = (at["lowerleg01.L"] - at["upperleg01.L"]).length
        self.shin = (at["foot.L"] - at["lowerleg01.L"]).length
        floor = at["foot.L"].z
        # Choose the stance so the front knee bends to its target over the ankle
        # while the back leg stays almost straight.
        bend = math.radians(FRONT_KNEE - 90)
        across = self.thigh * math.cos(bend)
        high = self.shin + self.thigh * math.sin(bend)
        reach = math.sqrt((0.988 * (self.thigh + self.shin)) ** 2 - high ** 2)
        self.offset = {s: at[f"upperleg01.{s}"] - at["root"] for s in "LR"}
        wide = self.offset["L"].x
        self.stance = (across + 2 * wide + reach) / 2
        self.low = Vector((self.stance - across - wide, at["root"].y, floor + high - self.offset["L"].z))
        leg = 0.992 * (self.thigh + self.shin)
        self.tall = Vector((0, at["root"].y, floor + math.sqrt(leg ** 2 - (self.stance - wide) ** 2) - self.offset["L"].z))

    def pose(self, t):
        k, air = depth(t), breath(t)
        over, down = self.tall.lerp(self.low, depth(t + 0.06)), self.tall.lerp(self.low, depth(t - 0.06))
        # Her weight is never quite still. The legs are solved afterwards, so her feet are.
        root = Vector((over.x + 0.0035 * drift(t, 1.0), over.y + 0.003 * drift(t, 2.0), down.z + 0.002 * air))
        q = {b: None for b in self.body.bones}  # None follows the parent.
        q["root"] = Quaternion()
        for s in "LR":
            self.leg(q, s, root)
        trail = spin(Y, -15 * (k - depth(t - 0.18)))
        torso = spin(Z, 5 * depth(t - 0.10) + 0.5 * drift(t, 3.0)) @ trail @ spin(X, 0.9 * air + 0.3 * drift(t, 4.0))
        for bone, share in (("spine05", 0.15), ("spine04", 0.35), ("spine03", 0.55), ("spine02", 0.80), ("spine01", 1.0)):
            q[bone] = part_of(torso, share)
        for s in "LR":
            self.arm(q, s, t, torso)
        # Her eyes lead, her head follows, and her neck shares the turn.
        look = 74 * depth(t - 0.04) + 0.7 * drift(t, 5.0)
        q["neck01"] = spin(Z, look * 0.20) @ part_of(torso, 0.60)
        q["neck02"] = spin(Z, look * 0.45) @ part_of(torso, 0.30)
        q["neck03"] = spin(Z, look * 0.70)
        q["head"] = spin(Z, look) @ spin(X, 0.5 * air + 0.5 * drift(t, 6.0))
        for s in "LR":
            q[f"eye.{s}"] = spin(Z, 74 * depth(t + 0.06) + 0.7 * drift(t, 5.0))

        at = {}
        for b in self.body.bones:
            up = self.body.parent[b]
            if q[b] is None:
                q[b] = q[up].copy()
            if b in ("pelvis.L", "pelvis.R"):  # Pivot at the hip, or the feet slide.
                hip = self.at[f"upperleg01.{b[-1]}"]
                at[b] = root + self.offset[b[-1]] - q[b] @ (hip - self.at[b])
            else:
                at[b] = at[up] + q[up] @ (self.at[b] - self.at[up]) if up else root
        return q, at

    def leg(self, q, s, root):
        side = 1 if s == "L" else -1
        hip0, knee0, ankle0 = (self.at[f"{b}.{s}"] for b in ("upperleg01", "lowerleg01", "foot"))
        hip = root + self.offset[s]
        ankle = Vector((self.stance * side, ankle0.y, ankle0.z))
        line = ankle - hip
        far, way = line.length, line.normalized()
        along = (self.thigh ** 2 - self.shin ** 2 + far ** 2) / (2 * far)
        # The front knee tracks the toes. The back knee points forward.
        aim = Vector((1, -0.10, 0)) if s == "L" else Vector((-0.12, -1, 0))
        pole = (aim - way * aim.dot(way)).normalized()
        knee = hip + way * along + pole * math.sqrt(max(0, self.thigh ** 2 - along ** 2))
        upper = turn(knee0 - hip0, -Y, knee - hip, pole)
        lower = turn(ankle0 - knee0, -Y, ankle - knee, pole)
        q[f"pelvis.{s}"] = part_of(upper, 0.12)
        for n in ("upperleg01", "upperleg02"):
            q[f"{n}.{s}"] = upper
        for n in ("lowerleg01", "lowerleg02"):
            q[f"{n}.{s}"] = lower
        toe = self.at[f"toe3-1.{s}"] - ankle0
        want = Vector((1, -0.10, 0)) if s == "L" else Vector((0.10, -1, 0))
        q[f"foot.{s}"] = turn(Vector((toe.x, toe.y, 0)), Z, want, Z)

    def arm(self, q, s, t, torso):
        side = 1 if s == "L" else -1
        k, air = depth(t), breath(t)
        shoulder, elbow, wrist = (self.at[f"{b}.{s}"] for b in ("upperarm01", "lowerarm01", "wrist"))
        index, middle, little = (self.at[f"finger{n}-1.{s}"] for n in (2, 3, 5))
        palm = (index - wrist).cross(little - wrist).normalized()
        if palm.dot(Vector((-side, 0, -1))) < 0:
            palm.negate()

        def reach(angle):
            a = math.radians(angle)
            return Vector((side * math.cos(a), -0.06 * (1 - k), math.sin(a))), Vector((side * math.sin(a), 0, -math.cos(a)))

        lift = -70 + 70 * depth(t - 0.05) + 1.2 * air + 0.35 * drift(t, 7.0 + side)
        late = -70 + 75 * depth(t - 0.15) + 1.2 * breath(t - 0.15) + 0.5 * drift(t, 9.0 + side)
        way, down = reach(lift)
        upper = (elbow - shoulder).rotation_difference(way)
        straight = (wrist - elbow).rotation_difference(way)
        palm_down = turn(wrist - elbow, palm, way, down)
        hand = turn(middle - wrist, palm, *reach(late))
        rise = spin(Y, -side * 2.2 * air)
        q[f"clavicle.{s}"] = rise @ part_of(upper, 0.13)
        q[f"shoulder01.{s}"] = rise @ part_of(upper, 0.5)
        for n in ("upperarm01", "upperarm02"):
            q[f"{n}.{s}"] = upper
        q[f"lowerarm01.{s}"] = straight.slerp(palm_down, 0.35)
        q[f"lowerarm02.{s}"] = straight.slerp(palm_down, 0.80)
        q[f"wrist.{s}"] = hand
        # Her fingers draw together and lengthen as her arms rise, one after another.
        axis = (middle - wrist).normalized()
        for finger in range(1, 6):
            reached = depth(t - 0.12 - 0.03 * finger)
            bones = [f"finger{finger}-{n}.{s}" for n in (1, 2, 3)]
            along = (self.at[bones[2]] - self.at[bones[0]]).normalized()
            flat = (along - palm * along.dot(palm)).normalized()
            spread = math.degrees(math.atan2(flat.cross(axis).dot(palm), flat.dot(axis)))
            keep = 0.55 if finger == 1 else 0.22
            close = spin(palm, spread * (1 - keep) * (0.6 if finger == 1 else 1.0))
            if finger == 1:  # Lift her thumb towards the plane of her hand.
                close = along.rotation_difference((along - palm * along.dot(palm) * 0.6).normalized()) @ close
            bends = (3, 5, 7) if finger == 1 else (9, 14, 9)
            curl = (1 - 0.86 * reached + 0.08 * air) * (0.80 + 0.12 * finger)
            total = 0.0
            for bone, bend in zip(bones, bends):
                total += bend * curl
                q[bone] = hand @ close @ spin(along.cross(palm).normalized(), total)


def make_rig(body):
    data = bpy.data.armatures.new("Skeleton")
    rig = bpy.data.objects.new("Skeleton", data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for b in body.bones:
        bone = data.edit_bones.new(b)
        bone.head = body.head[b]
        tail = Vector(body.tail[b])
        bone.tail = tail if (tail - bone.head).length > 0.004 else bone.head + Vector((0, 0, 0.02))
        if body.parent[b]:
            bone.parent = data.edit_bones[body.parent[b]]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def animate(rig, body):
    """Key every bone for two passes of the loop. Returns what to check."""
    mover = Mover(body)
    rest = {b: rig.data.bones[b].matrix_local for b in body.bones}
    poses, knees, slides = [], [], []
    for f in range(FRAMES):
        q, at = mover.pose(f / FPS)
        ankles = at["foot.L"], at["foot.R"]
        slides.append(max((a - Vector((mover.stance * s, mover.at["foot.L"].y, mover.at["foot.L"].z))).length for a, s in zip(ankles, (1, -1))))
        if 3.7 <= f / FPS <= 5.1:
            a, b = at["upperleg01.L"] - at["lowerleg01.L"], ankles[0] - at["lowerleg01.L"]
            knees.append(math.degrees(a.angle(b)))
        moved = {b: Matrix.Translation(at[b]) @ q[b].to_matrix().to_4x4() @ Matrix.Translation(-mover.at[b]) for b in body.bones}
        row = []
        for b in body.bones:
            up = body.parent[b]
            above = moved[up].inverted() if up else Matrix()
            spot, way, _ = (rest[b].inverted() @ above @ moved[b] @ rest[b]).decompose()
            row.append([*spot, *way])
        poses.append(row)
    poses = np.array(poses)
    for b in range(poses.shape[1]):  # Keep each quaternion on the same side as the last.
        for f in range(FRAMES):
            before = poses[f - 1, b, 3:] if f else np.array([1, 0, 0, 0])
            if poses[f, b, 3:] @ before < 0:
                poses[f, b, 3:] *= -1

    still = np.tile([0, 0, 0, 1, 0, 0, 0], (poses.shape[1], 1))
    frames = np.arange(-SETTLE, 2 * FRAMES + 2)
    keys = np.stack([poses[f % FRAMES] if f >= -10 else still + (poses[0] - still) * ease((f + SETTLE) / (SETTLE - 10)) for f in frames])
    action = bpy.data.actions.new("Warrior II")
    slot = action.slots.new("OBJECT", rig.name)
    rig.animation_data_create().action = action
    rig.animation_data.action_slot = slot
    bag = anim_utils.action_ensure_channelbag_for_slot(action, slot)
    for i, b in enumerate(body.bones):
        rig.pose.bones[b].rotation_mode = "QUATERNION"
        for path, first, count in (("location", 0, 3), ("rotation_quaternion", 3, 4)):
            values = keys[:, i, first:first + count]
            if np.ptp(values, 0).max() < 1e-7 and abs(values[0] - still[0][first:first + count]).max() < 1e-7:
                continue
            for c in range(count):
                write_keys(bag.fcurves.new(f'pose.bones["{b}"].{path}', index=c), frames, values[:, c])
    return dict(knee=(min(knees), max(knees)), slide=max(slides), stance=mover.stance)


def write_keys(curve, frames, values):
    curve.keyframe_points.add(len(frames))
    curve.keyframe_points.foreach_set("co", np.stack([frames, values], 1).astype("f4").ravel())
    curve.keyframe_points.foreach_set("interpolation", np.ones(len(frames), "i4"))  # Linear
    curve.update()


def key_shapes(ob, **shapes):
    """Animate shape keys. Each value is a function of seconds."""
    for name, value in shapes.items():
        block = ob.data.shape_keys.key_blocks[name]
        for f in range(-SETTLE, 2 * FRAMES + 2):
            block.value = value(f / FPS)
            block.keyframe_insert("value", frame=f)


def key_bend(material):
    """Deepen the creases in her leggings as her front knee bends."""
    value = material.node_tree.nodes["Bend"].outputs[0]
    for f in range(FRAMES + 1):
        value.default_value = depth(f / FPS)
        value.keyframe_insert("default_value", frame=f)
