# s06 프리비즈: 2층 교실 내부. 1인칭.
# 앞문으로 들어와 칠판을 잠깐 스치고, 엎어진 책걸상 옆 통로를 따라 뒤편 사물함으로 간다.
# 사물함 앞에서 멈췄다가 숙여 아래 줄 끝 칸을 열고 양철 상자를 꺼내 바닥에 내려놓는다.
# 실행: "$BLENDER" -b --factory-startup --python 02-previz/scenes/s06.py
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402
import sets  # noqa: E402

FRAMES = c.setup("s06", "first")
EYE = c.EYE
room = sets.classroom(front_door_open=1.0, rear_door_open=1.0)
LX, LY = sets.LOCKER
BOX_IN = (LX, LY + 0.02, 0.13)       # 사물함 칸 안
BOX_OUT = (LX, 0.95, 0.0)            # 꺼내서 사물함 앞 바닥에 (s07이 이어받는 위치)
box, _ = sets.tin_box(BOX_IN)

yaw_bb, pitch_bb = c.yaw_pitch((3.6, 7.5, EYE), (0.0, 8.9, 1.5))
CROUCH = 1.15
PAUSE = (108, 130)  # 사물함 앞에서 멈추고 숨을 죽인다
KEYS = [
    (1, (3.6, 7.5, EYE, yaw_bb, pitch_bb)),          # 칠판을 잠깐 스침 (글씨 없음)
    (18, (3.55, 7.2, EYE, yaw_bb + 8, -10)),
    (45, (3.45, 6.0, EYE, 160, -28)),                # 통로로 돌아서며 책걸상과 바닥
    (85, (3.4, 3.8, EYE, 145, -24)),                 # 한 번만 천천히 훑는다
    (PAUSE[0], (LX, 1.7, EYE, 180, -22)),            # 뒤편 사물함
    (PAUSE[1], (LX, 1.65, EYE, 180, -20)),
    (142, (LX, 1.2, CROUCH, 180, -38)),              # 숙임
    (165, (LX, 1.2, CROUCH, 180, -40)),
    (FRAMES, (LX, 1.3, CROUCH, 180, -50)),           # 바닥에 내려놓은 상자
]
cam, spot = c.first_person_camera(lens=28)
c.animate_first_person(cam, FRAMES, lambda f: c.path(KEYS, f), shake=lambda f: 0.3 if PAUSE[0] <= f <= PAUSE[1] else 1.0)

hinge = room["locker_hinge"]
for f in range(1, FRAMES + 1):
    hinge.rotation_euler = (0, 0, math.radians(c.path([(146, (0,)), (160, (100,))], f)[0]))  # 사물함 문 열림
    hinge.keyframe_insert("rotation_euler", frame=f)
    box.location = c.path([(164, BOX_IN), (178, (LX, 0.9, 0.35)), (FRAMES, BOX_OUT)], f)  # 꺼내서 내려놓음
    box.keyframe_insert("location", frame=f)

c.flashlight_falloff(spot, FRAMES)
c.render("s06")
