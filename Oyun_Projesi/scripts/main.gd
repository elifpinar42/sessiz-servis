extends Node
## SESSIZ SERVIS - Pro dilim: "Uc Dugme" (Bolum 9A).
## Iki oyunculu LAN/cevrim ici (ENet): Sıla=sunucu (Yil 0), Alp=istemci (Yil 1). Tek bilgisayar test modu: R ile rol.
## Iki ayri iletisim: (1) HIKAYE HATTI = karakterler arasi telefon gorusmesi (F tusu, ekran ustu cagri arayuzu),
## (2) OYUNCU KANALI = oyuncular arasi oyun disi yazi (T tusu). (3) Telefon (P): mesajlar, cagri kayitlari, defter.

enum Phase { MENU, FAZ1, HAT, END }

const FINAL_IDX := 14
const PORT := 24680
const VERSION := "1.2.0"
const RELEASES_URL := "https://github.com/bycandev/sessiz-servis/releases"
const SYM := {"tri": "Üçgen", "ring": "Halka", "bar": "Çizgi"}
const WORD := {"tri": "üçgen", "ring": "halka", "bar": "çizgi"}
const SYM_KEYS := ["tri", "ring", "bar"]
const PLATE := ["tri", "ring", "bar"]
const SOLUTION := ["ring", "bar", "tri"]
const POEM := "Halka bekler, çizgi izler, üçgen gider."
const NAMES := ["Sıla", "Alp"]
const EV_ALLOWED := ["ev_dflag", "ev_start", "ev_chk", "ev_hat_go", "ev_vdesc", "ev_flag", "ev_finish", "ev_pick", "ev_call_say", "ev_chat", "ev_beat", "ev_static", "ev_try"]
const FLAG_ALLOWED := ["door_open", "doc_read", "attempts", "first_try_ok", "describe_correct", "key_found", "room_open", "letter_read", "card_open"]
const LevelScript := preload("res://scripts/level.gd")
const Tr := preload("res://scripts/tr_text.gd")
const CharScript := preload("res://scripts/character.gd")      # rigli karakterler
const DynScript := preload("res://scripts/dyn.gd")
const SceneScript := preload("res://scripts/scene.gd")
const NetScript := preload("res://scripts/netrel.gd")
const Arsiv9A := preload("res://scripts/arsiv9a.gd")

# F_Diyalog H4 (Uc Dugme) — kaynak metin. "s": konusan (0 Sıla, 1 Alp). "gate": gerekli bayrak. "sp": ozel metin.
const CALL_A := [
	{"s": 0, "t": "Arşivdeydim. Akşam yemek arabası geçerken kapı açıktı."},
	{"s": 1, "t": "Ben de. Aynı saatte, bir yıl arayla."},
	{"s": 0, "t": "Demek bu düzen hiç değişmiyor."},
	{"s": 1, "t": "Hayır."},
	{"s": 0, "sp": "describe", "t": "Bir dolap var. Demir. Üstünde üç düğme."},
	{"s": 1, "t": "Orta düğme bende net. İki yanı silinmiş."},
	{"s": 0, "sp": "infer", "t": "O zaman sol, sağ."},
	{"s": 1, "t": "Orhan'ın şiiri… \"Halka bekler, çizgi izler, üçgen gider.\""},
	{"s": 0, "t": "Halka, çizgi, üçgen."},
	{"s": 1, "t": "Orta. Sağ. Sol.", "gate": "door_open"},      # once oyuncu bulur ve basar; cevap yazida onceden gorunmez
	{"s": 1, "t": "…Açıldı."},
	{"s": 0, "t": "İçinde ne var?"},
	{"s": 1, "t": "Çizelgeler. Sıla, perşembe ve pazartesi geceleri dikkatli ol. Servis o gün çalışıyor.", "gate": "doc_read"},
	{"s": 0, "t": "Nereden biliyorsun?"},
	{"s": 1, "t": "Okudum."},
	{"s": 0, "t": "…Teşekkür ederim."},
	{"s": 0, "t": "Alp? Sesin düştü.", "gate": "tried"},      # F H4: Alp soylemek ister (uc deneme), hat keser
	{"s": 1, "t": "İyiyim."},
]

# F_Diyalog H5 (Saatin Arkasi, Bolum 9B) + C2 9B aktarim satirlari. Sıla "tiles": karo tarifi secicisi.
const CALL_B := [
	{"s": 0, "sp": "tiles", "t": "Anahtar, 11 karo içeride, tavandan 3 karo aşağıda."},
	{"s": 1, "t": "Kanca burada ama anahtar yok."},
	{"s": 0, "t": "Aysel'in her gece 04.00'te baktığı yer… belki bir karo aşağı saklıyordur."},
	{"s": 1, "t": "Anahtarı buldum.", "gate": "key_found"},
	{"s": 0, "t": "Bir karo aşağıda muydu?"},
	{"s": 1, "t": "Evet. Sen söylemiştin: Aysel'in eli saatin altına gidiyor."},
	{"s": 0, "t": "Gözlemlemek benim işim."},
	{"s": 1, "t": "Sıla… 214'ü açtım.", "gate": "room_open"},
	{"s": 0, "t": "Benim odam. Nasıl?"},
	{"s": 1, "t": "Aynı. Pencerede ağaç var."},
	{"s": 0, "t": "Selam söyle."},
	{"s": 1, "t": "Söyledim."},
	{"s": 0, "t": "Cevap verdi mi?"},
	{"s": 1, "t": "Dinledi."},
	{"s": 0, "t": "…O hep dinler."},
	{"s": 1, "t": "Sıla, dolabın arkasında bir şey buldum.", "gate": "letter_read"},
	{"s": 0, "t": "Bir… not mu?"},
	{"s": 1, "t": "Evet."},
	{"s": 0, "t": "Henüz yazmadım. Ya da… yazmış gibi hatırlıyorum. Hangisi? Alp, ben… bir şey hissediyorum. Birinin bunlara ihtiyacı olabilir."},
	{"s": 1, "t": "Evet. Biri ihtiyaç duydu."},
	{"s": 0, "t": "Kim?"},
	{"s": 1, "t": "Ben.", "noise": true},
	{"s": 0, "t": "Alp… Şu an ağlıyor musun?"},
	{"s": 1, "t": "Hayır."},
	{"s": 0, "t": "Yalan söyledin."},
	{"s": 1, "t": "Hayır… biraz."},
]

# F_Diyalog H6 (Bir Numara, Iki Kayit, Bolum 9C).
const CALL_C := [
	{"s": 0, "t": "\"Sıfır, dört, bir, yedi.\" Sıfır-dört-bir-yedi dediler."},
	{"s": 1, "t": "İki kart var: 0417 ve 0471."},
	{"s": 0, "t": "Dört-bir-yedi. Kesin."},
	{"s": 1, "t": "O zaman SS-0417.", "gate": "card_open"},
	{"s": 1, "t": "\"V-2144/K — KAPATILDI — SS-0417'ye devredildi — Bodrum, K2.\""},
	{"s": 0, "t": "\"Kapatılacak\" ne demek, Alp?"},
	{"s": 1, "t": "Bir… dosya kapatma işlemi. Arşiv terimi."},
	{"s": 0, "t": "Beni korkutuyor."},
	{"s": 1, "t": "Biliyorum. Ben de senin yanındayım. Her zaman."},
]

const LETTER := "Bunu okuyan kişi kimse, beni tanımıyor olabilirsin. Ama ben seni tanımıyorum diye bunu yazmaktan vazgeçmedim.\n\nBurada kayıtlar değişiyor. İnsanlar kayboluyor. Kimse sormuyor.\nBen sormaya başladım. Eğer sorularım yarım kalırsa… sen devam et.\n\nAlp'a söyle, 'kırmızı çay' dedi. O anlar.\n\n— V.\n\n(Alp'ın nefesi buğulanıyor.)"
const LISTEN_TEXT := "Nuray: …\"V-iki-bir-dört-dört\"ü kapatın. SS'ye devredilecek.\nBarış: Sıfır… dört… bir yedi. Doğru mu?\nNuray: Doğru. Başka numara karışmasın.\nBarış: (sesi kısık) …Bu bir kız, değil mi?\nNuray: Barış.\nBarış: Tamam.\n\nSıla'nın net duyduğu: \"SS\" · \"sıfır-dört-bir-yedi\" · \"kapatılacak\". Kimin dosyası olduğunu \"iki-bir-dört-dört\"den çıkarıyor; kendi numarası olduğunu hâlâ kesin bilmiyor."

# Bolum tablosu: gorevler (rol basina [anahtar, etiket]), Hat saati, ipuclari, test girdileri.
const STAGES_BASE := [
	{
		"id": "9A", "title": "Bölüm 9A — \"Üç Düğme\"", "day": "19.00", "hat": "02.15",
		"tasks": [
			[["label", "Dolabın etiketini oku"], ["plate", "Düğme plakasını ezberle"], ["out", "Zeki dönmeden çık (ya da saklan)"]],
			[["label", "Dolabın etiketini incele"], ["plate", "Düğme plakasını incele"], ["note", "Bir ipucu bul (arşivdeki masa)"]],
		],
		"intro": ["19.00. Yemek arabası arşiv kapısını açık bıraktı. İçeri girince 40 saniyen var.", "Faz 1'de iletişim yok: koridordan arşive yürü, dolabı ve masayı incele."],
		"gates": {9: "Dolabın düğmelerine sırayla bas (E).", 12: "Dolaptaki çizelgeyi oku (E).", 16: "Çizelgenin son satırını Sıla'ya söylemeye çalış (G: basılı tut)."},
		"defter": "Perşembe ve pazartesi geceleri servis çalışıyor.",
		"defter_log": "19 Kasım — Perşembe ve pazartesi geceleri servis çalışıyor. Mine — 17 Eylül — △. Defne — 29 Ekim (Perşembe) — △.",
		"end": "Alp dolabı açtı ve çizelgeyi okudu. Sıla'nın Defter'ine yeni bir satır girdi: perşembe ve pazartesi geceleri servis çalışıyor.\nAlp son satırı da gördü ama söyleyemedi. Artık bir sırrı taşıyor.",
		"auto_faz1": [["label", "btn_1", "out"], ["label", "btn_1", "note"]],
		"auto_gate": {"door_open": ["btn_1", "btn_2", "btn_0"], "doc_read": ["doc"], "tried": ["try"]},
	},
	{
		"id": "9B", "title": "Bölüm 9B — \"Saatin Arkası\"", "day": "GÜNDÜZ", "hat": "02.20",
		"tasks": [
			[["clock", "Hemşire istasyonundaki saatin arkasına bak"], ["tiles", "Duvardaki karoları say"]],
			[["clock", "Duvardaki panonun arkasına bak"], ["tiles", "Duvardaki karoları say"]],
		],
		"intro": ["24 Kasım. Hemşire istasyonunun duvarına bak: saatin arkasını incele, karoları say.", "24 Kasım. Aynı duvar, bir yıl sonra: panoyu incele, karoları say."],
		"gates": {3: "Kancanın bir karo altındaki karoyu it (E).", 7: "Anahtarla koridordaki 214 kapısını aç (E).", 15: "Dolabın arka tahtasını çek (E)."},
		"defter": "Alp 214'ü açtı. Dolabın arkasında bir not varmış. (Henüz yazmadım. Ya da yazmış gibi hatırlıyorum.)",
		"defter_log": "24 Kasım — Hemşire istasyonu: saatin arkasında kanca, pirinç anahtar \"214/216\" (kapıdan 11 karo, tavandan 3 karo). Aysel 04.00'te saati kontrol ediyor. Alp 214'ü açtı; dolabın arkasında not.",
		"end": "Alp, kancanın bir karo altındaki gizli boşlukta anahtarı buldu ve 214'ü açtı. Dolabın arka tahtasının ardında Sıla'nın mektubu vardı.\nİlk \"belirti\" duygusaldı: Alp'ın nefesi buğulandı.",
		"auto_faz1": [["clock", "tiles"], ["clock", "tiles"]],
		"auto_gate": {"key_found": ["tile_below"], "room_open": ["door214"], "letter_read": ["back_panel", "door214_out"]},
	},
	{
		"id": "9C", "title": "Bölüm 9C — \"Bir Numara, İki Kayıt\"", "day": "GÜNDÜZ", "hat": "02.15",
		"tasks": [
			[["listen", "Personel kapısının aralığından dinle"]],
			[["drawer", "Arşivdeki indeks çekmecesini incele"], ["num", "Dosya numarasını hatırla (arşiv defteri)"]],
		],
		"intro": ["29 Kasım. Koridorda personel kapısının aralığından konuşma sesi geliyor: dinle.", "29 Kasım. Arşivdeki indeks çekmecesine ve giriş defterine bak."],
		"gates": {3: "Doğru indeks kartını aç (E)."},
		"defter": "SS-0417. \"Kapatılacak.\" V-2144/K bir yere devredilecek.",
		"defter_log": "29 Kasım — Nuray ve Barış: \"V-2144\"ü kapatın, SS'ye devredilecek. SS-0417. \"Kapatılacak\".",
		"end": "Alp doğru kartı açtı: \"V-2144/K — KAPATILDI — SS-0417'ye devredildi — Bodrum, K2.\" \"Bodrum, K2\" artık Bölüm 11'in anahtar bilgisi.\nSıla \"kapatılacak\" sözünden ürktü. Alp ona yalnızca bir arşiv terimi dedi.",
		"auto_faz1": [["listen"], ["drawer", "binder"]],
		"auto_gate": {"card_open": ["card_0471", "card_0417"]},
	},
]

var STAGES: Array = []
var netn: Node
var relay: bool = false
var partner: bool = false
var in_room: bool = false
var lobby_panel: Control
var lobby_status: Label
var lobby_box: VBoxContainer
var room_edit: LineEdit
var role_opt: OptionButton
var server_edit: LineEdit
var lobby_leave_btn: Button
var lobby_rooms: Array = []
var dyn: Node3D
var dflags: Dictionary = {}
var dseq: Dictionary = {}
var post: bool = false
var locs_panel: Control
var locs_box: VBoxContainer
var choice_panel: Control
var choice_title: Label
var choice_q: Label
var choice_box: VBoxContainer
var choice_edit: LineEdit
var menu_pick: OptionButton
var stage: int = 0
var CALL: Array = CALL_A
var key_found: bool = false
var room_open: bool = false
var letter_read: bool = false
var card_open: bool = false
var tried: bool = false            # 9A: Alp son satiri soylemeyi denedi
var tries: int = 0
var try_t: float = -1.0            # G basili: gecen sure
var arsiv: Node
var revealed: Array = [false, false]
var defter: Array = []
var next_btn: Button
var picker2_panel: Control
var p2_obs: Array = []

var phase: int = Phase.MENU
var role: int = 0
var net: bool = false
var modal: String = "menu"
var shots_dir: String = ""
var run_id: int = 0
const LINK_WARN := 5.0             # es bu kadar sn sessizse uyari, LINK_LOST sonra kopmus sayilir
const LINK_LOST := 20.0            # bolum acilirken donan yavas bilgisayar (olculen: birkac sn) bunun altinda kalir
var link_silence: float = -1.0     # -1: esten henuz sinyal gelmedi, sure islemez
var link_t: int = 0
var link_sent: int = 0
var link_gone: bool = false
var link_label: Label

var saved_pos: Array = [Vector3(0, 0.02, 9.5), Vector3(0, 0.02, 9.5)]
var saved_yaw: Array = [0.0, 0.0]
var saved_pitch: Array = [0.0, 0.0]
var chk: Array = []
var v_desc: Array = []
var door_open: bool = false
var doc_read: bool = false
var seq: Array = []
var attempts: int = 0
var first_try_ok: bool = false
var describe_correct: bool = false
var t_start: float = 0.0

# telefon gorusmesi
var picked: Array = [false, false]
var call_state: String = "idle"   # idle, waiting, connected, ended
var call_idx: int = 0
var call_log: Array = []
var call_t0: float = 0.0
var noise_until: float = 0.0
var sub_until: float = 0.0
var chat_log: Array = []
var phone_tab: String = "msg"
var in_cine: bool = false

var level: Node3D
var player: CharacterBody3D
var cam_ext: Camera3D
var mans: Array = []
var portrait_man: Node3D
var voice_player: AudioStreamPlayer
var sfx: AudioStreamPlayer
var amb: AudioStreamPlayer
var stepper: AudioStreamPlayer
var tones: Dictionary = {}
var peer: ENetMultiplayerPeer

var ui: CanvasLayer
var hud_root: Control
var obj_label: Label
var role_label: Label
var toast_label: Label
var prompt_label: Label
var channel_label: Label
var menu_panel: Control
var menu_status: Label
var update_rows: Array = []   # menü + lobi uyarı satırları (HBox)
var update_text: Array = []   # her satırdaki Label
var ip_edit: LineEdit
var doc_panel: Control
var doc_title: Label
var doc_body: Label
var pause_panel: Control
var end_panel: Control
var end_body: Label
var trans_panel: Control
var trans_label: Label
var flash: ColorRect
var call_panel: Control
var call_title: Label
var call_status: Label
var call_names: Label
var portrait_vp: SubViewport
var portrait_cam: Camera3D
var sub_label: RichTextLabel
var phone_panel: Control
var phone_tabs: HBoxContainer
var phone_body: RichTextLabel
var chat_panel: Control
var chat_body: RichTextLabel
var chat_edit: LineEdit
var picker_panel: Control
var picker_obs: Array = []
var bars: Array = []
var cine_mark: Label
var toast_id: int = 0


## Oynama sirasi: STAGES dizinleri (9A-9C = 0..2, 10-20 = 3..13, F = 14, 1-8 = 15..22) hikaye sirasina dizilir.
var ORDER: Array = []
var scn: Node
var inv: Dictionary = {}          # bolumler arasi tasinan esyalar
var clock_txt: String = ""
var ring3: AudioStreamPlayer3D
var ringer: AudioStreamPlayer
var ringing_on: bool = false


func _load_all() -> void:
	STAGES = STAGES_BASE.duplicate()
	STAGES.append_array(_load_more("stages_more"))
	STAGES.append_array(_load_more("stages_early"))
	ORDER = range(FINAL_IDX + 1, STAGES.size()) + range(0, FINAL_IDX + 1)


func _next_of(st: int) -> int:
	var i := ORDER.find(st)
	return ORDER[i + 1] if i < ORDER.size() - 1 else -1


func _load_more(file: String) -> Array:
	var out: Array = []
	var f := FileAccess.open("res://data/%s.json" % file, FileAccess.READ)
	if f == null:
		push_error("data/%s.json yok" % file)
		return out
	var arr = JSON.parse_string(f.get_as_text())
	if arr is Array:
		for d in arr:
			d["dyn"] = true
			var g := {}
			for k in d.get("gates", {}):
				g[int(k)] = d["gates"][k]
			d["gates"] = g
			out.append(d)
	return out


func _is_dyn() -> bool:
	return bool(STAGES[stage].get("dyn", false))


func _ready() -> void:
	_load_all()
	netn = NetScript.new()
	netn.name = "Net"
	netn.main = self
	add_child(netn)
	if "--server" in OS.get_cmdline_user_args():
		_run_server()
		return
	get_tree().set_auto_accept_quit(false)
	_setup_inputs()
	level = LevelScript.new()
	add_child(level)
	level.build()
	dyn = DynScript.new()
	level.add_child(dyn)
	dyn.build()
	player = CharacterBody3D.new()
	player.set_script(load("res://scripts/player.gd"))
	player.position = saved_pos[0]
	level.add_child(player)
	player.stepped.connect(_on_step)
	scn = SceneScript.new()
	scn.m = self
	scn.dyn = dyn
	add_child(scn)
	arsiv = Arsiv9A.new()
	arsiv.m = self
	add_child(arsiv)
	cam_ext = Camera3D.new()
	cam_ext.fov = 55.0
	level.add_child(cam_ext)
	for r in range(2):
		var m: Node3D = _new_man(r)
		level.add_child(m)
		m.setup(r)
		m.visible = false
		mans.append(m)
	sfx = AudioStreamPlayer.new()
	add_child(sfx)
	amb = AudioStreamPlayer.new()
	amb.volume_db = -16.0
	add_child(amb)
	ringer = AudioStreamPlayer.new()
	ringer.volume_db = -8.0
	add_child(ringer)
	ring3 = AudioStreamPlayer3D.new()                  # telefon odadaysa zil oradan duyulur
	ring3.unit_size = 6.0
	ring3.volume_db = -2.0
	add_child(ring3)
	stepper = AudioStreamPlayer.new()
	stepper.volume_db = -10.0
	add_child(stepper)
	_make_audio()
	level.staff_voice.stream = _murmur()
	level.apply_variant(false, false)
	_build_ui()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots_dir = a.substr(8)
	_set_modal("menu")
	var args := OS.get_cmdline_user_args()
	if "--autotest" in args:
		_autotest()
	elif "--autotest-play" in args:
		_autotest_play()
	elif "--autotest-ping" in args:
		_autotest_ping()
	elif "--autotest-input" in args:
		_autotest_input()
	elif "--autotest-shots2" in args:
		_autotest_shots2()
	elif "--autotest-shots" in args:
		_autotest_shots()
	elif "--drop" in args:
		_autotest_drop("--autotest-host" in args)
	elif "--autotest-host" in args:
		_autotest_net(true)
	elif "--autotest-client" in args:
		_autotest_net(false)


# ------------------------------------------------------------ girdi
func _setup_inputs() -> void:
	var map := {
		"move_forward": [KEY_W, KEY_UP],
		"move_back": [KEY_S, KEY_DOWN],
		"move_left": [KEY_A, KEY_LEFT],
		"move_right": [KEY_D, KEY_RIGHT],
	}
	for action in map:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for k in map[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed and not event.echo):
		return
	var k: int = event.keycode
	if in_cine:
		if k == KEY_E or k == KEY_SPACE or k == KEY_ENTER:
			if scn.running != "":
				scn.skip = true
			else:
				in_cine = false
		return
	if k == KEY_ESCAPE:
		_on_escape()
		return
	if modal != "":
		return
	if phase == Phase.FAZ1 or phase == Phase.HAT:
		if k == KEY_E:
			_try_interact()
		elif scn.running != "" and k in [KEY_R, KEY_M, KEY_ENTER, KEY_KP_ENTER, KEY_F]:
			_toast("Önce bu sahne bitsin.", 2.0)
		elif k == KEY_F:
			_press_f()
		elif k == KEY_G:
			_try_begin()
		elif k == KEY_P:
			_open_phone()
		elif k == KEY_T and net:
			_set_modal("chat")
			chat_edit.grab_focus()
		elif k == KEY_R and not net:
			_switch_role()
		elif k == KEY_M and _is_dyn() and not in_cine:
			_open_locs()
		elif (k == KEY_ENTER or k == KEY_KP_ENTER) and (phase == Phase.FAZ1 or (phase == Phase.HAT and post)):
			_try_start_hat()


func _on_escape() -> void:
	if modal in ["phone", "chat", "doc", "pause", "picker", "picker2", "locs", "choice"]:
		_set_modal("")
	elif modal == "" and (phase == Phase.FAZ1 or phase == Phase.HAT):
		_set_modal("pause")


func _set_modal(m: String) -> void:
	modal = m
	menu_panel.visible = (m == "menu")
	phone_panel.visible = (m == "phone")
	chat_panel.visible = (m == "chat")
	doc_panel.visible = (m == "doc")
	pause_panel.visible = (m == "pause")
	end_panel.visible = (m == "end")
	trans_panel.visible = (m == "trans")
	picker_panel.visible = (m == "picker")
	picker2_panel.visible = (m == "picker2")
	locs_panel.visible = (m == "locs")
	lobby_panel.visible = (m == "lobby")
	choice_panel.visible = (m == "choice")
	if m == "phone":
		_render_phone()
	if m == "chat":
		_render_chat()
	_update_mouse()


func _update_mouse() -> void:
	var playing: bool = (phase == Phase.FAZ1 or phase == Phase.HAT) and modal == "" and not in_cine
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if playing else Input.MOUSE_MODE_VISIBLE
	player.active = playing
	player.no_move = scn.hold
	hud_root.visible = (phase == Phase.FAZ1 or phase == Phase.HAT) and not in_cine
	_update_hud()


# ------------------------------------------------------------ ag (ENet)
func _has_partner() -> bool:
	if relay:
		return partner
	return multiplayer.multiplayer_peer != null and multiplayer.get_peers().size() > 0


func _net_do(fn: String, args: Array) -> void:
	call(fn, args)
	if net and multiplayer.multiplayer_peer != null and _has_partner():
		if relay:
			netn.c_relay.rpc_id(1, fn, args)
		else:
			_remote_do.rpc(fn, args)


@rpc("any_peer", "call_remote", "reliable")
func _remote_do(fn: String, args: Array) -> void:
	if fn in EV_ALLOWED:
		link_silence = 0.0
		call(fn, args)


func ev_beat(_a: Array) -> void:
	pass


## Her sn "buradayim" sinyali. ENet, coken ya da agi kesilen esi kendi basina dakikalarca fark etmeyebilir.
func _link_watch() -> void:
	var t := Time.get_ticks_msec()
	var dt := minf((t - link_t) / 1000.0, 0.5)      # kendi donmamiz ese yazilmaz
	link_t = t
	var on := net and _has_partner()
	if on:
		link_gone = false
		if t - link_sent >= 1000:
			link_sent = t
			if relay:
				netn.c_relay.rpc_id(1, "ev_beat", [])
			else:
				_remote_do.rpc("ev_beat", [])
		if link_silence >= 0.0:
			link_silence += dt
	else:
		link_silence = -1.0
	if link_silence >= LINK_LOST:
		_link_lost()
		return
	link_label.visible = link_silence >= LINK_WARN or link_gone
	if link_gone:
		link_label.text = "Eş oyuncunun bağlantısı koptu. Yeniden katılması bekleniyor."
	elif link_label.visible:
		link_label.text = "Eş oyuncudan yanıt yok, bekleniyor… (%d sn)" % int(link_silence)


func _link_lost() -> void:
	link_silence = -1.0
	if relay:
		netn.c_leave.rpc_id(1)
		_on_partner_left()
		lobby_status.text = "Eş oyuncunun bağlantısı koptu. Yeni bir oda kur ya da katıl."
	elif multiplayer.is_server():
		for id in multiplayer.get_peers():
			peer.get_peer(id).peer_disconnect_now()   # yeri hemen bosaltir: disconnect_peer olu esin onayini bekler, yeniden katilinamaz
	else:
		_on_server_lost()


