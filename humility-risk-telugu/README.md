# అదృష్టాన్ని గుర్తించడం, రిస్క్‌ను గౌరవించడం (Recognise luck, respect risk) — Telugu explainer (16:9)

Output: `out/humility-risk-telugu.mp4` (1920×1080, 30 fps, about 1:50), `out/humility-risk-telugu.te.srt` (Telugu captions, also burned in)
and `thumbnail/thumbnail.png` (1280×720 YouTube thumbnail; `thumb.html` + `thumbnail/thumb.js` draw it).
The vertical short lives in `../humility-risk-reel/`.

## How it is built
- Narration: ElevenLabs `eleven_v4`, voice "Harish – Warm Telugu Narrator", one take per script section (`vo/s1–s4.mp3`), script read verbatim.
- `python3 tools/build_vo.py tools/lines_long.py`: cuts each sentence, speeds it up 1.2× (same pitch), places it with short pauses,
  and writes `out/voice.wav` and `timeline.js` (subtitle times, keyword hit times, the presenter's mouth track).
- `score.js` derives scenes and chapter cards from the timeline; `film.js` + `lib.js` + `scenes.js` draw every frame;
  `song.js` synthesizes the original music bed and sound effects, ducked under the voice.
- Render: `node song.js && node engine/render.js video && node engine/render.js mux`.
