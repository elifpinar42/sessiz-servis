"""Builds Oyun_Projesi/data/stages_early.json (chapters 1-8) from the canonical scenario.
Dialogue is never typed here: S("C1", "2.4", a, b) copies lines a..b of that scene word for word from Belgeler/.
Run: python -X utf8 tools/make_story.py      Prints every source line that no scene uses.
GAME: marks text written for the game because the source only describes it (listed in docs/SENARYO_ESLEME.md)."""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def clean(t):
    return re.sub(r"\s+", " ", t.replace("*", "")).strip()


def parse(tag):
    """scene key -> [(speaker, text)]; keys: 1.1, 19.4a, 2.tel, b5"""
    out, key = {}, None
    for ln in open(glob.glob(f"{ROOT}/Belgeler/{tag}_*.md")[0], encoding="utf-8"):
        h = re.match(r"^#{1,4} (.*)", ln)
        if h:
            t = h.group(1).replace("*", "")
            m = re.match(r"Sahne ([\dF]+\.\d+)", t) or re.match(r"Ortak Bulmaca (\d+)", t)
            if not m and ln.startswith("####"):
                continue
            key = (m.group(1) if t.startswith("Sahne") else "b" + m.group(1)) if m else ("2.tel" if t.startswith("Telefon: 2") else None)
        m = re.match(r"^\*\*(19\.4[a-d])", ln)
        if m:
            key = m.group(1)
        m = re.match(r"^> \*\*([^*:]+):\*\*(.*)", ln)
        if m and key:
            out.setdefault(key, []).append((m.group(1).split(" (")[0], clean(m.group(2))))
    return out


SRC = {t: parse(t) for t in ("C1", "C2", "C3", "C4")}
USED = set()


def pick(doc, key, a=0, b=None):
    ls = SRC[doc][key]
    b = len(ls) if b is None else b
    assert 0 <= a < b <= len(ls), (doc, key, a, b, len(ls))
    USED.update((doc, key, i) for i in range(a, b))
    return ls[a:b]


def S(doc, key, a=0, b=None):
    return [["say", w, t] for w, t in pick(doc, key, a, b)]


def C(doc, key, a=0, b=None, **extra):
    """phone call lines; stage directions in brackets are not spoken"""
    out = []
    for w, t in pick(doc, key, a, b):
        out.append({"s": 0 if w == "Sıla" else 1, "t": re.sub(r"\s+", " ", re.sub(r"\([^)]*\)", " ", t)).strip()})
    for i, e in extra.items():
        out[int(i[1:])].update(e)
    return out


def quote(doc, text):
    """a sentence the source gives in running text; must exist there word for word"""
    raw = clean(open(glob.glob(f"{ROOT}/Belgeler/{doc}_*.md")[0], encoding="utf-8").read())
    assert clean(text) in raw, text
    return text


class Ch:
    def __init__(self, id, title, **kw):
        self.d = {"id": id, "title": title, "day": "GÜNDÜZ", "hat": "", "date": "", "tasks": [[], []], "intro": ["", ""], "spawn": ["r214", "daire"],
                  "locs": [[], []], "gates": {}, "defter": "", "defter_log": "", "end": "", "choices": {}, "spots": [], "call": [], "auto_gate": {},
                  "hatloc": ["kose", "kose"], "scenes": {}, "actors": [], "autos": [], "lock": {}} | kw

    def task(self, role, mark, text, post=False):
        if post:
            self.d.setdefault("post", [[], []])[role].append([mark, text])
        else:
            self.d["tasks"][role].append([mark, text])

    def scene(self, ref, loc, beats, mark=None, flag=None, retry=None):
        sc = {"loc": loc, "beats": beats}
        if mark: sc["mark"] = mark
        if flag: sc["flag"] = flag
        if retry: sc["retry"] = retry
        self.d["scenes"][ref] = sc

    def _spot(self, t, loc, p, role, need, needm, ph, cond, **kw):
        sp = {"loc": loc, "t": t, "p": p, "role": role, "ph": ph} | kw
        if need: sp |= {"need": need, "needm": needm or "Önce listedeki bir önceki adımı tamamla."}
        if cond: sp["if"] = cond
        self.d["spots"].append(sp)

    def talk(self, ref, t, loc, x, z, role, beats, need=None, needm=None, ph="any", cond=None, flag=None, y=1.1, retry=None):
        """E on a person starts a played scene; the person is an entry of actors"""
        self._spot(t, loc, [x, y, z], role, need, needm, ph, ["!s:" + ref] + (cond or []), kind="scene", ref=ref, mark=ref, head=True, size=[0.9, 1.7, 0.9])
        self.scene(ref, loc, beats, ref, flag, retry)

    def start(self, ref, t, loc, p, role, beats, need=None, needm=None, ph="any", cond=None, flag=None, retry=None):
        """E on a place or an object starts a played scene"""
        self._spot(t, loc, p, role, need, needm, ph, ["!s:" + ref] + (cond or []), kind="scene", ref=ref, mark=ref, small=True)
        self.scene(ref, loc, beats, ref, flag, retry)

    def auto(self, ref, loc, role, beats, ph="any", cond=None, near=None, flag=None, retry=None):
        a = {"loc": loc, "ref": ref, "role": role, "ph": ph}
        if cond: a["if"] = cond
        if near: a["near"] = near
        self.d["autos"].append(a)
        self.scene(ref, loc, beats, ref, flag, retry)

    def doc(self, mark, t, loc, p, role, title, text, need=None, needm=None, ph="any", cond=None, flag=None, **kw):
        kw = {"small": True} | kw
        if flag: kw["flag"] = flag
        if mark: kw["mark"] = mark
        self._spot(t, loc, p, role, need, needm, ph, cond, kind="doc", title=title, doc=text, **kw)

    def code(self, mark, t, loc, p, role, ref, n, sol, flag, q, okmsg, badmsg, need=None, needm=None, ph="any"):
        self._spot(t, loc, p, role, need, needm, ph, None, kind="code", ref=ref, small=True, **({"mark": mark} if mark else {}))
        self.d.setdefault("codes", {})[ref] = {"n": n, "sol": sol, "flag": flag, "q": q, "okmsg": okmsg, "badmsg": badmsg}

    def choice(self, mark, t, loc, p, role, ref, q, opts, ok, flag, okmsg, badmsg, need=None, needm=None, ph="any"):
        self._spot(t, loc, p, role, need, needm, ph, None, kind="choice", ref=ref, small=True, **({"mark": mark} if mark else {}))
        self.d["choices"][ref] = {"q": q, "opts": opts, "ok": ok, "flag": flag, "okmsg": okmsg, "badmsg": badmsg}

    def actor(self, id, role, posts, ph="any", **kw):
        self.d["actors"].append({"id": id, "role": role, "ph": ph, "posts": posts} | kw)


HIDE = ["!s:-"]            # condition that is always true
Y0 = ["YIL 0", "YIL 0"]
CARD = "Kartpostal"
OUT = []


