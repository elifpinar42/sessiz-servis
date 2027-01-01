extends Node3D
## Bolum 1-8 ve 10-20 + Final dunyasi: odalar ve veri tablolarindan (data/stages_*.json)
## uretilen etkilesim noktalari, kisiler (actors) ve kapilar. Odalar ana hastane haritasindan uzakta, her biri kendi koordinat orijininde durur.

const CharScript := preload("res://scripts/character.gd")
const Tr := preload("res://scripts/tr_text.gd")
const ORIGIN := Vector3(300.0, 0.0, 300.0)
const H := 3.0

# hx: yari genislik; z0..z1: oda uzunlugu; ph: Hat telefonu yeri (oda koordinati)
const LOCS := {
	"koridor": {"n": "Arşiv koridoru", "hx": 1.5, "z0": -9.0, "z1": 9.0, "wall": Color(0.7, 0.76, 0.74), "floor": Color(0.42, 0.46, 0.45), "light": Color(0.85, 0.95, 1.0), "ph": Vector3(1.5, 1.45, -6.6), "phr": -90.0},
	"arsiv": {"n": "Arşiv", "hx": 5.0, "z0": -12.0, "z1": 0.0, "wall": Color(0.62, 0.6, 0.52), "floor": Color(0.36, 0.34, 0.3), "light": Color(1.0, 0.9, 0.72)},
	"kose": {"n": "Dinlenme köşesi", "hx": 3.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.66, 0.7, 0.66), "floor": Color(0.4, 0.38, 0.34), "light": Color(1.0, 0.92, 0.78), "ph": Vector3(0.6, 1.45, -5.0)},
	"r212": {"n": "Oda 212", "hx": 4.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.72, 0.7, 0.62), "floor": Color(0.4, 0.34, 0.28), "light": Color(1.0, 0.9, 0.7)},
	"r214": {"n": "Oda 214 / dinlenme köşesi (Yıl 0)", "hx": 4.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.74, 0.72, 0.66), "floor": Color(0.42, 0.37, 0.3), "light": Color(1.0, 0.92, 0.75)},
	"r216": {"n": "Oda 216", "hx": 3.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.55, 0.56, 0.52), "floor": Color(0.3, 0.28, 0.26), "light": Color(0.9, 0.9, 0.85)},
	"mutfak": {"n": "Mutfak", "hx": 4.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.82, 0.84, 0.82), "floor": Color(0.5, 0.52, 0.5), "light": Color(1.0, 1.0, 0.95)},
	"terapi": {"n": "Terapi odası (1. kat)", "hx": 4.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.76, 0.74, 0.68), "floor": Color(0.44, 0.4, 0.34), "light": Color(1.0, 0.94, 0.8)},
	"nuray": {"n": "Başhemşire odası", "hx": 4.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.78, 0.7, 0.66), "floor": Color(0.42, 0.34, 0.3), "light": Color(1.0, 0.88, 0.72)},
	"cemal": {"n": "İdari müdür odası", "hx": 3.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.7, 0.68, 0.62), "floor": Color(0.34, 0.3, 0.28), "light": Color(1.0, 0.93, 0.8)},
	"hhodasi": {"n": "Başhekim odası", "hx": 4.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.5, 0.42, 0.36), "floor": Color(0.26, 0.2, 0.17), "light": Color(1.0, 0.82, 0.6)},
	"giris": {"n": "Hastane girişi", "hx": 5.0, "z0": -7.0, "z1": 3.0, "wall": Color(0.78, 0.8, 0.8), "floor": Color(0.5, 0.52, 0.52), "light": Color(0.95, 0.98, 1.0)},
	"k2": {"n": "K2 laboratuvarı (bodrum)", "hx": 7.0, "z0": -12.0, "z1": 3.0, "wall": Color(0.82, 0.88, 0.9), "floor": Color(0.55, 0.6, 0.62), "light": Color(0.8, 0.92, 1.0)},
	"mezarlik": {"n": "Kimsesizler Mezarlığı", "hx": 6.0, "z0": -9.0, "z1": 3.0, "wall": Color(0.3, 0.3, 0.28), "floor": Color(0.12, 0.14, 0.1), "light": Color(0.5, 0.6, 0.8), "open": true, "sign": false},
	"final": {"n": "Oda", "sign": false, "hx": 3.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.78, 0.74, 0.64), "floor": Color(0.55, 0.52, 0.46), "light": Color(0.95, 0.97, 1.0)},
	"kosu": {"n": "1. kat koridorları → K2 kapısı", "sign": false, "hx": 8.2, "z0": -30.0, "z1": 3.0, "wall": Color(0.7, 0.76, 0.74), "floor": Color(0.42, 0.46, 0.45), "light": Color(0.85, 0.95, 1.0)},
	"istasyon": {"n": "Hemşire istasyonu (2. kat)", "hx": 4.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.74, 0.78, 0.7), "floor": Color(0.46, 0.46, 0.4), "light": Color(1.0, 0.92, 0.76)},
	"kat2": {"n": "2. kat koridoru", "hx": 1.6, "z0": -14.0, "z1": 4.0, "wall": Color(0.74, 0.78, 0.7), "floor": Color(0.46, 0.46, 0.4), "light": Color(1.0, 0.92, 0.76)},
	"gunsalon": {"n": "Gün salonu", "hx": 5.0, "z0": -6.0, "z1": 3.0, "wall": Color(0.82, 0.76, 0.6), "floor": Color(0.5, 0.42, 0.32), "light": Color(1.0, 0.88, 0.62)},
	"yemekhane": {"n": "Yemekhane", "hx": 5.0, "z0": -7.0, "z1": 3.0, "wall": Color(0.78, 0.78, 0.7), "floor": Color(0.5, 0.5, 0.45), "light": Color(1.0, 0.95, 0.85)},
	"bahce": {"n": "Bahçe", "gz0": -13.0, "hx": 8.0, "z0": -10.0, "z1": 4.0, "wall": Color(0.45, 0.43, 0.38), "floor": Color(0.27, 0.32, 0.2), "light": Color(1.0, 0.78, 0.55), "open": true, "sky": Color(0.62, 0.5, 0.42), "ph": Vector3(-5.6, 1.25, -5.4), "phm": "box"},
	"daire": {"n": "Alp'ın dairesi", "hx": 3.5, "z0": -4.5, "z1": 3.0, "wall": Color(0.7, 0.64, 0.55), "floor": Color(0.42, 0.3, 0.2), "light": Color(1.0, 0.84, 0.62)},
	"ofis": {"n": "Belediye imar arşivi", "hx": 4.0, "z0": -6.0, "z1": 3.0, "wall": Color(0.68, 0.68, 0.62), "floor": Color(0.38, 0.36, 0.32), "light": Color(1.0, 0.96, 0.88)},
	"zemin": {"n": "Zemin kat koridoru", "hx": 1.5, "z0": -33.6, "z1": 0.0, "wall": Color(0.72, 0.74, 0.68), "floor": Color(0.5, 0.52, 0.48), "light": Color(0.95, 0.97, 0.92)},
	"merdiven": {"n": "Zemin–1. kat merdiveni", "hx": 2.5, "z0": -7.0, "z1": 3.0, "wall": Color(0.68, 0.7, 0.66), "floor": Color(0.4, 0.42, 0.4), "light": Color(0.95, 0.95, 0.88)},
	"r209": {"n": "Oda 209", "hx": 3.0, "z0": -5.0, "z1": 3.0, "wall": Color(0.7, 0.72, 0.66), "floor": Color(0.42, 0.37, 0.3), "light": Color(1.0, 0.92, 0.75)},
	"kapi": {"n": "Hastane kapısı", "hx": 8.0, "z0": -10.0, "z1": 4.0, "wall": Color(0.42, 0.42, 0.4), "floor": Color(0.3, 0.32, 0.26), "light": Color(0.85, 0.88, 0.95), "open": true, "sky": Color(0.55, 0.6, 0.66)},
}

var order: Array = []
var spot_nodes: Array = []     # [{body, mesh, label}]
var phone_nodes: Array = []
var spots_data: Array = []
var rooms: Dictionary = {}       # loc -> kok dugum
var doors: Dictionary = {}       # ad -> {pivot, open, locked}
var actors: Dictionary = {}      # ad -> {node, d (veri satiri), loc}
var patients: Array = []         # K2'deki uc hasta: [kisi, battaniye, ...] sirayla R., B., M.
var patient_home: Array = []     # yataktaki yerleri
var stretchers: Array = []       # 19.3: uc sedye, hastalarla ayni sirada
var monitors: Array = []         # {mm, at, seed, calm}: calm 0 duzensiz, 1 duzenli ritim
var desk_mon: Node3D
var safe_tw: Tween
var safe_to: Array = []
var safe: Node3D                 # Basbekim kasasi: "Kapi" ve "Cekmece" ayri dugum
var office: Dictionary = {}      # masadaki kucuk esyalar: kayit, fincan, defter, foto
var glow_door: Node3D            # koridor: 4.4 ve 20.3'teki gizli kapinin isigi
var mats: Dictionary = {}
var dot_tex: ImageTexture
var set_nodes: Dictionary = {}   # SET'teki esyalar
var moved: Dictionary = {}       # sahnede yeri degisen dugum -> ilk yeri; bolum basinda geri konur

