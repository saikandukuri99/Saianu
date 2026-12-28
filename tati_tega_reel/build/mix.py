"""VO + ducked music + SFX -> audio/mix.wav (-14 LUFS), then mux the final video."""
import subprocess
import comp as D

A = f"{D.ROOT}/audio"
T = D.TOTAL
inputs, F = [], []


def inp(p):
    inputs.extend(["-i", p])
    return inputs.count("-i") - 1


fmt = "aresample=48000,aformat=channel_layouts=stereo"
for k, st, en in D.SCENES:
    i = inp(f"{A}/t{k + 1}.mp3")
    ms = int((st + D.LEAD) * 1000)
    F.append(f"[{i}:a]{fmt},adelay={ms}|{ms}[v{k}]")
F.append("".join(f"[v{k}]" for k in range(D.NV)) + f"amix=inputs={D.NV}:normalize=0,apad,atrim=0:{T},asplit=2[vo][sc]")
i = inp(f"{A}/music.wav")
F.append(f"[{i}:a]{fmt},volume=0.5[mus]")
i = inp(f"{A}/sfx.wav")
F.append(f"[{i}:a]{fmt},volume=0.6[sfx]")
F.append("[mus][sc]sidechaincompress=threshold=0.035:ratio=4:attack=60:release=600[md]")
F.append(f"[vo][md][sfx]amix=inputs=3:normalize=0,atrim=0:{T},afade=t=out:st={T - 1.2:.2f}:d=1.2,"
         f"loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(F), "-map", "[out]",
                "-ar", "48000", f"{A}/mix.wav"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D.ROOT}/build/video_noaudio.mp4", "-i", f"{A}/mix.wav",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                f"{D.ROOT}/Tati_Tega_9x16.mp4"], check=True)
print("final written")
