"""Write the Telugu subtitle file from the VO word timings."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import timeline as TL  # noqa: E402


def ts(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


with open(f"{TL.ROOT}/Gaade_Ramalingeshwara_Swamy_Telugu.srt", "w") as f:
    for i, (a, b, text) in enumerate(TL.subtitle_lines(), 1):
        f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{text}\n\n")
print("srt ok")
