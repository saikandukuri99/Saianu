# Local emotional voice-over (Kokoro neural TTS) with per-phrase emotion shaping:
# speed, pitch (rubberband, formant-preserving), tremolo for anxiety, EQ brightness/warmth,
# real pauses, and synthesized sighs / breaths / soft chuckles.
# Writes <out>/<line_id>.wav and timing_override.json (exact phrase starts for subtitles + animation).
import sys, os, json, subprocess
import numpy as np
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(HERE, "..", "models")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "vo_local")
os.makedirs(OUT, exist_ok=True)
K = Kokoro(os.path.join(MD, "kokoro-v1.0.onnx"), os.path.join(MD, "voices-v1.0.bin"))
SR = 24000
FEMALE = "af_heart"
MALE = "am_michael"
rng = np.random.default_rng(4)

# emotion presets: speed, pitch semitones, gain dB, extra ffmpeg filter
EMO = {
    "stressed":   dict(speed=1.07, pitch=0.7,  gain=0.5, fx="tremolo=f=5.5:d=0.07,equalizer=f=3000:t=q:w=1:g=2"),
    "weary":      dict(speed=0.86, pitch=-1.2, gain=-1.0, fx="equalizer=f=4000:t=q:w=1:g=-2"),
    "frustrated": dict(speed=1.04, pitch=-0.3, gain=1.0, fx="acompressor=threshold=-22dB:ratio=3,equalizer=f=1800:t=q:w=1:g=2.5"),
    "deflated":   dict(speed=0.92, pitch=-0.9, gain=-1.0, fx="equalizer=f=4000:t=q:w=1:g=-2"),
    "curious":    dict(speed=0.95, pitch=1.3,  gain=0.0, fx="equalizer=f=5000:t=q:w=1:g=2"),
    "hopeful":    dict(speed=1.00, pitch=1.0,  gain=0.5, fx="equalizer=f=5000:t=q:w=1:g=2"),
    "relieved":   dict(speed=0.93, pitch=1.7,  gain=0.0, fx="equalizer=f=5500:t=q:w=1:g=3"),
    "joyful":     dict(speed=1.06, pitch=1.8,  gain=1.5, fx="equalizer=f=5500:t=q:w=1:g=3.5"),
    "warm":       dict(speed=0.93, pitch=-0.2, gain=0.0, fx="equalizer=f=220:t=q:w=1:g=2.5,equalizer=f=6000:t=q:w=1:g=-1"),
    "happy":      dict(speed=1.04, pitch=0.9,  gain=1.0, fx="equalizer=f=5000:t=q:w=1:g=2.5"),
    "confident":  dict(speed=1.00, pitch=-0.3, gain=1.0, fx="acompressor=threshold=-20dB:ratio=2.5,equalizer=f=150:t=q:w=1:g=2"),
    "upbeat":     dict(speed=1.06, pitch=0.7,  gain=1.0, fx="equalizer=f=5000:t=q:w=1:g=2"),
    "excited":    dict(speed=1.10, pitch=1.4,  gain=2.0, fx="equalizer=f=5000:t=q:w=1:g=3"),
    "proud":      dict(speed=0.97, pitch=0.3,  gain=1.5, fx="equalizer=f=150:t=q:w=1:g=2,equalizer=f=5000:t=q:w=1:g=2"),
}

# Each line: list of steps. ("say", chunk_index_or_None, emotion, text) | ("pause", s) | ("sigh", s) | ("breath", s) | ("chuckle",)
LINES = {
    "01_F": (FEMALE, [("breath", 0.35), ("say", 0, "stressed", "It's Monday morning..."), ("pause", 0.35),
                      ("say", 1, "stressed", "and the auditors want every invoice from five years ago"), ("pause", 0.08),
                      ("say", 2, "stressed", "that was paid without a goods receipt."), ("pause", 0.3), ("sigh", 0.9), ("pause", 0.1),
                      ("say", 3, "weary", "By Friday.")]),
    "02_F": (FEMALE, [("say", 0, "frustrated", "Those records are stuck in two old systems,"), ("pause", 0.12),
                      ("say", 1, "frustrated", "Oracle E-Business Suite, and SAP E C C."), ("pause", 0.3),
                      ("say", 2, "frustrated", "Read-only since 2023."), ("pause", 0.3), ("sigh", 0.8),
                      ("say", 3, "deflated", "We keep paying to run them..."), ("pause", 0.3),
                      ("say", 4, "deflated", "and almost nobody left can still report on them.")]),
    "03_M": (MALE, [("say", 0, "warm", "Hey. Take a breath."), ("pause", 0.45),
                    ("say", 1, "happy", "This is exactly what Solix C D P was built for!"), ("pause", 0.25),
                    ("say", 2, "proud", "More than twenty years of enterprise application archiving.")]),
    "04_M": (MALE, [("say", 0, "confident", "For Oracle E-Business Suite and SAP,"), ("pause", 0.12),
                    ("say", 1, "confident", "Solix archives the inactive data..."), ("pause", 0.25),
                    ("say", 2, "confident", "then retires the old system."), ("pause", 0.3),
                    ("say", 3, "happy", "For good!")]),
    "05_M": (MALE, [("say", 0, "upbeat", "Data moves out on policy,"), ("pause", 0.1),
                    ("say", 1, "upbeat", "and stays searchable for as long as the law requires."), ("pause", 0.3),
                    ("say", 2, "excited", "Your databases get thirty to sixty percent smaller!")]),
    "06_M": (MALE, [("say", 0, "excited", "And Data Sense maps those cryptic tables to plain business terms."), ("pause", 0.3),
                    ("say", 1, "happy", "Invoice. Goods receipt. Payment."), ("pause", 0.35),
                    ("say", 2, "excited", "Dark data becomes readable!")]),
    "07_F": (FEMALE, [("breath", 0.3), ("say", 0, "curious", "Wait... so I can just ask it?"), ("pause", 0.45),
                      ("say", 1, "hopeful", "Which F Y twenty twenty-one, twenty-two invoices were paid without a goods receipt?")]),
    "08_M": (MALE, [("say", 0, "happy", "Just ask!"), ("pause", 0.35),
                    ("say", 1, "happy", "Every answer cites its source,"), ("pause", 0.1),
                    ("say", 2, "confident", "and every question is permission-checked and audit-logged.")]),
    "09_F": (FEMALE, [("chuckle",), ("pause", 0.1), ("say", 0, "relieved", "That's it?"), ("pause", 0.45),
                      ("say", 1, "joyful", "Our application history isn't dead weight anymore."), ("pause", 0.2),
                      ("say", 2, "joyful", "It's A I activated data!")]),
    "10_M": (MALE, [("say", 0, "proud", "Solix C D P. Built for enterprise applications."), ("pause", 0.25),
                    ("say", 1, "upbeat", "Oracle, SAP, and many more."), ("pause", 0.3),
                    ("say", 2, "excited", "Come talk to us at the booth!")]),
}