# ------------------------------------------------------------------ 1
def ch1():
    c = Ch("1", "Bölüm 1 — \"Çay Soğumadan\"", hat="17.00", date="EKİM", years=Y0, plain_call=True, mobile=[1], spawn=["r214", "daire"],
           locs=[["r214", "istasyon", "gunsalon", "terapi", "kose"], ["daire"]],
           intro=["Ekim'in ilk haftası, 07.10. Oda 214. Etrafına bak: fare. Yürü: WASD. Etkileşim: E.", "Ekim'in ilk haftası. Dairen. Sıla 17.00'da arayacak: haritayı ve rehberi hazırla."],
           end="Kitapçının artık bir adresi var: Mavi Sayfa Kitabevi — Taşlıkoy.\nGece 02.10'da koridordan bir tekerlek sesi geçti.",
           defter="Mavi Sayfa Kitabevi — Taşlıkoy", defter_log=quote("C1", "02.10 — tekerlek. Neden?"))
    for r, k, t in [(0, "uyan", "Uyan: pencere, çekmece, takvim, defter (Oda 214)"), (0, "ilac", "İlaç saati: hemşire istasyonu"), (0, "salon", "Gün salonu: Defne ve Orhan"),
                    (0, "terapi", "Terapi: Dr. Ece"), (1, "harita", "Masadaki haritaya ve rehberlere bak")]:
        c.task(r, k, t)
    c.task(0, "gece", "Oda 214, gece: sesi dinle", True)
    c.auto("uyan", "r214", 0, [["fade", 1, 0], ["hold", 1], ["amb", "vent"], ["wait", 2.5, 1], ["look", -0.5, 2.6, -4.6, 0.1], ["fade", 0, 3.0], ["wait", 1.0, 1],
        ["look", 0.0, 1.6, -4.8, 1.5], ["hold", 0], ["act", 0.0, 1.45, -4.7, "Pencereden bak"], ["say", "Sıla", quote("C1", "Her sabah aynı ağaç. Bazen ona selam veriyorum.")],
        ["act", 3.2, 0.85, -4.3, "Çekmeceyi aç"], ["doc", CARD, "Eski bir kartpostal. Üzerinde yarı silinmiş bir tabela:\n\n\"Mavi …  Sayfa\"\n\nAltında bir çapa çizimi."],
        ["act", 3.85, 1.6, -3.1, "Duvar takvimine bak"], ["toast", "Ekim. Bazı günler daire içinde."],
        ["act", -2.2, 0.95, -3.3, "Defterini al"], ["toast", "Kapağı lacivert defter artık yanında (P)."]]
        + [["face", "nehir", "player"]] + S("C1", "1.1") + [["walkw", "nehir", [[0.0, 2.3]], 1.1], ["vis", "nehir", 0], ["toast", "Görev: \"Kahvaltıya git.\""]], ph="day")
    c.d["props0"] = []
    c.talk("ilac", "NURAY", "istasyon", 1.3, -1.6, 0, S("C1", "1.2", 0, 4) + [["act", 0.85, 1.15, -1.15, "İlacı al ve iç"]] + S("C1", "1.2", 4, 6), need=["m:uyan"])
    c.doc("", "NURAY'IN CEBİ", "istasyon", [1.55, 0.95, -1.4], 0, "Anahtarlık", "Nuray'ın cebinde bir saat, bir anahtarlık. Anahtarlığın ucunda üçgen şekilli bir plaket.", cond=["m:ilac"])
    c.talk("salon", "DEFNE", "gunsalon", -2.2, -3.5, 0, S("C1", "1.3") + [["act", 1.75, 0.85, -3.35, "Orhan'ın çizdiği kâğıda bak"],
        ["doc", "Defter — üç sembol", "○     —     △\n\nHalka, çizgi, üçgen. Anlamı henüz yok."], ["act", -1.75, 0.85, -2.45, "Defne'nin köprüsüne bir ev çiz"], ["gizle", "resim/Bos", 1], ["gizle", "resim/Ev", 0], ["toast", "Defne gülmeye başlıyor."], ["wait", 1.5, 1]], need=["m:ilac"])
    c.talk("terapi", "DR. ECE", "terapi", -0.2, -2.6, 0, S("C1", "1.4"), need=["m:salon"])
    c.doc("kart", "KARTPOSTAL", "kose", [1.9, 1.0, -3.4], 0, CARD, "Ön yüz: \"Mavi … Sayfa\", bir çapa.\nArka yüz: \"…koy\" ile biten bir yer adı.\n\nAlp ekranını göremez: gördüklerini ona anlat.")
    c.d["spots"][-1].pop("mark")
    c.doc("harita", "HARİTA VE REHBERLER", "daire", [-1.2, 0.95, -3.6], 1, "Harita", "Masada açık bir harita, yanında kitabevi rehberleri. Sıla bir tabela tarif ederse dört aday arasından bul.")
    # GAME: three of the four candidates are invented; the source only says there are four and one fits
    c.choice(None, "DÖRT ADAY", "daire", [-0.4, 0.95, -3.4], 1, "aday", "Sıla'nın tarif ettiği tabela hangisi?",
             ["Mavi Kalem Kitabevi — Kumtepe · mavi tabela, çapa logosu", "Beyaz Sayfa Kitabevi — İncekoy · beyaz tabela, çapa logosu", "Mavi Sayfa Kitabevi — Taşlıkoy · mavi tabela, çapa logosu", "Mavi Yelken Kitabevi — Çamlıkoy · mavi tabela, yelken logosu"],
             2, "f_kart", "Mavi Sayfa Kitabevi — Taşlıkoy. Bunu Sıla'ya söyle.", "Tarif tutmuyor: mavi tabela, çapa ve \"…koy\" ile biten bir yer aynı kartta olmalı.", ph="hat")
    call = C("C1", "1.5")
    call[13]["gate"] = "f_kart"
    c.d["gates"]["13"] = "Dört aday arasından Sıla'nın tarif ettiği kitabevini bul (masa)."
    c.d["call"] = call
    c.auto("gece", "r214", 0, [["night", 1], ["amb", "vent"], ["act", 0.0, 1.45, -4.7, "Pencereden ağaca bak"], ["snd", "car"], ["wait", 1.5], ["near", 0.0, 2.0, 0.8, "Kapıya yaklaş ve dinle"], ["snd", "car"], ["wait", 5.0]]
        + S("C1", "1.6") + [["act", -2.2, 0.95, -3.3, "Defter'e yaz"], ["doc", "Defter", "02.10 — tekerlek. Neden?"], ["fade", 1, 1.5], ["night", 0]], ph="after")
    c.actor("nehir", 0, [["r214", 1.7, 0.6, 60, "idle", ["!s:uyan"]], ["gunsalon", -0.6, -1.3, 20, "idle", ["s:uyan", "!s:gece"]]])
    c.actor("nuray", 0, [["istasyon", 1.3, -1.6, 180, "idle"]])
    c.actor("meltem", 0, [["istasyon", -1.6, -3.2, 180, "idle"]])
    c.actor("defne", 0, [["gunsalon", -2.2, -3.55, 180, "sit"]])
    c.actor("orhan", 0, [["gunsalon", 2.3, -4.55, 180, "sit"]])
    c.actor("ece", 0, [["terapi", -0.2, -2.62, 200, "sit"]])
    return c