# Bolume / role bagli esyalar: ad -> [oda, model, yer, yon, olcek, bolumler ([]: hepsi), rol (-1: ikisi), kosullar, carpisma kutusu [boyut, merkez]]
const VIEW_NIGHT := Color(0.055, 0.075, 0.13)
const SET := {
	"fotokopi": ["arsiv", "fotokopi", Vector3(4.66, 0, -6.5), -90.0, 1.0, [], -1, [], [Vector3(0.66, 0.95, 0.66), Vector3(0, 0.475, 0)]],
	"form10": ["arsiv", "mine_taburcu", Vector3(-4.52, 0.962, -9.16), 82.0, 1.0, ["10"], 1, ["m:fis"], []],
	"fis10": ["arsiv", "mine_indeks", Vector3(-4.52, 0.962, -8.86), 97.0, 1.0, ["10"], 1, ["m:fis"], []],
	"pano": ["koridor", "pano_kapi_yeni", Vector3(-1.495, 0, 2.3), 90.0, 1.0, ["10", "11", "12", "13", "14", "15", "16", "17", "18", "19"], 1, [], []],
	"mdefter": ["mutfak", "mutfak_defter", Vector3(-0.75, 0.90, -4.25), 0.0, 1.0, ["15"], 1, [], []],
	"tepsi1": ["mutfak", "tepsi_mavi", Vector3(0.0, 0.90, -4.30), 0.0, 1.0, ["15"], 1, [], []],
	"tepsi2": ["mutfak", "tepsi_duz", Vector3(0.48, 0.90, -4.30), 0.0, 1.0, ["15"], 1, [], []],
	"tepsi3": ["mutfak", "tepsi_duz", Vector3(0.96, 0.90, -4.30), 0.0, 1.0, ["15"], 1, [], []],
	"tepsi13": ["mutfak", "tepsi_duz", Vector3(0.0, 0.90, -4.12), 0.0, 1.0, ["13"], 1, [], []],
	"tus": ["koridor", "tustakim_4renk", Vector3(-1.495, 1.45, 3.15), 90.0, 3.0, ["11"], -1, [], []],
	"tepsi4": ["mutfak", "tepsi_duz", Vector3(-3.6, 1.115, -2.5), 90.0, 1.0, ["15"], 1, [], []],
	"dolap216": ["r216", "dolap_arka_tahta", Vector3(2.72, 0, -1.4), -90.0, 1.0, ["15"], 1, [], [Vector3(0.70, 1.9, 0.54), Vector3(0, 0.95, 0)]],
	"kopru": ["r216", "kopru_kazima", Vector3(2.990, 1.25, -1.4), -90.0, 1.0, ["15"], 1, [], []],
	"tdolap": ["koridor", "temizlik_dolabi", Vector3(1.065, 0, -1.6), -90.0, 1.0, [], -1, [], [Vector3(1.0, 2.1, 0.03), Vector3(0, 1.05, -0.41), Vector3(0.03, 2.1, 0.85), Vector3(-0.485, 1.05, 0), Vector3(0.03, 2.1, 0.85), Vector3(0.485, 1.05, 0)]],
	"saksi": ["r212", "saksi_ilac", Vector3(0.35, 0.966, -4.84), 0.0, 1.0, [], -1, [], []],
	"not13": ["r212", "not_ndemirtas", Vector3(-3.15, 0.566, -3.55), 62.0, 1.0, ["13"], 1, ["!s:not"], []],
	"telefon": ["daire", "alp_telefon", Vector3(-0.80, 0.787, -3.50), 24.0, 1.0, [], 1, [], []],
	"sepet": ["r216", "cop_sepeti", Vector3(1.3, 0, -4.45), 0.0, 1.0, ["2"], 0, [], [Vector3(0.30, 0.40, 0.38), Vector3(0, 0.2, 0)]],
	"resim": ["gunsalon", "resim_kopru", Vector3(-1.95, 0.752, -2.50), 0.0, 1.0, ["1"], 0, [], []],
	"ekim": ["r214", "takvim_oda214", Vector3(3.998, 1.6, -3.1), -90.0, 1.0, ["1"], 0, [], []],
	"kroki": ["r214", "kroki_sahil", Vector3(-3.25, 1.55, -4.998), 0.0, 1.0, [], 0, ["!s:gece4"], []],
	"kasim": ["r212", "takvim_kasim", Vector3(3.998, 1.6, -3.0), -90.0, 1.0, ["8"], 1, [], []],
	"aralik": ["daire", "takvim_aralik", Vector3(3.498, 1.5, -0.8), -90.0, 1.0, ["5"], 1, [], []],
	"harita": ["daire", "harita_alp", Vector3(-1.38, 0.793, -3.68), 4.0, 1.0, ["1", "2", "4"], 1, [], []],
	"dosya": ["istasyon", "dosya_sila", Vector3(-0.95, 1.052, -2.38), 0.0, 1.0, ["2"], 0, ["m:kutu"], []],
	"ruhsat": ["ofis", "ruhsat", Vector3(-3.44, 0.83, -1.0), 90.0, 1.0, ["2", "3"], 1, [], []],
	"plan": ["ofis", "plan_hastane", Vector3(0.45, 0.793, -3.38), 0.0, 1.0, ["2", "3"], 1, [], []],
	"fark": ["ofis", "plan_farki", Vector3(2.66, 0.793, -1.2), -90.0, 1.0, ["3"], 1, ["m:fark"], []],
	"tkart": ["bahce", "telefon_karti", Vector3(-5.54, 0.931, -5.455), 14.0, 1.0, ["3", "4"], 0, [], []],
	"yarim": ["giris", "postit_yarim", Vector3(0.9, 1.002, -5.76), -8.0, 1.0, ["7"], 1, [], []],
	"bakimda": ["kat2", "bakimda_kagit", Vector3(1.553, 1.45, -8.0), -90.0, 1.0, ["8"], 1, [], []],
	"ss0417": ["k2", "ss0417", Vector3(5.40, 0.772, -2.62), 0.0, 1.0, ["12"], 1, [], []],
	"ss0231": ["k2", "ss0231", Vector3(5.69, 0.772, -2.69), 0.0, 1.0, ["12"], 1, [], []],
	"ss0303": ["k2", "ss0303", Vector3(5.69, 0.784, -2.62), 0.0, 1.0, ["12"], 1, [], []],
	"mezarlik": ["k2", "mezarlik_kayit", Vector3(5.90, 0.800, -2.58), -6.0, 1.0, ["12"], 1, [], []],
	"bilgisayar": ["ofis", "bilgisayar", Vector3(3.00, 0.790, -0.80), -90.0, 1.0, [], -1, [], []],
	"kupur": ["ofis", "haber_kupuru", Vector3(0.60, 0.793, -3.22), 0.0, 1.0, ["5"], 1, [], []],
	"cekmece": ["nuray", "cekmeceli_dolap", Vector3(1.3, 0, -4.74), 0.0, 1.0, [], -1, [], [Vector3(0.55, 0.70, 0.48), Vector3(0, 0.35, 0)]],
}


