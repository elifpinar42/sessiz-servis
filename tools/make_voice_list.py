"""List of the recordings the game can play: SESLENDIRME_LISTESI.csv (chapter; speaker; file; line).
The game looks for assets/voice/<file>.ogg or .wav (main.gd voice()); without a file the line stays silent: subtitle + lips.
Run again after a change of a line: the name is made from speaker and text.   python -X utf8 tools/make_voice_list.py
"""
import csv, hashlib, json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
rows, seen = [], set()


def add(ch, who, text, note=""):
    f = hashlib.md5(("%s|%s" % (who, text)).encode()).hexdigest()[:12]
    spoken = re.sub(r"\([^)]*\)", "", text).strip()
    if f in seen or not re.search(r"\w", spoken):
        return
    seen.add(f)
    rows.append([ch, who, f + ".ogg", spoken, note])


def calls(ch, entries):
    for e in entries:
        add(ch, ("Sıla", "Alp")[int(e["s"])], e["t"], "oyuncunun seçimine göre değişir" if e.get("sp") else "telefon")


def const(src, name):
    body = src.split("const %s := [" % name)[1].split("\n]")[0]
    return [{"s": m[1], "sp": '"sp"' in m[0], "t": json.loads('"%s"' % m[2])} for m in re.finditer(r'\{"s": (\d)[^\n]*?"t": "((?:[^"\\]|\\.)*)"', body)]


def stage(st):
    for sc in st.get("scenes", {}).values():
        for q in sc["beats"]:
            if q[0] == "say":
                add(st["id"], q[1], q[2])
    c = st.get("call", [])
    calls(st["id"], c if isinstance(c, list) else [])


load = lambda f: json.load(open(os.path.join(R, "Oyun_Projesi", "data", f + ".json"), encoding="utf8"))
main = open(os.path.join(R, "Oyun_Projesi", "scripts", "main.gd"), encoding="utf8").read()
L = lambda f: (lambda d: d if isinstance(d, list) else d.get("stages", list(d.values())))(load(f))
for st in L("stages_early"):
    stage(st)
for ch, k in (("9A", "CALL_A"), ("9B", "CALL_B"), ("9C", "CALL_C")):
    calls(ch, const(main, k))
for st in L("stages_more"):
    stage(st)
for m in re.finditer(r'_sub\("([^"]+)", "((?:[^"\\]|\\.)*)"', main):
    add("Final" if m[1] in ("Görevli", "Hemşire", "Alp") else "9", m[1], json.loads('"%s"' % m[2]))
p = os.path.join(R, "SESLENDIRME_LISTESI.csv")
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["Bölüm", "Konuşan", "Dosya (assets/voice/)", "Söylenecek metin", "Not"])
    w.writerows(rows)
print(len(rows), "lines;", ", ".join("%s %d" % (k, sum(r[1].split(" (")[0] == k for r in rows)) for k in sorted({r[1].split(" (")[0] for r in rows})))