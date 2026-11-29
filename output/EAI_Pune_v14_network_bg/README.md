# Solix EAI Film v14 (Pune): network background version

- `Solix_EAI_Film_v14_network_bg_v3.mp4`: the approved v14 film (100.6 s, 1920x1080, 30 fps, H.264 High) with the plexus network video in the background. The voice-over and music are the original final mix, copied bit for bit, so timing and loudness are unchanged.
- `Solix_EAI_Film_v14_captions.srt`: the captions, unchanged (no timing moved).
- `preview_frames.jpg`: frames at 1.5 s, 30.5 s, 45 s, 62.3 s, 63.3 s and 98 s.

## v3 change
- **0:56 to 1:01.6:** the empty green box (and its dot) that showed before the Approve button is removed. The green highlight now appears only when the Approve button appears (61.6 s), framing it, and then the button turns to Approved.

## v2 changes
- **Cards, screens and objects are fully opaque.** The network shows only in the empty background, never through a card, panel, window or text. Foreground is found by comparing every frame against the empty background plate of the film, which does not move.
- **Network opacity** is 100% over the opening (0 to 0.5 s), fades to 20% by 2.5 s, and stays at 20% to the end. It is screen-blended, so it only adds light behind the content.
- **0:27 to 0:31.6:** the moving yellow tracer dots on the connector line between ERP, Stores system, Data platform and Contracts are removed.
- **0:56 to 1:03:** the green highlight ring was 13 px too low and 2 px to the left of the Approve button. It now frames the button exactly. The ring pulse at the approval moment, which was also too low, is cleaned up.

Script: `source/eai_pune/composite_network_bg.py`.
