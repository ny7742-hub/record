# 화이트샌즈 사막여우 인형 샌디 — 블렌더 모델 + 렌더
# 실행: blender -b --factory-startup -P 3d/sandy/sandy.py -- <출력폴더> [samples]
#   (또는 pip bpy: python sandy.py -- <출력폴더>)
import bpy, bmesh, math, sys, os
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'out')
SAMPLES = int(argv[1]) if len(argv) > 1 else 96
HAIR = os.environ.get('SANDY_HAIR', '1') == '1'  # GLB용은 0
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x+0.055)/1.055)**2.4 if x > 0.04045 else x/12.92 for x in c) + (1,)

# ---------- 재질 ----------
def fur_mat(name, col, col2, bump=0.6, sheen=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N['Principled BSDF']
    p.inputs['Roughness'].default_value = 0.95
    p.inputs['Sheen Weight'].default_value = sheen
    p.inputs['Sheen Roughness'].default_value = 0.35
    p.inputs['Subsurface Weight'].default_value = 0.15
    p.inputs['Subsurface Radius'].default_value = (0.3, 0.2, 0.15)
    tc = N.new('ShaderNodeTexCoord')
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 9.0
    vor.feature = 'DISTANCE_TO_EDGE'
    noi = N.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = 40; noi.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], vor.inputs['Vector']); L.new(tc.outputs['Object'], noi.inputs['Vector'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'FLOAT'; mix.inputs[0].default_value = 0.5
    L.new(vor.outputs['Distance'], mix.inputs[2]); L.new(noi.outputs['Fac'], mix.inputs[3])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = col2; ramp.color_ramp.elements[1].color = col
    ramp.color_ramp.elements[0].position = 0.05; ramp.color_ramp.elements[1].position = 0.45
    L.new(mix.outputs[0], ramp.inputs[0]); L.new(ramp.outputs[0], p.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.15
    L.new(mix.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    return m

BEIGE = fur_mat('Beige', srgb('#e2bb92'), srgb('#b98a5f'))
WHITE = fur_mat('White', srgb('#ffffff'), srgb('#e8e4de'))
BLACK = bpy.data.materials.new('Black'); BLACK.use_nodes = True
bk = BLACK.node_tree.nodes['Principled BSDF']; bk.inputs['Base Color'].default_value = srgb('#0b0b0b')
bk.inputs['Roughness'].default_value = 0.25; bk.inputs['Coat Weight'].default_value = 0.6
METAL = bpy.data.materials.new('Metal'); METAL.use_nodes = True
mt = METAL.node_tree.nodes['Principled BSDF']; mt.inputs['Base Color'].default_value = (0.9, 0.9, 0.9, 1)
mt.inputs['Metallic'].default_value = 1; mt.inputs['Roughness'].default_value = 0.12
PLASTIC = bpy.data.materials.new('Loop'); PLASTIC.use_nodes = True
pl = PLASTIC.node_tree.nodes['Principled BSDF']; pl.inputs['Base Color'].default_value = srgb('#f4f4f2')
pl.inputs['Roughness'].default_value = 0.4

# ---------- 모양 (단위 cm, 앞 = -Y) ----------
def ell(loc, size, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=loc,
                                         rotation=[math.radians(a) for a in rot])
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(scale=True, rotation=True, location=False)
    return o

def cone(loc, r, h, tilt, flat):
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r, radius2=0.12, depth=h, location=loc,
                                    rotation=(0, math.radians(tilt), 0))
    o = bpy.context.object; o.scale = (1, flat/ r * 1.6, 1)
    bpy.ops.object.transform_apply(scale=True, rotation=True, location=False)
    return o

def merge(name, parts, mat, voxel=0.07, smooth=12, fur=0.06, fur_scale=1.6, hair=None):
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object; o.name = name
    # 하나로 녹여 붙이기(인형 봉제처럼 이음새 둥글게)
    r = o.modifiers.new('remesh', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier='remesh')
    s = o.modifiers.new('smooth', 'CORRECTIVE_SMOOTH'); s.iterations = smooth; s.smooth_type = 'LENGTH_WEIGHTED'
    s.use_only_smooth = True
    bpy.ops.object.modifier_apply(modifier='smooth')
    sm = o.modifiers.new('lap', 'LAPLACIANSMOOTH'); sm.lambda_factor = 0.6; sm.iterations = 4
    bpy.ops.object.modifier_apply(modifier='lap')
    # 곱슬 털 뭉치(테디 원단)
    t = bpy.data.textures.new(name+'Curl', 'VORONOI'); t.noise_scale = fur_scale / 10
    t.distance_metric = 'DISTANCE'; t.color_mode = 'INTENSITY'
    d = o.modifiers.new('curl', 'DISPLACE'); d.texture = t; d.strength = fur; d.mid_level = 0.5
    d.texture_coords = 'OBJECT'
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if hair:
        add_hair(o, mat, *hair)
    o.select_set(False)
    return o

def add_hair(o, mat, count, length, kids):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.particle_system_add()
    ps = o.particle_systems[-1].settings
    ps.type = 'HAIR'; ps.count = count; ps.hair_length = length
    ps.emit_from = 'FACE'; ps.use_even_distribution = True
    ps.factor_random = 0.05
    ps.child_type = 'INTERPOLATED'; ps.rendered_child_count = kids; ps.child_percent = 1
    ps.child_length = 0.85; ps.child_length_threshold = 0.3
    ps.clump_factor = 0.55; ps.clump_shape = 0.3
    ps.kink = 'CURL'; ps.kink_amplitude = length*0.35; ps.kink_frequency = 3.0; ps.kink_shape = 0.2
    ps.roughness_1 = 0.03; ps.roughness_endpoint = 0.06; ps.roughness_2 = 0.02
    ps.root_radius = 1.0; ps.tip_radius = 0.0; ps.radius_scale = 0.01
    ps.display_step = 3; ps.render_step = 4
    ps.material_slot = mat.name
    o.show_instancer_for_render = True

# 베이지: 후드 머리·귀·몸·팔·다리
beige_parts = [
    ell((0, 0.35, 10.3), (3.0, 2.8, 2.75)),                 # 후드 머리
    cone((-1.85, 0.45, 12.7), 1.15, 2.6, 24, 0.55),           # 귀 L
    cone((1.85, 0.45, 12.7), 1.15, 2.6, -24, 0.55),           # 귀 R
    ell((0, 0.2, 5.4), (2.25, 1.95, 2.9)),                  # 몸
    ell((-2.15, -0.1, 6.0), (0.72, 0.72, 1.65), (0, -24, 0)),   # 팔 L
    ell((2.15, -0.1, 6.0), (0.72, 0.72, 1.65), (0, 24, 0)),     # 팔 R
    ell((-1.05, 0.15, 2.3), (0.95, 1.0, 1.9)),              # 다리 L
    ell((1.05, 0.15, 2.3), (0.95, 1.0, 1.9)),               # 다리 R
]
body = merge('Sandy_Beige', beige_parts, BEIGE, fur=0.05, hair=(12000, 0.22, 10) if HAIR else None)

# 흰색: 얼굴·주둥이·가슴털·손·발·귀 안
white_parts = [
    ell((0, -1.35, 9.85), (2.3, 2.55, 2.0)),                # 얼굴
    ell((0, -3.25, 9.35), (1.15, 2.25, 1.05), (-6, 0, 0)),   # 주둥이
    ell((0, -1.45, 6.4), (1.45, 0.75, 1.9), (8, 0, 0)),      # 가슴 털(턱받이)
    ell((0, -1.25, 5.0), (0.7, 0.55, 1.0), (14, 0, 0)),      # 가슴 털 끝(뾰족)
    ell((-2.8, -0.35, 4.55), (0.78, 0.8, 0.72)),            # 손 L
    ell((2.8, -0.35, 4.55), (0.78, 0.8, 0.72)),             # 손 R
    ell((-1.05, -0.05, 0.62), (1.05, 1.18, 0.62)),          # 발 L
    ell((1.05, -0.05, 0.62), (1.05, 1.18, 0.62)),           # 발 R
]
white = merge('Sandy_White', white_parts, WHITE, fur=0.05, hair=(8000, 0.2, 10) if HAIR else None)
ears_in = merge('Sandy_EarIn', [
    cone((-1.8, -0.1, 12.45), 0.62, 1.35, 24, 0.3),
    cone((1.8, -0.1, 12.45), 0.62, 1.35, -24, 0.3)], WHITE, fur=0.03)

# 코·눈
nose = ell((0, -5.42, 9.42), (0.52, 0.42, 0.42)); nose.name = 'Sandy_Nose'
nose.data.materials.append(BLACK); bpy.ops.object.shade_smooth()
eyes = []
for x in (-1.02, 1.02):
    e = ell((x*1.02, -3.72, 10.25), (0.27, 0.22, 0.32)); e.data.materials.append(BLACK)
    bpy.ops.object.shade_smooth(); eyes.append(e)

# 키링: 흰 고리 + 은색 링
bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.11, location=(0, 0.35, 13.25),
                                 rotation=(0, math.radians(90), 0))
loop = bpy.context.object; loop.name = 'Sandy_Loop'; loop.data.materials.append(PLASTIC); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_torus_add(major_radius=1.15, minor_radius=0.11, major_segments=96, minor_segments=24,
                                 location=(0, 0.35, 14.6), rotation=(math.radians(90), 0, math.radians(20)))
ring = bpy.context.object; ring.name = 'Sandy_Ring'; ring.data.materials.append(METAL); bpy.ops.object.shade_smooth()

sandy = [body, white, ears_in, nose, *eyes, loop, ring]
root = bpy.data.objects.new('Sandy', None); sc.collection.objects.link(root); root.location.z = -0.12
for o in sandy: o.parent = root

# ---------- 바닥: 흰 털 담요(주름) ----------
bm = bmesh.new()
NX, NY = 160, 140
verts = []
for j in range(NY+1):
    row = []
    for i in range(NX+1):
        x = -40 + 80*i/NX; y = -30 + 70*j/NY
        z = 0.0 if y < 6 else (y-6)**2/14
        row.append(bm.verts.new((x, y, z)))
    verts.append(row)
for j in range(NY):
    for i in range(NX):
        bm.faces.new((verts[j][i], verts[j][i+1], verts[j+1][i+1], verts[j+1][i]))
me = bpy.data.meshes.new('Blanket'); bm.to_mesh(me); bm.free()
blanket = bpy.data.objects.new('Blanket', me); sc.collection.objects.link(blanket)
bpy.context.view_layer.objects.active = blanket; blanket.select_set(True)
sub = blanket.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
tf = bpy.data.textures.new('Folds', 'CLOUDS'); tf.noise_scale = 9; tf.noise_depth = 1
vg = blanket.vertex_groups.new(name='far')
for v in me.vertices:
    r = math.hypot(v.co.x, v.co.y)
    vg.add([v.index], min(1.0, max(0.0, (r-4)/10)), 'REPLACE')
d1 = blanket.modifiers.new('folds', 'DISPLACE'); d1.texture = tf; d1.strength = 2.2; d1.texture_coords = 'OBJECT'
d1.vertex_group = 'far'
tl = bpy.data.textures.new('Lint', 'VORONOI'); tl.noise_scale = 0.25
d2 = blanket.modifiers.new('lint', 'DISPLACE'); d2.texture = tl; d2.strength = 0.12; d2.texture_coords = 'OBJECT'
bpy.ops.object.shade_smooth(); blanket.select_set(False)
BL = fur_mat('BlanketFur', srgb('#f3f1ed'), srgb('#d8d4cd'), bump=0.9, sheen=0.9)
blanket.data.materials.append(BL)

# ---------- 조명·카메라 ----------
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#f2efe9')
w.node_tree.nodes['Background'].inputs[1].default_value = 0.35

def area(name, loc, size, power, col=(1, 0.97, 0.93)):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    d = Vector((0, 0, 7)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
area('Key', (-22, -26, 26), 18, 26000)
area('Fill', (26, -18, 12), 20, 9000, (0.95, 0.97, 1))
area('Rim', (8, 22, 24), 10, 9000)

cam_d = bpy.data.cameras.new('Cam'); cam_d.lens = 85
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 4.0
cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
aim = bpy.data.objects.new('Aim', None); sc.collection.objects.link(aim); aim.location = (0, -0.5, 7.4)
cam_d.dof.focus_object = aim
tr = cam.constraints.new('TRACK_TO'); tr.target = aim; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x = 1080; sc.render.resolution_y = 1350
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'PNG'

views = {  # 이름: (방위각°, 거리, 높이)
    'front': (-90, 62, 12),
    'three_quarter': (-62, 62, 13),
    'side': (-5, 62, 11),
    'back': (110, 62, 14),
}
only = argv[2].split(',') if len(argv) > 2 else list(views)
for nm in only:
    az, dist, h = views[nm]
    a = math.radians(az)
    cam.location = (dist*math.cos(a), dist*math.sin(a), h)
    sc.render.filepath = os.path.join(OUT, f'sandy_{nm}.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', nm, flush=True)

# 저장: .blend + 인형만 GLB
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'sandy.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in sandy: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'sandy.glb'), use_selection=True,
                          export_apply=True, export_format='GLB')
print('done', OUT)
