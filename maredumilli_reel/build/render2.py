"""Render v2 (about 2 min) of the Maredumilli Ghat Road reel: people, police column, traffic, modern works."""
import json
import os
import subprocess
import sys
from multiprocessing import Process

import numpy as np
from common import *  # noqa
import scenes as S1
import scenes2 as S2
from render import vintage

# (scene class, duration, vo file)
PLAN = [
    ("Scene1", 10.4, "v01"),
    ("ForestPeople", 14.2, "v02"),
    ("SurveyScene", 11.4, "v03"),
    ("BuildScene", 12.8, "v04"),
    ("CloseScene", 11.0, "v05"),
    ("RebelScene", 17.6, "v06"),
    ("MatchCut", 8.0, "v07"),
    ("TrafficScene", 14.2, "v09"),
    ("WorksScene", 10.6, "v08"),
    ("PovTraffic", 15.6, "v10"),
]
SCENES = []
_t = 0.0
for name, dur, vo in PLAN:
    SCENES.append((name, round(_t, 3), round(_t + dur, 3), vo))
    _t += dur
TOTAL = round(_t, 3)
XF = 0.35
VO_OFFSET = 0.45
VINTAGE = {"ForestPeople": 1.0, "SurveyScene": 1.0, "BuildScene": 1.0, "CloseScene": 1.0, "RebelScene": 1.0,
           "TrafficScene": 0.45}

SUBS_REL = {
    "v01": [(0.32, "మారేడుమిల్లి ఘాట్ రోడ్డు మలుపుల్లో వెళ్తున్నప్పుడు"), (3.12, "ఎప్పుడైనా ఆలోచించారా..."),
            (4.72, "ఈ దట్టమైన కొండల్లో"), (6.27, "మొదటి దారులు ఎవరు వేశారు?"), (8.16, "ఎలా వేశారు?"), (9.1, None)],
    "v02": [(0.16, "వందేళ్ల క్రితం ఈ ఏజెన్సీ అంతా దట్టమైన అడవి."), (3.96, "కోయ, కొండరెడ్డి గిరిజనులు అడవినే నమ్ముకుని బతికేవాళ్లు."),
            (7.34, "కానీ బ్రిటిష్ ప్రభుత్వం కన్ను మాత్రం..."), (9.84, "ఇక్కడి టేకు కలప, అటవీ సంపద మీద పడింది."), (12.7, None)],
    "v03": [(0.14, "కలపను బయటకు తరలించాలన్నా,"), (2.08, "పోలీసు బలగాలు కొండల్లోకి వెళ్లాలన్నా..."), (4.72, "దారులు కావాలి."),
            (5.92, "అందుకే అధికారులు కొండల్లో సర్వే చేసి, బాటలు గుర్తించారు."), (9.7, None)],
    "v04": [(0.08, "కానీ ఆ దారులు వేసింది యంత్రాలు కాదు..."), (2.64, "గిరిజనుల చేతులు!"),
            (4.24, "గడ్డపారలు, సుత్తులతో కొండరాళ్లను పగలగొట్టారు."), (7.52, "చెట్లు నరికి, మట్టి తవ్వి,"),
            (9.44, "అడుగు అడుగుకీ బాట వేశారు."), (11.2, None)],
    "v05": [(0.16, "ఆడవాళ్లు, మగవాళ్లు తలపై రాళ్ల బుట్టలు మోశారు."), (4.08, "చాలాసార్లు కూలీ కూడా ఇవ్వకుండా..."),
            (6.48, "'వెట్టి చాకిరీ'గా వాళ్లతో పని చేయించారు."), (8.9, None)],
    "v06": [(0.23, "ఈ వెట్టి చాకిరీ, అటవీ చట్టాల ఆంక్షల మీద పెరిగిన ఆగ్రహమే..."),
            (4.64, "1922లో అల్లూరి సీతారామరాజు నాయకత్వంలో"), (8.56, "రంప పితూరీగా మారింది."),
            (10.48, "ఆ తిరుగుబాటును అణచడానికి,"), (12.32, "బ్రిటిష్ బలగాలు కూడా ఇలాంటి దారుల మీదుగానే కొండల్లోకి వచ్చాయి."),
            (16.0, None)],
    "v07": [(0.21, "కాలం మారింది."), (1.44, "స్వాతంత్ర్యం తర్వాత..."), (3.12, "ఆ పాత అటవీ బాటలే క్రమంగా విస్తరించబడ్డాయి."),
            (6.4, None)],
    "v09": [(0.23, "ఆ తర్వాత ఈ బాట మీదుగా..."),
            (2.4, "ఏజెన్సీ వెదురుతో నిండిన లారీలు రాజమహేంద్రవరం పేపర్ మిల్లుకు బయలుదేరాయి."),
            (6.88, "కలప లారీలు మైదానాలకు సాగాయి."), (9.04, "ఆర్టీసీ బస్సులు కొండ గ్రామాలను పట్టణాలతో కలిపాయి."), (12.5, None)],
    "v08": [(0.15, "యంత్రాలు వచ్చాయి, తారు వచ్చింది."), (2.48, "రంపచోడవరం నుండి మారేడుమిల్లి మీదుగా సాగే..."),
            (5.52, "నేటి ఈ అందమైన ఘాట్ రోడ్డు అలా రూపుదిద్దుకుంది."), (8.96, None)],
    "v10": [(0.23, "ఈసారి మారేడుమిల్లి వెళ్లినప్పుడు..."), (2.24, "జలపాతాలతో పాటు,"),
            (3.76, "ఈ కొండల్లో చెమటోడ్చిన ఆ చేతులను కూడా ఒక్కసారి గుర్తుచేసుకోండి."),
            (8.48, "మీతో ఈ రోడ్డులో వచ్చే ఫ్రెండ్‌ని ట్యాగ్ చేయండి!"), (11.4, None)],
}
SUBS = []
for name, st, en, vo in SCENES:
    lst = SUBS_REL[vo]
    for (a, txt), (b, _) in zip(lst[:-1], lst[1:]):
        SUBS.append((st + VO_OFFSET + a, st + VO_OFFSET + b - 0.04, txt))


