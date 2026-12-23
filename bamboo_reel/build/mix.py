"""VO + ducked music + ambience beds + chop SFX + whooshes -> audio/mix.wav (-14 LUFS)."""
import subprocess
import bamboo as D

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
    i = inp(f"{A}/b{k + 1}.mp3")
    ms = int((st + D.LEAD) * 1000)
    F.append(f"[{i}:a]{fmt},adelay={ms}|{ms}[v{k}]")
F.append("".join(f"[v{k}]" for k in range(D.NV)) + f"amix=inputs={D.NV}:normalize=0,apad,atrim=0:{T},asplit=2[vo][sc]")
i = inp(f"{A}/music.wav")
F.append(f"[{i}:a]{fmt},volume=0.5[mus]")
F.append("[mus][sc]sidechaincompress=threshold=0.035:ratio=4:attack=60:release=600[md]")
labels += ["[vo]", "[md]"]
i = inp(f"{A}/sfx_chop.wav")
F.append(f"[{i}:a]{fmt},volume=0.9[chop]")
labels.append("[chop]")
S = [s[1] for s in D.SCENES]
beds = [("sfx_forest", 0.0, S[3], 0.30),
        ("sfx_forest", S[3] - 0.3, S[5] + 0.5, 0.14),
        ("sfx_market", S[4] - 0.3, S[5] + 0.8, 0.24),
        ("sfx_dusk", S[5] - 0.4, T, 0.32)]
for k, (f, a, b, vol) in enumerate(beds):
    i = inp(f"{A}/{f}.mp3", True)
    d = b - a
    ms = int(a * 1000)
    F.append(f"[{i}:a]{fmt},atrim=0:{d:.2f},afade=t=in:d=1.2,afade=t=out:st={max(0, d - 1.5):.2f}:d=1.5,volume={vol},adelay={ms}|{ms}[b{k}]")
    labels.append(f"[b{k}]")
wh = [s - 0.15 for s in S[1:]] + [S[1] + D.CUT_T - 0.15]
i = inp(f"{A}/whoosh.mp3")
F.append(f"[{i}:a]{fmt},asplit={len(wh)}" + "".join(f"[w{k}]" for k in range(len(wh))))
for k, t0 in enumerate(wh):
    ms = int(t0 * 1000)
    F.append(f"[w{k}]volume=0.16,adelay={ms}|{ms}[wd{k}]")
    labels.append(f"[wd{k}]")
F.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{T},afade=t=out:st={T - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(F), "-map", "[out]", "-ar", "48000",
                f"{A}/mix.wav"], check=True)
print("mix done")
