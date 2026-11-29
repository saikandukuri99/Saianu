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

# emotion presets: speed, pitch (semitones), gain dB, eq
EMO = {
    "confident":   dict(speed=0.92, pitch=-0.6, gain=1.0, eq="warm"),
    "warm":        dict(speed=0.95, pitch=0.0,  gain=0.0, eq="warm"),
    "intrigued":   dict(speed=0.93, pitch=0.4,  gain=0.0, eq="bright"),
    "serious":     dict(speed=0.94, pitch=-0.8, gain=0.5, eq="warm"),
    "emphatic":    dict(speed=0.97, pitch=-0.4, gain=1.5, eq="bright"),
    "questioning": dict(speed=0.90, pitch=0.6,  gain=0.5, eq="bright"),
    "urgent":      dict(speed=1.04, pitch=0.3,  gain=1.5, eq="bright"),
    "tense":       dict(speed=0.98, pitch=-0.5, gain=0.5, eq="dark"),
    "reassuring":  dict(speed=0.98, pitch=0.5,  gain=1.0, eq="warm"),
    "triumphant":  dict(speed=0.92, pitch=0.8,  gain=2.0, eq="bright"),
    "grave":       dict(speed=0.94, pitch=-1.0, gain=0.5, eq="dark"),
    "concerned":   dict(speed=0.96, pitch=-0.6, gain=0.0, eq="dark"),
    "assured":     dict(speed=1.00, pitch=0.3,  gain=1.0, eq="warm"),
    "proud":       dict(speed=0.90, pitch=-0.3, gain=1.0, eq="warm"),
    "inspired":    dict(speed=0.90, pitch=0.7,  gain=1.5, eq="bright"),
}
EQ = {
    "warm":   "equalizer=f=180:t=q:w=1:g=2,equalizer=f=6000:t=q:w=1:g=-1",
    "bright": "equalizer=f=3500:t=q:w=1:g=2.5,equalizer=f=150:t=q:w=1:g=-1",
    "dark":   "equalizer=f=4500:t=q:w=1:g=-3,equalizer=f=220:t=q:w=1:g=1.5",
}

# id, speaker, emotion, spoken text (phonetic), caption text, pause after (s)
LINES = [
    ("title",   "M", "confident",   "Solix Enterprise Data Governance.",
     "Solix Enterprise Data Governance.", 0.6),
    ("records", "F", "warm",        "In hospitals and pharma, every record answers to someone: patients, regulators, auditors.",
     "In hospitals and pharma, every record answers to someone: patients, regulators, auditors.", 0.35),
    ("ai",      "M", "intrigued",   "Now, A I answers questions from those records.",
     "Now AI answers questions from those records.", 0.35),
    ("asks",    "F", "serious",     "When a regulator, or your board asks... a good answer isn't enough.",
     "When a regulator or your board asks, a good answer isn't enough.", 0.3),
    ("stamps",  "M", "emphatic",    "You have to show where it came from, who could see it, and which rules applied.",
     "You have to show where it came from, who could see it, and which rules applied.", 0.9),
    ("dpdp",    "F", "questioning", "Are you ready for the D P D P Act, in full force from twenty twenty-seven... and the N D C T Rules?",
     "Are you ready for the DPDP Act, in full force from 2027, and the NDCT Rules?", 1.0),
    ("hc1",     "M", "urgent",      "Healthcare. When a breach is suspected, a hospital must show who accessed a patient's record.",
     "Healthcare. When a breach is suspected, a hospital must show who accessed a patient's record.", 0.3),
    ("hc2",     "M", "tense",       "But the record is spread across four systems... and the answer can take weeks.",
     "But the record is spread across four systems, and the answer can take weeks.", 0.6),
    ("hc3",     "F", "reassuring",  "With Solix E D G, patient records are tagged as personal data in place, access is applied by role, and every view is recorded.",
     "With Solix EDG, patient records are tagged as personal data in place, access is applied by role, and every view is recorded.", 0.3),
    ("hc4",     "F", "triumphant",  "The answer is already on file.",
     "The answer is already on file.", 1.0),
    ("ph1",     "M", "grave",       "Pharma. Trial records must be kept for years, frozen during an investigation, and disposed of when no longer required.",
     "Pharma. Trial records must be kept for years, frozen during an investigation, and disposed of when no longer required.", 0.3),
    ("ph2",     "M", "concerned",   "Managed system by system... each becomes a risk at inspection.",
     "Managed system by system, each becomes a risk at inspection.", 0.6),
    ("ph3",     "F", "assured",     "Solix E D G enforces retention and legal hold in place, disposes on schedule, and records every action, so inspection evidence is ready before anyone asks.",
     "Solix EDG enforces retention and legal hold in place, disposes on schedule, and records every action, so inspection evidence is ready before anyone asks.", 0.8),
    ("checks",  "M", "proud",       "Every answer passes five checks: consistent. Traceable. Reliable. Governed. And accountable.",
     "Every answer passes five checks: consistent, traceable, reliable, governed and accountable.", 0.35),
    ("arch",    "F", "confident",   "Solix E D G works across the systems you run, Solix or not.",
     "Solix EDG works across the systems you run, Solix or not.", 0.35),
    ("decades", "M", "proud",       "For two decades, Solix has governed the records of Fortune two thousand companies.",
     "For two decades, Solix has governed the records of Fortune 2000 companies.", 0.35),
    ("context", "F", "inspired",    "Now, we govern the context behind your A I.",
     "Now we govern the context behind your AI.", 0.45),
    ("tag1",    "M", "confident",   "Solix E D G.",
     "Solix EDG.", 0.15),
    ("tag2",    "F", "warm",        "Governed context, for every answer.",
     "Governed context for every answer.", 0.0),
]

LEAD_IN = 0.5   # silence before the first line
TAIL = 1.4      # end-card hold, music only


def main():
    k = Kokoro(os.path.join(KOK, "kokoro-v1.0.onnx"), os.path.join(KOK, "voices-v1.0.bin"))
    timeline, chunks, t = [], [np.zeros(int(LEAD_IN * SR), np.float32)], LEAD_IN
    for i, (lid, spk, emo, say, cap, pause) in enumerate(LINES):
        e = EMO[emo]
        voice = MALE if spk == "M" else FEMALE
        audio, sr = k.create(say, voice=voice, speed=min(1.3, e["speed"] * 1.15), lang="en-us")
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
        chunks += [a, np.zeros(int(pause * 0.75 * SR), np.float32)]
        t += dur + pause * 0.75
        print(f"{lid:8s} {spk} {emo:12s} {dur:5.2f}s  start {timeline[-1]['start']:6.2f}")
    chunks.append(np.zeros(int(TAIL * SR), np.float32))
    vo = np.concatenate(chunks)
    sf.write(os.path.join(OUT, "voiceover_raw.wav"), vo, SR)
    total = len(vo) / SR
    json.dump(dict(total=round(total, 3), lines=timeline), open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    print("TOTAL", round(total, 2))


if __name__ == "__main__":
    main()