func _local_ips() -> String:
	var out: Array = []
	for a in IP.get_local_addresses():
		if a.count(".") == 3 and not a.begins_with("127.") and not a.begins_with("169.254."):
			out.append(a)
	return ", ".join(out)


func _port() -> int:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--port="):
			return int(a.substr(7))
	return PORT


## Bolum acilirken oyun birkac saniye donabilir (yavas bilgisayar); ENet'in 5 sn'lik varsayilani esi bu sirada dusuruyordu.
func _new_peer() -> ENetMultiplayerPeer:
	var p := ENetMultiplayerPeer.new()
	p.peer_connected.connect(_on_enet_peer)
	return p


func _on_enet_peer(id: int) -> void:
	peer.get_peer(id).set_timeout(32, 30000, 60000)


func _host() -> void:
	peer = _new_peer()
	if peer.create_server(_port(), 1) != OK:
		menu_status.text = "Sunucu kurulamadı (port %d meşgul olabilir)." % _port()
		return
	multiplayer.multiplayer_peer = peer
	net = true
	role = 0
	if not multiplayer.peer_connected.is_connected(_on_peer_connected):
		multiplayer.peer_connected.connect(_on_peer_connected)
		multiplayer.peer_disconnected.connect(_on_peer_lost)
	menu_status.text = "SILA olarak bekleniyor. Alp bu adrese katılsın: %s  (port %d)" % [_local_ips(), _port()]


func _join(ip: String) -> void:
	peer = _new_peer()
	if peer.create_client(ip, _port()) != OK:
		menu_status.text = "Bağlantı başlatılamadı."
		return
	multiplayer.multiplayer_peer = peer
	net = true
	role = 1
	if not multiplayer.connection_failed.is_connected(_on_conn_failed):
		multiplayer.connection_failed.connect(_on_conn_failed)
		multiplayer.server_disconnected.connect(_on_server_lost)
	menu_status.text = "ALP olarak %s adresine bağlanılıyor…" % ip


# ------------------------------------------------------------ sunucu / lobi
func _saved_server() -> String:
	var cf := ConfigFile.new()
	if cf.load("user://settings.cfg") == OK:
		return String(cf.get_value("net", "server", "127.0.0.1"))
	var f := FileAccess.open("res://data/server.txt", FileAccess.READ)
	if f != null:
		var t := f.get_as_text().strip_edges()
		if t != "":
			return t
	return "127.0.0.1"


func _run_server() -> void:
	var port := PORT
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--port="):
			port = int(a.substr(7))
	var envp := OS.get_environment("GAME_PORT")
	if envp != "":
		port = int(envp)
	peer = _new_peer()
	var err := peer.create_server(port, 64)
	if err != OK:
		push_error("Sunucu kurulamadi, port %d: %d" % [port, err])
		get_tree().quit(1)
		return
	multiplayer.multiplayer_peer = peer
	netn.setup_server()
	print("SUNUCU HAZIR udp/", port, " (lobi + aktarma)")


func _connect_server(addr: String) -> void:
	var host := addr
	var port := PORT
	if ":" in addr:
		host = addr.get_slice(":", 0)
		port = int(addr.get_slice(":", 1))
	if host == "":
		menu_status.text = "Sunucu adresi boş."
		return
	_close_net()
	peer = _new_peer()
	if peer.create_client(host, port) != OK:
		menu_status.text = "Bağlantı başlatılamadı."
		return
	multiplayer.multiplayer_peer = peer
	menu_status.text = "%s:%d sunucusuna bağlanılıyor…" % [host, port]
	if not multiplayer.connected_to_server.is_connected(_on_srv_connected):
		multiplayer.connected_to_server.connect(_on_srv_connected)
		multiplayer.connection_failed.connect(_on_conn_failed)
		multiplayer.server_disconnected.connect(_on_server_lost)
	var cf := ConfigFile.new()
	cf.set_value("net", "server", addr)
	cf.save("user://settings.cfg")


func _on_srv_connected() -> void:
	relay = true
	partner = false
	in_room = false
	lobby_status.text = "Sunucuya bağlandın. Bir oda kur ya da listeden katıl."
	lobby_leave_btn.visible = false
	_set_modal("lobby")
	_lobby_refresh()
	netn.c_hello.rpc_id(1, VERSION)


func _update_row() -> HBoxContainer:
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 10)
	var l := _lab("", 17, Color(1, 0.8, 0.3), 650.0)
	r.add_child(l)
	r.add_child(_btn("Sürüm sayfasını aç", func(): OS.shell_open(RELEASES_URL), 220))
	r.visible = false
	update_rows.append(r)
	update_text.append(l)
	return r


func _ver_newer(a: String, b: String) -> bool:
	var pa := a.split(".")
	var pb := b.split(".")
	for i in range(maxi(pa.size(), pb.size())):
		var x := int(pa[i]) if i < pa.size() else 0
		var y := int(pb[i]) if i < pb.size() else 0
		if x != y:
			return x > y
	return false


func _on_server_version(latest: String) -> void:
	var newer := _ver_newer(latest, VERSION)
	for i in range(update_rows.size()):
		update_rows[i].visible = newer
		update_text[i].text = "Yeni sürüm var: v%s (sende v%s). Güncellemeden aynı sürümdeki biriyle eşleşemezsin." % [latest, VERSION]
	print("SURUM sunucu=", latest, " bende=", VERSION, " guncelleme_var=", newer)


func _lobby_refresh() -> void:
	if relay and multiplayer.multiplayer_peer != null:
		netn.c_list.rpc_id(1)


func _lobby_create() -> void:
	if in_room:
		return
	netn.c_create.rpc_id(1, room_edit.text, role_opt.selected)


func _lobby_leave_room() -> void:
	netn.c_leave.rpc_id(1)
	in_room = false
	lobby_leave_btn.visible = false
	lobby_status.text = "Odadan çıktın."
	_lobby_update(lobby_rooms)


func _lobby_created() -> void:
	in_room = true
	lobby_leave_btn.visible = true
	lobby_status.text = "Oda kuruldu (%s). Eşin listeden katılınca oyun başlar…" % NAMES[role_opt.selected]
	_lobby_update(lobby_rooms)


func _lobby_update(list: Array) -> void:
	lobby_rooms = list
	if lobby_box == null:
		return
	for c in lobby_box.get_children():
		c.queue_free()
	if in_room:
		return
	if list.is_empty():
		lobby_box.add_child(_lab("Açık oda yok. Bir oda kur, arkadaşın listeden katılsın.", 16, Color(0.7, 0.7, 0.7), 850.0))
	for r in list:
		var rid := int(r["id"])
		var mine := 1 - int(r["role"])
		lobby_box.add_child(_btn("%s — kuran %s · sen %s olursun · KATIL" % [r["name"], NAMES[int(r["role"])], NAMES[mine]], func(): _lobby_join(rid), 840))


func _lobby_join(rid: int) -> void:
	netn.c_join.rpc_id(1, rid)


func _lobby_error(msg: String) -> void:
	lobby_status.text = msg


func _on_paired(r: int, creator: bool) -> void:
	partner = true
	net = true
	relay = true
	role = r
	in_room = false
	_set_modal("")
	if creator:
		_net_do("ev_start", [ORDER[0]])


func _on_partner_left() -> void:
	if _in_final():
		partner = false
		return
	partner = false
	net = false
	in_room = false
	_to_menu("", true)
	lobby_status.text = "Eş oyuncu odadan ayrıldı. Yeni bir oda kur ya da katıl."
	lobby_leave_btn.visible = false
	_set_modal("lobby")
	_lobby_refresh()


func _on_peer_connected(_id: int) -> void:
	if multiplayer.is_server():
		_net_do("ev_start", [ORDER[0]])


func _on_peer_lost(_id: int) -> void:
	if _in_final():
		return
	link_gone = true
	_toast("Eş oyuncunun bağlantısı koptu.", 6.0)


func _on_conn_failed() -> void:
	menu_status.text = "Bağlantı kurulamadı. IP ve güvenlik duvarı iznini kontrol edin."
	net = false


## Final'de ortak is yok: esi once bitirip ayrilan oyuncu kendi Final'ini sonuna kadar izler.
func _in_final() -> bool:
	return stage == FINAL_IDX and phase == Phase.END


func _on_server_lost() -> void:
	if _in_final():
		_close_net.call_deferred()
		return
	_to_menu("Sunucu ile bağlantı koptu. Ana menüye dönüldü.")


func _close_net() -> void:
	if peer != null:
		peer.close()
	multiplayer.multiplayer_peer = null
	peer = null
	link_gone = false
	net = false
	relay = false
	partner = false
	in_room = false


func _quit_game() -> void:
	_close_net()
	get_tree().quit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		_quit_game()


func _end_continue() -> void:
	# Bitis ekranindan oyuna donus (serbest gezinme); Esc duraklatma menusu acar.
	phase = Phase.HAT
	_set_modal("")


func _to_menu(status: String = "", keep_net: bool = false) -> void:
	run_id += 1
	scn.reset()
	_reset_body()
	if not keep_net:
		_close_net()
	phase = Phase.MENU
	in_cine = false
	for b in bars:
		b.visible = false
	cine_mark.visible = false
	for m in mans:
		m.visible = false
	call_state = "idle"
	call_idx = 0
	call_log = []
	sub_label.text = ""
	call_panel.visible = false
	toast_label.text = ""
	level.apply_variant(false, false)
	player.cam.make_current()
	menu_status.text = status
	_set_modal("menu")


# ------------------------------------------------------------ ses (uretilmis, sentetik)
func _make_audio() -> void:
	for t in [["l", 330.0, 0.18], ["m", 440.0, 0.18], ["r", 523.0, 0.18], ["ok", 660.0, 0.6], ["no", 110.0, 0.4], ["ring", 700.0, 0.5]]:
		tones[t[0]] = _tone(t[1], t[2])
	tones["step"] = _noise(0.09, 14000.0)
	tones["radio"] = _noise(0.45, 5000.0)
	tones["wheel"] = _clicks(6, 0.17)
	tones["creak"] = _creak()
	tones["car"] = _clicks(26, 0.17)
	tones["tik"] = _tone(1500.0, 0.05)
	tones["pen"] = _noise(1.0, 2600.0)
	tones["rain"] = _loop(_noise(1.9, 5200.0))
	tones["vent"] = _loop(_hum(60.0, 90.0, 0.5))
	tones["fluo"] = _loop(_hum(100.0, 6200.0, 0.10))
	tones["breath"] = _breath()
	tones["static"] = _noise(1.2, 9000.0)
	tones["ringing"] = _ringing()
	tones["hum0"] = _hum(50.0, 100.0, 0.0)
	tones["hum1"] = _hum(50.0, 120.0, 0.35)
	tones["line"] = _hum(400.0, 440.0, 0.12)


func _loop(w: AudioStreamWAV) -> AudioStreamWAV:
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_end = w.data.size() / 2
	return w


func _clicks(n: int, gap: float) -> AudioStreamWAV:
	# kaucuk tekerlek + tikirdayan teker: yaklasir, uzaklasir
	var rate := 22050
	var tot := int(rate * gap * n)
	var data := PackedByteArray()
	data.resize(tot * 2)
	var last := 0.0
	for i in range(tot):
		var t := float(i) / rate
		var env := sin(PI * float(i) / tot)
		last = last * 0.95 + randf_range(-1.0, 1.0) * 0.05
		var k := fmod(t, gap)
		var click := sin(TAU * 1900.0 * k) * exp(-k * 210.0)
		data.encode_s16(i * 2, int((last * 5000.0 + click * 4200.0) * env))
	return _wav(data, rate)


func _breath() -> AudioStreamWAV:
	var rate := 22050
	var n := int(rate * 3.6)
	var data := PackedByteArray()
	data.resize(n * 2)
	var last := 0.0
	for i in range(n):
		var t := float(i) / rate
		var e: float = pow(maxf(0.0, sin(PI * t / 1.4)), 2.0) if t < 1.4 else 0.75 * pow(maxf(0.0, sin(PI * (t - 1.6) / 1.7)), 2.0) if t > 1.6 and t < 3.3 else 0.0
		last = last * 0.78 + randf_range(-1.0, 1.0) * 0.22
		data.encode_s16(i * 2, int(last * 7000.0 * e))
	return _loop(_wav(data, rate))


## 9C: kapinin ardindan bogulmus iki ses (kadin, erkek); sozcukler secilmez, konusma "Dinle" ile yaziyla gelir.
func _murmur() -> AudioStreamWAV:
	var rate := 11025
	var r := RandomNumberGenerator.new()
	r.seed = 9
	var turns := [[205.0, 3.0], [118.0, 2.4], [205.0, 2.2], [112.0, 1.8], [200.0, 0.6], [112.0, 0.5]]      # C2 9C'deki sira ve uzunluklar
	var out := PackedFloat32Array()
	var ph := 0.0
	var a := 0.0
	var b := 0.0
	for q in turns:
		var left: float = q[1]
		while left > 0.0:
			var syl: float = minf(left, r.randf_range(0.13, 0.24))
			var f: float = q[0] * r.randf_range(0.9, 1.12)
			var loud := r.randf_range(0.55, 1.0) if r.randf() > 0.12 else 0.0
			var n := int(syl * rate)
			for i in range(n):
				ph = fmod(ph + f * (1.0 - 0.06 * float(i) / n) / rate, 1.0)
				var x := (ph * 2.0 - 1.0) * loud * pow(sin(PI * float(i) / n), 0.7)
				a += 0.20 * (x - a)
				b += 0.20 * (a - b)
				out.append(b)
			left -= syl
		for i in range(int(0.7 * rate)):
			out.append(0.0)
	var data := PackedByteArray()
	data.resize(out.size() * 2)
	for i in range(out.size()):
		data.encode_s16(i * 2, int(clampf(out[i], -1.0, 1.0) * 15000.0))
	return _loop(_wav(data, rate))


func _ring(v: bool) -> void:
	ringing_on = v
	if not v and ringer != null:
		ringer.stop()
		ring3.stop()


func _amb(key: String) -> void:
	if key == "":
		amb.stop()
	elif key == "oda":
		_set_ambience()
	else:
		amb.stream = tones[key]
		amb.play()


func _tone(freq: float, dur: float) -> AudioStreamWAV:
	var rate := 22050
	var n := int(rate * dur)
	var data := PackedByteArray()
	data.resize(n * 2)
	for i in range(n):
		var e := 1.0 - float(i) / float(n)
		data.encode_s16(i * 2, int(sin(TAU * freq * float(i) / float(rate)) * 8000.0 * e))
	return _wav(data, rate)


## 19.5: arka kapinin gicirtisi (testere disi, kayan perde, takilmali).
func _creak() -> AudioStreamWAV:
	var rate := 22050
	var n := int(rate * 1.3)
	var data := PackedByteArray()
	data.resize(n * 2)
	var ph := 0.0
	var lp := 0.0
	for i in range(n):
		var t := float(i) / float(n)
		ph += (210.0 + 190.0 * sin(t * 4.2) + 45.0 * sin(t * 61.0)) / float(rate)
		lp = lp * 0.72 + (fmod(ph, 1.0) * 2.0 - 1.0) * 0.28
		data.encode_s16(i * 2, int(lp * 5200.0 * sin(PI * t) * (0.55 + 0.45 * sin(t * 88.0))))
	return _wav(data, rate)


func _ringing() -> AudioStreamWAV:
	var rate := 22050
	var n := int(rate * 2.0)
	var data := PackedByteArray()
	data.resize(n * 2)
	for i in range(n):
		var t := float(i) / float(rate)
		var on := (t < 0.4) or (t > 0.6 and t < 1.0)
		var v := 0.0
		if on:
			v = (sin(TAU * 425.0 * t) + sin(TAU * 25.0 * t) * 0.3) * 7000.0
		data.encode_s16(i * 2, int(v))
	return _wav(data, rate)


func _noise(dur: float, amp: float) -> AudioStreamWAV:
	var rate := 22050
	var n := int(rate * dur)
	var data := PackedByteArray()
	data.resize(n * 2)
	var last := 0.0
	for i in range(n):
		var e := pow(1.0 - float(i) / float(n), 2.0) if dur < 0.5 else 1.0
		last = last * 0.82 + randf_range(-1.0, 1.0) * 0.18
		data.encode_s16(i * 2, int(last * amp * e))
	return _wav(data, rate)


func _hum(f1: float, f2: float, noise_amt: float) -> AudioStreamWAV:
	var rate := 22050
	var n := rate * 2
	var data := PackedByteArray()
	data.resize(n * 2)
	var last := 0.0
	for i in range(n):
		var t := float(i) / float(rate)
		last = last * 0.9 + randf_range(-1.0, 1.0) * 0.1
		var v := sin(TAU * f1 * t) * 0.5 + sin(TAU * f2 * t) * 0.3 + last * noise_amt
		data.encode_s16(i * 2, int(v * 4500.0))
	var s := _wav(data, rate)
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_begin = 0
	s.loop_end = n
	return s


func _wav(data: PackedByteArray, rate: int) -> AudioStreamWAV:
	var s := AudioStreamWAV.new()
	s.format = AudioStreamWAV.FORMAT_16_BITS
	s.mix_rate = rate
	s.stereo = false
	s.data = data
	return s


func _beep(key: String) -> void:
	if tones.has(key):
		sfx.stream = tones[key]
		sfx.play()


func _on_step() -> void:
	stepper.stream = tones["step"]
	stepper.volume_db = -10.0          # 9A'da Zeki'nin adimlari ayni calari kisar
	stepper.pitch_scale = randf_range(0.85, 1.15)
	stepper.play()


## Kisa ekran etkileri: isik titremesi, tekerlek sesi, 8.7'de iki elin silueti (dokunmadan ust uste biner).
func _fx(fx: String) -> void:
	match fx:
		"tik":
			_beep("tik")
			var dark := ColorRect.new()
			dark.color = Color(0, 0, 0, 0.75)
			dark.set_anchors_preset(Control.PRESET_FULL_RECT)
			dark.mouse_filter = Control.MOUSE_FILTER_IGNORE
			ui.add_child(dark)
			var tw := create_tween()
			for a in [0.1, 0.8, 0.0]:
				tw.tween_property(dark, "color:a", a, 0.09)
			tw.tween_callback(dark.queue_free)
		"hands":
			_fx("tik")
			for k in 2:
				var h := Node2D.new()
				var c := get_viewport().get_visible_rect().size * Vector2(0.5, 0.52)
				var skin := Color(0.95, 0.85, 0.7, 1.0) if k == 0 else Color(0.6, 0.75, 1.0, 1.0)
				for q in [[0, 40, 46, 62, 0.0], [-34, -42, 9, 40, -0.16], [-12, -56, 9, 46, -0.05], [11, -54, 9, 45, 0.05], [32, -38, 8, 36, 0.17], [-58, 24, 10, 34, -0.85]]:
					var pg := Polygon2D.new()
					var pts: PackedVector2Array = []
					for i in 20:
						pts.append(Vector2(cos(TAU * i / 20.0) * q[2], sin(TAU * i / 20.0) * q[3]))
					pg.polygon = pts
					pg.position = Vector2(q[0], q[1])
					pg.rotation = q[4]
					pg.color = skin
					h.add_child(pg)
				h.scale = Vector2(1.6 * (1 if k == 0 else -1), 1.6)
				h.modulate.a = 0.0
				h.position = c + Vector2(260 * (-1 if k == 0 else 1), 60)
				ui.add_child(h)
				var tw := create_tween()
				tw.tween_property(h, "position", c, 2.4).set_trans(Tween.TRANS_SINE)
				tw.parallel().tween_property(h, "modulate:a", 0.26, 1.8)
				tw.tween_property(h, "modulate:a", 0.0, 1.6)
				tw.tween_callback(h.queue_free)
		_:
			_beep(fx)


func _set_ambience() -> void:
	amb.stream = tones["hum1" if role == 1 else "hum0"]
	amb.play()


# ------------------------------------------------------------ arayuz
func _lab(text: String, size: int = 18, col: Color = Color.WHITE, width: float = 0.0) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	if width > 0.0:
		l.custom_minimum_size.x = width
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


func _btn(text: String, cb: Callable, width: float = 0.0) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 18)
	if width > 0.0:
		b.custom_minimum_size.x = width
	b.pressed.connect(cb)
	return b


func _style(bg: Color, border: Color, pad: int = 18) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(4)
	sb.content_margin_left = pad + 4
	sb.content_margin_right = pad + 4
	sb.content_margin_top = pad
	sb.content_margin_bottom = pad
	return sb


func _panel(w: float, parent: Node) -> VBoxContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _style(Color(0.04, 0.04, 0.06, 0.93), Color(0.62, 0.55, 0.38)))
	p.custom_minimum_size.x = w
	var cc := CenterContainer.new()
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(cc)
	cc.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	p.add_child(v)
	return v


func _root_of(v: Node) -> Control:
	return v.get_parent().get_parent() as Control


