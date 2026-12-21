# s05 프리비즈: 2층 복도, 교실 앞문. 3인칭 = 맞은편 교실 B 안에서 문 유리창 두 장 너머로 보는 "누군가".
# 주인공이 복도를 걸어와(옆모습) 앞문을 열고 들어간다. 이후 문 너머로 손전등 빛만 교실 안을 움직인다.
# 실행: "$BLENDER" -b --factory-startup --python 02-previz/scenes/s05.py
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402
import sets  # noqa: E402

FRAMES = c.setup("s05", "third")
room = sets.classroom(front_door_open=0.0, rear_door_open=1.0)
door_y = room["front_closed_y"]

# 주인공 동선 (x, y, yaw): 복도를 따라 +y로 걸어와 앞문 앞에서 교실 쪽(-x, yaw 90)으로 돌아 들어간다
HERO = [
    (1, (5.8, 4.6, 0)),
    (60, (5.6, door_y, 0)),
    (76, (5.6, door_y, 90)),
    (110, (5.6, door_y, 90)),     # 문 여는 동안 멈춤
    (140, (3.6, door_y, 90)),     # 문턱을 넘어 교실 안으로
    (170, (2.8, 6.2, 140)),       # 문에서 비켜나 안쪽으로 (화면 밖)
]
# 손전등이 비추는 점: 걸을 때는 앞 바닥, 문을 열 때는 문, 들어간 뒤에는 교실 안을 훑는다
AIM = [
    (1, (5.6, 9.0, 0.0)),
    (60, (5.4, 10.0, 0.0)),
    (80, (4.4, door_y, 1.0)),
    (110, (4.4, door_y, 1.0)),
    (140, (-4.0, door_y, 1.0)),
    (165, (-3.0, 3.0, 0.5)),
    (FRAMES, (0.0, 8.9, 1.5)),    # 칠판
]

body, aim = c.hero(energy=1500)
c.animate_hero(body, aim, FRAMES, lambda f: c.path(HERO, f), lambda f: c.path(AIM, f))

door = room["front_door"]
for f in range(1, FRAMES + 1):  # 앞문은 80~110프레임에 앞쪽(+y)으로 밀려 열린다
    door.location.y = door_y + c.path([(80, (0.0,)), (110, (1.0,))], f)[0]
    door.keyframe_insert("location", index=1, frame=f)

# 카메라: B 교실 안, B 문 유리창 0.55m 뒤. 8초 동안 0.2m 아주 느리게 다가간다
cam = c.static_camera((7.65, door_y, 1.45), (0.0, door_y, 1.15), lens=28)
for frame, x in ((1, 7.65), (FRAMES, 7.45)):
    cam.location.x = x
    cam.keyframe_insert("location", index=0, frame=frame)

c.render("s05")
