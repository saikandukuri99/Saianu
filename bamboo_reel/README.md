# వెదురు – అడవి నుండి అల్లిక దాకా (Bamboo Crafts Reel)

- **Video:** `Bamboo_Crafts_Agency_9x16.mp4` — 1080×1920, 30 fps, 81.5 s, Telugu VO + music + ambience
- **Subtitles:** `Bamboo_Crafts_Telugu.srt` (burned in too)
- **Style:** colorful 2D storybook cartoon (clean ink outlines, Emerald / Bamboo Gold / Terracotta / Magenta-Green palette)

## Scenes
1. Hook – the narrator waves in front of bamboo hills; title "వెదురు"
2. Cutting – a culm is chopped and falls; two people carry a bundle down the hill trail
3. Splitting – an artisan splits strips on a mat; the pile grows
4. Weaving thadikalu → fence around the yard (lattice builds up live)
5. Handcrafts stall – baskets, chatas, ladder, elephant/peacock figurines pop in on cue with the VO
6. Sunset village – place-name chips మారేడుమిల్లి / చింతూరు / కూనవరం (editor overlays), outro "కామెంట్‌లో చెప్పండి!"

## Rebuild
```
cd build
python3 bamboo.py 4      # frames -> video_noaudio.mp4 + SRT
python3 music.py         # music.wav + sfx_chop.wav
python3 mix.py           # audio/mix.wav
ffmpeg -i build/video_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest Bamboo_Crafts_Agency_9x16.mp4
```
`python3 bamboo.py still 12.5` saves a preview frame. Drawing kit: `build/toon.py`.