func _build_ui() -> void:
	ui = CanvasLayer.new()
	ui.layer = 10
	add_child(ui)

	hud_root = Control.new()
	hud_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(hud_root)
	var cc := CenterContainer.new()
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud_root.add_child(cc)
	cc.add_child(_lab("•", 22, Color(1, 1, 1, 0.75)))
	var mg := MarginContainer.new()
	mg.set_anchors_preset(Control.PRESET_FULL_RECT)
	mg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for s in ["left", "right", "top", "bottom"]:
		mg.add_theme_constant_override("margin_" + s, 16)
	hud_root.add_child(mg)
	var vb := VBoxContainer.new()
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mg.add_child(vb)
	var top := HBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(top)
	var op := PanelContainer.new()
	op.add_theme_stylebox_override("panel", _style(Color(0, 0, 0, 0.55), Color(0, 0, 0, 0), 8))
	op.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(op)
	obj_label = _lab("", 17, Color(0.95, 0.92, 0.8), 440.0)
	op.add_child(obj_label)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(sp)
	role_label = _lab("", 20, Color(1, 0.85, 0.5))
	top.add_child(role_label)
	var sp2 := Control.new()
	sp2.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sp2.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(sp2)
	toast_label = _lab("", 21, Color(1, 1, 0.85), 1000.0)
	toast_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(toast_label)
	sub_label = RichTextLabel.new()
	sub_label.bbcode_enabled = true
	sub_label.fit_content = true
	sub_label.scroll_active = false
	sub_label.custom_minimum_size = Vector2(1000, 0)
	sub_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sub_label.add_theme_font_size_override("normal_font_size", 22)
	sub_label.add_theme_font_size_override("bold_font_size", 22)
	sub_label.add_theme_font_size_override("italics_font_size", 22)
	vb.add_child(sub_label)
	prompt_label = _lab("", 22, Color(1, 0.9, 0.4), 1000.0)
	prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(prompt_label)
	channel_label = _lab("", 14, Color(1, 1, 1, 0.6), 1240.0)
	channel_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(channel_label)

	# telefon gorusmesi arayuzu (sag ust, oynanisi kapatmaz)
	call_panel = PanelContainer.new()
	(call_panel as PanelContainer).add_theme_stylebox_override("panel", _style(Color(0.02, 0.05, 0.05, 0.88), Color(0.3, 0.75, 0.6), 10))
	call_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud_root.add_child(call_panel)
	call_panel.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	call_panel.offset_left = -360
	call_panel.offset_top = 60
	call_panel.offset_right = -16
	var ch := HBoxContainer.new()
	ch.add_theme_constant_override("separation", 12)
	call_panel.add_child(ch)
	var svc := SubViewportContainer.new()
	svc.custom_minimum_size = Vector2(110, 150)
	svc.stretch = true
	ch.add_child(svc)
	portrait_vp = SubViewport.new()
	portrait_vp.own_world_3d = true
	portrait_vp.size = Vector2i(110, 150)
	portrait_vp.transparent_bg = false
	svc.add_child(portrait_vp)
	portrait_cam = Camera3D.new()
	portrait_cam.position = Vector3(0, 1.58, -0.85)
	portrait_cam.rotation_degrees.y = 180
	portrait_cam.fov = 38
	portrait_vp.add_child(portrait_cam)
	var pl := DirectionalLight3D.new()
	pl.rotation_degrees = Vector3(-30, 200, 0)
	portrait_vp.add_child(pl)
	var penv := WorldEnvironment.new()
	var pe := Environment.new()
	pe.background_mode = Environment.BG_COLOR
	pe.background_color = Color(0.03, 0.06, 0.06)
	pe.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	pe.ambient_light_color = Color(0.4, 0.45, 0.5)
	penv.environment = pe
	portrait_vp.add_child(penv)
	var cv := VBoxContainer.new()
	ch.add_child(cv)
	call_title = _lab("☎ HİKÂYE HATTI", 15, Color(0.45, 0.95, 0.75))
	cv.add_child(call_title)
	call_names = _lab("", 19, Color.WHITE, 200.0)
	cv.add_child(call_names)
	call_status = _lab("", 15, Color(0.8, 0.85, 0.85), 200.0)
	cv.add_child(call_status)
	cv.add_child(_lab("(karakterler arası telefon; oyuncu kanalı değildir)", 12, Color(0.6, 0.7, 0.7), 200.0))
	call_panel.visible = false

	# menu
	var m := _panel(880, ui)
	menu_panel = _root_of(m)
	m.add_child(_lab("SESSİZ SERVİS", 40, Color(0.95, 0.85, 0.55)))
	m.add_child(_update_row())
	m.add_child(_lab("v" + VERSION + "  ·  Bölüm 1–20 + Final (geliştirme sürümü)", 17, Color(0.8, 0.8, 0.8)))
	m.add_child(_lab("Sıla geçmişte (Yıl 0), Alp bir yıl sonra (Yıl 1) aynı hastanededir. Aralarında yalnızca gece açılan bir telefon hattı var. Her bulmacada gündüz kendi zamanında keşfedersiniz, gece Hat'ta birbirinize tarif edersiniz. Bulmacalar sırayla açılır: 9A bitince 9B, sonra 9C.", 18, Color.WHITE, 830.0))
	m.add_child(_lab("İKİ OYUNCU (LAN/çevrim içi): Biriniz SILA olarak oyun kurar, diğeri ALP olarak IP ile katılır. Her oyuncu kendi zamanını görür. Karakterler Hat'ta (F ile konuşma satırı seçilir) telefonla konuşur; oyuncular arası ayrı yazı kanalı T tuşundadır.", 16, Color(0.9, 0.85, 0.6), 830.0))
	m.add_child(_lab("ÇEVRİM İÇİ (sunucu listesi): sunucuya bağlan, oda kur ya da listeden bir odaya katıl. Karakterini oda kuran seçer.", 16, Color(0.7, 0.95, 0.8), 830.0))
	var srow := HBoxContainer.new()
	srow.add_theme_constant_override("separation", 10)
	server_edit = LineEdit.new()
	server_edit.text = _saved_server()
	server_edit.custom_minimum_size.x = 420
	server_edit.add_theme_font_size_override("font_size", 18)
	srow.add_child(server_edit)
	srow.add_child(_btn("Sunucuya bağlan (lobi)", func(): _connect_server(server_edit.text.strip_edges()), 380))
	m.add_child(srow)
	m.add_child(_lab("Doğrudan LAN (sunucusuz):", 14, Color(0.7, 0.7, 0.7), 830.0))
	m.add_child(_btn("Oyun kur (SILA olarak) — eşi bekle", func(): _host(), 830))
	var row := HBoxContainer.new()
	ip_edit = LineEdit.new()
	ip_edit.text = "127.0.0.1"
	ip_edit.custom_minimum_size.x = 260
	ip_edit.add_theme_font_size_override("font_size", 18)
	row.add_child(ip_edit)
	row.add_child(_btn("Katıl (ALP olarak)", func(): _join(ip_edit.text.strip_edges()), 330))
	m.add_child(row)
	menu_status = _lab("", 16, Color(0.6, 0.9, 0.6), 830.0)
	m.add_child(menu_status)
	m.add_child(_lab("TEK BİLGİSAYAR (test): R ile Sıla/Alp arasında geçersiniz. Gerçek iki oyunculu mod DEĞİLDİR.", 15, Color(1, 0.65, 0.55), 830.0))
	m.add_child(_btn("Tek bilgisayar · rol değiştirerek oyna (Bölüm 1'den)", func(): _start_local(ORDER[0]), 830))
	var prow2 := HBoxContainer.new()
	prow2.add_theme_constant_override("separation", 10)
	menu_pick = OptionButton.new()
	menu_pick.focus_mode = Control.FOCUS_NONE
	menu_pick.custom_minimum_size.x = 520
	for si in ORDER:
		menu_pick.add_item(String(STAGES[si]["title"]))
	prow2.add_child(menu_pick)
	prow2.add_child(_btn("Seçili bölümü başlat (tek bilgisayar)", func(): _start_local(ORDER[menu_pick.selected]), 300))
	m.add_child(prow2)
	m.add_child(_btn("Oyundan çık", func(): _quit_game(), 830))
	m.add_child(_lab("KONTROLLER: WASD yürü · Fare bak · E etkileşim · F Hat'ta konuş · P telefon (mesajlar, çağrı kayıtları) · T oyuncu kanalı · ENTER Hat'a geç · Esc duraklat", 14, Color(0.8, 0.8, 0.8), 830.0))

	# telefon (mesajlar / cagri kayitlari / defter)
	var ph := _panel(760, ui)
	phone_panel = _root_of(ph)
	ph.add_child(_lab("TELEFON", 24, Color(0.6, 0.9, 0.8)))
	phone_tabs = HBoxContainer.new()
	ph.add_child(phone_tabs)
	phone_body = RichTextLabel.new()
	phone_body.bbcode_enabled = true
	phone_body.custom_minimum_size = Vector2(710, 300)
	phone_body.add_theme_font_size_override("normal_font_size", 18)
	phone_body.add_theme_font_size_override("bold_font_size", 18)
	phone_body.add_theme_font_size_override("italics_font_size", 16)
	ph.add_child(phone_body)
	ph.add_child(_btn("Kapat (Esc)", func(): _set_modal(""), 200))

	# oyuncu kanali
	var ct := _panel(700, ui)
	chat_panel = _root_of(ct)
	ct.add_child(_lab("OYUNCU KANALI — oyun dışı (karakterler duymaz)", 20, Color(1, 0.7, 0.5)))
	chat_body = RichTextLabel.new()
	chat_body.bbcode_enabled = true
	chat_body.custom_minimum_size = Vector2(650, 200)
	chat_body.scroll_following = true
	chat_body.add_theme_font_size_override("normal_font_size", 17)
	ct.add_child(chat_body)
	chat_edit = LineEdit.new()
	chat_edit.placeholder_text = "Eşine yaz ve ENTER'a bas…"
	chat_edit.add_theme_font_size_override("font_size", 18)
	chat_edit.text_submitted.connect(_on_chat)
	ct.add_child(chat_edit)
	ct.add_child(_btn("Kapat (Esc)", func(): _set_modal(""), 200))

	# sembol secici (Sıla'nın tarifi)
	var pk := _panel(700, ui)
	picker_panel = _root_of(pk)
	pk.add_child(_lab("Sıla dolabın plakasını anlatıyor", 22, Color(0.55, 0.75, 1.0)))
	pk.add_child(_lab("Gördüğün düzeni soldan sağa seç. Alp bunu telefondan duyacak.", 16, Color(0.8, 0.8, 0.8), 650.0))
	var prow := HBoxContainer.new()
	pk.add_child(prow)
	for pos in ["Sol", "Orta", "Sağ"]:
		var v := VBoxContainer.new()
		v.add_child(_lab(pos, 16))
		var ob := OptionButton.new()
		ob.focus_mode = Control.FOCUS_NONE
		for k in SYM_KEYS:
			ob.add_item(SYM[k])
		ob.custom_minimum_size.x = 200
		v.add_child(ob)
		prow.add_child(v)
		picker_obs.append(ob)
	pk.add_child(_btn("Söyle", func(): _sila_describe([SYM_KEYS[picker_obs[0].selected], SYM_KEYS[picker_obs[1].selected], SYM_KEYS[picker_obs[2].selected]]), 300))

	# karo tarifi secici (Sıla, 9B)
	var pk2 := _panel(700, ui)
	picker2_panel = _root_of(pk2)
	pk2.add_child(_lab("Sıla anahtarın yerini tarif ediyor", 22, Color(0.55, 0.75, 1.0)))
	pk2.add_child(_lab("Saydığın karoları seç: kapı kenarından kaç karo içeride, tavandan kaç karo aşağıda. Alp bunu telefondan duyacak.", 16, Color(0.8, 0.8, 0.8), 650.0))
	var p2row := HBoxContainer.new()
	pk2.add_child(p2row)
	for spec in [["Kapıdan (karo içeri)", 14], ["Tavandan (karo aşağı)", 7]]:
		var v2 := VBoxContainer.new()
		v2.add_child(_lab(spec[0], 16))
		var ob2 := OptionButton.new()
		ob2.focus_mode = Control.FOCUS_NONE
		for n in range(1, int(spec[1]) + 1):
			ob2.add_item(str(n))
		ob2.custom_minimum_size.x = 260
		v2.add_child(ob2)
		p2row.add_child(v2)
		p2_obs.append(ob2)
	pk2.add_child(_btn("Söyle", func(): _sila_tiles(p2_obs[0].selected + 1, p2_obs[1].selected + 1), 300))

	var lp := _panel(560, ui)
	locs_panel = _root_of(lp)
	lp.add_child(_lab("MEKÂN SEÇ", 24, Color(0.95, 0.85, 0.55)))
	lp.add_child(_lab("Gitmek istediğin yeri seç.", 15, Color(0.8, 0.8, 0.8), 520.0))
	locs_box = VBoxContainer.new()
	locs_box.add_theme_constant_override("separation", 6)
	lp.add_child(locs_box)
	lp.add_child(_btn("Kapat (Esc)", func(): _set_modal(""), 200))

	var cp := _panel(800, ui)
	choice_panel = _root_of(cp)
	choice_title = _lab("", 22, Color(0.95, 0.85, 0.55))
	cp.add_child(choice_title)
	choice_q = _lab("", 18, Color.WHITE, 750.0)
	cp.add_child(choice_q)
	choice_box = VBoxContainer.new()
	choice_box.add_theme_constant_override("separation", 6)
	cp.add_child(choice_box)
	choice_edit = LineEdit.new()
	choice_edit.add_theme_font_size_override("font_size", 22)
	choice_edit.visible = false
	cp.add_child(choice_edit)
	cp.add_child(_btn("Vazgeç (Esc)", func(): _set_modal(""), 200))

	var lb := _panel(900, ui)
	lobby_panel = _root_of(lb)
	lb.add_child(_lab("ÇEVRİM İÇİ LOBİ", 30, Color(0.95, 0.85, 0.55)))
	lb.add_child(_update_row())
	lobby_status = _lab("", 17, Color(0.6, 0.9, 0.6), 850.0)
	lb.add_child(lobby_status)
	var crow := HBoxContainer.new()
	crow.add_theme_constant_override("separation", 10)
	room_edit = LineEdit.new()
	room_edit.text = "Yesterday odası"
	room_edit.custom_minimum_size.x = 330
	room_edit.add_theme_font_size_override("font_size", 18)
	crow.add_child(room_edit)
	role_opt = OptionButton.new()
	role_opt.focus_mode = Control.FOCUS_NONE
	role_opt.add_item("Ben SILA'yım (Yıl 0, geçmiş)")
	role_opt.add_item("Ben ALP'ım (Yıl 1, bir yıl sonra)")
	role_opt.custom_minimum_size.x = 300
	crow.add_child(role_opt)
	crow.add_child(_btn("Oda kur", func(): _lobby_create(), 170))
	lb.add_child(crow)
	lb.add_child(_lab("AÇIK ODALAR", 18, Color(0.8, 0.85, 0.9)))
	lobby_box = VBoxContainer.new()
	lobby_box.add_theme_constant_override("separation", 6)
	lb.add_child(lobby_box)
	var lrow2 := HBoxContainer.new()
	lrow2.add_theme_constant_override("separation", 10)
	lrow2.add_child(_btn("Listeyi yenile", func(): _lobby_refresh(), 250))
	lobby_leave_btn = _btn("Odadan çık", func(): _lobby_leave_room(), 250)
	lobby_leave_btn.visible = false
	lrow2.add_child(lobby_leave_btn)
	lrow2.add_child(_btn("Bağlantıyı kes / ana menü", func(): _to_menu(), 300))
	lb.add_child(lrow2)

	var d := _panel(740, ui)
	doc_panel = _root_of(d)
	doc_title = _lab("", 24, Color(0.95, 0.85, 0.55))
	d.add_child(doc_title)
	doc_body = _lab("", 19, Color(0.95, 0.93, 0.85), 690.0)
	d.add_child(doc_body)
	d.add_child(_btn("Kapat (Esc)", func(): _set_modal(""), 200))

	var p := _panel(480, ui)
	pause_panel = _root_of(p)
	p.add_child(_lab("DURAKLATILDI", 28))
	p.add_child(_btn("Devam (Esc)", func(): _set_modal(""), 300))
	p.add_child(_btn("Yeniden başla", func(): _restart(), 300))
	p.add_child(_btn("Ana menüye dön", func(): _to_menu(), 300))
	p.add_child(_btn("Oyundan çık", func(): _quit_game(), 300))

	var e := _panel(860, ui)
	end_panel = _root_of(e)
	e.add_child(_lab("BÖLÜM TAMAMLANDI", 34, Color(0.95, 0.85, 0.55)))
	end_body = _lab("", 18, Color.WHITE, 810.0)
	e.add_child(end_body)
	next_btn = _btn("Sonraki bulmaca →", func(): _next_stage(), 300)
	e.add_child(next_btn)
	e.add_child(_btn("Devam (bölümü tekrar gez)", func(): _end_continue(), 300))
	e.add_child(_btn("Yeniden başla", func(): _restart(), 300))
	e.add_child(_btn("Ana menüye dön", func(): _to_menu(), 300))
	e.add_child(_btn("Oyundan çık", func(): _quit_game(), 300))

	trans_panel = ColorRect.new()
	(trans_panel as ColorRect).color = Color(0, 0, 0, 1)
	trans_panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.add_child(trans_panel)
	trans_label = _lab("", 38, Color(0.95, 0.85, 0.55))
	trans_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var tcc := CenterContainer.new()
	tcc.set_anchors_preset(Control.PRESET_FULL_RECT)
	trans_panel.add_child(tcc)
	tcc.add_child(trans_label)

	# sinematik kamera siniri (letterbox) + dürüstlük etiketi
	for i in range(2):
		var b := ColorRect.new()
		b.color = Color(0, 0, 0, 1)
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.set_anchors_preset(Control.PRESET_TOP_WIDE if i == 0 else Control.PRESET_BOTTOM_WIDE)
		b.custom_minimum_size.y = 70
		if i == 0:
			b.offset_bottom = 70
		else:
			b.offset_top = -70
		b.visible = false
		ui.add_child(b)
		bars.append(b)
	cine_mark = _lab("E: atla", 15, Color(1, 0.8, 0.5))
	ui.add_child(cine_mark)
	link_label = _lab("", 20, Color(1, 0.75, 0.35), 640.0)
	link_label.set_anchors_preset(Control.PRESET_CENTER_TOP)
	link_label.offset_left = -140.0                  # solda gorev kutusu, sag ustte tarih
	link_label.offset_right = 500.0
	link_label.offset_top = 90.0
	link_label.add_theme_color_override("font_outline_color", Color.BLACK)
	link_label.add_theme_constant_override("outline_size", 6)
	link_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	link_label.visible = false
	ui.add_child(link_label)
	cine_mark.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	cine_mark.position = Vector2(20, 690)
	cine_mark.visible = false

	flash = ColorRect.new()
	flash.color = Color(0, 0, 0, 0)
	flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(flash)


func _toast(text: String, secs: float = 4.0) -> void:
	toast_id += 1
	var my := toast_id
	toast_label.text = text
	await get_tree().create_timer(secs).timeout
	if my == toast_id:
		toast_label.text = ""


func _flash() -> void:
	flash.color = Color(0, 0, 0, 1)
	var tw := create_tween()
	tw.tween_property(flash, "color:a", 0.0, 0.7)


# ------------------------------------------------------------ akis
func _restart() -> void:
	_go_stage(stage)


func _next_stage() -> void:
	if _next_of(stage) >= 0:
		_go_stage(_next_of(stage))


func _go_stage(st: int) -> void:
	if net:
		if _has_partner():
			_net_do("ev_start", [st])
		else:
			_toast("Eş bağlı değil.", 3.0)
	else:
		_start(st)


func _start_local(st: int = 0) -> void:
	net = false
	role = 0
	defter = []
	_start(st)


func ev_start(a: Array) -> void:
	_start(int(a[0]) if a.size() > 0 else 0)


func _start(st: int = 0) -> void:
	run_id += 1
	phase = Phase.FAZ1
	stage = clampi(st, 0, STAGES.size() - 1)
	CALL = [CALL_A, CALL_B, CALL_C][stage] if stage < 3 else Array(STAGES[stage].get("call", []))
	post = false
	dflags = {}
	dseq = {}
	if stage == ORDER[0]:
		defter = []
	scn.reset()
	_reset_body()
	clock_txt = ""
	inv = {}
	for q in ORDER.slice(0, ORDER.find(stage)):          # onceki bolumlerde kazanilan esyalar
		for it in STAGES[q].get("gives", []):
			inv[String(it)] = true
	if not net:
		role = 0
	chk = [{}, {}]
	for r in range(2):
		for t in STAGES[stage]["tasks"][r] + _post_tasks(r):
			chk[r][t[0]] = false
	key_found = false
	room_open = false
	letter_read = false
	card_open = false
	tried = false
	tries = 0
	try_t = -1.0
	revealed = [false, false]
	if _is_dyn():
		dyn.load_stage(Array(STAGES[stage].get("spots", [])))
		dyn.load_actors(Array(STAGES[stage].get("actors", [])))
		dyn.reset_k2(STAGES[stage])
	else:
		dyn.show_phone([], false)            # onceki bolumun telefonu kalmasin
		level.set_stage(stage)
		level.reset_stage_props()
	next_btn.visible = false
	v_desc = []
	door_open = false
	doc_read = false
	seq = []
	attempts = 0
	first_try_ok = false
	describe_correct = false
	picked = [false, false]
	call_state = "idle"
	call_idx = 0
	call_log = []
	chat_log = []
	noise_until = 0.0
	sub_until = 0.0
	sub_label.text = ""
	in_cine = false
	t_start = Time.get_ticks_msec() / 1000.0
	var sp := Vector3(0, 0.02, 9.5)
	saved_pos = [sp, sp]
	if _is_dyn():
		var spw: Array = STAGES[stage].get("spawn", ["kose", "kose"])
		saved_pos = [dyn.spawn(spw[0]), dyn.spawn(spw[1])]
	saved_yaw = [0.0, 0.0]
	saved_pitch = [0.0, 0.0]
	for m in mans:
		m.visible = false
	_enter_role()
	_set_modal("")
	if STAGES[stage].get("cine", "") == "final":
		_play_final()
		return
	_cine_open()


func _enter_role() -> void:
	player.position = saved_pos[role]
	player.slow = float(STAGES[stage].get("slow", [1.0, 1.0])[role])
	player.yaw = saved_yaw[role]
	player.pitch = saved_pitch[role]
	player.apply_look()
	player.cam.make_current()
	level.staff_talk = phase == Phase.FAZ1
	level.apply_variant(role == 1, (door_open or stage > 0) and role == 1)
	_apply_reveals()
	if _is_dyn() and (phase == Phase.HAT or STAGES[stage].has("phone_day")):
		var gone: bool = role == 1 and _year(1) == "YIL 1"
		dyn.show_phone(STAGES[stage].get("hatloc", ["kose", "kose"]), true, 1 if gone else 0, STAGES[stage])
	level.set_archive_door(stage == 0 and role == 0 and (phase == Phase.HAT or bool(chk[0].get("out", false))))
	if stage == 0 and phase == Phase.HAT:            # Sila gece dinlenme kosesindeki telefonda: plakayi bir daha goremez
		dyn.show_phone(["kose"], role == 0)
	_dyn_refresh()
	_set_ambience()
	if portrait_man != null:
		portrait_man.queue_free()
	portrait_man = _new_man(1 - role)
	portrait_vp.add_child(portrait_man)
	portrait_man.setup(1 - role)
	portrait_man.phone_pose = true
	if CharScript.has_model(1 - role):
		var eye: float = CharScript.EYE_H[1 - role]
		portrait_cam.position = Vector3(0.22, eye + 0.02, -0.80)
		portrait_cam.look_at_from_position(portrait_cam.position, Vector3(0, eye - 0.03, 0))
	_update_hud()


func _apply_reveals() -> void:
	# 9B: saat/pano kaymasi ve gizli karo, rolun kendi durumuna gore (yerel testte paylasilan sahne karismasin)
	level.clock_node.position.z = level.HOOK_Z + 0.55 if revealed[0] else level.HOOK_Z
	level.pano_node.position.z = level.HOOK_Z + 0.55 if revealed[1] else level.HOOK_Z
	level.tile_plate.position.x = level.PLATE_X_OPEN if (key_found and role == 1) else level.PLATE_X
	level.clock_open = revealed[role]
	level.show_letter(letter_read)
	level.turn_card(card_open)
	level.apply_variant(role == 1, (door_open or stage > 0) and role == 1)


func _year(r: int) -> String:
	return String(STAGES[stage].get("years", ["YIL 0", "YIL 1"])[r])


func _mobile(r: int) -> bool:
	return STAGES[stage].get("mobile", []).any(func(x): return int(x) == r)


func _post_tasks(r: int) -> Array:
	return STAGES[stage].get("post", [[], []])[r]


## Kosul adlari: "f_x" isaret, "m:x" gorev, "inv:x" esya, "s:x" sahne oynandi, "call" gorusme bitti; basinda "!" = degil.
func _cond(tok: String) -> bool:
	if tok.begins_with("!"):
		return not _cond(tok.substr(1))
	if tok.begins_with("m:"):
		var k := tok.substr(2)
		return bool(chk[0].get(k, false)) or bool(chk[1].get(k, false))
	if tok.begins_with("inv:") and inv.has(tok.substr(4)):
		return true
	if tok == "call":
		return call_state == "ended"
	return bool(dflags.get(tok, false))


func _all(v: Variant) -> bool:
	return (v if v is Array else [v]).all(func(t): return String(t) == "" or _cond(String(t)))


func _switch_role() -> void:
	saved_pos[role] = player.position
	saved_yaw[role] = player.yaw
	saved_pitch[role] = player.pitch
	role = 1 - role
	_enter_role()
	_flash()
	_toast("Şimdi: %s — %s" % [_role_name(), "Yıl 0, geçmiş" if _year(role) == "YIL 0" else "Yıl 1, bir yıl sonra"], 3.0)


func _ready_role(r: int) -> bool:
	return STAGES[stage]["tasks"][r].all(func(t): return chk[r][t[0]])


func _ready_post(r: int) -> bool:
	return _post_tasks(r).all(func(t): return chk[r][t[0]])


## Bolum 4.5'te A oyuncusu Nehir olur: "alias": [kosul, ad]
func _role_name() -> String:
	var a: Array = STAGES[stage].get("alias", [])
	return String(a[1]) if role == 0 and not a.is_empty() and _cond(String(a[0])) else NAMES[role]


func _try_start_hat() -> void:
	if scn.running != "":
		return
	if phase == Phase.HAT and post:
		if _ready_post(0) and _ready_post(1):
			_net_do("ev_finish", [])
		else:
			_toast("Bu bölümün devamı bitmedi: listedeki adımları tamamla.", 4.0)
	elif _ready_role(0) and _ready_role(1):
		if bool(STAGES[stage].get("no_hat", false)):
			_net_do("ev_finish", [])
		else:
			_net_do("ev_hat_go", [])
	else:
		_toast("Önce iki rolün de Faz 1 görevleri bitmeli.", 3.5)


func ev_hat_go(_a: Array) -> void:
	_start_hat()


func _start_hat() -> void:
	var my := run_id
	phase = Phase.HAT
	saved_pos[role] = player.position
	if STAGES[stage].get("seamless", false):         # 20.2 -> 20.3: ayni yer, ayni telefon, kesinti yok
		picked[0] = true
		call_state = "waiting"
		_dyn_refresh()
		_update_hud()
		return
	var plain: bool = STAGES[stage].get("plain_call", false)      # Bolum 1-4: siradan telefon
	trans_label.text = STAGES[stage]["hat"] if plain else "%s\nSessiz Saat — Hat açıldı" % STAGES[stage]["hat"]
	_set_modal("trans")
	await get_tree().create_timer(2.6).timeout
	if my != run_id:
		return
	var hp := Vector3(1.5, 0.02, -9.9)
	saved_pos = [hp, hp]
	if _is_dyn():
		var hl: Array = STAGES[stage].get("hatloc", ["kose", "kose"])
		saved_pos = [dyn.spawn(hl[0]), dyn.spawn(hl[1])]
	elif stage == 0:
		saved_pos[0] = dyn.spawn("kose")
	saved_yaw = [-0.35, -0.35]
	saved_pitch = [0.0, 0.0]
	_enter_role()
	_set_modal("")
	_flash()
	_beep("ring")
	_toast("Telefon görüşmesi. " + ("E: telefonu aç." if _mobile(role) else "Telefona yaklaş, E ile ahizeyi kaldır.") if plain else "HAT AÇIK. " + ("Telefonun çalıyor. E: aç." if _mobile(role) else "Telefon noktasına yaklaş, E ile aç."), 6.0)


func _try_interact() -> void:
	if scn.running != "" and scn.skippable:
		scn.skip = true
		return
	var id: String = player.get_target_id()
	if id.begins_with("sact:"):
		scn.press(id.substr(5))
	elif scn.running != "":
		return
	elif id == "" and _can_answer():
		_net_do("ev_pick", [role])
	elif id != "":
		_interact(id)


func _can_answer() -> bool:
	return _is_dyn() and phase == Phase.HAT and _mobile(role) and not picked[role] and call_state in ["idle", "waiting"]


func _mark(key: String) -> void:
	if not chk[role].has(key):         # gorev listesinde olmayan ara sahne
		return
	if not chk[role][key]:
		_net_do("ev_chk", [role, key])


func ev_chk(a: Array) -> void:
	chk[int(a[0])][String(a[1])] = a.size() < 3 or bool(a[2])
	_update_hud()
	if STAGES[stage].get("seamless", false) and phase == Phase.FAZ1 and _ready_role(0) and _ready_role(1):
		_start_hat()


func ev_flag(a: Array) -> void:
	var n: String = a[0]
	if n in FLAG_ALLOWED:
		set(n, a[1])
		if n == "door_open" and a[1] and role == 1:
			var tw := create_tween()
			tw.tween_property(level.door_pivot, "rotation:y", deg_to_rad(-100.0), 1.4)
		elif n == "letter_read":
			level.show_letter(a[1], role == 1)
		elif n == "card_open":
			level.turn_card(a[1], true)
		_update_hud()


func _flag(n: String, v: Variant) -> void:
	_net_do("ev_flag", [n, v])


func _teleport(pos: Vector3, yaw: float) -> void:
	_flash()
	player.position = pos
	player.yaw = yaw
	player.pitch = 0.0
	player.apply_look()


func _reveal(key_role: int) -> void:
	if revealed[key_role]:
		return
	revealed[key_role] = true
	var node: Node3D = level.clock_node if key_role == 0 else level.pano_node
	var tw := create_tween()
	tw.tween_property(node, "position:z", level.HOOK_Z + 0.55, 0.6)
	level.clock_open = true
	level.apply_variant(role == 1, (door_open or stage > 0) and role == 1)


func _dyn_id(id: String) -> int:
	if id.length() > 1 and id[0] == "d" and id.substr(1).is_valid_int():
		return int(id.substr(1))
	return -1


