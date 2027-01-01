extends Node3D
## Hastane zemin kat koridoru + arsiv odasi. Iki zaman (Yil 0 / Yil 1) ayni geometri, farkli doku/isik/esya.
## Esyalar: Poly Haven (CC0) glTF + bu oyun icin uretilen GLB'ler (tools/3d/build_props.py). Mimari duz yuzeyler PBR dokulu.

const CZ := -11.7            # dolap govdesi merkez z
const DOOR_Z := -11.4        # kapak mentesesi z
const PHONE_POS := Vector3(2.7, 1.45, -12.0)   # duvar telefonu, kuzey duvari

var door_pivot: Node3D
var btn_nodes: Array = []
var sym_nodes: Array = []
var lamps: Array = []
var flicker_lamp: OmniLight3D
var env: Environment
var y1_nodes: Array = []
var y0_nodes: Array = []
var mat_floor: StandardMaterial3D
var mat_wall: StandardMaterial3D
var mat_ceil: StandardMaterial3D
var mat_wain: StandardMaterial3D
var phone_handset: Node3D
var phone_cord: Node3D
var held_cord: Node3D
var mat_brass: StandardMaterial3D
var cal_label: Label3D
var is_y1: bool = false
var flick_t: float = 0.0
var model_log: Array = []
var cal_date: String = "19 KASIM"
var cur_stage: int = 0
var last_door_open: bool = false
var stage_nodes: Array = []   # [node, stage (-1 = hep), variant ("", "y0", "y1")]
var clock_node: Node3D
var staff_door: Node3D
var staff_voice: AudioStreamPlayer3D
var staff_talk: bool = false     # 9C: Nuray ile Baris'in sesi yalnizca gunduz (Faz 1) duyulur; gece Hat'inda ses yok, kapi kapali
var listen_body: StaticBody3D
var staff_room: Node3D
var back_board: Node3D           # Oda 214: dolabin gevsek arka tahtasi (alt kenarindan one devrilir)
var pano_node: Node3D
var letter_node: Node3D     # Not-1 (9B)
var card_node: Node3D       # SS-0417 karti (9C)
var key_node: Node3D
var tile_plate: Node3D
var clock_body: StaticBody3D
var drawer_node: Node3D
var clock_open: bool = false
var archive_door: Node3D
const CharScript := preload("res://scripts/character.gd")
const ROOM_C := Vector3(-30.0, 0.0, -30.0)    # Oda 214 (koridordan ayri, isinlanma ile girilir)


func _tex(id: String, kind: String) -> Texture2D:
	var p := "res://assets/textures/%s/%s_%s.jpg" % [id, id, kind]
	if ResourceLoader.exists(p):
		return load(p)
	return null


func _pbr(m: StandardMaterial3D, id: String, tile: float, metal: bool = false) -> void:
	m.albedo_texture = _tex(id, "Diffuse")
	var n := _tex(id, "nor_gl")
	if n != null:
		m.normal_enabled = true
		m.normal_texture = n
	var arm := _tex(id, "arm")
	if arm != null:
		m.roughness_texture = arm
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.ao_enabled = true
		m.ao_texture = arm
		m.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		if metal:
			m.metallic = 1.0
			m.metallic_texture = arm
			m.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3(tile, tile, tile)


func _mk(color: Color = Color.WHITE) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	return m


