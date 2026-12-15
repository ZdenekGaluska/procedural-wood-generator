"""Node building of the procedural wood material: a 3D solid texture in Object coordinates.

Pipeline (one function per step, each returns the sockets the next step needs):
  1. build_coordinates   Object → lobes → axis tilt                  → P
  2. build_time_field    |P.xy| · density + spacing noise            → t      (Peachey: growth time field)
  3. build_knot          branch time field + smooth min → b, offset  → merged into t   (Larsson 2022)
  4. build_rings         Fraction(t) → year profile + fibers         → profile, grain
  5. build_color         wood color × per-year random (Floor(t))     → color
  6. build_surface       roughness + bump + Principled + output

Layout: every node is placed on a grid (col, row) via add_node; the flow goes left to right,
knots and their merge nodes are stacked under each other (knot_row).
"""
import math
import random
import bpy
from mathutils import Color

from .data import FINISHES, RING_PROFILES, PROFILE_LATEWOOD

STEP_X = 260
STEP_Y = 380

SEED_VECTOR = (12.3, 6.54, 78.9)
SEED_SCALAR = 13.91

# -----------------------------------------------------------------------------
#  Helpers
# -----------------------------------------------------------------------------

def add_node(nt, node_type, col, row=0):
    node = nt.nodes.new(node_type)
    node.location = (col * STEP_X, -row * STEP_Y)
    return node


def link_or_set(nt, value, socket):
    """Socket → connect a link. Number/tuple → set the field value."""
    if isinstance(value, bpy.types.NodeSocket):
        nt.links.new(value, socket)
    else:
        socket.default_value = value


def m(nt, op, a, b=None, col=0, row=0, label=None):
    """Math node. Returns the output socket."""
    node = add_node(nt, "ShaderNodeMath", col, row)
    node.operation = op
    if label is not None:
        node.label = label
    link_or_set(nt, a, node.inputs[0])
    if b is not None:
        link_or_set(nt, b, node.inputs[1])
    return node.outputs[0]


def vm(nt, op, a, b=None, col=0, row=0, label=None):
    """Vector Math node. LENGTH etc. return a float, other operations a vector."""
    node = add_node(nt, "ShaderNodeVectorMath", col, row)
    node.operation = op
    if label is not None:
        node.label = label
    link_or_set(nt, a, node.inputs[0])
    if b is not None:
        if op == 'SCALE':
            link_or_set(nt, b, node.inputs["Scale"]) 
        else:
            link_or_set(nt, b, node.inputs[1])
    if op in {'LENGTH', 'DISTANCE', 'DOT_PRODUCT'}:
        return node.outputs["Value"]
    return node.outputs["Vector"]


def map_range(nt, value, from_min, from_max, to_min, to_max, col=0, row=0, label=None):
    """Map Range (Float, Linear, Clamp). Returns the Result socket."""
    node = add_node(nt, "ShaderNodeMapRange", col, row)
    node.clamp = True
    if label is not None:
        node.label = label
    link_or_set(nt, value, node.inputs["Value"])
    node.inputs["From Min"].default_value = from_min
    node.inputs["From Max"].default_value = from_max
    node.inputs["To Min"].default_value = to_min
    node.inputs["To Max"].default_value = to_max
    return node.outputs["Result"]


def mix_color(nt, a, b, fac, col=0, row=0, label=None):
    """Mix (MixRGB, blend MIX): fac 0 → a, fac 1 → b. Inputs are sockets or RGBA tuples."""
    node = add_node(nt, "ShaderNodeMixRGB", col, row)
    node.blend_type = 'MIX'
    if label is not None:
        node.label = label
    link_or_set(nt, fac, node.inputs["Factor"])
    link_or_set(nt, a, node.inputs["Color1"])
    link_or_set(nt, b, node.inputs["Color2"])
    return node.outputs["Color"]