func _interact(id: String) -> void:
	var di := _dyn_id(id)
	if di >= 0:
		if _is_dyn():
			_dyn_interact(di)
		return
	const A_IDS := ["label", "btn_0", "btn_1", "btn_2", "note", "doc"]
	if stage > 0 and id in A_IDS:
		_toast("Dolap önceki bulmacada çözüldü (9A). Şimdi buna gerek yok.", 3.0)
		return
	match id:
		"clock":
			if stage == 1:
				_mark("clock")
				_reveal(role)
				if role == 0:
					_toast("Saatin arkasında ince bir kanca ve ona asılı küçük bir pirinç anahtar: \"214/216\" kazınmış. Yedek anahtar. Aysel her gece 04.00'te saate bakıyor.", 8.0)
				else:
					_toast("Pano yerinde. Arkasında kanca var ama anahtar yok: yalnızca yapışkan bant izi ve altında kazınmış küçük bir ok (aşağı).", 8.0)
		"tiles":
			if stage == 1:
				_mark("tiles")
				if role == 0:
					_toast("Karolar 25×25 cm. Kapı kenarından saydım: saatin merkezi 11. karoda, tavandan 3 karo aşağıda. Bunu Alp'a tarif edeceğim.", 7.0)
				else:
					_toast("Kapı kenarından 11 karo, tavandan 3 karo: kanca tam burada. Anahtar yok.", 6.0)
		"tile_below":
			if stage == 1:
				if role != 1:
					_toast("Karo normal görünüyor.", 2.5)
				elif key_found:
					_toast("Boşluk boş. Anahtar bende.", 2.5)
				elif phase != Phase.HAT or call_idx < 3:
					_toast("Karo sağlam görünüyor. Sıla'nın tarifine ihtiyacın var.", 4.0)
				else:
					_flag("key_found", true)
					level.tile_plate.position.x = level.PLATE_X_OPEN
					_beep("ok")
					_toast("Karo içeri kaydı: gizli küçük bir boşluk. Pirinç anahtar, üzerinde \"214/216\".", 6.0)
		"door214":
			if stage == 1:
				if role != 1:
					_toast("214. Kapı kilitli.", 3.0)
				elif not key_found:
					_toast("Kilitli. Anahtar lazım.", 3.0)
				else:
					if not room_open:
						_flag("room_open", true)
					_teleport(level.ROOM_C + Vector3(0, 0.02, 0.9), 0.0)
					_toast("Oda 214. Yatak toplanmış, çarşaf yeni. Pencerede aynı ağaç. Dolabın arka tahtası hâlâ gevşek.", 7.0)
			else:
				_toast("214. Kapı kilitli.", 3.0)
		"door214_out":
			_teleport(Vector3(-0.8, 0.02, -0.3), -PI / 2.0)
		"back_panel":
			if role == 1 and stage == 1:
				_pull_back_panel()
		"listen":
			if stage == 2:
				if role == 0:
					_mark("listen")
					_beep("no")
					_show_doc("Kapı aralığından (Dinle)", LISTEN_TEXT)
				else:
					_toast("Kapı kapalı. İçeriden ses gelmiyor.", 3.0)
		"drawer":
			if stage == 2:
				if role == 1:
					_mark("drawer")
					_toast("İndeks çekmecesinde iki benzer kart: SS-0417 ve SS-0471. Hangisi V-2144/K'ya ait, ayırt edemiyorsun.", 7.0)
				else:
					_toast("Arşivin indeks çekmecesi.", 2.5)
		"card_0417", "card_0471":
			if stage == 2 and role == 1:
				if card_open:
					_toast("Kart zaten açık.", 2.0)
				elif phase != Phase.HAT or call_idx < 3:
					_toast("Hangisi olduğunu bilmiyorsun. Sıla'nın duyduğu sıraya ihtiyacın var.", 4.0)
				elif id == "card_0417":
					_flag("first_try_ok", attempts == 0)
					_flag("card_open", true)
					_beep("ok")
					_show_doc("İndeks kartı — SS-0417", "V-2144/K — KAPATILDI — SS-0417'ye devredildi — Bodrum, K2.")
				else:
					_flag("attempts", attempts + 1)
					_beep("no")
					_toast("SS-0471: kart başka bir dosyaya ait. V-2144/K bu kartta yok. (Deneme: %d)" % (attempts + 1), 5.0)
		"out":                                   # yalnizca motor denetimleri; oyunda arsiv9a.gd isaretler
			_mark("out")
		"try":
			_try_say()
		"label":
			_mark("label")
			if role == 0:
				_toast("Dolabın etiketi: GECE SERVİS — ÇİZELGE. Altında üç düğmeli bir plaka var.", 5.0)
			else:
				_toast("Boya soluk ama okunuyor: GECE SERVİS — ÇİZELGE. Plaka bir yılda aşınmış.", 5.0)
		"btn_0", "btn_1", "btn_2":
			var i: int = int(id.substr(4))
			if phase == Phase.HAT and role == 1:
				if door_open:
					_toast("Dolap zaten açık.", 2.5)
				else:
					_press_button(i)
			elif role == 0:
				_mark("plate")
				_toast("Üç düğme, üstlerinde üç kabartma. Hangisi nerede, aklında tut.", 5.0)
			else:
				_mark("plate")
				_toast("Orta düğmede halka net. İki yanda kabartma aşınmış, hangisi hangisi okunmuyor. Bir ipucu ve Sıla'nın tarifi lazım.", 7.0)
		"note":
			if role == 1:
				_mark("note")
				_show_doc("Eski kâğıt", "Masanın üstünde unutulmuş bir kâğıt. Orhan'ın dizesi:\n\n\"%s\"" % POEM)
		"binder":
			if stage == 2 and role == 1:
				_mark("num")
				_show_doc("Arşiv giriş defteri (arka kapak)", "Arka kapakta kurşun kalemle bir numara: V-2144/K.\nBölüm 7'de öğrendiğin dosya numarası bu.")
			else:
				_show_doc("Arşiv giriş defteri", "Sayfaların kenarlarında üç sembol çizili: halka, çizgi, üçgen." + (" Son sayfalar silik." if role == 1 else ""))
		"phone":
			if phase == Phase.FAZ1:
				_toast("Hat sessiz. (Hat yalnızca gece açılır.) Önce Faz 1 görevlerini bitir.", 4.0)
			elif call_state == "idle" or (call_state == "waiting" and not picked[role]):
				_net_do("ev_pick", [role])
			else:
				_toast("Hat zaten açık. Konuşmak için F.", 3.0)
		"doc":
			if role == 1 and door_open:
				_flag("doc_read", true)
				_show_doc("GECE SERVİS — ÇİZELGE (eski sayfalar)", "• Mine — 17 Eylül — △ — Aysel/Nuray\n• Defne — 29 Ekim (Perşembe) — △ — Aysel/Nuray\n• Takvimde perşembe ve pazartesi geceleri işaretli.\n• Son satır: Sıla — △ — 14 Aralık\n\nAlp son satırı gördü. Sıla'ya söylemek istiyor.")
	_update_hud()


func _pull_back_panel() -> void:
	if not letter_read:
		var my := run_id
		_flag("letter_read", true)
		_beep("m")
		await get_tree().create_timer(1.3).timeout      # tahta devrilir, ardindaki kagitlar gorunur; sonra okunur
		var in_room: bool = player.position.distance_to(level.ROOM_C) < 6.0
		if my != run_id or role != 1 or modal != "" or in_cine or not in_room:
			return
	_show_doc("Dolabın arka tahtası — Not-1", "Arka tahta gevşekti. Ardında Sıla'nın dosya fotokopileri ve bir mektup:\n\n" + LETTER)


func _show_doc(title: String, body: String) -> void:
	doc_title.text = title
	doc_body.text = body
	_set_modal("doc")


## 9A, "Soylemeye Calis" (H1 Ortak kurallar; F H4): G basili tutulurken Alp'in sesi karsiya kum sesi olarak gider. En cok uc kez.
func _can_try() -> bool:
	return stage == 0 and call_state == "connected" and call_idx < CALL.size() and String(CALL[call_idx].get("gate", "")) == "tried" and tries < 3 and (role == 1 or not net)


func _try_begin() -> void:
	if _can_try() and try_t < 0.0:
		try_t = 0.0
		_net_do("ev_static", [3.0])


func _try_tick(dt: float) -> void:
	if try_t < 0.0:
		return
	try_t += dt
	if try_t >= 3.0 or not Input.is_physical_key_pressed(KEY_G):
		if try_t >= 0.6:                         # dokunup birakmak deneme sayilmaz
			_try_say()
		else:
			_net_do("ev_static", [0.0])
		try_t = -1.0


func _try_say() -> void:
	if _can_try():
		_net_do("ev_try", [])


func ev_static(a: Array) -> void:
	noise_until = Time.get_ticks_msec() / 1000.0 + float(a[0])
	if float(a[0]) > 0.0:
		sfx.stream = tones["static"]
		sfx.play()
	else:
		sfx.stop()


func ev_try(_a: Array) -> void:
	tries += 1
	tried = true
	noise_until = Time.get_ticks_msec() / 1000.0 + 0.8
	if role == 1 or not net:
		_toast("Hat kesti; söyleyemedin. (%d / 3)" % tries, 4.0)
	_update_hud()


func _press_button(i: int) -> void:
	var sym: String = PLATE[i]
	_beep(["l", "m", "r"][i])
	var b: Node3D = level.btn_nodes[i]
	var tw := create_tween()
	tw.tween_property(b, "position:z", 0.05, 0.08)
	tw.tween_property(b, "position:z", 0.075, 0.12)
	seq.append(sym)
	if seq.size() < 3:
		_toast("Basılan düğme: %d / 3" % seq.size(), 2.0)
		return
	attempts += 1
	var ok: bool = (seq == SOLUTION)
	seq = []
	if ok:
		_flag("first_try_ok", attempts == 1)
		_flag("attempts", attempts)
		_beep("ok")
		_flag("door_open", true)
		_toast("Tık. Dolap açıldı! İçinde eski çizelge sayfaları var (E ile oku).", 6.0)
	else:
		_flag("attempts", attempts)
		_beep("no")
		_toast("Dolap açılmıyor. Düğmeler başa döndü. (Deneme: %d)" % attempts, 4.0)


# ------------------------------------------------------------ telefon gorusmesi (Hikaye Hatti)
func ev_pick(a: Array) -> void:
	var r: int = int(a[0])
	picked[r] = true
	if r == role:
		_cine_call()
	var both: bool = picked[0] and picked[1]
	if call_state == "idle":
		call_state = "waiting"
	if both or (not net and picked[r] and not STAGES[stage].get("seamless", false)):
		call_state = "connected"
		call_t0 = Time.get_ticks_msec() / 1000.0
		_beep("ring")
		_ring(false)
	_update_hud()


func _call_text(i: int) -> String:
	var e: Dictionary = CALL[i]
	var t: String = e["t"]
	if e.get("sp", "") == "describe" and v_desc.size() == 3:
		return "%s Sol tarafta %s, ortada %s, sağda bir %s." % [t, WORD[v_desc[0]], WORD[v_desc[1]], WORD[v_desc[2]]]
	if e.get("sp", "") == "infer" and v_desc.size() == 3:
		return "O zaman sol %s, sağ %s." % [WORD[v_desc[0]], WORD[v_desc[2]]]
	if e.get("sp", "") == "tiles" and v_desc.size() == 2:
		return "Anahtar, %d karo içeride, tavandan %d karo aşağıda." % [int(v_desc[0]), int(v_desc[1])]
	return t


func _gate_ok(i: int) -> bool:
	var e: Dictionary = CALL[i]
	if not e.has("gate"):
		return true
	if _is_dyn():
		return bool(dflags.get(String(e["gate"]), false))
	return bool(get(e["gate"]))


func _speaker_ok(i: int) -> bool:
	return net == false or int(CALL[i]["s"]) == role


func _press_f() -> void:
	if call_state != "connected" or call_idx >= CALL.size():
		if call_state == "ended" and role == 0 and phase == Phase.HAT and not post and not STAGES[stage].get("seamless", false):
			_net_do("ev_finish", [])
		return
	if Time.get_ticks_msec() / 1000.0 < noise_until:
		return
	var i := call_idx
	if not _gate_ok(i) or not _speaker_ok(i):
		return
	if CALL[i].has("ask") and not dflags.has("ask%d" % i):       # secim cumleyi degistirmez (C2 6.1): yalnizca Alp'in ic sesi
		var ask: Array = CALL[i]["ask"]
		_scene_choice(String(ask[0]), ask[1], func(n: int):
			dflags["ask%d" % i] = n
			if ask.size() > 2 and String(ask[2][n]) != "":
				_toast(String(ask[2][n]), 6.0)
			_press_f())
		return
	if CALL[i].get("sp", "") == "describe" and v_desc.size() != 3:
		_set_modal("picker")
		return
	if CALL[i].get("sp", "") == "tiles" and v_desc.size() != 2:
		_set_modal("picker2")
		return
	if CALL[i].get("sp", "") == "infer" and v_desc.size() != 3:
		return
	_net_do("ev_call_say", [i, _call_text(i)])


func ev_call_say(a: Array) -> void:
	var i: int = int(a[0])
	if i != call_idx:
		return
	var e: Dictionary = CALL[i]
	call_log.append({"s": int(e["s"]), "t": String(a[1]), "time": Time.get_ticks_msec() / 1000.0 - call_t0})
	call_idx = i + 1
	sub_until = Time.get_ticks_msec() / 1000.0 + 7.0
	voice_stop()
	var vo := voice(NAMES[int(e["s"])], String(a[1]))
	sub_until += maxf(0.0, vo - 6.0)
	if portrait_man != null and is_instance_valid(portrait_man):      # portrede yalnizca karsi taraf konusurken dudak oynar
		if int(e["s"]) == 1 - role:
			portrait_man.speak(String(a[1]), vo if vo > 0.0 else CharScript.speech_secs(String(a[1]), 7.0))
		else:
			portrait_man.hush()
	_beep("ring" if false else "m")
	if e.get("noise", false):
		noise_until = Time.get_ticks_msec() / 1000.0 + 2.4
		sfx.stream = tones["static"]
		sfx.play()
	if e.has("fx"):
		_fx(String(e["fx"]))
	if call_idx >= CALL.size():
		call_state = "ended"
		if STAGES[stage].get("seamless", false):
			sub_until = Time.get_ticks_msec() / 1000.0 + 3.0
			_beep("no" if false else "step")
			if not net and role == 1:            # tek bilgisayar: once Sila'nin, sonra Alp'in ekrani
				_switch_role.call_deferred()
	_update_sub()
	_update_hud()


func _update_sub() -> void:
	var s := ""
	var from := maxi(0, call_log.size() - 2)
	for j in range(from, call_log.size()):
		var e: Dictionary = call_log[j]
		var col := "#8fb8ff" if int(e["s"]) == 0 else "#ffcf7a"
		var dim := "" if j == call_log.size() - 1 else "[color=#888888]"
		var dim_end := "" if j == call_log.size() - 1 else "[/color]"
		s += "%s[color=%s][b]%s:[/b][/color] %s%s\n" % [dim, col, NAMES[int(e["s"])], e["t"], dim_end]
	sub_label.text = s


func _sila_describe(d: Array) -> void:
	_net_do("ev_vdesc", [d])
	_flag("describe_correct", d == PLATE)
	_set_modal("")
	_net_do("ev_call_say", [call_idx, _call_text(call_idx)])


func _sila_tiles(cols: int, rows: int) -> void:
	_net_do("ev_vdesc", [[cols, rows]])
	_flag("describe_correct", cols == 11 and rows == 3)
	_set_modal("")
	_net_do("ev_call_say", [call_idx, _call_text(call_idx)])


func ev_vdesc(a: Array) -> void:
	v_desc = a[0]
	if stage == 1:
		describe_correct = (v_desc.size() == 2 and int(v_desc[0]) == 11 and int(v_desc[1]) == 3)
	else:
		describe_correct = (v_desc == PLATE)


func _on_chat(text: String) -> void:
	var t := text.strip_edges()
	chat_edit.text = ""
	if t != "":
		_net_do("ev_chat", [role, t])


func ev_chat(a: Array) -> void:
	chat_log.append({"from": int(a[0]), "text": String(a[1])})
	if modal == "chat":
		_render_chat()
	elif int(a[0]) != role:
		_beep("ring")
		_toast("Oyuncu kanalı: %s yazdı (T ile aç — oyun dışı mesaj)." % NAMES[int(a[0])], 3.5)


func _render_chat() -> void:
	var bb := ""
	for e in chat_log:
		bb += "[color=%s][b]%s (oyuncu):[/b][/color] %s\n" % ["#8fb8ff" if e["from"] == 0 else "#ffcf7a", NAMES[e["from"]], e["text"]]
	if chat_log.is_empty():
		bb = "[i]Henüz mesaj yok.[/i]"
	chat_body.text = bb


# ------------------------------------------------------------ telefon uygulamasi (P)
func _open_phone() -> void:
	_set_modal("phone")


func _render_phone() -> void:
	for c in phone_tabs.get_children():
		c.queue_free()
	phone_tabs.add_child(_btn("Mesajlar" if role == 1 else "Defter", func(): phone_tab = "msg"; _render_phone(), 160))
	phone_tabs.add_child(_btn("Çağrı kayıtları", func(): phone_tab = "log"; _render_phone(), 200))
	var bb := ""
	var at: int = ORDER.find(stage)
	if phone_tab == "msg" and role == 1 and at < 4:
		bb += "[b]Alp'ın Defteri[/b]\n\n" + ("" if not dflags.has("f_plan") else "• Resmî plan: zemin kat koridoru 24 m.\n") + "[i]Yeni mesaj yok.[/i]"
	elif phone_tab == "msg" and role == 1 and not _cond("s:mesaj") and at == 4:
		bb += "[b]Sıla[/b] (eski mesajlar)\n\n[color=#ffcf9a]Sıla:[/color] Yarın aynı saatte.\n[i]Son görülme: bir yıl önce (13 Aralık)[/i]"
	elif phone_tab == "msg" and role == 1:
		bb += "[b]Sıla[/b] (eski hesap, profil: boş çerçeve)\n[i]Son görülme: bir yıl önce (13 Aralık)[/i]\n\n"
		bb += "[color=#ffcf9a]Sıla:[/color] Beni gerçekten tanıdığını düşünüyorsan, sana anlattığım şeyleri hatırla. Hastanede her şey göründüğü gibi değil.\n[i]11 Kasım · 02.10[/i]\n\n"
		bb += "[right][color=#9fd0ff]Kimsin?[/color]\n[i]iletilmedi[/i][/right]\n"
		bb += "[right][color=#9fd0ff]Kırmızı çay?[/color]\n[i]yanıt yok[/i][/right]\n"
	elif phone_tab == "msg":
		bb += "[b]Defter (Sıla)[/b]\n\n"
		if at >= 8:
			bb += "• 16 Eylül, 19.00 — Mine çorbasını bitirmedi. Elleri üşüyordu.\n• 17 Eylül sabah — yatağı boş. Çarşaf yeni.\n• Mine — 17 Eylül — △\n"
		for d in defter:
			bb += "• " + String(d) + "\n"
	else:
		bb += "[b]Çağrı kayıtları[/b]\n\n"
		if role == 1 and at >= 4:
			bb += "[color=#ff9a9a]Sıla'nın numarası[/color] — Abone şu anda kullanılmamaktadır.\n\n"
		if call_log.is_empty():
			bb += "[i]Hat henüz kullanılmadı.[/i]"
		else:
			bb += "[b]" + ("TELEFON" if STAGES[stage].get("plain_call", false) else "HAT") + " · %s[/b] — görüşme dökümü (yeniden okuma)\n" % STAGES[stage]["hat"]
			for e in call_log:
				bb += "[color=%s][b]%s:[/b][/color] %s\n" % ["#8fb8ff" if e["s"] == 0 else "#ffcf7a", NAMES[e["s"]], e["t"]]
	phone_body.text = bb


# ------------------------------------------------------------ HUD
func _clock() -> String:
	if clock_txt != "":
		return clock_txt
	if scn.night:
		return "GECE"
	if post:                                       # arama bitti: Hat saati artik gecerli degil
		return String(STAGES[stage]["date"])
	return STAGES[stage]["day"] if phase == Phase.FAZ1 else STAGES[stage]["hat"]


func _check(v: bool) -> String:
	return "[x]" if v else "[ ]"


func _objective() -> String:
	var s := ""
	if scn.running != "":
		return "%s · %s\n%s" % [STAGES[stage]["title"], _role_name(), scn.obj]
	if phase == Phase.FAZ1:
		var c: Dictionary = chk[role]
		s = "%s\n%s%s\n" % [STAGES[stage]["title"], "" if _is_dyn() and ORDER.find(stage) < 8 else "FAZ 1 · İletişim kapalı · ", _role_name()]
		for t in STAGES[stage]["tasks"][role]:
			s += "%s %s\n" % [_check(c[t[0]]), t[1]]
		if stage == 0 and role == 0:
			s += arsiv.text()
		if STAGES[stage].get("seamless", false):
			return s + ("" if _ready_role(1 - role) or net or not _ready_role(role) else "\nR: diğer role geç.")
		if net:
			s += "Eş (%s): %s\n" % [NAMES[1 - role], "hazır" if _ready_role(1 - role) else "çalışıyor"]
		if _ready_role(0) and _ready_role(1):
			if bool(STAGES[stage].get("no_hat", false)):
				s += "\nİKİ ROL DE HAZIR — ENTER: bölümü bitir"
			elif STAGES[stage].get("plain_call", false):
				s += "\nİKİ ROL DE HAZIR — ENTER: %s telefon görüşmesi" % STAGES[stage]["hat"]
			else:
				s += "\nİKİ ROL DE HAZIR — ENTER: %s Hat'a geç" % STAGES[stage]["hat"]
		elif _ready_role(role):
			s += "\nHazırsın. " + ("Eşini bekle." if net else "R: diğer role geç.")
	elif phase == Phase.HAT:
		s = "%s · %s\n" % ["TELEFON" if STAGES[stage].get("plain_call", false) else "HAT", _role_name()]
		if post:
			if _post_tasks(0).is_empty() and _post_tasks(1).is_empty():
				return s + "ENTER: bölümü bitir."
			s = "%s\n%s\n" % [STAGES[stage]["title"], _role_name()]
			for t in _post_tasks(role):
				s += "%s %s\n" % [_check(chk[role][t[0]]), t[1]]
			if _ready_post(0) and _ready_post(1):
				return s + "\nENTER: bölümü bitir."
			return s + ("\nM: mekân · E: etkileşim" if not _ready_post(role) else "\nEşini bekle." if net else "\nR: diğer role geç.")
		match call_state:
			"idle", "waiting":
				if picked[role]:
					s += "Ahize kalktı. Eşinin açmasını bekle." if net else "Ahize kalktı. R: diğer role geç."
				elif _mobile(role):
					s += "Telefonun çalıyor: \"Sıla.\" (E: aç)"
				elif _is_dyn() and role == 1 and _year(1) == "YIL 1":
					s += "Hat Noktası'na git: kesik kablo ve boş priz (E)."
				else:
					s += "Telefona git (E), ahizeyi kaldır."
			"connected":
				if call_idx < CALL.size():
					var e: Dictionary = CALL[call_idx]
					if not _gate_ok(call_idx):
						s += String(STAGES[stage]["gates"].get(call_idx, "Gerekli eylemi yap (E).")) if role == int(CALL[call_idx].get("gr", 1)) else "Eşini bekle…" if net else "%s'nin eylemi gerekli (R)." % NAMES[int(CALL[call_idx].get("gr", 1))]
					elif int(e["s"]) == role or not net:
						s += "Konuşma sırası: %s. F ile söyle." % NAMES[int(e["s"])]
					else:
						s += "%s konuşacak…" % NAMES[int(e["s"])]
			"ended":
				if STAGES[stage].get("seamless", false):
					return ""
				s += "Görüşme bitti. " + ("F: Defter'e işle." if role == 0 else "Sıla'nın Defter'e işlemesini bekle." if net else "R: Sıla'ya geç, F: Defter'e işle.")
	if inv.has("anahtarlik") or dflags.has("inv:anahtarlik"):
		s += "\nÜzerinde: üçgen plaketli anahtarlık" if role == 1 and _year(1) == "YIL 1" else ""
	return s


func _update_hud() -> void:
	if obj_label == null:
		return
	_dyn_refresh()
	obj_label.text = _objective()
	role_label.text = "%s · %s · %s" % [Tr.upper(_role_name()), _year(role), _clock()]
	role_label.add_theme_color_override("font_color", Color(0.55, 0.75, 1.0) if role == 0 else Color(1.0, 0.8, 0.45))
	call_panel.visible = (call_state == "connected" or call_state == "ended") and phase == Phase.HAT and not post and scn.running == ""
	call_names.text = "Sıla ↔ Alp"
	call_title.text = "☎ TELEFON" if STAGES[stage].get("plain_call", false) else "☎ HİKÂYE HATTI"
	player.no_move = scn.hold
	channel_label.text = "F: Hat'ta konuş (karakterler)  ·  P: Telefon  ·  " + ("T: oyuncu kanalı (oyun dışı)  ·  " if net else "R: rol değiştir (test)  ·  ") + "E: etkileşim"


func _process(_delta: float) -> void:
	if link_label != null:
		_link_watch()
	var now := Time.get_ticks_msec() / 1000.0
	if call_panel != null and call_panel.visible:
		var noisy := now < noise_until
		var dur := int(now - call_t0)
		call_status.text = ("HAT PARAZİTİ (kum sesi)" if noisy else "Bağlı") + " · %02d:%02d" % [dur / 60, dur % 60]
		call_status.add_theme_color_override("font_color", Color(1, 0.6, 0.5) if noisy else Color(0.6, 0.95, 0.8))
	if sub_label != null and sub_until > 0.0 and now > sub_until:
		sub_label.text = ""
		sub_until = 0.0
	if ringing_on and not ringer.playing and not ring3.playing:
		var near: Array = dyn.phone_nodes.filter(func(b): return b.global_position.distance_to(player.global_position) < 25.0) if _is_dyn() else []
		if near.is_empty():
			ringer.stream = tones["ringing"]
			ringer.play()
		else:
			ring3.stream = tones["ringing"]
			ring3.global_position = (near[0] as Node3D).global_position + Vector3(0, 0.15, 0)
			ring3.play()
	player.cam.far = 31.0 if dyn.outside(player.position) else 400.0
	_try_tick(_delta)
	if phase != Phase.FAZ1 and phase != Phase.HAT:
		return
	if player.no_move != scn.hold:
		player.no_move = scn.hold
	if _is_dyn() and scn.running == "" and modal == "" and not in_cine:
		_autos()
	if modal != "" or in_cine:
		prompt_label.text = ""
		return
	var tid: String = player.get_target_id()
	if scn.running != "":
		prompt_label.text = "E — " + scn.acts[tid.substr(5)]["text"] if tid.begins_with("sact:") and scn.acts.has(tid.substr(5)) else "E: geç" if scn.skippable else ""
		return
	var t := _prompt_for(tid)
	if t == "" and _can_answer():
		t = "E — Telefonu aç"
	if t == "" and phase == Phase.HAT:
		t = _f_prompt()
	prompt_label.text = t


