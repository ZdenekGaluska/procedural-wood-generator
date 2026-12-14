"""Procedural wood: Blender addon (UI, parameters, presets).

Operator "Create Wood" (N panel → Wood) builds the material on the active object.
All parameters are in WoodProps: shown in the F9 panel and stored on the material (material.wood),
so the material can be rebuilt later with the same settings.
"""
import bpy

from .data import FINISHES, RING_PROFILES, PRESETS
from .nodes import build_material, hex_color

bl_info = {
    "name": "Procedural Wood",
    "author": "Zdeněk Galuška",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > Wood",
    "description": "Procedural wood material (annual rings, knots, species presets)",
    "category": "Material",
}


# -----------------------------------------------------------------------------
#  Parameters: one definition for the operator (F9) and for storage on the material
# -----------------------------------------------------------------------------

class WoodProps:
    # Annual rings
    spacing_seed: bpy.props.IntProperty(name="Spacing Seed", default = 0, min = 0)
    density: bpy.props.FloatProperty(name="Ring Density", default=30.1, min=1.0)
    spacing_scale: bpy.props.FloatProperty(name="Spacing Scale", default=6.0, min=0.0, soft_max=10.0)
    spacing_strength: bpy.props.FloatProperty(name="Spacing Irregularity", default=3.0, min=0.0, soft_max=6.0)
    year_variation: bpy.props.FloatProperty(name="Year Variation", default=0.25, min=0.0, max=1.0)
    ring_profile: bpy.props.EnumProperty(name="Ring Profile", default="MEDIUM",
                                         items=[(key, key.title(), "") for key in RING_PROFILES])
    latewood: bpy.props.FloatProperty(name="Latewood Share", default=0.289, min=0.05, max=0.6,
                                      subtype='FACTOR')

    # Shape
    lobe_seed: bpy.props.IntProperty(name="Lobe Seed", default = 0, min = 0)
    lobe_strength: bpy.props.FloatProperty(name="Lobe Strength", default=0.35, min=0.0, max=1.0)
    lobe_scale: bpy.props.FloatProperty(name="Lobe Scale", default=1.0, min=0.1, soft_max=10.0)
    lobe_roughness: bpy.props.FloatProperty(name="Lobe Roughness", default=0.5, min=0.0, max=1.0)
    center_location_x: bpy.props.FloatProperty(name="Center Location X", default=0.0)
    center_location_y: bpy.props.FloatProperty(name="Center Location Y", default=0.0)
    tilt_x: bpy.props.FloatProperty(name="Tilt X", default=3.0, soft_min=-30.0, soft_max=30.0)
    tilt_y: bpy.props.FloatProperty(name="Tilt Y", default=0.0, soft_min=-30.0, soft_max=30.0)

    # Fibers
    fiber_seed: bpy.props.IntProperty(name="Fiber Seed", default = 0, min = 0)
    fiber_scale: bpy.props.FloatProperty(name="Fiber Scale", default=50.0, min=1.0, soft_max=200.0)
    fiber_strength: bpy.props.FloatProperty(name="Fiber Strength", default=0.2, min=0.0, max=1.0)

    # Colors (hex as in the Blender UI)
    color_light: bpy.props.FloatVectorProperty(name="Color Light", subtype='COLOR', size=3, min=0.0, max=1.0, default=(0.745, 0.381, 0.095),)
    color_mid: bpy.props.FloatVectorProperty(name="Color Mid", subtype='COLOR', size=3, min=0.0, max=1.0,default=(0.665, 0.413, 0.067),)
    color_dark: bpy.props.FloatVectorProperty(name="Color Dark", subtype='COLOR', size=3, min=0.0, max=1.0,default=(0.314, 0.147, 0.042),)

    # Surface
    # Earlywood is more porous → rougher than the dense latewood.
    roughness_light: bpy.props.FloatProperty(name="Roughness Light", default=0.6, min=0.0, max=1.0)
    roughness_dark: bpy.props.FloatProperty(name="Roughness Dark", default=0.45, min=0.0, max=1.0)
    finish: bpy.props.EnumProperty(name="Finish", default="RAW",
                                   items=[(key, key.title(), "") for key in FINISHES])
    bump_distance: bpy.props.FloatProperty(name="Bump Distance", default=0.002, min=0.0, soft_max=0.02,
                                           subtype='DISTANCE')

    # Knots
    knot_count: bpy.props.IntProperty(name="Knot Count", default=0, min=0, max=20)
    knot_seed: bpy.props.IntProperty(name="Knot Seed", default=0, min=0)
    knot_height_min: bpy.props.FloatProperty(name="Knot Height Min", default=-0.2, soft_min=-5.0, soft_max=5.0)
    knot_height_max: bpy.props.FloatProperty(name="Knot Height Max", default=0.8, soft_min=-5.0, soft_max=5.0)
    knot_tilt_min: bpy.props.FloatProperty(name="Knot Tilt Min", default=20.0, soft_min=0.0, soft_max=90.0)
    knot_tilt_max: bpy.props.FloatProperty(name="Knot Tilt Max", default=30.0, soft_min=0.0, soft_max=90.0)
    knot_length_min: bpy.props.FloatProperty(name="Knot Length Min", default=0.9, soft_min=0.1, soft_max=5.0)
    knot_length_max: bpy.props.FloatProperty(name="Knot Length Max", default=1.5, soft_min=0.1, soft_max=5.0)
    knot_death_min: bpy.props.FloatProperty(name="Knot Death Min", default=10.0, soft_min=0.0, soft_max=100.0)
    knot_death_max: bpy.props.FloatProperty(name="Knot Death Max", default=30.0, soft_min=0.0, soft_max=100.0)
    knot_ratio_min: bpy.props.FloatProperty(name="Knot Ratio Min", default=80.0, soft_min=10.0, soft_max=200.0)
    knot_ratio_max: bpy.props.FloatProperty(name="Knot Ratio Max", default=120.0, soft_min=10.0, soft_max=200.0)



