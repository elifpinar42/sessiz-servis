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
# El uzatma: hedef her karede sorulur (dunya noktasi); parmak ucu hedefe gider, govde egilir.
var reach: Dictionary = {}         # "r" / "l" -> Callable() -> Vector3
var reach_w: float = 0.0
var lean: float = 0.0              # derece
var held: Node3D                   # parmak ucunda tasinan nesne (sag el)
var held_off: Variant = null       # Vector3: nesne kisinin yonune gore tutulur; null: ampul tutusu
var held_rot: Vector3 = Vector3.ZERO
# Yuz: goz kirpma kendiliginden; ifade yalnizca kaynaktaki sahne notundan gelir ("gulumser", "korkuyla").
var mood: String = ""              # "", "gulumse", "kaygi"
var _faces: Array = []             # [mesh, {hedef: sira}]
var _face_w: Dictionary = {"gulumse": 0.0, "kaygi": 0.0}
var _say: Array = []               # dudak: [bitis sn, agiz acikligi, yuvarlaklik]; yalnizca kendi repligi ekrandayken dolu
var _say_t: float = 0.0
var _lip: Vector2 = Vector2.ZERO   # o anki (agiz, yuvar)
var grip: bool = false             # eller bir cubugu kavrar: avuc asagi, parmaklar cubugun cevresinde
var grip_bar: Array = []           # [sag nokta, sol nokta] (govdeye gore)
var grip_err: float = 0.0          # kavrama surerken avuc ile cubuk arasindaki en buyuk uzaklik (testler okur)
var grip_n: int = 0
var _blink_in: float = 2.0
var _ik: Dictionary = {}           # kemik -> [klipten gelen donus, bizim yazdigimiz]


## Klibin o karedeki donusu. Klip bu kemige yazmiyorsa kendi yazdigimizin ustune eklememek icin eskisi kullanilir.
func _clip_rot(b: int) -> Quaternion:
	var now := skel.get_bone_pose_rotation(b)
	if _ik.has(b) and now.is_equal_approx(_ik[b][1]):
		return _ik[b][0]
	return now


func _ik_set(b: int, clip: Quaternion, q: Quaternion) -> void:
	skel.set_bone_pose_rotation(b, q)
	_ik[b] = [clip, skel.get_bone_pose_rotation(b)]


func _turn(b: int, by: Quaternion, clip: Quaternion) -> void:      # iskelet uzayinda dondurur
	var up := skel.get_bone_global_pose(skel.get_bone_parent(b)).basis.get_rotation_quaternion()
	_ik_set(b, clip, up.inverse() * by * up * clip)


func tip(side: String = "r") -> Vector3:
	return skel.global_transform * skel.get_bone_global_pose(skel.find_bone("index_02_" + side)).origin


var _tips: Dictionary = {}         # bu karede uzanma bittikten sonraki el yerleri


## Baska bir kisinin eline uzanirken: o kisi bu karede henuz islenmemis olabilir, son bitmis konum okunur.
func tip_now(side: String = "r") -> Vector3:
	return _tips.get(side, tip(side))


func bone(n: String) -> Vector3:
	return skel.global_transform * skel.get_bone_global_pose(skel.find_bone(n)).origin


## Onluk cebi (govdeye gore): 19.4c ve 19.5'te kartpostalin girdigi / ciktigi yer.
func pocket() -> Vector3:
	return global_transform * Vector3(0.13, 0.94, -0.17)


## Agiz (bas kemigine gore): K2'de ampulun goturuldugu nokta.
func lips() -> Vector3:
	var g := skel.get_bone_global_pose(skel.find_bone("head"))
	var rest := skel.get_bone_global_rest(skel.find_bone("head"))
	return skel.global_transform * (g * (rest.affine_inverse() * (rest.origin + Vector3(0, -0.022, 0.13))))


