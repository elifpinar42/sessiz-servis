extends Node3D
## Rigli karakterler. mannequin.gd ile ayni arayuz: setup(r), walking, phone_pose, seated, role.
## Kaynak: tools/3d/build_character.py -> assets/characters/*.glb. Yuzu -Z'ye bakar (manken gibi).

const NURAY := 4
const ZEKI := 5
const BARIS := 6
# ad -> [kimlik, yurume klibinin yer hizi (m/sn): taban modelin adim boyu / 1.2 sn]
const CAST := {
	"sila": [0, 0.60], "alp": [1, 0.667], "gorevli": [2, 0.617], "hemsire": [3, 0.583], "nuray": [4, 0.583], "zeki": [5, 0.517], "baris": [6, 0.617],
	"aysel": [7, 0.583], "rifat": [8, 0.617], "ece": [9, 0.60], "haluk": [10, 0.517], "nehir": [11, 0.60], "orhan": [12, 0.517], "defne": [13, 0.60],
	"hatice": [14, 0.583], "cemal": [15, 0.517], "meltem": [16, 0.583], "gul": [17, 0.60], "tuna": [18, 0.617],
	"hasta_e": [19, 0.617], "hasta_k": [20, 0.583], "alp_hasta": [21, 0.617],
}
const HANDSET := "res://assets/models/duvar_telefonu/ahize.glb"
const EYE_H := [1.495, 1.670]     # portre kamerasi icin goz yuksekligi (m)
const SEAT_Y := -0.418           # Alp otururken dugumun y'si: ayak tabanlari zeminde kalir
const BLEND := 0.25

var role: int = 0
var walking: bool = false
var ground_speed: float = 0.56     # sahnedeki ilerleme hizi; ayak kaymasin diye klip hizi buna uyar
var phone_pose: bool = false:
	set(v):
		phone_pose = v
		if handset != null:
			handset.visible = v
var seated: bool = false
var talking: bool = false          # "talk" klibi Sila ve Alp disindaki herkeste var
var pose: String = ""              # bos degilse bu klip oynar (situp, bend)
var walk_ms: float = 0.6
var blend: float = BLEND
var ap: AnimationPlayer
var skel: Skeleton3D
var handset: Node3D
var shown: bool = false
var wake: float = 0.0              # K2 hastalari: 0 uyuyor, 1 gozleri acik ve basi kalkik
var _wake_base: Dictionary = {}    # kemik -> uyanma baslarkenki yerel donus


## Gozler once acilir, sonra bas ve omuzlar yastiktan kalkar. Yalnizca "uyan" hedefi olan modellerde.
func _apply_wake() -> void:
	if wake <= 0.0 and _wake_base.is_empty():
		return
	for mi: MeshInstance3D in skel.find_children("*", "MeshInstance3D", true, false):
		var k := mi.find_blend_shape_by_name("uyan")
		if k >= 0:
			mi.set_blend_shape_value(k, smoothstep(0.0, 0.45, wake))
	for q in [["spine_03", 9.0], ["neck_01", 14.0], ["head", 12.0]]:
		var b := skel.find_bone(q[0])
		if not _wake_base.has(b):
			_wake_base[b] = skel.get_bone_pose_rotation(b)
		var up := skel.get_bone_global_pose(skel.get_bone_parent(b)).basis.get_rotation_quaternion()
		var lift := Quaternion(Vector3.RIGHT, deg_to_rad(q[1]) * smoothstep(0.35, 1.0, wake))
		skel.set_bone_pose_rotation(b, up.inverse() * lift * up * _wake_base[b])
	if wake <= 0.0:
		_wake_base = {}


func eyes_open() -> float:
	for mi: MeshInstance3D in skel.find_children("*", "MeshInstance3D", true, false):
		var k := mi.find_blend_shape_by_name("uyan")
		if k >= 0:
			return mi.get_blend_shape_value(k)
	return 0.0


static func id_of(v: Variant) -> int:
	return int(CAST[v][0]) if v is String else int(v)


static func name_of(r: int) -> String:
	for n in CAST:
		if int(CAST[n][0]) == r:
			return n
	return ""


static func path_of(r: int) -> String:
	return "res://assets/characters/%s.glb" % name_of(r)


static func has_model(r: int) -> bool:
	return name_of(r) != "" and ResourceLoader.exists(path_of(r))


func setup(r: int) -> void:
	role = r
	var ps: PackedScene = load(path_of(r))
	walk_ms = float(CAST[name_of(r)][1])
	var body: Node3D = ps.instantiate()
	body.rotation_degrees.y = 180.0      # glTF +Z'ye bakar
	add_child(body)
	ap = body.find_children("*", "AnimationPlayer", true, false)[0]
	skel = body.find_children("*", "Skeleton3D", true, false)[0]
	for n in ap.get_animation_list():
		ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	if ResourceLoader.exists(HANDSET) and skel.find_bone("ahize_r") >= 0:
		var at := BoneAttachment3D.new()
		at.bone_name = "ahize_r"
		skel.add_child(at)
		handset = (load(HANDSET) as PackedScene).instantiate()
		handset.visible = phone_pose
		handset.rotation_degrees.x = 90.0      # kemik ekseni Blender'dan (Z yukari), GLB ise Y yukari
		at.add_child(handset)
	_play(_wanted(), 0.0)


func _wanted() -> String:
	if pose != "" and ap.has_animation(pose):
		return pose
	if seated and ap.has_animation("sit"):
		return "sit"
	if walking:
		return "walk"
	if talking and ap.has_animation("talk"):
		return "talk"
	return "phone" if phone_pose and ap.has_animation("phone") else "idle"


func _play(n: String, blend: float) -> void:
	if ap.current_animation != n:
		ap.play(n, blend)


func _process(_d: float) -> void:
	# gorunmezken iskelet hesaplanmaz
	var vis := is_visible_in_tree()
	ap.active = vis
	if vis:
		_play(_wanted(), blend if shown else 0.0)      # yeni gorunen karakter poza gecisle degil dogrudan girer
		ap.speed_scale = ground_speed / walk_ms if walking else 1.0
		_apply_wake()                                  # AnimationPlayer'dan sonra calisir
	shown = vis


## Istenen poza gecissiz, ayni karede girer (kamera kesmeleri icin).
func snap_pose() -> void:
	ap.active = true
	_play(_wanted(), 0.0)
	ap.advance(0.0)
	shown = true


## Ahize kordonunun cikis noktasi (agizligin alt ucu), dunya koordinati.
func cord_point() -> Vector3:
	var b := skel.find_bone("ahize_r")
	if b < 0:
		return global_transform * Vector3(0, 1.4, 0)
	return skel.global_transform * skel.get_bone_global_pose(b) * Vector3(0.0, 0.0, -0.104)
