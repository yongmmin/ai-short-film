"""프리비즈 장면 스크립트 공용 도구. 각 sNN.py가 `import common`으로 쓴다.

좌표 규칙: z가 위, 단위는 m. 방향(yaw)은 도(degree)로 0 = +y, 양수 = 반시계(왼쪽으로 돈다).
"""
import json
import math
import os

import bpy
from mathutils import Euler, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EYE = 1.6  # 1인칭 눈높이


def setup(shot_id, pov):
    """shots.json에서 장면을 찾아 빈 씬을 만들고 프레임 수를 돌려준다. 길이는 shots.json이 기준."""
    with open(os.path.join(ROOT, "01-story", "shots.json"), encoding="utf-8") as f:
        shots = json.load(f)
    shot = next(s for s in shots["scenes"] if s["id"] == shot_id)
    assert shot["pov"] == pov, f"{shot_id}의 pov는 {shot['pov']}다"
    frames = shot["durationSec"] * shots["fps"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, frames
    scene.render.fps = shots["fps"]
    # 이동은 대부분 등속이므로 새 키프레임은 직선 보간 (factory-startup이라 저장되지 않음)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    return frames


def mat(name, rgb, emit=0.0, roughness=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


def box(name, loc, size, material=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    if material:
        o.data.materials.append(material)
    return o


def cut(obj, loc, size):
    """obj에서 박스 모양 구멍(문, 창)을 뚫는다. 구멍 박스는 렌더에 안 나오고, obj가 움직이면 따라간다."""
    c = box(f"{obj.name}_hole", loc, size)
    c.hide_render = True
    c.display_type = "WIRE"
    bpy.context.view_layer.update()
    c.parent = obj
    c.matrix_parent_inverse = obj.matrix_world.inverted()
    m = obj.modifiers.new("hole", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = c
    return obj


def moon(rotation, energy=0.35, world=(0.006, 0.009, 0.02)):
    """달빛(약한 푸른 방향광)과 아주 어두운 하늘. rotation은 라디안 Euler."""
    bpy.ops.object.light_add(type="SUN", rotation=rotation)
    sun = bpy.context.object
    sun.name = "moon"
    sun.data.energy = energy
    sun.data.color = (0.55, 0.68, 1.0)
    w = bpy.data.worlds.new("night")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*world, 1)
    bpy.context.scene.world = w
    return sun


def look_rot(direction):
    """-Z(카메라·라이트가 보는 축)를 direction으로 돌리는 Euler."""
    return Vector(direction).to_track_quat("-Z", "Y").to_euler()


def cam_rot(yaw, pitch=0.0, roll=0.0):
    """yaw/pitch/roll(도)로 카메라 회전. 프레임마다 계산해도 180도 근처에서 뒤집히지 않는다."""
    return Euler((math.radians(90 + pitch), math.radians(roll), math.radians(yaw)))


def yaw_pitch(frm, to):
    d = Vector(to) - Vector(frm)
    return math.degrees(math.atan2(-d.x, d.y)), math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))


def path(keys, f, smooth=True):
    """[(frame, (값...)), ...]를 따라 f 시점의 값을 낸다. smooth면 키마다 감속·가속, 아니면 등속."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            t = (f - f0) / (f1 - f0)
            if smooth:
                t = t * t * (3 - 2 * t)
            return tuple(a + (b - a) * t for a, b in zip(v0, v1))
    return keys[-1][1]


def handheld(f, amp=1.0):
    """1인칭 핸드헬드 흔들림 (dx, dy, dz, dyaw, dpitch, droll). 주기가 다른 사인의 합이라 매번 같은 결과."""
    def s(*terms):
        return amp * sum(a * math.sin(f * w + p) for a, w, p in terms)
    return (
        s((0.004, 0.23, 0.0), (0.002, 0.61, 1.1)),
        s((0.003, 0.19, 2.0), (0.002, 0.47, 0.4)),
        s((0.004, 0.29, 0.7), (0.002, 0.71, 2.6)),
        s((0.35, 0.17, 0.3), (0.15, 0.53, 1.9)),
        s((0.30, 0.21, 1.4), (0.12, 0.67, 0.2)),
        s((0.30, 0.13, 2.2), (0.10, 0.59, 1.0)),
    )


def first_person_camera(lens=28, energy=120, spot_deg=40):
    """1인칭 카메라. 손전등은 카메라에 붙인 스포트 라이트로, 카메라가 보는 방향을 비춘다."""
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.name = "camera"
    cam.data.lens = lens
    cam.data.sensor_width = 36
    cam.data.clip_start = 0.05
    bpy.context.scene.camera = cam
    bpy.ops.object.light_add(type="SPOT")
    spot = bpy.context.object
    spot.name = "flashlight"
    spot.parent = cam
    spot.location = (0.12, -0.15, 0)  # 오른손 높이, 눈보다 약간 아래
    spot.data.energy = energy
    spot.data.spot_size = math.radians(spot_deg)
    spot.data.spot_blend = 0.5
    spot.data.color = (1.0, 0.92, 0.75)
    spot.data.shadow_soft_size = 0.02
    return cam, spot


def animate_first_person(cam, frames, pose, shake=1.0):
    """pose(f) -> (x, y, z, yaw, pitch)에 핸드헬드 흔들림을 더해 매 프레임 키를 넣는다.
    shake는 숫자 또는 f -> 숫자. 숨을 죽이는 순간에 줄이면 얼어붙은 느낌이 난다."""
    for f in range(1, frames + 1):
        x, y, z, yaw, pitch = pose(f)
        dx, dy, dz, dyaw, dpitch, droll = handheld(f, shake(f) if callable(shake) else shake)
        cam.location = (x + dx, y + dy, z + dz)
        cam.rotation_euler = cam_rot(yaw + dyaw, pitch + dpitch, droll)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)


def flashlight_falloff(spot, frames, ref=2.5):
    """가까운 면이 하얗게 날아가지 않게, 손전등이 비추는 첫 면까지 거리에 맞춰 세기를 줄인다.
    ref(m)보다 가까우면 받는 밝기가 ref에서와 같아진다. 모든 오브젝트와 애니메이션을 만든 뒤, 렌더 직전에 부른다."""
    scene = bpy.context.scene
    base = spot.data.energy
    dists = []
    for f in range(1, frames + 1):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        origin = spot.matrix_world.translation.copy()
        direction = (spot.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
        d, start = ref, origin
        for _ in range(8):  # 렌더에 안 나오는 구멍 박스는 건너뛴다
            hit, loc, _, _, obj, _ = scene.ray_cast(dg, start, direction)
            if not hit:
                break
            if obj.hide_render:
                start = loc + direction * 1e-3
                continue
            d = (loc - origin).length
            break
        dists.append(d)
    for f in range(1, frames + 1):
        window = dists[max(0, f - 3): f + 2]  # 앞뒤 2프레임 평균: 모서리를 지날 때 깜빡이지 않게
        d = sum(window) / len(window)
        spot.data.energy = base * min(1.0, max(d / ref, 0.1) ** 2)
        spot.data.keyframe_insert("energy", frame=f)
    scene.frame_set(1)


def hero(energy=600):
    """3인칭 주인공: 주황 박스 하나 + 손전등 방향 원뿔과 스포트 라이트. aim 엠프티를 움직이면 손전등이 따라간다."""
    m_hero = mat("hero", (0.95, 0.45, 0.10), emit=0.4)  # 어둠 속에서도 위치가 읽히게
    m_beam = mat("beam", (1.0, 0.9, 0.5), emit=3.0)
    body = box("hero", (0, 0, 0.875), (0.5, 0.3, 1.75), m_hero)

    bpy.ops.object.empty_add(location=(0, 0, 0.35))
    rig = bpy.context.object
    rig.name = "flashlight_rig"
    rig.parent = body
    bpy.ops.object.empty_add(location=(0, 0, 0))
    aim = bpy.context.object
    aim.name = "flashlight_aim"
    track = rig.constraints.new("TRACK_TO")
    track.target = aim
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    bpy.ops.mesh.primitive_cone_add(radius1=0.25, radius2=0.0, depth=0.8)
    beam = bpy.context.object
    beam.name = "flashlight_cone"
    beam.data.materials.append(m_beam)
    beam.parent = rig
    beam.location = (0, 0, -0.6)  # 꼭지점이 몸 앞, 넓은 쪽이 비추는 방향
    beam.visible_shadow = False  # 원뿔이 스포트라이트를 가리지 않게

    bpy.ops.object.light_add(type="SPOT")
    spot = bpy.context.object
    spot.name = "flashlight"
    spot.parent = rig
    spot.location = (0, 0, -0.4)  # 주인공 박스 밖
    spot.data.energy = energy
    spot.data.spot_size = math.radians(28)
    spot.data.spot_blend = 0.4
    spot.data.color = (1.0, 0.92, 0.75)
    return body, aim


def animate_hero(body, aim, frames, pose, target):
    """pose(f) -> (x, y, yaw), target(f) -> 손전등이 비추는 점. 매 프레임 키를 넣는다."""
    for f in range(1, frames + 1):
        x, y, yaw = pose(f)
        body.location = (x, y, 0.875)
        body.rotation_euler = (0, 0, math.radians(yaw))
        aim.location = target(f)
        body.keyframe_insert("location", frame=f)
        body.keyframe_insert("rotation_euler", frame=f)
        aim.keyframe_insert("location", frame=f)


def static_camera(loc, look_at, lens):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.name = "camera"
    cam.data.lens = lens
    cam.data.sensor_width = 36
    cam.rotation_euler = look_rot(Vector(look_at) - Vector(loc))
    bpy.context.scene.camera = cam
    return cam


def render(shot_id, samples=16):
    """960x540, 24fps, EEVEE로 02-previz/renders/sNN.mp4에 렌더한다."""
    scene = bpy.context.scene
    out = os.path.join(ROOT, "02-previz", "renders", f"{shot_id}.mp4")
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = samples
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    img = scene.render.image_settings
    if hasattr(img, "media_type"):
        img.media_type = "VIDEO"
    img.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.filepath = out
    scene.render.use_file_extension = False
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.render.render(animation=True)
    assert os.path.exists(out), f"렌더 결과가 없다: {out}"
    print(f"[{shot_id}] rendered {scene.frame_end} frames -> {out}")