func _apply_reach() -> void:
	if reach_w <= 0.0 and _ik.is_empty():
		return
	var w := smoothstep(0.0, 1.0, reach_w)
	for q in [["spine_01", 0.5], ["spine_03", 0.5]]:
		var b := skel.find_bone(q[0])
		_turn(b, Quaternion(Vector3.RIGHT, deg_to_rad(lean * q[1]) * w), _clip_rot(b))
	for side in ["r", "l"]:
		var up := skel.find_bone("upperarm_" + side)
		var low := skel.find_bone("lowerarm_" + side)
		var c0 := _clip_rot(up)
		var c1 := _clip_rot(low)
		_ik_set(up, c0, c0)
		_ik_set(low, c1, c1)
		if not reach.has(side) or w <= 0.0:
			continue
		var at: Vector3 = skel.global_transform.affine_inverse() * (reach[side].call() as Vector3)
		var s := skel.get_bone_global_pose(up).origin
		var e := skel.get_bone_global_pose(low).origin
		var tb := skel.find_bone(("hand_" if grip else "index_02_") + side)
		var h := skel.get_bone_global_pose(tb).origin
		var a := s.distance_to(e)
		var f := e.distance_to(h)
		var d := at - s
		var n := d.normalized()
		var l := clampf(d.length(), absf(a - f) + 0.02, a + f - 0.005)
		var along := (a * a - f * f + l * l) / (2.0 * l)
		var out := Vector3(-0.5 if side == "r" else 0.5, -1.0, -0.3)      # dirsek asagi ve disa
		out = (out - n * out.dot(n)).normalized()
		var elbow := s + n * along + out * sqrt(maxf(0.0, a * a - along * along))
		_turn(up, Quaternion.IDENTITY.slerp(Quaternion((e - s).normalized(), (elbow - s).normalized()), w), c0)
		e = skel.get_bone_global_pose(low).origin
		h = skel.get_bone_global_pose(tb).origin
		_turn(low, Quaternion.IDENTITY.slerp(Quaternion((h - e).normalized(), (s + n * l - e).normalized()), w), c1)
		if grip:
			_wrap(side, w)
	if grip and w >= 1.0:
		grip_n += 1
		for k in 2:
			grip_err = maxf(grip_err, palm("rl"[k]).distance_to(to_global(grip_bar[k] + GRIP_UP)))
	if reach_w <= 0.0:
		for b: int in _ik:
			skel.set_bone_pose_rotation(b, _clip_rot(b))
		_ik = {}
		grip = false


const GRIP_UP := Vector3(0, 0.026, 0)       # avuc ici cubugun ustune oturur: el kemigi cubuk ekseninin bu kadar ustunde
const GRIP_DIR := Vector3(0, -0.26, -0.97)  # el sirtinin yonu (govdeye gore)


func palm(side: String) -> Vector3:
	return bone("hand_" + side).lerp(bone("middle_01_" + side), 0.80)


## Iki el cubugun uzerinde: noktalar govdeye gore, arac kisiyle birlikte gider.
func hold_bar(half: float, y: float, z: float, tilt: float) -> void:
	grip = true
	grip_bar = [Vector3(half, y, z), Vector3(-half, y, z)]
	grip_err = 0.0
	grip_n = 0
	lean = tilt
	reach = {}
	for k in 2:
		var side: String = "rl"[k]
		var len_ := 0.8 * bone("hand_" + side).distance_to(bone("middle_01_" + side))
		var at: Vector3 = grip_bar[k] + GRIP_UP - GRIP_DIR.normalized() * len_
		reach[side] = func() -> Vector3: return to_global(at)
	reach_w = 1.0


## Kavrama: avuc asagi bakar, parmaklar cubugun cevresine kivrilir.
func _wrap(side: String, w: float) -> void:
	var b := skel.find_bone("hand_" + side)
	var c := _clip_rot(b)
	_ik_set(b, c, c)
	var at := func(n: String) -> Vector3: return skel.get_bone_global_pose(skel.find_bone(n + "_" + side)).origin
	var to_skel := skel.global_basis.orthonormalized().inverse() * global_basis.orthonormalized()
	var f0: Vector3 = ((at.call("middle_01") as Vector3) - (at.call("hand") as Vector3)).normalized()
	var s0: Vector3 = (at.call("index_01") as Vector3) - (at.call("pinky_01") as Vector3)
	s0 = (s0 - f0 * s0.dot(f0)).normalized()
	var f1 := (to_skel * GRIP_DIR).normalized()
	var s1 := to_skel * Vector3(-1.0 if side == "r" else 1.0, 0, 0)
	s1 = (s1 - f1 * s1.dot(f1)).normalized()
	var turn := Basis(f1, s1, f1.cross(s1)) * Basis(f0, s0, f0.cross(s0)).inverse()
	_turn(b, Quaternion.IDENTITY.slerp(turn.get_rotation_quaternion(), w), c)
	var axis := f1.cross(to_skel * Vector3.DOWN).normalized()
	for q in [["index", 0.0], ["middle", 2.0], ["ring", 4.0], ["pinky", 6.0]]:
		for j in 3:
			var fb := skel.find_bone("%s_0%d_%s" % [q[0], j + 1, side])
			if fb >= 0:
				_turn(fb, Quaternion(axis, deg_to_rad(float([38.0, 62.0, 42.0][j]) + float(q[1])) * w), _clip_rot(fb))