def hex_color(code):
    """'#E0A657' → RGBA in linear space (same as Hex in the Blender UI)."""
    code = code.lstrip("#")
    srgb = Color([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    linear = srgb.from_srgb_to_scene_linear()
    return (linear.r, linear.g, linear.b, 1.0)


# CIELAB (D65) ↔ linear sRGB. Measured wood colors and finish shifts are given in L*a*b*.
RGB_TO_XYZ = ((0.4124564, 0.3575761, 0.1804375),
              (0.2126729, 0.7151522, 0.0721750),
              (0.0193339, 0.1191920, 0.9503041))
XYZ_TO_RGB = ((3.2404542, -1.5371385, -0.4985314),
              (-0.9692660, 1.8760108, 0.0415560),
              (0.0556434, -0.2040259, 1.0572252))
WHITE = (0.95047, 1.0, 1.08883)

def linear_to_lab(rgb):
    xyz = [sum(RGB_TO_XYZ[i][j] * rgb[j] for j in range(3)) / WHITE[i] for i in range(3)]
    f = [c ** (1 / 3) if c > 0.008856 else 7.787 * c + 16 / 116 for c in xyz]
    return (116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2]))

def lab_to_linear(lab):
    fy = (lab[0] + 16) / 116
    f = (fy + lab[1] / 500, fy, fy - lab[2] / 200)
    xyz = [(c ** 3 if c > 0.2069 else (c - 16 / 116) / 7.787) * WHITE[i] for i, c in enumerate(f)]
    rgb = [sum(XYZ_TO_RGB[i][j] * xyz[j] for j in range(3)) for i in range(3)]
    return tuple(min(max(c, 0.0), 1.0) for c in rgb)



# -----------------------------------------------------------------------------
#  Finishes applied to colors (data in data.FINISHES)
# -----------------------------------------------------------------------------

def finished(rgb, finish):
    """Linear RGB color of the raw wood → color after the finish (shifted in L*a*b*)."""
    shift = FINISHES[finish]["shift"]
    lab = linear_to_lab(rgb[:3])
    return (*lab_to_linear([lab[i] + shift[i] for i in range(3)]), 1.0)


def add_noise_seed(nt, value, seed, col=0, row=0):
    """Offset node sits right above its Add node."""
    if (value.type == "VECTOR"):
        offset = vm(nt, "SCALE", SEED_VECTOR, seed, col, row - 0.6)
        return vm(nt, "ADD", value, offset, col, row)
    else:
        offset = m(nt, "MULTIPLY", SEED_SCALAR, seed, col, row - 0.5)
        return m(nt, "ADD", value, offset, col, row)



# -----------------------------------------------------------------------------
#  1. Coordinates: Object → lobes → axis tilt
# -----------------------------------------------------------------------------

def build_coordinates(nt, s):
    tex_coord = add_node(nt, "ShaderNodeTexCoord", 0)
    object_pos = tex_coord.outputs["Object"]

    # Lobes: 3D noise offsets the point → the rings deform.
    # Stretched Z × 0.25 so the noise doesn't make blotches on the sides.
    stretched = vm(nt, 'MULTIPLY', object_pos, (1.0, 1.0, 0.25), 1, -1)

    seeded_lobe = add_noise_seed(nt, stretched, s.lobe_seed, 2, -1)

    lobe_noise = add_node(nt, "ShaderNodeTexNoise", 3, -1)
    lobe_noise.inputs["Scale"].default_value = s.lobe_scale
    lobe_noise.inputs["Detail"].default_value = 4.0
    lobe_noise.inputs["Roughness"].default_value = s.lobe_roughness
    lobe_noise.inputs["Distortion"].default_value = 0.2
    nt.links.new(seeded_lobe, lobe_noise.inputs["Vector"])

    centered = vm(nt, 'SUBTRACT', lobe_noise.outputs["Color"], (0.5, 0.5, 0.5), 4, -1)  # 0..1 → -0.5..0.5
    offset = vm(nt, 'SCALE', centered, s.lobe_strength, 5, -1)
    deformed = vm(nt, 'ADD', object_pos, offset, 6)

    # Trunk axis tilt.
    mapping = add_node(nt, "ShaderNodeMapping", 7)
    mapping.inputs["Rotation"].default_value = (math.radians(s.tilt_x), math.radians(s.tilt_y), 0.0)
    mapping.inputs["Location"].default_value = (s.center_location_x, s.center_location_y, 0.0)
    nt.links.new(deformed, mapping.inputs["Vector"])

    return mapping.outputs["Vector"]


# -----------------------------------------------------------------------------
#  2. Time field t (Peachey): which growth year this point belongs to
# -----------------------------------------------------------------------------

