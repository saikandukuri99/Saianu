# సరిహద్దుల సంగమం: Godavari, Sabari, Sileru river belt (9:16 documentary reel, 1:29)

**Video:** `Godavari_River_Belt_9x16.mp4` (1080×1920, 30 fps, H.264 + AAC, −14 LUFS, Telugu subtitles burned in)
**Subtitles:** `Godavari_River_Belt_Telugu.srt`

**Style ("master style rule").** Semi-realistic editorial painting with no cartoon outlines:
- Hazy layered agency hills and forest-canopy texture.
- Crystal and emerald river water.
- Clean concrete bridges, wooden country boats, a tourist launch, and riverside people.
- Soft grade with vignette and fine grain.

**Pacing and labels.**
- One visual cut per scene, every 11–14 s, each with a slow camera push or pan.
- 0.2 s cut between scenes; the next voiceover starts 0.25 s into its scene, so there is no dead air.
- Place names appear only as small editor labels.

| Scene | Visual | Labels |
|---|---|---|
| 1. Hook | Aerial sunrise valley; a glowing cyan ribbon runs along the river and links four regional markers | ఆంధ్రప్రదేశ్, ఛత్తీస్‌గఢ్, ఒడిశా, తెలంగాణ |
| 2. New bridges | Aerial forest river with two concrete bridges, cars, trucks, buses and autos crossing, and a santa (market) by the road | చింతూరు, ఛట్టి, ఛత్తీస్‌గఢ్ వైపు, ఒడిశా వైపు, సంత |
| 3. Bhadrachalam | Long bridge receding across the broad Godavari, a town and temple tower on the far bank, a country boat | భద్రాచలం, గోదావరి |
| 4. Confluence | Top-down view: the blue Sileru and the earthy-green Sabari meet at a sandbar and flow on side by side, slowly mixing | సీలేరు, శబరి, సంగమం |
| 5. River life | Stone ghat steps: a woman filling a brass pot, a woman washing clothes on a stone, a woman carrying a pot on her head, a paddy field with a farmer | none |
| 6. Boats | Wooden boats ferrying people and sacks across a wide green river | కూనవరం, శబరి + గోదావరి, పోచవరం వైపు |
| 7. Papikondalu → sea | Tourist launch cruising between steep green gorge walls, then a dissolve to a golden-hour delta opening into the sea | పాపికొండలు, రాజమండ్రి, బంగాళాఖాతం |

**Audio.**
- Telugu voiceover by ElevenLabs ("Ramesh – Telugu Documentary Narrator").
- ElevenLabs sound effects: river ambience, bridge traffic, a country-boat engine, sea waves.
- A synthesised calm documentary score (pads and soft piano).

**Geography notes.**
- The Sileru meets the Sabari near Motu (Malkangiri, Odisha), at the Andhra–Odisha–Chhattisgarh tri-junction opposite the Chintur area.
- The Sabari joins the Godavari at Kunavaram.
- Papikondalu boat trips run from the Pochavaram side.
- Downstream come the Polavaram project and Rajahmundry, then the delta and the Bay of Bengal.

## Re-render
```
cd build && python3 music.py && python3 mix.py && python3 doc.py 4
```
Then mux `build/video_noaudio.mp4` with `audio/mix.wav`. `python3 doc.py still <t>…` saves preview frames.
