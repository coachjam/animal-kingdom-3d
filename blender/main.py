
import bpy
import math
import os
from mathutils import Vector

# ======================================
# ANIMAL KINGDOM - PROJECT 001
# ======================================

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Materials
def material(name, color, roughness=0.8):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.roughness = roughness
    return mat

grass = material("Savannah Grass", (0.35, 0.43, 0.13))
gold = material("Lion Gold", (0.85, 0.48, 0.12))
mane = material("Lion Mane", (0.27, 0.10, 0.035))
dark = material("Dark Details", (0.045, 0.025, 0.015))
tree_mat = material("Acacia Green", (0.12, 0.25, 0.07))
wood = material("Tree Trunk", (0.24, 0.12, 0.055))

# Object helpers
def sphere(name, location, scale, mat, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=2,
        radius=1,
        location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)

    if parent:
        obj.parent = parent

    return obj


def cylinder(name, location, radius, depth, mat, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8,
        radius=radius,
        depth=depth,
        location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)

    if parent:
        obj.parent = parent

    return obj


# ======================================
# LANDSCAPE
# ======================================

bpy.ops.mesh.primitive_plane_add(size=200)
ground = bpy.context.object
ground.name = "African Savannah"
ground.data.materials.append(grass)

# Distant hills
for x, y, size in [
    (-12, 15, 7),
    (5, 20, 9),
    (18, 14, 6)
]:
    sphere(
        "Savannah Hill",
        (x, y, -1),
        (size, size * 0.7, size * 0.35),
        grass
    )


# ======================================
# ACACIA TREES
# ======================================

def create_tree(x, y, size=1):

    trunk = cylinder(
        "Acacia Trunk",
        (x, y, size * 1.5),
        0.18 * size,
        3 * size,
        wood
    )

    sphere(
        "Acacia Canopy",
        (x, y, 3.2 * size),
        (1.7 * size, 1.2 * size, 0.35 * size),
        tree_mat
    )

    return trunk


create_tree(-6, 3, 1.2)
create_tree(6, 5, 0.9)
create_tree(9, 12, 1.4)
create_tree(-10, 13, 1.5)


# ======================================
# LION MODEL
# ======================================

lion = bpy.data.objects.new("Lion Animation Root", None)
bpy.context.collection.objects.link(lion)

# Body
sphere(
    "Lion Body",
    (0, 0, 1.2),
    (1.15, 0.48, 0.55),
    gold, lion
)

# Mane
sphere(
    "Lion Mane",
    (0.85, 0, 1.65),
    (0.65, 0.62, 0.72),
    mane, lion
)

# Head
sphere(
    "Lion Head",
    (1.15, -0.02, 1.8),
    (0.4, 0.4, 0.42),
    gold, lion
)

# Muzzle
sphere(
    "Lion Muzzle",
    (1.48, -0.04, 1.65),
    (0.22, 0.27, 0.19),
    gold, lion
)

# Nose
sphere(
    "Lion Nose",
    (1.65, -0.04, 1.78),
    (0.10, 0.13, 0.09),
    dark, lion
)

# Eyes
for y in [-0.28, 0.28]:
    sphere(
        "Lion Eye",
        (1.37, y, 1.92),
        (0.055, 0.045, 0.055),
        dark, lion
    )

# Ears
for y in [-0.38, 0.38]:
    sphere(
        "Lion Ear",
        (0.98, y, 2.08),
        (0.15, 0.12, 0.16),
        mane, lion
    )

# Four legs
for x in [-0.7, 0.7]:
    for y in [-0.3, 0.3]:
        cylinder(
            "Lion Leg",
            (x, y, 0.65),
            0.14,
            0.85,
            gold,
            lion
        )

# Tail
tail = cylinder(
    "Lion Tail",
    (-1.15, 0, 1.3),
    0.07,
    0.9,
    gold,
    lion
)

tail.rotation_euler[1] = math.radians(65)

sphere(
    "Tail Tip",
    (-1.53, 0, 0.95),
    (0.15, 0.13, 0.23),
    dark, lion
)


# ======================================
# ANIMATION
# ======================================

lion.location.x = -3
lion.keyframe_insert(
    data_path="location",
    frame=1
)

lion.location.x = 3
lion.keyframe_insert(
    data_path="location",
    frame=120
)

# Linear movement for prototype
if lion.animation_data and lion.animation_data.action:
    for fc in lion.animation_data.action.fcurves:
        for key in fc.keyframe_points:
            key.interpolation = "LINEAR"


# ======================================
# CAMERA
# ======================================

bpy.ops.object.camera_add(
    location=(9, -17, 8)
)

camera = bpy.context.object
camera.name = "Cinematic Camera"

target = Vector((0, 3, 1))
direction = target - camera.location

camera.rotation_euler = direction.to_track_quat(
    "-Z", "Y"
).to_euler()

camera.data.lens = 40
bpy.context.scene.camera = camera


# ======================================
# LIGHTING
# ======================================

bpy.ops.object.light_add(
    type="SUN",
    location=(0, 0, 10)
)

sun = bpy.context.object
sun.data.energy = 3
sun.rotation_euler = (
    math.radians(25),
    math.radians(-20),
    math.radians(-30)
)

# World background
world = bpy.context.scene.world
world.color = (0.25, 0.25, 0.25)


# ======================================
# RENDER SETTINGS
# ======================================

scene = bpy.context.scene

engines = bpy.types.RenderSettings.bl_rna.properties[
    "engine"
].enum_items

engine_names = [item.identifier for item in engines]

if "BLENDER_EEVEE_NEXT" in engine_names:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
elif "BLENDER_EEVEE" in engine_names:
    scene.render.engine = "BLENDER_EEVEE"

scene.frame_start = 1
scene.frame_end = 120
scene.render.fps = 24

scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100

scene.render.image_settings.file_format = "PNG"


# ======================================
# RENDER AND SAVE FRAMES
# ======================================

import glob

# Find project root from this Python file
ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

frame_dir = os.path.join(
    ROOT, "renders", "frames"
)

os.makedirs(frame_dir, exist_ok=True)

# Configure output
scene.render.filepath = os.path.join(
    frame_dir, "frame_"
)

scene.render.image_settings.file_format = "PNG"
scene.render.use_file_extension = True

print("PROJECT ROOT:", ROOT, flush=True)
print("FRAME DIRECTORY:", frame_dir, flush=True)
print("STARTING ANIMATION RENDER...", flush=True)

# Render animation
bpy.ops.render.render(animation=True)

# Verify output
frames = glob.glob(
    os.path.join(frame_dir, "frame_*.png")
)

print("FRAMES GENERATED:", len(frames), flush=True)

if len(frames) == 0:
    raise RuntimeError(
        "Blender finished without generating PNG frames."
    )

print("ANIMAL KINGDOM RENDER COMPLETE", flush=True)