def build_time_field(nt, pos, s):
    # Radius = distance from the trunk axis (Z is dropped).
    separate = add_node(nt, "ShaderNodeSeparateXYZ", 8)
    nt.links.new(pos, separate.inputs["Vector"])

    combine = add_node(nt, "ShaderNodeCombineXYZ", 9)
    nt.links.new(separate.outputs["X"], combine.inputs["X"])
    nt.links.new(separate.outputs["Y"], combine.inputs["Y"])

    radius = vm(nt, 'LENGTH', combine.outputs["Vector"], None, 10, 0, "Radius")
    years = m(nt, 'MULTIPLY', radius, s.density, 12, -0.6)

    # Spacing: slow variation of the growth rate → groups of wide and narrow years.
    # Watch out: spacing_strength × spacing_scale < density, otherwise the rings merge.
    seeded_value = add_noise_seed(nt, radius, s.spacing_seed, 11, 0.6)

    spacing_noise = add_node(nt, "ShaderNodeTexNoise", 12, 0.2)
    spacing_noise.noise_dimensions = '1D'
    spacing_noise.inputs["Scale"].default_value = s.spacing_scale
    spacing_noise.inputs["Detail"].default_value = 2.0
    spacing_noise.inputs["Lacunarity"].default_value = 1.0
    nt.links.new(seeded_value, spacing_noise.inputs["W"])

    centered = m(nt, 'SUBTRACT', spacing_noise.outputs["Factor"], 0.5, 13, 0.2)
    spacing = m(nt, 'MULTIPLY', centered, s.spacing_strength, 14, 0.2)

    return m(nt, 'ADD', years, spacing, 15, 0, "t")


# -----------------------------------------------------------------------------
#  3. Knots (Larsson 2022): branch time field + power smooth min
# -----------------------------------------------------------------------------

KNOT_PARAMS = ("height", "tilt", "length", "death", "ratio")

def generate_knots(s):
    rng = random.Random(s.knot_seed)
    knots = []
    for i in range(s.knot_count):
        knot = {}
        for name in KNOT_PARAMS:
            lo = getattr(s, f"knot_{name}_min")
            hi = getattr(s, f"knot_{name}_max")
            knot[name] = rng.uniform(lo, hi)

        # Height: one slot per knot, random position inside its slot.
        slot = (s.knot_height_max - s.knot_height_min) / s.knot_count
        knot["height"] = s.knot_height_min + slot * (i + rng.uniform(0.15, 0.85))

        # Azimuth: golden angle
        knot["azimuth"] = (i * 137.5 + rng.uniform(-20.0, 20.0)) % 360.0

        knots.append(knot)
    return knots

def power_smooth_min(nt, a, b, k, density, col, row):
    """(a^k b^k / (a^k + b^k))^(1/k). Inputs must be positive.
    Works on t / density (≈ radius), so the rounding does not change with the ring density."""
    a = m(nt, 'MAXIMUM', a, 0.0001, col, row)
    b = m(nt, 'MAXIMUM', b, 0.0001, col, row + 0.5)

    divide_a = m(nt, 'DIVIDE', a, density, col + 0.7, row)
    divide_b = m(nt, 'DIVIDE', b, density, col + 0.7, row + 0.5)

    a_k = m(nt, 'POWER', divide_a, k, col + 1.4, row)
    b_k = m(nt, 'POWER', divide_b, k, col + 1.4, row + 0.5)

    numerator = m(nt, 'MULTIPLY', a_k, b_k, col + 2.1, row)
    denominator = m(nt, 'ADD', a_k, b_k, col + 2.1, row + 0.5)
    ratio = m(nt, 'DIVIDE', numerator, denominator, col + 2.8, row + 0.25)

    inv_k = m(nt, 'DIVIDE', 1.0, k, col + 2.8, row + 0.8)
    power_out = m(nt, 'POWER', ratio, inv_k, col + 3.5, row + 0.25, "Smooth Min")
    return m(nt, 'MULTIPLY', power_out, density, col + 4.2, row + 0.25)


