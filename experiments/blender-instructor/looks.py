"""Materials, all made from Blender's own patterns. No image files are used."""

import bpy


class Nodes:
    """Short helpers for building one material."""

    def __init__(self, name):
        self.material = bpy.data.materials.new(name)
        if not self.material.node_tree:
            self.material.use_nodes = True
        self.tree = self.material.node_tree
        self.tree.nodes.clear()
        self.out = self.tree.nodes.new("ShaderNodeOutputMaterial")

    def add(self, kind, inputs=None, **settings):
        node = self.tree.nodes.new("ShaderNode" + kind)
        for key, value in settings.items():
            setattr(node, key, value)
        for key, value in (inputs or {}).items():
            self.set(node.inputs[key], value)
        return node

    def set(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def attribute(self, name, output="Vector"):
        return self.add("Attribute", attribute_name=name).outputs[output]

    def noise(self, where, scale, detail=3.0, rough=0.5):
        return self.add("TexNoise", {"Vector": where, "Scale": scale, "Detail": detail, "Roughness": rough}).outputs["Fac"]

    def span(self, value, low, high, to_low, to_high):
        return self.add("MapRange", {"Value": value, "From Min": low, "From Max": high, "To Min": to_low, "To Max": to_high}).outputs["Result"]

    def maths(self, kind, a, b):
        node = self.add("Math", operation=kind)
        self.set(node.inputs[0], a)
        self.set(node.inputs[1], b)
        return node.outputs[0]

    def mix(self, share, a, b, blend="MIX"):
        node = self.add("Mix", data_type="RGBA", blend_type=blend)
        self.set(node.inputs[0], share)
        self.set(node.inputs[6], a)
        self.set(node.inputs[7], b)
        return node.outputs[2]

    def bump(self, height, distance, strength=1.0, under=None):
        node = self.add("Bump", {"Height": height, "Distance": distance, "Strength": strength})
        if under:
            self.set(node.inputs["Normal"], under)
        return node.outputs["Normal"]

    def finish(self, shader):
        self.tree.links.new(shader.outputs[0], self.out.inputs["Surface"])
        return self.material


def srgb(r, g, b):
    return tuple(((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 3294.6 for c in (r, g, b)) + (1.0,)


def skin_material():
    """Skin from layers: base tone, blotches, flush, freckles, lips, nails, pores."""
    n = Nodes("Skin")
    where = n.attribute("rest")
    colour = n.mix(n.span(n.noise(where, 7.0, 4.0), 0.35, 0.65, 0.0, 1.0), srgb(212, 166, 134), srgb(198, 146, 114))
    colour = n.mix(n.span(n.noise(where, 55.0, 4.0), 0.40, 0.70, 0.0, 0.40), colour, srgb(186, 124, 98))
    colour = n.mix(n.span(n.noise(where, 240.0, 3.0), 0.45, 0.70, 0.0, 0.22), colour, srgb(226, 186, 162))
    colour = n.mix(n.attribute("red", "Fac"), colour, srgb(196, 112, 94))
    # Small freckles, and only some of them show.
    cell = n.add("TexVoronoi", {"Vector": where, "Scale": 130.0})
    dot = n.span(cell.outputs["Distance"], 0.10, 0.20, 1.0, 0.0)
    few = n.span(n.add("SeparateColor", {"Color": cell.outputs["Color"]}).outputs[0], 0.80, 0.95, 0.0, 0.38)
    colour = n.mix(n.maths("MULTIPLY", dot, few), colour, srgb(140, 84, 60))
    lips = n.attribute("lips", "Fac")
    colour = n.mix(n.maths("MULTIPLY", lips, 0.72), colour, srgb(176, 88, 82))
    nails = n.attribute("nails", "Fac")
    colour = n.mix(n.maths("MULTIPLY", nails, 0.7), colour, srgb(226, 170, 156))
    colour = n.mix(n.maths("MULTIPLY", n.attribute("scalp", "Fac"), 0.86), colour, srgb(48, 34, 28))

    pores = n.add("TexVoronoi", {"Vector": where, "Scale": 900.0}).outputs["Distance"]
    fine = n.maths("ADD", n.maths("MULTIPLY", pores, 0.5), n.noise(where, 350.0, 5.0, 0.6))
    relief = n.bump(fine, 0.00022, 0.55, n.bump(n.noise(where, 38.0, 3.0), 0.0012, 0.30))
    rough = n.span(n.noise(where, 45.0, 4.0), 0.3, 0.7, 0.42, 0.60)
    rough = n.maths("SUBTRACT", rough, n.maths("MULTIPLY", n.maths("ADD", lips, nails), 0.12))
    return n.finish(n.add("BsdfPrincipled", {
        "Base Color": colour, "Roughness": rough, "IOR": 1.4, "Normal": relief, "Specular IOR Level": 0.45,
        "Subsurface Weight": 1.0, "Subsurface Radius": (1.0, 0.35, 0.18), "Subsurface Scale": n.span(n.attribute("thin", "Fac"), 0.0, 1.0, 0.0038, 0.0007),
    }))


def fabric(name, colour, thread, sheen, hem, creases=False):
    """Stretch jersey: soft nap, a slight mottle, and a stitched hem."""
    n = Nodes(name)
    where = n.attribute("rest")
    dark, pale = (tuple(min(1, c * k) for c in colour[:3]) + (1.0,) for k in (0.80, 1.14))
    mottled = n.mix(n.span(n.noise(where, 700.0, 2.0), 0.3, 0.7, 0.0, 1.0), dark, pale)
    # The folded hem ends in a shallow groove, with a second line of stitches.
    edge = n.attribute("edge", "Fac")
    groove = None
    for at in (hem, hem - 0.003):
        line = n.span(n.maths("ABSOLUTE", n.maths("SUBTRACT", edge, at), 0.0), 0.0, 0.0011, 1.0, 0.0)
        groove = n.maths("MAXIMUM", groove, line) if groove else line
    mottled = n.mix(n.maths("MULTIPLY", groove, 0.35), mottled, tuple(c * 0.5 for c in colour[:3]) + (1.0,))
    relief = n.bump(n.noise(where, thread, 2.0), 0.0003, 0.5)
    relief = n.bump(n.maths("MULTIPLY", groove, -1.0), 0.0012, 0.8, relief)
    if creases:  # Bend is 0 standing and 1 in the pose. movement.key_bend animates it.
        bend = n.add("Value")
        bend.name = "Bend"
        always, bent = n.attribute("always", "Fac"), n.attribute("bent", "Fac")
        relief = n.bump(n.maths("ADD", always, n.maths("MULTIPLY", bent, bend.outputs[0])), 1.0, 1.0, relief)
    return n.finish(n.add("BsdfPrincipled", {
        "Base Color": mottled, "Roughness": 0.80, "Normal": relief, "Specular IOR Level": 0.25,
        "Sheen Weight": sheen, "Sheen Roughness": 0.45,
        "Sheen Tint": tuple(min(1, c * 1.8 + 0.08) for c in colour[:3]) + (1.0,),
    }))


def eye_material():
    """`angle` runs from the front of the eye, and `spoke` points across it."""
    n = Nodes("Eyes")
    r = n.maths("DIVIDE", n.attribute("angle", "Fac"), 0.42)
    fibre = n.noise(n.attribute("spoke"), 9.0, 4.0, 0.7)
    iris = n.mix(n.span(r, 0.40, 0.95, 0.0, 1.0), srgb(112, 74, 44), srgb(62, 42, 30))
    iris = n.mix(n.span(fibre, 0.35, 0.65, 0.0, 0.6), iris, srgb(52, 34, 24))
    iris = n.mix(n.span(r, 0.82, 1.0, 0.0, 0.75), iris, srgb(24, 17, 14))
    white = n.mix(n.span(r, 1.2, 3.4, 0.0, 1.0), srgb(214, 206, 200), srgb(198, 160, 150))
    colour = n.mix(n.span(r, 0.35, 0.41, 0.0, 1.0), (0.004, 0.003, 0.003, 1.0), iris)
    colour = n.mix(n.span(r, 0.95, 1.08, 0.0, 1.0), colour, white)
    return n.finish(n.add("BsdfPrincipled", {
        "Base Color": colour, "Roughness": 0.35, "Coat Weight": 1.0, "Coat Roughness": 0.02, "Coat IOR": 1.38,
        "Subsurface Weight": 0.2, "Subsurface Scale": 0.002,
    }))


def hair_material(name, melanin, redness):
    n = Nodes(name)
    return n.finish(n.add("BsdfHairPrincipled", {
        "Melanin": melanin, "Melanin Redness": redness, "Roughness": 0.30, "Radial Roughness": 0.42,
        "Random Color": 0.35, "Random Roughness": 0.25,
        "Random": n.add("HairInfo").outputs["Random"],
    }, model="CHIANG", parametrization="MELANIN"))


def plain(name, colour, rough=0.6, grain=0.0, scale=80.0):
    n = Nodes(name)
    where = n.add("TexCoord").outputs["Object"]
    inputs = {"Base Color": colour, "Roughness": rough, "Specular IOR Level": 0.3}
    if grain:
        inputs["Normal"] = n.bump(n.noise(where, scale, 5.0), grain, 0.5)
        inputs["Base Color"] = n.mix(n.span(n.noise(where, 1.3, 4.0), 0.3, 0.7, 0.0, 1.0), colour, tuple(c * 0.95 for c in colour[:3]) + (1.0,))
    return n.finish(n.add("BsdfPrincipled", inputs))


def oak_material():
    """Pale oak boards, 14 cm wide, running across the room."""
    n = Nodes("Oak")
    where = n.add("TexCoord").outputs["Object"]
    boards = n.add("TexBrick", {
        "Vector": where, "Color1": (0, 0, 0, 1), "Color2": (1, 1, 1, 1), "Mortar": (0.5, 0.5, 0.5, 1), "Scale": 1.0,
        "Mortar Size": 0.0011, "Mortar Smooth": 0.3, "Brick Width": 1.9, "Row Height": 0.14,
    }, offset=0.37)
    each = boards.outputs["Color"]
    # Shift the grain on every board, so it never runs across a joint.
    shift = n.add("VectorMath", {0: each, 1: (13.0, 7.0, 5.0)}, operation="MULTIPLY").outputs[0]
    moved = n.add("VectorMath", {0: where, 1: shift}, operation="ADD").outputs[0]
    long = n.add("Mapping", {"Vector": moved, "Scale": (1.1, 15.0, 1.0)}).outputs["Vector"]
    rings = n.add("TexNoise", {"Vector": long, "Scale": 2.2, "Detail": 6.0, "Roughness": 0.62, "Distortion": 0.7}).outputs["Fac"]
    fibre = n.noise(n.add("Mapping", {"Vector": moved, "Scale": (5.0, 190.0, 1.0)}).outputs["Vector"], 2.0, 3.0)
    wood = n.mix(n.span(rings, 0.32, 0.68, 0.0, 1.0), srgb(174, 146, 116), srgb(208, 184, 154))
    wood = n.mix(n.span(fibre, 0.35, 0.65, 0.0, 0.35), wood, srgb(146, 116, 88))
    wood = n.mix(n.maths("MULTIPLY", each, 0.45), wood, srgb(188, 156, 122))
    gap = boards.outputs["Fac"]
    wood = n.mix(n.maths("MULTIPLY", gap, 0.75), wood, srgb(74, 58, 44))
    relief = n.bump(n.maths("SUBTRACT", n.maths("MULTIPLY", fibre, 0.15), gap), 0.0009, 0.6)
    return n.finish(n.add("BsdfPrincipled", {
        "Base Color": wood, "Roughness": n.span(rings, 0.3, 0.7, 0.34, 0.50), "Normal": relief, "Specular IOR Level": 0.4,
    }))


def mat_material():
    """Foam with a fine pressed weave and faint wear."""
    n = Nodes("Mat")
    where = n.add("TexCoord").outputs["Object"]
    a = n.add("TexWave", {"Vector": where, "Scale": 42.0}, bands_direction="X").outputs["Fac"]
    b = n.add("TexWave", {"Vector": where, "Scale": 42.0}, bands_direction="Y").outputs["Fac"]
    worn = n.mix(n.span(n.noise(where, 3.5, 5.0), 0.35, 0.68, 0.0, 1.0), srgb(122, 138, 124), srgb(136, 152, 138))
    return n.finish(n.add("BsdfPrincipled", {
        "Base Color": worn, "Roughness": 0.78, "Specular IOR Level": 0.3,
        "Normal": n.bump(n.maths("MULTIPLY", a, b), 0.0009, 0.7),
    }))
