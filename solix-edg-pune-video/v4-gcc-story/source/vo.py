"""Generate a two-voice (male + female) voice-over with per-line emotion shaping.

Emotion is shaped per line with: speaking speed (Kokoro), pitch (rubberband),
loudness, a touch of warmth/brightness EQ, and the pause that follows the line.
Outputs vo/lineNN.wav, vo/voiceover.wav and vo/timeline.json.
"""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.join(HERE, "..", "kok")

OUT = os.path.join(HERE, "vo")
os.makedirs(OUT, exist_ok=True)
SR = 24000

MALE, FEMALE = "am_michael", "af_heart"

# Exactly two voice treatments: the female voice tells the problem, the male voice the solution.
EMO = {
    "problem":  dict(speed=0.93, pitch=-0.4, gain=0.0, eq="dark"),    # female: concerned, unhurried
    "solution": dict(speed=0.96, pitch=-0.5, gain=1.0, eq="warm"),    # male: confident, assured
}
EQ = {
    "warm":   "equalizer=f=180:t=q:w=1:g=2,equalizer=f=6000:t=q:w=1:g=-1",
    "dark":   "equalizer=f=4500:t=q:w=1:g=-2,equalizer=f=220:t=q:w=1:g=1.5",
}
P, Sx = "problem", "solution"
# id, speaker, treatment, spoken text (phonetic), caption text, pause after (s)
LINES = [
    ("title",   "M", Sx, "Solix Enterprise Data Governance.", "Solix Enterprise Data Governance.", 0.9),
    ("monday",  "F", P,  "Monday morning.", "Monday morning.", 0.35),
    ("asks",    "F", P,  "Headquarters asks a simple question.", "Headquarters asks a simple question.", 0.8),
    ("erp",     "F", P,  "The old E R P says one number.", "The old ERP says one number.", 0.3),
    ("crm",     "F", P,  "The C R M says another.", "The CRM says another.", 0.3),
    ("dw",      "F", P,  "The data warehouse says a third.", "The data warehouse says a third.", 0.8),
    ("nobody",  "F", P,  "Nobody knows which is right.", "Nobody knows which is right.", 0.4),
    ("noone",   "F", P,  "There's no one answer, no owner, and no way to tell where the answer came from.",
     "There's no one answer, no owner, and no way to tell where the answer came from.", 1.1),
    ("ai",      "F", P,  "Meanwhile, A I reads all three systems and gives a fourth number.",
     "Meanwhile, AI reads all three systems and gives a fourth number.", 0.7),
    ("good",    "F", P,  "A good answer isn't enough.", "A good answer isn't enough.", 0.35),
    ("prove",   "F", P,  "You have to prove where it came from, which rules applied, and who stands behind it.",
     "You have to prove where it came from, which rules applied, and who stands behind it.", 1.3),
    ("turn",    "M", Sx, "Now picture that Monday with Solix E D G.", "Now picture that Monday with Solix EDG.", 0.7),
    ("gov",     "M", Sx, "Solix E D G delivers governed context for enterprise A I: context your people and your A I can rely on,",
     "Solix EDG delivers governed context for enterprise AI: context your people and your AI can rely on,", 0.2),
    ("checks",  "M", Sx, "because it passes five checks: consistent. traceable. reliable. compliant. and accountable.",
     "because it passes five checks: consistent, traceable, reliable, compliant and accountable.", 0.6),
    ("place",   "M", Sx, "E D G governs your data where it already lives. Nothing is copied.",
     "EDG governs your data where it already lives. Nothing is copied.", 0.4),
    ("connect", "M", Sx, "It connects to more than fifteen platforms, including Databricks, Snowflake, Microsoft and more.",
     "It connects to more than fifteen platforms, including Databricks, Snowflake, Microsoft and more.", 0.6),
    ("policy",  "M", Sx, "Policy enforcement is built in.", "Policy enforcement is built in.", 0.3),
    ("retain",  "M", Sx, "Data is kept as long as the rules require, frozen under legal hold, and disposed of on schedule.",
     "Data is kept as long as the rules require, frozen under legal hold, and disposed of on schedule.", 0.5),
    ("audit",   "M", Sx, "Every action is on the audit trail.", "Every action is on the audit trail.", 0.5),
    ("resolve", "M", Sx, "So the next time headquarters asks, there's one answer, a named owner, and the proof behind it.",
     "So the next time headquarters asks, there's one answer, a named owner, and the proof behind it.", 1.0),
    ("decades", "M", Sx, "For two decades, Solix has governed the records of Fortune two thousand companies.",
     "For two decades, Solix has governed the records of Fortune 2000 companies.", 0.35),
    ("now",     "M", Sx, "Now we govern the context behind your A I.", "Now we govern the context behind your AI.", 0.45),
    ("tag",     "M", Sx, "Solix E D G: governed context for enterprise A I.", "Solix EDG: governed context for enterprise AI.", 0.0),
]

LEAD_IN = 0.5
SPF = float(os.environ.get("SPF", "1.08"))
PF = float(os.environ.get("PF", "0.9"))   # silence before the first line
TAIL = 1.8      # end-card hold, music only


def main():
    k = Kokoro(os.path.join(KOK, "kokoro-v1.0.onnx"), os.path.join(KOK, "voices-v1.0.bin"))
    timeline, chunks, t = [], [np.zeros(int(LEAD_IN * SR), np.float32)], LEAD_IN
    for i, (lid, spk, emo, say, cap, pause) in enumerate(LINES):
        e = EMO[emo]
        voice = MALE if spk == "M" else FEMALE
        audio, sr = k.create(say, voice=voice, speed=min(1.3, e["speed"] * SPF), lang="en-us")
        raw = os.path.join(OUT, f"raw{i:02d}.wav")
        fin = os.path.join(OUT, f"line{i:02d}.wav")
        sf.write(raw, audio, sr)
        ratio = 2 ** (e["pitch"] / 12)
        af = (f"silenceremove=start_periods=1:start_threshold=-50dB,"
              f"areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
              f"rubberband=pitch={ratio:.4f}:formant=preserved,{EQ[e['eq']]},volume={e['gain']}dB")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", af, "-ar", str(SR), "-ac", "1", fin], check=True)
        a, _ = sf.read(fin, dtype="float32")
        dur = len(a) / SR
        timeline.append(dict(id=lid, speaker=spk, emotion=emo, text=cap, start=round(t, 3), end=round(t + dur, 3)))
        chunks += [a, np.zeros(int(pause * PF * SR), np.float32)]
        t += dur + pause * PF
        print(f"{lid:8s} {spk} {emo:12s} {dur:5.2f}s  start {timeline[-1]['start']:6.2f}")
    chunks.append(np.zeros(int(TAIL * SR), np.float32))
    vo = np.concatenate(chunks)
    sf.write(os.path.join(OUT, "voiceover_raw.wav"), vo, SR)
    total = len(vo) / SR
    json.dump(dict(total=round(total, 3), lines=timeline), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    print("TOTAL", round(total, 2))


if __name__ == "__main__":
    main()