# ------------------------------------------------------------------ 2
def ch2():
    c = Ch("2", "Bölüm 2 — \"Çarşaf Yeni\"", hat="17.00", date="KASIM", years=Y0, plain_call=True, mobile=[1], spawn=["yemekhane", "ofis"],
           locs=[["yemekhane", "r216", "istasyon", "gunsalon", "zemin", "merdiven", "kose"], ["ofis", "daire"]],
           intro=["Ekim sonu, 08.00. Yemekhane. Defne'nin yeri boş.", "Belediye imar arşivi. Sıla'nın telefonda anlattığı \"Sükûn\", \"3-B\" ve gece tekerlek sesi aklında: ruhsatı ve planı bul."],
           end="Defne \"nakledildi\", sonra \"hiç olmadı\". Çarşafı yeni, çöp sepeti bomboş.\nSıla'nın dosyasında Alp'ın adı beyaz düzeltme sıvısıyla silinmiş.",
           defter="Gizli kod: \"kırmızı çay\"", defter_log=quote("C1", "Beni görünmez yapıyorlar."))
    for r, k, t in [(0, "bos", "Yemekhane: Defne nerede?"), (0, "oda216", "Oda 216'ya bak"), (0, "celiski", "Hemşire istasyonunda bir daha sor"), (0, "orhan2", "Gün salonu: Orhan'a sor"),
                    (0, "ucgen", "216'daki çöp sepetine yeniden bak"), (0, "arsiv2", "18.20, zemin kat: arşiv kapısını dinle"), (0, "kutu", "Merdiven: taşınan kutular"), (0, "dosya", "Hemşire istasyonu boşken dosyana bak"),
                    (1, "ruhsat", "Hastanenin ruhsat dosyasını bul"), (1, "plan", "Resmî inşaat planını bul"), (1, "ilan", "Gece vardiyası ilanlarına bak")]:
        c.task(r, k, t)
    c.talk("bos", "MELTEM", "yemekhane", 0.3, -1.6, 0, S("C1", "2.1"))
    c.start("oda216", "ODA 216", "r216", [-1.3, 1.0, -2.6], 0, [["act", -1.9, 0.8, -3.5, "Yatağa bak"], ["toast", "Yatak yapılmış. Çarşaf yeni."], ["act", 2.2, 0.85, -4.35, "Dolaba bak"], ["toast", "Dolap boş. Duvarda eskiden asılı resim yok."],
        ["act", 1.3, 0.35, -4.3, "Çöp sepetine bak"], ["toast", "Bomboş. Oysa hep Defne'nin kâğıt parçalarıyla dolu olurdu."], ["act", 0.0, 1.0, -4.75, "Pencere pervazına bak"],
        ["doc", "Pervaz", "Kurşun kalemle, kâğıtsız, doğrudan duvara kazınmış küçük bir köprü.\n\nDefne'nin imzası."]], need=["m:bos"])
    c.talk("celiski", "AYSEL", "istasyon", 0.9, -1.5, 0, S("C1", "2.2", 0, 2) + [["place", "nuray", "istasyon", 3.2, -3.3, 120], ["walkw", "nuray", [[2.2, -1.7]], 1.0], ["face", "nuray", "aysel"]] + S("C1", "2.2", 2)
        + [["choice", "Nuray gülümsüyor. Ne yaparsın?", ["Israr et", "Sessiz kal", "Konuyu değiştir"], ["Nuray'ın bakışı üzerinde bir an fazla kalıyor.", "", ""]]], need=["m:oda216"])
    c.talk("orhan2", "ORHAN", "gunsalon", 2.3, -4.5, 0, S("C1", "2.3") + [["act", 1.6, 0.95, -3.4, "Kendi bilekliğinin bandını kaldır"], ["pov", "bileklik_halka", [0.0, -0.022, -0.135], [66, 0, 0], 1.0], ["wait", 1.8, 1], ["olay", "bant halka", "pov", "goz", 0.3], ["pov", ""], ["doc", "Bileklik", "Bandın altında küçük bir yapışkan: ○ halka.\n\nNehir'inkinde de ○."]], need=["m:celiski"])
    c.start("ucgen", "ÇÖP SEPETİNİN DİBİ", "r216", [1.3, 0.35, -4.3], 0, [["cam", [1.3, 0.92, -4.22], [1.31, 0.03, -4.44], 1.8, 1], ["olay", "sepet dibi", "esya:sepet/Etiket", [1.32, 0.02, -4.42], 0.08], ["camoff"], ["doc", "Yapışkan", "Sepetin dibinde eski bir yapışkan parçası: △\n\nHalka, çizgi, üçgen: gruplama. Defne en son △ olmalı."]], cond=["s:oda216"], need=["m:orhan2"], needm="Sepet boş görünüyor.")
    c.start("arsiv2", "ARŞİV KAPISI", "zemin", [1.2, 1.4, -11.6], 0, [["near", 0.95, -11.4, 0.7, "Kapının kenarında dur ve dinle"], ["hold", 1]] + S("C1", "2.4") + [["hold", 0], ["toast", "Kapının yanında bir gölge: biri çıkıyor!"],
        ["hide", [-1.5, -11.75, -0.55, -10.7], "zeki", "Rafların arasına çekil"], ["snd", "step"], ["wait", 6.0], ["place", "zeki", "zemin", 1.15, -12.6, 90], ["walkw", "zeki", [[0.2, -13.0], [0.2, -18.0], [0.2, -24.0]], 1.5], ["vis", "zeki", 0], ["unhide"],
        ["prop", "kart", "kart_zk3", 0.3, 0.006, -13.6, 12, 1.0], ["act", 0.3, 0.12, -13.6, "Yere düşen karta bak"], ["cam", [0.3, 0.42, -13.38], [0.3, 0.0, -13.6], 1.4, 1], ["wait", 0.8, 1], ["camoff"], ["doc", "Arşiv kartı", "Zeki'nin düşürdüğü arşiv kartı. Alamazsın; yalnızca üzerindeki yazıyı görürsün:\n\nZK-3"], ["unprop", "kart"],
        ["doc", "Defter", "\"ilk grup\" · \"yedi dosya\" · \"perşembe\" · \"Sükûn\" · \"onay\"\n\nCümle tamamlanmıyor."]], need=["m:ucgen"],
        retry=[["vis", "zeki", 0], ["goto", "zemin", 0.0, -9.0, 0]])
    c.auto("kutu", "merdiven", 0, [["place", "nuray", "merdiven", -0.2, 0.2, 40], ["attach", "nuray", "koli_arabasi", 0.0, -0.88, 1.0], ["kavra", "nuray", 0.19, 0.94, -0.42, 5.0], ["walkw", "nuray", [[-1.6, -2.6], [-1.75, -4.2]], 0.9], ["kavradi", "nuray", "Nuray kolileri iter"], ["wait", 0.6],
        ["snd", "step"], ["vis", "nuray", 0], ["act", -2.2, 1.4, -4.2, "Kapıya bak"], ["doc", "3-B", "\"3-B Fizik Tedavi — Kapalı\"\n\nKoliler mavi etiketli. Nuray kapıyı arkasından kapattı.\nBu kapıyı hiç açık görmedin."]], ph="day", cond=["m:arsiv2"])
    c.start("dosya", "HASTA DOSYALARI", "istasyon", [-1.6, 1.2, -2.3], 0, [["night", 1], ["act", -1.0, 1.25, -2.3, "Kendi dosyanı aç"],
        ["doc", "Dosya — Sıla", "Kapak: V-2144/K\n\nAcil durumda aranacak kişi: beyaz düzeltme sıvısıyla silinmiş, yerine kalemle \"—\" yazılmış.\nZiyaretçi: yok"]] + S("C1", "2.7") + [["doc", "Defter", "Beni görünmez yapıyorlar."], ["night", 0]], need=["m:kutu"])
    c.doc("ruhsat", "RUHSAT DOSYASI", "ofis", [-3.3, 1.2, -1.0], 1, "Ruhsat", "Hastanenin ruhsat dosyası.")
    c.doc("plan", "RESMÎ PLAN", "ofis", [0.6, 0.95, -3.3], 1, "Resmî inşaat planı", "3-B Fizik Tedavi'nin yanında, bodrum kat için yalnızca:\n\nkazan dairesi + depo", need=["m:ruhsat"], needm="Önce ruhsat dosyasını bul.", flag="f_plan")
    c.start("ilan", "BİLGİSAYAR — İLANLAR", "ofis", [2.95, 1.0, -0.8], 1, [["cam", [2.38, 1.13, -0.8], [3.0, 1.075, -0.8], 2.2, 1], ["olay", "ilan ekrani", "esya:bilgisayar", [3.0, 0.79, -0.8], 0.03], ["camoff"],
        ["doc", "Gece vardiyası ilanları", "Hastanenin gece vardiyası iş ilanları.\n\n\"Sessiz gece servisi\" ifadesi yok. Bir eksik olarak kaydettin."]], need=["m:plan"], needm="Önce planı bul.")
    c.d["call"] = C("C1", "2.tel")
    c.actor("meltem", 0, [["yemekhane", 0.3, -1.6, 180, "idle", ["!s:oda216"]]])
    c.actor("nehir", 0, [["yemekhane", -1.5, -1.3, -60, "idle", ["!s:oda216"]]])
    c.actor("aysel", 0, [["istasyon", 0.9, -1.5, 180, "idle", ["!s:celiski"]]])
    c.actor("nuray", 0, [["istasyon", 0, 0, 0, "idle", ["s:-"]]])
    c.actor("zeki", 0, [["zemin", 0, 0, 0, "idle", ["s:-"]]])
    c.actor("orhan", 0, [["gunsalon", 2.3, -4.55, 180, "sit"]])
    return c


