# s04 프리비즈: 계단, 층계참 창문. 1인칭.
# 계단을 오른다(발밑 → 층계참 창문의 달빛). 위층에서 소리가 나면 멈추고, 뒤돌아 위층 난간을 올려다본다.
# 실행: "$BLENDER" -b --factory-startup --python 02-previz/scenes/s04.py
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402

FRAMES = c.setup("s04", "first")
EYE = c.EYE
SOUND = 104  # 위층에서 의자 끄는 소리가 나는 프레임

M_WALL = c.mat("wall", (0.35, 0.35, 0.37))
M_STEP = c.mat("step", (0.30, 0.29, 0.27))
M_RAIL = c.mat("rail", (0.15, 0.15, 0.16))

# 좌표: U자 계단. 첫 단(x<0)은 y 0→3으로 1.75m 오르고, 층계참(y 3~4.5)에서 돌아
# 둘째 단(x>0)이 y 3→0으로 2층(z 3.5)에 닿는다. 2층 복도 바닥은 y<0, 그 끝(y=0)에 난간
RISE, RUN, N = 0.175, 0.3, 10
LANDING_Z = RISE * N
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
bpy.context.object.data.materials.append(M_STEP)
for i in range(N):
    top = (i + 1) * RISE
    c.box(f"step1_{i}", (-0.725, RUN * i + RUN / 2, top / 2), (1.35, RUN, top), M_STEP)
    top2 = LANDING_Z + (i + 1) * RISE
    c.box(f"step2_{i}", (0.725, 3.0 - RUN * i - RUN / 2, top2 / 2), (1.35, RUN, top2), M_STEP)
c.box("landing", (0, 3.75, LANDING_Z / 2), (2.9, 1.5, LANDING_Z), M_STEP)
c.box("divider", (0, 1.5, 1.3), (0.1, 3.0, 2.6), M_WALL)
c.box("floor2", (0, -2.0, 3.4), (2.9, 4.0, 0.2), M_STEP)
c.box("rail_top", (-0.7, 0.0, 4.45), (1.4, 0.05, 0.05), M_RAIL)
for x in (-1.35, -0.7, -0.05):
    c.box("rail_post", (x, 0.0, 3.975), (0.04, 0.04, 0.95), M_RAIL)

c.box("left_wall", (-1.5, 0.25, 3.6), (0.1, 8.5, 7.2), M_WALL)
c.box("right_wall", (1.5, 0.25, 3.6), (0.1, 8.5, 7.2), M_WALL)
c.box("ceiling", (0, 0.25, 7.25), (3.1, 8.5, 0.1), M_WALL)
back = c.box("back_wall", (0, 4.5, 3.6), (3.1, 0.2, 7.2), M_WALL)
c.cut(back, (0, 4.5, 3.1), (2.0, 1, 1.6))  # 층계참 창문
c.box("window_bar_v", (0, 4.5, 3.1), (0.06, 0.08, 1.6), M_RAIL)  # 창살: 달빛 하늘에 실루엣으로 읽힌다
c.box("window_bar_h", (0, 4.5, 3.1), (2.0, 0.08, 0.06), M_RAIL)
c.box("front_wall", (0, -4.0, 3.6), (3.1, 0.2, 7.2), M_WALL)

c.moon(c.look_rot((0.2, -1, -0.5)), energy=1.2, world=(0.02, 0.03, 0.06))  # 창으로 들어와 층계참과 위쪽 계단에 떨어진다


def floor_z(y):
    return min(max(y, 0.0), RUN * N) * RISE / RUN


STEP_FRAMES = 10.75  # 한 걸음(한 단)에 걸리는 프레임
CLIMB = [(1, (0.6,)), (100, (3.4,))]
LOOK = [
    (1, (0, -30)),        # 발밑 계단
    (45, (0, -18)),
    (72, (2, -2)),        # 창문과 바닥에 떨어진 달빛
    (SOUND, (0, 0)),
    (SOUND + 8, (0, 0)),  # 소리 → 정지
    (SOUND + 32, (-180, 22)),  # 오른쪽으로 돌아 위층 난간을 올려다본다
]


def pose(f):
    y = c.path(CLIMB, f, smooth=False)[0]
    bob = 0.035 * abs(math.sin(math.pi * f / STEP_FRAMES)) if f < 100 else 0.0
    yaw, pitch = c.path(LOOK, f)
    return -0.7, y, floor_z(y) + EYE + bob, yaw, pitch


cam, spot = c.first_person_camera(lens=28)


def shake(f):  # 소리 직후 얼어붙고, 올려다본 뒤에도 숨을 죽인다
    if SOUND <= f < SOUND + 8:
        return 0.15
    return 0.35 if f >= SOUND + 32 else 1.0


c.animate_first_person(cam, FRAMES, pose, shake=shake)

c.flashlight_falloff(spot, FRAMES)
c.render("s04")