def sstart(name):
    return [s for s in SCENES if s[0] == name][0][1]


GOLD = (243, 205, 120)
SUB_Y = 1330
HEAD_Y = 330


class Overlays:
    def __init__(self):
        fs = font(FONT_SUB, 54, bold=True)
        self.subs = [(a, b, text_sprite(t, fs, max_w=900, shadow=0.9)) for a, b, t in SUBS]
        fh = font(FONT_HEAD, 96)
        fh_s = font(FONT_HEAD, 74)
        fy = font(FONT_HEAD, 170)
        O = VO_OFFSET
        st = sstart
        H_ = []

        def head(t0, t1, txt, f=fh, fill=(255, 255, 255), y=HEAD_Y, glow=None):
            H_.append((t0, t1, text_sprite(txt, f, fill=fill, max_w=980, glow=glow), y))

        head(0.8, 5.2, "మారేడుమిల్లి ఘాట్ రోడ్డు", fh_s, glow=(255, 255, 255))
        head(st("ForestPeople") + 0.6, st("ForestPeople") + 6.5, "100 ఏళ్ల క్రితం...", fill=GOLD)
        head(st("SurveyScene") + 0.6, st("SurveyScene") + 6.0, "బ్రిటిష్ కాలం - సర్వే", fill=GOLD)
        head(st("BuildScene") + O + 2.5, st("BuildScene") + 10.0, "యంత్రాలు కాదు... చేతులు!", fh_s, fill=GOLD)
        head(st("CloseScene") + O + 6.3, st("CloseScene") + 10.8, "వెట్టి చాకిరీ", fill=GOLD)
        head(st("RebelScene") + O + 4.5, st("RebelScene") + 15.5, "1922", fy, fill=GOLD, y=HEAD_Y - 20)
        head(st("RebelScene") + O + 4.9, st("RebelScene") + 15.5, "అల్లూరి సీతారామరాజు - రంప పితూరీ", font(FONT_HEAD, 62), y=HEAD_Y + 150)
        s8 = st("TrafficScene") + O
        head(s8 + 2.3, s8 + 6.7, "వెదురు లారీలు", fh_s, fill=GOLD)
        head(s8 + 6.8, s8 + 8.95, "కలప లారీలు", fill=GOLD)
        head(s8 + 9.0, s8 + 13.2, "ఆర్టీసీ బస్సులు", fill=GOLD)
        s9 = st("WorksScene") + O
        head(s9 + 5.3, s9 + 9.9, "నేటి ఘాట్ రోడ్డు", fill=GOLD, glow=(255, 200, 90))
        self.heads = H_
        self.fy = fy
        self.year_cache = {}
        fe = font(FONT_HEAD, 92)
        self.end = [
            text_sprite("మారేడుమిల్లి ఘాట్ రోడ్డు", fe, max_w=1000, glow=(255, 210, 120)),
            text_sprite("ఈ దారి వెనుక... ఎన్నో చేతుల చెమట", font(FONT_HEAD, 58), fill=GOLD, max_w=1000),
            text_sprite("Maredumilli Ghat Road", font(FONT_HEAD, 56), max_w=1000),
        ]

    def year(self, txt):
        if txt not in self.year_cache:
            self.year_cache[txt] = text_sprite(txt, self.fy, fill=GOLD, max_w=None)
        return self.year_cache[txt]

    def apply(self, a, t):
        if 0.5 < t < TOTAL - 3.4:
            if not hasattr(self, "band"):
                Y = np.arange(H, dtype=np.float32)[:, None, None]
                self.band = 1 - 0.40 * np.exp(-((Y - SUB_Y) / 170.0) ** 2)
            a = a * self.band
        for (t0, t1, sp) in self.subs:
            if t0 - 0.05 <= t <= t1 + 0.12:
                op = sstep(t0 - 0.05, t0 + 0.12, t) * (1 - sstep(t1 - 0.02, t1 + 0.12, t))
                a = overlay(a, sp, W / 2, SUB_Y + 12 * (1 - op), op)
        for (t0, t1, sp, cy) in self.heads:
            if t0 <= t <= t1:
                op = sstep(t0, t0 + 0.5, t) * (1 - sstep(t1 - 0.5, t1, t))
                sc = 1.0 + 0.04 * (t - t0) / (t1 - t0)
                a = overlay(a, sp, W / 2, cy + 25 * (1 - op), op, sc)
        # match-cut year counter 1947 -> 1980
        s7 = sstart("MatchCut")
        if s7 + 0.3 <= t <= s7 + 7.7:
            lt = t - s7
            q = ease(np.clip((lt - 1.2) / 4.0, 0, 1))
            txt = str(int(round(1947 + q * (1980 - 1947))))
            op = sstep(s7 + 0.3, s7 + 0.8, t) * (1 - sstep(s7 + 7.2, s7 + 7.7, t))
            a = overlay(a, self.year(txt), W / 2, HEAD_Y, op)
        te = TOTAL - 3.6
        if t >= te:
            k = sstep(te, te + 1.0, t)
            Y = np.arange(H, dtype=np.float32)[:, None, None]
            a = a * (1 - 0.55 * k * smoothstep(300, 1300, Y) * smoothstep(1900, 1100, Y) - 0.15 * k)
            a = overlay(a, self.end[0], W / 2, 860 + 20 * (1 - k), k)
            a = overlay(a, self.end[1], W / 2, 985, sstep(te + 0.6, te + 1.5, t))
            a = overlay(a, self.end[2], W / 2, 1085, sstep(te + 1.1, te + 2.0, t))
        return a