# ------------------------------------------------------------------ 3
def ch3():
    c = Ch("3", "Bölüm 3 — \"On Metre\"", hat="17.00", date="KASIM", years=Y0, plain_call=True, mobile=[1], spawn=["r214", "ofis"], hatloc=["bahce", "ofis"],
           locs=[["r214", "zemin", "kat2", "kose", "bahce"], ["ofis"]],
           intro=["Kasım. Defterini aç: Çelişki Panosu iki kartı bağlar, bir soru doğar.", "İmar arşivi. Resmî planda zemin kat koridorunu ölç; Sıla karoları sayacak."],
           end="Resmî planda olmayan on metre: boyası farklı duvarın arkasından havalandırma sesi geliyor.\nGece koridordan geçen arabanın bir adı var: Sessiz Servis. Sıla'nın bilekliğindeki işaret artık çizgi.",
           defter="Sessiz Servis", defter_log="Sessiz Servis.")
    for r, k, t in [(0, "pano", "Defter: Çelişki Panosu (Oda 214)"), (0, "nehir3", "Gece: Nehir'le konuş"), (0, "karo", "Zemin kat: yemekhane kapısından bahçe kapısına karoları say"), (0, "duvar", "Farkın olduğu duvarı bul (Alp farkı bulunca)"),
                    (0, "servis", "02.10: kapı aralığından bak (2. kat)"), (0, "cay3", "Dinlenme köşesi: Aysel"), (0, "ece3", "Gece, aşağı kat: arşivin önü"), (0, "cemal3", "Bahçe: Cemal Bey"), (0, "cizgi", "Sabah: bilekliğine bak (Oda 214)"),
                    (1, "olcu", "Planda aynı koridoru ölç"), (1, "fark", "Sıla'nın karo sayısıyla farkı bul")]:
        c.task(r, k, t)
    q = "Hangi kartı bağlarsın?\n\n"
    A, B2, D = "Defne \"hiç olmadı\"", "Defne'nin çöp sepeti", "Perşembe"
    bad = "Bu iki kart bir soru doğurmuyor. Başka bir kart dene."
    c.start("pano", "DEFTER — ÇELİŞKİ PANOSU", "r214", [-2.2, 0.95, -3.3], 0, [
        ["link", q + "[Defne \"nakledildi\"] + …", [B2, A, D], 1, quote("C1", "Kim yalan söylüyor?"), bad],
        ["link", q + "[Üçgen yapışkan] + …", [D, A, B2], 2, quote("C1", "Üçgen gidenlerdir."), bad],
        ["link", q + "[İlk grup, yedi dosya] + …", [D, B2, A], 0, quote("C1", "Bir takvim var."), bad]])
    c.talk("nehir3", "NEHİR", "r214", 1.7, 0.3, 0, [["night", 1]] + S("C1", "3.2") + [["toast", "Defter: Mine → Defne → ?"], ["night", 0]], need=["m:pano"])
    c.scene("yuru", "zemin", [["toast", "Karolar 60 cm. Yemekhane kapısından bahçe kapısına kadar say."], ["near", 0.0, -0.8, 0.7, "Yemekhane kapısından başla"], ["near", 0.0, -32.9, 0.6, "Karoları sayarak bahçe kapısına yürü"]], flag="f_yuru")
    c._spot("KAROLAR", "zemin", [0.6, 0.5, -0.6], 0, ["m:nehir3"], None, "any", ["!s:yuru"], kind="scene", ref="yuru", small=True)
    c.code("karo", "KAÇ KARO?", "zemin", [0.0, 1.3, -33.3], 0, "karo", 2, "56", "f_karo", "Yemekhane kapısından bahçe kapısına kaç karo saydın?", "56 karo. Bunu Alp'a söyle.", "Emin değilsin. Bir daha say.", need=["f_yuru"], needm="Önce yemekhane kapısından buraya kadar sayarak yürü.")
    c.start("duvar", "BOYASI FARKLI DUVAR", "zemin", [1.4, 1.4, -19.2], 0, [["act", 1.4, 1.8, -20.4, "Kapatılmış levhaya bak"], ["toast", "Eski bir levha: \"Fizik Tedavi — Kapalı\""], ["near", 1.0, -18.2, 0.7, "Duvara yaklaş, dinle"], ["amb", "vent"], ["wait", 2.5]]
        + S("C1", "3.3") + [["amb", "oda"]], need=["m:karo", "f_fark"], needm="Alp farkı bulmadan nereye bakacağını bilmiyorsun.")
    retry = [["vis", "nuray", 0], ["vis", "aysel", 0], ["goto", "kat2", 0.4, -6.4, 0]]
    c.auto("servis", "kat2", 0, [["night", 1], ["near", 1.05, -7.6, 0.6, "214'ün kapı aralığına geç"], ["snd", "car"], ["hide", [0.5, -9.0, 1.6, -6.4], "nuray", "Kapı aralığında kal; sessiz ol"], ["wait", 2.5],
        ["place", "aysel", "kat2", -0.7, 3.0, 0], ["attach", "aysel", "araba_servis", 0.0, -0.80, 1.0, 180], ["attach", "aysel", "battaniye", 0.0, -0.80, 1.0, 180], ["attach", "aysel", "@hasta_k", -0.40, -0.62, 1.0], ["kavra", "aysel", 0.18, 0.98, -0.40, 5.0], ["place", "nuray", "kat2", 0.1, 3.2, 0], ["snd", "car"],
        ["walk", "aysel", [[-0.7, -13.0]], 1.05], ["walk", "nuray", [[0.0, -13.0]], 1.05], ["wait", 5.0], ["kavradi", "aysel", "Aysel arabayi iter"]] + S("C1", "3.4", 0, 3) + [["snd", "car"], ["walkw", "nuray", [[0.0, -13.2]], 1.3], ["vis", "aysel", 0], ["vis", "nuray", 0], ["unhide"]]
        + S("C1", "3.4", 3) + [["toast", "Araba asansöre değil, zemin kat merdivenine gitti."], ["doc", "Defter", "Sessiz Servis."], ["night", 0]], ph="day", cond=["m:duvar"], retry=retry)
    c.talk("cay3", "AYSEL", "kose", -0.4, -3.4, 0, [["night", 1]] + S("C1", "3.5", 0, 3) + S("C1", "3.5", 3) + [["night", 0]], need=["m:servis"])
    c.auto("ece3", "zemin", 0, [["night", 1], ["place", "ece", "zemin", 1.1, -12.6, 90], ["tut", "ece", "klasor_duz", [-0.07, -0.05, -0.028], [90, 0, 0], 1.0], ["reach", "ece", "r", "on:ece:0.10:1.10:-0.33", 0.1], ["walkw", "ece", [[0.3, -12.4], [0.2, -9.5]], 1.2],
        ["near", 0.0, -7.4, 1.6, "Arşivden çıkan kişiye yaklaş"], ["look", 0.2, 1.2, -9.5, 0.5], ["olay", "klasor Ece'de", "el:ece", "on:ece:0.10:1.10:-0.33", 0.06], ["cam", [0.0, 1.45, -8.45], [0.2, 1.18, -9.5], 0.5, 1], ["reach2", "ece", "r", "on:ece:-0.02:1.16:-0.19", 1.1, [-0.03, -0.06, 0.085]],
        ["olay", "klasor cekette", "el:ece", "on:ece:-0.02:1.16:-0.19", 0.06], ["camoff"], ["face", "ece", "player"], ["wait", 0.6]]
        + S("C1", "3.6") + [["walkw", "ece", [[-0.9, -8.0], [-0.9, -2.0], [0.0, -0.6]], 1.4], ["vis", "ece", 0], ["night", 0]], ph="day", cond=["m:cay3"])
    c.auto("cemal3", "bahce", 0, [["tut", "cemal", "butce_sk", [-0.10, 0.02, 0.02], [38, 0, 0], 1.0], ["reach", "cemal", "rl", ["on:cemal:0.12:1.06:-0.36", "on:cemal:-0.12:1.06:-0.36"], 0.1], ["near", 1.0, -2.6, 0.9, "Ayaküstü kulak ver"], ["look", 2.1, 1.15, -4.1, 0.5],
        ["olay", "sayfalar Cemal'de", "el:cemal", "on:cemal:0.12:1.06:-0.36", 0.06], ["cam", [2.18, 1.62, -3.92], [2.03, 1.03, -4.21], 2.4, 1], ["camoff"], ["say", "Cemal", quote("C1", "…SK kalemini yine kısmayalım, Başhekim memnun kalır.")], ["wait", 1.0]], ph="day", cond=["m:ece3"])
    c.start("cizgi", "BİLEKLİĞİN", "r214", [-1.9, 0.9, -3.0], 0, [["act", -1.2, 1.0, -3.6, "Bandı kaldır"], ["pov", "bileklik_cizgi", [0.0, -0.022, -0.135], [66, 0, 0], 1.0], ["wait", 1.8, 1], ["olay", "bant cizgi", "pov", "goz", 0.3], ["pov", ""], ["doc", "Bileklik", "Bandın altındaki yapışkan artık halka değil: — çizgi.\n\nNehir'inki hâlâ ○."]] + S("C1", "3.8"), need=["m:cemal3"], cond=["m:cemal3"])
    c.doc("olcu", "RESMÎ PLAN — ZEMİN KAT", "ofis", [0.6, 0.95, -3.3], 1, "Zemin kat koridoru", "Ölçek çizgisine göre yemekhane kapısı ile bahçe kapısı arası:\n\n24 m", flag="f_plan")
    c.code("fark", "FARKI HESAPLA", "ofis", [2.7, 1.0, -1.2], 1, "fark", 3, "9,6", "f_fark", "Sıla'nın saydığı karo × 60 cm, eksi plandaki 24 m. Fark kaç metre? (ör. 4,5)", "9,6 m. Yaklaşık on metre; arşiv ile depo arasındaki duvarda kalıyor. Sıla'ya söyle.", "Bu fark tutmuyor. Sıla'ya karo sayısını yeniden sor.",
           need=["m:olcu", "f_karo"], needm="Önce planı ölç; sonra Sıla'nın karo sayısı gerekli.")
    c.d["call"] = C("C1", "3.9")
    c.actor("nehir", 0, [["r214", 1.7, 0.3, 60, "idle"]])
    c.actor("aysel", 0, [["kose", -0.4, -3.4, 180, "idle", ["s:servis", "!s:cay3"]]])
    c.actor("nuray", 0, [["kat2", 0, 0, 0, "idle", ["s:-"]]])
    c.actor("ece", 0, [["zemin", 0, 0, 0, "idle", ["s:-"]]])
    c.actor("cemal", 0, [["bahce", 2.4, -4.0, 60, "talk", ["s:ece3", "!s:cemal3"]]])
    c.actor("yetkili", 0, [["bahce", 1.3, -4.6, -120, "idle", ["s:ece3", "!s:cemal3"]]], c="tuna")
    return c


