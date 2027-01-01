"""Concat render chunks, mix VO + ducked music + SFX at -14 LUFS, mux -> QR_UPI_9x16.mp4; also writes the SRT."""
import json, subprocess, sys
ROOT = "/home/user/Saianu/qr_upi_reel"
A = f"{ROOT}/audio"
TL = json.load(open(f"{ROOT}/build/web/timeline.json"))
T = TL["total"]
chunks = sys.argv[1:]
# 1) video concat
lst = f"{ROOT}/build/chunks.txt"
open(lst, "w").write("".join(f"file '{c}'\n" for c in chunks))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{ROOT}/build/video_noaudio.mp4"], check=True)
# 2) audio
inputs, F = [], []
def inp(p):
    inputs.extend(["-i", p]); return inputs.count("-i") - 1
fmt = "aresample=48000,aformat=channel_layouts=stereo"
for k, b in enumerate(TL["beats"]):
    i = inp(f"{A}/q{k + 1}.mp3"); ms = int(b["vo"] * 1000)
    F.append(f"[{i}:a]{fmt},adelay={ms}|{ms}[v{k}]")
n = len(TL["beats"])
F.append("".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,apad,atrim=0:{T},asplit=2[vo][sc]")
i = inp(f"{A}/music.wav"); F.append(f"[{i}:a]{fmt},volume=0.32[mus]")
i = inp(f"{A}/sfx.wav"); F.append(f"[{i}:a]{fmt},volume=0.55[sfx]")
F.append("[mus][sc]sidechaincompress=threshold=0.03:ratio=5:attack=50:release=600[md]")
F.append(f"[vo][md][sfx]amix=inputs=3:normalize=0,atrim=0:{T},afade=t=out:st={T - 1.5:.2f}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(F), "-map", "[out]", "-ar", "48000", f"{A}/mix.wav"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{ROOT}/build/video_noaudio.mp4", "-i", f"{A}/mix.wav", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{ROOT}/QR_UPI_9x16.mp4"], check=True)
# 3) SRT
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int(round((s % 1) * 1000)) % 1000:03}"
with open(f"{ROOT}/QR_UPI_9x16.te.srt", "w") as f:
    for j, (a, b, txt) in enumerate(TL["subs"], 1):
        f.write(f"{j}\n{ts(a)} --> {ts(b)}\n{txt}\n\n")
print("final written")
