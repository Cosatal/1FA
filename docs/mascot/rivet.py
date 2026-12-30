# Rivet, the 1FA mascot: robot pig aviator modelled and rendered with Blender (Cycles).
# Run: bvenv/bin/python rivet.py <out.png> [samples] [size]
import sys, math
import bpy, bmesh
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else "rivet.png"
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 96
SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
VIEW = sys.argv[4] if len(sys.argv) > 4 else "front"
POSE = sys.argv[5] if len(sys.argv) > 5 else "wave"  # wave | fly | peek

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- materials ----------
def mat(name, color, rough=0.4, metal=0.0, coat=0.0, emit=None, emit_strength=0.0, sss=0.0, transmission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.2, 0.1, 0.1)
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m

def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

M_METAL = mat("metal", srgb("#26262e"), rough=0.25, metal=0.6, coat=1.0)
M_EAR = mat("ear", srgb("#1d1d24"), rough=0.3, metal=0.6, coat=1.0)
M_PINK = mat("pink", srgb("#ff4a4f"), rough=0.3, coat=0.6, sss=0.1)
M_NOSTRIL = mat("nostril", srgb("#14080a"), rough=0.5)
M_LEATHER = mat("leather", srgb("#b3161c"), rough=0.5, coat=0.3)
M_STRAP = mat("strap", srgb("#4a2814"), rough=0.6)
M_GOLD = mat("gold", srgb("#d8dbe2"), rough=0.15, metal=1.0)
M_LENS = mat("lens", srgb("#ff6a6e"), rough=0.05, coat=1.0, transmission=0.5)
M_VISOR = mat("visor", srgb("#08080b"), rough=0.08, coat=1.0)
M_LED = mat("led", srgb("#ff3b3f"), rough=0.3, emit=srgb("#ff2a30"), emit_strength=14)
M_RED = mat("red", srgb("#e8262c"), rough=0.55, sss=0.1)
M_WHITE = mat("white", srgb("#ffffff"), rough=0.4)
M_FUR = mat("fur", srgb("#f3e4c8"), rough=0.85)
M_DARK = mat("dark", srgb("#16161b"), rough=0.35, metal=0.4, coat=0.8)
M_FLAME = mat("flame", srgb("#ff6a1a"), rough=0.5, emit=srgb("#ff5a10"), emit_strength=5)
M_CHROME = mat("chrome", srgb("#cfd2da"), rough=0.12, metal=1.0)
M_RIVET = mat("rivet", srgb("#cfd2da"), rough=0.2, metal=1.0)
M_GROUND = mat("ground", srgb("#3a2fb0"), rough=0.6)

def smooth(obj, levels=2):
    for p in obj.data.polygons:
        p.use_smooth = True
    mod = obj.modifiers.new("subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    return obj

def place(obj, loc, rot=(0, 0, 0), scale=(1, 1, 1), material=None):
    obj.location = loc
    obj.rotation_euler = [math.radians(a) for a in rot]
    obj.scale = scale
    if material:
        obj.data.materials.append(material)
    return obj

def sphere(loc, scale, material, rot=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1)
    o = bpy.context.object
    for p in o.data.polygons:
        p.use_smooth = True
    return place(o, loc, rot, scale, material)

def rbox(loc, size, material, rot=(0, 0, 0), bevel=0.3):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = place(bpy.context.object, loc, rot, size, material)
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("bevel", "BEVEL")
    b.width = bevel
    b.segments = 6
    b.limit_method = "NONE"
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def limb(a, b, radius, material):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1)
    o = bpy.context.object
    for p in o.data.polygons:
        p.use_smooth = True
    o.location = (a + b) / 2
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.scale = (radius, radius, d.length / 2 + radius * 0.6)
    o.data.materials.append(material)
    return o

def torus(loc, major, minor, material, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=64, minor_segments=24)
    o = bpy.context.object
    for p in o.data.polygons:
        p.use_smooth = True
    return place(o, loc, rot, scale, material)

