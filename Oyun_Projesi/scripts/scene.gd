extends Node
## Sahne motoru: data/stages_*.json icindeki "scenes" tablolarini oynatir. Sahne, onu baslatan rolun
## bilgisayarinda calisir (Sila ve Alp ayri yer/zamandadir); ese yalnizca sonuc isaretleri gider.
##
## Vuruslar (hepsi dizi; koordinatlar sahnenin "loc" odasina gore, metre):
##   say kim metin | wait sn [atla] | near x z r yazi [ara noktalar] | act x y z yazi [ara noktalar] [nesne]
##   walk kisi [[x,z]..] hiz | walkw (varana kadar bekler) | place kisi loc x z yon | face kisi yon|"player"|kisi
##   clip kisi idle|talk|sit | pose kisi klip | vis kisi 0/1 | door ad 0/1 | glow 0/1 | snd ad | ring 0/1 | amb ad|""
##   toast metin | doc baslik metin | choice soru [secenek] [yanit] | flag ad | give esya | mark gorev
##   fade a sn | goto loc x z yon | hold 0/1 | look x y z sn | cam [x,y,z] [bakis] sn | camoff | hide [x0,z0,x1,z1] kisi yazi | unhide
##   chase | fall | night 0/1 | slow k | clock "17.30"|"" | text metin sn | prop ad model x y z yon olcek | unprop ad | fx ad
##   cam [..] [..] sn 1 [bakis2]: son 1 = gecilemez; bakis2 verilirse kamera oraya doner
##   give_amp kisi hasta: eline ampul alir, hastanin dudagina goturur, indirir | rhythm hasta sn | wake hasta sn | awake | sit kisi x y z yon | event ad
##   transfer hasta ekip sn: ekip uyesi hastayi yataktan sedyeye ceker | tow hasta ekip [[x,z]..] hiz | towed hasta z: sedye o cizgiyi gecene kadar bekler | out hasta
##   reach kisi r|l nokta sn [egilme] | unreach kisi sn | tut kisi model|"" [konum] [donus] olcek | pov model|"" [konum] [donus] olcek | olay ad nokta nokta enfazla
##   otur_ben x z yon goz | kalk_ben x z | bilek kisi r|l isaret sn | drink kisi [kamera] [bakis] | silence monitor sn1 sn2 [kamera] [bakis] | ofis esya 0/1 | detach kisi | egil kisi derece sn | dark oda
##   reach2 kisi r|l nokta sn: eli birakmadan yeni noktaya
##   nokta: [x,y,z] | "el:kisi" | "omuz:kisi:r" | "dudak:kisi" | "cep:kisi" | "kol:kisi" | "prop:ad"
##   yanbak [cerceve] [kasa] yazi: kasaya dik bakmadan sayar
##   melodi ad: kilit seslerini calar | salin sn: goruntu salinir
##   kay esya [dx,dy,dz] sn [[rx,ry,rz]] [olay]: esyayi kendi ekseninde kaydirir / dondurur; esya "ad", "ad/parca" ya da "prop:ad" (dyn.gd SET)
##   dus ad model nokta [x,y,z] [rx,ry,rz] sn: nesne o noktadan yere duser | gormedi kisi ad: kisi oyuncuya bakmiyor
##   reach kisi rl [sag nokta, sol nokta] sn: iki el | nokta "on:kisi:x:y:z" govdeye gore
##   ek noktalar: "esya:ad/parca" | "goz" (oyuncunun gozu) | "pov" (elindeki) | "kolum" | "kisi:ad"
##   kavra kisi yarim y z egilme: iki el, itilen aracin cubugunda (govdeye gore) | kavradi kisi ad: bastan beri elleri cubuktaydi
##   attach kisi model|"@kisi" y z olcek | link soru [kart] dogru yanit yanlis

const CharScript := preload("res://scripts/character.gd")
const IDS := {"Nuray": "nuray", "Barış": "baris", "Zeki": "zeki", "Aysel": "aysel", "Rıfat": "rifat", "Ece": "ece", "Haluk": "haluk", "Nehir": "nehir",
	"Orhan": "orhan", "Defne": "defne", "Hatice": "hatice", "Cemal": "cemal", "Meltem": "meltem", "Gül": "gul", "Tuna": "tuna", "Sıla": "sila", "Alp": "alp"}

var m: Node            # main.gd
var dyn: Node3D
var running: String = ""
var loc: String = ""
var night: bool = false
var obj: String = ""               # hedef satiri (HUD)
var hold: bool = false             # oyuncu yerinde kalir, bakabilir
var said: Array = []               # [kim, metin]: bu bolumde soylenenler (testler kaynakla karsilastirir)
var acts: Dictionary = {}          # ad -> {body, text, done}
var movers: Dictionary = {}        # kisi -> {pts, speed}
var skip: bool = false
var skippable: bool = false
var hide_zone: Array = []
var hide_who: String = ""
var caught: bool = false
var fails: int = 0                 # yakalanma / yetisememe sayisi
var choice_n: int = -1
var ring_node: MeshInstance3D
var props: Dictionary = {}
var carried: Array = []
var tested: Dictionary = {}        # bot: sahne -> kac kez oynandi
# test botu: sahneyi gercek hareket ve isinla oynar, konum atamaz
var bot: bool = false
var bot_keys: bool = false         # true: Input.parse_input_event ile gercek W / E tuslari
var bot_fail: int = 0              # >0: bot ilk denemede bilerek gec kalir / gorunur
var nav: Array = []                # dunya noktalari
var aim: Vector3 = Vector3.INF
var pressed: bool = false
var e_wait: float = 0.0
var retried: int = 0
var dead: bool = false             # bot takildi: bolum testi hemen biter
var stuck: float = 0.0
var last_p: Vector3 = Vector3.ZERO
var bot_metres: float = 0.0
var hits: int = 0                  # botun nisan aldigi noktaya gercekten basilan E sayisi
var aim_id: String = ""
var shots: bool = false            # --shots: konusmalardan goruntu (insan bakar)
var shot_n: int = 0
var bot_skip: bool = false         # --play-skip: gec tusuna surekli basar
var events: Array = []             # K2 sahnelerinde gercekten olanlar: her biri sahnedeki durum olculerek yazilir
var tweens: Array = []
var tows: Dictionary = {}          # hasta sirasi -> ekip uyesi
const PAT := ["R", "B", "M"]
var seat: bool = false             # oyuncu sandalyede: yerinden kalkmaz, E calisir
var pov_n: Node3D                  # oyuncunun elinde, goz onunde
var kept: Array = []               # sahne bitince de kalan nesneler (K-17'deki kartpostal)


func reset() -> void:
	running = ""
	_clear()
	said = []
	events = []
	fails = 0
	night = false
	for n in kept:
		n.queue_free()
	kept = []


func _clear() -> void:
	obj = ""
	hold = false
	hide_zone = []
	caught = false
	for tw: Tween in tweens:
		tw.kill()
	tweens = []
	tows = {}
	for k in acts:
		acts[k]["body"].queue_free()
	acts = {}
	for id in movers:
		if dyn.actors.has(id):
			_stop(id)
	movers = {}
	for k in props:
		props[k].queue_free()
	props = {}
	for n in carried:
		if is_instance_valid(n):
			n.queue_free()
	carried = []
	_pov("")
	_stand()
	for k in dyn.actors:
		var an: Node3D = dyn.actors[k]["node"]
		an.reach_w = 0.0
		an.held = null
		an.held_off = null
	nav = []
	aim = Vector3.INF
	_bot_release()
	if ring_node != null:
		ring_node.visible = false
	if m.fsub != null:
		m.fsub.text = ""
	m._ring(false)


func w(x: float, z: float, y: float = 0.0) -> Vector3:
	return dyn.origin_of(loc) + Vector3(x, y, z)