func _mat(c: Color, emis: float = 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	if emis > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emis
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


func _text(parent: Node, t: String, pos: Vector3, px: float, col: Color, billboard: bool = true) -> Label3D:
	var l := Label3D.new()
	l.text = t
	l.pixel_size = px
	l.font_size = 32
	l.modulate = col
	l.outline_size = 8
	l.position = pos
	if billboard:
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	parent.add_child(l)
	return l


func origin_of(loc: String) -> Vector3:
	return ORIGIN + Vector3(order.find(loc) * 40.0, 0.0, 0.0)


func outside(p: Vector3) -> bool:       # bahce ve mezarlik: duvarlarin ustunden oteki odalar gorunmesin
	var i := roundi((p.x - ORIGIN.x) / 40.0)
	return p.z > 200.0 and i >= 0 and i < order.size() and LOCS[order[i]].has("sky")


func spawn(loc: String) -> Vector3:
	var d: Dictionary = LOCS[loc]
	return origin_of(loc) + Vector3(0.0, 0.02, float(d["z1"]) - 1.0)


func loc_name(loc: String) -> String:
	return String(LOCS[loc]["n"])


func build() -> void:
	order = LOCS.keys()
	for loc in order:
		_room(loc)
	for k in SET:
		var q: Array = SET[k]
		var n := model(q[1])
		n.position = q[2]
		n.rotation_degrees.y = q[3]
		n.scale = Vector3.ONE * float(q[4])
		(rooms[q[0]] as Node3D).add_child(n)
		if not (q[8] as Array).is_empty():
			for j in range(0, (q[8] as Array).size(), 2):
				_box(n, q[8][j], q[8][j + 1], null).visible = false
		set_nodes[k] = n
	var scr := (set_nodes["bilgisayar"] as Node3D).find_child("Ekran", true, false) as MeshInstance3D      # ekran kendi isigiyla okunur
	var sm := (scr.get_active_material(0) as StandardMaterial3D).duplicate() as StandardMaterial3D
	sm.emission_enabled = true
	sm.emission = Color.BLACK
	sm.emission_operator = BaseMaterial3D.EMISSION_OP_ADD
	sm.emission_texture = sm.albedo_texture
	sm.emission_energy_multiplier = 0.55
	sm.albedo_color = Color(0.45, 0.45, 0.45)
	scr.material_override = sm
	for k in ["tepsi2", "tepsi3", "tepsi13"]:                # R. ve B.: mavi etiket, uzerinde yazi yok
		((set_nodes[k] as Node3D).find_child("Etiket", true, false) as MeshInstance3D).material_override = _mat(Color(0.12, 0.33, 0.66))
	for q in [["Ust", "taburcu_bos", Vector3(-0.06, 0.447, 0.0)], ["Alt", "hocam_defteri", Vector3(-0.05, 0.146, 0.0)], ["Alt", "postit_suclamak", Vector3(0.165, 0.146, 0.06)]]:
		var c := model(q[1])
		c.name = {"taburcu_bos": "Formlar", "hocam_defteri": "Hocam", "postit_suclamak": "Postit"}[q[1]]
		c.position = q[2]
		(set_nodes["cekmece"] as Node3D).find_child(q[0], true, false).add_child(c)


func remember(n: Node3D) -> void:
	if not moved.has(n) and not n.is_queued_for_deletion() and rooms.values().any(func(r): return r.is_ancestor_of(n)):
		moved[n] = n.transform


## Bolume, role ve kosullara gore SET esyalari; gizliyken carpismasi da yoktur.
func refresh_set(sid: String, role: int, all: Callable) -> void:
	for k in SET:
		var q: Array = SET[k]
		var v: bool = ((q[5] as Array).is_empty() or sid in q[5]) and (int(q[6]) < 0 or int(q[6]) == role) and bool(all.call(q[7]))
		var n: Node3D = set_nodes[k]
		if n.visible == v and n.has_meta("v"):
			continue
		n.set_meta("v", v)
		n.visible = v
		for sb in n.find_children("*", "StaticBody3D", true, false):
			(sb as StaticBody3D).collision_layer = 1 if v else 0
	var sk: Node3D = set_nodes["saksi"]                 # 13.1: toprak taze, kenarda tek hap
	(sk.find_child("Taze", true, false) as Node3D).visible = sid.is_valid_int() and int(sid) >= 13
	((set_nodes["sepet"] as Node3D).find_child("Etiket", true, false) as Node3D).visible = bool(all.call("m:orhan2"))      # 2.3: ilk bakista sepet bombos gorunur
	var ev: bool = all.call("s:salon")                  # 1.3: evi oyuncu ekler
	(set_nodes["resim"] as Node3D).find_child("Bos", true, false).visible = not ev
	(set_nodes["resim"] as Node3D).find_child("Ev", true, false).visible = ev
	(set_nodes["ankesor_bahce"] as Node3D).find_child("Bant", true, false).visible = sid.is_valid_int() and int(sid) >= 7      # yalnizca Yil 1 (C2 7.1)
	(sk.find_child("Hap", true, false) as Node3D).visible = sid == "13" and bool(all.call("!f_hap"))


func _room(loc: String) -> void:
	var d: Dictionary = LOCS[loc]
	var o := origin_of(loc)
	var hx: float = d["hx"]
	var z0: float = d["z0"]
	var z1: float = d["z1"]
	var len_z := z1 - z0
	var mid := (z0 + z1) * 0.5
	var root := Node3D.new()
	root.name = "Room_" + loc
	root.position = o
	add_child(root)
	rooms[loc] = root
	var wall_m := _surf(d["wall"], "painted_plaster_wall", 0.45, 1.25)
	var wood_f: bool = loc in ["daire", "hhodasi", "gunsalon", "cemal", "ofis"]
	var floor_m := _surf(d["floor"], "old_wooden_floor_01" if wood_f else ("concrete_floor_worn_001" if loc in ["k2", "mezarlik", "bahce", "kapi"] else "old_linoleum_flooring_01"), 0.5, 1.9)
	_box(root, Vector3(hx * 2.0 + 0.4, 0.2, len_z + 0.4), Vector3(0, -0.1, mid), floor_m)
	if not d.get("open", false):
		_box(root, Vector3(hx * 2.0 + 0.4, 0.2, len_z + 0.4), Vector3(0, H + 0.1, mid), _mat(Color(0.8, 0.8, 0.78)))
	else:
		_box(root, Vector3(hx * 2.0 + 0.4, 0.2, len_z + 0.4), Vector3(0, H + 6.0, mid), _mat(d.get("sky", Color(0.05, 0.06, 0.1)), 0.9 if d.has("sky") else 0.0), false).set_meta("gok", true)
	var wh: float = H if not d.get("open", false) else 1.2
	if loc == "final":           # bati duvarinda gercek kapi boslugu; ardinda kisa, los bir koridor (F.2: girenler oradan yurur)
		for q in [[z0 - 0.2, 0.62], [1.60, z1 + 0.2]]:
			_box(root, Vector3(0.2, wh, float(q[1]) - float(q[0])), Vector3(-hx - 0.1, wh * 0.5, (float(q[0]) + float(q[1])) * 0.5), wall_m)
		_box(root, Vector3(0.2, wh - 2.18, 0.98), Vector3(-hx - 0.1, (wh + 2.18) * 0.5, 1.11), wall_m)
		_box(root, Vector3(2.8, 0.2, 2.2), Vector3(-hx - 1.6, -0.1, 1.11), floor_m)
		_box(root, Vector3(2.8, 0.2, 2.2), Vector3(-hx - 1.6, H + 0.1, 1.11), _mat(Color(0.5, 0.5, 0.48)))
		_box(root, Vector3(0.1, H, 2.2), Vector3(-hx - 2.9, H * 0.5, 1.11), wall_m)
		for sz in [0.05, 2.17]:
			_box(root, Vector3(2.8, H, 0.1), Vector3(-hx - 1.6, H * 0.5, sz), wall_m)
		var cl := OmniLight3D.new()
		cl.position = Vector3(-hx - 1.7, 2.6, 1.1)
		cl.omni_range = 3.0
		cl.light_energy = 0.35
		root.add_child(cl)
	else:
		_box(root, Vector3(0.2, wh, len_z + 0.4), Vector3(-hx - 0.1, wh * 0.5, mid), wall_m)
	_box(root, Vector3(0.2, wh, len_z + 0.4), Vector3(hx + 0.1, wh * 0.5, mid), wall_m)
	if loc == "bahce":           # 19.5: arka kapi; kapaliyken duvarin parcasi
		_box(root, Vector3(13.8, wh, 0.2), Vector3(-1.3, wh * 0.5, z0 - 0.1), wall_m)
		_box(root, Vector3(1.5, wh, 0.2), Vector3(7.45, wh * 0.5, z0 - 0.1), wall_m)
		for px in [5.55, 6.75]:
			_box(root, Vector3(0.16, 2.3, 0.24), Vector3(px, 1.15, z0 - 0.1), wall_m)
		_door(root, "arka", Vector3(6.67, 0, z0 - 0.06), 1.03, 180.0, Color(0.20, 0.27, 0.22), -100.0)
		_box(root, Vector3(3.4, 0.2, 7.0), Vector3(6.15, -0.1, z0 - 3.7), floor_m)          # mezarlik yolu
		for k in 6:
			_box(root, Vector3(0.9, 0.03, 0.5), Vector3(6.15 + 0.10 * sin(k * 2.1), 0.015, z0 - 0.9 - k * 0.95), _surf(Color(0.5, 0.5, 0.48), "concrete_floor_worn_001", 1.3, 1.5), false)
		for sx in [4.5, 7.8]:
			_box(root, Vector3(0.2, wh, 7.0), Vector3(sx, wh * 0.5, z0 - 3.7), wall_m)
		_box(root, Vector3(3.5, wh, 0.2), Vector3(6.15, wh * 0.5, z0 - 7.1), wall_m)
	else:
		_box(root, Vector3(hx * 2.0 + 0.4, wh, 0.2), Vector3(0, wh * 0.5, z0 - 0.1), wall_m)
	_box(root, Vector3(hx * 2.0 + 0.4, wh, 0.2), Vector3(0, wh * 0.5, z1 + 0.1), wall_m)
	var light := OmniLight3D.new()
	light.position = Vector3(0, H - 0.4, mid)
	light.omni_range = maxf(len_z, hx * 2.0) * 1.1
	light.light_energy = 1.1 if not d.get("open", false) else 0.5
	light.light_color = d["light"]
	root.add_child(light)
	if len_z > 12.0:
		var l2 := OmniLight3D.new()
		l2.position = Vector3(0, H - 0.4, z0 + 3.0)
		l2.omni_range = 9.0
		l2.light_energy = 0.9
		l2.light_color = d["light"]
		root.add_child(l2)
		var l3 := OmniLight3D.new()
		l3.position = Vector3(0, H - 0.4, z1 - 3.0)
		l3.omni_range = 9.0
		l3.light_energy = 0.9
		l3.light_color = d["light"]
		root.add_child(l3)
	if len_z > 25.0:
		for k in range(1, 4):
			var l4 := OmniLight3D.new()
			l4.position = Vector3(0, H - 0.4, lerpf(z0, z1, k / 4.0))
			l4.omni_range = 11.0
			l4.light_energy = 0.9
			l4.light_color = d["light"]
			root.add_child(l4)
	if not d.get("open", false):
		var home: bool = loc in ["daire", "hhodasi"]
		for l: Node in root.get_children():
			if l is OmniLight3D and absf((l as OmniLight3D).position.y - (H - 0.4)) < 0.01:
				_lamp(root, (l as OmniLight3D).position.x, (l as OmniLight3D).position.z, len_z > hx * 2.0 + 2.0, home, d["light"])
		var wl: Color = d["wall"]
		if loc in PAINTED:
			_dado(root, hx, z0, z1, wl)
		_skirting(root, hx, z0, z1, _surf(Color(0.30, 0.20, 0.13), "old_wooden_floor_01", 1.2, 1.6) if wood_f else _mat(Color(wl.r * 0.55, wl.g * 0.57, wl.b * 0.56)), loc != "final")
	_decor(root, loc, d)


func _surf(c: Color, tex: String, tile: float, gain: float) -> StandardMaterial3D:
	var key := "%s%s" % [tex, c]
	if not mats.has(key):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(minf(c.r * gain, 1.0), minf(c.g * gain, 1.0), minf(c.b * gain, 1.0))
		get_parent()._pbr(m, tex, tile)
		mats[key] = m
	return mats[key]


## assets/models altindaki bir modeli carpismasiz yukler.
func model(id: String) -> Node3D:
	if id == "kagit_katli":      # 19.3: Orhan'in kagidi; kaynak ne yazdigini soylemez, katli durur
		var kn := Node3D.new()
		for q in [[0.0, 0.0], [0.0016, 1.5]]:
			_box(kn, Vector3(0.105, 0.0012, 0.074), Vector3(0, q[0], 0), _mat(Color(0.88, 0.86, 0.80)), false).rotation_degrees.y = q[1]
		return kn
	for ext in ["gltf", "glb"]:
		var path := "res://assets/models/%s/%s.%s" % [id, id, ext]
		if ResourceLoader.exists(path):
			return (load(path) as PackedScene).instantiate()
	push_error("Model yok: " + id)
	return null


## Gorunmeyen carpisma kutusu (modelin sade govdesi).
func _solid(root: Node3D, size: Vector3, pos: Vector3) -> void:
	_box(root, size, pos, null).visible = false


func _prop(root: Node3D, id: String, pos: Vector3, rot: float = 0.0, scl: float = 1.0, solid: bool = true) -> Node3D:
	return get_parent().prop(id, root.position + pos, rot, scl, solid)


func _bed(root: Node3D, x: float, z: float, blanket: Color = Color(0.74, 0.80, 0.80)) -> void:
	# basi -Z'de, 0.95 x 2.05 m; ust yuzu y = 0.56
	var b := _prop(root, "hasta_yatagi", Vector3(x, 0, z), 0.0, 1.0, false)
	var o := b.find_child("Ortu", true, false) as MeshInstance3D
	var om := (o.get_active_material(0) as StandardMaterial3D).duplicate() as StandardMaterial3D
	om.albedo_color = blanket
	o.material_override = om
	_solid(root, Vector3(0.92, 0.15, 1.98), Vector3(x, 0.485, z))


func _window(root: Node3D, x: float, z: float, night: bool = false) -> void:
	# agac + uzakta su deposu: 214, 212 ve Final'de ayni manzara (C1 0.1, C4 F kural 3)
	var vw := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(1.8, 1.3)
	vw.mesh = qm
	var vm := StandardMaterial3D.new()
	vm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	vm.albedo_texture = load("res://assets/textures/manzara/manzara.jpg")
	vm.albedo_color = VIEW_NIGHT if night else Color.WHITE
	vw.material_override = vm
	vw.position = Vector3(x, 1.6, z + 0.055)
	vw.set_meta("manzara", true)
	root.add_child(vw)
	var fr := _mat(Color(0.82, 0.8, 0.75))
	for sx in [-0.92, 0.0, 0.92]:
		_box(root, Vector3(0.05, 1.4, 0.05), Vector3(x + sx, 1.6, z + 0.10), fr, false)
	for sy in [0.94, 2.26]:
		_box(root, Vector3(1.9, 0.05, 0.08), Vector3(x, sy, z + 0.10), fr, false)


## Tavan lambasi: isik kaynaginin altinda gorunen armatur (koridor ve odalarda panel, evde ve makam odasinda yuvarlak).
func _lamp(root: Node3D, x: float, z: float, along: bool, round_: bool, col: Color) -> void:
	var glow := _mat(Color(0.96, 0.95, 0.92).lerp(col, 0.35), 1.1).duplicate() as StandardMaterial3D
	var g: MeshInstance3D
	if round_:
		g = MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.17
		sm.height = 0.17
		sm.is_hemisphere = false
		g.mesh = sm
		g.position = Vector3(x, H - 0.045, z)
		g.material_override = glow
		root.add_child(g)
		var rim := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.19
		cm.bottom_radius = 0.19
		cm.height = 0.035
		rim.mesh = cm
		rim.position = Vector3(x, H - 0.0175, z)
		rim.material_override = _mat(Color(0.55, 0.47, 0.34))
		root.add_child(rim)
	else:
		var sz := Vector3(0.30, 0.045, 1.20) if along else Vector3(1.20, 0.045, 0.30)
		_box(root, sz, Vector3(x, H - 0.0225, z), _mat(Color(0.80, 0.81, 0.80)), false)
		g = _box(root, Vector3(sz.x - 0.05, 0.012, sz.z - 0.05), Vector3(x, H - 0.049, z), glow, false)
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.set_meta("lamba", true)


## Supurgelik: kapali odalarda duvar dibi boyunca (carpismasiz, 1,5 cm cikinti).
func _skirting(root: Node3D, hx: float, z0: float, z1: float, mat: Material, west: bool) -> void:
	for sx in ([-1.0, 1.0] if west else [1.0]):
		_box(root, Vector3(0.015, 0.10, z1 - z0), Vector3(sx * (hx - 0.0075), 0.05, (z0 + z1) * 0.5), mat, false)
	for q in [[z0, 1.0], [z1, -1.0]]:
		_box(root, Vector3(hx * 2.0, 0.10, 0.015), Vector3(0, 0.05, float(q[0]) + float(q[1]) * 0.0075), mat, false)


const PAINTED := ["koridor", "kose", "r212", "r214", "r216", "r209", "istasyon", "kat2", "gunsalon", "yemekhane", "zemin", "merdiven", "giris", "terapi"]


## Hastane duvari: alt yarida yagli boya ve ustunde ince cizgi (2-4 mm, carpismasiz; duvara asili seyler onunde kalir).
func _dado(root: Node3D, hx: float, z0: float, z1: float, wl: Color) -> void:
	var low := _surf(wl.lerp(Color(0.36, 0.47, 0.43), 0.55).darkened(0.12), "painted_plaster_wall", 0.45, 1.25)
	var line := _mat(wl.lerp(Color(0.20, 0.27, 0.25), 0.75))
	for q in [[1.15, 0.575, 0.002, low], [0.025, 1.1625, 0.004, line]]:
		for sx in [-1.0, 1.0]:
			_box(root, Vector3(q[2], q[0], z1 - z0), Vector3(sx * (hx - float(q[2]) * 0.5), q[1], (z0 + z1) * 0.5), q[3], false)
		for w in [[z0, 1.0], [z1, -1.0]]:
			_box(root, Vector3(hx * 2.0, q[0], q[2]), Vector3(0, q[1], float(w[0]) + float(w[1]) * float(q[2]) * 0.5), q[3], false)


## Oda kapisi (sus: sahneler kapiyi acmaz; gecisler bolum akisiyla olur) ve yanindaki dugme.
func _way_out(root: Node3D, x: float, z1: float) -> void:
	_prop(root, "kapi_oda", Vector3(x, 0, z1), 180.0, 1.0, false)
	_prop(root, "elektrik_anahtari", Vector3(x - 0.72, 1.25, z1 - 0.004), 180.0, 1.0, false)


## Duvar dibine dosya dolaplari.
func _cabinets(root: Node3D, at: Vector3, n: int, rot: float = 0.0) -> void:
	var step := Vector3(0.48, 0, 0).rotated(Vector3.UP, deg_to_rad(rot))
	for k in n:
		_prop(root, "dosya_dolabi", at + step * k, rot)


func _clock(root: Node3D, pos: Vector3, h: int, mn: int) -> void:
	# yazisiz duvar saati; akrep ve yelkovan gercekten bu saati gosterir
	var rim := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.16
	cm.bottom_radius = 0.16
	cm.height = 0.04
	rim.mesh = cm
	rim.rotation_degrees.x = 90.0
	rim.position = pos
	rim.material_override = _mat(Color(0.93, 0.92, 0.88))
	root.add_child(rim)
	for q in [[0.09, 0.016, (h % 12) * 30.0 + mn * 0.5], [0.135, 0.010, mn * 6.0]]:
		var piv := Node3D.new()
		piv.position = pos + Vector3(0, 0, 0.025)
		piv.rotation_degrees.z = -float(q[2])
		root.add_child(piv)
		_box(piv, Vector3(q[1], q[0], 0.004), Vector3(0, float(q[0]) * 0.5, 0), _mat(Color(0.05, 0.05, 0.05)), false)
	for k in 12:
		var a := TAU * k / 12.0
		_box(root, Vector3(0.008, 0.02, 0.004), pos + Vector3(sin(a) * 0.14, cos(a) * 0.14, 0.022), _mat(Color(0.2, 0.2, 0.2)), false).rotation.z = -a


func _glass(root: Node3D, size: Vector3, pos: Vector3) -> void:
	# goruntu ve bakis gecer, oyuncu gecemez (katman 16)
	var m := _mat(Color(0.7, 0.88, 0.95, 0.16))
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.roughness = 0.05
	var mi := _box(root, size, pos, m, true)
	(mi.get_child(0) as StaticBody3D).collision_layer = 16


func _door(root: Node3D, id: String, hinge: Vector3, width: float, yaw: float, col: Color, open_deg: float = -95.0) -> void:
	# mentese noktasi + kapali yon; kanat mentese ekseninde doner, carpismasi birlikte gelir
	var piv := Node3D.new()
	piv.position = hinge
	piv.rotation_degrees.y = yaw
	root.add_child(piv)
	_box(piv, Vector3(width, 2.15, 0.06), Vector3(width * 0.5, 1.075, 0), _surf(col, "painted_plaster_wall", 1.4, 1.25))
	if width > 0.9:                       # iki yuzde kabartma gobekler
		for q in [[0.58, 0.72], [1.53, 0.84]]:
			_box(piv, Vector3(width - 0.28, q[1], 0.084), Vector3(width * 0.5, q[0], 0), _surf(col.darkened(0.10), "painted_plaster_wall", 1.4, 1.25), false)
	_box(piv, Vector3(0.12, 0.03, 0.12), Vector3(width - 0.1, 1.02, 0), _mat(Color(0.75, 0.75, 0.72)), false)
	doors[id] = {"pivot": piv, "yaw": yaw, "open_deg": open_deg, "open": false}


func set_door(id: String, open: bool, secs: float = 0.7) -> void:
	var d: Dictionary = doors[id]
	d["open"] = open
	var to: float = deg_to_rad(float(d["yaw"]) + (float(d["open_deg"]) if open else 0.0))
	if secs <= 0.0 or not is_inside_tree():
		(d["pivot"] as Node3D).rotation.y = to
		return
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(d["pivot"], "rotation:y", to, secs)


func reset_doors() -> void:
	for id in doors:
		set_door(id, false, 0.0)
	if glow_door != null:
		glow_door.visible = false


func _tulle() -> StandardMaterial3D:
	var m := _mat(Color(0.86, 0.83, 0.74, 0.5))
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m


func _decor(root: Node3D, loc: String, d: Dictionary) -> void:
	var z0: float = d["z0"]
	var z1: float = d["z1"]
	var hx: float = d["hx"]
	var wall_m := _surf(d["wall"], "painted_plaster_wall", 0.45, 1.25)
	var wood := _surf(Color(0.35, 0.24, 0.16), "old_wooden_floor_01", 1.2, 1.6)
	match loc:
		"r212", "r214", "r216", "r209", "final":
			_bed(root, -hx + 0.75, z0 + 1.2)
			_prop(root, "komodin", Vector3(hx - 0.8, 0, z0 + 0.6), 0.0, 1.0, false)
			_solid(root, Vector3(1.0, 0.7, 0.5), Vector3(hx - 0.8, 0.35, z0 + 0.6))
			_window(root, 0.0, z0)
			if loc != "final":
				_prop(root, "radyator", Vector3(0.45, 0, z0), 0.0, 1.0, false)                 # 209: kapagin altinda isaret var (C2 5.2)
				_prop(root, "perde", Vector3(0, 1.72 if loc == "r212" else 1.6, z0), 0.0, 0.9 if loc == "r212" else 1.0, false)
				_way_out(root, 0.0, z1)
			if loc == "r214":            # iki kisilik oda: ikinci yatak Nehir'in
				_bed(root, hx - 0.75, 0.6, Color(0.82, 0.76, 0.62))
				_prop(root, "vintage_cabinet_01", Vector3(hx - 0.45, 0, -2.1), -90.0, 0.8)
			if loc == "final":
				_prop(root, "painted_wooden_chair_01", Vector3(0.3, 0, -2.12), 0.0, 1.0, false)
				for q in [[-0.9, true], [-0.6, false]]:       # iki plastik bardak: biri dolu, biri bos
					var cup := model("plastik_bardak_final")
					(cup.find_child("Su", true, false) as Node3D).visible = q[1]
					cup.name = "Bardak_dolu" if q[1] else "Bardak_bos"
					cup.position = Vector3(hx + q[0], 0.70, z0 + 0.6)
					root.add_child(cup)
				_box(root, Vector3(0.95, 1.5, 0.05), Vector3(0.52, 1.62, z0 + 0.2), _tulle(), false)    # yarim perde: ardinda su deposu secilir
				_clock(root, Vector3(-1.55, 2.2, z0 + 0.03), 16, 40)
				_door(root, "final", Vector3(-hx + 0.02, 0, 1.6), 0.95, 90.0, Color(0.7, 0.66, 0.56), -88.0)
			if loc == "r212":
				_box(root, Vector3(1.9, 0.03, 0.26), Vector3(0, 0.95, z0 + 0.16), _mat(Color(0.80, 0.78, 0.73)), false)       # pencere onu: saksi burada (C2 7.1, 13.1)
		"hhodasi":
			_prop(root, "metal_office_desk", Vector3(-1.0, 0, z0 + 1.6))
			_prop(root, "painted_wooden_chair_01", Vector3(-1.0, 0, z0 + 0.75), 0.0, 1.0, false)
			_box(root, Vector3(1.0, 0.42, 0.50), Vector3(0.55, 0.21, z0 + 0.27), wood)              # alcak dolap, ustunde kasa; onunde sehpada bonsai (C4 17.2)
			safe = _prop(root, "kasa_6hane", Vector3(0.55, 0.42, z0 + 0.27))
			for sx in [-0.13, 0.13]:
				for sz in [-0.10, 0.10]:
					_box(root, Vector3(0.03, 0.46, 0.03), Vector3(0.20 + sx, 0.23, z0 + 0.84 + sz), wood, false)
			_box(root, Vector3(0.36, 0.03, 0.28), Vector3(0.20, 0.475, z0 + 0.84), wood)
			_prop(root, "bonsai", Vector3(0.20, 0.49, z0 + 0.84), 20.0, 1.0, false)
			for q in [["kayit", "kayit_cihazi", Vector3(-1.62, 0.79, z0 + 1.80), 25.0], ["fincan", "fincan", Vector3(-0.68, 0.79, z0 + 1.22), 60.0], ["defter", "onay_defteri", Vector3(-1.0, 0.79, z0 + 1.62), 180.0], ["anahtar", "anahtarlik_nuray", Vector3(-1.34, 0.79, z0 + 1.66), 40.0], ["foto", "foto_ilk_grup", Vector3(-0.58, 0.79, z0 + 1.72), 168.0]]:
				office[q[0]] = _prop(root, q[1], q[2], q[3], 1.0, false)
			for k in 4:                       # cekmecedeki dort ampul
				var am := model("ampul_safak")
				am.rotation_degrees = Vector3(90, 8 * k - 12, 0)
				am.position = Vector3(-0.075 + 0.035 * k, 0.0475, 0.10)
				am.name = "Ampul%d" % k
				safe.find_child("Cekmece", true, false).add_child(am)
			_way_out(root, -1.4, z1)
			_prop(root, "hali", Vector3(-0.6, 0, -1.3), 0.0, 1.25, false)
			_cabinets(root, Vector3(hx - 0.32, 0, 0.2), 2, -90.0)
			_prop(root, "steel_frame_shelves_01", Vector3(-hx + 0.4, 0, -1.5), 90.0, 0.1)
			_prop(root, "cerceve_sukun_2009", Vector3(2.0, 1.7, z0 + 0.005), 0.0, 1.7, false)         # "buyuk, ahsap" (C4 17.2)
		"k2":
			_build_k2(root, d, wall_m)
		"kosu":
			_build_kosu(root, wall_m)
		"mutfak":
			_prop(root, "tezgah_mutfak", Vector3(0, 0, z0 + 0.8), 0.0, 1.0, false)
			_solid(root, Vector3(2.4, 0.9, 0.8), Vector3(0, 0.45, z0 + 0.8))
			_prop(root, "ocak", Vector3(-2.2, 0, z0 + 0.36))                                    # Hatice'nin ocagi (C3 13.3)
			_prop(root, "menfez", Vector3(-2.2, 2.45, z0), 0.0, 1.2, false)
			_way_out(root, 0.0, z1)
			_prop(root, "steel_frame_shelves_02", Vector3(-hx + 0.4, 0, -2.5), 90.0)
			_prop(root, "yemek_arabasi", Vector3(2.6, 0, -2.0), 110.0)
			_box(root, Vector3(0.8, 2.15, 0.45), Vector3(2.3, 1.075, z0 + 0.225), _surf(Color(0.60, 0.66, 0.64), "painted_plaster_wall", 1.4, 1.25))      # dolap; kapaginin arkasinda efsane kagidi (C3 15.1)
			_door(root, "mdolap", Vector3(2.7, 0, z0 + 0.49), 0.8, 180.0, Color(0.66, 0.68, 0.66), 112.0)
			((doors["mdolap"]["pivot"] as Node3D).get_child(0) as MeshInstance3D).material_override = _surf(Color(0.60, 0.66, 0.64), "painted_plaster_wall", 1.4, 1.25)
			var ef := model("efsane_kagidi")
			ef.position = Vector3(0.40, 1.45, 0.033)
			ef.scale = Vector3.ONE * 1.6
			ef.name = "Efsane"
			(doors["mdolap"]["pivot"] as Node3D).add_child(ef)
			set_nodes["efsane"] = ef
		"terapi":
			_prop(root, "koltuk", Vector3(-1.5, 0, z0 + 0.92), 0.0, 0.88, false)
			_solid(root, Vector3(1.76, 0.4, 0.7), Vector3(-1.5, 0.2, z0 + 0.92))
			_prop(root, "hali", Vector3(-0.7, 0, -2.2), 0.0, 1.0, false)
			_cabinets(root, Vector3(-hx + 0.32, 0, -2.4), 2, 90.0)
			_way_out(root, 0.0, z1)
			_box(root, Vector3(1.56, 1.56, 0.01), Vector3(2.0, 1.4, z0 + 0.01), _mat(Color(0.62, 0.76, 0.88), 0.9), false)     # disarisi
			var bal := Node3D.new()                       # balkon penceresi: solda mentese, sagda mandal
			bal.position = Vector3(1.2, 1.4, z0 + 0.07)
			root.add_child(bal)
			var bfr := _mat(Color(0.82, 0.8, 0.75))
			for q in [[1.6, 0.07, 0.8, 0.765], [1.6, 0.07, 0.8, -0.765], [0.07, 1.6, 0.035, 0.0], [0.07, 1.6, 1.565, 0.0]]:
				_box(bal, Vector3(q[0], q[1], 0.05), Vector3(q[2], q[3], 0), bfr, false)
			_glass(bal, Vector3(1.48, 1.48, 0.01), Vector3(0.8, 0, 0))
			var mnd := model("mandal_vida")
			mnd.position = Vector3(1.565, -0.1, 0.025)
			mnd.scale = Vector3(-1.3, 1.3, 1.3)
			bal.add_child(mnd)
			set_nodes["balkon"] = bal
			_prop(root, "potted_plant_02", Vector3(3.5, 0, z0 + 0.6), 0.0, 0.7, false)
			_prop(root, "painted_wooden_chair_01", Vector3(-0.2, 0, -2.6), 20.0, 1.0, false)
		"nuray":
			_prop(root, "metal_office_desk", Vector3(-1.2, 0, z0 + 0.9))
			_cabinets(root, Vector3(-hx + 0.30, 0, z0 + 0.31), 2)
			for q in [[0.17, 0.006, 0.12, 0, 0.003, 0], [0.17, 0.05, 0.006, 0, 0.025, 0.06], [0.17, 0.05, 0.006, 0, 0.025, -0.06], [0.006, 0.05, 0.12, 0.085, 0.025, 0], [0.006, 0.05, 0.12, -0.085, 0.025, 0], [0.18, 0.006, 0.13, -0.19, 0.003, 0.01]]:      # kapagi yanina konmus kutu (C4 16.4)
				_box(root, Vector3(q[0], q[1], q[2]), Vector3(-0.5 + q[3], 0.79 + q[4], z0 + 1.15 + q[5]), wood, false)
			office["kutu_anahtar"] = _prop(root, "anahtarlik_nuray", Vector3(-0.5, 0.797, z0 + 1.15), 80.0, 1.0, false)
			_prop(root, "potted_plant_02", Vector3(2.5, 0, z0 + 0.6), 0.0, 0.5, false)
			_prop(root, "kaktus", Vector3(-1.82, 0.79, z0 + 0.72), 30.0, 1.0, false)                  # C4 16.4
			set_nodes["foto16"] = _prop(root, "foto_genc_nuray", Vector3(-1.2, 1.55, z0 + 0.005), 0.0, 1.35, false)
			_door(root, "nuray", Vector3(0.5, 0, z1 - 0.02), 1.0, 180.0, Color(0.5, 0.42, 0.36), -75.0)
		"koridor":
			for z in [-6.0, -2.0, 2.0, 6.0]:
				_box(root, Vector3(0.9, 0.12, 0.3), Vector3(0, H - 0.1, z), _mat(Color(1, 1, 0.95), 1.0), false)
			_prop(root, "bank_koridor", Vector3(1.21, 0, 6.8), -90.0, 1.0, false)                      # bank (C2 14.2)
			_solid(root, Vector3(0.40, 0.05, 1.9), Vector3(1.24, 0.43, 6.8))
			for mz in [-4.0, 4.2]:
				_prop(root, "menfez", Vector3(hx, 2.5, mz), -90.0, 1.0, false)
			# boyasi farkli duvar ve icindeki gizli kapi (C1 3.3, 4.4; C3 11.2; C4 20.3)
			_box(root, Vector3(0.03, 2.6, 5.0), Vector3(-1.49, 1.3, -6.0), _surf(Color(0.64, 0.68, 0.72), "painted_plaster_wall", 0.45, 1.3), false)
			glow_door = Node3D.new()
			root.add_child(glow_door)
			_box(glow_door, Vector3(0.05, 2.15, 1.0), Vector3(-1.46, 1.075, -7.7), _mat(Color(0.94, 0.97, 1.0), 2.6), false)
			var gl := OmniLight3D.new()
			gl.position = Vector3(-1.0, 1.3, -7.7)
			gl.omni_range = 6.0
			gl.light_energy = 2.2
			gl.light_color = Color(0.9, 0.95, 1.0)
			glow_door.add_child(gl)
			glow_door.visible = false
		"giris":
			_prop(root, "banko_giris", Vector3(0, 0, z0 + 1.0), 0.0, 1.0, false)                      # resepsiyon
			_solid(root, Vector3(4.0, 1.0, 0.8), Vector3(0, 0.5, z0 + 1.0))
			_prop(root, "pano_mantar", Vector3(-3.4, 1.65, z0), 0.0, 1.0, false)
			_cabinets(root, Vector3(2.9, 0, z0 + 0.31), 2)
			_clock(root, Vector3(1.6, 2.3, z0 + 0.03), 9, 0)
			for dx in [-0.45, 0.45]:                                                              # iki kanatli ana kapi
				_prop(root, "kapi_metal", Vector3(dx, 0, z1), 180.0, 1.0, false)
			_prop(root, "potted_plant_02", Vector3(4.4, 0, 2.3), 0.0, 0.8, false)
			for x in [-4.2, -3.4]:
				_prop(root, "painted_wooden_chair_01", Vector3(x, 0, -1.0), 90.0, 1.0, false)
		"mezarlik":
			for q in [Vector3(-2.5, 4.5, -2.0), Vector3(3.0, 4.5, -2.0)]:          # ay isigi: tas numaralari okunur
				var ml := OmniLight3D.new()
				ml.position = q
				ml.omni_range = 9.0
				ml.light_energy = 2.4
				ml.light_color = Color(0.62, 0.72, 0.95)
				root.add_child(ml)
			# K-10..K-15 ve K-18..K-19 dekor; K-16 ile K-17 yan yana, tek tek (etkilesim noktalari da burada)
			for i in range(10):
				_stone(root, Vector3(-5.2 + i * 1.15, 0, -4.5 if i < 8 else -4.5), 10 + i)
			for i in range(8):
				_stone(root, Vector3(-4.6 + i * 1.3, 0, -7.0), i + 2)
			_prop(root, "potted_plant_02", Vector3(4.9, 0, -8.2), 0.0, 1.0, false)
			_prop(root, "cesme", Vector3(-5.3, 0, z1 - 1.0), 90.0, 0.8, false)
			_solid(root, Vector3(0.64, 0.95, 0.64), Vector3(-5.3, 0.47, z1 - 1.0))
		"kose":
			_prop(root, "koltuk", Vector3(-1.7, 0, z0 + 0.45), 0.0, 1.0, false)
			_solid(root, Vector3(2.0, 0.45, 0.8), Vector3(-1.7, 0.22, z0 + 0.45))
			_prop(root, "pano_mantar", Vector3(-hx, 1.65, -1.2), 90.0, 1.0, false)
			_prop(root, "potted_plant_02", Vector3(2.55, 0, z0 + 0.45), 0.0, 0.6, false)
			_way_out(root, 0.0, z1)
			_prop(root, "metal_stool_01", Vector3(1.6, 0, z0 + 1.0), 0.0, 1.0, false)
		"arsiv":
			_cabinets(root, Vector3(hx - 0.32, 0, -4.4), 4, -90.0)
			for q in [[-hx + 0.35, -0.5, 8.0], [-hx + 0.95, -0.45, -14.0], [hx - 0.4, -11.5, 20.0]]:
				_prop(root, "cardboard_box_01", Vector3(q[0], 0, q[1]), q[2])
			_way_out(root, 0.0, z1)
			for i in range(5):
				_prop(root, "steel_frame_shelves_02", Vector3(-hx + 0.4, 0, -2.0 - i * 2.0), 90.0)
			_box(root, Vector3(0.50, 0.04, 1.1), Vector3(-4.6, 0.94, -9.0), wood)                      # iki belgenin yan yana kondugu masa
			for tz in [-9.5, -8.5]:
				_box(root, Vector3(0.44, 0.92, 0.04), Vector3(-4.6, 0.46, tz), wood, false)
		"cemal":
			_prop(root, "metal_office_desk", Vector3(-0.8, 0, z0 + 1.2))
			_cabinets(root, Vector3(hx - 0.80, 0, z0 + 0.31), 2)
			_prop(root, "desk_lamp_arm_01", Vector3(-1.35, 0.76, z0 + 1.05), 0.0, 1.0, false)
			_prop(root, "potted_plant_02", Vector3(-hx + 0.45, 0, z0 + 0.5), 0.0, 0.6, false)
			_way_out(root, 0.0, z1)
		"istasyon":
			_prop(root, "banko_istasyon", Vector3(-1.0, 0, -2.4), 0.0, 1.0, false)
			_solid(root, Vector3(3.2, 1.05, 0.6), Vector3(-1.0, 0.525, -2.4))
			_cabinets(root, Vector3(-hx + 0.30, 0, z0 + 0.31), 3)
			_prop(root, "pano_mantar", Vector3(-1.3, 1.65, z0), 0.0, 1.0, false)
			_way_out(root, 0.0, z1)
			_prop(root, "medical_box", Vector3(2.8, 1.0, z0 + 0.35), 0.0, 1.0, false)
			_prop(root, "tezgah_istasyon", Vector3(2.8, 0, z0 + 0.35), 0.0, 1.0, false)
			_solid(root, Vector3(1.4, 1.0, 0.5), Vector3(2.8, 0.5, z0 + 0.35))
			_prop(root, "painted_wooden_chair_01", Vector3(-1.0, 0, -3.5), 0.0, 1.0, false)
			_clock(root, Vector3(0.6, 2.2, z0 + 0.03), 8, 0)
		"kat2":
			for q in [["209", -1.0, 1], ["212", -4.5, -1], ["214", -8.0, 1], ["216", -11.5, 1]]:
				var sx: float = float(q[2]) * 1.58
				_prop(root, "kapi_oda", Vector3(float(q[2]) * hx, 0, q[1]), -90.0 * float(q[2]), 1.0, false)
				var nl := _text(root, String(q[0]), Vector3(sx * 0.972, 1.78, q[1]), 0.004, Color(0.95, 0.93, 0.85), false)
				nl.rotation_degrees.y = -90.0 * float(q[2])
				nl.no_depth_test = false
		"gunsalon":
			for q in [[-2.2, -2.6], [2.3, -3.6]]:
				_prop(root, "masa_salon", Vector3(q[0], 0, q[1]), 0.0, 1.0, false)
				_solid(root, Vector3(1.4, 0.06, 0.9), Vector3(q[0], 0.72, q[1]))
			_prop(root, "painted_wooden_chair_01", Vector3(-2.2, 0, -3.5), 0.0, 1.0, false)
			_prop(root, "painted_wooden_chair_01", Vector3(2.3, 0, -4.5), 0.0, 1.0, false)
			_prop(root, "painted_wooden_chair_01", Vector3(-0.6, 0, -2.4), 90.0, 1.0, false)
			_window(root, 2.3, z0)
			_window(root, -2.2, z0)
			for wx in [2.3, -2.2]:
				_prop(root, "perde", Vector3(wx, 1.6, z0), 0.0, 1.0, false)
				_prop(root, "radyator", Vector3(wx, 0, z0), 0.0, 1.0, false)
			_prop(root, "koltuk", Vector3(-hx + 0.45, 0, 0.2), 90.0, 1.0, false)
			_solid(root, Vector3(0.8, 0.45, 2.0), Vector3(-hx + 0.45, 0.22, 0.2))
			_prop(root, "hali", Vector3(0.3, 0, -0.2), 0.0, 1.2, false)
			_way_out(root, 1.6, z1)
			var ck := model("gun_salonu_saati")                 # 9.33: uc dakika ileri (C1 1.4)
			ck.position = Vector3(0.0, 2.2, z0)
			(ck.find_child("Akrep", true, false) as Node3D).rotation_degrees.z = -(9 * 30.0 + 33 * 0.5)
			(ck.find_child("Yelkovan", true, false) as Node3D).rotation_degrees.z = -33 * 6.0
			root.add_child(ck)
			_prop(root, "potted_plant_02", Vector3(4.4, 0, z0 + 0.6), 0.0, 0.8, false)
		"yemekhane":
			for tx in [-2.4, 2.4]:
				_prop(root, "masa_yemekhane", Vector3(tx, 0, -2.5), 0.0, 1.0, false)
				_solid(root, Vector3(2.6, 0.06, 0.9), Vector3(tx, 0.74, -2.5))
				for cx in [-0.8, 0.0, 0.8]:
					_prop(root, "painted_wooden_chair_01", Vector3(tx + cx, 0, -3.3), 0.0, 1.0, false)
			_prop(root, "tezgah_servis", Vector3(0, 0, z0 + 0.7), 0.0, 1.0, false)
			_solid(root, Vector3(5.0, 1.0, 0.6), Vector3(0, 0.5, z0 + 0.7))
			_prop(root, "menfez", Vector3(-2.0, 2.45, z0), 0.0, 1.2, false)
			_prop(root, "menfez", Vector3(2.0, 2.45, z0), 0.0, 1.2, false)
			_prop(root, "pano_mantar", Vector3(-hx, 1.65, -1.0), 90.0, 1.0, false)
			_way_out(root, 0.0, z1)
			_prop(root, "yemek_arabasi", Vector3(4.0, 0, -5.6), 0.0)
		"bahce", "kapi":
			_prop(root, "agac", Vector3(3.6, 0, -7.0), 0.0, 1.0, false)
			_solid(root, Vector3(0.45, 3.4, 0.45), Vector3(3.6, 1.7, -7.0))
			_prop(root, "su_deposu", Vector3(-3.0, 0, z0 - 6.0), 0.0, 0.9, false)                        # uzakta su deposu
			_prop(root, "cesme", Vector3(-1.5, 0, -7.5), 0.0, 1.0, false)
			_solid(root, Vector3(0.8, 0.8, 0.8), Vector3(-1.5, 0.4, -7.5))
			_prop(root, "bank_bahce", Vector3(0.8, 0, -5.6), 0.0, 1.0, false)
			_solid(root, Vector3(2.0, 0.08, 0.5), Vector3(0.8, 0.45, -5.6))
			set_nodes["ankesor_" + loc] = _prop(root, "ankesorlu_telefon", Vector3(-5.6, 0, -5.6), 0.0, 1.0, false)
			_solid(root, Vector3(0.36, 1.68, 0.30), Vector3(-5.6, 0.84, -5.6))
			var gl2 := SpotLight3D.new()                     # gece: telefonun golgesi yere duser (C4 19.5)
			gl2.position = Vector3(-7.2, 3.0, -7.4)
			gl2.spot_range = 11.0
			gl2.spot_angle = 42.0
			gl2.light_energy = 5.0
			gl2.light_color = Color(0.75, 0.82, 1.0)
			gl2.shadow_enabled = true
			gl2.visible = false
			gl2.set_meta("gece", true)
			for q in [Vector3(4.6, 3.6, -7.0), Vector3(6.15, 3.4, -13.0), Vector3(-1.5, 4.5, -3.0)]:     # ay isigi: kapi, yol ve cesme secilir
				var ml := OmniLight3D.new()
				ml.position = q
				ml.omni_range = 11.0
				ml.light_energy = 4.5
				ml.light_color = Color(0.66, 0.76, 1.0)
				ml.visible = false
				ml.set_meta("gece", true)
				root.add_child(ml)
			root.add_child(gl2)
			gl2.look_at_from_position(gl2.position, Vector3(-4.2, 0.0, -3.2)) if root.is_inside_tree() else gl2.set_basis(Basis.looking_at(Vector3(-4.2, 0.0, -3.2) - gl2.position))
			if loc == "kapi":
				for k in 15:
					_box(root, Vector3(0.05, 2.4, 0.05), Vector3(-2.1 + k * 0.3, 1.2, z0 + 0.5), _mat(Color(0.12, 0.12, 0.13)), false)
				_box(root, Vector3(4.6, 0.07, 0.07), Vector3(0, 2.35, z0 + 0.5), _mat(Color(0.12, 0.12, 0.13)), false)
		"daire":
			_prop(root, "metal_office_desk", Vector3(-1.2, 0, z0 + 0.8))
			_prop(root, "painted_wooden_chair_01", Vector3(-1.2, 0, z0 + 1.7), 180.0, 1.0, false)
			_box(root, Vector3(1.5, 1.2, 0.05), Vector3(1.6, 1.6, z0 + 0.04), _mat(Color(0.35, 0.42, 0.55), 0.7), false)     # sehir penceresi
			for k in 9:
				_box(root, Vector3(0.14, 0.2 + 0.13 * ((k * 5) % 4), 0.02), Vector3(1.0 + k * 0.15, 1.1 + 0.065 * ((k * 5) % 4), z0 + 0.08), _mat(Color(0.12, 0.13, 0.17)), false)
			_bed(root, 2.7, 1.2, Color(0.45, 0.5, 0.56))
			_prop(root, "tezgah_daire", Vector3(-2.6, 0, 0.4), 0.0, 1.0, false)                      # mutfak tezgahi
			_solid(root, Vector3(1.6, 0.9, 0.55), Vector3(-2.6, 0.45, 0.4))
			_prop(root, "perde", Vector3(1.6, 1.6, z0), 0.0, 0.9, false)
			_prop(root, "radyator", Vector3(1.6, 0, z0), 0.0, 1.0, false)
			_prop(root, "hali", Vector3(0.4, 0, -1.0), 90.0, 1.0, false)
			_way_out(root, 0.0, z1)
			_prop(root, "vintage_wooden_drawer_01", Vector3(3.0, 0, -2.2), -90.0, 1.0)
		"ofis":
			for i in range(3):
				_prop(root, "steel_frame_shelves_01", Vector3(-hx + 0.4, 0, -1.0 - i * 2.0), 90.0, 0.1)
			_prop(root, "metal_office_desk", Vector3(0.6, 0, -3.4))
			_prop(root, "metal_office_desk", Vector3(2.8, 0, -1.2), 90.0)
			_prop(root, "desk_lamp_arm_01", Vector3(1.1, 0.76, -3.5), 0.0, 1.0, false)
			_cabinets(root, Vector3(-2.3, 0, z0 + 0.31), 4)
			for k in 27:                      # raflarda imar dosyalari; ilk rafta ruhsat dosyasinin yeri bos
				_prop(root, "klasor_duz", Vector3(-3.47 - 0.008 * (k * 7 % 3), 0.83 if k < 18 else 1.30, -3.33 + (k % 9) * 0.078 - (2.0 if k >= 9 and k < 18 else 0.0)), 90.0, 1.0, false)
			_prop(root, "cardboard_box_01", Vector3(3.5, 0, -5.5), 12.0)
			_way_out(root, 0.0, z1)
		"zemin":
			# 60 cm karolar: yemekhane kapisi (z=0) -> bahce kapisi (z=-33.6) tam 56 karo (C1 3.3)
			var kn := model("zemin_karo")
			var km := (kn.find_child("Karo", true, false) as MeshInstance3D).mesh
			kn.free()
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = km
			mm.instance_count = 56 * 5
			for i in 56 * 5:
				mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, ((i * 7 + i / 5) % 4) * PI * 0.5), Vector3(-1.2 + (i % 5) * 0.6, 0, -0.3 - (i / 5) * 0.6)))
			var mmi := MultiMeshInstance3D.new()
			mmi.multimesh = mm
			root.add_child(mmi)
			_box(root, Vector3(0.03, 2.8, 9.6), Vector3(1.49, 1.4, -19.2), _surf(Color(0.62, 0.68, 0.74), "painted_plaster_wall", 0.45, 1.3), false)
			for q in [["YEMEKHANE", 0.0, 180.0], ["BAHÇE KAPISI", -33.6, 0.0]]:
				var zz: float = q[1]
				_prop(root, "kapi_oda" if zz > -1.0 else "kapi_metal", Vector3(0, 0, zz), q[2], 1.0, false)
				var t := _text(root, q[0], Vector3(0, 2.35, zz + (0.05 if zz < -1.0 else -0.05)), 0.005, Color(0.95, 0.93, 0.85), false)
				t.rotation_degrees.y = q[2]
				t.no_depth_test = false
			for q in [["ARŞİV", -12.6], ["DEPO", -26.0]]:
				_prop(root, "kapi_metal", Vector3(hx, 0, q[1]), -90.0, 1.0, false)
				var t2 := _text(root, q[0], Vector3(1.44, 2.35, q[1]), 0.005, Color(0.95, 0.93, 0.85), false)
				t2.rotation_degrees.y = -90.0
				t2.no_depth_test = false
			_prop(root, "levha_fizik_tedavi", Vector3(1.473, 1.8, -20.4), -90.0, 1.0, false)          # kapatilmis eski levha (C1 3.3)
			_prop(root, "steel_frame_shelves_02", Vector3(-1.2, 0, -10.0), 90.0)
			_box(root, Vector3(0.95, 2.6, 0.15), Vector3(-1.02, 1.3, -11.85), wall_m)        # dinleme sirasinda cekilinecek koseler
		"merdiven":
			for i in range(8):
				_box(root, Vector3(2.0, 0.17 * (i + 1), 0.30), Vector3(1.4, 0.085 * (i + 1), -2.4 - i * 0.30), _surf(d["floor"], "concrete_floor_worn_001", 0.6, 1.9))
			_prop(root, "kapi_metal", Vector3(-hx, 0, -4.2), 90.0, 1.0, false)
			_prop(root, "korkuluk", Vector3(0.44, 0, -2.40), 0.0, 1.0, false)
			var tl := _text(root, "3-B FİZİK TEDAVİ — KAPALI", Vector3(-2.44, 2.35, -4.2), 0.0035, Color(0.95, 0.93, 0.85), false)
			tl.rotation_degrees.y = 90.0
			tl.no_depth_test = false


