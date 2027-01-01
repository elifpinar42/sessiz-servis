extends Node
## Bolum 9A, Sila (C2 9A): arsive girince 40 sn baslar. Etiket ve plaka bu surede ezberlenir; Zeki donmeden cikilir ya da
## raflarin arkasina saklanilir. Zeki gorurse iki kayit da silinir, bastan denenir. Yalnizca Sila'nin bilgisayarinda calisir.

const CharScript := preload("res://scripts/character.gd")
const LIMIT := 40.0                         # iceri giristen Zeki'nin arsiv kapisina varisina kadar
const SPEED := 1.35
const FROM := Vector3(-1.25, 0, 8.0)        # yemekhane kapisi
const IN := [Vector3(0, 0, 6.8), Vector3(0, 0, -2.0), Vector3(-0.9, 0, -5.2)]
const OUT := [Vector3(0, 0, -2.0), Vector3(0, 0, 6.8), FROM]
const HIDE := Vector3(4.15, 0, -7.0)        # raf sirasinin arkasi (bot ve belge icin; kural gorus cizgisidir)

var m: Node
var man: Node3D
var left: float = -1.0                      # kalan sure; -1: sayac durgun
var state: String = ""                      # "", gel, bak, git
var pts: Array = []
var wait: float = 0.0
var step_t: float = 0.0
var shown: int = -1
var run: int = -1
var caught: int = 0
var spent: float = 0.0                      # test: iceri giristen Zeki kapiya varana kadar gecen sure
var door_at: float = -1.0
var hid: bool = false                       # Zeki arsive bakti ve gormeden cikti


func lead() -> float:
	return (FROM.distance_to(IN[0]) + IN[0].distance_to(IN[1])) / SPEED


func text() -> String:
	if left < 0.0 and state == "":
		return ""
	return "\nZeki'nin dönmesine: %d sn" % ceili(maxf(left, 0.0)) if state == "" or left > 0.0 else "\nZeki arşivde."


func _noted() -> bool:
	return bool(m.chk[0].get("label", false)) and bool(m.chk[0].get("plate", false))


func _clear() -> void:
	left = -1.0
	state = ""
	pts = []
	if man != null:
		man.visible = false


func _process(dt: float) -> void:
	if m == null or m.level == null:
		return
	if run != m.run_id:
		run = m.run_id
		caught = 0
		door_at = -1.0
		hid = false
		_clear()
	if m.stage != 0 or m.phase != m.Phase.FAZ1 or m.role != 0 or m.in_cine or m.chk.is_empty() or m.chk[0].get("out", true):
		_clear()
		return
	var inside: bool = m.player.position.z < -2.1
	if left < 0.0 and state == "":
		if inside:
			left = LIMIT
			spent = 0.0
			m._toast("19.00. Kapı açık kalmış. Zeki 40 saniyeye döner: plakayı aklında tut, etiketi oku, çık ya da raf arkasına saklan.", 6.0)
		return
	left -= dt
	spent += dt
	if ceili(left) != shown:
		shown = ceili(left)
		m._update_hud()
	if state == "":
		if not inside:
			if _noted():
				if m.player.position.z > -1.2:       # kapi, esikte duran oyuncunun ustune kapanmasin
					_done()
			else:
				_clear()
				m._update_hud()
		elif left <= lead():
			_come()
		return
	_walk(dt)
	if state != "" and sees():
		_caught()


func _come() -> void:
	if man == null:
		man = CharScript.new()
		m.level.add_child(man)
		man.setup(CharScript.id_of("zeki"))
	man.position = FROM
	man.visible = true
	man.walking = true
	man.ground_speed = SPEED
	state = "gel"
	pts = IN.duplicate()
	m._toast("Koridorda ayak sesleri. Zeki dönüyor.", 4.0)


func _walk(dt: float) -> void:
	if state == "bak":
		wait -= dt
		man.rotation.y += dt * 1.1                  # arsive goz gezdirir
		if wait <= 0.0:
			state = "git"
			man.walking = true
			pts = OUT.duplicate()
		return
	step_t -= dt
	if step_t <= 0.0:                               # "Dinle": sesi uzaktan gelir, yaklastikca yukselir
		step_t = 0.55
		m.stepper.stream = m.tones["step"]
		m.stepper.volume_db = clampf(-4.0 - man.position.distance_to(m.player.position) * 1.3, -26.0, -6.0)
		m.stepper.play()
	var d: Vector3 = pts[0] - man.position
	d.y = 0.0
	if d.length() > SPEED * dt:
		man.position += d.normalized() * SPEED * dt
		man.rotation.y = lerp_angle(man.rotation.y, atan2(-d.x, -d.z), minf(1.0, dt * 6.0))
		return
	man.position = Vector3(pts[0].x, 0, pts[0].z)
	pts.pop_front()
	if state == "gel" and pts.size() == 1:
		door_at = spent
	if not pts.is_empty():
		return
	if state == "gel":
		state = "bak"
		wait = 3.0
		man.walking = false
	else:
		hid = true
		_clear()
		if m.player.position.z < -2.1:              # hala iceride: cikmak icin yeni sure
			left = LIMIT
			m._toast("Zeki gitti." + (" Şimdi çık." if _noted() else ""), 4.0)


## Yuzu o yone donukse ve arada raf, duvar yoksa gorur.
func sees() -> bool:
	var a: Vector3 = man.global_position + Vector3(0, 1.6, 0)
	var d: Vector3 = m.player.global_position - man.global_position
	d.y = 0.0
	if d.length() > 1.2 and (-man.global_basis.z).dot(d.normalized()) < 0.25:
		return false
	for h in [1.5, 0.8]:
		var q := PhysicsRayQueryParameters3D.create(a, m.player.global_position + Vector3(0, h, 0), 1)
		q.exclude = [m.player.get_rid()]
		if m.player.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
			return true
	return false


func _caught() -> void:
	caught += 1
	_clear()
	for k in ["label", "plate"]:
		m._net_do("ev_chk", [0, k, false])
	m._beep("no")
	m._teleport(Vector3(0, 0.02, 5.4), 0.0)
	m._toast("Zeki seni gördü. Bir daha dene: ayak seslerini duyunca saklan.", 5.0)


func _done() -> void:
	_clear()
	m._mark("out")
	m.level.set_archive_door(true)
	m._toast("Çıktın. Arşiv kapısı kapandı; plakayı gece Alp'a aklından anlatacaksın.", 5.0)