func _box(parent: Node, size: Vector3, pos: Vector3, mat: Material, solid: bool = true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	mi.position = pos
	parent.add_child(mi)
	if solid:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = size
		cs.shape = bs
		sb.add_child(cs)
		mi.add_child(sb)
	return mi


func _inter(parent: Node, id: String, size: Vector3, pos: Vector3) -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.collision_layer = 2
	sb.collision_mask = 0
	sb.position = pos
	sb.set_meta("id", id)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	parent.add_child(sb)
	return sb


func _label3d(parent: Node, text: String, pos: Vector3, px: float, col: Color) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.pixel_size = px
	l.font_size = 32
	l.modulate = col
	l.outline_size = 6
	l.position = pos
	parent.add_child(l)
	return l


func _merged_aabb(n: Node3D) -> AABB:
	var out := AABB()
	var first := true
	var inv := n.global_transform.affine_inverse()
	for c in n.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D
		var a: AABB = (inv * mi.global_transform) * mi.get_aabb()
		if first:
			out = a
			first = false
		else:
			out = out.merge(a)
	return out


func prop(id: String, pos: Vector3, rot_y: float = 0.0, scl: float = 1.0, collide: bool = true, tag: String = "") -> Node3D:
	var path := "res://assets/models/%s/%s.gltf" % [id, id]
	if not ResourceLoader.exists(path):
		path = "res://assets/models/%s/%s.glb" % [id, id]
	if not ResourceLoader.exists(path):
		push_error("Model yok: " + id)
		return null
	var ps: PackedScene = load(path)
	var n: Node3D = ps.instantiate()
	n.position = pos
	n.rotation_degrees.y = rot_y
	n.scale = Vector3.ONE * scl
	add_child(n)
	var bb := _merged_aabb(n)
	model_log.append("%s size=%s" % [id, str(bb.size)])
	if collide and bb.size.length() > 0.05:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = bb.size
		cs.shape = bs
		cs.position = bb.get_center()
		sb.add_child(cs)
		n.add_child(sb)
	if tag == "y1":
		y1_nodes.append(n)
	elif tag == "y0":
		y0_nodes.append(n)
	return n


func build() -> void:
	var we := WorldEnvironment.new()
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.01, 0.01, 0.015)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled = true
	env.ssao_radius = 1.2
	env.ssao_intensity = 2.0
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_bloom = 0.08
	env.fog_enabled = true
	env.fog_density = 0.012
	we.environment = env
	add_child(we)

	mat_floor = _mk()
	mat_wall = _mk()
	mat_ceil = _mk()
	_pbr(mat_ceil, "ceiling_interior", 0.5)
	mat_wain = _mk(Color(0.18, 0.3, 0.26))
	_pbr(mat_wain, "painted_plaster_wall", 0.6)
	mat_brass = _mk(Color(0.85, 0.7, 0.4))
	_pbr(mat_brass, "metal_plate", 2.0, true)
	var mat_dark := _mk(Color(0.06, 0.06, 0.06))
	var mat_wood := _mk(Color(0.55, 0.4, 0.28))
	_pbr(mat_wood, "old_wooden_floor_01", 0.8)

	# --- mimari: zemin, tavan, duvarlar
	_box(self, Vector3(11.6, 0.2, 23.4), Vector3(0, -0.1, -0.5), mat_floor)
	_box(self, Vector3(11.6, 0.2, 23.4), Vector3(0, 3.1, -0.5), mat_ceil)
	var h := 3.0
	_box(self, Vector3(0.2, h, 13.0), Vector3(-1.7, h / 2, 4.5), mat_wall)          # koridor bati
	# koridor dogu: personel kapisi boslugu (z 0.4..1.4)
	_box(self, Vector3(0.2, h, 2.4), Vector3(1.7, h / 2, -0.8), mat_wall)
	_box(self, Vector3(0.2, h, 9.6), Vector3(1.7, h / 2, 6.2), mat_wall)
	_box(self, Vector3(0.2, h - 2.2, 1.0), Vector3(1.7, 2.2 + (h - 2.2) / 2, 0.9), mat_wall)
	_box(self, Vector3(3.6, h, 0.2), Vector3(0, h / 2, 11.1), mat_wall)             # koridor guney
	_box(self, Vector3(4.6, h, 0.2), Vector3(-3.4, h / 2, -2.0), mat_wall)          # arsiv on duvar (bati)
	_box(self, Vector3(4.6, h, 0.2), Vector3(3.4, h / 2, -2.0), mat_wall)
	_box(self, Vector3(2.2, 0.6, 0.2), Vector3(0, h - 0.3, -2.0), mat_wall)         # lento
	_box(self, Vector3(0.2, h, 10.2), Vector3(-5.6, h / 2, -7.0), mat_wall)         # arsiv bati
	_box(self, Vector3(0.2, h, 10.2), Vector3(5.6, h / 2, -7.0), mat_wall)
	_box(self, Vector3(11.4, h, 0.2), Vector3(0, h / 2, -12.1), mat_wall)           # arsiv kuzey
	# lambri (alt duvar boyasi) koridor ve arsiv
	var wh := 1.1
	_box(self, Vector3(0.05, wh, 13.0), Vector3(-1.575, wh / 2, 4.5), mat_wain, false)
	_box(self, Vector3(0.05, wh, 2.4), Vector3(1.575, wh / 2, -0.8), mat_wain, false)
	_box(self, Vector3(0.05, wh, 9.6), Vector3(1.575, wh / 2, 6.2), mat_wain, false)
	_box(self, Vector3(0.05, wh, 10.0), Vector3(-5.475, wh / 2, -7.0), mat_wain, false)
	_box(self, Vector3(0.05, wh, 10.0), Vector3(5.475, wh / 2, -7.0), mat_wain, false)
	# supurgelik
	var mat_base := _mk(Color(0.08, 0.08, 0.08))
	_box(self, Vector3(0.04, 0.12, 13.0), Vector3(-1.58, 0.06, 4.5), mat_base, false)
	_box(self, Vector3(0.04, 0.12, 2.4), Vector3(1.58, 0.06, -0.8), mat_base, false)
	_box(self, Vector3(0.04, 0.12, 9.6), Vector3(1.58, 0.06, 6.2), mat_base, false)

	# --- kapilar (koridor bati duvari) ve tabelalar
	var doors := [["YEMEKHANE", 8.0], ["MUTFAK", 4.0]]
	for d in doors:
		var dz: float = d[1]
		_box(self, Vector3(0.1, 2.2, 1.0), Vector3(-1.56, 1.1, dz), mat_wood, false)
		_box(self, Vector3(0.14, 2.3, 0.08), Vector3(-1.56, 1.15, dz - 0.54), mat_dark, false)
		_box(self, Vector3(0.14, 2.3, 0.08), Vector3(-1.56, 1.15, dz + 0.54), mat_dark, false)
		_box(self, Vector3(0.14, 0.08, 1.16), Vector3(-1.56, 2.3, dz), mat_dark, false)
		var kn := _box(self, Vector3(0.06, 0.04, 0.12), Vector3(-1.5, 1.0, dz + 0.38), mat_brass, false)
		kn.name = "Kol"
		var pl := _label3d(self, d[0], Vector3(-1.47, 2.05, dz), 0.0022, Color(0.9, 0.9, 0.85))
		pl.rotation_degrees.y = 90.0
	var arsiv := _label3d(self, "ARŞİV", Vector3(0, 2.62, -1.88), 0.004, Color(0.95, 0.92, 0.8))
	arsiv.name = "ArsivTabela"
	var resp := _label3d(self, "RESEPSİYON", Vector3(0, 2.2, 10.98), 0.0035, Color(0.9, 0.9, 0.85))
	resp.rotation_degrees.y = 180.0

	# --- isiklar ve floresanlar
	for lz in [8.5, 5.0, 1.5]:
		_fixture(Vector3(0, 2.96, lz), 0.0)
	for lp in [Vector3(-2.6, 2.96, -4.5), Vector3(2.6, 2.96, -4.5), Vector3(-2.6, 2.96, -8.5), Vector3(2.6, 2.96, -8.5)]:
		_fixture(lp, 0.0)
	flicker_lamp = lamps[3]

	# --- koridor esyalari
	prop("wheelchair_01", Vector3(1.0, 0.0, 6.2), 100.0)
	prop("standing_chalkboard_01", Vector3(-1.0, 0.0, 9.8), 20.0)
	# OBJ_DUVAR_SAATI_HEMSIRE: arkasi oyuk, kanca ve anahtar kadranin arkasinda kalir (yalnizca Yil 0)
	clock_node = prop("duvar_saati", Vector3(WALL_X, HOOK_Y, HOOK_Z), -90.0, 1.0, false)
	if clock_node != null:
		_sreg(clock_node, -1, "y0")
	prop("fire_alarm", Vector3(1.64, 1.4, 7.5), -90.0, 1.0, false)
	prop("security_camera_01", Vector3(-1.4, 2.75, -1.2), 0.0, 1.0, false)
	prop("potted_plant_02", Vector3(-1.2, 0.0, 1.0), 0.0, 1.0, true, "y0")
	prop("metal_trash_can", Vector3(1.25, 0.0, -0.8), 0.0)
	prop("medical_box", Vector3(1.64, 1.5, 4.8), -90.0, 1.0, false)

	# --- arsiv: raflar (iki yan duvar)
	for i in range(9):
		var z := -3.4 - i * 0.78
		prop("steel_frame_shelves_02", Vector3(-5.25, 0.0, z), 90.0)
		if i < 8:
			prop("steel_frame_shelves_02", Vector3(5.25, 0.0, z), -90.0)
	# raflari doldur: kolilar ve dosya yiginlari (sabit tohum = her iki zamanda ayni yerlesim)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var levels := [0.1, 0.56, 1.02, 1.48, 1.94]
	var paper := _mk(Color(0.86, 0.83, 0.74))
	for side in [-1, 1]:
		var cnt := 9 if side == -1 else 8
		for i in range(cnt):
			var sz := -3.4 - i * 0.78
			for lv in levels:
				var r := rng.randf()
				var x: float = 5.25 * side
				if r < 0.4:
					prop("cardboard_box_01", Vector3(x, lv, sz + rng.randf_range(-0.1, 0.1)), 90.0 + rng.randf_range(-8, 8), 0.6, false)
				elif r < 0.8:
					var st := _box(self, Vector3(0.32, rng.randf_range(0.08, 0.2), 0.26), Vector3(x, lv + 0.06, sz + rng.randf_range(-0.12, 0.12)), paper, false)
					st.rotation_degrees.y = rng.randf_range(-6, 6)
	prop("cardboard_box_01", Vector3(-4.0, 0.0, -10.8), 15.0)
	prop("cardboard_box_01", Vector3(-3.5, 0.0, -11.3), -10.0)
	prop("worn_metal_rack", Vector3(-3.2, 0.0, -11.4), 0.0)
	prop("vintage_cabinet_01", Vector3(3.8, 0.0, -11.5), 0.0)
	drawer_node = prop("vintage_wooden_drawer_01", Vector3(-2.0, 0.0, -11.6), 0.0)
	prop("yemek_arabasi", Vector3(3.2, 0.0, -3.2), 110.0)
	# serbest duran raf sirasi: 9A'da Sila arkasina saklanir
	for i in 4:
		var fz := -5.6 - i * 0.78
		prop("steel_frame_shelves_02", Vector3(2.9, 0.0, fz), 90.0)
		for lv in [0.1, 0.56, 1.02, 1.48]:
			prop("cardboard_box_01", Vector3(2.9, lv, fz + (0.06 if int(lv * 10.0) % 2 == 0 else -0.07)), 90.0 + 4.0 * i, 0.6, false)
	# arsiv kapisi: 19.00 penceresi disinda Sila icin kapali
	archive_door = Node3D.new()
	add_child(archive_door)
	for sx in [-0.55, 0.55]:
		_box(archive_door, Vector3(1.09, 2.4, 0.06), Vector3(sx, 1.2, -2.0), mat_wood)
		_box(archive_door, Vector3(0.04, 0.16, 0.12), Vector3(sx * 0.16, 1.02, -2.0), mat_brass, false)
	set_archive_door(false)

	# masa: Alp'ın notu burada
	var desk := prop("metal_office_desk", Vector3(-2.4, 0.0, -6.8), 90.0)
	prop("painted_wooden_chair_01", Vector3(-1.5, 0.0, -6.6), -80.0)
	prop("desk_lamp_arm_01", Vector3(-2.5, 0.75, -7.4), 90.0, 1.0, false)
	prop("office_notepads", Vector3(-2.42, 0.789, -6.3), 90.0, 1.0, false)
	prop("stationery_supplies", Vector3(-2.6, 0.75, -6.9), 0.0, 1.0, false)
	# OBJ_KAGIT_SEMBOL: ust kenari masanin arkasina bakar, sandalye tarafindan okunur
	var note := prop("kagit_sembol", Vector3(-2.15, 0.789, -7.12), 80.0, 1.0, false, "y1")
	if note != null:
		_inter(note, "note", Vector3(0.45, 0.2, 0.45), Vector3(0, 0.05, 0))
	var ledger := prop("binder_notebook", Vector3(-2.42, 0.79, -6.74), -30.0, 1.0, false)
	if ledger != null:
		_inter(ledger, "binder", Vector3(0.45, 0.2, 0.45), Vector3(0, 0.05, 0))

	# --- puzle dolabi (demir cekmeceli dosya dolabi)
	_build_cabinet()

	# --- Hat telefonu (dolabin yaninda)
	_build_wall_phone()
	_label3d(self, "HAT NOKTASI", Vector3(2.7, 1.85, -11.95), 0.003, Color(0.9, 0.8, 0.5))
	cal_label = _label3d(self, "", Vector3(-2.6, 2.1, -11.97), 0.0035, Color(0.9, 0.85, 0.7))

	# --- Bolum 9B/9C ek mekanlari
	_build_nurse_wall()
	_build_room214()
	_build_staff_door()
	_build_index_cards()

	# toz ve yipranma (yalnizca Yil 1)
	for p in [Vector3(-1.5, 0.004, -5.0), Vector3(2.0, 0.004, -8.0), Vector3(0.5, 0.004, 4.0), Vector3(-0.5, 0.004, 8.0)]:
		var dp := _box(self, Vector3(1.6, 0.006, 1.2), p, _mk(Color(0.35, 0.35, 0.33, 0.55)), false)
		(dp.material_override as StandardMaterial3D).transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		y1_nodes.append(dp)


