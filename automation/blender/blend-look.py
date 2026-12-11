# 블렌더 그림 "실물처럼" 조명 (2026-12-11 영업2팀 — 재질 샘플 확인 후 "넣어주세요")
# 자동화 PC의 blend-render.py 가 GLB를 불러오고 카메라를 놓은 뒤, 렌더 바로 앞에서 한 줄로 부른다:
#     exec(open(os.path.join(os.path.dirname(__file__), "blend-look.py"), encoding="utf-8").read())
# 하는 일: 원래 넣은 빛(해·천장 판)과 배경을 지우고 → 매장 다운라이트 격자(흰빛) + 넓은 채움 빛 + 약한 해,
#          AgX 색 · 노출 -0.6. 재질(흰 반광·거울·흰 금속 틀·타일 바닥)은 자비스가 GLB에 담아 보낸다(fpRealMats).
# 샘플: 12샘플 · 1280×800 · CPU 약 7초(클라우드 테스트), 지금 설정과 거의 같다.
import bpy, math
from mathutils import Vector

def _wsl_look(sc):
    for o in [o for o in sc.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o, do_unlink=True)
    mins = Vector((1e9, 1e9, 1e9)); maxs = -mins
    for o in sc.objects:
        if o.type == 'MESH':
            for v in o.bound_box:
                w = o.matrix_world @ Vector(v)
                mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
    size = maxs - mins; ctr = (mins + maxs) / 2
    wd = sc.world or bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
    bg = wd.node_tree.nodes.get('Background')
    if bg:
        bg.inputs[0].default_value = (0.95, 0.95, 0.97, 1); bg.inputs[1].default_value = 0.7
    nx = max(2, round(size.x / 1.6)); ny = max(2, round(size.y / 1.6))
    for i in range(nx):
        for j in range(ny):
            a = bpy.data.lights.new('dl', 'AREA'); a.shape = 'DISK'; a.size = 0.35; a.energy = 40
            o = bpy.data.objects.new('dl', a); sc.collection.objects.link(o)
            o.location = (mins.x + (i + .5) * size.x / nx, mins.y + (j + .5) * size.y / ny, maxs.z + 1.0)
    a = bpy.data.lights.new('fill', 'AREA'); a.energy = 18 * size.x * size.y / 4; a.size = max(size.x, size.y) * 1.4
    o = bpy.data.objects.new('fill', a); sc.collection.objects.link(o); o.location = (ctr.x, ctr.y, maxs.z + 3)
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 1.2; s.angle = math.radians(8)
    o = bpy.data.objects.new('sun', s); sc.collection.objects.link(o); o.rotation_euler = (math.radians(35), 0, math.radians(25))
    try:
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = -0.6

_wsl_look(bpy.context.scene)