def build_knot_masks(nt, t_stem, b, after_dead, branch_pos, col, row):
    """Masks of one knot (0..1) for color and roughness."""
    diff = m(nt, 'SUBTRACT', t_stem, b, col, row)                       # > 0 inside the knot

    mask_knot = map_range(nt, diff, -1.0, 1.0, 0.0, 0.35, col + 0.8, row, "mask knot")
    is_dead = map_range(nt, after_dead, 0.0, 5.0, 0.0, 1.0, col + 0.8, row + 0.75, "is dead")
    mask_dead = m(nt, 'MULTIPLY', mask_knot, is_dead, col + 1.6, row + 0.3, "mask dead")

    # Outline: thin band where the stem and the knot meet (|t_stem − b| ≈ 0), only for a dead knot.
    # Bark ring of a dead knot is irregular: its width follows a noise around the branch
    # and drops to zero in places, so the ring is broken.
    distance = m(nt, 'ABSOLUTE', diff, None, col + 0.8, row + 1.5)
    bark_noise = add_node(nt, "ShaderNodeTexNoise", col + 0.8, row + 2.2)
    bark_noise.inputs["Scale"].default_value = 6.0
    bark_noise.inputs["Detail"].default_value = 3.0
    nt.links.new(branch_pos, bark_noise.inputs["Vector"])
    width = map_range(nt, bark_noise.outputs["Factor"], 0.35, 0.7, 0.0, 0.9, col + 1.6, row + 2.2, "bark width")
    safe_width = m(nt, 'MAXIMUM', width, 0.001, col + 2.4, row + 2.2)
    ratio = m(nt, 'DIVIDE', distance, safe_width, col + 2.4, row + 1.5)
    band = m(nt, 'SUBTRACT', 1.0, ratio, col + 3.2, row + 1.5)
    band = m(nt, 'MAXIMUM', band, 0.0, col + 4.0, row + 1.5)
    mask_outline = m(nt, 'MULTIPLY', band, is_dead, col + 4.8, row + 1.1, "mask outline")

    return mask_knot, mask_dead, mask_outline

def build_knot(nt, pos, t_stem, knot, density, row):
    """One knot from the dict `knot` (see generate_knots). Merges nothing:
    returns its time field b, its rounding offset and its masks.
    `row` is the top row of this knot's block of nodes."""
    r = row

    # Branch axis: Texture mapping moves/rotates the space so the branch lies along +X.
    mapping = add_node(nt, "ShaderNodeMapping", 7.5, r)
    mapping.vector_type = 'TEXTURE'
    mapping.inputs["Location"].default_value = (0.0, 0.0, knot["height"])
    mapping.inputs["Rotation"].default_value = (0.0, math.radians(-knot["tilt"]), math.radians(knot["azimuth"]))
    nt.links.new(pos, mapping.inputs["Vector"])

    separate = add_node(nt, "ShaderNodeSeparateXYZ", 8.4, r)
    nt.links.new(mapping.outputs["Vector"], separate.inputs["Vector"])

    # Distance from a segment 0..length instead of a ray → capsule with rounded ends.
    clamp = add_node(nt, "ShaderNodeClamp", 9.2, r + 0.3)
    nt.links.new(separate.outputs["X"], clamp.inputs["Value"])
    clamp.inputs["Min"].default_value = 0.0
    clamp.inputs["Max"].default_value = knot["length"]
    x_local = m(nt, 'SUBTRACT', separate.outputs["X"], clamp.outputs["Result"], 10.1, r + 0.3, "x local")

    combine = add_node(nt, "ShaderNodeCombineXYZ", 11.0, r)
    nt.links.new(x_local, combine.inputs["X"])
    nt.links.new(separate.outputs["Y"], combine.inputs["Y"])
    nt.links.new(separate.outputs["Z"], combine.inputs["Z"])

    branch_radius = vm(nt, 'LENGTH', combine.outputs["Vector"], None, 11.8, r)
    t_knot = m(nt, 'MULTIPLY', branch_radius, knot["ratio"], 12.6, r, "t_knot")

    # Dead knot: after death the stem keeps growing, the branch does not.
    dead_knot = m(nt, 'SUBTRACT', t_stem, knot["death"], 12.6, r + 0.5)
    after_dead = m(nt, 'MAXIMUM', dead_knot, 0.0, 13.4, r + 0.5, "after dead")
    t_knot2 = m(nt, 'ADD', t_knot, after_dead, 14.2, r, "b")

    sharpening = m(nt, 'MULTIPLY', after_dead, 0.2, 14.2, r + 0.5, "k sharpening")
    k = m(nt, 'ADD', sharpening, 4.5, 15.0, r + 0.5, "k")

    t_hard = m(nt, 'MINIMUM', t_stem, t_knot2, 15.8, r, "t_hard")
    t_smooth = power_smooth_min(nt, t_stem, t_knot2, k, density, 15.8, r + 1.0)
    rounding = m(nt, 'SUBTRACT', t_smooth, t_hard, 20.8, r, "rounding")

    blend = map_range(nt, after_dead, 0.0, 15.0, 1.0, -1.5, 20.8, r + 0.5, "knot blend")
    offset = m(nt, 'MULTIPLY', rounding, blend, 21.6, r, "offset")

    masks = build_knot_masks(nt, t_stem, t_knot2, after_dead, mapping.outputs["Vector"], 15.0, r + 2.2)
    return t_knot2, offset, masks