func set_archive_door(closed: bool) -> void:
	archive_door.visible = closed
	for sb in archive_door.find_children("*", "StaticBody3D", true, false):
		(sb as StaticBody3D).collision_layer = 1 if closed else 0


func _fixture(pos: Vector3, rot: float) -> void:
	var f := prop("mounted_fluorescent_lights", pos, rot, 1.0, false)
	var l := OmniLight3D.new()
	l.position = pos + Vector3(0, -0.35, 0)
	l.omni_range = 7.5
	l.omni_attenuation = 1.4
	add_child(l)
	lamps.append(l)
	if lamps.size() <= 2:
		l.shadow_enabled = true


func _solid(parent: Node, size: Vector3, pos: Vector3) -> void:
	# modelden bagimsiz basit carpisma kutusu
	var sb := StaticBody3D.new()
	sb.position = pos
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	parent.add_child(sb)


func _take(from: Node, part: String, to: Node3D, pos: Vector3 = Vector3.ZERO) -> Node3D:
	# GLB icindeki adli parcayi oyun dugumune (mentese, dugme) baglar
	var n: Node3D = from.find_child(part, true, false)
	n.owner = null
	n.get_parent().remove_child(n)
	to.add_child(n)
	n.transform = Transform3D(Basis.IDENTITY, pos)
	return n


