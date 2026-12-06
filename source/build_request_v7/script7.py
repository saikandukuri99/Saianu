# v3 timeline: ElevenLabs VO (take A) + word-level timings from Scribe.
# Captions follow the xlsx caption list exactly; words light up as they are spoken.
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
TAKE = os.environ.get("TAKE", "a")
VO_DIR = os.path.join(HERE, "..", "vo7")

# (id, speaker, gap_after, [(caption text, number of transcript words it covers)])
LINES = [
    ("01_F", "F", 0.55, [("It's Monday morning", 3),
                         ("and the auditors want every invoice from five years ago", 10),
                         ("that was paid without a goods receipt.", 7),
                         ("By Friday,", 2)]),
    ("02_F", "F", 1.00, [("Records are stuck in two old systems,", 7),
                         ("Oracle E-Business Suite and SAP ECC.", 6),
                         ("Read-only since 2023.", 3),
                         ("We keep paying to run them,", 6),
                         ("and almost nobody left can still report on them.", 9)]),
    ("03_M", "M", 0.45, [("Hey, take a breath.", 4),
                         ("This is exactly what Solix CDP was built for.", 9),
                         ("More than 20 years of Enterprise Application Archiving.", 8)]),
    ("04_M", "M", 0.45, [("For Oracle and SAP,", 4),
                         ("Solix archives inactive data from live systems,", 7),
                         ("and retires legacy applications for good.", 6)]),
    ("05_M", "M", 0.45, [("Data moves out on policy", 5),
                         ("and stays searchable for as long as the law requires.", 10),
                         ("Your databases get 30–60% smaller,", 7)]),
    ("06_M", "M", 0.55, [("and Data Sense maps those cryptic tables", 7),
                         ("to plain business terms.", 4),
                         ("Invoice, Goods Receipt, Payment.", 4),
                         ("Dark data → readable!", 3)]),
    ("07_F", "F", 3.30, [("Wait... so I can just ask it?", 7)]),
    ("08_M", "M", 1.10, [("Just ask.", 2),
                         ("Every answer cites its source,", 5),
                         ("and every question is permission-checked and audit-logged.", 7)]),
    ("09_F", "F", 0.0, [("That's it?", 2),
                        ("Our application history isn't locked away anymore.", 7),
                        ("It's AI-activated data!", 3)]),
]
import subprocess
def _dur(lid):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 os.path.join(VO_DIR, f"{lid}_{TAKE}.mp3")], capture_output=True, text=True).stdout)
DUR = {L[0]: _dur(L[0]) for L in LINES}

LEAD = 1.4          # "MONDAY · 09:00" title before the first word
END_GAP = 0.7       # after the last line, before the end card
END_CARD = 5.5
FPS = 30
W, H = 1920, 1080   # design units (rendered at 2x = 3840x2160)


def _words(lid):
    d = json.load(open(os.path.join(VO_DIR, "words_" + TAKE, lid + ".json")))
    out, inside = [], False
    for w in d["words"]:
        if w["type"] != "word": continue
        tx = w["text"]
        if tx.startswith("["): inside = True
        if not inside: out.append(w)
        if tx.endswith("]"): inside = False
    return out


def build():
    t = LEAD
    out = []
    for lid, spk, gap, caps in LINES:
        ws = _words(lid)
        assert sum(n for _, n in caps) == len(ws), (lid, len(ws), [w["text"] for w in ws])
        words = [dict(text=w["text"], start=t + w["start"], end=t + w["end"]) for w in ws]
        chunks, k = [], 0
        for text, n in caps:
            seg = words[k:k + n]; k += n
            disp = text.split(" ")
            t0, t1 = seg[0]["start"], seg[-1]["end"]
            if len(disp) == n:
                dw = [(d, s["start"], s["end"]) for d, s in zip(disp, seg)]
            else:   # spread display words over the spoken span of the chunk
                dw = []
                for i, d in enumerate(disp):
                    j = min(n - 1, int(i * n / len(disp)))
                    dw.append((d, seg[j]["start"] if i else t0, seg[j]["end"]))
            chunks.append(dict(text=text, start=t0, end=t1, words=dw))
        for i, c in enumerate(chunks):
            c["show0"] = c["start"] - 0.12
            c["show1"] = chunks[i + 1]["start"] - 0.12 if i + 1 < len(chunks) else t + DUR[lid] + 0.35
        out.append(dict(id=lid, spk=spk, start=t, dur=DUR[lid], end=t + DUR[lid], words=words, chunks=chunks))
        t += DUR[lid] + gap
    end_card = out[-1]["end"] + END_GAP
    total = end_card + END_CARD
    return out, end_card, total


TL, ENDCARD, TOTAL = build()


def wt(li, wi):
    """absolute start time of spoken word wi (0-based, tags excluded) in line li"""
    return TL[li]["words"][wi]["start"]


def wte(li, wi):
    return TL[li]["words"][wi]["end"]


if __name__ == "__main__":
    for L in TL:
        print(L["id"], round(L["start"], 2), round(L["end"], 2))
        for c in L["chunks"]:
            print("   ", round(c["start"], 2), c["text"])
    print("ENDCARD", round(ENDCARD, 2), "TOTAL", round(TOTAL, 2), "frames", int(TOTAL * FPS))
