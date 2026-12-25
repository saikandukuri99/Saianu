# లారీ డీజిల్ ఇంజిన్ – కట్‌అవే (Lorry Diesel Engine Explainer)

- **Video:** `Lorry_Diesel_Engine_Cutaway_9x16.mp4` — 1080×1920, 30 fps, 105 s, Telugu VO + music + engine SFX
- **Subtitles:** `Lorry_Engine_Telugu.srt` (also burned in)
- **Style:** dark-slate technical cutaway infographic: cyan airflow, amber fuel, orange combustion, green coolant, gold oil, white callouts

## What moves (it's all kinematics, not looping clips)
- Crank angle drives piston/rod position (slider-crank); cams turn at **half** crank speed and lift the valves on real timing
- The 4-stroke phase drives the gas: intake air → compression heating (pressure/temperature gauges) → 6-hole injector spray → self-ignition flame → exhaust smoke
- The **1/4–4/4 stroke counter** follows the actual crank phase
- Inline-4 overview with firing order 1-3-4-2, turbo (turbine + compressor on one shaft) → intercooler → intake, oil pump → galleries → bearings/cam, coolant jacket → thermostat → radiator + fan, flywheel → clutch → gearbox → propeller shaft, timing chain 2:1

## Scenes
1. Lorry climbs the ghat → zoom into the engine (cylinder block, water jackets, 4 cylinders, flywheel)
2. Turbocharger + intercooler → intake stroke (1/4)
3. Compression (2/4): piston rings, pressure/heat gauges, high-pressure pump → multi-hole injector mist
4. Power (3/4): self-ignition, force on the piston, forged connecting rod → crankshaft, counterweights
5. Exhaust (4/4) to the turbo + lubrication + cooling loops
6. Flywheel & driveline, cam/crank timing 2:1, closing title

## Rebuild
```
cd build
python3 engine.py 4      # frames -> video_noaudio.mp4 + SRT
python3 music.py         # music.wav + sfx_engine.wav
python3 mix.py           # audio/mix.wav
ffmpeg -i build/video_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest Lorry_Diesel_Engine_Cutaway_9x16.mp4
```
`python3 engine.py still 52.5` saves a preview frame.
