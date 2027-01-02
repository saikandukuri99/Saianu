"""Builds web/timeline.json: beat windows from VO lengths, word cue times, subtitle lines."""
import json, os, subprocess
ROOT = "/home/user/Saianu/qr_upi_reel"
A = f"{ROOT}/audio"
NV = 6
FALLBACK = [15.7, 23.7, 23.8, 26.0, 26.0, 16.0]
LEAD, TAIL, END_HOLD = 0.5, 0.7, 3.0


def dur(k):
    p = f"{A}/q{k}.mp3"
    if os.path.exists(p):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
        return float(r.stdout)
    return FALLBACK[k - 1]


def words(k):
    p = f"{A}/words_q{k}.txt"
    if not os.path.exists(p):
        return []
    out = []
    for tok in open(p).read().split():
        w, t = tok.rsplit("|", 1)
        out.append((w, float(t)))
    return out


beats, t = [], 0.0
for k in range(NV):
    d = dur(k + 1)
    e = t + LEAD + d + TAIL + (END_HOLD if k == NV - 1 else 0)
    beats.append({"s": t, "e": e, "vo": t + LEAD, "d": d, "words": [[w, t + LEAD + x] for w, x in words(k + 1)]})
    t = e
subs = []
for k, b in enumerate(beats):
    ws = b["words"]
    line, st = [], None
    for i, (w, tt) in enumerate(ws[:-1]):
        if st is None:
            st = tt
        line.append(w)
        txt = " ".join(line)
        nxt = ws[i + 1][1]
        if w.endswith((".", "?", "!", "...", ":")) or (w.endswith(",") and len(txt) >= 14) or len(txt) >= 24 or ws[i + 1][0] == "END":
            txt = txt.replace("...", "…").replace('"', "")
            if subs and len(txt) < 9 and subs[-1][3] == k and len(subs[-1][2]) + len(txt) <= 38:
                subs[-1][1] = nxt; subs[-1][2] += " " + txt
            else:
                subs.append([st, nxt, txt, k])
            line, st = [], None
for i in range(len(subs) - 1):
    subs[i][1] = min(subs[i][1] + 0.25, subs[i + 1][0] - 0.04)
EN = json.load(open(f"{ROOT}/build/subs_en.json"))
assert len(EN) == len(subs), (len(EN), len(subs))
for s_, en in zip(subs, EN):
    s_[2] = en
subs = [s_ for s_ in subs if s_[2]]
json.dump({"total": t, "beats": beats, "subs": [s[:3] for s in subs]}, open(f"{ROOT}/build/web/timeline.json", "w"), ensure_ascii=False)
print("total", round(t, 2), [round(b["s"], 2) for b in beats])