func start(id: String) -> void:
	if running != "":
		return
	running = id
	var my: int = m.run_id
	var sc: Dictionary = m.STAGES[m.stage]["scenes"][id]
	loc = String(sc["loc"])
	var beats: Array = sc["beats"]
	var i := 0
	var cp := 0
	m.sub_until = 0.0                # arama altyazisi sahneye tasmaz
	m.sub_label.text = ""
	m._dyn_refresh()                 # sahne surerken bolumun diger noktalari gizli
	m._update_hud()
	while i < beats.size():
		if String(beats[i][0]) == "hide":
			cp = i
		await _beat(beats[i])
		if m.run_id != my:
			return
		if caught:
			fails += 1
			bot_fail -= 1
			_clear()
			await m._fade(Color.BLACK, 1.0, 0.5)
			if m.run_id != my:
				return
			var back: Array = sc.get("retry", [])
			for b in back:
				await _beat(b)
			m._toast("Barış seni görebilirdi. Bir daha dene: ayak seslerini duyunca saklan.", 5.0)
			m._fade(Color.BLACK, 0.0, 0.6)
			i = cp
			continue
		i += 1
	_clear()
	running = ""
	tested[id] = int(tested.get(id, 0)) + 1
	if m.in_cine:
		m._cine_end()
	m._scene_done(id, sc)


func _tick() -> Signal:
	return get_tree().process_frame


func _actor_of(who: String) -> String:
	var id: String = IDS.get(who.split(" (")[0], "")
	for k in dyn.actors:               # ayni kisi baska odada baska kayitla durabilir (ornek: "haluk0")
		var e: Dictionary = dyn.actors[k]
		if String(e["d"].get("c", k)) == id and e["node"].visible and absf(e["node"].position.x - m.player.position.x) < 18.0:
			return k
	return ""


