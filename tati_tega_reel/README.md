# తాటి తేగ (Tati Tega) – 9:16 reel

Simple, realistic-looking 3D cartoon made in Blender (Cycles), composited in Python, with a Telugu VO from ElevenLabs.

* `build/lib3d.py` – Blender helpers: materials, props (tega, palm seed, embers, soil cutaway), metaball characters
* `build/shots.py` – one function per shot: `python shots.py <shot> [preview|mid|final] [frame] [--blink]`
* `build/render_all.sh` – renders every still (final) and the growth/dig sequences (mid)
* `build/comp.py` – timeline: camera moves, sparks/smoke/steam, labels, subtitles → `build/video_noaudio.mp4` + SRT
* `build/audio.py` – music + SFX (fire crackle, digging, water, peel); `build/mix.py` – mix at −14 LUFS and mux

Output: `Tati_Tega_9x16.mp4`, `Tati_Tega_Telugu.srt`
