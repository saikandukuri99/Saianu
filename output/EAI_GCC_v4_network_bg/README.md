# Solix Enterprise AI: GCC & Shared Services film (Storyboard v4) with the network background

**File:** `Solix_EAI_GCC_v4_network_bg.mp4`, 1920x1080, 30 fps, 95.1 s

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
