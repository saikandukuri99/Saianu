# మారేడుమిల్లి ఘాట్ రోడ్డు: Instagram Reel (9:16, 72 s)

**Final video:** `Maredumilli_Ghat_Road_Reel_9x16.mp4` (1080×1920, 30 fps, H.264 + AAC, −14 LUFS, Telugu subtitles burned in)

| Time | Scene | Look |
|---|---|---|
| 0:00–0:10.6 | Hook: aerial shot of the winding ghat road in morning mist, slow zoom-in | Lush green, sun rays |
| 0:10.6–0:24.6 | The forest before the road: teak forest and a muddy trail | Sepia, 1920s film grain |
| 0:24.6–0:40.4 | British era, 1922 Rampa Rebellion: track cut into the hillside, bullock cart with teak, workers, surveyors | Sepia, vintage |
| 0:40.4–0:55.6 | Match cut: the dirt track becomes today's asphalt road (year counter 1922 → 2026) | Sepia → lush green |
| 0:55.6–1:12 | POV drive through the golden-hour canopy + end card "Maredumilli Ghat Road — 100 Years of History" | Warm golden |

On-screen highlights: "100 ఏళ్ల క్రితం...", "టేకు కలప & రంప పితూరీ", "నేటి ఘాట్ రోడ్డు".

## Files
- `Maredumilli_Ghat_Road_Reel_Telugu.srt`: subtitles as a separate file
- `audio/vo1–vo5.mp3`: Telugu voiceover (ElevenLabs, "Ramesh – Telugu Documentary Narrator"), one per scene
- `audio/mix.wav`: final audio mix (VO + score + forest ambience + whooshes)
- `audio/music.wav`: background score (synthesised, no copyright issues)
- `audio/forest.mp3`, `audio/whoosh.mp3`: sound effects
- `build/`: renderer code (`render.py` timeline/subtitles, `scenes.py` visuals, `music.py` score)

## Re-render
```
cd build && python3 music.py && python3 render.py 4
```