OUTPUTS = ("t_hard", "offset", "mask_knot", "mask_dead", "mask_edge")

def build_knot_group(knot, name, density):
    group = bpy.data.node_groups.get(name) or bpy.data.node_groups.new(name, "ShaderNodeTree")
    group.nodes.clear()
    group.interface.clear()

    group.interface.new_socket("Vector", in_out='INPUT', socket_type='NodeSocketVector')
    group.interface.new_socket("t_stem", in_out='INPUT', socket_type='NodeSocketFloat')
    for out in OUTPUTS:
        group.interface.new_socket(out, in_out='OUTPUT', socket_type='NodeSocketFloat')

    gin = add_node(group, "NodeGroupInput", 6, 0)
    gout = add_node(group, "NodeGroupOutput", 22.6, 0)

    t_hard, offset, masks = build_knot(group, gin.outputs["Vector"], gin.outputs["t_stem"], knot, density, row=0)

    for out, socket in zip(OUTPUTS, (t_hard, offset, *masks)):
        group.links.new(socket, gout.inputs[out])

    return group

def knot_row(i):
    """Row of knot i: group nodes and their merge nodes are stacked under each other."""
    return 1.0 + i * 0.7


def build_knots(nt, pos, t_stem, knots, density, material_name):
    result = []
    for i, knot in enumerate(knots):
        # Material name in the group name → two wood materials don't overwrite each other's knots.
        group = build_knot_group(knot, f"{material_name} Knot {i}", density)
        knot_node = add_node(nt, "ShaderNodeGroup", 16, knot_row(i))
        knot_node.node_tree = group
        nt.links.new(pos, knot_node.inputs["Vector"])
        nt.links.new(t_stem, knot_node.inputs["t_stem"])
        o = knot_node.outputs
        result.append((o["t_hard"], o["offset"], (o["mask_knot"], o["mask_dead"], o["mask_edge"])))
    return result

def merge_knots(nt, t_stem, knots):
    """Merge several knots into one time field, one offset and three masks."""
    if not knots:
        return t_stem, 0.0, (0.0, 0.0, 0.0)

    t_hard_list, offset_list, mask_list = zip(*knots)
    # Each chain is one column; its node for knot j sits on the row of knot j.
    t_hard = t_hard_list[0]
    for j, t in enumerate(t_hard_list[1:], 1):
        t_hard = m(nt, 'MINIMUM', t_hard, t, 17, knot_row(j))

    offset = offset_list[0]
    for j, o in enumerate(offset_list[1:], 1):
        offset = m(nt, 'ADD', offset, o, 17.8, knot_row(j))

    masks = []
    for i in range(3):
        mask = mask_list[0][i]
        for j, knot_masks in enumerate(mask_list[1:], 1):
            mask = m(nt, 'MAXIMUM', mask, knot_masks[i], 18.6 + i * 0.8, knot_row(j))
        masks.append(mask)

    return t_hard, offset, tuple(masks)


# -----------------------------------------------------------------------------
#  4. Annual rings: year profile + fibers
# -----------------------------------------------------------------------------


def latewood_position(position, reference, latewood):
    """Moves one profile stop so the dark part of the year takes `latewood` instead of `reference`.
    Earlywood part [0, 1 − reference] is stretched to [0, 1 − latewood], the rest to the end."""
    split = 1.0 - reference
    if position <= split:
        return position / split * (1.0 - latewood)
    return 1.0 - latewood + (position - split) / reference * latewood