class Timeline:
    def __init__(self):
        self.cache = {}
        self.ov = Overlays()

    def scene(self, name):
        if name not in self.cache:
            mod = S2 if hasattr(S2, name) and name != "Scene1" else S1
            self.cache[name] = getattr(mod, name)()
        return self.cache[name]

    def render_scene(self, idx, t):
        name, st, en, _ = SCENES[idx]
        sc = self.scene(name)
        a = sc.frame(min(max(t - st, 0.0), sc.dur))
        if name in VINTAGE:
            a = vintage(a, t, VINTAGE[name])
        elif name == "MatchCut":
            amt = 1 - sstep(1.0, 4.0, t - st)
            if amt > 0.01:
                a = vintage(a, t, amt)
        return a

    def frame(self, t):
        idx = [i for i, s in enumerate(SCENES) if s[1] <= t < s[2]]
        idx = idx[0] if idx else len(SCENES) - 1
        a = self.render_scene(idx, t)
        name, st, en, _ = SCENES[idx]
        if idx > 0 and t < st + XF:
            m = 0.5 + 0.5 * (t - st) / XF
            b = self.render_scene(idx - 1, t)
            a = b * (1 - m) + a * m
            a = a + 0.12 * (1 - abs(t - st) / XF)
        elif idx < len(SCENES) - 1 and t > en - XF:
            m = 0.5 - 0.5 * (en - t) / XF
            b = self.render_scene(idx + 1, t)
            a = a * (1 - m) + b * m
            a = a + 0.12 * (1 - abs(t - en) / XF)
        a = vignette(a, 0.42)
        a = grain(a, t, 0.025)
        a = a * sstep(0.0, 0.6, t) * (1 - sstep(TOTAL - 0.6, TOTAL, t))
        a = self.ov.apply(a, t)
        return np.clip(a, 0, 1)


