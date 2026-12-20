# సర్వైవల్ ఫస్ట్ (Survival first) — Telugu explainer (16:9)

Output: `out/survive-telugu.mp4` (1920×1080, 30 fps, about 2:58), `out/survive-telugu.te.srt` (Telugu captions, also burned in)
and `thumbnail/thumbnail.png` (1280×720 YouTube thumbnail "కాపాడుకోవడమే కష్టం!"; `thumb.html` + `thumbnail/thumb.js` draw it).
The vertical short lives in `../survive-reel/`.

Title options from the script:
1. డబ్బు సంపాదించడం కంటే దాన్ని కాపాడుకోవడమే కష్టం! | అసలు నిజం
2. ఒక్క తప్పుతో అన్నీ కోల్పోతున్నారా? | Money Psychology
3. ఆటలో గెలవడం కాదు.. నిలబడటం ముఖ్యం | Survival First

## How it is built
- Narration: ElevenLabs `eleven_v4`, voice "Harish – Warm Telugu Narrator", one take per script section (`vo/s1–s5.mp3`), script read verbatim.
- `python3 tools/build_vo.py tools/lines_long.py`: cuts each sentence, places it with pauses,
  and writes `out/voice.wav` and `timeline.js` (subtitle times, keyword hit times).
- `score.js` derives scenes and chapter cards from the timeline; `film.js` + `lib.js` + `scenes.js` draw every frame
  (the script's 3D/B&W notes are realised in the channel's flat 2D style: glass pillar and balanced rock, runner vs wall inspector,
  storm with a building on a foundation vs a shack, a blueprint bridge with 10 t load / 30 t capacity, a raft in a flood).
- `song.js` synthesizes the original music bed and sound effects, ducked under the voice. From "సర్వైవల్ ఫస్ట్" through
  "సేఫ్టీ మార్జిన్" (and the closing) the bed is low-passed: darker pads, music box only, no drums, as the script's audio note asks.
- Render: `node song.js && node engine/render.js video && node engine/render.js mux`.
