"""VO + ducked music + engine SFX bed + whooshes -> audio/mix.wav (-14 LUFS)."""
import subprocess
import engine as D

A = f"{D.ROOT}/audio"
T = D.TOTAL
inputs, F, labels = [], [], []


def inp(p):
    inputs.extend(["-i", p])
    return inputs.count("-i") - 1


fmt = "aresample=48000,aformat=channel_layouts=stereo"
for k, st, en in D.SCENES:
    i = inp(f"{A}/e{k + 1}.mp3")
    ms = int((st + D.LEAD) * 1000)
    F.append(f"[{i}:a]{fmt},adelay={ms}|{ms}[v{k}]")
F.append("".join(f"[v{k}]" for k in range(D.NV)) + f"amix=inputs={D.NV}:normalize=0,apad,atrim=0:{T},asplit=2[vo][sc]")
i = inp(f"{A}/music.wav")
F.append(f"[{i}:a]{fmt},volume=0.5[mus]")
i = inp(f"{A}/sfx_engine.wav")
F.append(f"[{i}:a]{fmt},volume=0.55[sfx]")
F.append("[mus][sfx]amix=inputs=2:normalize=0[bed]")
F.append("[bed][sc]sidechaincompress=threshold=0.035:ratio=4:attack=60:release=600[md]")
labels += ["[vo]", "[md]"]
wh = [s[1] - 0.15 for s in D.SCENES[1:]]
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