func _build_cabinet() -> void:
	# OBJ_DOLAP_PLAKA_3DUGME: govde + mentese pivotlu kapak + 3 ayri dugme (dis ikisinin Yil 1'de asinmis hali var)
	var cab := prop("dolap_plaka_3dugme", Vector3(0, 0, CZ), 0.0, 1.0, false)
	_solid(self, Vector3(0.04, 1.9, 0.6), Vector3(-0.58, 0.95, CZ))
	_solid(self, Vector3(0.04, 1.9, 0.6), Vector3(0.58, 0.95, CZ))
	_solid(self, Vector3(1.2, 0.04, 0.6), Vector3(0, 1.92, CZ))
	_solid(self, Vector3(1.2, 0.04, 0.6), Vector3(0, 0.02, CZ))
	_solid(self, Vector3(1.2, 1.9, 0.04), Vector3(0, 0.95, CZ - 0.28))
	# OBJ_SERVIS_CIZELGE: orta rafta, yalnizca Yil 1
	var doc := prop("servis_cizelge", Vector3(0, 1.012, CZ + 0.1), 0.0, 1.0, false, "y1")
	_inter(doc, "doc", Vector3(0.45, 0.2, 0.35), Vector3(0, 0.07, -0.05))
	# kapak + plaka
	door_pivot = Node3D.new()
	door_pivot.position = Vector3(-0.6, 0, DOOR_Z)
	add_child(door_pivot)
	_solid(door_pivot, Vector3(1.2, 1.9, 0.04), Vector3(0.6, 0.95, 0.02))
	_inter(door_pivot, "label", Vector3(0.95, 0.16, 0.08), Vector3(0.6, 1.72, 0.07))
	var kapak := _take(cab, "Dolap_Kapak", door_pivot)
	for i in range(3):
		var b := Node3D.new()
		b.position = Vector3(0.3 + 0.3 * i, 1.35, 0.075)
		door_pivot.add_child(b)
		btn_nodes.append(b)
		sym_nodes.append(_take(kapak, "Dugme_%d" % i, b, Vector3(0, 0, -0.035)))
		if i != 1:
			y1_nodes.append(_take(kapak, "Dugme_%d_Asinmis" % i, b, Vector3(0, 0, -0.035)))
		_inter(b, "btn_%d" % i, Vector3(0.18, 0.18, 0.1), Vector3(0, 0, 0.03))


func _build_wall_phone() -> void:
	# OBJ_DUVAR_TELEFONU_KOSE. Yil 0: saglam hat (kablo kanali); Yil 1: kanal sokulmus, kablo kesik.
	var ph := prop("duvar_telefonu", PHONE_POS, 0.0, 1.0, false)
	_inter(ph, "phone", Vector3(0.7, 1.1, 0.6), Vector3(0, -0.2, 0.3))
	phone_handset = ph.find_child("Ahize", true, false)
	phone_cord = ph.find_child("Kordon", true, false)
	y0_nodes.append(ph.find_child("Telefon_Kanal", true, false))
	y1_nodes.append(ph.find_child("Kablo_Kesik", true, false))


