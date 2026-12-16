# విజయాన్ని కాపీ కొట్టడం సురక్షితమేనా? (Is copying success safe?) — Telugu explainer (16:9)

Output: `out/copy-success-telugu.mp4` (1920×1080, 30 fps, about 2:00), `out/copy-success-telugu.te.srt` (Telugu captions, also burned in)
and `thumbnail/thumbnail.png` (1280×720 YouTube thumbnail; `thumb.html` + `thumbnail/thumb.js` draw it).
The vertical short lives in `../copy-success-reel/`.

## How it is built
- Narration: ElevenLabs `eleven_v4`, voice "Harish – Warm Telugu Narrator", one take per script section (`vo/s1–s4.mp3`).
- `python3 tools/build_vo.py tools/lines_long.py`: cuts each sentence, speeds it up 1.2× (same pitch), places it with short pauses,
  and writes `out/voice.wav` and `timeline.js` (subtitle times, keyword hit times, the presenter's mouth track).
- `score.js` derives scenes and chapter cards from the timeline; `film.js` + `lib.js` + `scenes.js` draw every frame;
  `song.js` synthesizes the original music bed and sound effects, ducked under the voice.
- Render: `node song.js && node engine/render.js video && node engine/render.js mux`.
