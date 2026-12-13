# అదృష్టం & రిస్క్ (Luck & Risk), Telugu explainer — Reel (0:55, 9:16)

Output: `out/luck-and-risk-reel.mp4` (1080×1920, 30 fps), plus `out/luck-and-risk-reel.te.srt` (Telugu captions, also burned in).
The full 3-minute film lives in `../luck-and-risk-telugu/`.

## How it is built
- Narration: ElevenLabs `eleven_v4`, voice "Harish – Warm Telugu Narrator", a condensed reel script (`vo/reel.mp3`).
- `tools/build_vo.py tools/lines_reel.py`: cuts each sentence at the quietest point and places it with pauses, writing `out/voice.wav` and `timeline.js` (subtitle times, keyword hit times and the presenter's mouth track).
- `score.js`: derives the scenes and chapter cards from the timeline. `film.js` with `lib.js` and `scenes.js` draws every frame; `song.js` synthesizes an original music bed and SFX, ducked under the voice.

## Rebuild
```
python3 tools/build_vo.py tools/lines_reel.py
node song.js
node engine/render.js video && node engine/render.js mux
```