func _beat(b: Array) -> void:
	var my: int = m.run_id
	match String(b[0]):
		"say":
			await _say(String(b[1]), String(b[2]))
		"wait":
			skippable = b.size() > 2
			skip = false
			var t := 0.0
			while t < (minf(float(b[1]), 1.0) if bot and b.size() > 2 else float(b[1])) and m.run_id == my and not caught and not (skippable and skip):
				await _tick()
				t += get_process_delta_time()
			skippable = false
		"near":
			await _near(float(b[1]), float(b[2]), float(b[3]), String(b[4]), b[5] if b.size() > 5 else [])
			if loc == "bahce":
				await _pic("bahce")
		"act":
			await _act(Vector3(b[1], b[2], b[3]), String(b[4]), b[5] if b.size() > 5 else [], b[6] if b.size() > 6 else [])
		"walk", "walkw":
			var id := String(b[1])
			var pts: Array = []
			for q in b[2]:
				pts.append(w(q[0], q[1]))
			go(id, pts, float(b[3]))
			if b[0] == "walkw":
				while movers.has(id) and m.run_id == my and not caught:
					await _tick()
		"place":
			dyn.place_actor(b[1], b[2], b[3], b[4], b[5])
			_vis(b[1], true)
		"face":
			await _face(String(b[1]), b[2])
		"wake":                                # beklemez; gozler gercekten acilinca yazilir
			var wi := int(b[1])
			var pm: Node3D = dyn.patients[wi * 2]
			_tween(pm, "wake", 1.0, float(b[2])).tween_callback(func(): _event("uyandi " + PAT[wi], pm.wake >= 1.0)).set_delay(0.1)
		"rhythm":
			var ri := int(b[1])
			var was: float = dyn.rhythm_spread(ri)
			_tween(dyn.monitors[ri], "calm", 1.0, float(b[2])).tween_callback(func(): _event("ritim " + PAT[ri], was > 0.3 and dyn.rhythm_spread(ri) < 0.01))
		"awake":                               # ucu uyanip ritimleri duzelmeden sahne ilerlemez
			while m.run_id == my and not (range(3).all(func(k): return dyn.patients[k * 2].wake >= 1.0 and dyn.monitors[k]["calm"] >= 1.0)):
				await _tick()
		"give_amp":
			await _give_amp(String(b[1]), int(b[2]))
		"sit":
			dyn.place_actor(b[1], loc, b[2], b[4], b[5])
			dyn.set_clip(b[1], "sit")
			var sm: Node3D = dyn.actors[b[1]]["node"]
			sm.position.y += float(b[3])
			sm.snap_pose()
			_vis(b[1], true)
			await _tick()
			_event({"alp_uc": "Alp yatakta", "alp_masa": "Alp oturdu"}.get(b[1], String(b[1]).capitalize() + " oturdu"), sm.is_visible_in_tree() and sm.ap.current_animation == "sit")
		"transfer":
			await _transfer(int(b[1]), String(b[2]), float(b[3]))
		"tow":
			_hands(String(b[2]), func(): return dyn.stretchers[int(b[1])].to_global(Vector3(-0.1, 0.80, 1.13)), Callable(), 0.0)
			_tween(dyn.actors[b[2]]["node"], "reach_w", 1.0, 0.4)
			tows[int(b[1])] = String(b[2])
			var tp: Array = []
			for q in b[3]:
				tp.append(w(q[0], q[1]))
			go(String(b[2]), tp, float(b[4]))
		"towed":
			while m.run_id == my and dyn.stretchers[int(b[1])].position.z < float(b[2]):
				await _tick()
			if shots and m.run_id == my:
				shot_n += 1
				await m._shot("19_%03d_cikis" % shot_n)
		"out":
			var oi := int(b[1])
			var rode: bool = dyn.on_stretcher(oi) and dyn.stretchers[oi].position.z > -8.6
			tows.erase(oi)
			for k in 2:
				dyn.patients[oi * 2 + k].visible = false
			dyn.show_stretcher(dyn.stretchers[oi], false)
			_event("cikti " + PAT[oi], rode)
		"clip":
			dyn.set_clip(b[1], b[2])
		"pose":
			dyn.actors[b[1]]["node"].pose = String(b[2])
		"vis":
			_vis(b[1], bool(b[2]))
		"door":
			dyn.set_door(b[1], bool(b[2]))
			m._beep("m")
			await _beat(["wait", 0.8])        # kanat acilirken yol kapali
			if loc == "bahce":
				await _pic("kapi")
		"glow":
			dyn.glow_door.visible = bool(b[1])
		"snd":
			m._beep(String(b[1]))
		"ring":
			m._ring(bool(b[1]))
		"amb":
			m._amb(String(b[1]))
		"toast":
			m._toast(String(b[1]), 6.0)
		"doc":
			m._show_doc(String(b[1]), String(b[2]))
			while m.modal == "doc" and m.run_id == my:
				if bot:
					m._set_modal("")
				await _tick()
		"choice":
			await _choice(b)
		"flag":
			m._net_do("ev_dflag", [String(b[1]), true])
		"give":
			m._net_do("ev_dflag", ["inv:" + String(b[1]), true])
		"mark":
			m._mark(String(b[1]))
		"fade":
			await m._fade(Color.WHITE if b.size() > 3 else Color.BLACK, float(b[1]), 0.05 if bot else float(b[2]))
		"goto":
			loc = String(b[1])
			m._teleport(dyn.origin_of(loc) + Vector3(b[2], 0.02, b[3]), deg_to_rad(float(b[4])))
		"hold":
			hold = bool(b[1])
		"look":
			await _look(w(b[1], b[3], b[2]), float(b[4]))
		"cam":
			if not m.in_cine:
				m._cine_begin("")
			var must: bool = b.size() > 4 and bool(b[4])
			var from: Vector3 = w(b[1][0], b[1][2], b[1][1])
			var l0: Vector3 = w(b[2][0], b[2][2], b[2][1])
			var l1: Vector3 = w(b[5][0], b[5][2], b[5][1]) if b.size() > 5 else l0
			m.cine_mark.visible = not must
			var t2 := 0.0
			skip = false
			while t2 < (0.1 if bot and not must else float(b[3])) and m.run_id == my and m.in_cine and (must or not skip):
				m.cam_ext.look_at_from_position(from, l0.lerp(l1, smoothstep(0.1, 0.9, t2 / float(b[3]))))
				await _tick()
				t2 += get_process_delta_time()
			if shots and must and m.run_id == my:
				shot_n += 1
				await m._shot("%s_%03d_plan" % [m.STAGES[m.stage]["id"], shot_n])
		"camoff":
			if m.in_cine:
				m._cine_end()
		"hide":
			var c: Array = b[1]
			var mid := [(float(c[0]) + float(c[2])) * 0.5, (float(c[1]) + float(c[3])) * 0.5]
			obj = String(b[3])
			_marker(w(mid[0], mid[1]), true)
			if bot and bot_fail <= 0:
				_go_bot(b[4] if b.size() > 4 else [], [mid[0], mid[1]])
			hide_zone = c
			hide_who = String(b[2])
			await get_tree().create_timer(0.1).timeout
		"unhide":
			hide_zone = []
			obj = ""
			_marker(Vector3.ZERO, false)
		"night":
			dyn.set_night(loc, bool(b[1]))
			night = bool(b[1])
			m._update_hud()
		"slow":
			m.player.slow = float(b[1])
		"clock":
			m.clock_txt = String(b[1])
			m._update_hud()
		"text":
			m._sub_show("", String(b[1]))
			await _beat(["wait", b[2], 1])
			if m.run_id == my:
				m.fsub.text = ""
		"prop":
			var pn: Node3D = dyn.model(String(b[2]))
			dyn.add_child(pn)
			pn.global_position = w(b[3], b[5], b[4])
			pn.rotation_degrees.y = float(b[6]) if b.size() > 6 else 0.0
			pn.scale = Vector3.ONE * (float(b[7]) if b.size() > 7 else 1.0)
			if String(b[1]).begins_with("*"):
				kept.append(pn)
			else:
				props[String(b[1])] = pn
		"reach":
			var rs := String(b[2])
			var rc := _pt(b[3][0] if rs == "rl" else b[3])
			_hands(b[1], Callable() if rs == "l" else rc, _pt(b[3][1]) if rs == "rl" else rc if rs == "l" else Callable(), float(b[5]) if b.size() > 5 else 0.0)
			var rn: Node3D = dyn.actors[b[1]]["node"]
			rn.reach_w = 0.0
			await _done(_tween(rn, "reach_w", 1.0, float(b[4])))
		"reach2":                              # zaten uzanmis el yeni noktaya kayar
			var r2: Node3D = dyn.actors[b[1]]["node"]
			var old: Callable = r2.reach[b[2]]
			var nw := _pt(b[3])
			var q2 := {"t": 0.0}
			r2.reach[b[2]] = func() -> Vector3: return (old.call() as Vector3).lerp(nw.call(), smoothstep(0.0, 1.0, q2["t"]))
			if b.size() > 5:                       # elindeki nesne yeni yerine kayar (ceketin icine)
				var ho: Vector3 = r2.held_off
				var tw2: Tween = m.create_tween()
				tweens.append(tw2)
				tw2.tween_method(func(v: float): r2.held_off = ho.lerp(Vector3(b[5][0], b[5][1], b[5][2]), v), 0.0, 1.0, float(b[4]))
			await _done(_tween(q2, "t", 1.0, float(b[4])))
			r2.reach[b[2]] = nw
		"unreach":
			await _done(_tween(dyn.actors[b[1]]["node"], "reach_w", 0.0, float(b[2])))
		"egil":
			var en: Node3D = dyn.actors[b[1]]["node"]
			_hands(b[1], Callable(), Callable(), float(b[2]))
			await _done(_tween(en, "reach_w", 1.0, float(b[3])))
		"tut":
			var tn: Node3D = dyn.actors[b[1]]["node"]
			if tn.held != null:
				tn.held.queue_free()
				carried.erase(tn.held)
				tn.held = null
			if String(b[2]) != "":
				var hn: Node3D = dyn.model(String(b[2]))
				tn.add_child(hn)
				hn.scale = Vector3.ONE * float(b[5])
				carried.append(hn)
				tn.held = hn
				tn.held_off = Vector3(b[3][0], b[3][1], b[3][2])
				tn.held_rot = Vector3(b[4][0], b[4][1], b[4][2])
		"gizle":                               # SET esyasi elde / cepte: yerinde gorunmez
			_piece(String(b[1])).visible = not bool(b[2])
		"dolgu":                               # yumusak dolgu isigi: karanlikta kalan yuz okunur
			var dg := OmniLight3D.new()
			dg.omni_range = float(b[3])
			dg.light_energy = float(b[2])
			dg.light_color = Color(1.0, 0.95, 0.88)
			dg.light_specular = 0.0
			dyn.add_child(dg)
			dg.global_position = w(b[1][0], b[1][2], b[1][1])
			carried.append(dg)
		"pov":
			_pov(String(b[1]), b[2] if b.size() > 2 else [], b[3] if b.size() > 3 else [], float(b[4]) if b.size() > 4 else 1.0)
		"olay":
			await _tick()
			var oa: Vector3 = _pt(b[2]).call()
			var ob2: Vector3 = _pt(b[3]).call()
			if oa.distance_to(ob2) > float(b[4]):
				print("  uzaklik %s: %.3f m" % [b[1], oa.distance_to(ob2)])
			_event(String(b[1]), oa.distance_to(ob2) <= float(b[4]))
			await _pic("olay")
		"otur_ben":
			m._teleport(w(b[1], b[2], 0.02), deg_to_rad(float(b[3])))
			m.player.head.position.y = float(b[4])
			hold = true
			seat = true
		"kalk_ben":
			_stand()
			hold = false
			m._teleport(w(b[1], b[2], 0.02), m.player.yaw)
		"bilek":
			await _wrist(String(b[1]), String(b[2]), String(b[3]), float(b[4]))
		"drink":
			await _drink(String(b[1]), b[2], b[3])
		"silence":
			var s0: float = dyn.rhythm_spread(int(b[1]))
			await _beat(["cam", b[4], b[5], b[2], 1])
			await _beat(["cam", b[4], b[5], b[3]])
			_event("cizgi degismedi", s0 > 0.3 and is_equal_approx(s0, dyn.rhythm_spread(int(b[1]))) and dyn.desk_mon.is_visible_in_tree())
		"ofis":
			dyn.office[b[1]].visible = bool(b[2])
		"kay":
			var kn: Node3D = _piece(String(b[1]))
			dyn.remember(kn)
			var p0: Vector3 = kn.position
			var b0: Basis = kn.basis
			var dp := Vector3(b[2][0], b[2][1], b[2][2])
			var dr: Vector3 = Vector3(b[4][0], b[4][1], b[4][2]) * (PI / 180.0) if b.size() > 4 else Vector3.ZERO
			var kq := {"t": 0.0}
			var kt := _tween(kq, "t", 1.0, float(b[3]))
			while kt.is_valid() and kt.is_running() and m.run_id == my:
				await _tick()
				var ke := smoothstep(0.0, 1.0, float(kq["t"]))
				kn.position = p0 + dp * ke
				kn.basis = b0 * Basis.from_euler(dr * ke)
			if m.run_id == my and b.size() > 5:
				_event(String(b[5]), kn.is_visible_in_tree() and kn.position.distance_to(p0 + dp) < 0.005 and float(kq["t"]) >= 1.0)
				await _pic("olay")
		"dus":
			var df: Vector3 = _pt(b[3]).call()
			if String(b[3]).begins_with("el:"):
				await _beat(["tut", String(b[3]).split(":")[1], ""])
			var dn: Node3D = dyn.model(String(b[2]))
			dyn.add_child(dn)
			props[String(b[1])] = dn
			var de: Vector3 = w(b[4][0], b[4][2], b[4][1])
			var dq := {"t": 0.0}
			var dt := _tween(dq, "t", 1.0, float(b[6]))
			dn.global_position = df
			while dt.is_valid() and dt.is_running() and m.run_id == my:
				await _tick()
				var de_t: float = dq["t"]
				dn.global_position = Vector3(lerpf(df.x, de.x, de_t), lerpf(df.y, de.y, de_t * de_t), lerpf(df.z, de.z, de_t))
				dn.rotation_degrees = Vector3(b[5][0], b[5][1], b[5][2]) * de_t
		"gormedi":
			var gn: Node3D = dyn.actors[b[1]]["node"]
			var gd: Vector3 = m.player.position - gn.global_position
			gd.y = 0.0
			_event(String(b[2]), gn.is_visible_in_tree() and (-gn.global_basis.z).dot(gd.normalized()) < 0.5)
		"detach":
			for c in carried.duplicate():
				if c.get_parent() == dyn.actors[b[1]]["node"]:
					carried.erase(c)
					c.queue_free()
		"dark":                                # isik soner
			dyn.set_night(loc, true, 0.05)
			_event("isik sondu", true)
			await _pic("karanlik")
		"unprop":
			props[String(b[1])].queue_free()
			props.erase(String(b[1]))
		"fx":
			m._fx(String(b[1]))
		"attach":
			_attach(b)
		"kavra":
			(dyn.actors[b[1]]["node"] as Node3D).hold_bar(float(b[2]), float(b[3]), float(b[4]), float(b[5]))
		"kavradi":
			var gm: Node3D = dyn.actors[b[1]]["node"]
			if gm.grip_err > 0.02 or gm.grip_n < 20:
				print("  kavrama %s: en cok %.3f m, %d kare" % [b[1], gm.grip_err, gm.grip_n])
			_event(String(b[2]), gm.is_visible_in_tree() and gm.grip and gm.grip_n >= 20 and gm.grip_err <= 0.02)
			await _pic("itme")
		"link":
			await _link(b)
		"chase":
			await _chase()
		"fall":
			await m._fall()
		"melodi":                              # kilidin tuslari: bolumun "seqs" tablosundaki cozum sirasiyla calinir
			var mq: Dictionary = m.STAGES[m.stage]["seqs"][b[1]]
			var played: Array = []
			for k in mq["sol"]:
				m.sfx.stream = m._tone(float(mq["tones"][int(k)]), 0.34)
				m.sfx.play()
				played.append(int(k))
				await _beat(["wait", 0.55])
				if m.run_id != my:
					return
			_event("melodi duyuldu", played == (mq["sol"] as Array).map(func(v): return int(v)))
		"yanbak":                              # C4 17.2: kasaya dik bakmadan, cerceveye bakiyormus gibi sayar; Haluk izler
			var fr := w(b[1][0], b[1][2], b[1][1])
			var ks := w(b[2][0], b[2][2], b[2][1])
			var cnt := 0.0
			var warn := 0.0
			var tried := 0.0                      # bot once dik bakar: sayilmamali
			while cnt < 6.0 and m.run_id == my:
				await _tick()
				var eye: Vector3 = m.player.cam.global_position
				if bot:
					var ba: Vector3 = (ks if tried < 1.2 else fr) - eye
					m.player.yaw = atan2(-ba.x, -ba.z)
					m.player.pitch = atan2(ba.y, Vector2(ba.x, ba.z).length())
					m.player.apply_look()
				tried += get_process_delta_time()
				var fw: Vector3 = -m.player.cam.global_basis.z
				var far: bool = Vector2(eye.x - fr.x, eye.z - fr.z).length() > 4.0
				if rad_to_deg(fw.angle_to(ks - eye)) < 14.0:
					cnt = 0.0
					warn += get_process_delta_time()
				elif rad_to_deg(fw.angle_to(fr - eye)) < 16.0 and not far:
					cnt += get_process_delta_time() / 0.7
					warn = 0.0
				obj = "Haluk bakıyor: bakmayı bırak" if warn > 0.0 else "%s  (%d / 6)" % [String(b[3]), int(cnt)]
				m._update_hud()
				if bot and tried >= 1.15 and tried < 1.2 and cnt > 0.0:
					_event("dik bakinca sayildi", false)
			obj = ""
			m._update_hud()
			if m.run_id == my:
				_event("kasa sayildi", cnt >= 6.0)
				await _pic("olay")
		"salin":                               # belirti: goruntu agir agir yana yatar (C3 13.4)
			var sq := {"t": 0.0}
			var st := _tween(sq, "t", 1.0, float(b[1]))
			var top := 0.0
			while st.is_valid() and st.is_running() and m.run_id == my:
				await _tick()
				var sv: float = sin(float(sq["t"]) * float(b[1]) * 1.5) * sin(PI * float(sq["t"]))
				m.player.cam.rotation.z = sv * 0.085
				m.player.cam.h_offset = sv * 0.05
				top = maxf(top, absf(m.player.cam.rotation.z))
				if shots and not sq.has("pic") and sq["t"] > 0.4:
					sq["pic"] = 1
					await _pic("salinim")
			m.player.cam.rotation.z = 0.0
			m.player.cam.h_offset = 0.0
			_event("goruntu salindi", top > 0.03)
		_:
			push_error("bilinmeyen vurus: %s" % [b])