## Saglik ekibi: ayni govde, baska kiyafet rengi ve maske (yeni model degil).
func disguise(top: Color, trousers: Color) -> void:
	for mi: MeshInstance3D in skel.find_children("*", "MeshInstance3D", true, false):
		for k in mi.mesh.get_surface_count():
			var sm := mi.mesh.surface_get_material(k) as StandardMaterial3D
			if sm == null or not String(sm.resource_name) in ["scrub", "kapsonlu", "is_pantolonu"]:
				continue
			sm = sm.duplicate()
			sm.albedo_color = trousers if sm.resource_name == "is_pantolonu" else top
			mi.set_surface_override_material(k, sm)
	var hb := skel.find_bone("head")
	var at := BoneAttachment3D.new()
	at.bone_name = "head"
	skel.add_child(at)
	var mask := MeshInstance3D.new()
	var sp := SphereMesh.new()
	sp.radius = 0.5
	sp.height = 1.0
	mask.mesh = sp
	var mm := StandardMaterial3D.new()
	mm.albedo_color = Color(0.62, 0.78, 0.84)
	mm.roughness = 0.9
	mask.material_override = mm
	var rest := skel.get_bone_global_rest(hb)
	mask.transform = rest.affine_inverse() * Transform3D(Basis.from_scale(Vector3(0.118, 0.095, 0.125)), rest.origin + Vector3(0, -0.025, 0.07))
	at.add_child(mask)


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
	process_priority = 1                  # AnimationPlayer'dan sonra: klip, uyanma ve el uzatmanin ustune yazmasin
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
	for mi: MeshInstance3D in skel.find_children("*", "MeshInstance3D", true, false):
		var has := {}
		for k in ["kirp", "gulumse", "kaygi", "agiz", "yuvar"]:
			if mi.find_blend_shape_by_name(k) >= 0:
				has[k] = mi.find_blend_shape_by_name(k)
		if not has.is_empty():
			_faces.append([mi, has])
	_blink_in = randf_range(0.5, 4.0)
	_play(_wanted(), 0.0)


static func mood_of(text: String) -> String:
	if not text.begins_with("("):
		return ""
	var note := text.substr(1, text.find(")") - 1).to_lower()
	if "donar" in note:                # "gulumsemesi hafifce donar"
		return ""
	for k in ["gülüms", "gülerek", "gülüş"]:
		if k in note:
			return "gulumse"
	for k in ["kork", "titre", "yaş", "gözleri dol", "ağlayarak", "zorlukla", "yüzü çözülür"]:
		if k in note and not "yavaş" in note:
			return "kaygi"
	return ""