def ear(side):
    # rounded pig ear: a cone, flattened, tipped forward
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.5, radius2=0.05, depth=0.7)
    o = smooth(bpy.context.object, 2)
    place(o, (0.74 * side, -0.05, 0.84), (-40, 42 * side, 0), (1, 0.42, 1), M_EAR)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.34, radius2=0.04, depth=0.5)
    i = smooth(bpy.context.object, 2)
    place(i, (0.74 * side, -0.2, 0.78), (-40, 42 * side, 0), (1, 0.2, 1), M_PINK)

# ---------- head (front = -Y) ----------
HZ = 0.0
_before_head = set(bpy.data.objects)
sphere((0, 0, HZ), (1, 0.95, 0.93), M_METAL)
ear(1)
ear(-1)

# leather cap: upper part of a slightly bigger sphere
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.05)
cap = bpy.context.object
bm = bmesh.new()
bm.from_mesh(cap.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.3), plane_no=(0, 0.22, 1), clear_inner=True)
bm.to_mesh(cap.data)
bm.free()
for p in cap.data.polygons:
    p.use_smooth = True
s = cap.modifiers.new("thick", "SOLIDIFY")
s.thickness = 0.06
place(cap, (0, 0, HZ), (0, 0, 0), (1, 0.97, 0.95), M_LEATHER)

# goggle strap and goggles on the forehead
for side in (1, -1):
    torus((0.3 * side, -0.83, HZ + 0.55), 0.2, 0.06, M_GOLD, rot=(72, 0, 14 * side))
    sphere((0.3 * side, -0.85, HZ + 0.55), (0.18, 0.08, 0.18), M_LENS, rot=(-18, 0, 14 * side))

# visor with LED eyes
rbox((0, -0.8, HZ + 0.12), (0.98, 0.34, 0.42), M_CHROME, rot=(6, 0, 0), bevel=0.2)
rbox((0, -0.83, HZ + 0.12), (0.9, 0.34, 0.34), M_VISOR, rot=(6, 0, 0), bevel=0.16)
for side in (1, -1):
    rbox((0.22 * side, -0.985, HZ + 0.13), (0.2, 0.04, 0.21), M_LED, bevel=0.095)

# snout
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.3, depth=0.3)
sn = bpy.context.object
b = sn.modifiers.new("bevel", "BEVEL")
b.width = 0.1
b.segments = 8
for p in sn.data.polygons:
    p.use_smooth = True
place(sn, (0, -0.98, HZ - 0.33), (90, 0, 0), (1.3, 1, 1), M_PINK)
for side in (1, -1):
    sphere((0.13 * side, -1.13, HZ - 0.33), (0.05, 0.02, 0.09), M_NOSTRIL)

# cheek rivets
for side in (1, -1):
    sphere((0.72 * side, -0.62, HZ - 0.2), (0.045, 0.045, 0.045), M_RIVET, seg=24)

# scarf
torus((0, -0.02, HZ - 0.84), 0.64, 0.11, M_RED, rot=(6, 0, 0), scale=(1, 0.92, 0.8))

HEAD_OBJECTS = set(bpy.data.objects) - _before_head

# ---------- body: little armoured pilot with a jetpack ----------
BZ = HZ - 1.5
sphere((0, 0, BZ), (0.56, 0.5, 0.58), M_DARK)
sphere((0, -0.26, BZ + 0.04), (0.38, 0.34, 0.4), M_LEATHER)
bpy.ops.object.text_add()
txt = bpy.context.object
txt.data.body = "1FA"
txt.data.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
txt.data.align_x = "CENTER"
txt.data.align_y = "CENTER"
txt.data.extrude = 0.01
txt.data.size = 0.2
txt.data.materials.append(M_WHITE)
txt.location = (0, -0.605, BZ + 0.04)
txt.rotation_euler = (math.radians(90), 0, 0)

# jetpack: two thrusters behind the shoulders, glowing exhaust
for side in (1, -1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.16, depth=0.75)
    t = bpy.context.object
    b = t.modifiers.new("bevel", "BEVEL"); b.width = 0.05; b.segments = 5
    for p in t.data.polygons:
        p.use_smooth = True
    place(t, (0.3 * side, 0.42, BZ + 0.08), (0, 0, 0), material=M_LEATHER)
    torus((0.3 * side, 0.42, BZ - 0.3), 0.15, 0.04, M_CHROME)
    sphere((0.3 * side, 0.42, BZ - 0.6 if POSE == "fly" else BZ - 0.45), (0.11, 0.11, 0.42 if POSE == "fly" else 0.2), M_FLAME)

