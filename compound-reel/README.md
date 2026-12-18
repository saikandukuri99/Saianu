# ఓపికే సంపద — Telugu short (9:16)

Output: `out/compound-reel.mp4` (1080×1920, about 34 s) and `out/compound-reel.te.srt`.
Same scenes and look as the long video (`../compound-telugu/`), laid out for vertical, with a condensed narration (`vo/reel.mp3`, 1.1×).

Build: `python3 tools/build_vo.py tools/lines_reel.py && node song.js && node engine/render.js video && node engine/render.js mux`.