func _stone(root: Node3D, at: Vector3, n: int) -> void:
	var m := _surf(Color(0.5, 0.5, 0.48), "concrete_floor_worn_001", 1.3, 1.5)
	_box(root, Vector3(0.42, 0.5, 0.12), at + Vector3(0, 0.25, 0), m, false)
	var top := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.21
	cm.bottom_radius = 0.21
	cm.height = 0.12
	top.mesh = cm
	top.rotation_degrees.x = 90.0
	top.position = at + Vector3(0, 0.5, 0)
	top.material_override = m
	root.add_child(top)
	var l := _text(root, "K-%d" % n, at + Vector3(0, 0.40, 0.064), 0.0022, Color(0.16, 0.16, 0.15), false)
	l.no_depth_test = false
	l.outline_size = 0
	if n in [16, 17]:        # Defne'nin kursun kalem koprusu (C4 20.1)
		for k in 7:
			var a := PI * k / 6.0
			_box(root, Vector3(0.022, 0.004, 0.002), at + Vector3(cos(a) * 0.06, 0.22 + sin(a) * 0.035, 0.062), _mat(Color(0.25, 0.25, 0.26)), false).rotation.z = a + PI * 0.5
		_box(root, Vector3(0.17, 0.004, 0.002), at + Vector3(0, 0.255, 0.062), _mat(Color(0.25, 0.25, 0.26)), false)