# -----------------------------------------------------------------------------
#  Presets (data in data.PRESETS)
# -----------------------------------------------------------------------------

PRESET_KEEP = {"finish", "spacing_seed", "lobe_seed", "fiber_seed", "knot_seed"}

PRESET_ITEMS = [("CUSTOM", "Custom", "Keep current values")] + [
    (key, key.replace("_", " ").title(), "") for key in PRESETS
]


def apply_preset(self, context):
    values = PRESETS.get(self.preset)
    if values is None:          # CUSTOM → change nothing
        return
    # Start from the defaults, so nothing stays from the previous preset
    # Seeds and the finish are kept: they are not part of the species/site.
    for name, prop in WoodProps.__annotations__.items():
        if name not in PRESET_KEEP:
            setattr(self, name, prop.keywords["default"])
    for name, value in values.items():
        if name.startswith("color_"):
            value = hex_color(value)[:3]      # hex → linear RGB, without alpha
        setattr(self, name, value)


def copy_settings(source, target):
    for name in WoodProps.__annotations__:
        setattr(target, name, getattr(source, name))


class WoodSettings(WoodProps, bpy.types.PropertyGroup):
    pass


class WOOD_OT_create(WoodProps, bpy.types.Operator):
    bl_idname = "material.wood_create"
    bl_label = "Create Wood"
    bl_options = {'REGISTER', 'UNDO'}

    mat_name: bpy.props.StringProperty(name="Name", default="ProcWood")
    # On the operator only (not in WoodProps) → not stored on the material, invoke doesn't overwrite it.
    preset: bpy.props.EnumProperty(name="Preset", items=PRESET_ITEMS, update=apply_preset)

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == 'MESH'

    def invoke(self, context, event):
        material = bpy.data.materials.get(self.mat_name)
        if material is not None:
            copy_settings(material.wood, self)
        return self.execute(context)

    def execute(self, context):
        material = build_material(self.mat_name, self)

        slots = context.active_object.data.materials
        if slots:
            slots[0] = material
        else:
            slots.append(material)

        copy_settings(self, material.wood)
        return {'FINISHED'}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False

        def pair(parent, label, a, b, text_a="", text_b="", alert=False):
            """Label on the left (like property split), two fields side by side on the right."""
            split = parent.split(factor=0.4)
            left = split.row()
            left.alignment = 'RIGHT'
            left.label(text=label)
            right = split.row(align=True)
            right.use_property_split = False
            right.alert = alert 
            right.prop(self, a, text=text_a)
            right.prop(self, b, text=text_b)
            return right

        layout.prop(self, "mat_name")
        layout.prop(self, "preset")
        layout.prop(self, "finish")

        # Colors
        box = layout.box()
        box.label(text="Colors", icon='COLOR')
        col = box.column()
        col.prop(self, "color_light", text="Light")
        col.prop(self, "color_mid", text="Mid")
        col.prop(self, "color_dark", text="Dark")

        # Annual rings
        box = layout.box()
        box.label(text="Annual Rings", icon='TEXTURE')
        box.prop(self, "ring_profile", text="Profile")
        box.prop(self, "latewood", text="Latewood")
        col = box.column(align=True)
        col.prop(self, "spacing_seed", text="Seed")
        col.prop(self, "density", text="Density")
        col.prop(self, "spacing_scale", text="Spacing Scale")
        col.prop(self, "spacing_strength", text="Irregularity")
        col.prop(self, "year_variation", text="Year Variation")

        # Knots
        box = layout.box()
        box.label(text="Knots", icon='PARTICLE_DATA')
        col = box.column(align=True)
        col.prop(self, "knot_count", text="Count")
        col.prop(self, "knot_seed", text="Seed")

        ranges = box.column(align=True)
        ranges.enabled = self.knot_count > 0
        head = ranges.split(factor=0.4)
        head.label(text="")
        cols = head.row()
        cols.label(text="Min")
        cols.label(text="Max")
        for name, label in (("height", "Height"), ("tilt", "Tilt"), ("length", "Length"),
                            ("death", "Death Year"), ("ratio", "Ring Ratio")):
            lo, hi = f"knot_{name}_min", f"knot_{name}_max"
            row = pair(ranges, label, lo, hi)

        # Trunk shape
        box = layout.box()
        box.label(text="Trunk Shape", icon='MOD_SIMPLEDEFORM')
        col = box.column(align=True)
        col.prop(self, "lobe_seed", text="Seed")
        col.prop(self, "lobe_strength", text="Lobe Strength")
        col.prop(self, "lobe_scale", text="Lobe Scale")
        col.prop(self, "lobe_roughness", text="Lobe Roughness")
        pair(box, "Center Location", "center_location_x", "center_location_y", "X", "Y")
        pair(box, "Axis Tilt", "tilt_x", "tilt_y", "X", "Y")

        # Fibers
        box = layout.box()
        box.label(text="Fibers", icon='STRANDS')
        col = box.column(align=True)
        col.prop(self, "fiber_seed", text="Seed")
        col.prop(self, "fiber_scale", text="Scale")
        col.prop(self, "fiber_strength", text="Strength")

        # Surface
        box = layout.box()
        box.label(text="Surface", icon='MATERIAL')
        pair(box, "Roughness", "roughness_light", "roughness_dark", "Light", "Dark")
        box.prop(self, "bump_distance", text="Bump Distance")


class WOOD_PT_panel(bpy.types.Panel):
    bl_label = "Procedural Wood"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Wood"

    def draw(self, context):
        layout = self.layout
        layout.prop(context.scene, "wood_mat_name")
        operator = layout.operator("material.wood_create")
        operator.mat_name = context.scene.wood_mat_name


classes = (WoodSettings, WOOD_OT_create, WOOD_PT_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Material.wood = bpy.props.PointerProperty(type=WoodSettings)
    bpy.types.Scene.wood_mat_name = bpy.props.StringProperty(name="Name", default="ProcWood")


def unregister():
    del bpy.types.Material.wood
    del bpy.types.Scene.wood_mat_name
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)