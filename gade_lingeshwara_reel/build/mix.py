"""VO + ducked score + ambience beds + whooshes -> audio/mix.wav (-14 LUFS)."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import timeline as TL  # noqa: E402

A = TL.AUD
T = TL.TOTAL
S, VA = TL.SCENES, TL.VO_AT
inputs, F, labels = [], [], []


def inp(p, loop=False):
    if loop:
        inputs.extend(["-stream_loop", "-1"])
    inputs.extend(["-i", p])
    return inputs.count("-i") - 1


fmt = "aresample=48000,aformat=channel_layouts=stereo"
for k, name in enumerate(TL.VO):
    i = inp(f"{A}/{name}.mp3")
    ms = int(VA[k] * 1000)
    F.append(f"[{i}:a]{fmt},adelay={ms}|{ms}[v{k}]")
F.append("".join(f"[v{k}]" for k in range(len(TL.VO))) + f"amix=inputs={len(TL.VO)}:normalize=0,apad,atrim=0:{T},asplit=2[vo][sc]")
i = inp(f"{A}/music.wav")
F.append(f"[{i}:a]{fmt},volume=0.6[mus]")
F.append("[mus][sc]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=700[md]")
labels += ["[vo]", "[md]"]
beds = [("sfx_dig", 0.0, S[1] + 6.5, 0.30, True),
        ("sfx_temple", VA[1] + 12.0, S[2] + 1.0, 0.22, True),
        ("sfx_reveal", S[2] + 0.2, S[3] + 0.6, 0.42, False),
        ("sfx_temple", S[3] - 0.3, S[4] + 0.8, 0.24, True),
        ("sfx_festival", S[4] - 0.4, S[5] + 1.2, 0.40, True),
        ("sfx_temple", S[5] - 0.3, T, 0.26, True)]
for k, (f, a, b, vol, loop) in enumerate(beds):
    i = inp(f"{A}/{f}.mp3", loop)
    d = b - a
    ms = int(a * 1000)
    F.append(f"[{i}:a]{fmt},apad,atrim=0:{d:.2f},afade=t=in:d=1.0,afade=t=out:st={max(0, d - 1.5):.2f}:d=1.5,volume={vol},adelay={ms}|{ms}[b{k}]")
    labels.append(f"[b{k}]")
wh = [s - 0.3 for s in S[1:]] + [VA[2] + 14.3]
i = inp(f"{A}/whoosh.mp3")
F.append(f"[{i}:a]{fmt},asplit={len(wh)}" + "".join(f"[w{k}]" for k in range(len(wh))))
for k, t0 in enumerate(wh):
    ms = int(t0 * 1000)
    F.append(f"[w{k}]volume=0.16,adelay={ms}|{ms}[wd{k}]")
    labels.append(f"[wd{k}]")
F.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{T},afade=t=out:st={T - 1.5:.2f}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(F), "-map", "[out]", "-ar", "48000",
                f"{A}/mix.wav"], check=True)
print("mix done")