func lift_handset(on: bool, to: Vector3 = Vector3.ZERO) -> void:
	# ahize karakterin elindeyken duvardakini gizler ve eldeki ahizeye kordon ceker (yalnizca dis kamera sahnesi)
	phone_handset.visible = not on
	phone_cord.visible = not on
	if held_cord != null:
		held_cord.queue_free()
		held_cord = null
	if not on:
		return
	var a := PHONE_POS + Vector3(-0.055, -0.124, 0.02)
	var curve := Curve3D.new()
	var turns := 46
	for i in range(turns * 7 + 1):
		var t := float(i) / float(turns * 7)
		var c := a.lerp(to, t) - Vector3(0, 0.34 * (1.0 - pow(2.0 * t - 1.0, 2.0)), 0)
		var e := minf(1.0, minf(t * 14.0, (1.0 - t) * 14.0)) * 0.0085
		var an := TAU * turns * t
		curve.add_point(c + Vector3(cos(an) * e, sin(an) * e, 0))
	var path := Path3D.new()
	path.curve = curve
	held_cord = path
	add_child(path)
	var tube := CSGPolygon3D.new()
	var ring := PackedVector2Array()
	for k in range(5):
		ring.append(Vector2.from_angle(TAU * k / 5.0) * 0.0021)
	tube.polygon = ring
	tube.mode = CSGPolygon3D.MODE_PATH
	path.add_child(tube)
	var fill := OmniLight3D.new()      # yuz okunsun diye sahneye ozel zayif dolgu isigi
	fill.position = Vector3(2.1, 1.95, -9.9)
	fill.omni_range = 3.2
	fill.light_energy = 0.9 if is_y1 else 0.35
	fill.light_color = Color(0.72, 0.84, 1.0) if is_y1 else Color(1.0, 0.9, 0.72)
	path.add_child(fill)
	tube.path_node = NodePath("..")
	tube.path_interval_type = CSGPolygon3D.PATH_INTERVAL_SUBDIVIDE
	tube.path_interval = 1.0
	tube.path_local = true
	tube.smooth_faces = true
	var cm := _mk(Color(0.72, 0.65, 0.51))
	cm.roughness = 0.5
	tube.material = cm


func _sreg(n: Node3D, stage: int, variant: String = "") -> void:
	stage_nodes.append([n, stage, variant])


const PLATE_X := 1.5935
const PLATE_X_OPEN := 1.6435
const HOOK_Z := 3.125      # 11. karo merkezi (kapi kenari z=5.75, 25 cm karo)
const HOOK_Y := 2.375      # tavandan 3. karo merkezi
const WALL_X := 1.5915     # karolarin on yuzu: saat ve pano buraya yaslanir


func _build_nurse_wall() -> void:
	# Hemsire istasyonu duvari (dogu duvar). 25 cm karolar; sayim kapi kenarindan (z=5.75) ve tavandan.
	# Saat/pano ve kanca: kapidan 11. karo, tavandan 3. karo. Anahtar Yil 1'de bir karo asagidaki gizli bosluktadir.
	var cell := 0.25
	var z0 := 5.75
	var cols := 15
	var rows := 7
	var dark := mat_dark_cached()
	_box(self, Vector3(0.05, 3.0, 0.08), Vector3(1.575, 1.5, z0), dark, false)
	var lb := _label3d(self, "HEMŞİRE İSTASYONU", Vector3(1.59, 2.55, 6.7), 0.0028, Color(0.9, 0.9, 0.85))
	lb.rotation_degrees.y = -90.0
	var tile_mat := _mk(Color(0.6, 0.72, 0.68))
	tile_mat.roughness = 0.35
	var back := _box(self, Vector3(0.003, rows * cell, cols * cell), Vector3(1.5985, 3.0 - rows * cell / 2.0, z0 - cols * cell / 2.0), tile_mat, false)
	_sreg(back, -1)        # karo duvar her bolumde ayni; yalnizca sayi etiketleri 9B'ye ozel
	# gizli bosluk (plakanin arkasi)
	var hole := _box(self, Vector3(0.002, cell - 0.04, cell - 0.04), Vector3(1.596, HOOK_Y - cell, HOOK_Z), _mk(Color(0.03, 0.03, 0.03)), false)
	_sreg(hole, 1)
	for c in range(cols + 1):
		var v := _box(self, Vector3(0.003, rows * cell, 0.008), Vector3(1.5915, 3.0 - rows * cell / 2.0, z0 - c * cell), dark, false)
		_sreg(v, -1)
	for r in range(rows + 1):
		var h := _box(self, Vector3(0.003, 0.008, cols * cell), Vector3(1.5915, 3.0 - r * cell, z0 - cols * cell / 2.0), dark, false)
		_sreg(h, -1)
	for n in range(1, cols + 1):
		var t := _label3d(self, str(n), Vector3(1.589, 2.9, z0 - (n - 0.5) * cell), 0.0016, Color(0.05, 0.05, 0.05))
		t.rotation_degrees.y = -90.0
		t.outline_size = 0
		_sreg(t, 1)
	for n in range(1, rows + 1):
		var t2 := _label3d(self, str(n), Vector3(1.589, 3.0 - (n - 0.5) * cell, z0 - 0.08), 0.0016, Color(0.05, 0.05, 0.05))
		t2.rotation_degrees.y = -90.0
		t2.outline_size = 0
		_sreg(t2, 1)
	# kanca (iki zamanda da), anahtar (yalniz Yil 0), kazinmis ok + bant izi (yalniz Yil 1)
	var brass := mat_brass
	var hook := _box(self, Vector3(0.035, 0.005, 0.006), Vector3(1.5825, HOOK_Y + 0.05, HOOK_Z), brass, false)
	_sreg(hook, 1)
	key_node = Node3D.new()
	key_node.position = Vector3(1.575, HOOK_Y - 0.03, HOOK_Z)
	add_child(key_node)
	# OBJ_ANAHTAR_216: kancaya halkasindan asili, yuzu koridora bakar
	var key := prop("anahtar_216", Vector3.ZERO, 0.0, 1.0, false)
	key.reparent(key_node, false)
	key.scale = Vector3.ONE * 1.5      # gercek boy 6 cm; koridordan secilsin diye oyunda 9 cm
	key.position = Vector3(-0.005, 0.088, 0)
	key.rotation_degrees.y = -90.0
	_sreg(key_node, 1, "y0")
	var tape := _box(self, Vector3(0.004, 0.05, 0.09), Vector3(1.585, HOOK_Y - 0.01, HOOK_Z), _mk(Color(0.7, 0.66, 0.5)), false)
	_sreg(tape, 1, "y1")
	var arrow := _label3d(self, "↓", Vector3(1.586, HOOK_Y - 0.08, HOOK_Z), 0.0018, Color(0.1, 0.1, 0.1))
	arrow.rotation_degrees.y = -90.0
	arrow.outline_size = 0
	_sreg(arrow, 1, "y1")
	# kancanin bir karo altindaki karo (itilince icerisi bos: gizli bosluk)
	tile_plate = _box(self, Vector3(0.003, cell - 0.012, cell - 0.012), Vector3(PLATE_X, HOOK_Y - cell, HOOK_Z), _mk(Color(0.6, 0.72, 0.68)), false)
	_sreg(tile_plate, 1)
	# Yil 1: yangin talimati panosu (saatin yerinde)
	# OBJ_YANGIN_TALIMAT_PANOSU: 40x60 cm, kancayi, bant izini, oku ve gizli karoyu orter
	pano_node = prop("yangin_panosu", Vector3(WALL_X, HOOK_Y, HOOK_Z), -90.0, 1.0, false)
	_sreg(pano_node, -1, "y1")
	# etkilesim govdeleri
	clock_body = _inter(self, "clock", Vector3(0.2, 0.5, 0.5), Vector3(1.55, HOOK_Y, HOOK_Z))
	_sreg(clock_body, 1)
	var below := _inter(self, "tile_below", Vector3(0.1, 0.2, 0.22), Vector3(1.57, HOOK_Y - cell, HOOK_Z))
	_sreg(below, 1)
	var tiles := _inter(self, "tiles", Vector3(0.02, rows * cell, cols * cell), Vector3(1.59, 3.0 - rows * cell / 2.0, z0 - cols * cell / 2.0))
	_sreg(tiles, 1)