def worker(i, f0, f1, out):
    tl = Timeline()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        a = tl.frame(f / FPS)
        p.stdin.write((a * 255 + 0.5).astype(np.uint8).tobytes())
        if f % 150 == 0:
            print(f"[w{i}] frame {f}/{f1}", flush=True)
    p.stdin.close()
    p.wait()


def write_srt(path):
    def ts(x):
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
    with open(path, "w") as fh:
        for i, (a, b, txt) in enumerate(SUBS, 1):
            fh.write(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "info":
        print(json.dumps({"total": TOTAL, "scenes": SCENES}, ensure_ascii=False, indent=1))
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        tl = Timeline()
        for tt in sys.argv[2:]:
            to_img(tl.frame(float(tt))).save(f"/tmp/claude-0/s/343804824573/scratchpad/still_{tt}.png")
        sys.exit()
    nframes = int(round(TOTAL * FPS))
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    NCH = 24
    outdir = f"{ROOT}/build/chunks2"
    os.makedirs(outdir, exist_ok=True)
    bounds = np.linspace(0, nframes, NCH + 1).astype(int)
    todo = [i for i in range(NCH) if not os.path.exists(f"{outdir}/chunk_{i:02d}.mp4")]

    def run_list(ids):
        for i in ids:
            tmp = f"{outdir}/tmp_{i:02d}.mp4"
            worker(i, bounds[i], bounds[i + 1], tmp)
            os.rename(tmp, f"{outdir}/chunk_{i:02d}.mp4")

    procs = []
    for k in range(nw):
        pr = Process(target=run_list, args=(todo[k::nw],))
        pr.start()
        procs.append(pr)
    for pr in procs:
        pr.join()
    nw = NCH
    with open(f"{outdir}/list.txt", "w") as fh:
        for i in range(nw):
            fh.write(f"file 'chunk_{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{outdir}/list.txt",
                    "-c", "copy", f"{ROOT}/build/video2_noaudio.mp4"], check=True)
    write_srt(f"{ROOT}/Maredumilli_Ghat_Road_v2_Telugu.srt")
    print("done")
