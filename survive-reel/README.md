# సర్వైవల్ ఫస్ట్ — Telugu short (9:16)

Output: `out/survive-reel.mp4` (1080×1920, about 30 s) and `out/survive-reel.te.srt`.
Same scenes and look as the long video (`../survive-telugu/`), laid out for vertical, with a condensed narration (`vo/reel.mp3`, 1.1×).

Build: `python3 tools/build_vo.py tools/lines_reel.py && node song.js && node engine/render.js video && node engine/render.js mux`.
