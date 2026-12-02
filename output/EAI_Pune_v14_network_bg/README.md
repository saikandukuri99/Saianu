# Solix EAI Film v14 (Pune): network background version

- `Solix_EAI_Film_v14_network_bg_v4.mp4`: the approved v14 film (100.6 s, 1920x1080, 30 fps, H.264 High) with the plexus network video in the background. The voice-over is unchanged; from v4 the background music is about 6 dB lower (see below).
- `Solix_EAI_Film_v14_captions.srt`: the captions, unchanged (no timing moved).
- `preview_frames.jpg`: frames at 1.5 s, 30.5 s, 45 s, 62.3 s, 63.3 s and 98 s.

## v4 changes
- **New QR code on the end card** (from 96.2 s): links to `https://www.solix.com/products/request-demo/?req_solution=enterprise-ai&utm_source=qr&utm_medium=print_asset&utm_campaign=eai_demo_request`. It sits in the same white card and keeps the same pop-in. Every frame from 96.2 s to the end was checked and decodes to this link.
- **Background music lowered about 6 dB; voice-over kept.** No separate stems were available, so the music was lowered from the final mix: a plain -6 dB where nobody speaks, and a voice-preserving spectral mask under the narration, which uses a minimum-statistics estimate of the music bed. Voiced syllables change by about -0.7 dB. The mix is -16.4 LUFS integrated with a -1.0 dBFS peak. If the original voice and music stems are supplied, the music can be lowered exactly from them.

Scripts: `source/eai_pune/lower_music.py` and the QR step in `source/eai_pune/composite_network_bg.py`.

## v3 change
- **0:56 to 1:01.6:** the empty green box (and its dot) that showed before the Approve button is removed. The green highlight now appears only when the Approve button appears (61.6 s), framing it, and then the button turns to Approved.

## v2 changes
- **Cards, screens and objects are fully opaque.** The network shows only in the empty background, never through a card, panel, window or text. Foreground is found by comparing every frame against the empty background plate of the film, which does not move.
- **Network opacity** is 100% over the opening (0 to 0.5 s), fades to 20% by 2.5 s, and stays at 20% to the end. It is screen-blended, so it only adds light behind the content.
- **0:27 to 0:31.6:** the moving yellow tracer dots on the connector line between ERP, Stores system, Data platform and Contracts are removed.
- **0:56 to 1:03:** the green highlight ring was 13 px too low and 2 px to the left of the Approve button. It now frames the button exactly. The ring pulse at the approval moment, which was also too low, is cleaned up.

Script: `source/eai_pune/composite_network_bg.py`.