# ------------------------------------------------------------------ 4
def ch4():
    c = Ch("4", "Bölüm 4 — \"Aramayan Telefon\"", hat="17.00", date="ARALIK", years=Y0, plain_call=True, mobile=[1], spawn=["r214", "daire"], hatloc=["bahce", "daire"], alias=["s:gece4", "Nehir"],
           locs=[["r214", "gunsalon", "kat2", "bahce", "koridor", "hhodasi"], ["daire", "hhodasi"]],
           intro=["Aralık. Oda 214. Defterinin sayfalarını kopyaladın; dolabın arka tahtası gevşek.", "13 Aralık. Dairen. Sıla 17.00'da arayacak."],
           end="Bir yıl sonra.", defter="Yarın aynı saatte", defter_log="Yazılı bıraktım. Çıkınca ikimiz bakarız.")
    c.task(0, "iz", "Oda 214: iz bırak")
    c.task(0, "orhan4", "Gün salonu: Orhan")
    for r, k, t in [(0, "gece4", "02.10 (Oda 214)"), (0, "nehir4", "14 Aralık, sabah: Oda 214"), (0, "kayit", "Başhekim odası"), (1, "bekle", "14 Aralık, 17.00: telefonu bekle (daire)"), (1, "kayita", "Başhekim odası")]:
        c.task(r, k, t, True)
    c.talk("iz", "NEHİR", "r214", 1.7, 0.3, 0, S("C1", "4.1", 0, 6) + [["act", 3.3, 1.0, -2.1, "Dolabın arka tahtasının ardına Not-1'i bırak"], ["toast", "Dosya fotokopileri ve bir açıklama artık tahtanın ardında."],
        ["act", -2.2, 0.95, -3.3, "Defter'e yaz: anahtarın yeri"], ["doc", "Defter", "Aysel'in nöbet çizelgesi: \"saatin arkasındaki ince çubuk\""], ["act", 3.3, 1.5, -2.1, "Dolabın iç kapağına üç sembolü çiz"], ["doc", "Dolap kapağı", "○   —   △\n\nSırası eksik: henüz bilmiyorsun."]]
        + S("C1", "4.1", 6), flag="f_not1")
    c.talk("orhan4", "ORHAN", "gunsalon", 2.3, -4.5, 0, S("C1", "4.2"), need=["m:iz"])
    c.d["call"] = C("C1", "4.3")
    knob = ["near", 0.0, 2.1, 0.75, "Kapıya git"]
    c.auto("gece4", "r214", 0, [["fade", 1, 0.8], ["night", 1], ["goto", "r214", -2.0, -3.2, 180], ["amb", "vent"], ["fade", 0, 2.0], ["snd", "car"], ["wait", 4.0], ["toast", "Araba bu kez durdu: 214'ün önünde. Kapının altından bir gölge geçiyor."],
        ["choice", "Ne yaparsın?", ["Kapıya git", "Yatakta kal"], ["", "Bir süre yatakta kalıyorsun. Sonra kalkıyorsun."]], knob, ["place", "aysel", "r214", 0.0, 2.75, 0], ["hold", 1], ["look", 0.0, 1.5, 2.75, 0.8]] + S("C1", "4.4", 0, 5)
        + [["hold", 0], ["act", 2.9, 0.9, 0.6, "Uyuyan Nehir'e bak"], ["wait", 1.5], ["act", 3.3, 1.0, -2.1, "Dolabın içindeki notu düzelt"], ["fade", 1, 0.8], ["night", 0], ["vis", "aysel", 0], ["goto", "kat2", 0.9, -8.0, 90], ["night", 1],
           ["place", "nuray", "kat2", -0.6, -5.4, 180], ["fade", 0, 1.0], ["walkw", "nuray", [[-0.3, -6.8]], 1.0], ["face", "nuray", "player"], ["hold", 1]] + S("C1", "4.4", 5, 8) + [["hold", 0], ["walk", "nuray", [[-0.3, 2.4]], 1.2], ["near", 0.0, 1.6, 1.0, "Nuray'la yürü"],
           ["fade", 1, 0.8], ["goto", "koridor", 0.0, 6.5, 0], ["place", "nuray", "koridor", 0.4, 4.6, 0], ["glow", 1], ["fade", 0, 1.2], ["walk", "nuray", [[0.4, -5.4]], 1.2], ["near", -0.6, -7.6, 0.8, "Boyası farklı duvara yürü"], ["hold", 1],
           ["fade", 1, 2.5], ["amb", ""], ["vis", "nuray", 0], ["glow", 0], ["snd", "step"], ["wait", 2.5], ["ring", 1], ["wait", 5.0], ["ring", 0], ["snd", "car"], ["wait", 4.5]] + S("C1", "4.4", 8) + [["wait", 2.5], ["night", 0]], ph="after")
    c.auto("nehir4", "r214", 0, [["fade", 1, 0], ["goto", "r214", 2.0, 0.4, 60], ["prop", "koli", "cardboard_box_01", -2.0, 0.0, -2.0, 15, 1.0], ["amb", "vent"], ["fade", 0, 3.0], ["act", -2.4, 0.85, -3.4, "Sıla'nın yatağına bak"]] + S("C1", "4.5", 0, 1)
        + [["act", -2.0, 0.5, -2.0, "Koliye bak"], ["toast", "Sıla'nın eşyaları."], ["act", 0.0, 1.45, -4.7, "Pencereden bak"], ["toast", "Aynı ağaç. Kar eriyor."], ["act", 3.3, 1.0, -2.1, "Dolaba bak"], ["toast", "Arka tahta dokunulmadan duruyor."],
           ["place", "nuray", "r214", 0.0, 2.6, 0], ["place", "meltem", "r214", -0.9, 2.6, 0], ["walkw", "nuray", [[0.2, 0.9]], 0.9], ["face", "nuray", "player"]] + S("C1", "4.5", 1) + [["fade", 1, 1.5]], ph="after", cond=["s:gece4"])
    pen = [["fade", 1, 0.6], ["goto", "hhodasi", 0.0, 1.5, 0], ["prop", "dosya", "clipboard", -1.0, 0.79, -3.35, 0, 1.0], ["prop", "kalem", "stationery_supplies", -0.72, 0.79, -3.3, 0, 1.0], ["cam", [-0.95, 1.30, -2.98], [-0.95, 0.79, -3.36], 0.1], ["fade", 0, 1.5], ["snd", "pen"],
           ["text", quote("C1", "Ölüm nedeni: Kasten ilaç alımı (intihar). Müdahale: Yetersiz. Soruşturma: Gerekli görülmemiştir."), 7.0], ["snd", "pen"]] + S("C1", "4.7") + [["fade", 1, 2.5], ["camoff"], ["amb", ""], ["wait", 2.0, 1], ["text", quote("C1", "Bir yıl sonra."), 4.0]]
    c.auto("kayit", "hhodasi", 0, pen, ph="after", cond=["s:nehir4"])
    beats = [["clock", "17.00"], ["amb", ""], ["near", -1.0, -1.9, 0.9, "Masaya geç"]]
    for tm, y, tx in [("17.00", None, None), ("17.30", [-2.4, 1.0, 0.4], "Çaydanlığı kaynat"), ("17.55", [-1.5, 0.9, -3.6], "Haritayı çevir"), ("18.10", [-0.8, 0.9, -3.5], "Telefona bak")]:
        beats += [["clock", tm], ["wait", 14.0, 1]] + ([["act", *y, tx]] if tx else [])
    c.auto("bekle", "daire", 1, beats + [["wait", 8.0, 1], ["clock", "18.15"], ["ring", 1], ["act", -0.8, 0.9, -3.5, "Telefonu aç — bilinmeyen numara"], ["gizle", "telefon", 1], ["ring", 0]] + S("C1", "4.6")
        + [["snd", "step"], ["slow", 0.5], ["act", -0.8, 0.9, -3.5, "Telefonu masaya koy"], ["gizle", "telefon", 0], ["wait", 4.0, 1], ["slow", 1.0], ["clock", ""]], ph="after")
    c.auto("kayita", "hhodasi", 1, pen, ph="after", cond=["s:bekle"])
    c.d["lock"]["hhodasi"] = [["call"], "Şimdi oraya gidemezsin."]
    c.actor("nehir", 0, [["r214", 1.7, 0.3, 60, "idle", ["!s:orhan4"]]])
    c.actor("orhan", 0, [["gunsalon", 2.3, -4.55, 180, "sit"]])
    for i in ("aysel", "nuray", "meltem"):
        c.actor(i, 0, [["r214", 0, 0, 0, "idle", ["s:-"]]])
    return c


