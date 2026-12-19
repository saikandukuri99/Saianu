# మోతుగూడం పవర్ కథ: 2D Editorial Explainer (9:16, 1:45)

**Video:** `Mothugudem_Power_Explainer_9x16.mp4` (1080×1920, 30 fps, H.264 + AAC, −14 LUFS, Telugu subtitles burned in)
**Subtitles:** `Mothugudem_Power_Explainer_Telugu.srt`

Palette: Deep Forest Slate `#162620`, Soft Off-White `#EEF3F0`, Water Cyan `#2A9D8F`, Power Amber `#F4A226`.

## v2: cartoon "simple science" style, no gaps (1:45)
After the first version, two changes:
1. **No gaps.** Each scene now lasts only as long as its voiceover plus about 0.6 s, so the full film is 1:45 instead of 2:15.
2. **Visual style changed to match the reference reel.** It is now a bright cartoon world:
   - Green grass with tufts and a brown soil strip at the bottom.
   - Outlined, flat-coloured drawings: a red-tile house with blue doors and shutters, bamboo fences, round trees and rolling hills.
   - Two characters: a woman in a teal saree and an engineer in a yellow helmet.
   - White label boxes, ✓ icons, a clock, a bulb, a battery and sparkles.

A new mini-shot appears every 2–5 s (26 shots in all). Big white Telugu keyword captions (1–3 words, outlined) sit at about 80% of the frame height and change with the voiceover. There is a thin orange progress bar at the top.

| Scene | Shots |
|---|---|
| 1. Hook | Woman switches on the porch bulb ("క్లిక్!") → Mothugudem power house in the hills → woman wonders "కరెంట్ ఎక్కడి నుండి?" → 2-minute clock |
| 2. Geography | Eastern Ghats forests → Sileru river → cards for hills, forest and river, each ticked → a drop falling from a hill ("ఎత్తు = శక్తి") → engineer with an idea bulb |
| 3. Step 1: water | Rain clouds and hill streams → reservoir filling behind the dam → height arrow → potential-energy battery charging |
| 4. Step 2: pressure | Penstock with water rushing down → turbine spinning up in its spiral casing → "మెకానికల్ మ్యాజిక్!" → weight + speed = rotation |
| 5. Step 3: generation | Generator hall with the turbine shaft → rotor magnets (N/S) spinning inside glowing copper coils → water → current |
| 6. Step 4: transmission | Transformer with a high-voltage bar → towers carrying pulses to the substation → village homes lighting up at dusk |
| 7. Wrap-up | Height + water + engineering cards → the whole mini world (dam, penstock, power house, towers, homes) → both characters waving "ఫాలో అవ్వండి!" |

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
cd build && python3 music.py && python3 mix.py && python3 cartoon.py 4
```
Then mux with `audio/mix.wav` and encode. The visuals are vector drawings (pycairo) and the Telugu text is set with PIL/raqm; `cartoon.py` holds the whole timeline (`explainer.py` is the first, slate-style version and still supplies the scene timing for `music.py`).
