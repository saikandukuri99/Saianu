"""Mix v2 audio: voiceovers, ducked score, forest ambience, scene SFX beds and whooshes."""
import subprocess
import render2 as R

A = f"{R.ROOT}/audio"
V = f"{R.ROOT}/v2/audio"
T = R.TOTAL
inputs, filters, labels = [], [], []


def inp(path, loop=False):
    if loop:
        inputs.extend(["-stream_loop", "-1"])
    inputs.extend(["-i", path])
    return len([x for x in inputs if x == "-i"]) - 1


for k, (name, st, en, vo) in enumerate(R.SCENES):
    i = inp(f"{V}/{vo}.mp3")
    ms = int((st + R.VO_OFFSET) * 1000)
    filters.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.0[vo{k}]")
vos = "".join(f"[vo{k}]" for k in range(len(R.SCENES)))
filters.append(f"{vos}amix=inputs={len(R.SCENES)}:normalize=0,apad,atrim=0:{T}[voall]")
filters.append("[voall]asplit=2[vo][vosc]")
i = inp(f"{V}/music2.wav")
filters.append(f"[{i}:a]volume=0.55[mus]")
filters.append("[mus][vosc]sidechaincompress=threshold=0.04:ratio=6:attack=30:release=450[mduck]")
i = inp(f"{A}/forest.mp3", loop=True)
filters.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},volume=0.20[amb]")
labels += ["[vo]", "[mduck]", "[amb]"]
beds = [("sfx_work", 36.2, 59.8, 0.30), ("sfx_march", 62.0, 77.4, 0.38), ("sfx_traffic", 85.6, 99.6, 0.34),
        ("sfx_roller", 99.8, 110.2, 0.30)]
for n, (f, a, b, vol) in enumerate(beds):
    i = inp(f"{V}/{f}.mp3", loop=True)
    d = b - a
    ms = int(a * 1000)
    filters.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{d:.2f},"
                   f"afade=t=in:d=1.2,afade=t=out:st={d - 1.2:.2f}:d=1.2,volume={vol},adelay={ms}|{ms}[bed{n}]")
    labels.append(f"[bed{n}]")
wh = [s[1] - 0.35 for s in R.SCENES[1:]]
i = inp(f"{A}/whoosh.mp3")
filters.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(wh)}" + "".join(f"[w{k}]" for k in range(len(wh))))
for k, t0 in enumerate(wh):
    ms = int(t0 * 1000)
    filters.append(f"[w{k}]volume=0.35,adelay={ms}|{ms}[wd{k}]")
    labels.append(f"[wd{k}]")
filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{T},"
               f"afade=t=out:st={T - 1.0}:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[out]",
                                                          "-ar", "48000", f"{V}/mix2.wav"]
subprocess.run(cmd, check=True)
print("mix2.wav done")
