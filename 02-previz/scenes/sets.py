"""여러 장면이 함께 쓰는 세트. 2층 교실(s05~s08)은 여기 한 곳에서만 정의한다.

교실 좌표: x -4.5(바깥 창 쪽) ~ 4.5(복도 쪽), y 0(뒤: 사물함) ~ 9(앞: 칠판), 높이 3m.
복도는 x 4.5~7.0, 그 건너편(x>7.0)이 맞은편 교실 B.
"""
import math
import os

import bpy

import common as c

FRONT_DOOR_Y = (7.0, 8.0)  # 복도 쪽 벽의 앞문
REAR_DOOR_Y = (2.4, 3.4)   # 복도 쪽 벽의 뒷문
LOCKER = (3.87, 0.35)      # 주인공이 여는 사물함(아래 줄, 복도 쪽 끝 칸)의 x, y
LOCKER_FACE_Y = 0.58
# s07·s08 폴라로이드 사진 = s03 렌더의 이 프레임(복도를 걸어가는 주인공 뒷모습이 화면 가운데)
S03_RENDER = os.path.join(c.ROOT, "02-previz", "renders", "s03.mp4")
POLAROID_FRAME = 96


def classroom(locker_open_deg=0.0, front_door_open=0.0, rear_door_open=1.0):
    """교실과 복도를 만든다. *_open은 0(닫힘)~1(열림). 장면에서 움직일 오브젝트를 dict로 돌려준다."""
    m_wall = c.mat("wall", (0.35, 0.35, 0.37))
    m_floor = c.mat("floor", (0.25, 0.23, 0.20))
    m_board = c.mat("blackboard", (0.10, 0.18, 0.13))
    m_desk = c.mat("desk", (0.40, 0.30, 0.20))
    m_chair = c.mat("chair", (0.30, 0.25, 0.20))
    m_locker = c.mat("locker", (0.28, 0.30, 0.33))
    m_locker_door = c.mat("locker_door", (0.38, 0.40, 0.43))
    m_door = c.mat("classroom_door", (0.30, 0.24, 0.18))
    # s05: 카메라 앞 B 벽은 거의 검게, 복도 건너 A 벽은 밝게 해서 B 문 유리창이 액자처럼 읽히게
    m_hall = c.mat("hall_wall", (0.60, 0.60, 0.62))
    m_dark = c.mat("dark_wall", (0.02, 0.02, 0.02))

    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 4.5, 0))
    bpy.context.object.data.materials.append(m_floor)
    c.box("ceiling", (1.25, 4.5, 3.05), (11.6, 9.4, 0.1), m_wall)

    # 바깥 창 쪽 벽: 창 세 개로 달빛이 들어온다
    outer = c.box("outer_wall", (-4.5, 4.5, 1.5), (0.2, 9.2, 3.0), m_wall)
    for y in (2.5, 5.0, 7.5):
        c.cut(outer, (-4.5, y, 1.8), (1, 1.8, 1.5))
    c.box("front_wall", (0, 9.0, 1.5), (9.2, 0.2, 3.0), m_wall)
    c.box("blackboard", (0, 8.88, 1.5), (5.0, 0.04, 1.2), m_board)  # 글씨 없음
    c.box("back_wall", (0, 0.0, 1.5), (9.2, 0.2, 3.0), m_wall)

    # 복도 쪽 벽: 앞문, 뒷문 자리 (미닫이 문짝은 벽 안쪽 면을 따라 y로 움직인다)
    hall = c.box("hall_wall", (4.5, 4.5, 1.5), (0.2, 9.2, 3.0), m_hall)
    for y0, y1 in (FRONT_DOOR_Y, REAR_DOOR_Y):
        c.cut(hall, (4.5, (y0 + y1) / 2, 1.0), (1, y1 - y0, 2.1))

    def sliding_door(name, y0, y1, opened, open_dir):
        closed_y = (y0 + y1) / 2
        leaf = c.box(name, (4.38, closed_y + open_dir * (y1 - y0) * opened, 1.05), (0.04, 0.98, 2.08), m_door)
        c.cut(leaf, (leaf.location.x, leaf.location.y, 1.45), (1, 0.5, 0.7))  # 문 유리창
        return leaf, closed_y

    front_leaf, front_closed_y = sliding_door("front_door", *FRONT_DOOR_Y, front_door_open, +1)
    rear_leaf, rear_closed_y = sliding_door("rear_door", *REAR_DOOR_Y, rear_door_open, -1)

    # 복도와 맞은편 교실 B의 벽(앞문 맞은편에 B 문 유리창)
    c.box("hall_ceiling", (5.75, 4.5, 3.05), (2.5, 9.2, 0.1), m_wall)
    b_wall = c.box("classroom_b_wall", (7.0, 4.5, 1.5), (0.2, 9.2, 3.0), m_dark)
    c.cut(b_wall, (7.0, sum(FRONT_DOOR_Y) / 2, 1.4), (1, 0.6, 0.9))

    # 책걸상 4열 x 4줄, 몇 개는 엎어져 있다. 복도 쪽(x 2.3~4.3)은 통로
    knocked = {(0, 1), (1, 2), (2, 0), (3, 3), (2, 2)}
    for ci, x in enumerate((-3.3, -1.7, -0.1, 1.5)):
        for ri, y in enumerate((2.2, 3.6, 5.0, 6.4)):
            if (ci, ri) in knocked:
                c.box("desk_down", (x + 0.2, y - 0.1, 0.3), (0.6, 0.72, 0.45), m_desk, rot=(math.radians(90), 0, math.radians(20 * (ci - ri))))
                c.box("chair_down", (x - 0.3, y - 0.6, 0.2), (0.4, 0.45, 0.4), m_chair, rot=(0, math.radians(80), 0.4))
            else:
                c.box("desk", (x, y, 0.36), (0.6, 0.45, 0.72), m_desk)
                c.box("chair", (x, y - 0.5, 0.22), (0.4, 0.4, 0.45), m_chair)

    # 뒤편 사물함: 10칸 x 2줄
    c.box("locker_body", (0, 0.35, 0.85), (8.6, 0.45, 1.7), m_locker)
    lx, _ = LOCKER
    for i in range(10):
        x = -3.87 + 0.86 * i
        for z in (0.48, 1.28):
            if abs(x - lx) < 0.01 and z < 1:
                continue
            c.box("locker_door", (x, LOCKER_FACE_Y, z), (0.8, 0.03, 0.72), m_locker_door)
    # 주인공이 여는 칸: 왼쪽 경첩으로 방 안쪽(+y)으로 열린다
    bpy.ops.object.empty_add(location=(lx - 0.4, LOCKER_FACE_Y, 0))
    hinge = bpy.context.object
    hinge.name = "locker_hinge"
    door = c.box("locker_door_target", (0, 0, 0), (0.8, 0.03, 0.72), m_locker_door)
    door.parent = hinge
    door.location = (0.4, 0, 0.48)
    hinge.rotation_euler = (0, 0, math.radians(locker_open_deg))
    # 열린 칸의 안쪽 공간이 보이게 사물함 몸체에서 파낸다
    body = bpy.data.objects["locker_body"]
    c.cut(body, (lx, LOCKER[1] + 0.05, 0.48), (0.76, 0.45, 0.68))

    c.moon(c.look_rot((1, -0.3, -0.6)), energy=1.0, world=(0.02, 0.026, 0.045))
    return {
        "front_door": front_leaf, "front_closed_y": front_closed_y,
        "rear_door": rear_leaf, "rear_closed_y": rear_closed_y,
        "locker_hinge": hinge,
    }


