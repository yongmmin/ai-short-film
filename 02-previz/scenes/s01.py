# s01 프리비즈: 교문과 운동장, 밤. 3인칭 = 2층 어두운 교실 창 안쪽에서 엿보는 "누군가".
# 실행: "$BLENDER" -b --factory-startup --python 02-previz/scenes/s01.py
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402

FRAMES = c.setup("s01", "third")

M_GROUND = c.mat("ground", (0.16, 0.14, 0.12))
M_FENCE = c.mat("fence", (0.30, 0.20, 0.14))  # 녹슨 철책
M_TREE = c.mat("tree", (0.10, 0.16, 0.10))
M_DARK = c.mat("dark_wall", (0.05, 0.05, 0.05))

# 좌표: 건물 정면이 y=0, 운동장은 -y 쪽, 교문은 y=-28
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, -40, 0))
bpy.context.object.data.materials.append(M_GROUND)

GATE_Y, GATE_X = -28.0, -5.0
for x0, x1 in ((-35, -8.4), (-1.6, 35)):  # 담장 (교문 자리는 비움)
    c.box("fence", ((x0 + x1) / 2, GATE_Y, 0.75), (x1 - x0, 0.15, 1.5), M_FENCE)
c.box("gate_pillar_L", (GATE_X - 3.2, GATE_Y, 1.1), (0.6, 0.6, 2.2), M_FENCE)
c.box("gate_pillar_R", (GATE_X + 3.2, GATE_Y, 1.1), (0.6, 0.6, 2.2), M_FENCE)
c.box("gate_leaf_L", (GATE_X - 1.7, GATE_Y, 0.9), (2.6, 0.1, 1.8), M_FENCE)  # 두 짝 사이 0.7m 틈
c.box("gate_leaf_R", (GATE_X + 1.7, GATE_Y, 0.9), (2.6, 0.1, 1.8), M_FENCE)
# 운동장 크기를 읽게 하는 기준물: 나무 몇 그루와 조회대
for i, (x, y) in enumerate(((-16, -25), (-12, -25.5), (9, -25), (14, -24.5))):
    c.box(f"tree_{i}", (x, y, 2.5), (1.6, 1.6, 5.0), M_TREE)
c.box("stand", (7, -10, 0.4), (5, 2.5, 0.8), M_FENCE)

# 주인공: 교문 틈으로 들어와 건물 현관 쪽으로 대각선으로 걷는다 (약 1.5m/s)
START = Vector((GATE_X, GATE_Y - 0.6, 0))
END = Vector((-2.5, -19.6, 0))
walk = (END - START).normalized()
yaw = math.degrees(math.atan2(-walk.x, walk.y))


def hero_at(f):
    return START.lerp(END, (f - 1) / (FRAMES - 1))


# 시선: 걷는 동안 6m 앞 땅을 비추다가, 건물을 올려다보며 외벽 2층을 훑고
# 카메라가 있는 창문 바로 옆에서 멈춘다 (빛이 창틀을 스치지만 카메라를 겨누지는 않는다)
LOOK_KEYS = [
    (FRAMES * 2 // 3, (-9.0, 0.0, 5.0)),
    (FRAMES * 11 // 12, (-1.3, 0.0, 5.0)),
    (FRAMES, (-1.3, 0.0, 5.0)),
]


def target(f):
    half = FRAMES // 2
    if f <= half:
        return hero_at(f) + walk * 6
    return c.path([(half, tuple(hero_at(half) + walk * 6))] + LOOK_KEYS, f, smooth=False)


body, aim = c.hero()
c.animate_hero(body, aim, FRAMES, lambda f: (*hero_at(f).xy, yaw), target)

c.moon((math.radians(60), 0, math.radians(-40)))

# 건물 정면 벽(y=0)의 2층 창문 하나: 창 구멍 x 0~2m, z 4.4~6.3m
WIN_X0, WIN_X1, WIN_Z0, WIN_Z1 = 0.0, 2.0, 4.4, 6.3
wall = c.box("facade", (1.0, 0, 4.9), (14, 0.25, 3.4), M_DARK)
c.cut(wall, ((WIN_X0 + WIN_X1) / 2, 0, (WIN_Z0 + WIN_Z1) / 2), (WIN_X1 - WIN_X0, 1, WIN_Z1 - WIN_Z0))
c.box("window_mullion", (0.9, 0, (WIN_Z0 + WIN_Z1) / 2), (0.1, 0.12, WIN_Z1 - WIN_Z0), M_DARK)  # 미닫이 두 짝이 겹치는 창틀

# 카메라: 창에서 2.5m 물러나 오른쪽 벽 쪽에 선 사람의 눈높이(2층 바닥 3.5m + 1.6m).
# 망원 50mm로 창 틈을 통해 엿보고, 6초 동안 창 쪽으로 0.4m 아주 느리게 다가간다
CAM_START = Vector((2.0, 2.5, 5.1))
LOOK_AT = Vector((-3.6, -24.0, 0.6))
cam = c.static_camera(CAM_START, LOOK_AT, lens=50)
for frame, p in ((1, CAM_START), (FRAMES, CAM_START + (LOOK_AT - CAM_START).normalized() * 0.4)):
    cam.location = p
    cam.keyframe_insert("location", frame=frame)

c.render("s01")