## Yalnizca --shots: insan bakacagi kare.
func _pic(tag: String) -> void:
	if shots:
		shot_n += 1
		await m._shot("%s_%03d_%s" % [m.STAGES[m.stage]["id"], shot_n, tag])


func _done(tw: Tween) -> void:
	var my: int = m.run_id
	while tw.is_valid() and tw.is_running() and m.run_id == my:
		await _tick()


func _stand() -> void:
	if seat:
		seat = false
		m.player.head.position.y = 1.6


func _pov(id: String, pos: Array = [], rot: Array = [], scl: float = 1.0) -> void:
	if pov_n != null:
		pov_n.queue_free()
		pov_n = null
	if id == "":
		return
	pov_n = dyn.model(id)
	m.player.cam.add_child(pov_n)
	pov_n.position = Vector3(pos[0], pos[1] - 0.25, pos[2])
	pov_n.rotation_degrees = Vector3(rot[0], rot[1], rot[2])
	pov_n.scale = Vector3.ONE * scl
	var pl := OmniLight3D.new()                    # elde tutulan kagit karanlikta da okunur
	pl.omni_range = 1.0
	pl.light_energy = 0.22
	pl.position = Vector3(-0.10, 0.12, 0.25)
	pov_n.add_child(pl)
	pl.top_level = false
	pov_n.create_tween().set_trans(Tween.TRANS_SINE).tween_property(pov_n, "position:y", float(pos[1]), 0.5)


## "ad" | "ad/parca" (dyn.gd SET) | "prop:ad"
func _piece(path: String) -> Node3D:
	if path.begins_with("prop:"):
		return props[path.substr(5)]
	var q := path.split("/")
	var n: Node3D = dyn.set_nodes[q[0]]
	return n if q.size() == 1 else n.find_child(q[1], true, false)


func _pt(t: Variant) -> Callable:
	if t is Array:
		var p := w(t[0], t[2], t[1])
		return func() -> Vector3: return p
	var q: PackedStringArray = String(t).split(":")
	if q[0] == "zil":                # calan telefonun sesi nereden geliyor (calmiyorsa uzak)
		return func() -> Vector3: return m.ring3.global_position if m.ring3.playing else Vector3.INF
	if q[0] == "prop":
		return func() -> Vector3: return props[q[1]].global_position
	match q[0]:
		"esya":
			return func() -> Vector3: return _piece(q[1]).global_position
		"goz":
			return func() -> Vector3: return m.player.cam.global_position
		"pov":
			return func() -> Vector3: return pov_n.global_position if pov_n != null else Vector3.INF
		"kolum":
			return func() -> Vector3: return m.player.cam.global_transform * Vector3(-0.27, -0.30, -0.34)
		"kisi":
			return func() -> Vector3: return pos_of(q[1]) + Vector3(0, 1.3, 0)
		"on":                                  # kisinin govdesine gore nokta: on:kisi:x:y:z (-z onu)
			var gv := Vector3(float(q[2]), float(q[3]), float(q[4]))
			return func() -> Vector3: return (dyn.actors[q[1]]["node"] as Node3D).global_transform * gv
	if q[0] == "kept":
		return func() -> Vector3: return kept[-1].global_position
	var man: Node3D = dyn.actors[q[1]]["node"]
	match q[0]:
		"el":
			return func() -> Vector3: return man.tip_now(q[2] if q.size() > 2 else "r")
		"omuz":
			return func() -> Vector3: return man.bone("upperarm_" + q[2]) + Vector3(0, 0.055, 0)
		"dudak":
			return man.lips
		"cep":
			return man.pocket
	return func() -> Vector3: return man.global_transform * Vector3(0.0, 1.06, -0.34)      # kol: on kol govdenin onunde