# arms: shoulder ball, a capsule joined to it, mitten; right arm waving clear of the scarf
SR = (0.5, 0, BZ + 0.24)
SL = (-0.5, 0, BZ + 0.24)
HR = (1.0, -0.12, BZ + 0.72)
HL = (-0.72, -0.05, BZ - 0.3)
if POSE == "fly":  # arms spread wide, like gliding
    HR = (1.08, -0.18, BZ + 0.5)
    HL = (-1.08, -0.18, BZ + 0.5)
if POSE == "peek":  # both hands forward, gripping a ledge in front of the chest
    HR = (0.56, -0.92, BZ + 0.22)
    HL = (-0.56, -0.92, BZ + 0.22)
sphere(SR, (0.17, 0.17, 0.17), M_LEATHER)
sphere(SL, (0.17, 0.17, 0.17), M_LEATHER)
limb(SR, HR, 0.12, M_DARK)
limb(SL, HL, 0.12, M_DARK)
sphere(HR, (0.17, 0.15, 0.17), M_LEATHER)
sphere(HL, (0.17, 0.15, 0.17), M_LEATHER)

# legs and red boots
for side in (1, -1):
    sphere((0.22 * side, -0.02, BZ - 0.56), (0.15, 0.15, 0.16), M_DARK)
    sphere((0.23 * side, -0.1, BZ - 0.76), (0.17, 0.24, 0.12), M_LEATHER)

# ---------- pose ----------
def rig(objects, pivot, rot_deg):
    root = bpy.data.objects.new("pivot", None)
    scene.collection.objects.link(root)
    root.location = pivot
    bpy.context.view_layer.update()  # the pivot's world matrix must be current before parenting
    for o in objects:
        if o.parent is None:
            mw = o.matrix_world.copy()
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()
            o.matrix_world = mw
    root.rotation_euler = [math.radians(a) for a in rot_deg]
    bpy.context.view_layer.update()
    return root

if POSE == "fly":
    rig(HEAD_OBJECTS, (0, 0, HZ - 0.8), (-6, 8, 6))
    rig([o for o in bpy.data.objects if o.type in ("MESH", "FONT", "EMPTY")], (0, 0, BZ), (4, -16, 28))
if POSE == "peek":
    rig(HEAD_OBJECTS, (0, 0, HZ - 0.8), (10, 0, -12))

# ---------- stage ----------
if POSE == "wave":
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, BZ - 0.9))
    bpy.context.object.data.materials.append(M_GROUND)
    bpy.context.object.is_shadow_catcher = True

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (*srgb("#1c1c22"), 1)
bg.inputs["Strength"].default_value = 0.6

def light(name, loc, energy, color, size, target=(0, 0, -0.6)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = energy
    d.color = color
    d.size = size
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location = loc
    direction = Vector(target) - Vector(loc)
    o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

light("key", (-3.5, -4.5, 3.5), 1400, (1, 0.96, 0.92), 4)
light("rim", (3.5, 3, 2.5), 1500, srgb("#ff4a52"), 3)
light("fill", (-4, 2, 0.5), 600, srgb("#ffffff"), 3)
light("top", (0, 0, 6), 400, (1, 1, 1), 5)

cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 70
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (2.6, -8.2, 0.9) if VIEW == "front" else (-3.2, 7.9, 1.4)
if POSE == "fly":
    cam.location = (2.6, -8.2, 1.6)
if POSE == "peek":
    cam.location = (0.6, -8.4, 0.2)
target = Vector((0, 0, -0.75))
if POSE != "wave":
    pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type in ("MESH", "FONT") for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    target = (lo + hi) / 2
    cam.location = target + (cam.location - Vector((0, 0, -0.75)))
direction = target - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.render.resolution_x = SIZE
scene.render.resolution_y = int(SIZE * 1.15)
scene.render.film_transparent = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("rendered", OUT)