## Dudak hareketi: harflerden (Turkce okundugu gibi yazilir). Parantezli sahne notlari soylenmez; isaretlerde agiz kapanir.
## secs: konusmanin suresi (ses dosyasi varsa onun uzunlugu).
func speak(text: String, secs: float) -> void:
	hush()
	var t := ""
	var par := 0
	for ch in text:
		par += 1 if ch == "(" else 0
		if par == 0:
			t += ch
		par -= 1 if ch == ")" and par > 0 else 0
	t = t.strip_edges().replace("I", "ı").replace("İ", "i").to_lower()      # atilan nottan kalan bosluk konusmayi geciktirmesin
	var at := 0.0
	for ch in t:
		var d := 1.0
		var o := 0.14
		var r := 0.0
		if ch in "ae":
			o = 1.0 if ch == "a" else 0.72
			d = 1.5
		elif ch in "oöuü":
			o = 0.42 if ch in "oö" else 0.16
			r = 0.85 if ch in "oö" else 1.0
			d = 1.5
		elif ch in "ıi":
			o = 0.34
			d = 1.3
		elif ch in "bmp":
			o = 0.0
			d = 1.1
		elif ch in "fv":
			o = 0.06
		elif ch in ".…!?;:":
			o = 0.0
			d = 5.0
		elif ch in ",—–":
			o = 0.0
			d = 3.0
		elif ch == " " or ch == "\n":
			o = 0.05
			d = 0.6
		elif ch in "\"'«»“”△○":
			continue
		at += d
		_say.append([at, o, r])
	while not _say.is_empty() and float(_say[-1][1]) <= 0.05:       # sondaki nokta bekletmez
		_say.pop_back()
	if _say.is_empty():
		return
	var k := secs / float(_say[-1][0])
	for q in _say:
		q[0] = float(q[0]) * k


func hush() -> void:
	_say = []
	_say_t = 0.0


## Ses dosyasi yokken konusma suresi: saniyede ~15 harf, satir ekranda kaldigi sureyi asmaz.
static func speech_secs(text: String, shown_for: float) -> float:
	var n := text.length()
	if text.begins_with("("):
		n -= text.find(")") + 1
	return clampf(n / 15.0, 0.25, maxf(0.3, shown_for - 0.35))


func speaking() -> bool:
	return not _say.is_empty()


func _apply_lips(dt: float) -> void:
	var to := Vector2.ZERO
	if not _say.is_empty():
		_say_t += dt
		while not _say.is_empty() and _say_t > float(_say[0][0]):
			_say.pop_front()
		if not _say.is_empty():
			to = Vector2(float(_say[0][1]), float(_say[0][2]))
	_lip = _lip.lerp(to, 1.0 - exp(-dt * 18.0))
	if _say.is_empty() and _lip.length() < 0.004:
		_lip = Vector2.ZERO
	var w := {"agiz": _lip.x * (1.0 - 0.6 * _lip.y), "yuvar": _lip.y}
	for f in _faces:
		for n: String in w:
			if f[1].has(n):
				(f[0] as MeshInstance3D).set_blend_shape_value(f[1][n], w[n])


func _apply_face(dt: float) -> void:
	if _faces.is_empty():
		return
	_apply_lips(dt)
	_blink_in -= dt
	if _blink_in < -0.20:
		_blink_in = randf_range(2.2, 6.0)
	var shut := clampf(1.0 - absf(_blink_in + 0.09) / 0.09, 0.0, 1.0)      # 0.18 sn'lik tek kirpma
	for m in _face_w:
		_face_w[m] = move_toward(_face_w[m], 1.0 if mood == m else 0.0, dt * 2.5)
	for f in _faces:
		var mi: MeshInstance3D = f[0]
		if f[1].has("kirp"):
			mi.set_blend_shape_value(f[1]["kirp"], shut)
		for m in _face_w:
			if f[1].has(m):
				mi.set_blend_shape_value(f[1][m], _face_w[m])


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


func _process(dt: float) -> void:
	# gorunmezken iskelet hesaplanmaz
	var vis := is_visible_in_tree()
	ap.active = vis
	if vis:
		_play(_wanted(), blend if shown else 0.0)      # yeni gorunen karakter poza gecisle degil dogrudan girer
		ap.speed_scale = ground_speed / walk_ms if walking else 1.0
		_apply_face(dt)
		_apply_wake()                                  # AnimationPlayer'dan sonra calisir
		_apply_reach()
		_tips = {"r": tip("r"), "l": tip("l")}
		if held != null and held_off != null:
			held.global_basis = global_basis.orthonormalized() * Basis.from_euler(held_rot * (PI / 180.0))
			held.global_position = tip("r") + global_basis * (held_off as Vector3)
		elif held != null:
			held.global_position = tip("r") + Vector3(0.0, 0.03, 0.0)      # boynu asagi, dudaga bakar
			held.global_basis = Basis(Vector3.BACK, PI - 0.5)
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
