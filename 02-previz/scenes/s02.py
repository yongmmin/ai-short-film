# s02 프리비즈: 1층 현관과 신발장. 1인칭.
# 현관문을 밀고 들어가 손전등으로 정면 → 왼쪽 신발장 → 오른쪽 복도 끝을 천천히 훑는다.
# 실행: "$BLENDER" -b --factory-startup --python 02-previz/scenes/s02.py
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402

FRAMES = c.setup("s02", "first")
EYE = c.EYE

M_WALL = c.mat("wall", (0.35, 0.35, 0.37))
M_FLOOR = c.mat("floor", (0.25, 0.23, 0.20))
M_DOOR = c.mat("door", (0.28, 0.30, 0.33))
M_WOOD = c.mat("shoe_locker", (0.40, 0.28, 0.16))

# 좌표: 현관 정면 벽 y=0, 로비는 x -4.5~4.5, y 0~7. 복도는 로비 오른쪽(x>4.5)으로 y 1.2~3.5를 따라 x=40까지
bpy.ops.mesh.primitive_plane_add(size=120, location=(10, 0, 0))
bpy.context.object.data.materials.append(M_FLOOR)
c.box("ceiling", (17.75, 3.5, 3.3), (44.5, 7, 0.2), M_WALL)

front = c.box("front_wall", (0, 0, 1.75), (16, 0.25, 3.5), M_WALL)
c.cut(front, (0, 0, 1.0), (1.8, 1, 2.2))  # 현관문 x -0.9~0.9
for x in (-2.6, 2.6):  # 양옆 창 (달빛이 로비 바닥에 떨어진다)
    c.cut(front, (x, 0, 1.7), (2.0, 1, 1.4))
c.box("left_wall", (-4.5, 3.5, 1.6), (0.25, 7, 3.2), M_WALL)
c.box("back_wall", (0, 7, 1.6), (9, 0.25, 3.2), M_WALL)
right = c.box("right_wall", (4.5, 3.5, 1.6), (0.25, 7, 3.2), M_WALL)
c.cut(right, (4.5, 2.35, 1.2), (1, 2.3, 2.6))  # 복도 입구

# 복도: 앞쪽 벽에 4m마다 창, 끝 벽 x=40
corr_front = c.box("corridor_front", (22.25, 1.2, 1.6), (35.5, 0.25, 3.2), M_WALL)
for x in range(7, 40, 4):
    c.cut(corr_front, (x, 1.2, 1.7), (2.0, 1, 1.4))
c.box("corridor_back", (22.25, 3.5, 1.6), (35.5, 0.25, 3.2), M_WALL)
c.box("corridor_end", (40, 2.35, 1.6), (0.25, 2.3, 3.2), M_WALL)

# 현관문 두 짝: 왼쪽 짝을 밀어 안쪽으로 연다
bpy.ops.object.empty_add(location=(-0.9, 0, 0))
hinge = bpy.context.object
hinge.name = "door_hinge"
leaf = c.box("door_leaf_L", (0, 0, 0), (0.88, 0.05, 2.08), M_DOOR)
leaf.parent = hinge
leaf.location = (0.45, 0, 1.05)
c.box("door_leaf_R", (0.45, 0, 1.05), (0.88, 0.05, 2.08), M_DOOR)

# 신발장: 로비 왼쪽에 세 줄
for i, y in enumerate((2.4, 3.8, 5.2)):
    c.box(f"shoe_locker_{i}", (-2.3, y, 0.75), (3.0, 0.35, 1.5), M_WOOD)

c.moon(c.look_rot((0.25, 1, -0.55)), energy=0.8)

# 카메라 동선
CORRIDOR_END = (40.0, 2.35, 1.4)
yaw_corr, pitch_corr = c.yaw_pitch((-0.2, 1.6, EYE), CORRIDOR_END)
KEYS = [
    (1, (-0.45, -1.4, EYE, 0, -5)),     # 문 앞
    (30, (-0.45, -0.6, EYE, 0, -5)),    # 문을 밀며 다가감
    (60, (-0.3, 1.2, EYE, 0, -3)),      # 들어와서 정면
    (80, (-0.3, 1.4, EYE, 0, -3)),
    (105, (-0.3, 1.5, EYE, 38, -12)),   # 왼쪽 신발장
    (122, (-0.3, 1.5, EYE, 26, -10)),
    (152, (-0.2, 1.6, EYE, yaw_corr, pitch_corr)),  # 오른쪽 복도 끝
    (FRAMES, (-0.1, 1.75, EYE, yaw_corr, pitch_corr)),
]
cam, spot = c.first_person_camera(lens=28)
# 복도 끝을 찾은 뒤로는 숨을 죽여 거의 흔들리지 않는다
c.animate_first_person(cam, FRAMES, lambda f: c.path(KEYS, f), shake=lambda f: 0.3 if f >= 152 else 1.0)

for f in range(1, FRAMES + 1):  # 문은 12~40프레임에 80도 열린다
    hinge.rotation_euler = (0, 0, math.radians(c.path([(12, (0,)), (40, (80,))], f)[0]))
    hinge.keyframe_insert("rotation_euler", frame=f)

c.flashlight_falloff(spot, FRAMES)
c.render("s02")