def tin_box(loc, lid_open_deg=0.0):
    """낡은 양철 타임캡슐 상자: 뚜껑 없는 통 + 뒤쪽(-y) 모서리 경첩의 뚜껑. (통 dict, 뚜껑 경첩)"""
    m_tin = c.mat("tin", (0.45, 0.46, 0.48), roughness=0.4)
    W, D, H, T = 0.30, 0.22, 0.14, 0.008
    bpy.ops.object.empty_add(location=loc)
    root = bpy.context.object
    root.name = "tin_box"
    parts = [
        ((0, 0, T / 2), (W, D, T)),
        ((0, -D / 2, H / 2), (W, T, H)), ((0, D / 2, H / 2), (W, T, H)),
        ((-W / 2, 0, H / 2), (T, D, H)), ((W / 2, 0, H / 2), (T, D, H)),
    ]
    for p, s in parts:
        o = c.box("tin_part", p, s, m_tin)
        o.parent = root
    bpy.ops.object.empty_add(location=(0, 0, 0))
    lid_hinge = bpy.context.object
    lid_hinge.name = "tin_lid_hinge"
    lid_hinge.parent = root
    lid_hinge.location = (0, -D / 2, H)
    lid = c.box("tin_lid", (0, 0, 0), (W + 0.01, D + 0.01, 0.01), m_tin)
    lid.parent = lid_hinge
    lid.location = (0, D / 2, 0.005)
    lid_hinge.rotation_euler = (math.radians(lid_open_deg), 0, 0)
    return root, lid_hinge


