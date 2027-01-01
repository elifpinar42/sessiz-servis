"""Spoken lines (SOYLENEN output of --autotest-play) against Belgeler/: every scenario line said, in the scenario's order,
no line said more often than in the scenario, nothing said that is not in it.
Run: python -X utf8 tools/check_dialogue.py <log> [<log> ...]   exit 1 otherwise."""
import glob, json, os, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_story import ROOT, SRC, clean

MOVED = {"16.1": "15"}          # the last ten minutes of call H12 are played at the end of chapter 15
OPTIONAL = {("20.4", "üç")}     # C4 marks it as optional and waiting for approval
norm = lambda t: re.sub(r"[^\wçğıöşüâ]+", " ", re.sub(r"\([^)]*\)", " ", t).replace("İ", "i").replace("I", "ı").lower()).strip()
text = lambda pat: " ".join(norm(l) for p in sorted(glob.glob(os.path.join(ROOT, "Belgeler", pat))) for l in open(p, encoding="utf-8"))
CANON = text("C[1-4]_*.md")     # lines that the story quotes inside its narration
MELODY = text("F_*.md")         # chapter 11 only: the melody hints of call H8 exist nowhere else
TWICE = {("4", "Haluk"), ("4", "Nuray")}     # 4.5 record: shown once on each player's screen
bad = 0
for f in sys.argv[1:]:
    for ln in open(f, encoding="utf-8", errors="replace"):
        m = re.match(r"SOYLENEN (\w+) (.*)", ln)
        if not m:
            continue
        ch, said = m.group(1), [(w.split(" (")[0], norm(t)) for w, t in json.loads(m.group(2))]
        n = miss = swap = 0
        src = Counter()
        for d, scenes in SRC.items():
            for k, lines in scenes.items():
                if not ((MOVED.get(k) or k.split(".")[0]) == ch or (ch == "11" and k == "b5")):
                    continue
                at = -1
                for w, t in lines:
                    t = norm(t)
                    src[w, t] += 1
                    if not t or (k, t) in OPTIONAL:
                        continue
                    n += 1
                    hits = [i for i, (sw, st) in enumerate(said) if st == t and sw == w]
                    if not hits:
                        miss += 1
                        print("  EKSIK", ch, k, w + ":", t[:90])
                    elif not [i for i in hits if i > at]:
                        swap += 1
                        print("  SIRA", ch, k, w + ":", t[:90])
                    else:
                        at = min(i for i in hits if i > at)
        more = {k: v - src[k] for k, v in Counter(said).items() if k[1] and v > src[k]}
        more = {k: v for k, v in more.items() if not (src[k] and (ch, k[0]) in TWICE and v == 1) and not (not src[k] and (k[1] in CANON or ch == "11" and k[1] in MELODY))}
        for (w, t), v in more.items():
            print("  FAZLA" if src[w, t] else "  KAYNAKTA YOK", ch, f"x{v}", w + ":", t[:90])
        bad += miss + swap + len(more)
        print(f"{ch}: kaynak {n} satir, eksik {miss}, sirasi farkli {swap}, fazla {len(more)}")
sys.exit(1 if bad else 0)
