"""Synthesise an understated corporate underscore that follows the story's moods,
then mix it under the voice-over with ducking. Writes vo/music.wav and vo/mix.wav."""
import json, os, subprocess
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
VO = os.path.join(HERE, "vo")
SR = 48000
tl = json.load(open(os.path.join(VO, "timeline.json")))
T = tl["total"]
L = {l["id"]: l for l in tl["lines"]}
N = int(T * SR)
t = np.arange(N) / SR

def hz(m): return 440 * 2 ** ((m - 69) / 12)

# mood sections: (start, chord list of midi notes, brightness 0..1, pulse)
def s(i): return L[i]["start"] - 0.3
SECTIONS = [
    (0.0,        [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]], 0.55, 0.0),  # hook: D maj, slow build
    (s("dpdp"),  [[45, 52, 57, 60], [41, 48, 53, 57]], 0.30, 0.0),          # question: suspended, cooler
    (s("hc1"),   [[45, 52, 57, 60], [46, 53, 58, 61], [45, 52, 57, 60]], 0.18, 0.0),  # problem: thin, dark
    (s("hc3"),   [[50, 57, 62, 66], [55, 62, 67, 71], [52, 59, 64, 67], [57, 64, 69, 73]], 0.75, 1.0),  # solution lift
    (s("ph1"),   [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 58]], 0.18, 0.0),  # problem
    (s("ph3"),   [[50, 57, 62, 66], [55, 62, 67, 71], [57, 64, 69, 73], [47, 54, 59, 62]], 0.8, 1.0),  # solution
    (s("checks"),[[50, 57, 62, 66], [55, 62, 67, 71], [47, 54, 59, 62], [57, 64, 69, 73]], 0.9, 1.0),  # conclusion
    (s("tag1"),  [[50, 57, 62, 66, 74]], 0.85, 0.0),                       # resolve
]
CHORD_LEN = 3.2

out = np.zeros(N)
bright_env = np.zeros(N)
pulse_env = np.zeros(N)
for k, (st, chords, br, pu) in enumerate(SECTIONS):
    en = SECTIONS[k + 1][0] if k + 1 < len(SECTIONS) else T
    a, b = int(st * SR), int(en * SR)
    bright_env[a:b] = br
    pulse_env[a:b] = pu
    nch = max(1, int(np.ceil((en - st) / CHORD_LEN)))
    for c in range(nch):
        cs, ce = st + c * CHORD_LEN, min(en, st + (c + 1) * CHORD_LEN) + 0.8
        i0, i1 = int(cs * SR), min(N, int(ce * SR))
        if i0 >= N: break
        tt = t[i0:i1] - cs
        dur = ce - cs
        env = np.minimum(1, tt / 0.9) * np.minimum(1, np.maximum(0, (dur - tt) / 1.0))
        chord = chords[c % len(chords)]
        for j, m in enumerate(chord):
            f = hz(m)
            det = 1 + 0.0025 * (j - 1.5)
            w = (np.sin(2 * np.pi * f * det * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt + 0.3)
                 + br * 0.18 * np.sin(2 * np.pi * 3 * f * tt))
            out[i0:i1] += w * env * (0.9 if j == 0 else 0.55)
        # bass
        out[i0:i1] += 0.7 * np.sin(2 * np.pi * hz(chord[0] - 12) * tt) * env

# soft rhythmic pulse (muted pluck) in solution/conclusion beats
beat = 60 / 96
pl = np.zeros(N)
for bt in np.arange(0, T, beat / 2):
    i0 = int(bt * SR); i1 = min(N, i0 + int(0.25 * SR))
    if pulse_env[i0] == 0: continue
    tt = t[i0:i1] - bt
    sec = [S for S in SECTIONS if S[0] <= bt][-1]
    ch = sec[1][int((bt - sec[0]) / CHORD_LEN) % len(sec[1])]
    note = ch[[1, 2, 3, 2][int(bt / (beat / 2)) % 4]] + 12
    pl[i0:i1] += np.sin(2 * np.pi * hz(note) * tt) * np.exp(-tt * 14)
out = out / np.max(np.abs(out)) * 0.5 + pl * 0.10

# gentle swells: riser into solutions and the end
for sid in ["hc3", "ph3", "tag1"]:
    st = L[sid]["start"]
    i0, i1 = int((st - 1.6) * SR), int(st * SR)
    tt = np.linspace(0, 1, i1 - i0)
    noise = np.random.default_rng(1).standard_normal(i1 - i0)
    noise = np.convolve(noise, np.ones(40) / 40, mode="same")
    out[i0:i1] += noise * tt ** 2 * 0.35
# fade in/out
fi = int(1.5 * SR); out[:fi] *= np.linspace(0, 1, fi)
fo = int(1.2 * SR); out[-fo:] *= np.linspace(1, 0, fo)
out = out / np.max(np.abs(out)) * 0.8
stereo = np.stack([out, np.roll(out, 240)], 1).astype(np.float32)
sf.write(os.path.join(VO, "music_dry.wav"), stereo, SR)

# brightness automation via lowpass, reverb, then mix with ducking
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(VO, "music_dry.wav"), "-af",
                "lowpass=f=2600,aecho=0.8:0.6:120|260:0.25|0.15,highpass=f=60,volume=-4dB",
                os.path.join(VO, "music.wav")], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error",
                "-i", os.path.join(VO, "voiceover_raw.wav"), "-i", os.path.join(VO, "music.wav"),
                "-filter_complex",
                "[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,"
                "acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-16:TP=-1.5:LRA=9[v];"
                "[v]asplit[v1][v2];"
                "[1:a]volume=-15dB[m];[m][v2]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=500[md];"
                "[v1][md]amix=inputs=2:normalize=0,alimiter=limit=0.95[out]",
                "-map", "[out]", "-ar", "48000", os.path.join(VO, "mix.wav")], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(VO, "voiceover_raw.wav"), "-af",
                "aresample=48000,loudnorm=I=-16:TP=-1.5", os.path.join(VO, "voiceover_stem.wav")], check=True)
print("done", T)
