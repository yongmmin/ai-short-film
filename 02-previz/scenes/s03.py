# s03 프리비즈: 1층 긴 복도. 3인칭 = 복도 반대편 끝, 벽 모서리 뒤 바닥에서 1.2m 높이의 고정 카메라("누군가").
# 주인공이 손전등을 앞으로 비추며 걸어 멀어진다. 이 렌더의 한 프레임(sets.POLAROID_FRAME)이 s07 폴라로이드 사진이 된다.
# 실행: "$BLENDER" -b --factory-startup --python 02-previz/scenes/s03.py
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402

FRAMES = c.setup("s03", "third")

M_WALL = c.mat("wall", (0.35, 0.35, 0.37))
M_FLOOR = c.mat("floor", (0.25, 0.23, 0.20))
M_DOOR = c.mat("classroom_door", (0.22, 0.20, 0.18))

# 좌표: 복도는 y 방향으로 0~40m, 폭 x -1.2~1.2, 높이 3m. 왼쪽 벽에 4m마다 창, 오른쪽 벽에 교실 문
L = 40
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 20, 0))
bpy.context.object.data.materials.append(M_FLOOR)
c.box("ceiling", (0, L / 2, 3.1), (2.65, L, 0.2), M_WALL)
left = c.box("left_wall", (-1.2, L / 2, 1.5), (0.25, L, 3.0), M_WALL)
for y in range(4, L, 4):
    c.cut(left, (-1.2, y, 1.7), (1, 2.0, 1.4))
c.box("right_wall", (1.2, L / 2, 1.5), (0.25, L, 3.0), M_WALL)
for i, y in enumerate((6, 14, 22, 30)):
    c.box(f"classroom_door_{i}", (1.05, y, 1.05), (0.06, 1.0, 2.1), M_DOOR)
c.box("end_wall", (0, L, 1.5), (2.65, 0.25, 3.0), M_WALL)
c.box("start_wall", (0, -0.2, 1.5), (2.65, 0.25, 3.0), M_WALL)

c.moon(c.look_rot((1, 0.3, -0.6)), energy=1.0)  # 왼쪽 창으로 들어와 바닥에 줄무늬를 만든다

# 주인공: 카메라 3.5m 앞에서 등을 보이며 정면(+y)으로 약 1.4m/s로 걸어 멀어진다
START, END = (0.0, 3.5), (0.1, 15.0)


def pose(f):
    x, y = c.path([(1, START), (FRAMES, END)], f, smooth=False)
    return x, y, 0.0


def target(f):  # 5m 앞 바닥, 좌우로 천천히 흔들리는 손전등
    x, y, _ = pose(f)
    return (x + 0.8 * math.sin(f / 30), y + 5, 0.0)


body, aim = c.hero(energy=2000)
c.animate_hero(body, aim, FRAMES, pose, target)

c.static_camera((0.3, 0.6, 1.2), (0.0, L, 1.1), lens=35)
# 숨어서 보는 단서: 카메라 0.5m 앞 어두운 벽 모서리가 화면 오른쪽 약 40%를 가린다.
# 폴라로이드는 가운데 정사각형을 잘라 쓰므로 사진 오른쪽에도 이 모서리가 찍힌다
c.box("hiding_corner", (0.8, 1.1, 1.5), (0.9, 0.15, 3.0), c.mat("hiding_dark", (0.02, 0.02, 0.02)))

c.render("s03")
