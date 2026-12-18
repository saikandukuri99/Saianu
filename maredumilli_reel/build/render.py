"""Render the Maredumilli Ghat Road reel video track (no audio) in parallel chunks."""
import os
import subprocess
import sys
from multiprocessing import Process

import numpy as np
from common import *  # noqa
import scenes

SCENES = [  # (class name, global start, global end)
    ("Scene1", 0.0, 10.6),
    ("Scene2", 10.6, 24.6),
    ("Scene3", 24.6, 40.4),
    ("Scene4", 40.4, 55.6),
    ("Scene5", 55.6, 72.0),
]
TOTAL = 72.0
XF = 0.35  # half-width of crossfade
VO_OFFSET = 0.45
VINTAGE = {"Scene2", "Scene3"}

SUBS_REL = [
    [(0.14, 3.2, "మీరు ఎప్పుడైనా మారేడుమిల్లి ఘాట్ రోడ్డులో వెళ్లారా?"),
     (3.28, 6.1, "ఆ మలుపులు, దట్టమైన అడవి చూస్తుంటే..."),
     (6.24, 7.6, "అసలు బ్రిటిష్ కాలంలో"),
     (7.6, 9.75, "ఈ రోడ్డు ఎలా వేశారో అనిపిస్తుంది కదా?")],
    [(0.16, 3.6, "వందేళ్ల క్రితం అక్కడ ఇప్పుడున్నట్లు తారు రోడ్లు లేవు."),
     (3.68, 6.16, "అంతా దట్టమైన ఏజెన్సీ అడవి!"),
     (6.24, 9.68, "అప్పట్లో బ్రిటిష్ అధికారులకు అక్కడి విలువైన టేకు కలప,"),
     (9.76, 13.2, "అటవీ సంపదను బయటకు తీసుకురావడం పెద్ద సవాలుగా ఉండేది.")],
    [(0.08, 3.28, "ఇక్కడి కొండల్లో బ్రిటిష్ వాళ్లు గుర్రపు బండ్ల కోసం,"),
     (3.36, 7.16, "నడక దారుల కోసం కొండలను తొలిచి చిన్న బాటలు వేశారు."),
     (7.2, 11.24, "ముఖ్యంగా 1922 రంప పితూరీ సమయంలో..."),
     (11.28, 15.04, "అడవి లోపలికి వెళ్లడానికి ఈ దారులు వాళ్లకు కీలకంగా మారాయి.")],
    [(0.16, 1.2, "కాలం మారింది."),
     (1.36, 5.94, "స్వాతంత్ర్యం తర్వాత ఆ పాత అటవీ బాటలే నెమ్మదిగా విస్తరించబడ్డాయి."),
     (5.96, 8.32, "మలుపులను సరిచేసి, తారు వేయడంతోనే"),
     (8.36, 11.44, "రంపచోడవరం నుండి మారేడుమిల్లి, చింతూరు వైపు"),
     (11.48, 14.45, "నేటి ఈ అద్భుతమైన ఘాట్ రోడ్డు రూపొందింది.")],
    [(0.22, 2.4, "ఈసారి మీరు మారేడుమిల్లి వెళ్లినప్పుడు..."),
     (2.48, 5.6, "ఆ జలపాతాలతో పాటు, వందేళ్ల చరిత్ర ఉన్న"),
     (5.76, 8.8, "ఆ ఘాట్ రోడ్డు మలుపులను కూడా ఒక్కసారి గమనించండి."),
     (8.88, 13.0, "మీ ఫ్రెండ్స్‌లో ఎవరితో ఈ రోడ్డులో వెళ్లాలనుకుంటున్నారో వాళ్లను ట్యాగ్ చేయండి!")],
]
SUBS = []
for (name, st, en), lst in zip(SCENES, SUBS_REL):
    for a, b, txt in lst:
        SUBS.append((st + VO_OFFSET + a, st + VO_OFFSET + b, txt))

GOLD = (243, 205, 120)
SUB_Y = 1330
HEAD_Y = 330


