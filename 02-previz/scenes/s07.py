# s07 프리비즈: 2층 교실, 사물함 앞. 1인칭.
# 상자 뚜껑을 열면 어린 시절 물건 위에 폴라로이드 한 장. 사진이 화면 높이의 절반을 채울 때까지 천천히 다가간다.
# 폴라로이드 속 이미지는 s03 렌더의 한 프레임(복도를 걸어가는 자신의 뒷모습)이다. s03을 먼저 렌더해야 한다.
# 실행: "$BLENDER" -b --factory-startup --python 02-previz/scenes/s07.py
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402
import sets  # noqa: E402

FRAMES = c.setup("s07", "first")

sets.classroom(locker_open_deg=100, front_door_open=1.0, rear_door_open=1.0)
LX = sets.LOCKER[0]
BOX = (LX, 0.95, 0.0)  # s06이 내려놓은 자리
box, lid_hinge = sets.tin_box(BOX)

photo = sets.capsule_contents(box)

bpy.context.view_layer.update()
target = photo.matrix_world.translation.copy()

# 카메라: 숙인 채 상자를 내려다보다가(뚜껑 8~40프레임에 열림), 폴라로이드 바로 위로 다가가 멈춘다.
# 28mm 세로 화각 39.8도에서 사진 틀(0.107m)이 화면 높이의 절반이 되는 거리 = 0.107 / tan(19.9도) ≈ 0.30m
STOP_H = 0.107 / math.tan(math.atan(10.125 / 28))
KEYS = [
    (1, (LX, 1.45, 1.05, 180, -62)),
    (70, (LX, 1.42, 1.02, 180, -64)),   # 뚜껑이 열린 뒤 1초 가까이 멈춤
    (165, (target.x, target.y, target.z + STOP_H, 180, -90)),
]
cam, spot = c.first_person_camera(lens=28)
spot.location = (0, 0, 0)  # 30cm 클로즈업에서는 오른손 오프셋만큼 빛이 사진을 비껴가므로 시선 중심에 맞춘다
c.animate_first_person(cam, FRAMES, lambda f: c.path(KEYS, f), shake=lambda f: 0.25 if 40 <= f <= 70 or f >= 165 else 0.5)

for f in range(1, FRAMES + 1):
    lid_hinge.rotation_euler = (math.radians(c.path([(8, (0,)), (40, (110,))], f)[0]), 0, 0)
    lid_hinge.keyframe_insert("rotation_euler", frame=f)

c.flashlight_falloff(spot, FRAMES)
c.render("s07")