func stone_x(n: int) -> float:
	return -5.2 + (n - 10) * 1.15


func _build_k2(root: Node3D, d: Dictionary, wall_m: Material) -> void:
	# C3 11.3: cam duvarli gozlem kogusu (5 yatak), kayit odasi, depo (SK-9 + kilitli "S-"), calisma masasi.
	var steel := _surf(Color(0.62, 0.66, 0.68), "metal_plate", 0.6, 1.3)
	var z0: float = d["z0"]
	# kogus / depo on duvari z = -5; kogus kapisi x -0.4..0.8, depo kapisi x 3.0..4.1
	_glass(root, Vector3(6.6, 2.2, 0.04), Vector3(-3.7, 1.55, -5.0))
	_glass(root, Vector3(1.4, 2.2, 0.04), Vector3(1.5, 1.55, -5.0))
	_box(root, Vector3(6.6, 0.45, 0.12), Vector3(-3.7, 0.225, -5.0), steel)
	_box(root, Vector3(1.4, 0.45, 0.12), Vector3(1.5, 0.225, -5.0), steel)
	_box(root, Vector3(9.2, 0.38, 0.12), Vector3(-2.4, 2.81, -5.0), steel, false)
	for x in [-7.0, -4.8, -2.6, -0.4, 0.8, 2.2]:
		_box(root, Vector3(0.06, 3.0, 0.1), Vector3(x, 1.5, -5.0), steel, false)
	_box(root, Vector3(0.15, 3.0, 7.0), Vector3(2.3, 1.5, -8.5), wall_m)
	_box(root, Vector3(0.7, 3.0, 0.15), Vector3(2.65, 1.5, -5.0), wall_m)
	_box(root, Vector3(2.9, 3.0, 0.15), Vector3(5.55, 1.5, -5.0), wall_m)
	_box(root, Vector3(1.1, 0.85, 0.15), Vector3(3.55, 2.575, -5.0), wall_m)
	_door(root, "depo", Vector3(4.1, 0, -5.0), 1.08, 180.0, Color(0.55, 0.58, 0.6), -100.0)
	# kayit odasi: hx tarafinda, kapisi z -0.6..0.6
	_box(root, Vector3(0.15, 3.0, 2.4), Vector3(4.3, 1.5, -1.8), wall_m)
	_box(root, Vector3(0.15, 3.0, 2.4), Vector3(4.3, 1.5, 1.8), wall_m)
	_box(root, Vector3(0.15, 0.85, 1.2), Vector3(4.3, 2.575, 0.0), wall_m)
	_box(root, Vector3(2.7, 3.0, 0.15), Vector3(5.65, 1.5, -3.0), wall_m)
	for z in [-2.0, 1.6]:
		_prop(root, "steel_frame_shelves_01", Vector3(6.5, 0, z), -90.0, 0.1)
	for k in 22:                 # mavi etiketli klasorler
		_prop(root, "klasor_mavi_etiketli", Vector3(6.35 + 0.008 * (k * 7 % 3), 0.83 if k < 11 else 1.30, -2.52 + (k % 11) * 0.078), -90.0, 1.0, false)
	for i in range(5):
		var x: float = BED_X[i]
		_prop(root, "yatak_k2", Vector3(x, 0, z0 + 1.35), 0.0, 1.0, false)
		_solid(root, Vector3(0.92, 0.25, 1.98), Vector3(x, 0.435, z0 + 1.35))
		_prop(root, "monitor_k2", Vector3(x + 0.66, 0, z0 + 0.4), 0.0, 1.0, false)
		if i in [0, 2, 3]:
			_monitor_line(root, Vector3(x + 0.66, 1.434, z0 + 0.405))
	# 18.3: masanin yanindaki dorduncu monitor; cizgisi hic duzelmez. Sandalyeye Alp oturur.
	desk_mon = _prop(root, "monitor_k2", Vector3(-3.93, 0, -0.66), -37.0, 1.0, false)
	_monitor_line(desk_mon, Vector3(0, 1.434, 0.005))
	monitors[3]["calm"] = 0.0
	_prop(root, "painted_wooden_chair_01", Vector3(-4.67, 0, 0.6), -90.0, 1.0, false)
	var who := [["hasta_e", 0], ["hasta_k", 2], ["hasta_e", 3]]
	for w in who:
		var x: float = BED_X[w[1]]
		var man := CharScript.new()
		root.add_child(man)
		if CharScript.has_model(CharScript.id_of(w[0])):
			man.setup(CharScript.id_of(w[0]))
		man.position = Vector3(x, 0.66, z0 + 2.12)
		man.rotation = Vector3(deg_to_rad(90.0), PI, 0)
		patients.append(man)
		var bl := MeshInstance3D.new()       # battaniye
		var cm := CapsuleMesh.new()
		cm.radius = 0.42
		cm.height = 1.55
		bl.mesh = cm
		bl.rotation_degrees.x = 90.0
		bl.scale = Vector3(1.0, 1.0, 0.44)
		bl.position = Vector3(x, 0.60, z0 + 1.72)
		bl.material_override = _surf(Color(0.60, 0.70, 0.76), "painted_plaster_wall", 2.2, 1.2)
		root.add_child(bl)
		patients.append(bl)
		patient_home.append(man.transform)
		patient_home.append(bl.transform)
		stretchers.append(_stretcher(root))
	# depo: sogutucu SK-9 ve kilitli S- dolabi
	_prop(root, "sogutucu_sk9", Vector3(5.5, 0, z0 + 0.42), 0.0, 1.0, false)
	_solid(root, Vector3(0.92, 1.85, 0.78), Vector3(5.5, 0.925, z0 + 0.42))
	_prop(root, "dolap_s", Vector3(4.3, 0, z0 + 0.30), 0.0, 1.0, false)
	_solid(root, Vector3(0.48, 1.85, 0.54), Vector3(4.3, 0.925, z0 + 0.30))
	_box(root, Vector3(1.0, 0.04, 0.5), Vector3(5.5, 0.75, -2.62), steel)         # kayit odasindaki masa
	for kx in [5.04, 5.96]:
		_box(root, Vector3(0.04, 0.73, 0.46), Vector3(kx, 0.365, -2.62), steel, false)
	_prop(root, "cardboard_box_01", Vector3(3.0, 0, -9.6), 20.0, 1.0)
	# calisma masasi
	_prop(root, "metal_office_desk", Vector3(-5.6, 0, 0.6), 90.0)
	_prop(root, "desk_lamp_arm_01", Vector3(-5.8, 0.76, 1.1), 90.0, 1.0, false)
	var dl := OmniLight3D.new()                  # masa lambasi yanar
	dl.position = Vector3(-5.5, 1.25, 1.0)
	dl.omni_range = 2.4
	dl.light_energy = 0.9
	dl.light_color = Color(1.0, 0.86, 0.66)
	root.add_child(dl)
	_prop(root, "baris_gunluk", Vector3(-5.45, 0.79, 0.6), 80.0, 1.0, false)          # Baris'in gunlugu
	# giris: celik kapi
	_box(root, Vector3(1.2, 2.2, 0.06), Vector3(0, 1.1, 2.97), steel, false)
	var kt := _text(root, "K2 — YETKİLİ PERSONEL", Vector3(0, 2.4, 2.9), 0.0035, Color(0.9, 0.95, 1.0), false)
	kt.rotation_degrees.y = 180.0
	kt.no_depth_test = false
	for q in [Vector3(-3.0, 2.6, -8.5), Vector3(4.8, 2.6, -8.5), Vector3(5.7, 2.6, 0.0)]:
		var l := OmniLight3D.new()
		l.position = q
		l.omni_range = 6.0
		l.light_energy = 0.8
		l.light_color = d["light"]
		root.add_child(l)


