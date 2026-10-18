# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTIBILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

bl_info = {
    "name": "Procedural_wood_material",
    "author": "Zdenek Galuska",
    "description": "",
    "blender": (2, 80, 0),
    "version": (0, 0, 1),
    "location": "",
    "warning": "",
    "category": "Generic",
}

import bpy
import math

STEP_X = 200
STEP_Y = 300


def add_node(nt: bpy.types.ShaderNodeTree, node_type: str, col: int, row: int = 0):
    n = nt.nodes.new(node_type)
    n.location = (col * STEP_X, -row * STEP_Y)
    return n


def build_material(name: str, s):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()

    t, P = build_peachey(nt, s)

    rings = build_rings(nt, t)

    ramp = add_node(nt, "ShaderNodeValToRGB", 3)
    nt.links.new(rings, ramp.inputs["Factor"])
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.10, 0.04, 0.02, 1)
    cr.elements[1].position = 0.271
    cr.elements[1].color = (0.45, 0.20, 0.08, 1)

    principled = add_node(nt, "ShaderNodeBsdfPrincipled", 4)
    nt.links.new(ramp.outputs["Color"], principled.inputs["Base Color"])

    output = add_node(nt, "ShaderNodeOutputMaterial", 6)
    nt.links.new(principled.outputs["BSDF"], output.inputs["Surface"])

    return mat

def build_peachey(nt, s):
    tc = add_node(nt, "ShaderNodeTexCoord", -11)
    P = tc.outputs["Object"]

    A = add_lobe_distortion(nt, P)

    mapping = add_node(nt, "ShaderNodeMapping", -6)
    mapping.inputs["Rotation"].default_value = (math.radians(6), math.radians(6), 0)
    nt.links.new(A, mapping.inputs["Vector"])    

    sep = add_node(nt, "ShaderNodeSeparateXYZ", -5)
    nt.links.new(mapping.outputs["Vector"], sep.inputs["Vector"])

    com = add_node(nt, "ShaderNodeCombineXYZ", -4)
    nt.links.new(sep.outputs["X"], com.inputs["X"])
    nt.links.new(sep.outputs["Y"], com.inputs["Y"])

    length = add_node(nt, "ShaderNodeVectorMath", -3)
    length.operation = 'LENGTH'
    nt.links.new(com.outputs["Vector"], length.inputs[0])

    multiply = add_node(nt, "ShaderNodeMath", -1)
    multiply.operation = 'MULTIPLY'
    nt.links.new(length.outputs["Value"], multiply.inputs[0])
    multiply.inputs[1].default_value = s.density

    t = add_spacing_noise(nt, length.outputs["Value"], multiply.outputs["Value"])
    return t, P

def add_lobe_distortion(nt, P):
    multiply = add_node(nt, "ShaderNodeVectorMath", -10, -1)
    multiply.operation = "MULTIPLY"
    multiply.inputs[1].default_value = (1, 1, 0.25)
    nt.links.new(P, multiply.inputs[0])

    noise = add_node(nt, "ShaderNodeTexNoise", -9, -1)
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Distortion"].default_value = 0.2
    noise.inputs["Roughness"].default_value = 0.2
    nt.links.new(multiply.outputs["Vector"], noise.inputs["Vector"])

    subtract = add_node(nt, "ShaderNodeVectorMath", -8, -1)
    subtract.operation = "SUBTRACT"
    subtract.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(noise.outputs["Color"], subtract.inputs[0])

    scale = add_node(nt, "ShaderNodeVectorMath", -7, -1)
    scale.operation = "SCALE"
    scale.inputs["Scale"].default_value = 0.35
    nt.links.new(subtract.outputs["Vector"], scale.inputs[0])

    add = add_node(nt, "ShaderNodeVectorMath", -7)
    add.operation = "ADD"
    nt.links.new(scale.outputs[0], add.inputs[0])
    nt.links.new(P, add.inputs[1])
    return add.outputs["Vector"]

def build_rings(nt, t):
    voronoi = add_node(nt, "ShaderNodeTexVoronoi", 2)
    voronoi.voronoi_dimensions = "1D"
    voronoi.inputs["Scale"].default_value = 1
    voronoi.inputs["Randomness"].default_value = 0.829
    nt.links.new(t, voronoi.inputs["W"])

    diff = add_node(nt, "ShaderNodeMath", 3)
    diff.operation = 'SUBTRACT'
    nt.links.new(t, diff.inputs[0])
    nt.links.new(voronoi.outputs["W"], diff.inputs[1])

    shift = add_node(nt, "ShaderNodeMath", 4)
    shift.operation = 'ADD'
    shift.inputs[1].default_value = 0.5
    nt.links.new(diff.outputs["Value"], shift.inputs[0])
    return shift.outputs["Value"]

def add_spacing_noise(nt, r, t):
    noise = add_node(nt, "ShaderNodeTexNoise", -2, -1)
    noise.noise_dimensions = "1D"
    noise.inputs["Scale"].default_value = 2.5
    noise.inputs["Detail"].default_value = 0
    nt.links.new(r, noise.inputs["W"])

    substract = add_node(nt, "ShaderNodeMath", -1, -1)
    substract.operation = "SUBTRACT"
    substract.inputs[1].default_value = 0.5
    nt.links.new(noise.outputs["Factor"], substract.inputs[0])

    multiply = add_node(nt, "ShaderNodeMath", 0, -1)
    multiply.operation = "MULTIPLY"
    multiply.inputs[1].default_value = 1.5
    nt.links.new(substract.outputs["Value"], multiply.inputs[0])

    add = add_node(nt, "ShaderNodeMath", 1, -1)
    add.operation ="ADD"
    nt.links.new(multiply.outputs["Value"], add.inputs[0])
    nt.links.new(t, add.inputs[1])
    return add.outputs["Value"]





class WoodSettings(bpy.types.PropertyGroup):
    density: bpy.props.FloatProperty(name="Ring Density", default=31.4, min=1.0)

class WOOD_OT_create(bpy.types.Operator):
    bl_idname = "material.wood_create"
    bl_label = "Create Wood"
    bl_options = {'REGISTER', 'UNDO'}

    mat_name: bpy.props.StringProperty(name="Name", default="ProcWood")
    density: bpy.props.FloatProperty(name="Ring Density", default=31.4, min=1.0)

    def execute(self, context):
        mat = build_material(self.mat_name, self)
        obj = context.active_object
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)
        return {'FINISHED'}

class WOOD_PT_panel(bpy.types.Panel):
    bl_label = "Procedural Wood"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Wood"

    def draw(self, context):
        layout = self.layout
        layout.prop(context.scene, "wood_mat_name")
        op = layout.operator("material.wood_create")
        op.mat_name = context.scene.wood_mat_name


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