## Bilekteki isaret: kamera bilege yaklasir, isaret kameraya bakan yuzde.
func _wrist(id: String, side: String, sym: String, secs: float) -> void:
	var man: Node3D = dyn.actors[id]["node"]
	var e: Vector3 = man.bone("lowerarm_" + side)
	var h: Vector3 = man.bone("hand_" + side)
	var ax := (h - e).normalized()
	var at: Vector3 = h + ax * 0.012               # kol agzinin hemen disi: ten
	var cam: Vector3 = at + man.global_basis * Vector3(0, 0.21, -0.11)
	var nrm := cam - at
	nrm = (nrm - ax * nrm.dot(ax)).normalized()
	var ink := StandardMaterial3D.new()
	ink.albedo_color = Color(0.05, 0.06, 0.12)
	ink.roughness = 0.9
	ink.no_depth_test = true                       # deri kivrimi isareti yarida kesmesin
	var mk := Node3D.new()
	if sym == "○":
		var mi := MeshInstance3D.new()
		var tm := TorusMesh.new()
		tm.inner_radius = 0.0075
		tm.outer_radius = 0.0092
		mi.mesh = tm
		mi.material_override = ink
		mi.scale = Vector3(1, 0.5, 1)
		mk.add_child(mi)
	else:
		for k in 3:
			var a := TAU * k / 3.0
			var ln: MeshInstance3D = dyn._box(mk, Vector3(0.0185, 0.0008, 0.0018), Vector3(sin(a) * 0.0053, 0, cos(a) * 0.0053), ink, false)
			ln.rotation.y = a
	var ba := BoneAttachment3D.new()
	ba.bone_name = "hand_" + side
	man.skel.add_child(ba)
	carried.append(ba)
	ba.add_child(mk)
	await _tick()
	mk.global_transform = Transform3D(Basis(nrm.cross(ax), nrm, ax).orthonormalized(), at + nrm * 0.024)
	var o: Vector3 = dyn.origin_of(loc)
	var c0 := cam - o + man.global_basis * Vector3(0.02, 0.03, -0.02)
	var l0 := at - o
	await _beat(["cam", [c0.x, c0.y, c0.z], [l0.x, l0.y, l0.z], secs, 1])
	_event("bilek " + ("halka" if sym == "○" else "ucgen"), mk.is_visible_in_tree() and mk.global_position.distance_to(man.bone("hand_" + side)) < 0.09)


## 18.3: Alp ampulu icer. Kadrajda gogus, monitor ve yukari kalkan el; acilmaz, acilinca gosterilmez (kaynak: hic aci yok).
func _drink(id: String, cam: Array, at: Array) -> void:
	var my: int = m.run_id
	var man: Node3D = dyn.actors[id]["node"]
	var amp: Node3D = dyn.ampoule()
	man.add_child(amp)
	carried.append(amp)
	man.held = amp
	man.held_off = null
	_hands(id, func() -> Vector3: return man.global_transform * Vector3(0.10, 1.38, -0.34), Callable(), 0.0)
	await _done(_tween(man, "reach_w", 1.0, 0.1))
	await _beat(["cam", cam, at, 1.6, 1])
	var low: Callable = man.reach["r"]
	var st := {"t": 0.0}
	man.reach["r"] = func() -> Vector3: return (low.call() as Vector3).lerp(man.lips(), smoothstep(0.0, 1.0, st["t"]))
	_tween(st, "t", 1.0, 1.5)
	await _beat(["cam", cam, at, 2.3, 1])
	if m.run_id != my:
		return
	_event("Alp icti", amp.is_visible_in_tree() and amp.global_position.distance_to(man.lips()) < 0.06)
	_tween(man, "reach_w", 0.0, 1.2)
	await _beat(["cam", cam, at, 1.3, 1])
	man.held = null
	amp.visible = false


func _event(what: String, ok: bool) -> void:
	events.append(what if ok else "OLMADI: " + what)
	if not ok:
		print("  OLMADI ", what)


func _tween(o: Variant, prop: String, to: float, secs: float) -> Tween:
	var tw: Tween = m.create_tween()
	tweens.append(tw)
	if o is Dictionary:
		tw.tween_method(func(v: float): o[prop] = v, float(o[prop]), to, secs)
	else:
		tw.tween_property(o, prop, to, secs)
	return tw


func _hands(id: String, r: Callable, l: Callable, bend: float) -> void:
	var man: Node3D = dyn.actors[id]["node"]
	man.reach = {}
	if r.is_valid():
		man.reach["r"] = r
	if l.is_valid():
		man.reach["l"] = l
	man.lean = bend


## 18.4: kamera yakinda, yalnizca el, ampul ve dudak. Gecilemez.
func _give_amp(id: String, i: int) -> void:
	var my: int = m.run_id
	var man: Node3D = dyn.actors[id]["node"]
	var pm: Node3D = dyn.patients[i * 2]
	var amp: Node3D = dyn.ampoule()
	man.add_child(amp)
	carried.append(amp)
	man.held = amp
	_hands(id, pm.lips, Callable(), 52.0)
	_tween(man, "reach_w", 1.0, 1.5)
	var f: Vector3 = pm.lips() - dyn.origin_of(loc)
	await _beat(["cam", [f.x - 0.42, f.y + 0.34, f.z + 0.52], [f.x + 0.05, f.y + 0.03, f.z], 2.4, 1])
	if m.run_id != my:
		return
	print("  ampul-dudak %s: %.3f m" % [PAT[i], amp.global_position.distance_to(pm.lips())])
	_event("ampul " + PAT[i], amp.is_visible_in_tree() and amp.global_position.distance_to(pm.lips()) < 0.04)
	_tween(man, "reach_w", 0.0, 1.0)
	await _beat(["cam", [f.x - 0.42, f.y + 0.34, f.z + 0.52], [f.x + 0.05, f.y + 0.03, f.z], 0.9, 1])
	if m.run_id != my:
		return
	man.held = null
	amp.visible = false


## 19.3: ekip uyesi battaniyenin ucundan tutup hastayi yataktan yanindaki sedyeye kaydirir.
func _transfer(i: int, id: String, secs: float) -> void:
	var my: int = m.run_id
	var s: Node3D = dyn.stretchers[i]
	var man: Node3D = dyn.actors[id]["node"]
	var parts: Array = [dyn.patients[i * 2], dyn.patients[i * 2 + 1]]
	var bl: Node3D = parts[1]
	_hands(id, func(): return bl.global_position + Vector3(0.14, 0.12, 0.70), func(): return bl.global_position + Vector3(-0.14, 0.12, 0.70), 30.0)
	await _tween(man, "reach_w", 1.0, 0.7).finished
	if m.run_id != my:
		return
	var from: Array = parts.map(func(p): return p.position)
	var shift: Vector3 = s.position - Vector3(dyn.BED_X[dyn.BED_OF[i]], 0, -10.65)
	var t := 0.0
	while t < 1.0 and m.run_id == my:
		t = minf(1.0, t + get_process_delta_time() / secs)
		for k in 2:
			parts[k].position = from[k] + shift * smoothstep(0.0, 1.0, t) + Vector3(0, 0.05 * sin(PI * t), 0)
		await _tick()
	if m.run_id != my:
		return
	for p in parts:
		p.reparent(s, true)
	(dyn.monitors[i]["node"] as Node3D).visible = false       # monitor hastadan ayrildi
	_event("sedyede " + PAT[i], dyn.on_stretcher(i) and parts[0].wake >= 1.0 and _near_actor("baris_k2b", s.global_position, 2.4))
	if shots:
		shot_n += 1
		await m._shot("19_%03d_sedye" % shot_n)
	_tween(man, "reach_w", 0.0, 0.6)


func _near_actor(id: String, at: Vector3, r: float) -> bool:
	var n: Node3D = dyn.actors[id]["node"]
	return n.is_visible_in_tree() and Vector2(n.global_position.x - at.x, n.global_position.z - at.z).length() < r