const BED_X := [-6.1, -4.35, -2.6, -0.85, 0.9]
const BED_OF := [0, 2, 3]                   # hasta sirasi (R., B., M.) -> yatak
const ECG_N := 130


func _monitor_line(root: Node3D, at: Vector3) -> void:
	var mi := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var bm := BoxMesh.new()
	bm.size = Vector3.ONE
	mm.mesh = bm
	mm.instance_count = ECG_N
	mi.multimesh = mm
	mi.material_override = _mat(Color(0.2, 1.0, 0.5), 2.0)
	mi.scale = Vector3(0.68, 0.80, 1.0)
	mi.position = at
	mi.custom_aabb = AABB(Vector3(-0.25, -0.2, -0.05), Vector3(0.5, 0.4, 0.1))
	root.add_child(mi)
	monitors.append({"node": mi, "mm": mm, "seed": monitors.size() * 1.7, "calm": 1.0})


## n. vurusun ani (sn). Duzensizken vuruslar arasi degisir; calm 1 iken tam esit aralikli.
func beat_time(i: int, n: int) -> float:
	var k: float = 1.0 - float(monitors[i]["calm"])
	return n * 1.05 + k * (0.30 * sin(n * 2.4 + monitors[i]["seed"]) + 0.12 * sin(n * 5.1))


