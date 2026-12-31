"""Movement: a wide stance into Warrior II and back, set directly on the skeleton.

DRAFT: a qualified yoga teacher has not reviewed this movement.
"""

import math
import struct

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

FPS, FRAMES = 30, 240
FRONT_KNEE = 101  # degrees
HEAD_TURN = 74  # degrees


def unit(v):
    return v / np.linalg.norm(v)


def frame(direction, normal):
    direction = unit(direction)
    normal = unit(normal - direction * (normal @ direction))
    return np.stack([direction, normal, np.cross(direction, normal)], 1)


def between(a, b):
    """Shortest rotation from direction a to direction b."""
    a, b = unit(a), unit(b)
    axis = np.cross(a, b)
    size = np.linalg.norm(axis)
    if size < 1e-9:
        return np.eye(3)
    return Rotation.from_rotvec(axis / size * math.atan2(size, a @ b)).as_matrix()


def mix(a, b, t):
    return Slerp([0, 1], Rotation.from_matrix([a, b]))(t).as_matrix()


def turn(axis, degrees):
    return Rotation.from_euler(axis, degrees, degrees=True).as_matrix()


def ease(t):
    t = min(1, max(0, t))
    return t**3 * (t * (6 * t - 15) + 10)


def depth(t):
    """How far into the pose we are at t seconds: 0 standing, 1 Warrior II."""
    if t < 1:
        return 0
    if t < 3.6:
        return ease((t - 1) / 2.6)
    if t < 5.2:
        return 1
    return 1 - ease((t - 5.2) / 2.2)