# ------------------------------------------------------------------ 5
def ch5():
    c = Ch("5", "Bölüm 5 — \"Son Görülme\"", no_hat=True, date="KASIM", years=["YIL 0", "YIL 1"], spawn=["istasyon", "daire"], locs=[["istasyon", "gunsalon", "r209", "kose"], ["daire", "ofis"]],
           intro=["3 Kasım. Sakin bir gün. Mine'nin eski odası: 209.", "Bir yıl sonra. Dairen, sabah."],
           end="Bir yıllık hesaptan gelen mesaj: \"Hastanede her şey göründüğü gibi değil.\"\nİki ekranda aynı anda telefon çalıyor.", defter_log=quote("C2", "Mine — 17 Eylül — △."))
    for r, k, t in [(0, "ilac5", "Sabah ilacı (istasyon)"), (0, "orhan5", "Gün salonu: Orhan"), (0, "mine", "Oda 209: Mine'nin izi"), (0, "kose5", "02.15: dinlenme köşesi"),
                    (1, "sabah", "Sabah (daire)"), (1, "mesaj", "11 Kasım, 02.10: mesaj"), (1, "tuna5", "İmar arşivi: haber"), (1, "calar", "02.10: telefon (daire)")]:
        c.task(r, k, t)
    c.start("ilac5", "İLAÇ", "istasyon", [0.4, 1.25, -2.3], 0, [["act", 0.4, 1.25, -2.3, "İlacı iç"], ["wait", 1.0, 1]])
    c.talk("orhan5", "ORHAN", "gunsalon", 2.3, -4.5, 0, [["say", "Orhan", quote("C1", "Halka bekler, çizgi izler, üçgen gider.")]], need=["m:ilac5"])
    c.start("mine", "RADYATÖR KAPAĞI", "r209", [1.0, 0.5, -4.75], 0, [["act", 1.0, 0.5, -4.75, "Kapağın altına bak"], ["doc", "Radyatörün altı", "Küçük bir yapışkan: △\n\nYanında tırnakla kazınmış: 17.9"]] + S("C2", "5.2") + [["doc", "Defter", "Mine — 17 Eylül — △."]], need=["m:orhan5"])
    c.auto("kose5", "kose", 0, [["night", 1], ["toast", "02.15. Uykun yok. Aysel'in çay önerisini geri çevirdin."], ["near", 0.3, -3.6, 1.0, "Duvar telefonuna yaklaş"], ["snd", "car"], ["wait", 3.0], ["fx", "tik"], ["ring", 1], ["act", 0.6, 1.45, -4.6, "Ahizeyi kaldır"], ["ring", 0], ["fade", 1, 0.5]], cond=["m:mine"])
    c.start("sabah", "İKİ FİNCAN", "daire", [-2.6, 1.05, 0.4], 1, [["act", -2.6, 1.05, 0.4, "İki fincanı da yıka, birini yerine koy"], ["act", 3.35, 1.5, -0.8, "Takvime bak"], ["toast", "14 Aralık daire içine alınmış değil. Bilerek işaretlemedin."], ["act", 2.35, 0.95, -2.2, "Çekmeceyi aç"], ["toast", "Taşlıkoy otobüs bileti."],
        ["act", 1.6, 1.5, -4.3, "Pencereden bak"]] + S("C2", "5.1"))
    c.start("mesaj", "TELEFON", "daire", [-0.8, 0.95, -3.5], 1, [["night", 1], ["clock", "02.10"], ["fx", "tik"], ["act", -0.8, 0.95, -3.5, "Mesajı aç"], ["doc", "Sıla — 02.10", quote("C2", "Beni gerçekten tanıdığını düşünüyorsan, sana anlattığım şeyleri hatırla. Hastanede her şey göründüğü gibi değil.") + "\n\nProfil: boş çerçeve\nSon görülme: bir yıl önce, 13 Aralık"],
        ["act", -0.8, 0.95, -3.5, "Yaz: \"Kimsin?\""], ["toast", "İletilmedi."], ["act", -0.8, 0.95, -3.5, "Yaz: \"Kırmızı çay?\""], ["wait", 2.5, 1], ["toast", "Cevap yok."], ["act", -0.8, 0.95, -3.5, "Numarayı ara"], ["toast", quote("C2", "Abone şu anda kullanılmamaktadır.")], ["wait", 2.0, 1]]
        + S("C2", "5.3") + [["night", 0], ["clock", ""]], need=["m:sabah"])
    c.talk("tuna5", "TUNA", "ofis", 1.9, -2.4, 1, [["act", 0.6, 0.95, -3.22, "Haber kupürüne bak"], ["cam", [0.6, 1.07, -3.13], [0.6, 0.795, -3.221], 2.2, 1], ["olay", "haber kupuru", "esya:kupur", [0.6, 0.793, -3.22], 0.03], ["camoff"], ["doc", "Haber kupürü", quote("C2", "Özel bir psikiyatri hastanesinde genç hasta ölümü: Soruşturmaya gerek görülmedi.") + "\n\nAltında hastane müdürlüğünün açıklaması: Cemal Bey imzalı.\nFotoğrafta hastanenin çıkış kapısı; arkada bir ağaç ve bir su deposu."]] + S("C2", "5.4"), need=["m:mesaj"])
    c.auto("calar", "daire", 1, [["night", 1], ["clock", "02.10"], ["amb", ""], ["near", -0.9, -2.2, 1.0, "Telefonun başında bekle"], ["wait", 5.0, 1], ["fx", "tik"], ["ring", 1], ["act", -0.8, 0.95, -3.5, "Telefona uzan"], ["gizle", "telefon", 1], ["ring", 0], ["fade", 1, 0.5], ["clock", ""]], cond=["m:tuna5"])
    c.actor("orhan", 0, [["gunsalon", 2.3, -4.55, 180, "sit"]])
    c.actor("tuna", 1, [["ofis", 1.9, -2.4, 150, "idle", ["s:mesaj"]]])
    return c


