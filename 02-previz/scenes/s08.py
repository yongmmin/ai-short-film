# s08 프리비즈: 2층 교실, 뒷문 방향. 1인칭.
# 폴라로이드에서 눈을 떼고 일어서며 한 걸음 물러나 천천히 뒤돌아본다(약 130도). 열린 뒷문이 화면 가운데 오고
# 손전등이 닿으면 멈춰 숨을 죽인다. 문이 천천히 닫히고, 다 닫히는 순간 손전등이 꺼지며 블랙아웃.
# 문 너머에는 아무것도 보이지 않는다.
# 실행: "$BLENDER" -b --factory-startup --python 02-previz/scenes/s08.py
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import common as c  # noqa: E402
import sets  # noqa: E402

FRAMES = c.setup("s08", "first")
TURN_END = 100    # 뒷문을 정면에 가깝게 보며 정지
CLOSE_START = 122  # 숨을 죽인 채 1초 가까이 본 뒤 문이 닫히기 시작
BLACKOUT = 168    # 문이 다 닫히고 손전등이 꺼지는 프레임. 이후 끝까지 암전

room = sets.classroom(locker_open_deg=100, front_door_open=1.0, rear_door_open=1.0)
LX = sets.LOCKER[0]
box, _ = sets.tin_box((LX, 0.95, 0.0), lid_open_deg=110)
sets.capsule_contents(box)

# 일어서며 통로 안쪽으로 한 걸음 물러나, 사물함 쪽(yaw 180)에서 왼쪽으로 돌아 뒷문을 본다
STAND = (2.5, 1.3, 1.55)
door_center = (4.5, room["rear_closed_y"], 1.05)
yaw_door, pitch_door = c.yaw_pitch(STAND, door_center)
yaw_door %= 360  # 180 → 309처럼 한 방향으로 돌게
assert 120 < yaw_door - 180 < 140, yaw_door
KEYS = [
    (1, (LX, 1.25, 0.75, 180, -70)),    # 폴라로이드
    (12, (LX, 1.25, 0.75, 180, -68)),
    (TURN_END, (*STAND, yaw_door, pitch_door)),
]
cam, spot = c.first_person_camera(lens=28)
c.animate_first_person(
    cam, FRAMES, lambda f: c.path(KEYS, f),
    shake=lambda f: 1.2 if f < TURN_END else 0.25,  # 문을 본 뒤로는 숨을 죽여 거의 흔들리지 않는다
)

# 열려 있던 뒷문이 CLOSE_START~BLACKOUT 프레임에 천천히 닫힌다 (화면 가운데를 가로지른다)
door = room["rear_door"]
open_y, closed_y = door.location.y, room["rear_closed_y"]
for f in range(1, FRAMES + 1):
    door.location.y = c.path([(CLOSE_START, (open_y,)), (BLACKOUT, (closed_y,))], f)[0]
    door.keyframe_insert("location", index=1, frame=f)

c.flashlight_falloff(spot, FRAMES)

# 블랙아웃: 손전등, 달빛, 하늘을 한 프레임 만에 끄고 끝까지 유지 (falloff 키를 덮어쓴다)
for f in range(BLACKOUT, FRAMES + 1):
    spot.data.energy = 0.0
    spot.data.keyframe_insert("energy", frame=f)
moon = bpy.data.objects["moon"]
bg = bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"]
for target, prop in ((moon.data, "energy"), (bg, "default_value")):
    on = getattr(target, prop)
    for f, v in ((BLACKOUT - 1, on), (BLACKOUT, 0.0)):
        setattr(target, prop, v)
        target.keyframe_insert(prop, frame=f)

c.render("s08")