## "autos": rol bir yere varinca kendiliginden baslayan sahneler
func _autos() -> void:
	for a in STAGES[stage].get("autos", []):
		var ref := String(a["ref"])
		if int(a.get("role", role)) != role or dflags.has("s:" + ref) or not _spot_visible(a):
			continue
		var d: Vector3 = player.position - dyn.origin_of(String(a["loc"]))
		if absf(d.x) > 18.0:
			continue
		if a.has("near") and Vector2(d.x - float(a["near"][0]), d.z - float(a["near"][1])).length() > float(a["near"][2]):
			continue
		scn.start(ref)
		return


func _scene_done(id: String, sc: Dictionary) -> void:
	hold_off()
	_net_do("ev_dflag", ["s:" + id, true])
	if sc.has("flag"):
		_net_do("ev_dflag", [String(sc["flag"]), true])
	if sc.has("mark"):
		_mark(String(sc["mark"]))
	_update_hud()
	if STAGES[stage].get("seamless", false) and call_state == "ended":
		if not net and role == 0:
			_switch_role()
		if _cond("s:gel") and _cond("s:dusus"):
			_net_do("ev_finish", [])


func hold_off() -> void:
	scn.hold = false
	player.no_move = false


func _scene_choice(q: String, opts: Array, cb: Callable) -> void:
	choice_title.text = _role_name()
	choice_q.text = q
	for c in choice_box.get_children():
		c.queue_free()
	choice_edit.visible = false
	for n in range(opts.size()):
		choice_box.add_child(_btn(String(opts[n]), func(): _set_modal(""); cb.call(n), 740))
	_set_modal("choice")


func _f_prompt() -> String:
	if call_state == "connected" and call_idx < CALL.size():
		var i := call_idx
		if Time.get_ticks_msec() / 1000.0 < noise_until:
			return "[hat parazit]"
		if _gate_ok(i) and (not net or int(CALL[i]["s"]) == role):
			return "F — %s: «%s»" % [NAMES[int(CALL[i]["s"])], _call_text(i)]
	if _can_try():
		return "G (basılı tut) — Son satırı söylemeye çalış (%d / 3)" % tries
	elif call_state == "ended" and role == 0 and not STAGES[stage].get("seamless", false) and not post:
		return "F — Defter'e işle: \"%s\"" % STAGES[stage]["defter"]
	return ""


func _prompt_for(id: String) -> String:
	var di := _dyn_id(id)
	if di >= 0:
		return ("E — " + Tr.title(String(STAGES[stage]["spots"][di]["t"]))) if _is_dyn() and di < STAGES[stage]["spots"].size() else ""
	if stage > 0 and id in ["label", "btn_0", "btn_1", "btn_2", "note", "doc"]:
		return ""
	match id:
		"clock":
			return "" if stage != 1 else ("E — Saatin arkasına bak" if role == 0 else "E — Panonun arkasına bak")
		"tiles":
			return "E — Karoları say" if stage == 1 else ""
		"tile_below":
			return ("E — Karoyu it" if role == 1 else "E — Karoyu incele") if stage == 1 else ""
		"door214":
			return "E — 214 numaralı kapı"
		"door214_out":
			return "E — Odadan çık"
		"back_panel":
			return ("E — Mektubu oku" if letter_read else "E — Arka tahtayı çek") if role == 1 else ""
		"listen":
			return "E — Kapı aralığından dinle" if (stage == 2 and role == 0) else ""
		"drawer":
			return "E — İndeks çekmecesini incele" if stage == 2 else ""
		"card_0417", "card_0471":
			return "E — Kartı aç" if (stage == 2 and role == 1) else ""
		"label":
			return "E — Etiketi oku"
		"btn_0", "btn_1", "btn_2":
			if phase == Phase.HAT and role == 1 and not door_open:
				return "E — Düğmeye bas"
			return "E — Plakayı incele"
		"note":
			return "E — Kâğıdı al" if role == 1 else ""
		"binder":
			return "E — Defteri aç"
		"phone":
			if _is_dyn() and role == 1 and _year(1) == "YIL 1":
				return "E — Prize dokun (Hat)" if phase == Phase.HAT else "E — Kesik kablo"
			return "E — Ahizeyi kaldır" + ("" if STAGES[stage].get("plain_call", false) else " (Hat)") if phase == Phase.HAT else "E — Telefon"
		"doc":
			return "E — Çizelgeyi oku" if (role == 1 and door_open) else ""
	return ""


# ------------------------------------------------------------ dis kamera (sinematik)
func _new_man(r: int) -> Node3D:
	return CharScript.new()


func _cine_begin(label_text: String) -> void:
	in_cine = true
	player.active = false
	for b in bars:
		b.visible = true
	cine_mark.visible = true
	cine_mark.text = "E: atla" + (" · " + label_text if label_text != "" else "")
	hud_root.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	cam_ext.make_current()


func _cine_end() -> void:
	in_cine = false
	for b in bars:
		b.visible = false
	cine_mark.visible = false
	for m in mans:
		m.visible = false
		m.walking = false
		m.phone_pose = false
	level.lift_handset(false)
	player.cam.make_current()
	_update_mouse()


func _cine_open() -> void:
	if _is_dyn():
		_flash()
		_toast("Sen %s'sın (%s). %s" % [NAMES[role], "Yıl 0" if _year(role) == "YIL 0" else "Yıl 1", STAGES[stage]["intro"][role]], 9.0)
		return
	# Amac: oyuncuya KIM oldugunu ve nerede oldugunu goster (acilis, kurucu plan). Birinci sahis keşfe gecer.
	var my := run_id
	var man: Node3D = mans[role]
	var start := Vector3(0, 0.0, 9.5)
	var stop := Vector3(0, 0.0, 7.6)
	man.position = start
	man.rotation_degrees.y = 0
	man.visible = true
	man.walking = true
	_cine_begin("Açılış")
	cam_ext.position = Vector3(1.2, 1.5, 11.0)
	cam_ext.look_at(start + Vector3(0, 1.1, 0))
	var tw := create_tween().set_parallel(true)
	tw.tween_property(man, "position", stop, 3.4)
	tw.tween_property(cam_ext, "position", Vector3(0.9, 1.3, 9.0), 3.4)
	var t := 0.0
	while t < 3.5 and in_cine and my == run_id:
		cam_ext.look_at(man.position + Vector3(0, 1.1, 0))
		await get_tree().process_frame
		t += get_process_delta_time()
	if my != run_id:
		return
	tw.kill()
	saved_pos[role] = Vector3(0, 0.02, 7.6)
	player.position = saved_pos[role]
	_cine_end()
	_toast("Sen %s'sın (%s). %s" % [NAMES[role], "Yıl 0" if role == 0 else "Yıl 1", STAGES[stage]["intro"][role]], 7.0)


func _cine_call() -> void:
	if _is_dyn() or (stage == 0 and role == 0):
		if not STAGES[stage].get("seamless", false):
			_beep("ring")
			_flash()
		return
	# Amac: ahizeyi kaldirma/baglanma duygusu; karakterin durusu ve ekspresyonu tek anda okunur. Kisa (3 sn).
	var my := run_id
	var man: Node3D = mans[role]
	man.position = Vector3(3.0, 0.0, -11.1)      # telefonun yaninda, yuzu kameraya donuk
	man.rotation_degrees.y = 158
	man.visible = true
	man.walking = false
	man.phone_pose = true
	_beep("ring")
	_cine_begin("Hat")
	if CharScript.has_model(role):
		man.snap_pose()      # kordon, poz oturduktan sonraki ahizeye baglanir
		level.lift_handset(true, man.cord_point())
	cam_ext.position = Vector3(1.4, 1.55, -8.6)
	cam_ext.look_at(man.position + Vector3(0, 1.5, 0))
	var tw := create_tween()
	tw.tween_property(cam_ext, "position", Vector3(2.0, 1.65, -9.7), 3.0)
	var t := 0.0
	while t < 3.1 and in_cine and my == run_id:
		cam_ext.look_at(man.position + Vector3(0, 1.55, 0))
		await get_tree().process_frame
		t += get_process_delta_time()
	tw.kill()
	if my != run_id:
		return
	_cine_end()


func ev_finish(_a: Array) -> void:
	if _is_dyn() and phase == Phase.HAT and not post and _has_after():
		post = true
		_toast("Bölümün devamı: listedeki adımlar (M: mekân, E: etkileşim).", 6.0)
		var d0: Dictionary = STAGES[stage]
		if String(d0["defter_log"]) != "" and not (d0["defter_log"] in defter):
			defter.append(d0["defter_log"])
		_dyn_refresh()
		_update_hud()
		return
	if _is_dyn() and bool(STAGES[stage].get("final_next", false)):
		_play_fall_then_final()
		return
	phase = Phase.END
	var elapsed: float = Time.get_ticks_msec() / 1000.0 - t_start
	var mins: int = int(elapsed) / 60
	var secs: int = int(elapsed) % 60
	var st: Dictionary = STAGES[stage]
	if String(st["defter_log"]) != "" and not (st["defter_log"] in defter):
		defter.append(st["defter_log"])
	var s: String = "%s\n\n" % st["title"] + String(st["end"]) + "\n\n— TEST ÖZETİ —\n"
	s += "Mod: %s\n" % ("Çevrim içi iki oyuncu" if net else "Tek bilgisayar / rol değiştirme")
	s += "Süre: %02d:%02d\n" % [mins, secs]
	if stage < 3:
		if stage != 1:
			s += "Toplam deneme: %d   İlk deneme doğru muydu: %s\n" % [attempts, "evet" if first_try_ok else "hayır"]
		if stage != 2:
			s += "Sıla'nın tarifi doğru muydu: %s" % ("evet" if describe_correct else "hayır / eksik")
	end_body.text = s
	next_btn.visible = _next_of(stage) >= 0
	next_btn.text = "Sonraki → %s" % (STAGES[_next_of(stage)]["title"] if _next_of(stage) >= 0 else "")
	call_panel.visible = false
	_set_modal("end")
	_beep("ok")


# ------------------------------------------------------------ Bolum 10+ motoru (veri tablosundan)
func ev_dflag(a: Array) -> void:
	dflags[String(a[0])] = a[1]
	_dyn_refresh()
	_update_hud()


func _has_after() -> bool:
	return STAGES[stage].has("post")


func _spot_visible(sp: Dictionary) -> bool:
	var r := int(sp.get("role", -1))
	if r != -1 and r != role:
		return false
	match String(sp.get("ph", "any")):
		"hat":
			return phase == Phase.HAT
		"after":
			return phase == Phase.HAT and post and _all(sp.get("if", []))
		"day":
			return phase == Phase.FAZ1 and _all(sp.get("if", []))
		"end":
			return call_state == "ended" and _all(sp.get("if", []))
	return _all(sp.get("if", []))


func _dyn_refresh() -> void:
	if dyn == null or stage >= STAGES.size() or not _is_dyn():
		return
	var spots: Array = STAGES[stage].get("spots", [])
	if dyn.spot_nodes.size() != spots.size() or chk.size() != 2:
		return
	for i in range(spots.size()):
		dyn.set_visible_spot(i, scn.running == "" and _spot_visible(spots[i]) and phase != Phase.MENU and phase != Phase.END)
		var m := String(spots[i].get("mark", ""))
		dyn.set_done(i, m != "" and bool(chk[role].get(m, false)))
	dyn.refresh_set(STAGES[stage]["id"], role, _all)
	dyn.set_nodes["efsane"].visible = _year(role) == "YIL 0"       # Yil 1'de cikarilmis (C3 15.1)
	dyn.set_safe(_cond("f_kasa") or STAGES[stage]["id"] == "19", _cond("f_cekmece"))
	if scn.running == "":
		for id in dyn.actors:
			var post_at: Array = []
			if phase != Phase.MENU and phase != Phase.END and _spot_visible(dyn.actors[id]["d"]):
				for q in dyn.actors[id]["d"]["posts"]:
					if q.size() < 6 or _all(q[5]):
						post_at = q
						break
			if not post_at.is_empty():
				dyn.post_actor(id, post_at)
			dyn.show_actor(id, not post_at.is_empty())


func _open_locs() -> void:
	for c in locs_box.get_children():
		c.queue_free()
	for loc in _loc_list():
		locs_box.add_child(_btn(dyn.loc_name(loc), func(): _goto_loc(loc), 480))
	_set_modal("locs")


## Rolun gidebilecegi yerler. "locs" rol basina ayri liste olabilir.
func _loc_list() -> Array:
	var src: Array = STAGES[stage].get("locs", [])
	var list: Array = (src[role] if not src.is_empty() and src[0] is Array else src).duplicate()
	if phase == Phase.HAT:
		var hl: String = STAGES[stage].get("hatloc", ["kose", "kose"])[role]
		if not (hl in list):
			list.append(hl)
	return list


## "lock": {yer: [kosullar, neden gidilemedigi]}
func _loc_locked(loc: String) -> String:
	var k: Array = STAGES[stage].get("lock", {}).get(loc, [])
	return "" if k.is_empty() or _all(k[0]) else String(k[1])


func _goto_loc(loc: String) -> void:
	_set_modal("")
	if not (loc in _loc_list()):
		return
	if _loc_locked(loc) != "":
		_toast(_loc_locked(loc), 4.0)
		return
	_teleport(dyn.spawn(loc), 0.0)
	_toast(dyn.loc_name(loc), 2.5)          # yer adi odada asili durmaz, varista gorunur


func _dyn_done(i: int) -> void:
	var sp: Dictionary = STAGES[stage]["spots"][i]
	var m := String(sp.get("mark", ""))
	if m != "" and chk[role].has(m):
		_mark(m)
	var f := String(sp.get("flag", ""))
	if f != "":
		_net_do("ev_dflag", [f, true])


func _dyn_interact(i: int) -> void:
	var sp: Dictionary = STAGES[stage]["spots"][i]
	if not _spot_visible(sp):
		return
	if not _all(sp.get("need", [])):
		_toast(String(sp.get("needm", "Henüz değil.")), 4.0)
		return
	match String(sp.get("kind", "doc")):
		"scene":
			if not dflags.has("s:" + String(sp["ref"])) or bool(sp.get("again", false)):
				scn.start(String(sp["ref"]))
		"choice":
			_open_choice(i)
		"seq":
			_dyn_seq(i)
		"code":
			_open_code(i)
		_:
			if sp.has("doc"):
				_show_doc(String(sp.get("title", sp["t"])), String(sp["doc"]))
			else:
				_toast(String(sp["t"]), 3.0)
			_dyn_done(i)
	_update_hud()


func _open_choice(i: int) -> void:
	var sp: Dictionary = STAGES[stage]["spots"][i]
	var cfg: Dictionary = STAGES[stage]["choices"][sp["ref"]]
	choice_title.text = String(sp["t"])
	choice_q.text = String(cfg["q"])
	for c in choice_box.get_children():
		c.queue_free()
	choice_edit.visible = false
	var opts: Array = cfg["opts"]
	for n in range(opts.size()):
		choice_box.add_child(_btn(String(opts[n]), func(): _choice_pick(i, n), 740))
	_set_modal("choice")


func _choice_pick(i: int, n: int) -> void:
	var sp: Dictionary = STAGES[stage]["spots"][i]
	var cfg: Dictionary = STAGES[stage]["choices"][sp["ref"]]
	var ok := int(cfg["ok"])
	_set_modal("")
	if ok == -1 or n == ok:
		_beep("ok")
		_net_do("ev_dflag", [cfg["flag"], true])
		_dyn_done(i)
		if cfg.has("scene"):               # dogru yanittan sonra canli konusma
			scn.start(String(cfg["scene"]))
		else:
			_show_doc(String(sp["t"]), String(cfg["okmsg"]))
	else:
		_beep("no")
		_toast(String(cfg["badmsg"]), 6.0)
	_update_hud()


func _open_code(i: int) -> void:
	var sp: Dictionary = STAGES[stage]["spots"][i]
	var cfg: Dictionary = STAGES[stage]["codes"][sp["ref"]]
	choice_title.text = String(sp["t"])
	choice_q.text = String(cfg.get("q", "%d haneli kombinasyonu gir (ör. 12-03-09 → 120309)." % int(cfg["n"])))
	for c in choice_box.get_children():
		c.queue_free()
	choice_edit.text = ""
	choice_edit.placeholder_text = "Kombinasyon"
	choice_edit.visible = true
	choice_box.add_child(_btn("Dene", func(): _code_submit(i, choice_edit.text), 300))
	_set_modal("choice")
	choice_edit.grab_focus()


func _code_submit(i: int, txt: String) -> void:
	var sp: Dictionary = STAGES[stage]["spots"][i]
	var cfg: Dictionary = STAGES[stage]["codes"][sp["ref"]]
	var ok: bool = txt.strip_edges().replace("-", "") == String(cfg["sol"])
	_set_modal("")
	choice_edit.visible = false
	if ok:
		_beep("ok")
		_net_do("ev_dflag", [cfg["flag"], true])
		_dyn_done(i)
		_toast(String(cfg["okmsg"]), 6.0)
	else:
		_beep("no")
		_toast(String(cfg["badmsg"]), 6.0)
	_update_hud()


func _dyn_seq(i: int) -> void:
	var spots: Array = STAGES[stage]["spots"]
	var sp: Dictionary = spots[i]
	var ref := String(sp["ref"])
	var cfg: Dictionary = STAGES[stage]["seqs"][ref]
	if bool(dflags.get(String(cfg["flag"]), false)):
		_toast("Kapı zaten açık.", 2.5)
		return
	var n := 0
	for j in range(i):
		if String(spots[j].get("kind", "")) == "seq" and String(spots[j].get("ref", "")) == ref:
			n += 1
	var arr: Array = dseq.get(ref, [])
	arr.append(n)
	dseq[ref] = arr
	sfx.stream = _tone(float(cfg["tones"][n]), 0.3)
	sfx.play()
	var sol: Array = cfg["sol"]
	if arr.size() < sol.size():
		_toast("%s (%d / %d)" % [cfg["names"][n], arr.size(), sol.size()], 2.0)
		return
	dseq[ref] = []
	var ok := true
	for k in range(sol.size()):
		if int(arr[k]) != int(sol[k]):
			ok = false
	if ok:
		_beep("ok")
		_net_do("ev_dflag", [cfg["flag"], true])
		_dyn_done(i)
		_toast(String(cfg["okmsg"]), 6.0)
	else:
		_beep("no")
		_toast(String(cfg["badmsg"]), 4.0)


# ------------------------------------------------------------ Final
## Kapali panel saydam baslar; 0'a inince panel kapanir.
func _fade(c: Color, target_a: float, secs: float) -> void:
	var tp := trans_panel as ColorRect
	tp.color = c
	trans_label.text = ""
	if not tp.visible:
		tp.modulate.a = 0.0
		tp.visible = true
	var tw := create_tween()
	tw.tween_property(tp, "modulate:a", target_a, secs)
	await tw.finished
	if target_a <= 0.0 and tp.modulate.a < 0.01:
		tp.visible = modal == "trans"
		tp.modulate.a = 1.0


# ------------------------------------------------------------ 20.4: Alp'in dususu
var blur: ColorRect
var fall_phone: Node3D


func _reset_body() -> void:
	player.slow = 1.0
	hold_off()
	player.head.position = Vector3(0, 1.6, 0)
	player.head.rotation = Vector3.ZERO
	if blur != null:
		blur.visible = false
	if fall_phone != null:
		fall_phone.queue_free()
		fall_phone = null
	trans_panel.modulate.a = 1.0
	trans_panel.visible = modal == "trans"
	amb.volume_db = -16.0
	_ring(false)
	if fsub != null:
		fsub.text = ""


func _set_blur(v: float) -> void:
	if blur == null:
		blur = ColorRect.new()
		blur.set_anchors_preset(Control.PRESET_FULL_RECT)
		blur.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var sh := Shader.new()
		sh.code = "shader_type canvas_item; uniform sampler2D scr : hint_screen_texture, filter_linear_mipmap; uniform float amt = 0.0; void fragment() { float e = distance(SCREEN_UV, vec2(0.5)); COLOR = vec4(textureLod(scr, SCREEN_UV, amt * (0.35 + e)).rgb * (1.0 - 0.10 * amt * e), 1.0); }"
		var sm := ShaderMaterial.new()
		sm.shader = sh
		blur.material = sm
		ui.add_child(blur)
		ui.move_child(blur, 0)
	blur.visible = v > 0.0
	(blur.material as ShaderMaterial).set_shader_parameter("amt", v)


## Siddet yok, dusme sesi yok: bir adim atilamaz, diz cokulur, yan yatilir; telefon tasin yanina kayar, isigi soner.
## Son soz "...Uc.": telefonun ekrani karardiktan sonra, goruntu kararmadan once (C4 20.4).
func _fall() -> void:
	var my := run_id
	var k: float = 0.08 if scn.bot else 1.0
	var o: Vector3 = dyn.origin_of("mezarlik")
	var stone := o + Vector3(dyn.stone_x(17), 0.0, -4.5)
	player.slow = 0.10                               # bir adim atmaya calisir; ayaklari yurumuyor
	scn.obj = "Bir adım at."
	_update_hud()
	if scn.bot:
		scn._go_bot([], [player.position.x - o.x, player.position.z - o.z + 1.0])
	await get_tree().create_timer(4.0 * maxf(k, 0.4)).timeout
	if my != run_id:
		return
	scn.nav = []
	scn._bot_release()
	scn.obj = ""
	scn.hold = true
	_update_hud()
	_amb("breath")                                   # butun sesler uzaklasir, yalnizca kendi nefesi
	amb.volume_db = -8.0
	var tw := create_tween()
	tw.tween_method(_set_blur, 0.0, 2.2, 3.0 * k)
	await tw.finished
	if my != run_id:
		return
	# mezarin yanina diz coker
	var beside := stone + Vector3(0.75, 0.02, 0.55)
	var d: Vector3 = stone + Vector3(0, 0.3, 0) - (beside + Vector3(0, 0.95, 0))
	var kneel := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE)
	kneel.tween_property(player, "position", beside, 3.2 * k)
	kneel.tween_property(player.head, "position:y", 0.95, 3.2 * k)
	kneel.tween_property(player, "rotation:y", lerp_angle(player.rotation.y, atan2(-d.x, -d.z), 1.0), 3.2 * k)
	kneel.tween_property(player.head, "rotation:x", -0.5, 3.2 * k)
	kneel.tween_method(_set_blur, 2.2, 3.0, 3.2 * k)
	await kneel.finished
	await get_tree().create_timer(1.4 * k).timeout
	if my != run_id:
		return
	# telefon elinden kayar, tasin yaninda aydinlik kalir
	fall_phone = Node3D.new()
	dyn.add_child(fall_phone)
	fall_phone.position = stone + Vector3(0.42, 0.45, 0.30)
	fall_phone.rotation_degrees = Vector3(-25, 20, 0)
	var fp: Node3D = dyn.model("alp_telefon")
	fp.position.y = -0.006
	fall_phone.add_child(fp)
	var scr := fp.find_child("Ekran", true, false) as MeshInstance3D
	scr.material_override = dyn._mat(Color(0.75, 0.88, 1.0), 2.4)
	var glow := OmniLight3D.new()
	glow.light_color = Color(0.75, 0.88, 1.0)
	glow.omni_range = 1.6
	glow.light_energy = 0.7
	glow.position.y = 0.15
	fall_phone.add_child(glow)
	var lie := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE)
	lie.tween_property(fall_phone, "position:y", 0.012, 0.9 * k)
	lie.tween_property(fall_phone, "rotation_degrees", Vector3(0, 35, 0), 0.9 * k)
	lie.tween_property(player.head, "position:y", 0.20, 3.6 * k)
	lie.tween_property(player.head, "rotation:z", deg_to_rad(78.0), 3.6 * k)
	lie.tween_property(player.head, "rotation:x", -0.08, 3.6 * k)
	await lie.finished
	await get_tree().create_timer(2.0 * k).timeout
	if my != run_id:
		return
	var off := create_tween().set_parallel(true)
	off.tween_property(glow, "light_energy", 0.0, 1.2 * k)
	off.tween_property(scr.material_override, "emission_energy_multiplier", 0.0, 1.2 * k)
	off.tween_property(scr.material_override, "albedo_color", Color(0.02, 0.02, 0.03), 1.2 * k)
	await off.finished
	await get_tree().create_timer(1.6 * k).timeout
	if my != run_id:
		return
	scn.said.append(["Alp", "(kısık) …Üç."])
	_sub_show("Alp", "(kısık) …Üç.")
	if shots_dir != "":
		await _shot("20_son_soz")
	await get_tree().create_timer(3.0 * k).timeout
	if my != run_id:
		return
	fsub.text = ""
	await get_tree().create_timer(1.0 * k).timeout
	if my != run_id:
		return
	await _fade(Color.BLACK, 1.0, 3.0 * k)
	amb.stop()


func _play_fall_then_final() -> void:
	phase = Phase.END
	trans_panel.modulate.a = 1.0
	_start(FINAL_IDX)


var fsub: RichTextLabel
var final_men: Dictionary = {}     # konusan ad -> figur (Final'de kadrajda olmali)
var final_log: Array = []          # [olay, konusma/hareket sirasi] testler icin


func _sub(who: String, text: String, secs: float) -> void:
	_sub_show(who, text)
	var vo := voice(who, text)
	secs = maxf(secs, vo + 0.35)
	if final_men.has(who) and is_instance_valid(final_men[who]):
		final_men[who].speak(text, vo if vo > 0.0 else CharScript.speech_secs(text, secs))
	await get_tree().create_timer(secs).timeout


## Seslendirme: assets/voice/<ad>.ogg ya da .wav varsa calar ve suresini verir; yoksa 0 (oyun su an sessizdir, yazi ve dudak hareketi vardir).
## Dosya adlari: SESLENDIRME_LISTESI.csv (tools/make_voice_list.py).
static func voice_id(who: String, text: String) -> String:
	return ("%s|%s" % [who, text]).md5_text().left(12)


func voice(who: String, text: String) -> float:
	for ext in ["ogg", "wav"]:
		var path := "res://assets/voice/%s.%s" % [voice_id(who, text), ext]
		if ResourceLoader.exists(path):
			if voice_player == null:
				voice_player = AudioStreamPlayer.new()
				voice_player.volume_db = -3.0
				add_child(voice_player)
			voice_player.stream = load(path)
			voice_player.play()
			return voice_player.stream.get_length()
	return 0.0


func voice_stop() -> void:
	if voice_player != null:
		voice_player.stop()


