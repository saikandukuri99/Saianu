# QR కోడ్ స్కాన్ చేస్తే డబ్బులు ఎలా వెళ్తాయి? — The Vishleshana

A 9:16 (1080x1920, 30 fps) Telugu explainer reel, about 145 s long. Every frame is rendered by a time-deterministic Three.js/WebGL scene in headless Chromium.

- `QR_UPI_9x16.mp4`: the final reel, with the VO, music and SFX mixed at −14 LUFS.
- `QR_UPI_9x16.te.srt`: English subtitles (Telugu VO). They are also burned into the video, and all on-screen labels are in English. Rain was removed in this version.

## Beats
1. **Hook / scan:** a rainy tea stall, POV phone, scan, PIN, green tick.
2. **QR decode:** the QR modules lift off the card and become `upi://pay?pa=…&pn=…&cu=INR&am=20`.
3. **UPI relay:** PHONE → UPI APP → NPCI switch → YOUR BANK (debit) → NPCI → SHOP'S BANK (credit), followed by the encrypted packet.
4. **Settlement:** a success message, then the twist: ledger entries only. NPCI nets lakhs of transactions, and the net amounts settle through RBI settlement accounts.
5. **Security:** device binding (phone + SIM), an encrypted PIN, a unique transaction ID, and the rule "receiving money never needs a PIN".
6. **Outro:** a teaser for the next episode (LPG cylinder), plus "The Vishleshana" and Subscribe.

The UPI ID and stall name are fictional (`ravi.teastall@examplebank`). The reel has no real brand logos.

## Render layers
Instanced buildings, windows and rain; PBR materials with procedural albedo, roughness and normal maps; alpha-mapped signs; PCF soft shadows; PMREM sky IBL; a rain streak shader lit by the lamp cones; planar mirror reflections on wet asphalt with ripples; deterministic GPU particles; emissive flicker; HDR bloom; additive volumetric cones; sub-frame motion blur; and an ACES grade with split-toning, vignette, grain and chromatic aberration.

## Rebuild
```bash
cd build && npm install            # three, qrcode
python3 timeline.py                # beat windows + subtitle cues from the VO word timings
python3 -m http.server 8765 -d /home/user/Saianu &   # serve the repo root
node render.js 0.667 30 0 4346 out.mp4              # or split into frame ranges and run them in parallel
python3 sfx.py                     # procedural music + SFX keyed to the VO cues
python3 mix.py chunk0.mp4 chunk1.mp4 ...            # concat, mix, mux, SRT
```
The VO is Telugu, generated with ElevenLabs (voice "Ramesh – Telugu Documentary Narrator"). It is stored in `audio/q1..q6.mp3`, with word timings in `audio/words_q*.txt`.
