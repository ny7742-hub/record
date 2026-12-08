# 3D 집기 모델 만들기(2026-12-09 영업2팀 "블렌더로 진행")
# 실행: blender -b --factory-startup -P automation/blender/fx_models.py -- <내보낼 폴더>
# 집기마다 .glb 하나(fx-glb/<이름>.glb). 단위 m, 바닥 가운데가 원점, 앞면 = 블렌더 -Y(웹 Three.js +Z).
# 재질 이름이 약속이다: WHITE(흰 칠) · KICK(걸레받이) · FRAME(흰 금속 틀) · DOOR(앞문 — 웹이 이미지 판 색/거울로 바꿈) · DARK(검은 부품)
import bpy, sys, os

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.getcwd()
os.makedirs(out, exist_ok=True)

MATS = {
    "WHITE": ((0.92, 0.91, 0.88), 0.45, 0.0),
    "KICK":  ((0.74, 0.73, 0.70), 0.6, 0.0),
    "FRAME": ((0.90, 0.90, 0.89), 0.4, 0.0),   # 흰 칠 금속 — 반사 금속(0.3)이면 웹에서 회색으로 보였다
    "DOOR":  ((0.24, 0.47, 0.83), 0.4, 0.0),
    "DARK":  ((0.06, 0.06, 0.06), 0.5, 0.0),
}

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name):
    m = bpy.data.materials.get(name)
    if m: return m
    col, rough, metal = MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

def bevel(o, width, seg=3):
    if width <= 0: return
    md = o.modifiers.new("bv", "BEVEL")
    md.width = width; md.segments = seg; md.limit_method = "ANGLE"
    md.harden_normals = False

def box(name, x0, x1, y0, y1, z0, z1, m="WHITE", bv=0.004):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
    o = bpy.context.active_object; o.name = name
    o.scale = (x1-x0, y1-y0, z1-z0)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat(m))
    bevel(o, min(bv, (x1-x0)/4, (y1-y0)/4, (z1-z0)/4))
    return o

def cyl(name, r, z0, z1, m="WHITE", bv=0.005, seg=64, x=0, y=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=z1-z0, location=(x, y, (z0+z1)/2))
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(mat(m))
    bevel(o, bv)
    bpy.ops.object.shade_smooth()
    return o

def export(name):
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + ".glb"), export_format="GLB",
                              export_apply=True, export_yup=True, use_selection=False)
    print("저장", name)

# ── 선반집기(이미지형·거울형 같은 몸, 1200×600×1800) — 상자 칸이 +X(오른쪽). 웹이 거울형은 좌우를 뒤집는다 ──
def shelf():
    clear()
    W, D, H, BH = 1.2, 0.6, 1.8, 0.55
    x0, x1, y0, y1 = -W/2, W/2, -D/2, D/2
    box("kick", x0+0.03, x1-0.03, y0+0.03, y1-0.03, 0, 0.06, "KICK", 0.002)
    box("base", x0, x1, y0, y1, 0.06, BH, "WHITE", 0.006)
    t = 0.025   # 흰 각관 틀
    for x in (x0+t/2, x1-t/2):
        for y in (y0+t/2, y1-t/2):
            box("post", x-t/2, x+t/2, y-t/2, y+t/2, BH, H-0.018, "FRAME", 0.003)
    box("top", x0, x1, y0, y1, H-0.018, H, "WHITE", 0.004)
    for y in (y0, y1-t):
        box("rail", x0+t, x1-t, y, y+t, H-0.018-0.03, H-0.018, "FRAME", 0.003)
    # 상자 칸(1/3)
    bx0 = x1 - W/3 + 0.01
    box("cab", bx0, x1-t, y0+0.012, y1-t, BH, H-0.018, "WHITE", 0.004)
    box("door", bx0+0.012, x1-t-0.012, y0, y0+0.012, BH+0.02, H-0.04, "DOOR", 0.002)
    # 가운데 기둥(선반 칸과 상자 사이, 앞·뒤)
    for y in (y0+t/2, y1-t/2):
        box("post2", bx0-t, bx0, y-t/2, y+t/2, BH, H-0.018, "FRAME", 0.003)
    # 선반 3단(가운데 2단 + 맨 위는 윗판)
    for z in (0.95, 1.30):
        box("shelf", x0+t, bx0-t, y0+0.02, y1-0.02, z-0.02, z, "WHITE", 0.003)
    export("shelf")

# ── 카운터(1000×800×1000) ──
def counter():
    clear()
    W, D, H = 1.0, 0.8, 1.0
    box("kick", -W/2+0.04, W/2-0.04, -D/2+0.04, D/2-0.04, 0, 0.06, "KICK", 0.002)
    box("body", -W/2, W/2, -D/2, D/2, 0.06, H-0.03, "WHITE", 0.006)
    box("top", -W/2-0.01, W/2+0.01, -D/2-0.01, D/2+0.01, H-0.03, H, "WHITE", 0.006)
    box("pos_base", -0.15, 0.15, -0.06, 0.16, H, H+0.015, "DARK", 0.003)
    box("pos_back", -0.15, 0.15, 0.148, 0.16, H+0.015, H+0.2, "DARK", 0.003)
    export("counter")

# ── 로고테이블(1000×600×750) ──
def table():
    clear()
    W, D, H = 1.0, 0.6, 0.75
    for x in (-W/2+0.06, W/2-0.06):
        for y in (-D/2+0.08, D/2-0.08):
            cyl("foot", 0.022, 0, 0.03, "DARK", 0.002, 24, x, y)
    box("body", -W/2, W/2, -D/2, D/2, 0.03, H, "WHITE", 0.006)
    export("table")

# ── 원형 집기(지름 550 × 750 — 500·300은 웹이 높이만 줄임) ──
def ped():
    clear()
    R, H = 0.275, 0.75
    cyl("kick", R-0.025, 0, 0.04, "KICK", 0.002)
    cyl("body", R, 0.04, H, "WHITE", 0.008)
    export("ped")

for f in (shelf, counter, table, ped):
    f()