# ------------------------------------------------------------------ 6
def ch6():
    c = Ch("6", "Bölüm 6 — \"Alo?\"", hat="02.20", date="KASIM", years=["YIL 0", "YIL 1"], mobile=[1], spawn=["kose", "daire"], hatloc=["kose", "daire"], locs=[["kose"], ["daire"]], day="GECE",
           intro=["3→4 Kasım, 02.20. Duvar telefonu çalıyor.", "13 Kasım, 02.20. Telefonun çalıyor."],
           end="Hat'ın saati: 02.10–03.40. Sıla geleceği duyamıyor; araya kum sesi giriyor.\nAlp hastaneye gidiyor.", defter="Hat yalnızca 02.10–03.40.",
           defter_log=quote("C2", "Gece 02.20 — duvar telefonu — Alp gibiydi, ama başka. 'Öldün' dedi. Bunu neden yazıyorum?"))
    c.task(1, "karar", "Karar ver (daire)", True)
    call = C("C2", "6.1") + C("C2", "6.2") + C("C2", "6.3") + C("C2", "6.4")
    find = lambda t: next(i for i, e in enumerate(call) if e["t"].startswith(t))
    call[find("Sen… Sen öldün.")] |= {"noise": True, "ask": ["Sıla cevap bekliyor.", ["Gerçeği söyle", "Yalanla değiştir", "Sessiz kal"], ["", "Söyleyemiyorsun.", "Susamıyorsun."]]}
    call[find("Sıla, ben… bir yıl…")]["noise"] = True
    call[find("Sana inanıyorum.")]["ask"] = ["Hastanede neler olduğunu sor:", ["Defne", "Dosyandaki adım", "Kutular ve 3-B", "Arşivin yanındaki konuşma"],
        ["Defne: önce \"nakledildi\", sonra \"hiç olmadı\".", "Dosyasında Alp'ın adı silinmiş.", "Nuray'ın taşıdığı mavi etiketli kutular; 3-B.", "\"ilk grup… perşembe… Sükûn\""]]
    call[find("02.10'dan beri")]["fx"] = "tik"
    call[-1]["fx"] = "tik"
    c.d["call"] = call
    c.auto("karar", "daire", 1, [["night", 1], ["wait", 3.0, 1], ["choice", "Hastaneye gitmek / Gitmemek", ["Hastaneye git", "Gitme"], ["", quote("C2", "Gideceğim. Çünkü gitmesem de aklım orada olacak.")]], ["doc", "Alp'ın Defteri", quote("C2", "Hat. 02.10. Aynı gün aynı saat? Neden?")], ["night", 0]], ph="after")
    return c


# ------------------------------------------------------------------ 7
def ch7():
    c = Ch("7", "Bölüm 7 — \"Dosya Kapalı\"", hat="02.20", date="14 KASIM", years=["YIL 0", "YIL 1"], mobile=[1], spawn=["r214", "kapi"], hatloc=["kose", "daire"], locs=[["r214", "kose"], ["kapi", "giris", "daire"]],
           intro=["8 Kasım. Defterinde dosya kapağının bir kopyası var.", "14 Kasım, öğleden sonra. Hastanenin kapısı."],
           end="Dosya numarası tamamlandı: V-2144/K. \"Dosya kapalı\" sözünün yazılı bir karşılığı var.\nAlp hastaneye yerleşmeye karar verdi.", defter="V-2144/K", defter_log="Alp hastaneye gitmiş. \"Onlara inanma\" dedim. Dosya numaram: V-2144/K.")
    for r, k, t in [(0, "kapak", "Defterindeki dosya kapağına bak (Oda 214)"), (1, "kapi7", "Hastane kapısı"), (1, "gul7", "Resepsiyon: Gül"), (1, "nuray7", "Nuray'la görüş"), (1, "yarim", "Gül'ün masasındaki yırtık not")]:
        c.task(r, k, t)
    c.doc("kapak", "DEFTER", "r214", [-2.2, 0.95, -3.3], 0, "Defter — dosya kapağı", "Kendi dosyana baktığın gece kopyaladığın kapak:\n\nV-2144/K")
    c.start("kapi7", "DEMİR KAPI", "kapi", [0.0, 1.4, -9.2], 1, [["look", 3.6, 3.6, -7.0, 1.5]] + S("C2", "7.1") + [["act", -5.4, 1.35, -5.3, "Ankesörlü telefona bak"], ["toast", "Kapağı yeni boyanmış; hoparlör kısmı bantla kapatılmış."], ["act", -1.5, 0.9, -7.1, "Çeşmeye bak"], ["toast", "Çeşme."]])
    c.talk("gul7", "GÜL", "giris", 0.0, -6.6, 1, S("C2", "7.2") + [["toast", "Gül, hemşire istasyonunu arıyor."]], need=["m:kapi7"], y=1.35)
    c.auto("nuray7", "giris", 1, [["place", "nuray", "giris", 4.2, -5.8, 90], ["walkw", "nuray", [[3.2, -4.0], [1.4, -3.4]], 1.0], ["face", "nuray", "player"], ["near", 0.6, -2.0, 1.3, "Nuray'ı karşıla"], ["face", "nuray", "player"]] + S("C2", "7.3", 0, 10)
        + [["toast", "Nuray'ın bakışı: ceketin, cebindeki telefon, ayakkabıların."], ["place", "rifat", "giris", -4.4, 2.2, -60], ["walkw", "rifat", [[-1.6, 0.0]], 1.1], ["face", "rifat", "player"]] + S("C2", "7.3", 10), ph="day", cond=["m:gul7"])
    c.doc("yarim", "YIRTIK YAPIŞKAN NOT", "giris", [0.9, 1.1, -5.75], 1, "Yapışkan not", "V-2▒4▒/K — kapalı.\n\nMürekkep lekesi iki rakamı örtüyor. Gül bakıyor: yazamazsın, ezberle.", need=["m:nuray7"], needm="Gül masasına bakıyor.")
    # 7.4: the exchange is given in the source as running text inside H2
    call = C("C2", "7.5", 0, 11) + [{"s": 1, "t": quote("C2", "V-2… 4… /K")}, {"s": 0, "t": quote("C2", "V-2144/K. O benim dosya numaram."), "gate": "f_no", "gr": 0}] + C("C2", "7.5", 11)
    c.d["gates"]["12"] = "Alp'ın söylediği yarım numarayı defterindekiyle tamamla (dinlenme köşesi: defter)."
    call[-1]["fx"] = "tik"
    c.d["call"] = call
    c.code(None, "DEFTER: YARIM NUMARA", "kose", [1.9, 1.0, -3.4], 0, "no", 4, "2144", "f_no", "Alp'ın duyduğu numara: V-2▒4▒/K. Eksiksiz dört rakam?", "V-2144/K. Alp'a söyle.", "Defterindeki kapakla uyuşmuyor.", ph="hat")
    c.actor("gul", 1, [["giris", 0.0, -6.62, 180, "idle"]])
    c.actor("nuray", 1, [["giris", 1.4, -3.4, 180, "idle", ["s:nuray7", "!s:-", "s:-"]]])
    c.actor("rifat", 1, [["giris", -1.6, 0.0, 180, "idle", ["s:nuray7"]]])
    return c


