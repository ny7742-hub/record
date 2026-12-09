# 3D 집기 모델 만들기(2026-12-09 영업2팀 "블렌더로 진행")
# 실행: blender -b --factory-startup -P automation/blender/fx_models.py -- <내보낼 폴더>
# 집기마다 .glb 하나(fx-glb/<이름>.glb). 단위 m, 바닥 가운데가 원점, 앞면 = 블렌더 -Y(웹 Three.js +Z).
# 재질 이름이 약속이다: WHITE(흰 칠) · WHITE2 · KICK(걸레받이) · FRAME(흰 금속 틀) · DOOR(앞문 — 웹이 이미지 판 색/거울로 바꿈) · DARK(검은 부품)
#   · GLASS(유리) · MINT · LED(받침 조명) · MIRROR(거울) · BODY(집기 색) — 웹 fpGlbPut이 이름으로 색·재질을 정한다
import bpy, bmesh, sys, os, math

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.getcwd()
os.makedirs(out, exist_ok=True)

MATS = {
    "WHITE": ((0.92, 0.91, 0.88), 0.45, 0.0),
    "KICK":  ((0.74, 0.73, 0.70), 0.6, 0.0),
    "FRAME": ((0.90, 0.90, 0.89), 0.4, 0.0),   # 흰 칠 금속 — 반사 금속(0.3)이면 웹에서 회색으로 보였다
    "DOOR":  ((0.24, 0.47, 0.83), 0.4, 0.0),
    "DARK":  ((0.06, 0.06, 0.06), 0.5, 0.0),
    "WHITE2": ((0.90, 0.89, 0.86), 0.5, 0.0),   # 곡면·2단 진열대의 낮은 단(조금 덜 흰)
    "GLASS": ((0.80, 0.90, 0.92), 0.05, 0.0),   # 유리 — 웹이 반투명으로
    "MINT":  ((0.52, 0.80, 0.75), 0.45, 0.0),
    "LED":   ((0.30, 0.55, 0.95), 0.3, 0.0),    # 받침 파란 조명 — 웹이 빛나게
    "MIRROR": ((0.85, 0.89, 0.92), 0.1, 0.6),   # 거울 — 웹이 거울 재질로
    "BODY":  ((0.92, 0.92, 0.92), 0.45, 0.0),   # 웹이 집기 색(c.col)으로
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

# ── 평면 모양을 밀어 올린 입체(곡면·2단·라운드) ──
def arc(cx, cy, r, a0, a1, n=16):
    return [(cx + r*math.cos(math.radians(a0 + (a1-a0)*i/n)), cy + r*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]

def rrect(x0, x1, y0, y1, fl=0, fr=0, br=0, bl=0):
    """앞(y0, -Y)·뒤(y1) 사각형, 모서리마다 둥글기(앞왼 fl · 앞오 fr · 뒤오 br · 뒤왼 bl) — 반시계"""
    p = []
    p += arc(x1-fr, y0+fr, fr, -90, 0) if fr else [(x1, y0)]
    p += arc(x1-br, y1-br, br, 0, 90) if br else [(x1, y1)]
    p += arc(x0+bl, y1-bl, bl, 90, 180) if bl else [(x0, y1)]
    p += arc(x0+fl, y0+fl, fl, 180, 270) if fl else [(x0, y0)]
    q = []
    for v in p:
        if not q or abs(v[0]-q[-1][0]) + abs(v[1]-q[-1][1]) > 1e-6: q.append(v)
    if abs(q[0][0]-q[-1][0]) + abs(q[0][1]-q[-1][1]) < 1e-6: q.pop()
    return q

def stadium_pts(w, d, ins=0):
    r = d/2 - ins; c = max(0, w/2 - d/2)
    return arc(c, 0, r, -90, 90, 24) + arc(-c, 0, r, 90, 270, 24)

def prism(name, pts, z0, z1, m="WHITE", bv=0.004):
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in pts]
    f = bm.faces.new(vs)
    if f.normal.z > 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=(0, 0, z1-z0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o.data.materials.append(mat(m))
    bevel(o, bv)
    return o

def ring(name, w, d, rw, z0, z1, m="WHITE"):
    """라운드 테두리 = 바깥 스타디움 − 안쪽 스타디움(불리언)"""
    o = prism(name, stadium_pts(w, d), z0, z1, m, 0)
    cut = prism(name+"_cut", stadium_pts(w, d, rw), z0-0.01, z1+0.01, m, 0)
    md = o.modifiers.new("cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = cut
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="cut")
    bpy.data.objects.remove(cut, do_unlink=True)
    return o

# ── 유리 선반집기(1200×400×1520 — 1000은 웹이 늘임) dr 0 = 민짜 앞판 · 1 = 여닫이문 2짝 + 손잡이 ──
def gshelf(dr):
    clear()
    W, D, H = 1.2, 0.4, 1.52
    hb = round(H*0.34, 3); ft = 0.035
    box("kick", -W/2+0.02, W/2-0.02, -D/2+0.02, D/2-0.02, 0, 0.03, "KICK", 0.002)
    box("cab", -W/2, W/2, -D/2, D/2, 0.03, hb, "WHITE", 0.005)
    if dr:
        for a in (-1, 1):
            cx = a*W/4
            box("door", cx-(W/4-0.015), cx+(W/4-0.015), -D/2-0.006, -D/2, 0.06, hb-0.03, "WHITE", 0.002)
            box("handle", a*0.035-0.006, a*0.035+0.006, -D/2-0.02, -D/2-0.006, 0.03+(hb-0.03)*0.6-0.045, 0.03+(hb-0.03)*0.6+0.045, "DARK", 0.002)
    for a in (-1, 1):
        for b in (-1, 1):
            x = a*(W/2-ft/2); y = b*(D/2-ft/2)
            box("post", x-ft/2, x+ft/2, y-ft/2, y+ft/2, hb, H, "FRAME", 0.003)
    for z in (hb + (H-hb)*0.47, H):
        for b in (-1, 1):
            y = b*(D/2-ft/2)
            box("rail", -W/2+ft, W/2-ft, y-ft/2, y+ft/2, z-ft, z, "FRAME", 0.003)
            x = b*(W/2-ft/2)
            box("rail", x-ft/2, x+ft/2, -D/2+ft, D/2-ft, z-ft, z, "FRAME", 0.003)
        box("glass", -W/2+ft, W/2-ft, -D/2+ft, D/2-ft, z-0.012, z-0.004, "GLASS", 0)
    export("gshelf1" if dr else "gshelf0")

# ── 스탠딩 거울(500×300×1700) ──
def mirror():
    clear()
    W, D, H = 0.5, 0.3, 1.7
    box("base", -W/2, W/2, -D/2, D/2, 0, 0.04, "WHITE", 0.006)
    box("frame", -W/2+0.01, W/2-0.01, -0.02, 0.02, 0.04, H, "WHITE", 0.004)
    box("glass", -W/2+0.03, W/2-0.03, -0.026, -0.02, 0.07, H-0.03, "MIRROR", 0.001)
    export("mirror")

# ── 곡면 2단 진열대(2300×1000×850) — 높은 단이 왼쪽, 앞 왼쪽 모서리 둥글게. (우)는 웹이 좌우를 뒤집는다 ──
def curve():
    clear()
    W, D, H = 2.3, 1.0, 0.85
    tw = W*0.55; hl = round(H*0.7, 2); rad = min(D*0.78, tw*0.6)
    prism("high", rrect(-W/2, -W/2+tw, -D/2, D/2, fl=rad), 0, H, "WHITE", 0.006)
    prism("low", rrect(-W/2+tw, W/2, -D/2, D/2), 0, hl, "WHITE2", 0.006)
    export("curve")

# ── 라운드 2단 진열대(2200×800×800) ──
def step2():
    clear()
    W, D, H = 2.2, 0.8, 0.8
    bs, ins, hl, du = 0.06, 0.05, H*0.5, D*0.5
    r1 = min(0.30, D*0.35)
    prism("led", rrect(-W/2+ins, W/2-ins, -D/2+ins, D/2-ins, r1, r1), 0, bs, "LED", 0)
    r2 = min(0.32, D*0.4)
    prism("low", rrect(-W/2, W/2, -D/2, D/2, r2, r2), bs, hl, "WHITE", 0.006)
    r3 = min(0.22, du*0.5)
    prism("high", rrect(-W/2+0.04, W/2-0.04, D/2-du, D/2, r3, r3), bs, H, "WHITE2", 0.006)
    export("step2")

# ── 청주 큐브(500×500×500, 색은 웹이) ──
def cube():
    clear()
    box("body", -0.25, 0.25, -0.25, 0.25, 0, 0.5, "BODY", 0.008)
    export("cube")

# ── 테이블집기(900×600×700 — 700은 웹이 줄임) 흰 ㄷ자 ──
def ntbl():
    clear()
    W, D, H, t = 0.9, 0.6, 0.7, 0.045
    box("top", -W/2, W/2, -D/2, D/2, H-t, H, "WHITE", 0.005)
    for a in (-1, 1):
        x = a*(W/2-t/2)
        box("side", x-t/2, x+t/2, -D/2, D/2, 0, H-t+0.001, "WHITE", 0.005)
    export("ntbl")

# ── 청주 라운드집기(1200×400×900) ──
def oval3():
    clear()
    W, D, H = 1.2, 0.4, 0.9
    hb = H*0.33; rw = min(0.035, D*0.1); rt = 0.03
    prism("base", stadium_pts(W, D), 0, hb, "MINT", 0.005)
    for z in (hb, hb + (H-hb-rt)*0.5, H-rt):
        ring("ring", W, D, rw, z, z+rt, "WHITE")
        prism("glass", stadium_pts(W, D, rw*0.5), z+rt*0.4, z+rt*0.4+0.008, "GLASS", 0)
    px = max(0, W/2-D/2); py = D/2-rw/2
    for a in (-1, 1):
        for b in (-1, 1):
            box("post", a*px-0.0125, a*px+0.0125, b*py-0.0125, b*py+0.0125, hb, H, "FRAME", 0.003)
    export("oval3")

for f in (shelf, counter, table, ped, lambda: gshelf(0), lambda: gshelf(1), mirror, curve, step2, cube, ntbl, oval3):
    f()
