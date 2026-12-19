"""Mix: VO + ducked music + SFX beds + whooshes/clicks -> audio/mix.wav (-14 LUFS)."""
import subprocess
import cartoon as E
import explainer as X

A = f"{E.ROOT}/audio"
T = E.TOTAL
inputs, F, labels = [], [], []


def inp(p, loop=False):
    if loop:
        inputs.extend(["-stream_loop", "-1"])
    inputs.extend(["-i", p])
    return inputs.count("-i") - 1


fmt = "aresample=48000,aformat=channel_layouts=stereo"
for k, (n, st, en, vo) in enumerate(E.SCENES):
    i = inp(f"{A}/{vo}.mp3")
    ms = int((st + E.VO_OFF - E.SHIFT) * 1000)
    F.append(f"[{i}:a]{fmt},adelay={ms}|{ms}[v{k}]")
F.append("".join(f"[v{k}]" for k in range(len(E.SCENES))) + f"amix=inputs={len(E.SCENES)}:normalize=0,apad,atrim=0:{T},asplit=2[vo][sc]")
i = inp(f"{A}/music.wav")
F.append(f"[{i}:a]{fmt},volume=0.5[mus]")
F.append("[mus][sc]sidechaincompress=threshold=0.035:ratio=5:attack=40:release=500[md]")
labels += ["[vo]", "[md]"]
S = {n: st for n, st, en, vo in E.SCENES}
beds = [("sfx_rain", True, S["S3"] + 0.6, S["S4"] - 0.2, 0.32),
        ("sfx_turbine", False, S["S4"] + 2.2, S["S5"] + 0.6, 0.30),
        ("sfx_hum", True, S["S5"] + 0.2, S["S6"] + 5.0, 0.22)]
for k, (f, loop, a, b, vol) in enumerate(beds):
    i = inp(f"{A}/{f}.mp3", loop)
    d = b - a
    ms = int(a * 1000)
    F.append(f"[{i}:a]{fmt},atrim=0:{d:.2f},afade=t=in:d=1.0,afade=t=out:st={d - 1.5:.2f}:d=1.5,volume={vol},adelay={ms}|{ms}[b{k}]")
    labels.append(f"[b{k}]")
scene_starts = [st for n, st, en, vo in E.SCENES[1:]]
wh = [st - 0.3 for st in scene_starts]
i = inp(f"{A}/whoosh.mp3")
F.append(f"[{i}:a]{fmt},asplit={len(wh)}" + "".join(f"[w{k}]" for k in range(len(wh))))
for k, t0 in enumerate(wh):
    ms = int(t0 * 1000)
    F.append(f"[w{k}]volume=0.28,adelay={ms}|{ms}[wd{k}]")
    labels.append(f"[wd{k}]")
clicks = [(1.05 - E.SHIFT, 0.9)] + [(s0 - 0.02, 0.4) for s0, s1, sst, fn in E.SHOTS[1:] if min(abs(s0 - x) for x in scene_starts) > 0.1]
i = inp(f"{A}/click.wav")
F.append(f"[{i}:a]{fmt},asplit={len(clicks)}" + "".join(f"[c{k}]" for k in range(len(clicks))))
for k, (t0, v) in enumerate(clicks):
    ms = int(t0 * 1000)
    F.append(f"[c{k}]volume={v},adelay={ms}|{ms}[cd{k}]")
    labels.append(f"[cd{k}]")
F.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{T},afade=t=out:st={T - 1:.2f}:d=1,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(F), "-map", "[out]", "-ar", "48000",
                f"{A}/mix.wav"], check=True)
print("mix done")
