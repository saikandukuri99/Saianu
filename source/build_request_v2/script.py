# Script + timing model for "The Request" (my version).
# Each line: speaker, emotion, clip duration (from ElevenLabs), subtitle chunks.
# Chunk weights approximate where each phrase falls inside the clip; they can be
# overridden by measured times in timing_override.json (from silence detection).
import json, os

LINES = [
    dict(id="01_F", spk="F", dur=9.76, chunks=[
        ("It's Monday morning...", 1.4),
        ("and the auditors want every invoice from five years ago", 1.0),
        ("that was paid without a goods receipt.", 1.0),
        ("By Friday.", 2.2)]),
    dict(id="02_F", spk="F", dur=14.64, chunks=[
        ("Those records are stuck in two old systems,", 1.0),
        ("Oracle E-Business Suite and SAP ECC.", 1.0),
        ("Read-only since 2023.", 1.1),
        ("We keep paying to run them...", 1.9),
        ("and almost nobody left can still report on them.", 1.0)]),
    dict(id="03_M", spk="M", dur=8.72, chunks=[
        ("Hey, take a breath.", 1.3),
        ("This is exactly what Solix CDP was built for.", 1.0),
        ("More than twenty years of enterprise application archiving.", 1.0)]),
    dict(id="04_M", spk="M", dur=9.60, chunks=[
        ("For Oracle E-Business Suite and SAP,", 1.0),
        ("Solix archives the inactive data...", 1.3),
        ("then retires the old system.", 1.0),
        ("For good.", 1.4)]),
    dict(id="05_M", spk="M", dur=9.28, chunks=[
        ("Data moves out on policy,", 1.0),
        ("and stays searchable for as long as the law requires.", 1.0),
        ("Your databases get 30–60% smaller.", 1.0)]),
    dict(id="06_M", spk="M", dur=9.76, chunks=[
        ("And Data Sense maps those cryptic tables to plain business terms.", 1.0),
        ("Invoice. Goods receipt. Payment.", 1.5),
        ("Dark data becomes readable.", 1.0)]),
    dict(id="07_F", spk="F", dur=9.44, chunks=[
        ("Wait... so I can just ask it?", 1.6),
        ("Which FY 2021-22 invoices were paid without a goods receipt?", 1.0)]),
    dict(id="08_M", spk="M", dur=7.04, chunks=[
        ("Just ask.", 1.6),
        ("Every answer cites its source,", 1.0),
        ("and every question is permission-checked and audit-logged.", 1.0)]),
    dict(id="09_F", spk="F", dur=6.88, chunks=[
        ("That's it?", 2.6),
        ("Our application history isn't dead weight anymore.", 1.0),
        ("It's AI-activated data!", 1.0)]),
    dict(id="10_M", spk="M", dur=8.48, chunks=[
        ("Solix CDP. Built for enterprise applications.", 1.0),
        ("Oracle, SAP, and many more.", 1.0),
        ("Come talk to us at the booth!", 1.0)]),
]

LEAD = 0.8      # silence before first line
GAP = 0.55      # gap between lines
TAIL = 2.8      # after last line
FPS = 30
W, H = 1920, 1080

_here = os.path.dirname(os.path.abspath(__file__))
_ovr_path = os.path.join(_here, "timing_override.json")
OVR = json.load(open(_ovr_path)) if os.path.exists(_ovr_path) else {}

def build():
    t = LEAD
    out = []
    for L in LINES:
        dur = OVR.get(L["id"], {}).get("dur", L["dur"])
        # chunk starts: proportional to weighted length, inside the voiced span
        lead_in, lead_out = 0.15, 0.35
        span = dur - lead_in - lead_out
        weights = [len(c[0]) * c[1] for c in L["chunks"]]
        tot = sum(weights)
        starts = []
        acc = 0.0
        for w in weights:
            starts.append(t + lead_in + span * acc / tot)
            acc += w
        if L["id"] in OVR and "starts" in OVR[L["id"]]:
            starts = [t + s for s in OVR[L["id"]]["starts"]]
        chunks = []
        for i, (txt, _) in enumerate(L["chunks"]):
            end = starts[i + 1] if i + 1 < len(starts) else t + dur
            chunks.append(dict(text=txt, start=starts[i], end=end))
        out.append(dict(id=L["id"], spk=L["spk"], start=t, dur=dur, end=t + dur, chunks=chunks))
        t += dur + GAP
    total = out[-1]["end"] + TAIL
    # scene boundaries: each scene starts at its line start (first at 0)
    for i, o in enumerate(out):
        o["s0"] = 0.0 if i == 0 else o["start"] - 0.25
        o["s1"] = out[i + 1]["start"] - 0.25 if i + 1 < len(out) else total
    return out, total

TL, TOTAL = build()

def cue(line_idx, chunk_idx=0):
    """absolute time when a chunk of a line starts"""
    return TL[line_idx]["chunks"][chunk_idx]["start"]

if __name__ == "__main__":
    for o in TL:
        print(o["id"], round(o["start"], 2), round(o["end"], 2), [round(c["start"], 2) for c in o["chunks"]])
    print("TOTAL", round(TOTAL, 2))