func reset_stage_props() -> void:
	if clock_node != null:
		clock_node.position.z = HOOK_Z
	pano_node.position.z = HOOK_Z
	tile_plate.position.x = PLATE_X
	clock_open = false
	show_letter(false)
	turn_card(false)


func _build_room214() -> void:
	var c := ROOM_C
	var floor_box := _box(self, Vector3(4.4, 0.2, 3.8), c + Vector3(0, -0.1, 0), mat_floor)
	floor_box.name = "Oda214Zemin"
	_box(self, Vector3(4.4, 0.2, 3.8), c + Vector3(0, 2.9, 0), mat_ceil)
	_box(self, Vector3(4.4, 2.8, 0.2), c + Vector3(0, 1.4, -1.9), mat_wall)
	_box(self, Vector3(4.4, 2.8, 0.2), c + Vector3(0, 1.4, 1.9), mat_wall)
	_box(self, Vector3(0.2, 2.8, 3.8), c + Vector3(-2.1, 1.4, 0), mat_wall)
	_box(self, Vector3(0.2, 2.8, 3.8), c + Vector3(2.1, 1.4, 0), mat_wall)
	# pencere + ayni agac (siluet)
	_box(self, Vector3(1.3, 1.3, 0.04), c + Vector3(0, 1.55, -1.78), mat_dark_cached(), false)
	var pane_mat := _mk(Color(0.6, 0.7, 0.8))
	pane_mat.emission_enabled = true
	pane_mat.emission = Color(0.45, 0.55, 0.68)
	pane_mat.emission_energy_multiplier = 0.9
	_box(self, Vector3(1.2, 1.2, 0.02), c + Vector3(0, 1.55, -1.76), pane_mat, false)
	var leaf := _mk(Color(0.05, 0.1, 0.06))
	_box(self, Vector3(0.08, 0.6, 0.01), c + Vector3(0.15, 1.2, -1.74), leaf, false)
	for lp in [Vector3(0.15, 1.9, -1.74), Vector3(-0.15, 1.7, -1.74), Vector3(0.4, 1.7, -1.74)]:
		var s := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.28
		sm.height = 0.5
		s.mesh = sm
		s.scale = Vector3(1, 1, 0.05)
		s.material_override = leaf
		s.position = c + lp
		add_child(s)
	# yatak (toplanmis, carsaf yeni)
	_box(self, Vector3(0.95, 0.35, 2.0), c + Vector3(-1.5, 0.18, -0.2), mat_dark_cached())
	_box(self, Vector3(0.9, 0.15, 1.95), c + Vector3(-1.5, 0.43, -0.2), _mk(Color(0.88, 0.89, 0.86)), false)
	_box(self, Vector3(0.6, 0.12, 0.35), c + Vector3(-1.5, 0.55, -1.0), _mk(Color(0.92, 0.92, 0.9)), false)
	# dolap (arka tahta gevsek)
	var cab := prop("vintage_cabinet_01", c + Vector3(1.65, 0.0, -0.6), -90.0)
	if cab != null:
		var bp := _inter(self, "back_panel", Vector3(0.5, 1.4, 1.8), c + Vector3(1.35, 0.9, -0.6))
		bp.name = "ArkaTahta"
	# Gevsek arka tahta: tezgah nisinin arkasini kapatir; "cek" deyince alt kenarindan one devrilir, ardi acilir.
	back_board = Node3D.new()
	back_board.position = c + Vector3(1.585, 0.914, -0.6)
	add_child(back_board)
	var plank := _mk(Color(0.34, 0.22, 0.15))
	_pbr(plank, "old_wooden_floor_01", 0.9)
	_box(back_board, Vector3(0.012, 0.345, 1.74), Vector3(0, 0.1725, 0), plank, false)
	for bz in [-0.62, 0.62]:
		_box(back_board, Vector3(0.010, 0.30, 0.05), Vector3(0.011, 0.17, bz), mat_dark_cached(), false)      # arka citalar
	_sreg(back_board, 1)
	# OBJ_NOT1: arka tahtanin ardindaki mektup ve fotokopiler (yalnizca Yil 1)
	var let := Node3D.new()
	add_child(let)
	_sreg(let, 1, "y1")
	letter_node = prop("not1_mektup", c + Vector3(1.735, 0.912, -0.45), -90.0, 1.0, false)
	letter_node.reparent(let)
	letter_node.visible = false
	# isik + cikis kapisi
	var l := OmniLight3D.new()
	l.position = c + Vector3(0, 2.4, 0)
	l.omni_range = 6.0
	l.light_energy = 1.1
	l.light_color = Color(0.75, 0.85, 1.0)
	add_child(l)
	_box(self, Vector3(1.0, 2.2, 0.06), c + Vector3(0, 1.1, 1.78), _mk(Color(0.4, 0.3, 0.2)), false)
	var nl := _label3d(self, "214", c + Vector3(0, 2.0, 1.74), 0.003, Color(0.9, 0.9, 0.85))
	nl.rotation_degrees.y = 180.0
	_inter(self, "door214_out", Vector3(1.0, 2.2, 0.3), c + Vector3(0, 1.1, 1.65))
	# koridordaki 214 kapisi (bati duvar)
	_box(self, Vector3(0.1, 2.2, 1.0), Vector3(-1.56, 1.1, -0.3), _mk(Color(0.4, 0.3, 0.2)), false)
	var dl := _label3d(self, "214", Vector3(-1.47, 2.05, -0.3), 0.0028, Color(0.9, 0.9, 0.85))
	dl.rotation_degrees.y = 90.0
	_inter(self, "door214", Vector3(0.2, 2.2, 1.0), Vector3(-1.5, 1.1, -0.3))