def capsule_contents(box):
    """상자 안 어린 시절 물건(색 박스)과 그 위의 폴라로이드. 사진은 s03 렌더의 POLAROID_FRAME 한 프레임. 사진 평면을 돌려준다."""
    assert os.path.exists(S03_RENDER), "s03을 먼저 렌더해야 한다 (폴라로이드 이미지)"
    # 상자 안: 어린 시절 물건(색 박스) 위에 폴라로이드
    for name, rgb, loc, size in (
        ("letter", (0.75, 0.72, 0.65), (0.0, 0.0, 0.015), (0.24, 0.16, 0.01)),
        ("toy", (0.60, 0.12, 0.10), (-0.08, 0.04, 0.04), (0.08, 0.05, 0.045)),
        ("marbles", (0.15, 0.30, 0.65), (0.09, -0.05, 0.035), (0.06, 0.06, 0.03)),
    ):
        o = c.box(name, loc, size, c.mat(name, rgb))
        o.parent = box

    bpy.ops.object.empty_add(location=(0.02, 0.0, 0.066), rotation=(0, 0, math.radians(6)))
    polaroid = bpy.context.object
    polaroid.name = "polaroid"
    polaroid.parent = box
    c.box("polaroid_frame", (0, 0, 0), (0.088, 0.107, 0.004), c.mat("polaroid_white", (0.85, 0.85, 0.82))).parent = polaroid

    # 사진: s03.mp4의 한 프레임을 가운데 정사각형으로 잘라 붙인다. 사진 위쪽이 상자 안쪽(-y)을 향한다
    img = bpy.data.images.load(S03_RENDER)
    img.source = "MOVIE"
    m_photo = bpy.data.materials.new("photo")
    m_photo.use_nodes = True
    nt = m_photo.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.image_user.frame_start = 1
    tex.image_user.frame_duration = 1  # 어느 프레임에서든 offset + 1 = POLAROID_FRAME 하나만 쓴다
    tex.image_user.frame_offset = POLAROID_FRAME - 1
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Location"].default_value = ((1 - 9 / 16) / 2, 0, 0)
    mapping.inputs["Scale"].default_value = (9 / 16, 1, 1)
    uv = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(uv.outputs["UV"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=0.079, location=(0, -0.008, 0.0025), rotation=(0, 0, math.pi))
    photo = bpy.context.object
    photo.name = "polaroid_photo"
    photo.data.materials.append(m_photo)
    photo.parent = polaroid
    return photo
