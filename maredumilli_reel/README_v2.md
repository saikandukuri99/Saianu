# మారేడుమిల్లి ఘాట్ రోడ్డు: v2 (2:06, 9:16) — "ఈ దారి వేసిన చేతులు"

**Video:** `Maredumilli_Ghat_Road_v2_9x16.mp4` (1080×1920, 30 fps, H.264 + AAC, −14 LUFS, Telugu subtitles burned in)
**Subtitles:** `Maredumilli_Ghat_Road_v2_Telugu.srt`

v1 (72 s) is kept as it was. v2 is a longer cut with a corrected story and many more people, vehicles and moving parts.

## Scenes
| Time | Scene | What you see |
|---|---|---|
| 0:00–0:10 | Hook | Aerial shot of the winding ghat road in mist |
| 0:10–0:25 | Forest, 100 years ago | Koya / Konda Reddi villagers on the forest trail: a woman with a basket on her head, a man carrying bamboo on his shoulder, a man with a lathi |
| 0:25–0:36 | British-era survey | Officer at a theodolite, map reading, staff-man, chainmen with a survey chain, porters, axe men, a tent, horse + horse cart (గుర్రపు బండి), flag stakes |
| 0:36–0:49 | Building the road by hand | About 30 workers: pickaxes, crowbar team levering a boulder, rope team hauling a log, axe men felling a tree, mamoti diggers, women carrying stone baskets in a line, men sitting and breaking stones, a maistry with an umbrella, an officer on horseback, a bullock cart with stones, a retaining wall, dust |
| 0:49–1:00 | Close-up: vetti labour | A line of women carrying baskets, big foreground stone breakers, dust puffs |
| 1:00–1:17 | 1922: Rampa rebellion | Armed police column marching up the track with an officer on horseback, archers on the ridge at dusk (no violence shown) |
| 1:17–1:25 | Match cut 1947 → 1980 | Old track becomes a road |
| 1:25–1:40 | 1960s–80s traffic | Bamboo lorries (వెదురు లారీలు), timber lorries (కలప లారీలు), red RTC buses, horse carts, bullock carts, people walking with bamboo/logs/baskets, parapet stones, milestone |
| 1:40–1:50 | Modern road works | Road roller, tar truck, excavator, crew in hi-vis vests raking asphalt, flagman, waiting bus, steam from hot tar |
| 1:50–2:06 | POV drive today | Golden-hour canopy, oncoming bus, bamboo lorry and timber lorry; end card |

Sound: Telugu documentary voiceover (ElevenLabs), a synthesised score (with a drum pulse in the 1922 scene), forest ambience and ElevenLabs sound beds: pickaxes/hammers, marching boots + hooves, old lorries/bus horn/horse cart, road roller.

## Fact check (what changed from the original script)
1. **"The British built this road 100 years ago" — not confirmed.** No source says the present Rampachodavaram–Maredumilli ghat road was itself a British road. v2 says the first *paths/tracks* came from that era and were widened after Independence.
2. **The 1922 Rampa (Manyam) rebellion is real.** It was led by Alluri Sitarama Raju, began on 22 Aug 1922 with the raid on Chintapalle police station, and ended when Raju was killed on 7 May 1924.
3. **Road work was a *cause* of the revolt, not just a tool of the British.** Forced, often unpaid labour (vetti) on road building, plus forest-law restrictions on podu cultivation (Madras Forest Act, 1882), angered the tribal people. The original script missed this; v2 puts it at the centre.
4. **Bamboo → Rajahmundry paper mill is correct.** Andhra Pradesh Paper Mills (now Andhra Paper Ltd) at Rajahmundry drew bamboo and pulpwood from the Rampa agency forests.
5. **"Rampa rebellion" also refers to an earlier revolt in 1879.** The video means 1922.

### Sources
- Rampa Rebellion of 1922 — https://en.wikipedia.org/wiki/Rampa_Rebellion_of_1922
- Alluri Sitarama Raju — https://en.wikipedia.org/wiki/Alluri_Sitarama_Raju
- GKToday: Alluri Sitarama Raju and tribal resistance — https://www.gktoday.in/alluri-sitarama-raju-and-tribal-resistance/
- GKToday: Rampa rebellion in the Andhra region — https://www.gktoday.in/rampa-rebellion-in-andhra-region/
- Indian Culture portal (Govt. of India) — https://indianculture.gov.in/node/2796629
- Vajiram & Ravi: Rampa rebellion — https://vajiramandravi.com/upsc-exam/rampa-rebellion/
- Rampa rebellion of 1879 — https://en.wikipedia.org/wiki/Rampa_rebellion_of_1879
- IPPTA paper on Rampa bamboo/hardwoods for the Rajahmundry mill — https://ippta.co/wp-content/uploads/2021/01/IPPTA-VII2-152-155-Tropical-Hard-Woods-of.pdf
- Maredumilli eco-tourism (Ministry of Tourism) — https://rural.tourism.gov.in/Maredumilli-Eco-Tourism.html
- NH 516E — https://www.wikipedia.org/wiki/National_Highway_516E_(India)
- Road trip report, Maredumilli ghat — https://www.team-bhp.com/forum/travelogues/261730-road-trip-eastern-ghats-maredumilli-vanajangi-octavia-thar.html

## Instagram caption (suggestion)
మారేడుమిల్లి ఘాట్ రోడ్డు అందాలు అందరికీ తెలుసు... కానీ ఈ కొండల్లో మొదటి దారులు వేసిన చేతులు ఎవరివో తెలుసా? 🌿
వెట్టి చాకిరీ నుండి 1922 రంప పితూరీ వరకు, వెదురు లారీల నుండి నేటి తారు రోడ్డు వరకు... ఒక దారి కథ.
ఈ రోడ్డులో మీతో వచ్చే ఫ్రెండ్‌ని ట్యాగ్ చేయండి! 👇

#Maredumilli #GhatRoad #AlluriSitaramaRaju #RampaRebellion #AndhraPradesh #EastGodavari #TeluguHistory #TeluguReels #Agency #RoadTrip

## Re-render
```
cd build && python3 music2.py && python3 mix2.py && python3 render2.py 4
```
Then mux and encode (2-pass, 7 Mbps) as in the commit notes. Visuals are drawn in code (numpy/PIL); `people.py` and `vehicles.py` hold the figure and vehicle sprites, and `scenes2.py` holds the v2 scenes.