func _build_staff_door() -> void:
	# Kapi yalnizca 9C'de, Yil 0'da ve gunduz (staff_talk) aralik: icerideki Nuray ve Baris duyulur, gorunmez.
	staff_door = Node3D.new()
	staff_door.name = "PersonelKapi"
	staff_door.position = Vector3(1.61, 0.0, 1.4)
	add_child(staff_door)
	_box(staff_door, Vector3(0.05, 2.18, 0.98), Vector3(0, 1.1, -0.5), _mk(Color(0.2, 0.22, 0.24)), false)
	_box(staff_door, Vector3(0.12, 0.03, 0.12), Vector3(-0.04, 1.02, -0.9), mat_brass, false)
	var frame := _mk(Color(0.1, 0.1, 0.1))
	for fz in [0.37, 1.43]:
		_box(self, Vector3(0.24, 2.26, 0.06), Vector3(1.68, 1.13, fz), frame, false)
	_box(self, Vector3(0.24, 0.06, 1.12), Vector3(1.68, 2.23, 0.9), frame, false)
	var block := StaticBody3D.new()            # aralik da olsa gecilmez
	var bcs := CollisionShape3D.new()
	var bbs := BoxShape3D.new()
	bbs.size = Vector3(0.2, 2.2, 1.0)
	bcs.shape = bbs
	block.position = Vector3(1.7, 1.1, 0.9)
	block.add_child(bcs)
	add_child(block)
	# personel odasi: aralikta gorunen kucuk hacim
	var room := Node3D.new()
	add_child(room)
	var rw := _mk(Color(0.62, 0.6, 0.5))
	_box(room, Vector3(0.1, 3.0, 3.6), Vector3(3.75, 1.5, 0.3), rw, false)
	_box(room, Vector3(2.0, 3.0, 0.1), Vector3(2.75, 1.5, -1.5), rw, false)
	_box(room, Vector3(2.0, 3.0, 0.1), Vector3(2.75, 1.5, 2.1), rw, false)
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(2.5, 2.5, 0.6)
	lamp.omni_range = 3.2
	lamp.light_energy = 1.3
	lamp.light_color = Color(1.0, 0.85, 0.6)
	lamp.shadow_enabled = true
	room.add_child(lamp)
	staff_voice = AudioStreamPlayer3D.new()
	staff_voice.position = Vector3(2.6, 1.5, 0.2)
	staff_voice.unit_size = 2.0
	staff_voice.max_distance = 9.0
	staff_voice.volume_db = -4.0
	add_child(staff_voice)
	_sreg(room, 2, "y0")
	staff_room = room
	var pl := _label3d(staff_door, "PERSONEL", Vector3(-0.035, 1.98, -0.5), 0.0026, Color(0.9, 0.9, 0.85))
	pl.rotation_degrees.y = -90.0
	var lis := _inter(self, "listen", Vector3(0.2, 2.2, 1.0), Vector3(1.5, 1.1, 0.9))
	_sreg(lis, 2)
	listen_body = lis