# ------------------------------------------------------------------ 8
def ch8():
    c = Ch("8", "Bölüm 8 — \"Oda 212\"", hat="02.10", date="17 KASIM", years=["YIL 0", "YIL 1"], spawn=["kose", "hhodasi"], hatloc=["kose", "kose"], locs=[["kose"], ["hhodasi", "r212", "kat2", "gunsalon", "mutfak", "kose"]],
           intro=["15→16 Kasım. Gece dinlenme köşesinde telefon çalacak. Gündüz sakin: Alp'ı bekle.", "15 Kasım."],
           end="Hastane iki zamanda aynı yer, farklı hâlde: 214 kilitli, duvar telefonu yok; yalnızca kesik bir kablo ve boş bir priz.\nAraba sesi hâlâ geçiyor.", defter="Aynı köşe", defter_log="Alp aynı duvarın önündeydi. Sıcak bir şey vardı. Araba sesini o da duyuyor.")
    for k, t in [("haluk8", "Başhekim odası: karşılama"), ("nuray8", "Oda 212: Nuray ve ilaç"), ("aysel8", "2. kat: 214'ün kapısı"), ("orhan8", "Gün salonu: Orhan"), ("hatice8", "Mutfak: Hatice"), ("priz", "Dinlenme köşesi: kesik kablo"), ("saklan8", "02.10, 2. kat: Aysel'in turu bitene kadar saklan")]:
        c.task(1, k, t)
    c.auto("haluk8", "hhodasi", 1, [["fade", 1, 0], ["amb", ""], ["snd", "pen"], ["text", quote("C2", "Yatış ve gözlem"), 3.5], ["wait", 1.0, 1], ["text", quote("C2", "Alp bir süreliğine kalacaktır."), 4.0], ["amb", "oda"], ["fade", 0, 2.0], ["near", -1.0, -2.1, 0.8, "Masaya yaklaş"]] + S("C2", "8.1")
        + [["choice", "Haluk'a nasıl davranırsın?", ["Direnmek", "Güvenmek gibi davranmak", "Sessiz kalmak"], ["", "", ""]]], ph="day")
    c.talk("nuray8", "NURAY", "r212", 0.6, -1.9, 1, S("C2", "8.2") + [["act", 0.2, 1.1, -1.5, "İlacı iç"], ["act", 0.35, 1.12, -4.78, "Saksıya bak"], ["toast", "Solmakta olan bir çiçek. Pencerede aynı ağaç."], ["act", 3.85, 1.6, -3.0, "Duvar takvimi"], ["toast", "Kasım."], ["act", -2.5, 0.85, -3.4, "Hasta bilekliğine bak"], ["toast", "○ halka."]], need=["m:haluk8"])
    c.start("aysel8", "214", "kat2", [1.45, 1.45, -8.0], 1, [["act", 1.5, 1.5, -8.0, "Kapıdaki kâğıdı oku"], ["toast", "\"Bakımda.\" Kilit yeni."], ["near", 1.0, -8.0, 0.6, "Kapıya kulak ver"], ["wait", 2.5], ["toast", "Hiçbir şey. Sonra yankı."], ["place", "aysel", "kat2", 0.0, -3.0, 0], ["walkw", "aysel", [[0.0, -6.4]], 1.1], ["face", "aysel", "player"]]
        + S("C2", "8.3") + [["walkw", "aysel", [[0.0, 2.6]], 1.1], ["vis", "aysel", 0]], need=["m:nuray8"])
    c.talk("orhan8", "ORHAN", "gunsalon", 2.3, -4.5, 1, S("C2", "8.4"), need=["m:aysel8"])
    c.talk("hatice8", "HATİCE", "mutfak", 0.6, -2.6, 1, S("C2", "8.5"), need=["m:orhan8"])
    c.start("priz", "KESİK KABLO", "kose", [0.6, 1.4, -4.8], 1, [["act", 0.6, 1.4, -4.75, "Elini prizin üstünden geçir"], ["fx", "tik"]] + S("C2", "8.6") + [["doc", "Defter", quote("C2", "Hat Noktası: 2. kat dinlenme köşesi.")]], need=["m:hatice8"])
    c.auto("saklan8", "kat2", 1, [["night", 1], ["near", -0.4, -1.2, 1.2, "Koridora çık"], ["snd", "step"], ["hide", [-1.6, -5.4, -0.6, -3.6], "aysel", "212'nin kapı aralığında bekle"], ["wait", 4.0], ["place", "aysel", "kat2", 0.5, -13.0, 180], ["walkw", "aysel", [[0.7, 2.6]], 1.4], ["vis", "aysel", 0], ["unhide"], ["toast", "Aysel'in turu bitti. Dinlenme köşesine geçebilirsin."], ["night", 0]],
           ph="day", cond=["m:priz"], retry=[["vis", "aysel", 0], ["goto", "kat2", -0.4, 1.5, 0]])
    call = C("C2", "8.7", 0, 11) + [{"s": 0, "t": quote("C2", "Burada, duvarın üstünde telefon var.")}, {"s": 1, "t": quote("C2", "Burada yalnızca kablo kalmış.")}] + C("C2", "8.7", 11) + C("C2", "8.8")
    find = lambda t: next(i for i, e in enumerate(call) if e["t"].startswith(t))
    call[find("Aynı yerdeyim")]["noise"] = True
    call[find("Elini uzatıyorsun")]["fx"] = "hands"
    call[find("\"Bir yıl\" mı?")]["noise"] = True
    call[find("…Bilmiyorum.")]["fx"] = "car"
    call[-1]["fx"] = "tik"
    c.d["call"] = call
    c.actor("haluk", 1, [["hhodasi", -1.0, -4.3, 180, "sit"]])
    c.actor("nuray", 1, [["r212", 0.6, -1.9, 180, "idle", ["s:haluk8", "!s:nuray8"]]])
    c.actor("aysel", 1, [["kat2", 0, 0, 0, "idle", ["s:-"]]])
    c.actor("orhan", 1, [["gunsalon", 2.3, -4.55, 180, "sit"]])
    c.actor("hatice", 1, [["mutfak", 0.6, -2.6, 180, "idle"]])
    return c


def main():
    out = []
    for f in (ch1, ch2, ch3, ch4, ch5, ch6, ch7, ch8):
        d = f().d
        d.pop("props0", None)
        for ref in [s["ref"] for s in d["spots"] if s["kind"] == "scene"] + [a["ref"] for a in d["autos"]]:
            assert ref in d["scenes"], ref
        out.append(d)
    p = f"{ROOT}/Oyun_Projesi/data/stages_early.json"
    json.dump(out, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    left = [(d, k, i, *SRC[d][k][i]) for d in ("C1", "C2") for k in SRC[d] if re.match(r"[1-8]\.|2\.tel", k) for i in range(len(SRC[d][k])) if (d, k, i) not in USED]
    print("chapters", [d["id"] for d in out], "| scenes", sum(len(d["scenes"]) for d in out), "| source lines used", len(USED), "| unused", len(left))
    for x in left:
        print("  UNUSED", *x)
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
