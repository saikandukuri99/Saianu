# మోతుగూడం పవర్ కథ: 2D Editorial Explainer (9:16, 2:15)

**Video:** `Mothugudem_Power_Explainer_9x16.mp4` (1080×1920, 30 fps, H.264 + AAC, −14 LUFS, Telugu subtitles burned in)
**Subtitles:** `Mothugudem_Power_Explainer_Telugu.srt`

Palette: Deep Forest Slate `#162620`, Soft Off-White `#EEF3F0`, Water Cyan `#2A9D8F`, Power Amber `#F4A226`.

| Time | Card | Visual |
|---|---|---|
| 0:00–0:16 | 1. Hook | Switch flips with a click, the bulb glows amber; then the hills, the power-house pin, an energy wire to a home, a 2-minute timer ring |
| 0:16–0:37 | 2. Geography | Eastern Ghats elevation profile with contour lines, forests, the Sileru river drawing in, the Mothugudem pin; then "ఎత్తు = శక్తి" (a big height arrow) and a hydropower gear |
| 0:37–0:59 | 3. Step 1: water | Clouds and rain, hill streams, the reservoir filling behind the dam, the head arrow, a potential-energy meter |
| 0:59–1:21 | 4. Step 2: pressure | Penstock with accelerating water and a pressure gauge, then a turbine runner in its spiral casing spinning up; "బరువు + వేగం → రొటేషన్" |
| 1:21–1:41 | 5. Step 3: generation | Shaft from the turbine to the generator; rotor magnet poles (N/S) rotating inside copper stator coils, glowing field arcs, an AC sine wave, water drop → lightning bolt |
| 1:41–2:00 | 6. Step 4: transmission | Step-up transformer, a low → high voltage bar, lattice towers with amber power pulses, a substation, city lights, village windows lighting up |
| 2:00–2:15 | 7. Wrap-up | Hill silhouette with a glowing amber horizon line, ఎత్తు + నీరు + ఇంజనీరింగ్, the title card, a "ఫాలో అవ్వండి" button |

Retention extras: a thin amber **progress bar** across the top (0 → 100%), a step chip at the top of each step card, a 4-step **tracker** at the bottom (నీరు → ప్రెషర్ → ఉత్పత్తి → ప్రయాణం), a whoosh at every scene change and a soft click at every card change, and one idea per card.

Audio: Telugu voiceover by ElevenLabs ("Ramesh – Telugu Documentary Narrator"); a synthesised ambient explainer score; ElevenLabs sound effects (rain, rushing water + turbine, generator hum).

Script note: in Scene 3 the original line had the Hindi word "तयार"; the voiceover uses the Telugu "తయారవుతుంది".

## Facts used on screen (kept generic, no disputed numbers)
- The Mothugudem power house is the **Lower Sileru hydroelectric project** of APGENCO, on the **Sileru river** (Alluri Sitharama Raju district). It has run since 1978 with 4 × 115 MW units (460 MW). Sources: [Power Technology: Lower Sileru](https://www.power-technology.com/marketdata/lower-sileru-india/), [GEM Wiki: Lower Sileru hydroelectric plant](https://www.gem.wiki/Lower_Sileru_hydroelectric_plant), [Sileru River](https://Www.Wikipedia.org/wiki/Sileru_river).
- Two more 115 MW units have environmental clearance; reports disagree on the final total, so the video gives no capacity numbers. Sources: [Deccan Chronicle](https://www.deccanchronicle.com/nation/current-affairs/270423/lower-sileru-hydro-expansion-gets-environmental-clearance.html), [The Hans India](https://thehansindia.com/posts/index/Andhra-Pradesh/2018-06-30/APGenco-plans-two-power-units-at-Lower-Sileru-project/393793).

## Instagram caption (suggestion)
స్విచ్ వేస్తే లైట్ వెలుగుతుంది 💡 కానీ ఆ కరెంట్ ఏజెన్సీ కొండల్లో ఎలా పుడుతుందో తెలుసా?
నీరు → ప్రెషర్ → టర్బైన్ → జనరేటర్ → గ్రిడ్... మోతుగూడం (లోయర్ సీలేరు) పవర్ హౌస్ కథ 2 నిమిషాల్లో ⚡
ఇలాంటి ఎక్స్‌ప్లెయినర్స్ కోసం ఫాలో అవ్వండి!

#Mothugudem #Sileru #LowerSileru #Hydropower #HowItWorks #TeluguExplainer #AndhraPradesh #Engineering #Electricity #TeluguReels

## Re-render
```
cd build && python3 music.py && python3 mix.py && python3 explainer.py 4
```
Then mux with `audio/mix.wav` and encode. The visuals are vector drawings (pycairo) and the Telugu text is set with PIL/raqm; `explainer.py` holds the whole timeline.
