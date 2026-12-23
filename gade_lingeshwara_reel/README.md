# శ్రీ గాదె రామలింగేశ్వర స్వామి – ఛట్టి (9:16 Telugu reel)

**Final video:** `Gaade_Ramalingeshwara_Swamy_9x16.mp4` (1080×1920, 30 fps, about 1:53)
**Subtitles:** `Gaade_Ramalingeshwara_Swamy_Telugu.srt`

## Story flow
1. Hook: a 100-day work job (digging the village pond) changed the village's history
2. Discovery (~2011): Sivalingam + muvva + ammavari gajjelu found → placed under the big tree by the pond
3. Hill: a villager, possessed by the deity, said a 16-foot Sivalingam is on the hill → villagers climb and find it
4. Named "Sri Gaade Rama Lingeshwara Swamy" → good days, abundant crops (the villagers' belief)
5. Maha Shivaratri jathara: devotees from AP, Telangana, Chhattisgarh, Odisha, annadanam, lights
6. CTA: have you had darshan? Visit this Shivaratri / on your next agency trip, share

## How it's made
| Part | Tool |
|---|---|
| 3D scenes (11 scenes, 20 camera shots) | **Blender 5.3** (`bpy`, Cycles CPU, procedural models, geometry-nodes scatter for paddy/grass/leaves) – `build/scenes.py` |
| Motion graphics / compositing | Python (OpenCV + NumPy + PIL) – `build/comp.py`: 2.5D depth-parallax camera moves, filmic grade, bloom, flickering diya glows, god rays, dust/embers, incense smoke, light-leak transitions, animated Telugu titles, 16-ft gauge, 4-state chips, subtitles, grain |
| Voice-over | ElevenLabs (Telugu documentary narrator) |
| SFX | ElevenLabs text-to-sound (digging, temple bells, hill reveal, jathara crowd) |
| Music | Procedural (tanpura drone, bansuri phrases, dhol in the jathara) – `build/music.py` |
| Mix | ffmpeg (ducking, beds, loudnorm −14 LUFS) – `build/mix.py` |

After Effects does not run in this Linux environment, so the AE-style motion graphics are written in code (`comp.py`).

## Rebuild
```bash
pip install bpy==5.3.1   # in a venv; set BPY to that python
build/render_all.sh      # Blender renders -> renders/*.exr
python3 build/music.py && python3 build/mix.py && python3 build/srt.py
python3 build/comp.py 4  # frames -> build/video_noaudio.mp4
```
