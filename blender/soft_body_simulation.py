import bpy
import math

frame_start = 1
frame_end = 180
fps = 30
softness_percent = 50  # 0 = rigid-ish, 100 = very soft


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def set_scene_timing():
    scene = bpy.context.scene
    scene.frame_start = frame_start
    scene.frame_end = frame_end
    scene.render.fps = fps


def create_material(name, base_color=(1, 1, 1, 1), metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def create_hex_pedestal():
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=2.4, depth=1.2, location=(0, 0, -0.6))
    pedestal = bpy.context.active_object
    pedestal.name = "Pedestal"

    concrete = create_material(
        "Concrete",
        base_color=(0.65, 0.65, 0.65, 1.0),
        metallic=0.0,
        roughness=0.75,
    )
    pedestal.data.materials.append(concrete)

    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=2.45, depth=0.06, location=(0, 0, 0.03))
    trim = bpy.context.active_object
    trim.name = "Pedestal_Trim"

    gold = create_material(
        "Gold",
        base_color=(0.9, 0.75, 0.2, 1.0),
        metallic=1.0,
        roughness=0.25,
    )
    trim.data.materials.append(gold)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.35, depth=0.08, location=(-0.8, -0.5, 0.05))
    hole_trim = bpy.context.active_object
    hole_trim.name = "Hole_Trim"
    hole_trim.data.materials.append(gold)


def create_slide():
    bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0.4))
    curve = bpy.context.active_object
    curve.name = "Slide_Path"
    curve.data.dimensions = "3D"

    points = curve.data.splines[0].bezier_points
    points[0].co = (-0.4, 0.6, 1.6)
    points[0].handle_left = (-0.6, 0.8, 1.8)
    points[0].handle_right = (-0.3, 0.5, 1.4)
    points[1].co = (0.5, -0.2, 0.4)
    points[1].handle_left = (0.2, -0.1, 0.7)
    points[1].handle_right = (0.7, -0.3, 0.2)

    curve.data.bevel_depth = 0.28
    curve.data.bevel_resolution = 6
    curve.data.fill_mode = "FULL"

    bpy.ops.object.convert(target="MESH")
    slide = bpy.context.active_object
    slide.name = "Slide"

    slide_mat = create_material(
        "Slide_Material",
        base_color=(0.7, 0.7, 0.72, 1.0),
        metallic=0.1,
        roughness=0.45,
    )
    slide.data.materials.append(slide_mat)

    bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=1.0, location=(0.35, 0.1, 0.5))
    support1 = bpy.context.active_object
    support1.name = "Support_1"
    support1.rotation_euler[1] = math.radians(90)
    support1.data.materials.append(create_material("Support_Gold", (0.9, 0.75, 0.2, 1.0), 1.0, 0.2))

    bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=1.1, location=(0.05, -0.1, 0.7))
    support2 = bpy.context.active_object
    support2.name = "Support_2"
    support2.rotation_euler[1] = math.radians(90)
    support2.data.materials.append(support1.data.materials[0])


def create_soft_body():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(-0.45, 0.7, 1.35))
    soft_body = bpy.context.active_object
    soft_body.name = "SoftBody_Capsule"
    soft_body.scale = (1.6, 0.9, 0.9)
    bpy.ops.object.transform_apply(scale=True)

    gold = create_material(
        "Capsule_Gold",
        base_color=(0.95, 0.8, 0.25, 1.0),
        metallic=1.0,
        roughness=0.15,
    )
    soft_body.data.materials.append(gold)

    bpy.ops.object.modifier_add(type="SOFT_BODY")
    soft_settings = soft_body.soft_body.settings
    soft_settings.mass = 0.6
    soft_settings.friction = 8.0
    soft_settings.use_self_collision = True
    soft_settings.self_collision_quality = 4

    softness = softness_percent / 100.0
    soft_settings.goal_default = 1.0 - softness
    soft_settings.goal_spring = 0.35 + (0.5 * softness)
    soft_settings.goal_friction = 5.0

    soft_settings.pull = 0.15 + (0.4 * softness)
    soft_settings.push = 0.15 + (0.4 * softness)
    soft_settings.bend = 0.02 + (0.3 * softness)

    bpy.ops.rigidbody.object_add()
    soft_body.rigid_body.type = "ACTIVE"
    soft_body.rigid_body.mass = 0.6
    soft_body.rigid_body.collision_shape = "SPHERE"
    soft_body.rigid_body.friction = 0.6
    soft_body.rigid_body.use_margin = True
    soft_body.rigid_body.collision_margin = 0.02


def set_collision(obj_name):
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        return
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_add(type="COLLISION")


def create_lighting():
    bpy.ops.object.light_add(type="AREA", location=(2.5, -2.5, 3.0))
    key = bpy.context.active_object
    key.data.energy = 800
    key.data.size = 2.0

    bpy.ops.object.light_add(type="AREA", location=(-2.0, 2.0, 2.5))
    fill = bpy.context.active_object
    fill.data.energy = 400
    fill.data.size = 1.6

    bpy.ops.object.light_add(type="POINT", location=(0, 0, 3.5))
    rim = bpy.context.active_object
    rim.data.energy = 200


def create_camera():
    bpy.ops.object.camera_add(location=(4.5, -3.6, 2.6), rotation=(math.radians(65), 0, math.radians(45)))
    cam = bpy.context.active_object
    cam.data.lens = 50
    bpy.context.scene.camera = cam


def set_world():
    world = bpy.context.scene.world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    bg = nodes.get("Background")
    bg.inputs["Color"].default_value = (0.92, 0.9, 0.86, 1.0)
    bg.inputs["Strength"].default_value = 1.1


def main():
    clear_scene()
    set_scene_timing()
    set_world()
    create_hex_pedestal()
    create_slide()
    create_soft_body()
    create_lighting()
    create_camera()
    set_collision("Pedestal")
    set_collision("Pedestal_Trim")
    set_collision("Hole_Trim")
    set_collision("Slide")


if __name__ == "__main__":
    main()