func _build_index_cards() -> void:
	# Arsiv indeks cekmecesi (dolap yaninda). OBJ_INDEKS_SS0417 ve ona benzeyen SS-0471: on yuzde yalnizca numara,
	# arka yuzde arsiv kaydi vardir; kart ancak dogru secilince cevrilir, boylece cevap onceden okunmaz.
	var front: float = drawer_node.position.z + _merged_aabb(drawer_node).end.z
	var dr := _inter(self, "drawer", Vector3(0.7, 0.65, 0.1), Vector3(-2.0, 0.72, front + 0.03))   # kartlarin altinda biter, isini kesmez
	_sreg(dr, 2)
	var top: float = drawer_node.position.y + _merged_aabb(drawer_node).end.y
	var set_n := prop("indeks_kartlari", Vector3(-2.0, top, -11.36), 0.0, 1.0, false)
	_sreg(set_n, 2, "y1")
	for d in [["card_0417", "Kart_0417", -0.2], ["card_0471", "Kart_0471", 0.2]]:
		var stand := Node3D.new()
		stand.position = Vector3(d[2], 0.062, 0.0)
		stand.rotation_degrees.x = -12.0
		set_n.add_child(stand)
		var k := _take(set_n, d[1], stand)
		if d[0] == "card_0417":
			card_node = k
		var b := _inter(self, d[0], Vector3(0.2, 0.14, 0.12), Vector3(-2.0 + float(d[2]), top + 0.062, -11.34))
		_sreg(b, 2)


## 9B: arka tahta cekilince one devrilir, ardindaki mektup gorunur.
func show_letter(on: bool, anim: bool = false) -> void:
	letter_node.visible = on
	var a := PI / 2.0 if on else 0.0
	if anim:
		create_tween().tween_property(back_board, "rotation:z", a, 0.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	else:
		back_board.rotation.z = a


## 9C: dogru kart cevrilir, arkasindaki "V-2144/K" kaydi okunur.
func turn_card(on: bool, anim: bool = false) -> void:
	var a := PI if on else 0.0
	if anim:
		create_tween().tween_property(card_node, "rotation:y", a, 0.6)
	else:
		card_node.rotation.y = a


func set_stage(st: int) -> void:
	cur_stage = st
	cal_date = ["19 KASIM", "24 KASIM", "29 KASIM"][clampi(st, 0, 2)]
	apply_variant(is_y1, last_door_open)


var _md: StandardMaterial3D
func mat_dark_cached() -> StandardMaterial3D:
	if _md == null:
		_md = _mk(Color(0.05, 0.05, 0.05))
	return _md


func apply_variant(y1: bool, door_open: bool) -> void:
	is_y1 = y1
	if y1:
		_pbr(mat_floor, "concrete_floor_worn_001", 0.45)
		_pbr(mat_wall, "peeling_painted_wall", 0.4)
		mat_floor.albedo_color = Color(0.7, 0.72, 0.75)
		mat_wall.albedo_color = Color(0.75, 0.8, 0.8)
	else:
		_pbr(mat_floor, "old_linoleum_flooring_01", 0.9)
		_pbr(mat_wall, "painted_plaster_wall", 0.45)
		mat_floor.albedo_color = Color(0.62, 0.66, 0.6)
		mat_wall.albedo_color = Color(0.78, 0.84, 0.78)
	for n in y1_nodes:
		n.visible = y1
	for n in y0_nodes:
		n.visible = not y1
	sym_nodes[0].visible = not y1
	sym_nodes[2].visible = not y1
	for l in lamps:
		l.light_color = Color(0.62, 0.78, 1.0) if y1 else Color(1.0, 0.86, 0.62)
		l.light_energy = 0.9 if y1 else 1.7
	env.ambient_light_color = Color(0.2, 0.25, 0.32) if y1 else Color(0.42, 0.36, 0.28)
	env.ambient_light_energy = 0.55 if y1 else 0.8
	env.fog_light_color = Color(0.25, 0.3, 0.38) if y1 else Color(0.4, 0.33, 0.25)
	door_pivot.rotation.y = deg_to_rad(-100.0) if (y1 and door_open) else 0.0
	cal_label.text = ("TAKVİM: %s\n(bir yıl sonra)" if y1 else "TAKVİM: %s") % cal_date
	last_door_open = door_open
	staff_door.rotation.y = deg_to_rad(-9.0) if (cur_stage == 2 and not y1 and staff_talk) else 0.0
	for e in stage_nodes:
		var n: Node3D = e[0]
		var vis: bool = (int(e[1]) == -1 or int(e[1]) == cur_stage)
		if e[2] == "y1":
			vis = vis and y1
		elif e[2] == "y0":
			vis = vis and not y1
		if n == staff_room or n == listen_body:
			vis = vis and staff_talk
		n.visible = vis
		if n is CollisionObject3D:
			(n as CollisionObject3D).collision_layer = 2 if (vis and not (n == clock_body and clock_open)) else 0


func _process(delta: float) -> void:
	if staff_voice.stream != null and staff_voice.playing != staff_room.is_visible_in_tree():
		staff_voice.playing = not staff_voice.playing
	if is_y1 and flicker_lamp != null:
		flick_t -= delta
		if flick_t <= 0.0:
			flick_t = randf_range(0.04, 1.6)
			flicker_lamp.light_energy = 0.9 if randf() > 0.25 else randf_range(0.05, 0.4)
