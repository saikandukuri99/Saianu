# నిశ్శబ్దంగా పెరిగే చక్రవడ్డీ (Quiet compounding) — Telugu explainer (16:9)

Output: `out/compound-telugu.mp4` (1920×1080, 30 fps, about 3:00), `out/compound-telugu.te.srt` (Telugu captions, also burned in)
and `thumbnail/thumbnail.png` (1280×720 YouTube thumbnail "ఓపికే సంపద!"; `thumb.html` + `thumbnail/thumb.js` draw it).
The vertical short lives in `../compound-reel/`.

Title options from the script:
1. చక్రవడ్డీ గ్రాఫ్ పైకి ఎందుకు లేవదు? | నిశ్శబ్దంగా జరిగే అసలు ఆట
2. వేగంగా వచ్చే లాభం కంటే నిలకడ ఎందుకు గెలుస్తుంది?
3. మార్కెట్‌లో నిలబడాలంటే ఫస్ట్ కావాల్సింది ఇదే | Money Psychology

## How it is built
- Narration: ElevenLabs `eleven_v4`, voice "Harish – Warm Telugu Narrator", one take per script section (`vo/s1–s5.mp3`), script read verbatim
  ("30% / 40%" spoken as words, shown as numbers in the captions).
- `python3 tools/build_vo.py tools/lines_long.py`: cuts each sentence, plays it at 0.95× speed, places it with pauses,
  and writes `out/voice.wav` and `timeline.js` (subtitle times, keyword hit times, the presenter's mouth track).
- `score.js` derives scenes and chapter cards from the timeline; `film.js` + `lib.js` + `scenes.js` draw every frame;
  `song.js` synthesizes the original music bed and sound effects, ducked under the voice (quieter, music-box only, in the "silent years" scenes).
- Render: `node song.js && node engine/render.js video && node engine/render.js mux`.
