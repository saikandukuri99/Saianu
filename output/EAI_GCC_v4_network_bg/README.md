# Solix Enterprise AI: GCC & Shared Services film (Storyboard v4) with the network background

**File:** `Solix_EAI_GCC_v4_network_bg_v2.mp4`, 1920x1080, 30 fps, 95.1 s

## What was done
- **Source:** `01_FINAL_picture_with_voice_and_music` (the GCC film built from Storyboard_detailed_v4).
- **Background:** the same plexus network video as the EAI Pune v14 network-background cut, blended in the same way. It plays forward and then in reverse, so the loop has no jump.
  - Opacity is **100% at the start, fading to 20%** between 0.5 s and 2.5 s, then holding at 20%. In the last 0.6 s it fades out together with the film's own fade to black.
  - The network shows **only in empty background**. All text, cards, panels, windows, icons, lines, the logo and the QR stay **100% opaque**, with their interiors filled, so no card or screen is see-through.
- **Picture content:** unchanged. Scenes, timing, animation, colours and copy are all exactly as in the source.
- **Audio:** copied bit-for-bit from the source. The voice-over (Steven and Olive), the modulation and emotion, the music and the levels are all identical.

## How
The film's own background changes per scene (warm glow during the problem scenes, cool blue at "just ask", and so on). Because of that, the empty background is estimated per frame and does not come from one fixed plate.

The foreground is everything that differs sharply from that estimate. Enclosed card and panel interiors are then filled solid. The script is `source/eai_gcc/composite_network_bg.py`.

## v2 changes (your feedback: "words are shaking, blurriness and blinking in the boxes")
- **Cause:** v1 worked out the foreground mask separately for every frame. Box interiors and text edges sometimes dropped out of it for 1–2 frames, so the network flashed through them and the words looked like they were shaking.
- **Fix:** the masks are now computed for all frames first. Each frame then uses the union of its neighbours (held fully for ±6 frames, then tapering off over the next 8). Boxes and text stay solid without blinking, and the network fades in and out smoothly when elements enter or leave. Inside boxes and text, the picture is the untouched source pixel.
  - Measured flicker inside boxes is 3–10× lower than v1. Text edges are now as steady as in the source file itself.
- **Encoding:** the film was rendered once at high quality and then encoded two-pass at about 7.6 Mbps, more than 3× the source bitrate. The result is about 50 dB PSNR against the high-quality render. Audio is still bit-identical to the source.
- **Scripts:** `source/eai_gcc/composite_network_bg_stable.py` (two-pass: masks, then render). It uses the mask function from `composite_network_bg.py`.