class Overlays:
    def __init__(self):
        fs = font(FONT_SUB, 54, bold=True)
        self.subs = [(a, b, text_sprite(t, fs, max_w=900, shadow=0.9)) for a, b, t in SUBS]
        fh = font(FONT_HEAD, 96)
        fh_s = font(FONT_HEAD, 84)
        fy = font(FONT_HEAD, 170)
        self.heads = [
            (0.8, 4.9, text_sprite("మారేడుమిల్లి ఘాట్ రోడ్డు", fh_s, max_w=980, glow=(255, 255, 255)), HEAD_Y),
            (11.2, 17.6, text_sprite("100 ఏళ్ల క్రితం...", fh, fill=GOLD, max_w=980), HEAD_Y),
            (32.5, 40.1, text_sprite("1922", fy, fill=GOLD, max_w=None), HEAD_Y - 20),
            (32.9, 40.1, text_sprite("టేకు కలప & రంప పితూరీ", fh_s, max_w=980), HEAD_Y + 150),
            (51.9, 55.5, text_sprite("నేటి ఘాట్ రోడ్డు", fh, fill=GOLD, max_w=980, glow=(255, 200, 90)), HEAD_Y),
        ]
        self.fy = fy
        self.year_cache = {}
        fe = font(FONT_HEAD, 92)
        self.end = [
            text_sprite("Maredumilli Ghat Road", fe, max_w=1000, glow=(255, 210, 120)),
            text_sprite("— 100 Years of History —", font(FONT_HEAD, 56), fill=GOLD, max_w=1000),
            text_sprite("వందేళ్ల చరిత్ర ఉన్న ఘాట్ రోడ్డు", font(FONT_HEAD, 58), max_w=1000),
        ]

    def year(self, txt):
        if txt not in self.year_cache:
            self.year_cache[txt] = text_sprite(txt, self.fy if txt[0].isdigit() else font(FONT_HEAD, 140), fill=GOLD, max_w=None)
        return self.year_cache[txt]

    def apply(self, a, t):
        if 0.5 < t < 69.2:
            if not hasattr(self, "band"):
                Y = np.arange(H, dtype=np.float32)[:, None, None]
                self.band = 1 - 0.38 * np.exp(-((Y - SUB_Y) / 170.0) ** 2)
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
        # Scene 4 year counter: 1922 -> 2026 during the wipe, then "నేడు"
        s4 = 40.4
        if s4 + 0.3 <= t <= 51.6:
            lt = t - s4
            if lt < 3.0:
                txt = "1922"
            elif lt < 8.0:
                q = ease((lt - 3.0) / 5.0)
                txt = str(int(round(1922 + q * (2026 - 1922))))
            else:
                txt = "నేడు"
            op = sstep(s4 + 0.3, s4 + 0.8, t) * (1 - sstep(51.1, 51.6, t))
            a = overlay(a, self.year(txt), W / 2, HEAD_Y, op)
        # end card
        if t >= 68.9:
            k = sstep(68.9, 69.9, t)
            Y = np.arange(H, dtype=np.float32)[:, None, None]
            a = a * (1 - 0.55 * k * smoothstep(300, 1300, Y) * smoothstep(1900, 1100, Y) - 0.15 * k)
            a = overlay(a, self.end[0], W / 2, 860 + 20 * (1 - k), k)
            k2 = sstep(69.5, 70.4, t)
            a = overlay(a, self.end[1], W / 2, 975, k2)
            k3 = sstep(70.0, 70.9, t)
            a = overlay(a, self.end[2], W / 2, 1075, k3)
        return a


def vintage(a, t, amt=1.0):
    rng = np.random.default_rng(int(t * FPS) + 1000)
    a = a * (1 + (rng.random() - 0.5) * 0.06 * amt)
    a = grain(a, t, 0.05 * amt)
    # occasional vertical scratches and dust
    for _ in range(rng.integers(0, 3)):
        x = int(rng.uniform(40, W - 40))
        a[:, x:x + 2] = a[:, x:x + 2] * 0.75 + 0.25 * 0.9
    for _ in range(rng.integers(0, 6)):
        x, y, r = int(rng.uniform(0, W)), int(rng.uniform(0, H)), int(rng.uniform(1, 4))
        a[max(0, y - r):y + r, max(0, x - r):x + r] *= 0.4
    return a


class Timeline:
    def __init__(self):
        self.cache = {}
        self.ov = Overlays()

    def scene(self, name):
        if name not in self.cache:
            self.cache[name] = getattr(scenes, name)()
        return self.cache[name]

    def render_scene(self, idx, t):
        name, st, en = SCENES[idx]
        sc = self.scene(name)
        a = sc.frame(min(max(t - st, 0.0), sc.dur))
        if name in VINTAGE:
            a = vintage(a, t)
        elif name == "Scene4":
            lt = t - st
            amt = 1 - sstep(3.0, 6.0, lt)
            if amt > 0.01:
                a = vintage(a, t, amt)
        return a

    def frame(self, t):
        idx = [i for i, (_, st, en) in enumerate(SCENES) if st <= t < en]
        idx = idx[0] if idx else len(SCENES) - 1
        a = self.render_scene(idx, t)
        name, st, en = SCENES[idx]
        # crossfade with neighbour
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
        # fade in / out
        a = a * sstep(0.0, 0.6, t) * (1 - sstep(TOTAL - 0.6, TOTAL, t))
        a = self.ov.apply(a, t)
        return np.clip(a, 0, 1)


def worker(i, f0, f1, out):
    tl = Timeline()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        a = tl.frame(f / FPS)
        p.stdin.write((a * 255 + 0.5).astype(np.uint8).tobytes())
        if f % 60 == 0:
            print(f"[w{i}] frame {f}/{f1}", flush=True)
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    nframes = int(TOTAL * FPS)
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    outdir = f"{ROOT}/build/chunks"
    os.makedirs(outdir, exist_ok=True)
    bounds = np.linspace(0, nframes, nw + 1).astype(int)
    procs = []
    for i in range(nw):
        pr = Process(target=worker, args=(i, bounds[i], bounds[i + 1], f"{outdir}/chunk_{i:02d}.mp4"))
        pr.start()
        procs.append(pr)
    for pr in procs:
        pr.join()
    with open(f"{outdir}/list.txt", "w") as fh:
        for i in range(nw):
            fh.write(f"file 'chunk_{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{outdir}/list.txt",
                    "-c", "copy", f"{ROOT}/build/video_noaudio.mp4"], check=True)
    print("done")