def write_motion(path, heads, bone, parents):
    """Write bone rest points, then a rotation and origin per bone and frame."""
    count = len(parents)
    at = lambda name: heads[bone[name]]
    sides = (("L", 1), ("R", -1))  # her left is +x, and is the front leg
    hip = {s: at("upperleg01." + s) for s in "LR"}
    knee = {s: at("lowerleg01." + s) for s in "LR"}
    ankle = {s: at("foot." + s) for s in "LR"}
    thigh = np.linalg.norm(knee["L"] - hip["L"])
    shin = np.linalg.norm(ankle["L"] - knee["L"])
    leg = thigh + shin
    floor = ankle["L"][1]
    offset = {s: hip[s] - at("root") for s in "LR"}

    # Choose the stance width so the front knee reaches its target angle over
    # the ankle while the back leg stays almost straight.
    bend = math.radians(FRONT_KNEE - 90)
    hip_height = shin + thigh * math.sin(bend)
    reach = math.sqrt((0.988 * leg) ** 2 - hip_height**2)
    hips_wide = offset["L"][0] - offset["R"][0]
    stance = (thigh * math.cos(bend) + hips_wide + reach) / 2
    end = np.array([stance - thigh * math.cos(bend) - offset["L"][0], floor + hip_height - offset["L"][1], 0])
    spread = stance - offset["L"][0]
    begin = np.array([0, floor + math.sqrt((0.992 * leg) ** 2 - spread**2) - offset["L"][1], 0])

    toe_angle = {s: math.degrees(math.atan2(*(at("toe3-1." + s) - ankle[s])[[0, 2]])) for s in "LR"}
    palm = {}
    for s, x in sides:
        wrist = at("wrist." + s)
        palm[s] = unit(np.cross(at("finger2-1." + s) - wrist, at("finger5-1." + s) - wrist)) * x
    if palm["L"] @ np.array([-1, -1, 0]) < 0:
        palm = {s: -palm[s] for s in palm}

    ahead = np.array([0, 0, 1.0])
    forward = lambda d: unit(ahead - d * (ahead @ d))
    poses, drift = [], []
    for f in range(FRAMES):
        t = f / FPS
        k = depth(t)
        sway = math.sin(2 * math.pi * t / 4)
        root = begin + (end - begin) * k
        rot = np.tile(np.eye(3), (count, 1, 1))
        for s, x in sides:
            # Leg: solve the knee between a fixed ankle and the moving hip.
            hip_now = root + offset[s]
            ankle_now = np.array([stance * x, floor, 0])
            line = ankle_now - hip_now
            dist = np.linalg.norm(line)
            line_dir = line / dist
            to_knee = (thigh * thigh - shin * shin + dist * dist) / (2 * dist)
            pole = np.array([1, 0, 0.10]) if x > 0 else np.array([-0.12, 0, 1.0])
            pole = unit(pole - line_dir * (pole @ line_dir))
            knee_now = hip_now + line_dir * to_knee + pole * math.sqrt(max(0, thigh * thigh - to_knee * to_knee))
            thigh_rest, shin_rest = unit(knee[s] - hip[s]), unit(ankle[s] - knee[s])
            upper = frame(knee_now - hip_now, pole) @ frame(thigh_rest, forward(thigh_rest)).T
            lower = frame(ankle_now - knee_now, pole) @ frame(shin_rest, forward(shin_rest)).T
            rot[bone["pelvis." + s]] = mix(np.eye(3), upper, 0.12)
            rot[bone["upperleg01." + s]] = rot[bone["upperleg02." + s]] = upper
            rot[bone["lowerleg01." + s]] = rot[bone["lowerleg02." + s]] = lower
            foot = turn("y", (84 if x > 0 else -6) - toe_angle[s])

            # Arm: raise from the side to shoulder height, palm down.
            lift = turn("z", x * (-70 + 70 * k + 0.5 * sway * k))
            reach_dir = lift @ np.array([x, 0, 0.0]) + np.array([0, 0, 0.06 * (1 - k)])
            down = lift @ np.array([0, -1.0, 0])
            upper_arm = between(at("lowerarm01." + s) - at("upperarm01." + s), reach_dir)
            forearm_rest = at("wrist." + s) - at("lowerarm01." + s)
            hand_rest = at("finger3-1." + s) - at("wrist." + s)
            forearm = frame(reach_dir, down) @ frame(forearm_rest, palm[s]).T
            hand = frame(reach_dir, down) @ frame(hand_rest, palm[s]).T
            untwisted = between(forearm_rest, reach_dir)
            rot[bone["clavicle." + s]] = mix(np.eye(3), upper_arm, 0.16)
            rot[bone["shoulder01." + s]] = mix(np.eye(3), upper_arm, 0.5)
            rot[bone["upperarm01." + s]] = rot[bone["upperarm02." + s]] = upper_arm
            rot[bone["lowerarm01." + s]] = mix(untwisted, forearm, 0.35)
            rot[bone["lowerarm02." + s]] = mix(untwisted, forearm, 0.8)
            for name, i in bone.items():
                if name.endswith("." + s):
                    if name.startswith(("foot", "toe")):
                        rot[i] = foot
                    elif name.startswith(("wrist", "finger", "metac")):
                        rot[i] = hand
        for name, share in (("neck01", 0.22), ("neck02", 0.45), ("neck03", 0.68), ("head", 1), ("eye.L", 1), ("eye.R", 1)):
            rot[bone[name]] = turn("y", HEAD_TURN * k * share)

        origin = np.zeros((count, 3))
        for i in range(count):
            p = parents[i]
            origin[i] = root if p < 0 else origin[p] + rot[p] @ (heads[i] - heads[p])
            for s in "LR":
                if i == bone["pelvis." + s]:
                    # Pivot at the hip joint. Otherwise the feet slide.
                    origin[i] = root + offset[s] - rot[i] @ (hip[s] - heads[i])
        for s, x in sides:
            drift.append(np.linalg.norm(origin[bone["foot." + s]] - [stance * x, floor, 0]))
        poses.append(np.concatenate([rot.reshape(-1, 9), origin], 1))
        if f == 135:
            a, b, c = (origin[bone[n + ".L"]] for n in ("upperleg01", "lowerleg01", "foot"))
            angle = math.degrees(math.acos(unit(a - b) @ unit(c - b)))

    # Fail rather than export a pose that misses its own targets.
    assert abs(angle - FRONT_KNEE) < 0.1, f"front knee is {angle:.1f} degrees"
    assert max(drift) < 0.0001, f"ankles move {max(drift) * 1000:.2f} mm"
    with open(path, "wb") as out:
        out.write(struct.pack("<4I", count, FRAMES, bone["head"], 0))
        out.write(heads.astype("<f4").tobytes())
        out.write(np.array(poses).astype("<f4").tobytes())
    print(f"{path.name}: front knee {angle:.1f} degrees, ankles move {max(drift) * 1000:.2f} mm")
