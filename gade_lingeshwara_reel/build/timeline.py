"""Shared timeline for the Sri Gaade Rama Lingeshwara Swamy reel (video compositor + audio mix)."""
import json
import os

ROOT = "/home/user/Saianu/gade_lingeshwara_reel"
AUD = f"{ROOT}/audio"
REN = f"{ROOT}/renders"
W, H, FPS = 1080, 1920, 30

VO = ["v1", "v2", "v3", "v4", "v5", "v6"]
VO_LEN = [13.24, 21.44, 17.84, 17.0, 22.08, 16.84]
LEAD, TAIL, END_HOLD = 0.3, 0.25, 2.6

SCENES = []
t = 0.0
for L in VO_LEN:
    SCENES.append(t)
    t += LEAD + L + TAIL
TOTAL = t + END_HOLD
VO_AT = [s + LEAD for s in SCENES]

# shots: (scene index, VO-relative start, render name, move)
# move = dict(z0, z1 zoom; px, py pan in fraction of frame (end - start); par parallax strength; grade preset)
SHOTS = [
    (0, -LEAD, "s1_wide", dict(z0=1.0, z1=1.12, py=-0.02, par=0.6, g="dawn")),
    (0, 3.75, "s1_tools", dict(z0=1.04, z1=1.16, px=0.03, par=1.0, g="dawn")),
    (0, 5.85, "s1_wideb", dict(z0=1.0, z1=1.1, px=-0.03, par=0.7, g="dawn")),
    (0, 9.25, "s6_closeb", dict(z0=1.12, z1=1.0, par=0.6, g="lamp")),
    (1, -LEAD, "s1_wide", dict(z0=1.18, z1=1.3, px=0.04, par=0.6, g="dawn")),
    (1, 5.75, "s2_find", dict(z0=1.0, z1=1.14, par=1.0, g="earth")),
    (1, 9.95, "s2_findb", dict(z0=1.0, z1=1.1, px=0.03, par=1.0, g="earth")),
    (1, 12.35, "s2_shrine", dict(z0=1.0, z1=1.12, py=-0.01, par=0.8, g="warm")),
    (1, 18.15, "s2_shrineb", dict(z0=1.02, z1=1.14, par=0.8, g="warm")),
    (2, -LEAD, "s3_revealb", dict(z0=1.0, z1=1.18, par=0.7, g="mist")),
    (2, 6.65, "s3_trail", dict(z0=1.0, z1=1.12, par=0.9, g="mist", ev=-0.6)),
    (2, 11.45, "s3_trailb", dict(z0=1.0, z1=1.1, px=0.03, par=0.8, g="mist", ev=-1.4)),
    (2, 14.55, "s3_reveal", dict(z0=1.16, z1=1.0, par=0.9, g="mist", rays=True)),
    (3, -LEAD, "s4_temple", dict(z0=1.0, z1=1.12, par=0.8, g="gold")),
    (3, 7.25, "s4_templeb", dict(z0=1.0, z1=1.12, px=-0.02, par=1.0, g="gold")),
    (3, 10.75, "s4_fields", dict(z0=1.0, z1=1.1, px=0.03, par=0.8, g="gold", rays=True)),
    (3, 13.55, "s4_fieldsb", dict(z0=1.0, z1=1.1, par=0.9, g="gold")),
    (4, -LEAD, "s5_night", dict(z0=1.0, z1=1.12, par=0.7, g="night")),
    (4, 4.75, "s5_nightb", dict(z0=1.0, z1=1.1, py=-0.02, par=0.9, g="night")),
    (4, 11.85, "s5_annadanam", dict(z0=1.0, z1=1.1, px=0.03, par=0.8, g="night")),
    (4, 15.35, "s5_night", dict(z0=1.25, z1=1.4, px=0.06, py=-0.03, par=0.7, g="night")),
    (4, 18.65, "s5_nightb", dict(z0=1.12, z1=1.0, par=0.9, g="night")),
    (5, -LEAD, "s6_close", dict(z0=1.0, z1=1.12, par=0.8, g="lamp")),
    (5, 5.65, "s4_templeb", dict(z0=1.12, z1=1.0, px=0.02, par=1.0, g="gold")),
    (5, 8.95, "s3_reveal", dict(z0=1.0, z1=1.1, par=0.9, g="mist", rays=True)),
    (5, 12.45, "s6_close", dict(z0=1.15, z1=1.28, par=0.8, g="lamp")),
]


def shot_table():
    out = []
    for i, (sc, rel, name, mv) in enumerate(SHOTS):
        t0 = VO_AT[sc] + rel
        if i + 1 < len(SHOTS):
            n = SHOTS[i + 1]
            t1 = VO_AT[n[0]] + n[1]
        else:
            t1 = TOTAL
        out.append((t0, t1, name, mv))
    return out


# overlays: (absolute time in, out, kind, text)
OVER = [
    (VO_AT[0] + 0.2, VO_AT[0] + 4.6, "hook", "100 రోజుల పని|ఒక గ్రామ చరిత్ర"),
    (VO_AT[1] + 0.2, VO_AT[1] + 5.4, "chip", "2011 • చెరువు తవ్వకంలో"),
    (VO_AT[2] + 15.6, VO_AT[2] + 17.9, "big", "16 అడుగుల శివలింగం"),
    (VO_AT[3] + 4.0, VO_AT[3] + 9.0, "title", "శ్రీ గాదె రామలింగేశ్వర స్వామి"),
    (VO_AT[4] + 5.2, VO_AT[4] + 11.6, "states", "4 రాష్ట్రాల భక్తులు"),
    (VO_AT[5] + 13.9, TOTAL, "end", "శ్రీ గాదె రామలింగేశ్వర స్వామి"),
]
STATES = [("ఆంధ్రప్రదేశ్", 5.3), ("తెలంగాణ", 6.6), ("ఛత్తీస్‌గఢ్", 7.4), ("ఒడిశా", 8.1)]


def words():
    d = json.load(open(f"{AUD}/words.json"))
    out = []
    for i, k in enumerate(VO):
        inside = False
        for w, a, b in d[k]:
            w = w.strip()
            if w.startswith("["):
                inside = True
            if inside:
                if w.endswith("]"):
                    inside = False
                continue
            if not w:
                continue
            out.append((VO_AT[i] + a, VO_AT[i] + b, w.replace("'", ""), i))
    return out


def subtitle_lines():
    """group words into short lines (<= ~22 chars or at punctuation)"""
    ws = words()
    lines, cur = [], []
    for w in ws:
        if cur and cur[-1][3] != w[3]:
            lines.append(cur)
            cur = []
        cur.append(w)
        txt = " ".join(x[2] for x in cur)
        if (w[2][-1] in ".,?!" and len(txt) >= 12) or len(txt) > 24 or (w[2].endswith("...") and len(txt) >= 12):
            lines.append(cur)
            cur = []
    if cur:
        lines.append(cur)
    out = []
    for ln in lines:
        txt = " ".join(x[2] for x in ln).replace("...", "…")
        out.append((ln[0][0], ln[-1][1] + 0.15, txt))
    # avoid overlaps
    for i in range(len(out) - 1):
        if out[i][1] > out[i + 1][0]:
            out[i] = (out[i][0], out[i + 1][0] - 0.06, out[i][2])
    return out


if __name__ == "__main__":
    print("TOTAL", round(TOTAL, 2), "scenes", [round(s, 2) for s in SCENES])
    for r in shot_table():
        print(f"{r[0]:7.2f} {r[1]:7.2f} {r[1] - r[0]:5.2f} {r[2]}")
    print(len(subtitle_lines()), "subtitle lines")