## Kisinin ittigi / tasidigi nesne (koltuk, koli arabasi); "@kisi" koltukta uyuyan hasta.
func _attach(b: Array) -> void:
	var man: Node3D = dyn.actors[b[1]]["node"]
	var what := String(b[2])
	var n: Node3D
	if what.begins_with("@"):
		n = CharScript.new()
	else:
		n = dyn.model(what)
	man.add_child(n)
	if what.begins_with("@"):
		n.setup(CharScript.id_of(what.substr(1)))
		n.seated = true
		n.snap_pose()
	n.position = Vector3(0, float(b[3]), float(b[4]))
	n.scale = Vector3.ONE * float(b[5])
	if b.size() > 6:
		n.rotation_degrees.y = float(b[6])
	carried.append(n)


## Celiski Panosu: dogru kart baglanana kadar soru kalir (ceza yok).
func _link(b: Array) -> void:
	var my: int = m.run_id
	var first := true
	while m.run_id == my:
		choice_n = -1
		m._scene_choice(String(b[1]), b[2], func(n: int): choice_n = n)
		while choice_n < 0 and m.run_id == my:
			if bot:
				choice_n = (int(b[3]) + (1 if first else 0)) % b[2].size()      # bot once yanlis karti dener
				first = false
				m._set_modal("")
			elif m.modal == "":
				m._scene_choice(String(b[1]), b[2], func(n: int): choice_n = n)
			await _tick()
		if m.run_id != my:
			return
		m._toast(String(b[4] if choice_n == int(b[3]) else b[5]), 6.0)
		if choice_n == int(b[3]):
			m._beep("ok")
			return
		m._beep("no")


func _vis(id: String, v: bool) -> void:
	dyn.show_actor(id, v)


# ------------------------------------------------------------ konusma
func _say(who: String, text: String) -> void:
	var my: int = m.run_id
	said.append([who, text])
	var id := _actor_of(who)
	var man: Node3D = dyn.actors[id]["node"] if id != "" else null
	var lips: Node3D = man if man != null else dyn.patients[2] if who == "Hasta" else null      # 18.4: kaynak hangi hasta oldugunu soylemez; Baris'in yanindaki
	if man != null and not man.seated and not movers.has(id):
		man.talking = true
	if man != null:
		man.mood = CharScript.mood_of(text)
	m._sub_show(who, text)
	skip = false
	skippable = true
	if shots and said.size() % 3 == 1:
		if man != null:
			await _look(man.global_position + Vector3(0, 1.35, 0), 0.3)
		shot_n += 1
		await m._shot("%s_%03d_%s" % [m.STAGES[m.stage]["id"], shot_n, running])
	var secs := clampf(1.5 + 0.055 * text.length(), 2.2, 9.0)
	var vo: float = m.voice(who, text)                 # ses dosyasi varsa satir onun kadar surer
	if vo > 0.0:
		secs = vo + 0.35
	if lips != null:
		lips.speak(text, vo if vo > 0.0 else CharScript.speech_secs(text, secs))
	if bot:
		secs = 0.12
	var t := 0.0
	while t < secs and not skip and m.run_id == my and not caught:
		await _tick()
		t += get_process_delta_time()
	skippable = false
	if man != null and is_instance_valid(man):
		man.talking = false
		man.mood = ""
	if lips != null and is_instance_valid(lips):
		lips.hush()
	if not bot:
		m.voice_stop()                                 # gecilen satirin sesi de kesilir
	if m.run_id == my:
		m.fsub.text = ""


func _choice(b: Array) -> void:
	var my: int = m.run_id
	choice_n = -1
	m._scene_choice(String(b[1]), b[2], func(n: int): choice_n = n)
	while choice_n < 0 and m.run_id == my:
		if bot:
			choice_n = 0
			m._set_modal("")
		elif m.modal == "":            # Esc ile kapanirsa soru yeniden gelir
			m._scene_choice(String(b[1]), b[2], func(n: int): choice_n = n)
		await _tick()
	if b.size() > 3 and m.run_id == my and String(b[3][choice_n]) != "":
		m._toast(String(b[3][choice_n]), 6.0)


# ------------------------------------------------------------ oyuncu eylemleri
func _near(x: float, z: float, r: float, text: String, via: Array) -> void:
	var my: int = m.run_id
	obj = text
	m._update_hud()
	_marker(w(x, z), true)
	if bot:
		_go_bot(via, [x, z])
	while m.run_id == my and not caught:
		var d: Vector3 = m.player.position - w(x, z)
		d.y = 0.0
		if d.length() < r:
			break
		await _tick()
	if m.run_id != my or caught:
		return
	nav = []
	_bot_release()
	_marker(Vector3.ZERO, false)
	obj = ""
	m._update_hud()


func add_act(id: String, at: Vector3, text: String, ob: Array = []) -> void:
	acts[id] = {"body": dyn.act_body(id, at, ob), "text": text, "done": false}


func _act(at: Vector3, text: String, via: Array, ob: Array) -> void:
	var my: int = m.run_id
	add_act("x", w(at.x, at.z, at.y), text, ob)
	obj = text
	m._update_hud()
	if bot:
		_bot_act("x", via)
	while m.run_id == my and not caught and not acts["x"]["done"]:
		await _tick()
	if m.run_id != my or caught:
		return
	_drop("x")
	obj = ""
	m._update_hud()


func _drop(id: String) -> void:
	acts[id]["body"].queue_free()
	acts.erase(id)
	nav = []
	aim = Vector3.INF
	_bot_release()


## main.gd: E ile "sact:<ad>" vurulunca
func press(id: String) -> void:
	if acts.has(id):
		acts[id]["done"] = true
		m._beep("ok")


func _marker(at: Vector3, v: bool) -> void:
	if ring_node == null:
		ring_node = MeshInstance3D.new()
		var tm := TorusMesh.new()
		tm.inner_radius = 0.37
		tm.outer_radius = 0.40
		ring_node.mesh = tm
		ring_node.scale.y = 0.35                       # yere cizilmis ince halka
		ring_node.material_override = dyn._mat(Color(0.95, 0.8, 0.35), 0.8)
		dyn.add_child(ring_node)
	ring_node.visible = v
	ring_node.global_position = at + Vector3(0, 0.02, 0)


# ------------------------------------------------------------ kisiler
func go(id: String, pts: Array, speed: float) -> void:
	movers[id] = {"pts": pts, "speed": speed}
	var man: Node3D = dyn.actors[id]["node"]
	if not man.visible:                # ayni kisinin gizli kaydi yurutulurse ekrandaki yerinde durur
		push_error("gorunmeyen kisi yurutuluyor: %s / %s" % [running, id])
	man.seated = false
	man.talking = false
	man.pose = ""
	man.position.y = 0.0
	man.walking = true
	man.ground_speed = speed
	dyn.show_actor(id, man.visible)


func _stop(id: String) -> void:
	movers.erase(id)
	var man: Node3D = dyn.actors[id]["node"]
	man.walking = false
	dyn.show_actor(id, man.visible)


func pos_of(id: String) -> Vector3:
	return dyn.actors[id]["node"].global_position


func _face(id: String, to: Variant) -> void:
	var man: Node3D = dyn.actors[id]["node"]
	var yaw: float
	if to is String:
		var p: Vector3 = m.player.global_position if to == "player" else pos_of(to)
		var d: Vector3 = p - man.global_position
		yaw = atan2(-d.x, -d.z)
	else:
		yaw = deg_to_rad(float(to))
	var from: float = man.rotation.y
	var t := 0.0
	var my: int = m.run_id
	while t < 1.0 and m.run_id == my:
		t = minf(1.0, t + get_process_delta_time() / 0.45)
		man.rotation.y = lerp_angle(from, yaw, smoothstep(0.0, 1.0, t))
		await _tick()


func _look(at: Vector3, secs: float) -> void:
	var p: CharacterBody3D = m.player
	var d: Vector3 = at - (p.position + p.head.position)
	var yaw := atan2(-d.x, -d.z)
	var pit := atan2(d.y, Vector2(d.x, d.z).length())
	var y0: float = p.yaw
	var p0: float = p.pitch
	var t := 0.0
	var my: int = m.run_id
	while t < 1.0 and m.run_id == my:
		t = minf(1.0, t + get_process_delta_time() / maxf(secs, 0.05))
		p.yaw = lerp_angle(y0, yaw, smoothstep(0.0, 1.0, t))
		p.pitch = lerpf(p0, pit, smoothstep(0.0, 1.0, t))
		p.apply_look()
		await _tick()