func _sub_show(who: String, text: String) -> void:
	if portrait_man != null and is_instance_valid(portrait_man):      # cagridaki portre: ayni kaynak notu
		portrait_man.mood = CharScript.mood_of(text) if who == ["Sıla", "Alp"][1 - role] else ""
	if fsub == null:
		fsub = RichTextLabel.new()
		fsub.bbcode_enabled = true
		fsub.fit_content = true
		fsub.scroll_active = false
		fsub.mouse_filter = Control.MOUSE_FILTER_IGNORE
		fsub.add_theme_font_size_override("normal_font_size", 26)
		fsub.add_theme_font_size_override("bold_font_size", 26)
		fsub.add_theme_color_override("default_color", Color(1, 0.97, 0.88))
		fsub.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
		fsub.offset_left = 120.0
		fsub.offset_right = -120.0
		fsub.offset_top = -150.0
		fsub.offset_bottom = -80.0
		ui.add_child(fsub)
	fsub.text = "[center][b]%s:[/b] %s[/center]" % [who, text] if who != "" else "[center]%s[/center]" % text
	fsub.offset_top = -150.0 if in_cine else -240.0        # oyun sirasinda bilgi satirinin ustunde durur
	fsub.offset_bottom = fsub.offset_top + 70.0


func _fm(id: String) -> Node3D:
	var man := CharScript.new()
	level.add_child(man)
	man.setup(CharScript.id_of(id))
	man.visible = false
	return man


## Figuru yolun ucuna yurutur (sinema).
func _fwalk(man: Node3D, pts: Array, speed: float) -> void:
	var my := run_id
	man.walking = true
	man.ground_speed = speed
	for p in pts:
		while run_id == my:
			var d: Vector3 = p - man.position
			d.y = 0.0
			var st: float = speed * get_process_delta_time()
			if d.length() <= st:
				man.position = Vector3(p.x, 0.0, p.z)
				break
			man.position += d.normalized() * st
			man.rotation.y = lerp_angle(man.rotation.y, atan2(-d.x, -d.z), minf(1.0, get_process_delta_time() * 6.0))
			await get_tree().process_frame
	man.walking = false


func _fturn(man: Node3D, at: Vector3, secs: float) -> void:
	var d: Vector3 = at - man.position
	var from: float = man.rotation.y
	var tw := create_tween()
	tw.tween_method(func(t: float): man.rotation.y = lerp_angle(from, atan2(-d.x, -d.z), t), 0.0, 1.0, secs)
	await tw.finished


func _final_end(my: int, nodes: Array) -> bool:
	if my == run_id:
		return false
	for n in nodes:
		n.queue_free()
	final_men = {}
	return true


## C4 F.1-F.3. Yazi, mekan adi, aciklama yok; kontrol yok.
func _play_final() -> void:
	var my := run_id
	phase = Phase.END
	final_log = []
	_cine_begin("")
	cine_mark.visible = false
	hud_root.visible = false
	sub_until = 0.0
	sub_label.text = ""
	(trans_panel as ColorRect).color = Color.BLACK
	trans_label.text = ""
	trans_panel.modulate.a = 1.0
	trans_panel.visible = true
	var mo: Vector3 = dyn.origin_of("mezarlik")
	var fo: Vector3 = dyn.origin_of("final")
	var gx: float = dyn.stone_x(17)
	var kart: Node3D = dyn.model("kartpostal")       # 20.1'de birakilan kart tasin ustunde durur
	dyn.add_child(kart)
	kart.position = mo + Vector3(gx, 0.712, -4.49)
	var alp := _fm("alp_hasta")
	var staff := _fm("gorevli")
	var nurse := _fm("hemsire")
	var all := [alp, staff, nurse, kart]
	final_men = {"Görevli": staff, "Hemşire": nurse, "Alp": alp}
	dyn.set_door("final", false, 0.0)
	var cup: Node3D = dyn.rooms["final"].get_node("Bardak_dolu")
	var cup0 := cup.position
	# once ses: floresan, sonra havalandirma
	amb.stream = tones["fluo"]
	amb.volume_db = -26.0
	amb.play()
	await get_tree().create_timer(2.2).timeout
	ringer.stream = tones["vent"]
	ringer.volume_db = -22.0
	ringer.play()
	await get_tree().create_timer(1.6).timeout
	if _final_end(my, all):
		return
	# kamera K-17'nin basindan yukari cekilir, mezarlik soguk bir beyazliga karisir
	var a := mo + Vector3(gx, 1.0, -2.9)
	var b := mo + Vector3(gx, 8.6, -2.2)
	var look := mo + Vector3(gx, 0.25, -4.5)
	var rise := func(t: float) -> void:
		cam_ext.look_at_from_position(a.lerp(b, smoothstep(0.0, 1.0, t)), look)
	rise.call(0.0)
	var up := create_tween()
	up.tween_method(rise, 0.0, 1.0, 8.0)
	await _fade(Color.BLACK, 0.0, 2.0)
	await get_tree().create_timer(3.4).timeout
	if _final_end(my, all):
		return
	await _fade(Color(0.92, 0.94, 0.96), 1.0, 2.4)
	if _final_end(my, all):
		return
	up.kill()
	# oda: Alp sandalyede, karsi duvara bakiyor
	alp.seated = true
	alp.position = fo + Vector3(0.3, CharScript.SEAT_Y, -2.2)
	alp.rotation_degrees.y = 180.0
	alp.visible = true
	alp.snap_pose()
	var c0 := fo + Vector3(1.75, 1.62, 2.35)
	var c1 := fo + Vector3(1.35, 1.52, 1.75)
	var at := fo + Vector3(-0.05, 1.05, -2.3)
	var dolly := create_tween()
	dolly.tween_method(func(t: float): cam_ext.look_at_from_position(c0.lerp(c1, t), at), 0.0, 1.0, 24.0)
	await _fade(Color(0.92, 0.94, 0.96), 0.0, 3.0)
	await get_tree().create_timer(5.0).timeout
	if _final_end(my, all):
		return
	# kapi yavasca acilir, Gorevli girer
	final_log.append("kapi")
	dyn.set_door("final", true, 2.0)
	await get_tree().create_timer(1.3).timeout
	staff.position = fo + Vector3(-4.9, 0.0, 1.12)          # koridorda; kapidan yuruyerek girer
	staff.rotation_degrees.y = -90.0
	staff.visible = true
	final_log.append("gorevli_girer")
	await _fwalk(staff, [fo + Vector3(-2.4, 0, 1.10), fo + Vector3(-1.6, 0, 1.0), fo + Vector3(-1.25, 0, -1.4), fo + Vector3(-0.95, 0, -2.75)], 0.85)
	if _final_end(my, all):
		return
	await _fturn(staff, alp.position, 0.5)
	staff.talking = true
	final_log.append("gorevli_konusur")
	await _sub("Görevli", "Alp? Yine uzun zamandır aynı noktaya bakıyorsun.", 4.5)
	if _final_end(my, all):
		return
	staff.talking = false
	fsub.text = ""
	await get_tree().create_timer(3.0).timeout          # Alp cevap vermez
	# bardagin yerini duzeltir
	await _fwalk(staff, [fo + Vector3(-0.9, 0, -3.2), fo + Vector3(1.2, 0, -3.2), fo + Vector3(1.95, 0, -3.05)], 0.85)
	if _final_end(my, all):
		return
	await _fturn(staff, fo + Vector3(2.1, 0, -4.4), 0.5)
	final_log.append("bardak")
	staff.ap.play("reach", 0.2)
	staff.ap.seek(0.0)
	staff.pose = "reach"
	await get_tree().create_timer(1.9).timeout
	var ct := create_tween()
	ct.tween_property(cup, "position", cup0 + Vector3(-0.10, 0, 0.06), 0.9)
	await get_tree().create_timer(2.6).timeout
	staff.pose = ""
	if _final_end(my, all):
		return
	_fturn(staff, alp.position, 0.8)
	# Hemsire yaklasir, egilir, Alp'in goz hizasina gelir
	nurse.position = fo + Vector3(-4.9, 0.0, 1.12)
	nurse.rotation_degrees.y = -90.0
	nurse.visible = true
	final_log.append("hemsire_girer")
	await _fwalk(nurse, [fo + Vector3(-2.4, 0, 1.10), fo + Vector3(-1.6, 0, 0.9), fo + Vector3(-1.2, 0, -1.6), fo + Vector3(-0.68, 0, -2.75)], 0.85)
	if _final_end(my, all):
		return
	await _fturn(nurse, alp.position + Vector3(0.05, 0, 0.1), 0.5)
	nurse.blend = 0.9
	nurse.pose = "bend"
	await get_tree().create_timer(1.3).timeout
	final_log.append("hemsire_konusur")
	await _sub("Hemşire", "Alp… Sıla diye biriyle yine mi konuştun?", 4.5)
	if _final_end(my, all):
		return
	fsub.text = ""
	# Alp yavasca basini kaldirir
	alp.blend = 2.2
	alp.pose = "situp"
	final_log.append("alp_kaldirir")
	dolly.kill()
	var p0 := cam_ext.position
	var p1 := fo + Vector3(0.62, 1.22, -0.95)
	var p2 := fo + Vector3(0.42, 1.20, -1.45)
	var face := fo + Vector3(0.3, 1.19, -2.2)
	var ease_in := create_tween()
	ease_in.tween_method(func(t: float): cam_ext.look_at_from_position(p0.lerp(p1, smoothstep(0.0, 1.0, t)), at.lerp(face, smoothstep(0.0, 1.0, t))), 0.0, 1.0, 3.2)
	await ease_in.finished
	if _final_end(my, all):
		return
	final_log.append("alp_konusur")
	await _sub("Alp", "Bu sefer gerçekten bulmuştum onu…", 4.5)
	if _final_end(my, all):
		return
	fsub.text = ""
	var close := create_tween()
	close.tween_method(func(t: float): cam_ext.look_at_from_position(p1.lerp(p2, smoothstep(0.0, 1.0, t)), face), 0.0, 1.0, 7.0)
	await get_tree().create_timer(4.0).timeout
	amb.stop()                                          # floresan kesilir: tam sessizlik
	ringer.stop()
	final_log.append("sessizlik")
	await get_tree().create_timer(3.4).timeout
	if _final_end(my, all):
		return
	await _fade(Color.BLACK, 1.0, 4.0)
	await get_tree().create_timer(2.0).timeout
	if _final_end(my, all):
		return
	final_log.append("bitti")
	for n in all:
		n.queue_free()
	final_men = {}
	cup.position = cup0
	ringer.volume_db = -8.0
	amb.volume_db = -16.0
	_to_menu("")


# ------------------------------------------------------------ otomatik testler
# Cikis kodu: 0 = butun kontroller gecti, 1 = en az biri kaldi (ya da motor/betik hatasi), 2 = zaman asimi / calistirilamadi.
class ErrLog extends Logger:
	var lines: PackedStringArray = []
	var mx := Mutex.new()

	func _log_error(_fn: String, file: String, line: int, code: String, rationale: String, _ed: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type != ERROR_TYPE_WARNING:
			mx.lock()
			lines.append("%s:%d %s %s" % [file, line, code, rationale])
			mx.unlock()


var t_checks: int = 0
var t_fails: PackedStringArray = []
var t_log: ErrLog


func _t_begin(limit: float) -> void:
	t_log = ErrLog.new()
	OS.add_logger(t_log)
	if "--autotest-fail" in OS.get_cmdline_user_args():
		_chk(false, "kasitli hata (--autotest-fail): cikis kodunun 1 oldugunu dogrulamak icin")
	get_tree().create_timer(limit).timeout.connect(func():
		print("AUTOTEST ZAMAN ASIMI (%d sn) phase=%s bolum=%s" % [int(limit), phase, STAGES[stage]["id"]])
		get_tree().quit(2))


func _chk(ok: bool, what: String) -> void:
	t_checks += 1
	print("  %s %s" % ["GECTI" if ok else "KALDI", what])
	if not ok:
		t_fails.append(what)


func _t_ok() -> bool:
	return t_fails.is_empty() and t_log.lines.is_empty()


func _t_end(tag: String) -> void:
	for l in t_log.lines:
		print("  HATA ", l)
	if _t_ok():
		print("%s OK (%d kontrol)" % [tag, t_checks])
	else:
		print("%s BASARISIZ: %d / %d kontrol kaldi, %d motor hatasi" % [tag, t_fails.size(), t_checks, t_log.lines.size()])
		for f in t_fails:
			print("  - ", f)
	OS.remove_logger(t_log)
	get_tree().quit(0 if _t_ok() else 1)


## Figurun yuzu cekim kamerasinda mi: kadraj icinde, onu kapali degil, yuzu kameraya donuk.
func _face_on_camera(m: Node3D) -> bool:
	var p: Vector3 = m.global_position + Vector3(0, 1.66, 0)
	if not m.is_visible_in_tree() or not cam_ext.current or not cam_ext.is_position_in_frustum(p) or not cam_ext.is_position_in_frustum(p + Vector3(0, 0.16, 0)):
		return false
	var q := PhysicsRayQueryParameters3D.create(cam_ext.global_position, p, 1)
	if not cam_ext.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
		return false
	return (-m.global_basis.z).dot((cam_ext.global_position - p).normalized()) > 0.35

func _shot(shot_name: String) -> void:
	if shots_dir == "" or DisplayServer.get_name() == "headless":
		return
	DirAccess.make_dir_recursive_absolute(shots_dir)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(shots_dir.path_join(shot_name + ".png"))


func _stand(r: int, pos: Vector3, yaw: float, pitch: float) -> void:
	saved_pos[r] = pos
	saved_yaw[r] = yaw
	saved_pitch[r] = pitch


func _wait_for(cond: Callable, timeout: float = 30.0) -> bool:
	var t := 0.0
	while t < timeout:
		if cond.call():
			return true
		await get_tree().create_timer(0.2).timeout
		t += 0.2
	return false


func _auto_call_turn(is_host: bool) -> void:
	# net testi: her taraf kendi satirlarini soyler
	while call_idx < CALL.size():
		var i := call_idx
		var mine: bool = int(CALL[i]["s"]) == role
		if mine and _gate_ok(i):
			if CALL[i].get("sp", "") == "describe":
				_sila_describe(["tri", "ring", "bar"])
			elif CALL[i].get("sp", "") == "tiles":
				_sila_tiles(11, 3)
			else:
				_net_do("ev_call_say", [i, _call_text(i)])
			await get_tree().create_timer(0.5).timeout
			continue
		if (mine or (stage == 0 and role == 1)) and not _gate_ok(i):      # 9A: eylemler hep Alp'in, replik Sila'nin olabilir
			for gid in STAGES[stage]["auto_gate"].get(CALL[i]["gate"], []):
				_interact(gid)
				_set_modal("")
		await get_tree().create_timer(0.3).timeout
		if Time.get_ticks_msec() / 1000.0 < noise_until:
			await get_tree().create_timer(2.6).timeout


## Yuz: K2'de uyuyan iki hasta disinda her karakter goz kirpar; ifade yalnizca kaynaktaki sahne notundan gelir.
func _test_faces() -> void:
	for q in [["(gülümser) Günaydın.", "gulumse"], ["(korkuyla) Sen…", "kaygi"], ["(gülümsemesi hafifçe donar) Ben", ""], ["(çok yavaş, gülümseyerek) Ben", "gulumse"], ["(yavaşça, kendi kendine) Ben", ""], ["Gülümsedim.", ""]]:
		_chk(CharScript.mood_of(q[0]) == q[1], "yuz ifadesi: %s -> '%s'" % [q[0], CharScript.mood_of(q[0])])
	var bad: Array = []
	for n: String in CharScript.CAST:
		if n.begins_with("hasta_"):
			continue
		var man := CharScript.new()
		portrait_vp.add_child(man)
		man.setup(CharScript.id_of(n))
		man.mood = "gulumse"
		man._blink_in = -0.09
		man._apply_face(0.0)
		var lids: Array = man._faces.filter(func(f): return f[1].has("kirp"))
		var shut: bool = lids.size() >= 3 and lids.all(func(f): return f[0].get_blend_shape_value(f[1]["kirp"]) > 0.99)
		man._apply_face(1.0)
		man.speak("(alçak sesle) Ama o.", 1.0)          # not soylenmez: A-m-a-bosluk-o; ilk ses "A"
		var heard: Array = man._say.map(func(q): return q[1])
		man._apply_lips(0.1)
		var opened: float = man._lip.x
		man._apply_lips(0.1)
		for k in 20:
			man._apply_lips(0.1)
		var lips_ok: bool = heard.size() == 5 and heard[0] == 1.0 and heard[1] == 0.0 and opened > 0.3 and man._lip == Vector2.ZERO and not man.speaking() and man._faces.any(func(f): return f[1].has("agiz"))
		if not lips_ok or not shut or not lids.all(func(f): return f[0].get_blend_shape_value(f[1]["gulumse"]) > 0.99 and f[0].get_blend_shape_value(f[1]["kaygi"]) < 0.01):
			bad.append(n)
		man.free()
	_chk(bad.is_empty(), "goz kirpma, ifade ve dudak hareketi %d karakterde calisiyor %s" % [CharScript.CAST.size() - 2, bad])


func _autotest() -> void:
	_t_begin(400.0 if "--autotest-all" in OS.get_cmdline_user_args() else 120.0)
	_test_texts()
	await get_tree().create_timer(0.8).timeout
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--autotest-part="):         # "3-8": yalnizca bu bolum sirasi (paralel calistirmak icin)
			var ab := a.substr(16).split("-")
			await _autotest_range(int(ab[0]), int(ab[1]))
			_t_end("AUTOTEST PARCA %s" % a.substr(16))
			return
	await _test_faces()
	await _shot("00_menu")
	_start_local()
	await get_tree().create_timer(1.4).timeout
	await _shot("01_cine_acilis")
	await get_tree().create_timer(2.6).timeout
	_chk(await _wait_for(func(): return not in_cine, 8.0), "9A acilis sinematigi bitti")
	await _shot("02_koridor_fp")
	var p0: Vector3 = player.position
	var headless := DisplayServer.get_name() == "headless"
	player.no_capture = headless
	Input.action_press("move_forward")
	await get_tree().create_timer(0.6).timeout
	Input.action_release("move_forward")
	player.no_capture = false
	_chk(p0.z - player.position.z > 1.0, "yurume fizigi: z %.2f -> %.2f%s" % [p0.z, player.position.z, " (ekransiz: fare kilidi kosulu atlandi, gercek tus/fare testi --autotest-input)" if headless else ""])
	_stand(0, Vector3(0, 0.02, -9.4), 0.0, -0.1)
	_enter_role()
	await get_tree().process_frame
	_interact("label")
	_interact("btn_1")
	_interact("out")
	_stand(0, Vector3(-1.0, 0.02, -5.0), 0.5, -0.05)
	_enter_role()
	await _shot("03_sila_arsiv_raflar")
	_switch_role()
	_stand(1, Vector3(0, 0.02, -9.4), 0.0, -0.1)
	_enter_role()
	await get_tree().process_frame
	_interact("label")
	_interact("btn_1")
	_interact("note")
	_set_modal("")
	_open_phone()
	await _shot("04_telefon_mesajlar")
	_set_modal("")
	_try_start_hat()
	await get_tree().create_timer(3.4).timeout
	_interact("phone")
	await get_tree().create_timer(1.2).timeout
	await _shot("05_cine_hat")
	await get_tree().create_timer(2.4).timeout
	_chk(call_state == "connected", "9A Hat baglandi")
	_switch_role()
	_interact("phone")
	await get_tree().create_timer(3.5).timeout
	# gorusme: yerel testte F her konusan icin calisir
	var guard := 0
	while call_idx < CALL.size() and guard < 80:
		guard += 1
		var i := call_idx
		if not _gate_ok(i):
			if i == 9:
				role = 1
				_enter_role()
				_stand(1, Vector3(0, 0.02, -9.4), 0.0, -0.1)
				_enter_role()
				_interact("btn_1")
				_interact("btn_2")
				_interact("btn_0")
				await get_tree().create_timer(1.8).timeout
				await _shot("06_dolap_acik_ve_cagri")
			elif i == 12:
				_interact("doc")
				await _shot("07_belge")
				_set_modal("")
			elif i == 16:
				role = 1
				_enter_role()
				_interact("try")
				await get_tree().create_timer(1.0).timeout
			continue
		if CALL[i].get("sp", "") == "describe":
			_sila_describe(["tri", "ring", "bar"])
		else:
			_press_f()
		if i == 6:
			await _shot("08_cagri_altyazi")
		await get_tree().create_timer(0.2).timeout
		if Time.get_ticks_msec() / 1000.0 < noise_until:
			await _shot("09_hat_parazit")
			await get_tree().create_timer(2.6).timeout
	_chk(call_state == "ended" and call_idx == CALL.size(), "9A gorusme bitti (%d/%d)" % [call_idx, CALL.size()])
	_chk(door_open and doc_read and describe_correct, "9A dolap acildi, cizelge okundu, tarif dogru")
	_open_phone()
	phone_tab = "log"
	_render_phone()
	await _shot("10_cagri_kayitlari")
	_set_modal("")
	_switch_role()
	_press_f()
	await _shot("11_bitis")
	_chk(phase == Phase.END and defter.size() == 1, "9A bitti, Defter'e islendi")
	if not "--autotest-all" in OS.get_cmdline_user_args():
		_t_end("AUTOTEST 9A")
		return
	await _autotest_range(1, 2)
	_t_end("AUTOTEST ALL")


## 9B ve 9C'nin motor denetimi: isaretleri dogrudan verir, oynanis kaniti degildir (o: --autotest-play).
func _autotest_range(a: int, b: int) -> void:
	var had := defter.size()
	for st in range(a, b + 1):
		await _autotest_stage(st)
	var want := b - a + 1
	_chk(defter.size() - had == want, "Defter kaydi: %d / %d" % [defter.size() - had, want])


## Final'i sonuna kadar izler: konusan Gorevli ve Hemsire, sozleri boyunca kamerada olmali.
func _watch_final() -> void:
	var seen := {"Görevli": [0, 0], "Hemşire": [0, 0]}
	var t := 0.0
	while t < 90.0 and phase != Phase.MENU:
		if fsub != null and in_cine:
			for n in seen:
				if fsub.text.contains("%s:" % n) and final_men.has(n):
					seen[n][0] += 1
					seen[n][1] += int(_face_on_camera(final_men[n]))
		await get_tree().create_timer(0.1).timeout
		t += 0.1
	for n in seen:
		_chk(seen[n][0] > 20 and seen[n][1] == seen[n][0], "Final: %s konusurken yuzu kadrajda (%d/%d kare)" % [n, seen[n][1], seen[n][0]])
	_chk(phase == Phase.MENU, "Final bitti, menuye donuldu")
	var want := ["kapi", "gorevli_girer", "gorevli_konusur", "bardak", "hemsire_girer", "hemsire_konusur", "alp_kaldirir", "alp_konusur", "sessizlik", "bitti"]
	_chk(final_log == want, "Final sirasi kaynaktaki gibi: %s" % [final_log])


func _test_texts() -> void:
	for p in [["BARIŞ'IN GÜNLÜĞÜ", "Barış'ın Günlüğü"], ["K2 KAPISI — NURAY YAKALANIR", "K2 Kapısı — Nuray Yakalanır"], ["İKİ BELGE: HANGİSİ DOĞRU?", "İki Belge: Hangisi Doğru?"],
			["ÇIKIŞ (01.10) — AYSEL", "Çıkış (01.10) — Aysel"], ["SS-0417 DOSYASI", "SS-0417 Dosyası"], ["DR. ECE (uzaktan)", "Dr. Ece (uzaktan)"], ["\"Ş—\" DOLABI", "\"Ş—\" Dolabı"]]:
		_chk(Tr.title(p[0]) == p[1], "Turkce metin: %s -> %s" % [p[0], Tr.title(p[0])])
	var bad := 0
	var n := 0
	for st in STAGES:
		for sp in st.get("spots", []):
			n += 1
			var s := String(sp["t"])
			bad += int(Tr.upper(Tr.title(s)) != Tr.upper(s) or "K 2" in Tr.title(s))
	_chk(n > 50 and bad == 0, "Turkce metin: %d etkilesim yazisinda harf kaybi yok" % n)


func _view(r: int, pos: Vector3, yaw: float, pitch: float, shot_name: String) -> void:
	role = r
	_stand(r, pos, yaw, pitch)
	_enter_role()
	_set_modal("")
	await get_tree().create_timer(0.25).timeout
	await _shot(shot_name)


func _autotest_shots() -> void:
	# Gorsel kontrol: 9A/9B/9C (hemsire duvari, Oda 214, personel kapisi, indeks cekmecesi). Goruntuleri insan bakip degerlendirir.
	_t_begin(120.0)
	await get_tree().create_timer(0.8).timeout
	await _shot("s00_menu")
	var wall := Vector3(-0.2, 0.02, 3.4)
	_start_local(0)
	await _wait_for(func(): return not in_cine, 10.0)
	await _view(0, Vector3(-0.9, 0.02, 3.4), -PI / 2.0, 0.1, "s01a_9a_y0_karo_duvar")
	await _view(1, Vector3(-0.9, 0.02, 3.4), -PI / 2.0, 0.1, "s01b_9a_y1_karo_duvar")
	_start_local(1)
	await _wait_for(func(): return not in_cine, 10.0)
	await _view(0, wall, -PI / 2.0, 0.22, "s01_9b_y0_saat")
	_interact("clock")
	await get_tree().create_timer(0.8).timeout
	await _view(0, wall, -PI / 2.0, 0.22, "s02_9b_y0_anahtar")
	await _view(1, wall, -PI / 2.0, 0.22, "s03_9b_y1_pano")
	_interact("clock")
	await get_tree().create_timer(0.8).timeout
	await _view(1, wall, -PI / 2.0, 0.22, "s04_9b_y1_kanca_ok")
	await _view(1, Vector3(-0.8, 0.02, -0.3), PI / 2.0, 0.0, "s05_9b_214_kapi")
	await _view(1, level.ROOM_C + Vector3(0, 0.02, 0.9), 0.0, 0.0, "s06_oda214_pencere")
	await _view(1, level.ROOM_C + Vector3(0.45, 0.02, -0.5), -PI / 2.0, -0.45, "s07_214_tahta_once")
	_chk(prompt_label.text == "E — Arka tahtayı çek", "9B yazi: " + prompt_label.text)
	_interact("back_panel")
	await get_tree().create_timer(0.45).timeout
	await _shot("s07b_214_tahta_devriliyor")
	_chk(await _wait_for(func(): return modal == "doc", 3.0), "9B mektup tahta cekilince acildi")
	await _shot("s08_mektup")
	_set_modal("")
	await get_tree().create_timer(0.3).timeout
	await _shot("s08b_214_tahta_sonra")
	_chk(prompt_label.text == "E — Mektubu oku", "9B yazi: " + prompt_label.text)
	_set_modal("picker2")
	await _shot("s09_picker2")
	_start_local(2)
	await _wait_for(func(): return not in_cine, 10.0)
	await _view(0, Vector3(-0.2, 0.02, 1.0), -PI / 2.0, 0.0, "s10_9c_personel_kapi")
	_chk(prompt_label.text == "E — Kapı aralığından dinle", "9C gunduz yazi: " + prompt_label.text)
	await _view(0, Vector3(0.95, 0.02, 1.35), -0.95, -0.15, "s10b_9c_aralik_yakin")
	await _view(0, Vector3(-0.9, 0.02, 3.4), -PI / 2.0, 0.1, "s10c_9c_y0_karo_duvar")
	_interact("listen")
	await _shot("s11_9c_dinle")
	await _view(1, Vector3(-2.0, 0.02, -9.6), 0.0, -0.35, "s12_9c_indeks")
	for r in range(2):
		role = r
		_enter_role()
		for id in STAGES[2]["auto_faz1"][r]:
			_interact(id)
			_set_modal("")
	_try_start_hat()
	await _wait_for(func(): return phase == Phase.HAT and modal == "", 10.0)
	await _view(0, Vector3(-0.2, 0.02, 1.0), -PI / 2.0, 0.0, "s13_9c_gece_hat_kapi")
	_chk(_staff_state() == [false, false, false, false] and prompt_label.text == "", "9C gece Hat'i: figur yok, 'dinle' yazisi yok")
	phase = Phase.END
	ev_finish([])
	await _shot("s14_bitis_sonraki")
	_t_end("SHOTS")


func _autotest_ping() -> void:
	await get_tree().create_timer(0.8).timeout
	var addr := _saved_server()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--addr="):
			addr = a.substr(7)
	print("PING hedef: ", addr)
	_connect_server(addr)
	var ok: bool = await _wait_for(func(): return relay and modal == "lobby", 12.0)
	print("PING sunucuya baglandi: ", ok)
	if ok:
		await get_tree().create_timer(1.0).timeout
		print("PING oda listesi: ", lobby_rooms)
	get_tree().quit(0 if ok else 1)


func _autotest_shots2() -> void:
	_t_begin(120.0)
	await get_tree().create_timer(0.8).timeout
	var views := [
		[3, 1, "arsiv", Vector3(0, 0, -1.0), -1.4, "d10_arsiv"],
		[4, 1, "koridor", Vector3(0, 0, 0.0), -PI / 2.0, "d11_koridor_tus"],
		[8, 1, "terapi", Vector3(0, 0, 1.0), 0.0, "d16_terapi"],
		[8, 1, "nuray", Vector3(0, 0, 1.0), 0.0, "d16_nuray"],
		[10, 1, "hhodasi", Vector3(0, 0, 1.0), 0.0, "d18_hhodasi"],
		[13, 1, "mezarlik", Vector3(0, 0, 1.0), 0.0, "d20_mezarlik"],
		[3, 1, "arsiv", Vector3(-1.6, 0, -2.6), 0.75, "n10_zeki"],
		[5, 1, "k2", Vector3(2.4, 0, -3.0), -0.45, "n12_baris"],
		[9, 1, "nuray", Vector3(0.6, 0, -1.7), -0.2, "n16_nuray"],
		[4, 1, "k2", Vector3(0, 0, -2.5), 0.0, "n11_kogus"],
		[4, 1, "k2", Vector3(5.2, 0, -2.0), 0.3, "n11_kayit_odasi"],
		[16, 1, "ofis", Vector3(0, 0, 0.0), 0.5, "n02_ofis"],
		[9, 1, "kosu", Vector3(0, 0, 0), 0.0, "n16_kosu"],
		[12, 1, "giris", Vector3(-1.9, 0, -2.4), 0.0, "n19_giris"],
		[12, 1, "k2", Vector3(0, 0, -2.5), 0.0, "n19_k2"],
		[13, 0, "koridor", Vector3(-0.3, 0, -7.6), -0.55, "n20_telefon"],
	]
	if "--final" in OS.get_cmdline_user_args():
		views = []
	for v in views:
		_start_local(v[0])
		await get_tree().create_timer(0.3).timeout
		_stand(v[1], dyn.spawn(v[2]) + v[3], v[4], -0.05)
		role = v[1]
		_enter_role()
		_set_modal("")
		await get_tree().create_timer(0.4).timeout
		await _shot(v[5])
	if not views.is_empty():                                # kasa ve masa, cekmece acikken (yalnizca goruntu)
		_start_local(11)
		await get_tree().create_timer(0.3).timeout
		for v in [[Vector3(0.50, 0, -2.75), 0.0, -0.60, false, "d18_kasa"], [Vector3(0.50, 0, -2.75), 0.0, -0.60, true, "d18_kasa_acik"], [Vector3(-1.05, 0, -2.35), 0.0, -0.62, true, "d18_masa"]]:
			_stand(1, dyn.origin_of("hhodasi") + v[0], v[1], v[2])
			role = 1
			_enter_role()
			_set_modal("")
			dflags["f_kasa"] = v[3]
			dflags["f_cekmece"] = v[3]
			_dyn_refresh()
			await get_tree().create_timer(1.0).timeout
			await get_tree().create_timer(0.4).timeout
			await _shot(v[4])
	_start_local(5)
	await get_tree().create_timer(0.3).timeout
	_open_locs()
	await _shot("d_mekan_sec")
	if not views.is_empty():
		_t_end("ODA GORUNTULERI")
		return
	_start_local(FINAL_IDX)
	await get_tree().create_timer(2.0).timeout
	await _shot("f1_mezarlik")
	await get_tree().create_timer(4.5).timeout
	await _shot("f2_yukselis")
	await get_tree().create_timer(5.0).timeout
	await _shot("f3_oda")
	await _wait_for(func(): return fsub != null and fsub.text.contains("Görevli:"), 40.0)
	await get_tree().create_timer(0.3).timeout
	_chk(final_men.has("Görevli") and _face_on_camera(final_men["Görevli"]), "Final: Gorevli kadrajda")
	await _shot("f4_gorevli")
	await get_tree().create_timer(3.2).timeout
	await _shot("f4b_gorevli_son")
	await _wait_for(func(): return fsub.text.contains("Hemşire:"), 40.0)
	await get_tree().create_timer(1.5).timeout
	_chk(final_men.has("Hemşire") and _face_on_camera(final_men["Hemşire"]), "Final: Hemsire kadrajda")
	await _shot("f5_hemsire")
	await _wait_for(func(): return fsub.text.contains("Alp:"), 40.0)
	await get_tree().create_timer(2.0).timeout
	await _shot("f6_alp_yakin")
	_t_end("SHOTS2")


func _autotest_stage(st: int) -> void:
	# 9B/9C: gorevleri yap, Hat'a gec, gorusmeyi bitir (gate eylemleri STAGES.auto_gate'ten)
	_set_modal("")
	_start(st)
	await _wait_for(func(): return not in_cine, 40.0)
	for r in range(2):
		role = r
		_enter_role()
		for id in STAGES[st]["auto_faz1"][r]:
			_interact(id)
			_set_modal("")
	var sid := String(STAGES[st]["id"])
	_chk(_ready_role(0) and _ready_role(1), sid + " Faz 1 gorevleri tamam")
	if st == 1:
		_chk(not level.letter_node.is_visible_in_tree() and is_zero_approx(level.back_board.rotation.z), "9B arka tahta kapali, mektup gorunmuyor")
	if st == 2:
		role = 0
		_enter_role()
		await _wait_for(func(): return level.staff_voice.playing, 1.0)
		_chk(_staff_state() == [true, false, true, true], "9C gunduz: kapi aralik, kimse gorunmuyor, sesler ve dinleme noktasi acik %s" % [_staff_state()])
	_try_start_hat()
	await _wait_for(func(): return phase == Phase.HAT and modal == "", 40.0)
	for r in range(2):
		role = r
		_enter_role()
		if st == 2:
			_chk(_staff_state() == [false, false, false, false], "9C gece Hat'i (%s): kapi kapali, ses, kisi ve dinleme noktasi yok" % NAMES[r])
		_interact("phone")
		await _wait_for(func(): return not in_cine, 40.0)
	_chk(call_state == "connected", sid + " Hat baglandi")
	var guard := 0
	while call_idx < CALL.size() and guard < 200:
		guard += 1
		var i := call_idx
		if not _gate_ok(i):
			role = 1
			_enter_role()
			for id in STAGES[st]["auto_gate"].get(CALL[i]["gate"], []):
				if id == "back_panel":              # tahta odanin icinden cekilir
					_stand(1, level.ROOM_C + Vector3(0.45, 0.02, -0.5), -PI / 2.0, -0.45)
					_enter_role()
				_interact(id)
				if id == "back_panel":
					_chk(await _wait_for(func(): return modal == "doc", 3.0), "9B tahta devrildikten sonra mektup acildi")
					_chk(level.back_board.rotation.z > 1.5 and level.letter_node.is_visible_in_tree(), "9B arka tahta gercekten hareket etti, ardindaki mektup gorunuyor")
				_set_modal("")
			continue
		var sp: String = CALL[i].get("sp", "")
		if sp == "describe":
			_sila_describe(["tri", "ring", "bar"])
		elif sp == "tiles":
			_sila_tiles(11, 3)
		else:
			_press_f()
		await get_tree().create_timer(0.1).timeout
		if Time.get_ticks_msec() / 1000.0 < noise_until:
			await get_tree().create_timer(2.6).timeout
	_chk(call_state == "ended" and call_idx == CALL.size(), "%s gorusme bitti (%d/%d)" % [sid, call_idx, CALL.size()])
	if st == 1:
		_chk(key_found and room_open and letter_read and describe_correct, "9B anahtar, oda, mektup, karo tarifi")
	else:
		_chk(card_open and attempts == 1, "9C yanlis kart sayildi, dogru kart acildi")
	role = 0
	_enter_role()
	_press_f()
	_chk(phase == Phase.END, sid + " bitti")


## [kapi aralik mi, personel odasinda gorunen biri var mi, dinleme noktasi isina acik mi, sesler duyuluyor mu]
func _staff_state() -> Array:
	var seen: bool = level.find_children("*", "Node3D", true, false).any(func(n): return n.get_script() == level.CharScript and n.is_visible_in_tree() and n.global_position.distance_to(level.staff_door.global_position) < 4.0)
	return [absf(level.staff_door.rotation.y) > 0.1, seen, level.listen_body.collision_layer == 2, level.staff_voice.playing]


## Iki tarafi da oyuncunun kullandigi yoldan baglar: dogrudan (_host/_join) ya da lobi sunucusu (--lobby).
func _net_connect(is_host: bool, any_stage: bool) -> bool:
	var tag := "host" if is_host else "client"
	var lobby_mode: bool = "--lobby" in OS.get_cmdline_user_args()
	if lobby_mode:
		if not is_host:
			await get_tree().create_timer(3.0).timeout
		_connect_server("127.0.0.1:%d" % _port())
		var up: bool = await _wait_for(func(): return relay and modal == "lobby", 15.0)
		print("NET[", tag, "] lobiye girdi=", up)
		if is_host:
			role_opt.selected = 0
			_lobby_create()
		else:
			var got: bool = await _wait_for(func(): return lobby_rooms.size() > 0, 15.0)
			print("NET[", tag, "] oda listesinde: ", lobby_rooms.size(), " -> ", lobby_rooms)
			if got:
				_lobby_join(int(lobby_rooms[0]["id"]))
	elif is_host:
		_host()
	else:
		await get_tree().create_timer(1.5).timeout
		_join("127.0.0.1")
	var ok: bool = await _wait_for(func(): return phase == Phase.FAZ1, 20.0)
	print("NET[", tag, "] baglandi=", ok, " role=", role)
	_chk(ok and (stage == ORDER[0] or any_stage) and role == (0 if is_host else 1), "NET[%s] baglandi, bolum acildi" % tag)
	return ok


func _autotest_net(is_host: bool) -> void:
	# --play=1,2,...: iki surecte bot, her taraf yalnizca kendi rolunu yuruyerek oynar. Secenek yoksa 9A'nin eski ag denetimi.
	var plays: Array = Array(OS.get_cmdline_user_args()).filter(func(a): return a.begins_with("--play="))
	_t_begin(110.0 if plays.is_empty() else 600.0)
	scn.bot = not plays.is_empty()                   # ilk sahne baglanir baglanmaz baslayabilir
	await get_tree().create_timer(0.8).timeout
	var tag := "host" if is_host else "client"
	var ok: bool = await _net_connect(is_host, not plays.is_empty())
	if not ok:
		_t_end("NET[%s]" % tag)
		return
	_ack()
	if not plays.is_empty():
		await _autotest_play("NET[%s]" % tag)
		return
	if is_host:
		await _wait_ack()
		_go_stage(0)
	ok = await _wait_for(func(): return stage == 0, 10.0)
	_chk(ok, "NET[%s] 9A basladi" % tag)
	await _wait_for(func(): return not in_cine, 15.0)
	_stand(role, Vector3(0, 0.02, -9.4), 0.0, -0.1)
	_enter_role()
	await get_tree().process_frame
	_interact("label")
	_interact("btn_1")
	if role == 0:
		_interact("out")
	if role == 1:
		_interact("note")
		_set_modal("")
	ok = await _wait_for(func(): return _ready_role(0) and _ready_role(1), 25.0)
	print("NET[", tag, "] iki rol hazir=", ok)
	if is_host:
		_try_start_hat()
	ok = await _wait_for(func(): return phase == Phase.HAT and modal == "", 20.0)
	_interact("phone")
	ok = await _wait_for(func(): return call_state == "connected", 20.0)
	print("NET[", tag, "] hat baglandi=", ok)
	await _wait_for(func(): return not in_cine, 40.0)
	_net_do("ev_chat", [role, "test mesaji " + tag])
	await _auto_call_turn(is_host)
	print("NET[", tag, "] gorusme bitti idx=", call_idx, " door=", door_open, " doc=", doc_read, " chat=", chat_log.size())
	_chk(call_idx == CALL.size() and door_open and doc_read, "NET[%s] gorusme, dolap ve cizelge iki tarafta da tamam" % tag)
	_chk(chat_log.size() == 2, "NET[%s] sohbet iki yonlu (%d)" % [tag, chat_log.size()])
	await _shot("net_%s_cagri" % tag)
	if is_host:
		_press_f()
	ok = await _wait_for(func(): return phase == Phase.END, 20.0)
	print("NET[", tag, "] bitis=", ok, " attempts=", attempts, " first_try=", first_try_ok)
	_chk(ok, "NET[%s] bolum iki tarafta da bitti" % tag)
	await get_tree().create_timer(1.0).timeout
	_t_end("NET[%s] 9A" % tag)


# ------------------------------------------------------------ kopma testi (--autotest-host|client --drop --case=.. --leave=host|client [--lobby])
func _opt(key: String, def: String = "") -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % key):
			return a.substr(key.length() + 3)
	return def