## Ritim duzensizligi: on vurus araliginin en buyugu ile en kucugunun farki (sn).
func rhythm_spread(i: int) -> float:
	var lo := 9.0
	var hi := 0.0
	for n in 10:
		var d := beat_time(i, n + 1) - beat_time(i, n)
		lo = minf(lo, d)
		hi = maxf(hi, d)
	return hi - lo


func _ecg(i: int, t: float) -> float:
	var calm: float = monitors[i]["calm"]
	var y := 0.0
	var n0 := int(t / 1.05)
	for n in range(n0 - 1, n0 + 2):
		var p := t - beat_time(i, n)
		if absf(p) < 0.5:
			y += 0.012 * exp(-pow((p + 0.16) / 0.035, 2.0)) + 0.095 * exp(-pow(p / 0.022, 2.0)) - 0.035 * exp(-pow((p - 0.055) / 0.022, 2.0)) + 0.022 * exp(-pow((p - 0.24) / 0.05, 2.0))
	return y * lerpf(0.5, 1.0, calm)


func _draw_monitors() -> void:
	var now := Time.get_ticks_msec() / 1000.0
	for i in monitors.size():
		var mm: MultiMesh = monitors[i]["mm"]
		var dx := 0.42 / ECG_N
		var a := _ecg(i, now + 10.0)
		for k in ECG_N:                                # en yeni deger sagda
			var b := _ecg(i, now + 10.0 - (k + 1) * 0.019)
			mm.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3(dx * 1.3, absf(a - b) + 0.005, 0.004)), Vector3(0.21 - (k + 0.5) * dx, (a + b) * 0.5, 0.0)))
			a = b


## Tekerlekli sedye: basi -Z'de, tutamagi +Z'de; yatak yuzu K2 yataklariyla ayni yukseklikte.
func _stretcher(root: Node3D) -> Node3D:
	var s := Node3D.new()
	root.add_child(s)
	s.add_child(model("sedye"))
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.62, 1.0, 2.2)
	cs.shape = bs
	cs.position = Vector3(0, 0.5, 0.1)
	sb.add_child(cs)
	s.add_child(sb)
	s.set_meta("solid", sb)
	show_stretcher(s, false)
	return s


func show_stretcher(s: Node3D, v: bool) -> void:
	s.visible = v
	(s.get_meta("solid") as StaticBody3D).collision_layer = 1 if v else 0


## Bolum basi: hastalar yatakta (ya da yok), sedyeler varsa yataklarin yaninda, ritim bolumun verisindeki gibi.
func reset_k2(st: Dictionary) -> void:
	for n in moved:
		(n as Node3D).transform = moved[n]
	moved = {}
	var root: Node3D = rooms["k2"]
	for k in patients.size():
		var p: Node3D = patients[k]
		if p.get_parent() != root:
			p.get_parent().remove_child(p)
			root.add_child(p)
		p.transform = patient_home[k]
		p.visible = not bool(st.get("k2_empty", false))
		if p is CharScript:
			p.wake = float(st.get("k2_awake", 0.0))
	for i in stretchers.size():
		var s: Node3D = stretchers[i]
		s.position = Vector3(BED_X[BED_OF[i]] + 0.88, 0, -10.45)
		s.rotation = Vector3.ZERO
		show_stretcher(s, bool(st.get("k2_stretchers", false)))
		monitors[i]["calm"] = float(st.get("k2_calm", 1.0))
		(monitors[i]["node"] as Node3D).visible = not bool(st.get("k2_empty", false))
	var sid := String(st.get("id", ""))
	desk_mon.visible = sid == "18"
	office["kayit"].visible = sid in ["14", "17", "19"]         # C4 14.1, 17.4, 19.2
	office["fincan"].visible = sid == "19"
	office["kutu_anahtar"].visible = sid == "16"                # 16.6'da Rifat alana kadar kutuda
	set_safe(false, false, 0.0)


## Kasa kapisi ve ucgen delikli cekmece; cekmece acilinca defter ve fotograf masaya cikarilmis durur.
func set_safe(open: bool, drawer: bool, secs: float = 0.9) -> void:
	office["defter"].visible = drawer
	office["anahtar"].visible = drawer
	office["foto"].visible = drawer
	var kd: Node3D = safe.find_child("Kapi", true, false)
	var ck: Node3D = safe.find_child("Cekmece", true, false)
	var to := [1.75 if open else 0.0, 0.17 if drawer else 0.0]
	if to == safe_to and secs > 0.0:          # ayni hedefe zaten gidiyor ya da varmis
		return
	safe_to = to
	if safe_tw != null:
		safe_tw.kill()                         # eski hareket yenisiyle yarismasin
		safe_tw = null
	if secs <= 0.0 or not is_inside_tree():
		kd.rotation.y = to[0]
		ck.position.z = to[1]
		return
	safe_tw = create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	safe_tw.tween_property(kd, "rotation:y", to[0], secs)
	safe_tw.tween_property(ck, "position:z", to[1], secs)


## Kapak ve cekmece gercekten acik mi.
func safe_open() -> bool:
	return safe.find_child("Kapi", true, false).rotation.y > 1.7 and safe.find_child("Cekmece", true, false).position.z > 0.16


## Hasta i sedyenin ustunde mi: dugumu sedyeye bagli, govdesi sedyenin ortasinda.
func on_stretcher(i: int) -> bool:
	var p: Node3D = patients[i * 2]
	return p.get_parent() == stretchers[i] and absf(p.position.x) < 0.02 and absf(p.position.z - 0.77) < 0.03 and p.is_visible_in_tree()


## 7 cm cam ampul, mavi etiketli (OBJ_AMPUL_SAFAK).
func ampoule() -> Node3D:
	return model("ampul_safak")


## C4 16.6: ana koridor A (x -1.5..1.5), paralel yan koridor B (x 5..8), baglantilar z -4..-6.5, -14..-16.5, -22..-24.5.
## Iki kanatli iki kapi acik durur, set_door(.., true) onlari KAPATIR: a (A, z -9), b (B, z -18.5). Oda 216, a kapisini dolanan kestirme (iki kapili). K2 kapisi A'nin sonunda.
func _build_kosu(root: Node3D, wall_m: Material) -> void:
	var w := func(x0: float, x1: float, za: float, zb: float) -> void:
		_box(root, Vector3(absf(x1 - x0), 3.0, absf(zb - za)), Vector3((x0 + x1) * 0.5, 1.5, (za + zb) * 0.5), wall_m)
	w.call(1.5, 5.0, 3.0, -4.0)              # A ile B arasindaki dolu bloklar
	w.call(1.5, 5.0, -6.5, -14.0)
	w.call(1.5, 5.0, -16.5, -22.0)
	w.call(1.5, 5.0, -24.5, -30.0)
	w.call(5.0, 8.2, 3.0, -4.0)
	w.call(5.0, 8.2, -24.5, -30.0)
	w.call(-8.2, -1.5, 3.0, -6.6)            # bati: 216'nin guneyi ve kuzeyi
	w.call(-8.2, -1.5, -12.6, -30.0)
	w.call(-8.2, -5.6, -6.6, -12.6)
	w.call(-1.7, -1.5, -6.6, -7.0)           # 216 on duvari: kapilar z -7..-8 ve -11.2..-12.2
	w.call(-1.7, -1.5, -8.0, -11.2)
	w.call(-1.7, -1.5, -12.2, -12.6)
	for z in [-7.5, -11.7]:
		_box(root, Vector3(0.2, 0.85, 1.0), Vector3(-1.6, 2.575, z), wall_m)
	_door(root, "216a", Vector3(-1.6, 0, -7.0), 1.0, 90.0, Color(0.42, 0.36, 0.28), 95.0)
	_door(root, "216b", Vector3(-1.6, 0, -12.2), 1.0, -90.0, Color(0.42, 0.36, 0.28), -95.0)
	_bed(root, -4.9, -11.3)
	_box(root, Vector3(1.0, 0.7, 0.5), Vector3(-4.9, 0.35, -7.0), _surf(Color(0.35, 0.24, 0.16), "old_wooden_floor_01", 1.2, 1.6))
	for q in [["a1", Vector3(-1.46, 0, -9.0), 90.0, 1.48, -90.0], ["a2", Vector3(1.46, 0, -9.0), 90.0, 1.48, 90.0], ["b1", Vector3(5.04, 0, -18.5), 90.0, 1.58, -90.0], ["b2", Vector3(8.16, 0, -18.5), 90.0, 1.58, 90.0]]:
		_door(root, q[0], q[1], q[3], q[2], Color(0.5, 0.2, 0.17), q[4])
	for q in [["216", Vector3(-1.48, 2.3, -7.5), 90.0], ["K2 — YETKİLİ PERSONEL", Vector3(0, 2.4, -29.9), 0.0]]:
		var l := _text(root, q[0], q[1], 0.0045, Color(0.95, 0.95, 0.9), false)
		l.rotation_degrees.y = q[2]
		l.no_depth_test = false
	_box(root, Vector3(1.3, 2.2, 0.08), Vector3(0, 1.1, -29.95), _surf(Color(0.62, 0.66, 0.68), "metal_plate", 0.6, 1.3), false)
	for q in [Vector3(6.6, 2.6, -7), Vector3(6.6, 2.6, -15), Vector3(6.6, 2.6, -22), Vector3(-3.6, 2.6, -9.6)]:
		var l2 := OmniLight3D.new()
		l2.position = q
		l2.omni_range = 8.0
		l2.light_energy = 0.8
		root.add_child(l2)
	_prop(root, "wheelchair_01", Vector3(7.6, 0, -11.0), 40.0)
	_prop(root, "industrial_storage_cart", Vector3(1.0, 0, -19.0), 90.0)


