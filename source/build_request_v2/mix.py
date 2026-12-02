# Place the ElevenLabs VO clips on the timeline, duck the music under them, mux with video.
# Usage: python3 mix.py <video.mp4> <music.wav> <vo_dir> <out.mp4>
import sys, os, subprocess, wave
import numpy as np
from script import TL, TOTAL

video, music, vodir, out = sys.argv[1:5]
SR = 48000
n = int(TOTAL * SR)
vo = np.zeros((n, 2), np.float32)
for L in TL:
    src = next(os.path.join(vodir, L["id"] + e) for e in (".mp3", ".wav") if os.path.exists(os.path.join(vodir, L["id"] + e)))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,aecho=0.8:0.5:28|47:0.10|0.06",
                          "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2)
    i = int(L["start"] * SR)
    a = a[: n - i]
    vo[i:i + len(a)] += a
tmp = out + ".vo.wav"
with wave.open(tmp, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(vo, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", tmp, "-i", music, "-filter_complex",
                "[1:a]volume=1.0,asplit=2[v][sc];"
                "[2:a]volume=0.22[m];"
                "[m][sc]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=500[md];"
                "[v][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                "-movflags", "+faststart", out], check=True)
os.remove(tmp)
print("wrote", out)