## Iki gercek surec. Giden taraf penceresini kapatir (quit), sureci oldurulur (crash) ya da 12 sn donar (freeze; load: bolum acilirken).
## Kalan taraf yalnizca oyuncunun gordugunu okur: uyari satiri, menu / lobi yazisi, bolum. Sureler burada olculur, oyunun icine ek satir girmez.
## Ayrilmadan hemen onceki "gidiyorum" iletisi oyunun sohbetinden gider; kalan taraf saati onunla baslatir.
func _autotest_drop(is_host: bool) -> void:
	var what := _opt("case")
	var tag := "%s %s" % [what, "host" if is_host else "client"]
	var leaver: bool = _opt("leave") == ("host" if is_host else "client")
	var lobby_mode: bool = "--lobby" in OS.get_cmdline_user_args()
	_t_begin(150.0)
	await get_tree().create_timer(0.8).timeout
	var ok: bool = await _net_connect(is_host, true)
	if not ok:
		_t_end("KOPMA[%s]" % tag)
		return
	_chk(stage == ORDER[0] and String(STAGES[stage]["id"]) == "1", "%s: baglaninca Bolum 1 acildi (%s)" % [tag, STAGES[stage]["id"]])
	_ack()
	if what == "rejoin":                                # cokmeden sonra geri gelen oyuncu
		_chk(chk[0].values().count(true) + chk[1].values().count(true) == 0 and dflags.is_empty(), "%s: ilerleme yok, bastan basladi" % tag)
		ok = await _wait_for(func(): return chat_log.any(func(c): return c["text"] == "hosgeldin"), 20.0)
		_chk(ok, "%s: kalan oyuncudan ileti geldi" % tag)
		_net_do("ev_chat", [role, "geldim"])
		await get_tree().create_timer(2.0).timeout
		_t_end("KOPMA[%s]" % tag)
		return
	var st := 0                                         # kopma Bolum 5'te denenir: yeniden katilinca 1'e donuldugu boyle gorulur
	while String(STAGES[st]["id"]) != "5":
		st += 1
	if is_host:
		await _wait_ack()
		_go_stage(st)
	var t_end := Time.get_ticks_msec() + 20000
	while stage != st and Time.get_ticks_msec() < t_end:
		await get_tree().process_frame
	_chk(stage == st, "%s: iki taraf Bolum 5'te" % tag)
	var said := func(x: String) -> bool: return chat_log.any(func(c): return c["text"] == x)
	if leaver:
		if what != "load":
			await get_tree().create_timer(3.0).timeout
		_net_do("ev_chat", [role, "gidiyorum"])
		await get_tree().create_timer(0.3).timeout
		if what == "quit":
			print("KOPMA[%s] %s (%d kontrol)" % [tag, "OK" if _t_ok() else "BASARISIZ:", t_checks])
			if _t_ok():
				get_tree().root.propagate_notification(NOTIFICATION_WM_CLOSE_REQUEST)     # pencerenin X dugmesi
			else:
				get_tree().quit(1)
			return
		if what == "crash":
			print("COKUYOR ", tag)
			OS.kill(OS.get_process_id())
			return
		OS.delay_msec(12000)
		ok = await _wait_for(func(): return said.call("buradasin"), 20.0)
		_chk(ok and net and _has_partner() and stage == st and phase == Phase.FAZ1, "%s: 12 sn dondu, baglanti ve bolum duruyor" % tag)
		_net_do("ev_chat", [role, "buradayim"])
		await get_tree().create_timer(2.0).timeout
		_t_end("KOPMA[%s]" % tag)
		return
	ok = false
	while not ok and Time.get_ticks_msec() < t_end + 20000:
		ok = said.call("gidiyorum")
		await get_tree().process_frame
	_chk(ok, "%s: esin son iletisi geldi" % tag)
	var t0 := Time.get_ticks_msec()
	var warn := -1.0
	var gone := -1.0
	var back := -1.0
	var wtext := ""
	while gone < 0.0 and back < 0.0 and Time.get_ticks_msec() - t0 < 30000:
		await get_tree().process_frame
		var s := (Time.get_ticks_msec() - t0) / 1000.0
		if link_gone or phase == Phase.MENU:
			gone = s
		elif link_label.visible and warn < 0.0:
			warn = s
			wtext = link_label.text
		elif warn >= 0.0 and not link_label.visible:
			back = s
	print("  SURE %s: uyari %.1f sn, kopma %.1f sn, geri donus %.1f sn" % [tag, warn, gone, back])
	if what in ["crash", "freeze", "load"]:
		_chk(warn > 3.0 and warn < 8.0 and wtext.contains("yanıt yok"), "%s: 5 sn sessizlikte uyari (%.1f sn) '%s'" % [tag, warn, wtext])
	if what in ["freeze", "load"]:
		_chk(gone < 0.0 and back > 10.0 and back < 16.0, "%s: donma bitince uyari kalkti, kopma olmadi" % tag)
		_net_do("ev_chat", [role, "buradasin"])
		ok = await _wait_for(func(): return said.call("buradayim"), 20.0)
		_chk(ok and net and _has_partner() and stage == st and phase == Phase.FAZ1, "%s: oyun ayni bolumde iki yonlu suruyor" % tag)
		_t_end("KOPMA[%s]" % tag)
		return
	if what == "quit":
		_chk(gone >= 0.0 and gone < 3.0, "%s: kapanan oyun hemen anlasildi (%.1f sn)" % [tag, gone])
	else:
		_chk(gone > 17.0 and gone < 25.0, "%s: coken oyun 20 sn'de kopmus sayildi (%.1f sn)" % [tag, gone])
	await get_tree().create_timer(0.5).timeout
	if lobby_mode:
		_chk(modal == "lobby" and (lobby_status.text.contains("ayrıldı") or lobby_status.text.contains("koptu")), "%s: lobiye dondu: '%s'" % [tag, lobby_status.text])
	elif is_host:
		_chk(link_label.visible and link_label.text.contains("bağlantısı koptu") and stage == st and phase == Phase.FAZ1, "%s: oyunda kaldi, yazi: '%s'" % [tag, link_label.text])
	else:
		_chk(modal == "menu" and menu_status.text.contains("bağlantı koptu"), "%s: ana menuye dondu: '%s'" % [tag, menu_status.text])
	if what == "crash" and is_host:
		var my := run_id
		if lobby_mode:
			_lobby_create()
			await _wait_for(func(): return in_room, 10.0)
		print("YENIDEN BEKLENIYOR")                     # run_tests.ps1 esi simdi yeniden acar
		ok = await _wait_for(func(): return run_id > my and phase == Phase.FAZ1 and net and _has_partner(), 60.0)
		_chk(ok, "%s: es yeniden katildi" % tag)
		_chk(ok and stage == ORDER[0], "%s: kaldigi yerden (5) degil, Bolum 1'den basladi (%s)" % [tag, STAGES[stage]["id"]])
		await _wait_ack()
		_net_do("ev_chat", [role, "hosgeldin"])
		ok = await _wait_for(func(): return said.call("geldim"), 20.0)
		_chk(ok and not link_label.visible, "%s: yeni baglanti iki yonlu, uyari yok" % tag)
	_t_end("KOPMA[%s]" % tag)


# ------------------------------------------------------------ oynayan test (--autotest-play --play=1,2 | 11 [--play-late])
# Bot oyunu oyuncu gibi oynar: M menusuyle mekan secer, yuruyerek gider, isinla nisan alip E'ye basar, R ile rol degistirir.
# Durum degiskenlerine dogrudan yazmaz, oyuncuyu isinlamaz. Her adimda kosulu dolmamis noktalari ve ENTER'i da dener:
# hicbiri ilerleme saglamamali.
var p_seq: int = 0


func _p_sig() -> String:
	return str(phase, stage, role, chk, dflags.keys(), call_state, call_idx, post, picked, dseq)


func _p_loc() -> String:
	for k in dyn.order:
		if absf(player.position.x - dyn.origin_of(k).x) < 18.0:
			return k
	return ""


func _p_open(i: int) -> bool:
	var sp: Dictionary = STAGES[stage]["spots"][i]
	return _spot_visible(sp) and _all(sp.get("need", [])) and String(sp["loc"]) in _loc_list() and _loc_locked(String(sp["loc"])) == ""


## Kapali olmasi gereken her seyi dener; ilerleme olursa kontrol kalir.
func _p_probe() -> int:
	var n := 0
	var before := _p_sig()
	for i in STAGES[stage]["spots"].size():
		var sp: Dictionary = STAGES[stage]["spots"][i]
		if not (_spot_visible(sp) and _all(sp.get("need", []))):
			_dyn_interact(i)
			n += 1
			if modal != "" or scn.running != "" or _p_sig() != before:
				_chk(false, "%s: sirasi gelmeden calisti: %s" % [STAGES[stage]["id"], sp["t"]])
				return n
	var at := player.position
	for loc in _loc_list():
		if _loc_locked(loc) != "":
			_goto_loc(loc)
			n += 1
			if player.position != at:
				_chk(false, "%s: kilitli mekana girildi: %s" % [STAGES[stage]["id"], loc])
	if (phase == Phase.FAZ1 and not (_ready_role(0) and _ready_role(1))) or (post and not (_ready_post(0) and _ready_post(1))):
		_try_start_hat()
		n += 1
		if _p_sig() != before:
			_chk(false, "%s: gorevler bitmeden ENTER bolumu ilerletti" % STAGES[stage]["id"])
	return n


func _p_walk_to(at: Vector3, id: String, loc: String) -> void:
	if _p_loc() != loc:
		_goto_loc(loc)
	await get_tree().physics_frame
	await get_tree().physics_frame
	scn.retried = 0
	await scn.bot_stand(at, id)


## Bir noktayi yuruyup E ile kullanir; acilan pencereyi oyuncu gibi yanitlar.
func _p_use(i: int) -> void:
	var sp: Dictionary = STAGES[stage]["spots"][i]
	var before := _p_sig()
	var my := run_id
	await _p_walk_to(dyn.spot_nodes[i]["body"].global_position, "d%d" % i, String(sp["loc"]))
	var t := 0.0
	while run_id == my and _p_sig() == before and modal == "" and scn.running == "" and t < 25.0 and not scn.dead:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	if scn.running == "":              # baslayan sahne kendi yolunu coktan cizdi
		scn.aim = Vector3.INF
		scn.nav = []
	if t >= 25.0:
		_chk(false, "%s: '%s' E ile kullanilamadi; isin %s, oyuncu %s" % [STAGES[stage]["id"], sp["t"], player.get_target_id(), player.position - dyn.origin_of(String(sp["loc"]))])
		phase = Phase.END
		return
	if modal == "choice":
		match String(sp["kind"]):
			"choice":
				var ok := int(STAGES[stage]["choices"][sp["ref"]]["ok"])
				var btns := choice_box.get_children().filter(func(b): return not b.is_queued_for_deletion())
				if ok >= 0 and not dflags.has("p_wrong%d" % i):          # once yanlis secenek
					dflags["p_wrong%d" % i] = true
					var s0 := _p_sig()
					btns[(ok + 1) % btns.size()].pressed.emit()
					_chk(_p_sig() == s0, "%s: yanlis secenek ilerletmedi (%s)" % [STAGES[stage]["id"], sp["t"]])
				else:
					btns[maxi(0, ok)].pressed.emit()
			"code":
				choice_edit.text = String(STAGES[stage]["codes"][sp["ref"]]["sol"])
				if not dflags.has("p_wrong%d" % i):
					dflags["p_wrong%d" % i] = true
					choice_edit.text = "1".repeat(choice_edit.text.length())
				choice_box.get_children().filter(func(b): return not b.is_queued_for_deletion())[0].pressed.emit()
	if modal == "doc":
		await get_tree().physics_frame
		_on_escape()


