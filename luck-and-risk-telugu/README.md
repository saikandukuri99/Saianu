# అదృష్టం & రిస్క్ (Luck & Risk), Telugu explainer (3:00, 16:9)

Output: `out/luck-and-risk-telugu.mp4` (1920×1080, 30 fps), plus `out/luck-and-risk-telugu.te.srt` (Telugu captions, also burned in).
The 55-second vertical reel lives in `../luck-and-risk-reel/`.

## How it is built
- Narration: ElevenLabs `eleven_v4`, voice "Harish – Warm Telugu Narrator", one take per script section (`vo/s1–s4.mp3`).
- `tools/build_vo.py tools/lines_long.py`: cuts each sentence at the quietest point and places it with pauses, writing `out/voice.wav` and `timeline.js` (subtitle times, keyword hit times and the presenter's mouth track).
- `score.js`: derives the scenes and chapter cards from the timeline. `film.js` with `lib.js` and `scenes.js` draws every frame; `song.js` synthesizes an original music bed and SFX, ducked under the voice.

## Rebuild
```
python3 tools/build_vo.py tools/lines_long.py
node song.js
node engine/render.js video && node engine/render.js mux
```