func _process(dt: float) -> void:
	if dyn == null or running == "":
		return
	for id in movers.keys():
		var e: Dictionary = movers[id]
		var man: Node3D = dyn.actors[id]["node"]
		var pts: Array = e["pts"]
		if pts.is_empty():
			_stop(id)
			continue
		var d: Vector3 = pts[0] - man.global_position
		d.y = 0.0
		var step: float = float(e["speed"]) * dt
		if d.length() <= step:
			man.global_position = Vector3(pts[0].x, man.global_position.y, pts[0].z)
			pts.pop_front()
			continue
		man.global_position += d.normalized() * step
		man.rotation.y = lerp_angle(man.rotation.y, atan2(-d.x, -d.z), minf(1.0, dt * 7.0))
	for i in tows:                         # sedye, onden cekeni romork gibi izler
		var s: Node3D = dyn.stretchers[i]
		var v: Vector3 = pos_of(tows[i]) - s.global_position
		v.y = 0.0
		if v.length() > 1.55:
			s.global_position += v.normalized() * (v.length() - 1.55)
			s.rotation.y = atan2(v.x, v.z)
	if not hide_zone.is_empty() and _seen():
		caught = true


## Saklanma: gorevli bolgedeyken oyuncu saklanma alaninin disinda ve arada gorus varsa yakalanir.
func _seen() -> bool:
	var man: Node3D = dyn.actors[hide_who]["node"]
	if not man.visible:
		return false
	var o: Vector3 = dyn.origin_of(loc)
	var p: Vector3 = m.player.position - o
	if p.x > hide_zone[0] and p.x < hide_zone[2] and p.z > hide_zone[1] and p.z < hide_zone[3]:
		return false
	var a: Vector3 = man.global_position + Vector3(0, 1.6, 0)
	var q := PhysicsRayQueryParameters3D.create(a, m.player.position + Vector3(0, 1.5, 0), 1)
	q.exclude = [m.player.get_rid(), (dyn.actors[hide_who]["solid"] as StaticBody3D).get_rid()]
	return m.player.get_world_3d().direct_space_state.intersect_ray(q).is_empty()


# ------------------------------------------------------------ 16.6: K2'ye kosu (siddetsiz takip)
## Nuray kosmaz, hizli yurur. Oyuncu iki kapiyi kilitletip onu dolastirir; kendisi 216'nin icinden kestirme yapar.
## Iki kapi da zamaninda kapanmazsa Nuray K2'ye erken varir ve kovalamaca bastan baslar.
func _chase() -> void:
	var my: int = m.run_id
	var sp := 1.45
	while m.run_id == my:
		dyn.reset_doors()
		dyn.place_actor("nuray", "kosu", 0.0, -0.6, 0.0)
		dyn.place_actor("rifat", "kosu", 1.05, -7.9, 60.0)
		for id in ["nuray", "rifat"]:
			_vis(id, true)
		m._teleport(w(0.3, 1.8, 0.02), 0.0)
		add_act("a", w(0.95, -7.82, 1.25), "Kapıyı kilitlet (Rıfat)")
		obj = "Nuray K2'ye gidiyor. Onu geç ve Rıfat'a önündeki koridor kapısını kilitlet."
		m._update_hud()
		var late := bot and bot_fail > 0
		if bot and not late:
			_bot_act("a", [[0.75, -0.6], [0.8, -7.3]])
		go("nuray", [w(-0.35, -8.0)], sp)
		var closed := {"a": false, "b": false}
		var leg := "a"
		var res := 0
		var beep := 0.0
		while m.run_id == my and res == 0:
			await _tick()
			beep += get_process_delta_time()
			if beep > 3.2:                                # telsiz ve tekerlek tikirtisi
				beep = 0.0
				m._beep("radio" if randi() % 2 == 0 else "wheel")
			if acts.has("a") and acts["a"]["done"]:
				_drop("a")
				closed["a"] = true
				dyn.actors["rifat"]["node"].rotation.y = 0.0
				dyn.set_door("a1", true, 0.35)
				dyn.set_door("a2", true, 0.35)
				add_act("k1", w(-1.46, -7.75, 1.05), "216'yı Aysel'in anahtarıyla aç")
				obj = "Ana koridor kapandı. 216'nın içinden kestirme yap."
				m._update_hud()
				if bot:
					_bot_act("k1", [])
			if acts.has("k1") and acts["k1"]["done"]:
				_drop("k1")
				dyn.set_door("216a", true, 0.4)
				add_act("k2", w(-1.76, -11.35, 1.05), "Arka kapıyı aç")
				if bot:
					_bot_act("k2", [[-0.9, -7.5], [-3.0, -7.6], [-3.0, -11.0]])
			if acts.has("k2") and acts["k2"]["done"]:
				_drop("k2")
				dyn.set_door("216b", true, 0.4)
				add_act("b", w(5.14, -18.0, 1.25), "Yan koridorun kapısını kilitle")
				obj = "Nuray yan koridordan dolanıyor. Oradaki kapıyı da kilitle."
				m._update_hud()
				if bot:
					_bot_act("b", [[-3.0, -11.7], [0.0, -11.7], [0.3, -15.2], [5.9, -15.4], [6.1, -17.0]])
			if acts.has("b") and acts["b"]["done"]:
				_drop("b")
				closed["b"] = true
				dyn.set_door("b1", true, 0.35)
				dyn.set_door("b2", true, 0.35)
				obj = "Nuray'ın tek yolu K2 kapısına çıkıyor. Peşinden git."
				m._update_hud()
			if not movers.has("nuray"):
				match leg:
					"a":
						if closed["a"]:
							leg = "b"
							go("nuray", [w(-0.35, -5.2), w(6.9, -5.2), w(6.9, -17.6)], sp)
						else:
							leg = "end"
							go("nuray", [w(-0.5, -27.8)], sp)
					"b":
						leg = "end"
						if closed["b"]:
							go("nuray", [w(6.9, -15.2), w(0.0, -15.2), w(-0.5, -27.8)], sp)
						else:
							go("nuray", [w(6.9, -23.2), w(0.0, -23.2), w(-0.5, -27.8)], sp)
					"end":
						res = 1 if closed["a"] and closed["b"] else -1
		if m.run_id != my:
			return
		for id in ["a", "k1", "k2", "b"]:
			if acts.has(id):
				_drop(id)
		if res == 1:
			break
		if bot:
			print("  kovalama: kapilar %s, Nuray %s, oyuncu %s, hedef '%s'" % [closed, (pos_of("nuray") - dyn.origin_of(loc)).snapped(Vector3.ONE * 0.1), (m.player.position - dyn.origin_of(loc)).snapped(Vector3.ONE * 0.1), obj])
		fails += 1
		bot_fail -= 1
		await m._fade(Color.BLACK, 1.0, 0.6)
		m._toast("Nuray K2'ye senden önce vardı. Koridor kapılarını önünde kilitle. (Baştan)", 6.0)
		m._fade(Color.BLACK, 0.0, 0.6)
	if m.run_id != my:
		return
	dyn.actors["nuray"]["node"].rotation.y = -0.6


# ------------------------------------------------------------ test botu
func _go_bot(_via: Array, end: Array) -> void:
	nav = path_to(w(end[0], end[1]))
	aim = Vector3.INF
	stuck = 0.0


func _bot_act(id: String, _via: Array) -> void:
	if seat:                           # oturuyor: yurumeden bakar ve basar
		aim = acts[id]["body"].global_position
		aim_id = "sact:" + id
		return
	bot_stand(acts[id]["body"].global_position, "sact:" + id)