func _p_spot_for_flag(f: String) -> int:
	var st: Dictionary = STAGES[stage]
	for i in st["spots"].size():
		var sp: Dictionary = st["spots"][i]
		var g := String(sp.get("flag", ""))
		for pair in [["choice", "choices"], ["code", "codes"], ["seq", "seqs"]]:
			if String(sp.get("kind", "doc")) == pair[0]:
				g = String(st[pair[1]][sp["ref"]]["flag"])
		if g == f:
			if String(sp.get("kind", "")) == "seq":              # sirayla dogru dugme
				var sol: Array = st["seqs"][sp["ref"]]["sol"]
				return i + int(sol[Array(dseq.get(sp["ref"], [])).size()])
			return i
	return -1


## Bir adim; yapacak bir sey yoksa false.
func _p_step() -> bool:
	if phase == Phase.HAT and not post:
		if call_state != "ended" and not picked[role]:
			if _can_answer():
				_try_interact()
				return true
			var hl: String = STAGES[stage]["hatloc"][role]
			var ph: Array = dyn.phone_nodes.filter(func(b): return b.get_meta("loc") == hl)
			await _p_walk_to(ph[0].global_transform * Vector3(0, 0, 0.3), "phone", hl)
			await _wait_for(func(): return picked[role], 30.0)
			scn.aim = Vector3.INF
			return picked[role]
		if call_state == "connected":
			if Time.get_ticks_msec() / 1000.0 < noise_until:
				await get_tree().create_timer(0.2).timeout
				return true
			if not _gate_ok(call_idx):
				var k := call_idx
				_press_f()
				_chk(call_idx == k, "%s: eylem yapilmadan konusma ilerlemedi" % STAGES[stage]["id"])
				var i := _p_spot_for_flag(String(CALL[call_idx]["gate"]))
				if role != int(STAGES[stage]["spots"][i]["role"]):
					if net:
						await get_tree().create_timer(0.3).timeout
						return true
					_switch_role()
				await _p_use(i)
				return true
			if not _speaker_ok(call_idx):
				await get_tree().create_timer(0.1).timeout
				return true
			_press_f()
			if modal == "choice":
				choice_box.get_children().filter(func(b): return not b.is_queued_for_deletion())[0].pressed.emit()
			return true
		if call_state == "ended" and not STAGES[stage].get("seamless", false):
			if role != 0:
				if net:
					await get_tree().create_timer(0.2).timeout
					return true
				_switch_role()
			_press_f()
			return true
		if call_state == "ended":
			return true
	var list: Array = _post_tasks(role) if post else STAGES[stage]["tasks"][role]
	for t in list:
		if chk[role][t[0]]:
			continue
		for i in STAGES[stage]["spots"].size():
			if String(STAGES[stage]["spots"][i].get("mark", "")) == String(t[0]) and _p_open(i):
				await _p_use(i)
				return true
		for a in STAGES[stage].get("autos", []):
			if int(a.get("role", role)) == role and _spot_visible(a) and not dflags.has("s:" + String(a["ref"])) and _loc_locked(String(a["loc"])) == "":
				if _p_loc() != String(a["loc"]):
					_goto_loc(String(a["loc"]))
				if a.has("near"):
					scn.nav = scn.path_to(dyn.origin_of(a["loc"]) + Vector3(a["near"][0], 0, a["near"][1]))
				return await _wait_for(func(): return scn.running != "", 25.0)
	for i in STAGES[stage]["spots"].size():          # gorev listesinde olmayan ara sahne (ornek: karolari yuruyerek sayma)
		if String(STAGES[stage]["spots"][i]["kind"]) == "scene" and _p_open(i):
			await _p_use(i)
			return true
	return false


## Ag testinde sure tahmini yok: Alp'in tarafi bolumu (ya da sonunu) gordugunu sohbetle bildirir, Sila ancak o zaman yenisini baslatir.
## _start sohbeti siler, yani onay bolume ozeldir.
func _ack() -> void:
	if net and role == 1:
		_net_do("ev_chat", [1, "bitti" if phase == Phase.END else "gordum"])


func _wait_ack() -> void:
	var want := "bitti" if phase == Phase.END else "gordum"
	_chk(await _wait_for(func(): return chat_log.any(func(c): return c["text"] == want), 300.0), "es taraf onayladi (%s)" % STAGES[stage]["id"])


## Bolumu baslatir. Agda yalnizca Sila (sunucu) baslatir, Alp'in tarafi bekler.
func _p_begin(st: int) -> void:
	if not net:
		_start_local(st)
		return
	if stage == st and phase in [Phase.FAZ1, Phase.HAT]:          # baglanti kurulunca zaten acildi
		return
	if role == 0:
		await _wait_ack()
		_go_stage(st)
	_chk(await _wait_for(func(): return stage == st and phase in [Phase.FAZ1, Phase.HAT], 300.0), "%s: iki tarafta basladi" % STAGES[st]["id"])


const EVENTS := {
	"11": {0: ["Sila dolapta", "melodi duyuldu", "melodi duyuldu"]},
	"13": {1: ["hap saksida", "hap elde", "not okundu", "kasik elde", "uykuya yenildi", "goruntu salindi"]},
	"3": {0: ["Aysel arabayi iter", "klasor Ece'de", "klasor cekette", "sayfalar Cemal'de", "bant cizgi"]},
	"2": {0: ["bant halka", "sepet dibi", "Nuray kolileri iter"], 1: ["ilan ekrani"]},
	"5": {1: ["haber kupuru"]},
	"10": {1: ["Ece kopyaliyor", "Ece fark etmedi", "klasor yerde", "kapak yerde", "kapak elde", "kapiya yakin"]},
	"14": {1: ["Alp bankta", "Aysel oturdu", "anahtar yerde", "anahtar elde"]},
	"15": {0: ["efsane okundu"], 1: ["defter uzatildi", "tepsi Alp", "tepsi R", "tepsi B", "dolap cekildi", "kopru goruldu", "dolap S onunde"]},
	"17": {0: ["Aysel getirdi", "cerceve goruldu", "kasa sayildi"], 1: ["belgeler masada", "Cemal bakti", "yedek anahtar uzatildi", "yedek anahtar elde"]},
	"16": {0: ["vida gevsedi"], 1: ["pencere aralandi", "foto goruldu", "ust cekmece acildi", "formlar elde", "alt cekmece acildi", "defter elde", "not yerinde", "anahtarlik Rifat'ta", "anahtarlik Aysel'de", "anahtarlik uzatildi"]},
	"18": {1: ["Aysel kolundan tuttu", "Alp oturdu", "Alp icti", "cizgi degismedi", "ampul R", "ritim R", "uyandi R", "ampul B", "ritim B", "uyandi B", "ampul M", "ritim M", "uyandi M", "Alp yatakta"]},
	"19": {0: ["omuz Nehir", "iki el", "bilek halka", "kart Aysel'de", "kart cepte", "isik sondu"],
		1: ["Haluk cay icti", "Ece kaydi aldi", "sedyede R", "sedyede B", "sedyede M", "cikti M", "cikti B", "cikti R", "kagit uzatildi", "bilek ucgen", "palto uzatildi", "kart uzatildi"]},
	"20": {0: ["telefon yerinde caliyor", "omuz Sila"], 1: ["kart tasta"]},
}


## 18.2'deki cekmece anahtarlik olmadan acilir miydi?
func _dyn_need_ok_without_key() -> bool:
	return not STAGES.any(func(s): return s["id"] == "18" and s["spots"].any(func(p): return p.get("mark", "") == "cekmece" and "inv:anahtarlik" in p["need"]))


func _play_stage(st: int, late: bool) -> void:
	var sid := String(STAGES[st]["id"])
	await _p_begin(st)
	scn.bot_fail = 1 if late else 0
	scn.said = []
	scn.events = []
	var evs: Array = scn.events
	var said: Array = scn.said                       # Final ve menu listeleri sifirlar; bolumunki burada kalir
	var call: Array = CALL
	var my := run_id
	var m0: float = scn.bot_metres
	var probes := 0
	var idle := 0
	var last := ""
	var t0 := Time.get_ticks_msec()
	var tr := t0
	var cut := -1                                    # arama, sahne repliklerinin neresinde gecti
	scn.dead = false
	var keyring_at := -1                             # 16.6: anahtarlik kac sahne olayindan sonra Alp'a gecti
	var early := false
	while run_id == my and (phase == Phase.FAZ1 or phase == Phase.HAT):
		await get_tree().physics_frame
		if net and Time.get_ticks_msec() - tr > 15000:
			tr = Time.get_ticks_msec()
			print("  DURUM %s: faz %s arama %s/%d sahne '%s' hedef '%s' pencere '%s' cine %s isaret %s bayrak %s yer %s %s yol %d" % [sid, phase, call_state, call_idx, scn.running, scn.obj, modal, in_cine, chk, dflags.keys(), _p_loc(), player.position - dyn.origin_of(_p_loc()) if _p_loc() != "" else player.position, scn.nav.size()])
		if run_id != my or scn.dead:
			break
		if Time.get_ticks_msec() - t0 > (240000 if scn.shots or net else 75000):
			_chk(false, "%s: sure doldu (sahne %s, hedef '%s', oyuncu %s, yol %d, pencere %s)" % [sid, scn.running, scn.obj, player.position - dyn.origin_of(_p_loc()), scn.nav.size(), modal])
			break
		if cut < 0 and call_state == "connected":
			cut = said.size()
		if sid == "16" and keyring_at < 0:
			if _cond("inv:anahtarlik"):
				keyring_at = evs.filter(func(e): return String(e).begins_with("anahtarlik")).size()
			else:
				early = early or _ready_role(1)
		if in_cine and scn.running == "":
			in_cine = false
			continue
		if scn.running != "" or modal == "trans" or in_cine:
			continue
		var sig := _p_sig()
		if sig != last and call_state != "connected":
			probes += _p_probe()
		if phase != Phase.FAZ1 and phase != Phase.HAT:
			break
		last = sig
		var did: bool = await _p_step()
		if scn.bot_skip and sid == "19" and role == 1 and not _cond("s:k2b"):      # cikis, K2 bosalmadan verilmez
			_chk(not _cond("m:cikis"), "19: K2 bosalmadan cikis yok")
		if did or run_id != my:
			idle = 0
			continue
		idle += 1
		var done0: bool = _ready_post(0) and _ready_post(1) if post else _ready_role(0) and _ready_role(1)
		if net:                                  # esin isi bitene kadar bekle; ENTER'a Sila basar
			if done0 and role == 0 and not (phase == Phase.HAT and not post):
				_try_start_hat()
			await get_tree().create_timer(0.5).timeout
		elif done0 and not (phase == Phase.HAT and not post):
			_try_start_hat()
		elif idle > 3:
			_chk(false, "%s: ilerlenemiyor (rol %s, kalan %s %s)" % [sid, NAMES[role], chk, dflags.keys()])
			break
		else:
			_switch_role()
	var fin: bool = phase == Phase.END or (run_id != my and stage == FINAL_IDX)      # 20 -> Final kesintisiz
	if not fin:
		print("  BITIS NEDENI: faz %s bolum %s calisma %d/%d olu %s sahne '%s'" % [phase, STAGES[stage]["id"], my, run_id, scn.dead, scn.running])
	_chk(fin, "%s bastan sona oynandi: %.0f m yuruyerek, %d sahne, %d sirasiz deneme reddedildi, %d kez geri dondu" % [sid, scn.bot_metres - m0, scn.tested.size(), probes, scn.fails])
	if sid == "18" and role == 1:
		_chk(dyn.patients.filter(func(p): return p is CharScript and p.eyes_open() > 0.99).size() == 3, "18: uc hastanin gozleri acik")
	if sid == "16" and (not net or role == 1):
		_chk(_cond("inv:anahtarlik") and keyring_at == 3 and not early and not _dyn_need_ok_without_key(), "16.6: anahtarlik ancak elden ele gecince Alp'ta (%d olaydan sonra)" % keyring_at)
	if sid == "18" and role == 1:
		_chk(dyn.safe_open(), "18.2: kasanin kapagi ve cekmecesi sahnede acildi")
	if sid == "19" and role == 1:
		_chk(dyn.patients.all(func(p): return not p.is_visible_in_tree()) and dyn.stretchers.all(func(s): return not s.visible), "19.3: K2 bosaldi, yatakta ve sedyede kimse yok")
	for r in EVENTS.get(sid, {}):                        # olaylar sahnedeki durumdan olculur; her rolun kendi sirasi
		if net and r != role:
			continue
		var want: Array = EVENTS[sid][r]
		_chk(evs.filter(func(e): return e in want) == want and not evs.any(func(e): return String(e).begins_with("OLMADI")), "%s %s: olaylar sahnede ve sirasinda: %s" % [sid, NAMES[r], evs])
	_ack()
	if late:
		_chk(scn.fails > 0, sid + ": gec kalan/gorunen oyuncu sahneyi gecemedi, bastan aldi")
	print("SOYLENEN ", sid, " ", JSON.stringify(said.slice(0, maxi(cut, 0)) + call.map(func(c): return [NAMES[int(c["s"])], c["t"]]) + said.slice(maxi(cut, 0))))


## 9A-9C ayri bir haritada (level.gd): ayni bot ayni isinla, yuruyerek.
func _p_level(id: String) -> void:
	await get_tree().physics_frame
	if id == "out":
		await _p_out()
		return
	if id == "try":
		await _p_try()
		return
	var at := Vector3.INF
	for b in level.find_children("*", "StaticBody3D", true, false):
		if String(b.get_meta("id", "")) == id and b.is_visible_in_tree() and b.collision_layer & 2 != 0:
			at = b.get_child(0).global_position
	if not _chk_found(at, id):
		scn.dead = true
		return
	var hits: int = scn.hits
	scn.retried = 0
	await scn.bot_stand(at, id)
	var t := 0.0
	while scn.hits == hits and t < 25.0 and not scn.dead:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	scn.aim = Vector3.INF
	scn.nav = []
	_chk(scn.hits > hits, "%s: '%s' yuruyup E ile kullanildi" % [STAGES[stage]["id"], id])
	scn.dead = scn.dead or scn.hits == hits
	await _wait_for(func(): return modal == "doc", 0.6 if id != "back_panel" else 3.0)
	if modal == "doc":
		_on_escape()


func _p_go(at: Vector3) -> void:
	scn.retried = 0
	scn.aim = Vector3.INF
	scn.nav = scn.path_to(at)
	await _wait_for(func(): return scn.nav.is_empty() or scn.dead, 40.0)


## 9A, Sila: (tek bilgisayarda) once acikta bekler ve yakalanir, sonra raflarin arkasina saklanip cikar; agda sure dolmadan cikar.
func _p_out() -> void:
	_chk(chk[0]["label"] and chk[0]["plate"] and not chk[0]["out"], "9A: etiket ve plaka okundu, iceride oldugu icin is bitmedi")
	if not net:
		await _p_go(Vector3(0.6, 0, -4.6))
		_chk(await _wait_for(func(): return arsiv.caught == 1, 60.0), "9A: acikta bekleyeni Zeki gordu")
		_chk(not chk[0]["label"] and not chk[0]["plate"] and player.position.z > 0.0, "9A: yakalaninca ezber silindi, koridordan yeniden")
		await _p_level("label")
		await _p_level("btn_1")
		await _p_go(arsiv.HIDE)
		_chk(await _wait_for(func(): return arsiv.hid, 90.0) and arsiv.caught == 1, "9A: raf arkasinda Zeki gormeden gecti (yakalanma %d)" % arsiv.caught)
		_chk(absf(arsiv.door_at - 40.0) < 1.0, "9A: Zeki kapiya %.1f sn'de vardi" % arsiv.door_at)
	await _p_go(Vector3(0, 0, 0.5))
	_chk(await _wait_for(func(): return chk[0]["out"], 5.0) and arsiv.left < 0.0, "9A: cikinca gorev bitti, sayac durdu")
	_chk(level.archive_door.visible, "9A: arsiv kapisi kapandi, plakaya yeniden bakilamaz")


## Gercek G tusu. Kisa dokunus sayilmaz; uc denemeden sonra hat bir daha acilmaz; son satir hic soylenmez.
func _p_try() -> void:
	_chk(level.is_ancestor_of(player) and tries == 0 and not tried, "9A: deneme oncesi")
	_t_key(KEY_G, true)
	await get_tree().create_timer(0.3).timeout
	_t_key(KEY_G, false)
	await get_tree().create_timer(0.3).timeout
	_chk(tries == 0, "9A: kisa dokunus deneme sayilmadi")
	for k in 4:
		_t_key(KEY_G, true)
		await get_tree().create_timer(1.2).timeout
		_chk(net or k == 3 or Time.get_ticks_msec() / 1000.0 < noise_until, "9A: %d. denemede hat kum sesi" % (k + 1))
		_t_key(KEY_G, false)
		await get_tree().create_timer(1.0).timeout
	_chk(tries == 3 and tried, "9A: uc deneme, dorduncusu yok (%d)" % tries)
	_chk(not call_log.any(func(c): return String(c["t"]).contains("14 Aralık")), "9A: son satir Sila'ya soylenmedi")


func _chk_found(at: Vector3, id: String) -> bool:
	if at == Vector3.INF:
		_chk(false, "%s: '%s' gorunur degil" % [STAGES[stage]["id"], id])
	return at != Vector3.INF


func _play_level(st: int) -> void:
	var sid := String(STAGES[st]["id"])
	await _p_begin(st)
	scn.dead = false
	var m0: float = scn.bot_metres
	in_cine = false
	_cine_end()
	for r in ([role] if net else [0, 1]):
		if role != r:
			_switch_role()
		_try_start_hat()
		_chk(phase == Phase.FAZ1, "%s: gorevler bitmeden Hat acilmadi" % sid)
		if st == 0 and r == 1 and not scn.dead:            # erken dugmeler: Hat'tan once hicbir sey acilmaz
			for id in ["btn_1", "btn_2", "btn_0"]:
				await _p_level(id)
			_chk(not door_open and attempts == 0, "9A: Hat'tan once dugmeler dolabi acmiyor, deneme sayilmiyor")
		for id in STAGES[st]["auto_faz1"][r]:
			if not scn.dead:
				await _p_level(id)
	if net:
		await _wait_for(func(): return phase == Phase.HAT or (_ready_role(0) and _ready_role(1)), 200.0)
	if not net or role == 0:
		_try_start_hat()
	await _wait_for(func(): return phase == Phase.HAT and modal == "", 40.0)
	if not picked[role]:
		await _p_level("phone")
	var guard := 0
	while call_idx < CALL.size() and guard < (200 if not net else 3000) and not scn.dead:
		guard += 1
		await get_tree().create_timer(0.1).timeout
		if call_idx >= CALL.size():          # son satiri es soyledi
			break
		if in_cine:
			_cine_end()
		if not _gate_ok(call_idx):
			var k := call_idx
			_press_f()
			_chk(call_idx == k, "%s: eylem yapilmadan konusma ilerlemedi" % sid)
			if role != 1:
				if net:
					continue
				_switch_role()
			if st == 0 and CALL[call_idx]["gate"] == "door_open" and not net:
				for id in ["btn_0", "btn_1", "btn_2"]:
					await _p_level(id)
				_chk(not door_open and attempts == 1, "9A: yanlis sira dolabi acmadi, bulmaca bozulmadi")
			for id in STAGES[st]["auto_gate"][CALL[call_idx]["gate"]]:
				if not scn.dead:
					await _p_level(id)
			continue
		if not _speaker_ok(call_idx):
			continue
		match String(CALL[call_idx].get("sp", "")):
			"describe":
				_sila_describe(["tri", "ring", "bar"])
			"tiles":
				_sila_tiles(11, 3)
			_:
				_press_f()
	if role != 0 and not net:
		_switch_role()
	_press_f()
	if net:
		await _wait_for(func(): return phase == Phase.END, 20.0)
	_chk(phase == Phase.END and call_idx == CALL.size(), "%s bastan sona oynandi: %.0f m yuruyerek" % [sid, scn.bot_metres - m0])
	_ack()


func _autotest_play(tag: String = "") -> void:
	if tag == "":
		_t_begin(600.0)
	await get_tree().create_timer(0.5).timeout
	var ids: Array = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--play="):
			ids = Array(a.substr(7).split(","))
	scn.bot = true
	player.no_capture = DisplayServer.get_name() == "headless"
	scn.bot_keys = "--play-keys" in OS.get_cmdline_user_args()
	scn.shots = shots_dir != ""
	scn.bot_skip = "--play-skip" in OS.get_cmdline_user_args()
	var ts := 3.0 if scn.shots else (3.0 if scn.bot_keys else 6.0)
	Engine.time_scale = ts
	Engine.physics_ticks_per_second = int(60 * ts)
	Engine.max_physics_steps_per_frame = 32
	if scn.bot_keys:
		await _t_tap(KEY_SHIFT)
	for id in ids:
		if id == "F":                        # 20'nin ardindan kendiliginden baslar
			Engine.time_scale = 2.0
			if not in_cine and not net:
				_start_local(FINAL_IDX)
			await _watch_final()
			Engine.time_scale = ts
			continue
		var st := -1
		for i in STAGES.size():
			if String(STAGES[i]["id"]) == String(id):
				st = i
		if not _chk_stage(st, id):
			continue
		scn.tested = {}
		if st < 3:
			await _play_level(st)
			continue
		await _play_stage(st, "--play-late" in OS.get_cmdline_user_args())
	if net:                                      # son olay ese ulassin
		await get_tree().create_timer(6.0).timeout
	_t_end(("OYNAYAN BOT " if tag == "" else tag + " ") + ",".join(ids))


func _chk_stage(st: int, id: Variant) -> bool:
	if st < 0:
		_chk(false, "bolum yok: %s" % id)
	return st >= 0


# Gercek tus ve fare olaylari (Input.parse_input_event): bakis, E, kilitli kapi. Oyuncuyu noktanin onune koyar, yani yurume kaniti
# degildir; ayni tuslarla bastan sona yuruyus: --autotest-play --play-keys. Pencere gerekir.
func _t_key(k: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.physical_keycode = k
	e.pressed = down
	Input.parse_input_event(e)


func _t_tap(k: Key) -> void:
	_t_key(k, true)
	await get_tree().create_timer(0.1).timeout
	_t_key(k, false)
	await get_tree().create_timer(0.4).timeout


func _t_walk(secs: float) -> Vector3:
	var a := player.position
	_t_key(KEY_W, true)
	await get_tree().create_timer(secs).timeout
	_t_key(KEY_W, false)
	await get_tree().create_timer(0.1).timeout
	return player.position - a


func _t_go(r: int, pos: Vector3, yaw: float, pitch: float) -> void:
	role = r
	_stand(r, pos, yaw, pitch)
	_enter_role()
	_set_modal("")
	await get_tree().create_timer(0.3).timeout


func _t_stage(st: int) -> void:
	_set_modal("")
	_start_local(st)
	await _wait_for(func(): return not in_cine, 12.0)
	await get_tree().create_timer(0.3).timeout


func _autotest_input() -> void:
	_t_begin(120.0)
	if DisplayServer.get_name() == "headless":
		print("GIRDI testi pencere ister (fare yakalama ekransiz calismaz)")
		get_tree().quit(2)
		return
	await get_tree().create_timer(1.0).timeout
	await _t_stage(0)
	_chk(Input.mouse_mode == Input.MOUSE_MODE_CAPTURED, "fare oyunda yakalandi")
	var d: Vector3 = await _t_walk(1.0)
	_chk(d.z < -2.5, "W ile yurundu: %.2f m" % -d.z)
	var y0: float = player.yaw
	var mm := InputEventMouseMotion.new()
	mm.relative = Vector2(200, 0)
	Input.parse_input_event(mm)
	await get_tree().create_timer(0.1).timeout
	_chk(player.yaw - y0 < -0.3, "fare ile bakis: yaw %.2f -> %.2f" % [y0, player.yaw])
	# 9B
	await _t_stage(1)
	await _t_go(0, Vector3(0, 0.02, 3.1), -PI / 2.0, 0.45)
	await _t_tap(KEY_E)
	_chk(bool(chk[0]["clock"]), "9B saat E ile kaydi")
	await _t_go(0, Vector3(0, 0.02, 0.9), -PI / 2.0, 0.0)
	await _t_walk(0.9)
	_chk(player.position.x < 1.4, "kapali personel kapisindan gecilmiyor (x=%.2f)" % player.position.x)
	await _t_go(1, level.ROOM_C + Vector3(0.45, 0.02, -0.5), -PI / 2.0, -0.45)
	await _t_tap(KEY_E)
	_chk(letter_read and await _wait_for(func(): return modal == "doc", 3.0), "9B arka tahta E ile cekildi, mektup acildi")
	# 9C
	await _t_stage(2)
	await _t_go(0, Vector3(0, 0.02, 0.9), -PI / 2.0, 0.0)
	await _t_tap(KEY_E)
	_chk(bool(chk[0]["listen"]) and modal == "doc", "9C gunduz: kapi E ile dinlendi")
	await _t_go(0, Vector3(0.6, 0.02, 0.6), -PI / 2.0, 0.0)
	await _t_walk(0.9)
	_chk(player.position.x < 1.4, "9C aralik kapidan gecilmiyor (x=%.2f)" % player.position.x)
	await _t_go(1, Vector3(-2, 0.02, -10.2), 0.0, -0.7)
	await _t_tap(KEY_E)
	_chk(bool(chk[1]["drawer"]), "9C cekmece E ile incelendi")
	await _t_go(1, Vector3(-2.2, 0.02, -10.4), 0.0, -0.45)
	_chk(player.get_target_id() == "card_0417", "9C isin karta gidiyor")
	await _t_tap(KEY_E)
	_chk(not card_open, "9C kart Hat'tan once acilmiyor")
	_interact("binder")
	_set_modal("")
	_try_start_hat()
	await _wait_for(func(): return phase == Phase.HAT and modal == "", 40.0)
	await _t_go(0, Vector3(0, 0.02, 0.9), -PI / 2.0, 0.0)
	await _t_tap(KEY_E)
	_chk(phase == Phase.HAT and modal == "" and player.get_target_id() == "", "9C gece Hat'inda kapida dinleme yok")
	_t_end("GIRDI")
