extends Node3D
## Rigli karakter (Sila, Alp; NPC: Nuray, Zeki, Baris). mannequin.gd ile ayni arayuz: setup(r), walking, phone_pose, seated, role.
## Kaynak: tools/3d/build_character.py -> assets/characters/*.glb. Yuzu -Z'ye bakar (manken gibi).
## Modeli olmayan roller (Final: Gorevli, Hemsire) icin main.gd mankeni kullanmaya devam eder.

# 2 ve 3 mannequin.gd'nin Gorevli / Hemsire rolleridir; burada bilerek yoklar.
const NURAY := 4
const ZEKI := 5
const BARIS := 6
const MODELS := {
	0: "res://assets/characters/sila.glb", 1: "res://assets/characters/alp.glb",
	NURAY: "res://assets/characters/nuray.glb", ZEKI: "res://assets/characters/zeki.glb", BARIS: "res://assets/characters/baris.glb",
}
const HANDSET := "res://assets/models/duvar_telefonu/ahize.glb"
const EYE_H := [1.495, 1.670]     # portre kamerasi icin goz yuksekligi (m)
const WALK_MS := {0: 0.60, 1: 0.667, NURAY: 0.583, ZEKI: 0.517, BARIS: 0.617}    # yurume klibinin yer hizi (m/sn): adim boyu / 1.2 sn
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
var talking: bool = false          # yalnizca NPC modellerinde "talk" klibi var
var ap: AnimationPlayer
var skel: Skeleton3D
var handset: Node3D
var shown: bool = false


static func has_model(r: int) -> bool:
	return MODELS.has(r) and ResourceLoader.exists(MODELS[r])


func setup(r: int) -> void:
	role = r
	var ps: PackedScene = load(MODELS[r])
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
	if seated:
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
		_play(_wanted(), BLEND if shown else 0.0)      # yeni gorunen karakter poza gecisle degil dogrudan girer
		ap.speed_scale = ground_speed / WALK_MS[role] if walking else 1.0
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
