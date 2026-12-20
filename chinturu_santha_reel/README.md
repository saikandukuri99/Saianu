# చింతూరు సంత — శబరి నది ఒడ్డున (9:16 reel)

- `Chinturu_Santha_9x16.mp4`: final reel, 1080x1920, 30 fps, 1:23, Telugu VO (Ramesh), ambience, music and subtitles burned in.
- `Chinturu_Santha_Telugu.srt`: subtitles as a separate file.

## Shots (wide, then mid, then close-up)
1. Wide view of the grounds: Sabari river, green grounds, rows of tarpaulin stalls, shade trees, Eastern Ghats in the distance. VO: one of the big weekly markets of the area.
1b. Terrain map: roads from the villages of Chinturu mandal, Kunavaram, V.R. Puram and Yetapaka lead to Chinturu, with autos, buses and bikes heading to the santha.
2. People from nearby villages walking down the earthen path on the riverbank into the market.
3. Eye-level walk through an aisle: produce heaps on both sides, vendors, people walking and bargaining.
4. Medium close-up: a woman vendor with bamboo baskets, greens, chilli seedlings, honey and dried fish.
5. Riverbank: someone rinsing their hands, a man re-tying his basket, people resting in the tree shade.
6. Golden hour: stalls packing up and people heading home, with the closing title in the clear sky.

## Build
```
cd build
python3 santha.py still 8 20 33 45 55 66 78   # preview frames
python3 santha.py 8                        # render video chunks
python3 music.py && python3 mix.py         # score + final audio mix
```
Visuals are drawn in code (pycairo), using the same editorial painting style as the Godavari reel.
VO and sound effects were made with ElevenLabs. The river and whoosh sounds are reused from `godavari_reel/audio`.
