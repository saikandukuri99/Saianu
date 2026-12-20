"""VO + ducked music + ambience beds + soft whooshes -> audio/mix.wav (-14 LUFS)."""
import subprocess
import santha as D

A = f"{D.ROOT}/audio"
T = D.TOTAL
inputs, F, labels = [], [], []


def inp(p, loop=False):
    if loop:
        inputs.extend(["-stream_loop", "-1"])
    inputs.extend(["-i", p])
    return inputs.count("-i") - 1


fmt = "aresample=48000,aformat=channel_layouts=stereo"
for k, st, en in D.SCENES:
    i = inp(f"{A}/{D.VO_FILES[k]}.mp3")
    ms = int((st + D.LEAD) * 1000)
    F.append(f"[{i}:a]{fmt},adelay={ms}|{ms}[v{k}]")
F.append("".join(f"[v{k}]" for k in range(7)) + f"amix=inputs=7:normalize=0,apad,atrim=0:{T},asplit=2[vo][sc]")
i = inp(f"{A}/music.wav")
F.append(f"[{i}:a]{fmt},volume=0.55[mus]")
F.append("[mus][sc]sidechaincompress=threshold=0.035:ratio=4:attack=60:release=600[md]")
labels += ["[vo]", "[md]"]
S = [s[1] for s in D.SCENES]
beds = [("sfx_market", 0.0, S[1] + 0.8, 0.26),
        ("sfx_road", S[1] - 0.3, S[2] + 0.8, 0.30),
        ("sfx_market", S[2] - 0.2, S[5] + 1.5, 0.26),
        ("sfx_market", S[3] - 0.5, S[5] + 0.5, 0.16),
        ("sfx_river", 0.0, S[1] + 0.6, 0.10),
        ("sfx_river", S[5] - 0.4, S[6] + 1.5, 0.32),
        ("sfx_dusk", S[6] - 0.4, T, 0.34)]
for k, (f, a, b, vol) in enumerate(beds):
    i = inp(f"{A}/{f}.mp3", True)
    d = b - a
    ms = int(a * 1000)
    F.append(f"[{i}:a]{fmt},atrim=0:{d:.2f},afade=t=in:d=1.2,afade=t=out:st={max(0, d - 1.5):.2f}:d=1.5,volume={vol},adelay={ms}|{ms}[b{k}]")
    labels.append(f"[b{k}]")
wh = [s - 0.25 for s in S[1:]]
i = inp(f"{A}/whoosh.mp3")
F.append(f"[{i}:a]{fmt},asplit={len(wh)}" + "".join(f"[w{k}]" for k in range(len(wh))))
for k, t0 in enumerate(wh):
    ms = int(t0 * 1000)
    F.append(f"[w{k}]volume=0.14,adelay={ms}|{ms}[wd{k}]")
    labels.append(f"[wd{k}]")
F.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{T},afade=t=out:st={T - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(F), "-map", "[out]", "-ar", "48000",
                f"{A}/mix.wav"], check=True)
print("mix done")