def build_rings(nt, pos, t, s):
    # Year phase: 0 = start of the year, 1 = end.
    phase = m(nt, 'FRACT', t, None, 22.8, 0, "Year Phase")

    # Year profile: what a single annual ring looks like (grayscale).
    profile = add_node(nt, "ShaderNodeValToRGB", 23.6, 0)
    profile.label = "Ring Profile"
    profile.color_ramp.interpolation = 'EASE'
    reference = PROFILE_LATEWOOD[s.ring_profile]
    profile_stops = [(latewood_position(position, reference, s.latewood), code)
                     for position, code in RING_PROFILES[s.ring_profile]]
    elements = profile.color_ramp.elements
    while len(elements) < len(profile_stops):
        elements.new(0.5)
    for element, (position, code) in zip(elements, profile_stops):
        element.position = position
        element.color = hex_color(code)
    nt.links.new(phase, profile.inputs["Factor"])

    # Fibers: fine noise strongly stretched along the axis → streaks on the sides, dots on the end grain.
    fiber_pos = vm(nt, 'MULTIPLY', pos, (1.0, 1.0, 0.02), 8, -2.2)

    seeded_fiber = add_noise_seed(nt, fiber_pos, s.fiber_seed, 9, -2.2)
    fiber_noise = add_node(nt, "ShaderNodeTexNoise", 10, -2.2)
    fiber_noise.inputs["Scale"].default_value = s.fiber_scale
    fiber_noise.inputs["Detail"].default_value = 6.0
    fiber_noise.inputs["Roughness"].default_value = 0.9
    nt.links.new(seeded_fiber, fiber_noise.inputs["Vector"])

    fiber_contrast = add_node(nt, "ShaderNodeValToRGB", 11, -2.2)
    fiber_contrast.label = "Fiber Contrast"
    fiber_contrast.color_ramp.elements[0].position = 0.441
    fiber_contrast.color_ramp.elements[0].color = hex_color("#000000")
    fiber_contrast.color_ramp.elements[1].position = 0.609
    fiber_contrast.color_ramp.elements[1].color = hex_color("#FFFFFF")
    nt.links.new(fiber_noise.outputs["Factor"], fiber_contrast.inputs["Factor"])

    # Linear Light shifts the profile → a fiber takes the color of a neighboring part of the year.
    grain = add_node(nt, "ShaderNodeMixRGB", 24.8, -0.6)
    grain.blend_type = 'LINEAR_LIGHT'
    grain.use_clamp = True
    grain.inputs["Factor"].default_value = s.fiber_strength
    nt.links.new(profile.outputs["Color"], grain.inputs["Color1"])
    nt.links.new(fiber_contrast.outputs["Color"], grain.inputs["Color2"])

    return profile.outputs["Color"], grain.outputs["Color"]


# -----------------------------------------------------------------------------
#  5. Color: wood color × random per year
# -----------------------------------------------------------------------------

def shifted(rgb, dL, da, db):
    """Linear RGB color moved in L*a*b*."""
    lab = linear_to_lab(rgb[:3])
    return (*lab_to_linear((lab[0] + dL, lab[1] + da, lab[2] + db)), 1.0)


def build_color(nt, grain, t, masks, s):
    # Knot colors come from the latewood color of the preset, so they fit every species.
    # Live knot: a bit darker and redder. Dead knot: the wood is multiplied by a dark warm tint,
    # so its own rings stay visible. Bark ring: very dark.
    DEAD_TINT = (0.42, 0.33, 0.25, 1.0)

    wood_color = add_node(nt, "ShaderNodeValToRGB", 25.7, 0)
    wood_color.label = "Wood Color"
    elements = wood_color.color_ramp.elements
    elements[0].position = 0.0
    elements[0].color = finished(s.color_light, s.finish)
    elements[1].position = 1.0
    elements[1].color = finished(s.color_dark, s.finish)
    mid = elements.new(0.167)
    mid.color = finished(s.color_mid, s.finish)
    nt.links.new(grain, wood_color.inputs["Factor"])

    # Year random: Floor(t) = year number → White Noise = one random number for the whole year.
    year_index = m(nt, 'FLOOR', t, None, 22.8, 0.7, "Year Index")

    year_random = add_node(nt, "ShaderNodeTexWhiteNoise", 23.6, 0.8)
    year_random.noise_dimensions = '1D'
    nt.links.new(year_index, year_random.inputs["W"])

    year_darkening = add_node(nt, "ShaderNodeMapRange", 24.8, 0.8)     # 0..1 → (1 - variation)..1
    year_darkening.clamp = True
    year_darkening.inputs["To Min"].default_value = 1.0 - s.year_variation
    year_darkening.inputs["To Max"].default_value = 1.0
    nt.links.new(year_random.outputs["Value"], year_darkening.inputs["Value"])

    color = add_node(nt, "ShaderNodeMixRGB", 26.8, 0)
    color.blend_type = 'MULTIPLY'
    color.inputs["Factor"].default_value = 1.0
    nt.links.new(wood_color.outputs["Color"], color.inputs["Color1"])
    nt.links.new(year_darkening.outputs["Result"], color.inputs["Color2"])

    # Knots: knot color → darker dead knot → dark outline (each one over the previous).
    mask_knot, mask_dead, mask_outline = masks
    knot_color = finished(shifted(s.color_dark, -8.0, 4.0, 2.0), s.finish)
    outline_color = finished(shifted(s.color_dark, -48.0, 2.0, -4.0), s.finish)
    out = mix_color(nt, color.outputs["Color"], knot_color, mask_knot, 27.7, 0, "knot color")
    # Tint = inside of the knot (sharp, mask_knot is 0.175 on its border) × how dead it is (soft).
    inside = map_range(nt, mask_knot, 0.175, 0.25, 0.0, 1.0, 26.8, 0.4, "knot inside")
    safe_knot = m(nt, 'MAXIMUM', mask_knot, 0.001, 26.8, 0.8)
    deadness = m(nt, 'DIVIDE', mask_dead, safe_knot, 26.8, 1.0, "deadness")
    dead_factor = m(nt, 'MULTIPLY', inside, deadness, 27.2, 0.6, "dead factor")
    dead = mix_color(nt, out, DEAD_TINT, dead_factor, 27.7, 0.6, "dead color")
    dead.node.blend_type = 'MULTIPLY'
    out = mix_color(nt, dead, outline_color, mask_outline, 27.7, 1.2, "outline color")
    return out