## Izgara: oyuncu govdesinin sigdigi hucreler (duvar, esya, cam ve duran kisiler engel).
func _grid(at: Vector3) -> AStarGrid2D:
	var l := ""
	for k in dyn.order:
		if absf(at.x - dyn.origin_of(k).x) < 18.0:
			l = k
	var d: Dictionary = {"hx": 7.0, "z0": -13.0, "z1": 11.0}      # level.gd: koridor + arsiv
	var o := Vector3.ZERO
	if at.z < 100.0 and at.x < -15.0:                             # level.gd: Oda 214
		d = {"hx": 5.0, "z0": -6.0, "z1": 5.0}
		o = m.level.ROOM_C
	elif at.z > 100.0:
		d = (dyn.LOCS[l] as Dictionary).duplicate()
		d["z0"] = d.get("gz0", d["z0"])
		o = dyn.origin_of(l)
	var g := AStarGrid2D.new()
	var c := 0.2
	g.cell_size = Vector2(c, c)
	g.offset = Vector2(o.x - float(d["hx"]), o.z + float(d["z0"]))
	g.region = Rect2i(0, 0, int(float(d["hx"]) * 2.0 / c) + 1, int((float(d["z1"]) - float(d["z0"])) / c) + 1)
	g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	g.update()
	var q := PhysicsShapeQueryParameters3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.4
	q.shape = cap
	q.collision_mask = 17
	q.exclude = [m.player.get_rid()]
	var sp: PhysicsDirectSpaceState3D = m.player.get_world_3d().direct_space_state
	for x in g.region.size.x:
		for z in g.region.size.y:
			var p: Vector2 = g.get_point_position(Vector2i(x, z))
			q.transform.origin = Vector3(p.x, 0.95, p.y)
			if not sp.intersect_shape(q, 1).is_empty():
				g.set_point_solid(Vector2i(x, z))
	return g


func _cell(g: AStarGrid2D, p: Vector3) -> Vector2i:
	var c := Vector2i(((Vector2(p.x, p.z) - g.offset) / g.cell_size).round())
	c = c.clamp(Vector2i.ZERO, g.region.size - Vector2i.ONE)
	var best := c
	var bd := 1e9
	for x in range(-4, 5):
		for z in range(-4, 5):
			var n := c + Vector2i(x, z)
			if g.region.has_point(n) and not g.is_point_solid(n) and Vector2(x, z).length() < bd:
				bd = Vector2(x, z).length()
				best = n
	return best


func _route(g: AStarGrid2D, to: Vector2i) -> Array:
	var out: Array = []
	var c := _cell(g, m.player.position)
	var near: Array = [c]                 # en yakin bos hucre esyalarin arasinda kapali bir cep olabilir: komsular da denenir
	for x in range(-2, 3):
		for z in range(-2, 3):
			var n := c + Vector2i(x, z)
			if n != c and g.region.has_point(n) and not g.is_point_solid(n):
				near.append(n)
	near.sort_custom(func(a, b): return Vector2(a - c).length_squared() < Vector2(b - c).length_squared())
	for n in near:
		for p in g.get_point_path(n, to):
			out.append(Vector3(p.x, 0, p.y))
		if not out.is_empty():
			break
	return out


func path_to(at: Vector3) -> Array:
	var g := _grid(at)
	var r := _route(g, _cell(g, at))
	if r.is_empty():
		m._chk(false, "bot: yol yok %s -> %s" % [running, (at - dyn.origin_of(loc)).snapped(Vector3.ONE * 0.1)])
		dead = true
	return r


## Hedefi gorup E ile vurabilecegi, yuruyerek ulasilan en yakin yere gider; olmazsa kontrol kalir.
func bot_stand(at: Vector3, id: String) -> void:
	stuck = 0.0
	aim = Vector3.INF
	nav = []
	for k in 2:                        # yeni eklenen noktayi fizik motoru bir adim sonra gorur
		await get_tree().physics_frame
	if id.begins_with("sact:") and not acts.has(id.substr(5)):
		return
	var g := _grid(at)
	var best: Array = []
	var seen := [0, 0, 0]              # bos hucre, gorusu olan, yolu olan
	var bl := 1e9
	var c0 := Vector2i(((Vector2(at.x, at.z) - g.offset) / g.cell_size).round())
	var sp: PhysicsDirectSpaceState3D = m.player.get_world_3d().direct_space_state
	for x in range(-10, 11):
		for z in range(-10, 11):
			var n := c0 + Vector2i(x, z)
			if not g.region.has_point(n) or g.is_point_solid(n):
				continue
			var p: Vector2 = g.get_point_position(n)
			var eye := Vector3(p.x, 1.62, p.y)
			var dist := eye.distance_to(at)
			if dist > 2.5 or Vector2(p.x - at.x, p.y - at.z).length() < 0.45:
				continue
			seen[0] += 1
			var q := PhysicsRayQueryParameters3D.create(eye, eye + (at - eye).normalized() * 2.75, 3)
			q.exclude = [m.player.get_rid()]
			var hit := sp.intersect_ray(q)
			if hit.is_empty() or not hit["collider"].has_meta("id") or String(hit["collider"].get_meta("id")) != id:
				continue
			seen[1] += 1
			var score: float = absf(dist - 1.7) * 2.0 + Vector2(p.x - m.player.position.x, p.y - m.player.position.z).length()
			if score < bl:
				var r := _route(g, n)
				if not r.is_empty():
					seen[2] += 1
					bl = score
					best = r
	if best.is_empty():
		m._chk(false, "bot: '%s' noktasina ulasilamiyor %s (%s %s) %s '%s' oyuncu %s" % [id, seen, m.STAGES[m.stage]["id"], running, (at - dyn.origin_of(loc)).snapped(Vector3.ONE * 0.01), obj, (m.player.position - dyn.origin_of(loc)).snapped(Vector3.ONE * 0.1)])
		dead = true
		return
	nav = best
	aim = at
	aim_id = id


func _bot_release() -> void:
	if pressed:
		pressed = false
		if bot_keys:
			m._t_key(KEY_W, false)
		else:
			Input.action_release("move_forward")


func _physics_process(dt: float) -> void:
	if not bot:
		return
	if bot_skip and running != "" and (skippable or m.in_cine):
		m._t_key(KEY_E, true)
		m._t_key(KEY_E, false)
	var p: CharacterBody3D = m.player
	var moved: float = (p.position - last_p).length()
	if moved < 0.4:
		bot_metres += moved
	last_p = p.position
	if m.modal != "" or m.in_cine or (hold and not seat):
		_bot_release()
		return
	while not nav.is_empty() and Vector2(nav[0].x - p.position.x, nav[0].z - p.position.z).length() < (0.14 if nav.size() > 1 else 0.10):
		nav.pop_front()
	if not nav.is_empty():
		var d: Vector3 = nav[0] - p.position
		p.yaw = atan2(-d.x, -d.z)
		p.pitch = 0.0
		p.apply_look()
		if not pressed or not Input.is_action_pressed("move_forward"):      # pencere odagi kaybolunca motor tusu birakir; insan gibi yeniden bas
			pressed = true
			if bot_keys:
				m._t_key(KEY_W, true)
			else:
				Input.action_press("move_forward")
		stuck = stuck + dt if moved < 0.01 else 0.0
		if stuck > 2.0:
			stuck = 0.0
			retried += 1
			if retried < 6:
				nav = path_to(nav[-1])
				return
			m._chk(false, "bot takildi: %s %s hedef %s, konum %s" % [m.STAGES[m.stage]["id"], running, (nav[0] - dyn.origin_of(loc)).snapped(Vector3.ONE * 0.1), (p.position - dyn.origin_of(loc)).snapped(Vector3.ONE * 0.1)])
			dead = true
			nav = []
		return
	_bot_release()
	if aim != Vector3.INF:
		var a: Vector3 = aim - (p.position + p.head.position)
		p.yaw = atan2(-a.x, -a.z)
		p.pitch = atan2(a.y, Vector2(a.x, a.z).length())
		p.apply_look()
		e_wait += dt
		if e_wait > 0.25:
			e_wait = 0.0
			if p.get_target_id() == aim_id:
				hits += 1
			if bot_keys:
				m._t_key(KEY_E, true)
				m._t_key(KEY_E, false)
			else:
				m._try_interact()