func _process(_dt: float) -> void:
	# yalnizca oyuncuya (ya da dis kameraya) yakin oda cizilir
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	for loc in rooms:
		var r: Node3D = rooms[loc]
		r.visible = absf(cam.global_position.x - r.global_position.x) < 20.0
	if (rooms["k2"] as Node3D).visible:
		_draw_monitors()


# ---------------------------------------------------------------- etkilesim noktalari
func load_stage(spots: Array) -> void:
	for sn in spot_nodes:
		sn["body"].queue_free()
	spot_nodes = []
	for pn in phone_nodes:
		pn.queue_free()
	phone_nodes = []
	spots_data = spots
	reset_doors()
	glow_door.visible = false
	for loc in LOCS:
		set_night(loc, false)
	for i in range(spots.size()):
		var sp: Dictionary = spots[i]
		var loc: String = sp["loc"]
		var p: Array = sp["p"]
		var col := Color(0.95, 0.8, 0.35)
		if sp.has("col"):
			var c: Array = sp["col"]
			col = Color(float(c[0]), float(c[1]), float(c[2]))
		var body := StaticBody3D.new()
		body.collision_layer = 2
		body.collision_mask = 0
		body.position = origin_of(loc) + Vector3(float(p[0]), float(p[1]), float(p[2]))
		body.rotation_degrees.y = float(sp.get("ry", 0.0))
		body.set_meta("id", "d%d" % i)
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(0.7, 0.7, 0.4)
		cs.shape = bs
		body.add_child(cs)
		var mesh := MeshInstance3D.new()
		mesh.mesh = _dot_mesh(0.085)                    # gorev isareti: ince halka ve nokta; adi ancak yaklasinca okunur
		mesh.material_override = _dot_mat(col)
		body.add_child(mesh)
		if sp.has("obj"):            # kutu yerine gercek nesne; renkli isaret kucuk kalir
			var ob: Array = sp["obj"]
			var on: Node3D = model(String(ob[0]))
			if on != null:
				on.position = Vector3(0, float(ob[1]), 0)
				on.rotation_degrees.y = float(ob[2])
				on.scale = Vector3.ONE * float(ob[3])
				body.add_child(on)
		if sp.has("obj") or sp.get("small", false) or sp.get("head", false):
			mesh.position.y = 0.34 if not sp.has("size") or sp.get("head", false) else float(sp["size"][1]) * 0.5 + 0.03
		if sp.has("size"):
			var sz: Array = sp["size"]
			bs.size = Vector3(float(sz[0]), float(sz[1]), float(sz[2]))
		var lab := _text(body, String(sp["t"]), Vector3(0, 0.55, 0), 0.0021, Color(1, 0.97, 0.85, 0.9))
		if sp.get("head", false):    # bir kisinin ustunde: isaret bas hizasinin ustunde
			mesh.position.y = 0.80
			lab.position.y = 0.92
		lab.visible = not sp.get("nolab", false)
		mesh.visible = lab.visible
		lab.no_depth_test = false
		lab.outline_size = 6
		lab.visibility_range_end = 3.2
		lab.visibility_range_end_margin = 0.5
		lab.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		var solids: Array = _add_people(body, sp["who"], bs, mesh, lab) if sp.has("who") else []
		add_child(body)
		spot_nodes.append({"body": body, "mesh": mesh, "label": lab, "col": col, "solids": solids})


## "who": [[rol, x, z, yon (derece), "idle"|"talk"], ...] oda koordinatinda. Kutu yerine kisiler durur;
## renkli isaret kucuk kalir (gorev durumu rengi) ve etiketle birlikte baslarin ustune cikar.
func _add_people(body: StaticBody3D, who: Array, bs: BoxShape3D, mesh: MeshInstance3D, lab: Label3D) -> Array:
	var solids: Array = []
	var origin := Vector3(roundf((body.position.x - ORIGIN.x) / 40.0) * 40.0, 0.0, 0.0) + ORIGIN
	var half := 0.35
	for w in who:
		var at: Vector3 = origin + Vector3(float(w[1]), 0.0, float(w[2])) - body.position
		var man := CharScript.new()
		body.add_child(man)
		man.setup(CharScript.id_of(w[0]))
		man.talking = String(w[4]) == "talk"
		man.position = at.rotated(Vector3.UP, -body.rotation.y)
		man.rotation.y = deg_to_rad(float(w[3])) - body.rotation.y
		half = maxf(half, absf(man.position.x) + 0.3)
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.22
		cap.height = 1.7
		cs.shape = cap
		cs.position = Vector3(0, 0.85, 0)
		sb.add_child(cs)
		man.add_child(sb)
		solids.append(sb)
	if String(who[0][-1]) != "yan":           # "yan": kisi nesnenin yaninda durur, etkilesim nesnede kalir
		bs.size = Vector3(half * 2.0, 1.7, 0.9)
		mesh.position.y = 0.80
		lab.position.y = 0.98
	return solids


func set_visible_spot(i: int, v: bool) -> void:
	var sn: Dictionary = spot_nodes[i]
	var b: StaticBody3D = sn["body"]
	b.visible = v
	b.collision_layer = 2 if v else 0
	for sb in sn["solids"]:
		(sb as StaticBody3D).collision_layer = 1 if v else 0


func set_done(i: int, done: bool) -> void:
	var sn: Dictionary = spot_nodes[i]
	var m: StandardMaterial3D = (sn["mesh"] as MeshInstance3D).material_override
	var c: Color = Color(0.4, 0.9, 0.5) if done else sn["col"]
	m.albedo_color = Color(c, 0.45 if done else 0.95)


## Yardimci isaret: kameraya donuk, yari saydam ince halka + nokta (kup yerine). Yapilan isin isareti solar.
func _dot_mesh(size: float) -> QuadMesh:
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	return q


func _dot_mat(c: Color) -> StandardMaterial3D:
	if dot_tex == null:
		var im := Image.create(64, 64, true, Image.FORMAT_RGBA8)
		for y in 64:
			for x in 64:
				var r := Vector2(x - 31.5, y - 31.5).length()
				im.set_pixel(x, y, Color(1, 1, 1, maxf(clampf(3.6 - absf(r - 26.0), 0.0, 1.0), clampf(9.5 - r, 0.0, 1.0))))
		im.generate_mipmaps()
		dot_tex = ImageTexture.create_from_image(im)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.albedo_texture = dot_tex
	m.albedo_color = Color(c, 0.95)
	return m


func show_phone(locs: Array, v: bool, role: int = 0, spec: Dictionary = {}) -> void:
	for pn in phone_nodes:
		pn.queue_free()
	phone_nodes = []
	if not v:
		return
	var seen: Array = []
	for r in locs.size():
		var loc: String = locs[r]
		if loc in seen or (r in spec.get("mobile", [])):        # cep telefonuyla konusan rolun yaninda duvar telefonu yok
			continue
		seen.append(loc)
		var d: Dictionary = LOCS[loc]
		var body := StaticBody3D.new()
		body.collision_layer = 2
		body.collision_mask = 0
		body.position = origin_of(loc) + d.get("ph", Vector3(0.0, 1.25, float(d["z0"]) + 0.1))
		body.rotation_degrees.y = float(d.get("phr", 0.0))
		body.set_meta("id", "phone")
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(0.7, 1.0, 0.6)
		cs.shape = bs
		cs.position.z = 0.2
		body.add_child(cs)
		if d.get("phm", "") != "box":
			var ph: Node3D = model("duvar_telefonu")
			body.add_child(ph)
			var gone: bool = role == 1 and loc != "mezarlik"      # Yil 1: telefon sokulmus, yalnizca kesik kablo ve priz (C2 8.6)
			for c in ph.find_children("*", "MeshInstance3D", true, false):
				if gone:
					c.visible = c.name.contains("Kesik")
				elif c.name.contains("Kesik"):
					c.visible = false
		body.set_meta("loc", loc)
		add_child(body)
		phone_nodes.append(body)


## Sahne icindeki E noktasi (scene.gd "act"): isinla vurulur, kucuk isikli kup; istenirse ustunde bir nesne.
func act_body(id: String, at: Vector3, ob: Array = []) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = 2
	body.collision_mask = 0
	body.set_meta("id", "sact:" + id)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.45, 0.6, 0.45)
	cs.shape = bs
	body.add_child(cs)
	var dot := MeshInstance3D.new()
	dot.mesh = _dot_mesh(0.085)
	dot.material_override = _dot_mat(Color(0.95, 0.8, 0.35))
	dot.position.y = 0.12
	body.add_child(dot)
	if not ob.is_empty():
		var on := model(String(ob[0]))
		on.position.y = float(ob[1])
		on.scale = Vector3.ONE * float(ob[2])
		body.add_child(on)
	add_child(body)
	body.global_position = at
	return body


# ---------------------------------------------------------------- kisiler (sahne motoru)
## "actors": [{"id": "nuray", "role": -1|0|1, "ph": .., "if": [..], "posts": [[yer, x, z, yon, "idle|talk|sit", [kosullar]], ...]}]
## Kosulu tutan ilk "post" kisinin yeridir; hicbiri tutmuyorsa kisi gorunmez.
func load_actors(list: Array) -> void:
	for id in actors:
		(actors[id]["node"] as Node3D).queue_free()
	actors = {}
	for a in list:
		var man := CharScript.new()
		add_child(man)
		man.setup(CharScript.id_of(String(a.get("c", a["id"]))))
		if a.has("kit"):                       # saglik ekibi: kiyafet renkleri + maske
			man.disguise(Color(a["kit"][0]), Color(a["kit"][1]))
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = 0.22
		cap.height = 1.7
		cs.shape = cap
		cs.position = Vector3(0, 0.85, 0)
		sb.add_child(cs)
		man.add_child(sb)
		actors[String(a["id"])] = {"node": man, "d": a, "loc": "", "solid": sb, "post": []}
		show_actor(String(a["id"]), false)


func post_actor(id: String, p: Array) -> void:
	var e: Dictionary = actors[id]
	if e["post"] == p and e["loc"] == String(p[0]):
		return
	e["post"] = p
	place_actor(id, String(p[0]), float(p[1]), float(p[2]), float(p[3]))
	set_clip(id, String(p[4]))
	(e["node"] as Node3D).snap_pose()


## Gece: odanin isiklari kisilir (veri: "night" vurusu); load_stage hepsini geri acar.
func set_night(loc: String, v: bool, k: float = 0.30) -> void:
	for n in rooms[loc].find_children("*", "", true, false):
		if n.has_meta("gok"):                     # pencere ve gok kutusu da kararir
			if not n.has_meta("m0"):
				n.set_meta("m0", n.material_override)
			n.material_override = _mat(Color(0.020, 0.028, 0.055), 0.12) if v else n.get_meta("m0")
		elif n.has_meta("gece"):
			n.visible = v
		elif n.has_meta("manzara"):
			(n.material_override as StandardMaterial3D).albedo_color = VIEW_NIGHT if v else Color.WHITE
		elif n.has_meta("lamba"):
			(n.material_override as StandardMaterial3D).emission_energy_multiplier = 1.1 * (k * 0.5 if v else 1.0)
	for l in rooms[loc].find_children("*", "OmniLight3D", true, false):
		if not l.has_meta("e0"):
			l.set_meta("e0", l.light_energy)
			l.set_meta("c0", l.light_color)
		l.light_energy = float(l.get_meta("e0")) * (k if v else 1.0)
		l.light_color = Color(0.62, 0.72, 1.0) if v else l.get_meta("c0")


func place_actor(id: String, loc: String, x: float, z: float, yaw: float) -> void:
	var e: Dictionary = actors[id]
	var m: Node3D = e["node"]
	e["loc"] = loc
	m.position = origin_of(loc) + Vector3(x, 0, z)
	m.rotation = Vector3(0, deg_to_rad(yaw), 0)
	m.walking = false


func set_clip(id: String, clip: String) -> void:
	var m: Node3D = actors[id]["node"]
	m.seated = clip == "sit"
	m.talking = clip == "talk"
	m.position.y = CharScript.SEAT_Y if m.seated else 0.0


func show_actor(id: String, v: bool) -> void:
	var e: Dictionary = actors[id]
	(e["node"] as Node3D).visible = v
	(e["solid"] as StaticBody3D).collision_layer = 1 if v and not (e["node"] as Node3D).walking else 0