# -----------------------------------------------------------------------------
#  6. Surface: roughness and bump from the year profile → Principled → output
# -----------------------------------------------------------------------------

def build_surface(nt, color, profile, masks, s):
    KNOT_ROUGHNESS = 0.25

    roughness = add_node(nt, "ShaderNodeMapRange", 25.7, 1.0)
    roughness.clamp = True
    finish = FINISHES[s.finish]
    roughness.inputs["To Min"].default_value = s.roughness_light * finish["roughness"]
    roughness.inputs["To Max"].default_value = s.roughness_dark * finish["roughness"]
    nt.links.new(profile, roughness.inputs["Value"])

    bump = add_node(nt, "ShaderNodeBump", 25.7, 1.8)
    bump.invert = True
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = s.bump_distance
    nt.links.new(profile, bump.inputs["Height"])

    principled = add_node(nt, "ShaderNodeBsdfPrincipled", 28.6, 0)
    nt.links.new(color, principled.inputs["Base Color"])
    # Knot is smoother: roughness + (KNOT_ROUGHNESS − roughness) · mask_knot
    mask_knot = masks[0]
    toward_knot = m(nt, 'SUBTRACT', KNOT_ROUGHNESS, roughness.outputs["Result"], 26.8, 1.0)
    shift = m(nt, 'MULTIPLY', toward_knot, mask_knot, 26.8, 1.5)
    knot_roughness = m(nt, 'ADD', roughness.outputs["Result"], shift, 27.7, 1.8, "roughness")
    nt.links.new(knot_roughness, principled.inputs["Roughness"])
    nt.links.new(bump.outputs["Normal"], principled.inputs["Normal"])

    # Lacquer = thin clear glossy layer on top. Its normal stays smooth (no bump link).
    principled.inputs["Coat Weight"].default_value = finish["coat"]
    principled.inputs["Coat Roughness"].default_value = 0.05

    output = add_node(nt, "ShaderNodeOutputMaterial", 29.8, 0)
    nt.links.new(principled.outputs["BSDF"], output.inputs["Surface"])


# -----------------------------------------------------------------------------
#  Material assembly
# -----------------------------------------------------------------------------

def build_material(name, s):
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = material.node_tree
    nt.nodes.clear()

    pos = build_coordinates(nt, s)
    t_stem = build_time_field(nt, pos, s)

    knots = generate_knots(s)
    result = build_knots(nt, pos, t_stem, knots, s.density, name)
    t_hard, offset, masks = merge_knots(nt, t_stem, result)
    t_min = m(nt, 'MINIMUM', t_stem, t_hard, 21.2, 0.3)
    t = m(nt, 'ADD', t_min, offset, 22, 0.3, "t")

    profile, grain = build_rings(nt, pos, t, s)
    color = build_color(nt, grain, t, masks, s)
    build_surface(nt, color, profile, masks, s)

    return material