def bandnoise(n, lo, hi):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    g = 1 / np.sqrt(1 + (f / hi) ** 4) * (1 - 1 / np.sqrt(1 + (f / lo) ** 4))
    return np.fft.irfft(X * g, n)

def sigh(d):
    n = int(d * SR); t = np.arange(n) / SR
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5 * np.exp(-t * 0.8)
    s = bandnoise(n, 250, 2200) * e
    # faint voiced "hhh-ah" falling pitch
    f0 = 210 - 70 * t / d
    v = np.sin(2 * np.pi * np.cumsum(f0) / SR) * e * 0.05
    s = s / (np.abs(s).max() + 1e-9) * 0.16 + v
    return s

def breath(d):
    n = int(d * SR); t = np.arange(n) / SR
    e = np.sin(np.pi * t / d) ** 2
    s = bandnoise(n, 600, 5000) * e
    return s / (np.abs(s).max() + 1e-9) * 0.07

def chuckle():
    out = []
    for k, (dur, amp) in enumerate([(0.09, 0.9), (0.08, 0.75), (0.09, 0.55)]):
        n = int(dur * SR); t = np.arange(n) / SR
        e = np.sin(np.pi * t / dur) ** 1.2
        f0 = 240 - k * 15
        v = (np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(4 * np.pi * f0 * t)) * 0.35 + bandnoise(n, 500, 3500) * 2.0
        s = v * e
        out.append(s / (np.abs(s).max() + 1e-9) * 0.10 * amp)
        out.append(np.zeros(int(0.07 * SR)))
    return np.concatenate(out)

def shape(audio, emo):
    p = EMO[emo]
    ratio = 2 ** (p["pitch"] / 12)
    af = "rubberband=pitch=%.4f:formant=preserved,%s,volume=%.1fdB" % (ratio, p["fx"], p["gain"])
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", af, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=audio.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)

def trim(a, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0: return a
    s = max(0, idx[0] - int(0.02 * SR)); e = min(len(a), idx[-1] + int(0.06 * SR))
    return a[s:e]

override = {}
for lid, (voice, steps) in LINES.items():
    parts, starts, pos = [], {}, 0
    for st in steps:
        if st[0] == "say":
            _, ci, emo, txt = st
            a, sr = K.create(txt, voice=voice, speed=EMO[emo]["speed"], lang="en-us")
            a = trim(np.asarray(a, np.float32))
            a = shape(a, emo)
            if ci is not None and ci not in starts: starts[ci] = pos / SR
        elif st[0] == "pause": a = np.zeros(int(st[1] * SR), np.float32)
        elif st[0] == "sigh": a = sigh(st[1]).astype(np.float32)
        elif st[0] == "breath": a = breath(st[1]).astype(np.float32)
        elif st[0] == "chuckle": a = chuckle().astype(np.float32)
        parts.append(a); pos += len(a)
    line = np.concatenate(parts)
    line = np.concatenate([line, np.zeros(int(0.15 * SR), np.float32)])
    # normalise peak; fades
    line = line / (np.abs(line).max() + 1e-9) * 0.89
    f = int(0.01 * SR); line[:f] *= np.linspace(0, 1, f); line[-f:] *= np.linspace(1, 0, f)
    import soundfile as sf
    sf.write(os.path.join(OUT, lid + ".wav"), line, SR, subtype="PCM_24")
    # subtitle chunk starts (relative to line start): shift slightly earlier so text leads the voice
    ss = [max(0.0, starts[i] - 0.08) for i in sorted(starts)]
    override[lid] = dict(dur=round(len(line) / SR, 3), starts=[round(s, 3) for s in ss])
    print(lid, override[lid])
json.dump(override, open(os.path.join(HERE, "timing_override.json"), "w"), indent=1)
