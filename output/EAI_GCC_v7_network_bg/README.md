# Solix Enterprise AI: GCC film v7 with the network background (1080p review cut)

**Files:**
- `Solix_EAI_GCC_v7_network_bg_4K.mp4`: 3840x2160, 30 fps, 99.13 s (2974 frames), H.264 High 5.1 at about 23 Mbps, AAC 192k. Too large for this repo (GitHub 100 MB limit, and the LFS host is not reachable from this environment), so it is delivered as a file outside git.
- `Solix_EAI_GCC_v7_network_bg_1080p_v2.mp4`: 1920x1080, the same cut at about 7 Mbps.

## What was done
- **Source:** `01_FINAL_picture_with_voice_and_music-compressed-compressed.mp4` (v7, which matches Storyboard_detailed_v7, the cue sheet and the on-screen text doc).
- **Picture content:** unchanged. Scenes, timing, camera moves, animation and copy are all as in the source.
- **Audio:** copied bit-for-bit from the source (verified by MD5). The voice-over is unchanged, including modulation and emotion, and so is the music mix.
- **Background:** the same plexus network as before. It starts at 100% opacity, fades to 20% between 0.5 s and 2.5 s, and fades out with the film's own fade to black between 98.1 s and 99.1 s.
  - It shows only in empty background. Text, cards, the Data Ask windows, icons, the logo and the QR all stay 100% solid.
  - The mask is held steady over neighbouring frames, so boxes and words do not blink or shake.

## Noise and pixelation cleanup
The supplied file has been compressed twice, at 2.1 Mbps. It has compression noise that flickers from frame to frame around text, and heavy 8x8 and 16x16 block mosaic in the dissolves between scenes. The worst of these are at 0:18.2, 0:36.9, 1:03.4, 1:18.1, 1:27.1 and 1:32.6.
- **Every frame:** light pp7 de-ringing, which removes mosquito noise around text while keeping it sharp, plus a gentle adaptive temporal denoise that only acts where the picture is static.
- **Blocky frames:** blockiness is measured on every frame. Where it is high (the dissolves), a stronger deblock is blended in.
- **Network video:** rebuilt from the original plexus file without any intermediate lossy steps, then lightly deblocked. The earlier loop carried its own compression blocks.
- **Encode:** a lossless master, then a two-pass encode tuned for dark scenes (aq-mode 3), so the dark gradients don't break into blocks again.
- **Measured result:** 8x8 blockiness is lower than the source in every checked shot. For example, the 0:18 dissolve goes from 1.57 to 1.34, and the 1:27 dissolve from 1.44 to 1.32. Picture sync with the source is frame-exact.
- **Limit:** detail the source encoder discarded cannot be restored. The dissolves are improved but not perfect. Running this process on the uncompressed master export would give a fully clean result.

## Scripts
Scripts are in `source/eai_gcc_v7/`:
- `clean_source.py`: noise and deblock cleanup.
- `comp_gcc.py`: the foreground mask, with a panel-colour rule for the Data Ask scenes from 36.7 s to 49 s.
- `composite_network_bg_stable.py`: the two-pass mask-then-render step.

## v2: stronger pixelation fix, and 4K
- **Dissolves:** the dissolves between scenes still showed a coloured block mosaic: the fading scene, broken into 8x8 and 16x16 blocks by the source compression.
  - Fix: on frames measured as blocky, and only in low-contrast areas (local range under about 24 grey levels, so never text, borders or icons), the mosaic is smoothed into a soft blur, the way a dissolve should look.
  - The strength is held smoothly over time, so it never pulses. Normal frames are untouched. Script: `source/eai_gcc_v7/demosaic.py` and `build_clean2.py`.
- **4K:** made from the lossless 1080p master with Lanczos upscaling and light CAS (contrast-adaptive) sharpening, encoded straight from the master in one pass.
  - It is an upscale: the supplied source is a compressed 1080p file. For true native 4K detail, re-run this process on a 4K master export.

## v3 — quieter music, held end card

- **Background music lowered by 8 dB; voice untouched.** No stems were available, so the
  music spectrum is learned from the short gaps between words (Silero VAD) and removed from
  the narration with a smoothed Wiener mask (`source/eai_gcc_v7/lower_music_vad.py`).
  Between words the music is exactly -8 dB; voice-band level changes by under 0.4 dB.
  Integrated loudness -16.1 → -16.5 LUFS.
- **No fade to black / dissolve at the end.** The source's fade-out (frames 2947–2973) is
  dropped. The finished end card (frame 2946) is held for ~10 s, so the QR code is on
  screen from ~98 s to the end at 108.2 s. The network keeps moving at 20% behind it
  (background extended with a smooth reverse play, no loop jump).
- The audio ends naturally at ~98.5 s with the original music tail; the held card is silent.
- Files: `Solix_EAI_GCC_v7_network_bg_1080p_v3.mp4` (in git). 4K v3 is delivered outside git
  (GitHub LFS host is blocked from this environment).

## v4 — review notes (Steve)

- **~1:03–1:05 "Enterprise AI" was tiny.** Frames 1900–1967 are now a solo banner. INTRODUCING and
  the Solix lockup sit centred, and a large **ENTERPRISE AI** ("AI" in the headline blue) wipes in on
  the spoken word "Enterprise" (64.5 s). At 65.6 s, after "AI", the film cuts to the details: the
  headline and four product cards, as before.
- **~1:18–1:27 "Built once" scene was too text dense.** Every description line was removed from the
  blocks: the Data Ask / AI Warehouse / AI Agent Studio cards, the Data Sense sentence and
  sub-blocks, and the five "your data" tiles. Each title is re-centred in its block. The scene's slow
  camera push-in is tracked (zoom model, under 1 px error), so the edits follow the motion.
  (`source/eai_gcc_v7/edit_scenes.py`).
- Everything else matches v3: quieter music, end card held about 10 s, no fade to black.
- `review_changes_v4.jpg`: stills of both changed scenes.
- Files: `Solix_EAI_GCC_v7_network_bg_1080p_v4.mp4` (in git); the 4K v4 is delivered outside git.

## v5 — bold "ENTERPRISE AI" under the logo (1:05.6–1:10.7)

- The small letter-spaced "ENTERPRISE AI" under the Solix lockup is replaced by a bold version
  ("AI" in the headline blue). It spans the logo width (red circle to the X of SOLIX) and sits
  centred between the tagline and the headline. It follows the scene's slow camera push.
- Only frames 1968–2129 differ from v4; every other frame is identical.
- Files: `Solix_EAI_GCC_v7_network_bg_1080p_v5.mp4` (in git); the 4K v5 is delivered outside git.

## v6 — QR code removed from the end card

- The QR code and the three lines beside it ("Scan to book a demo", "See it live at the Solix EAI
  demo booth.", "Bring us your hardest question.") are removed from frame 2872 (95.7 s) to the end.
  Everything else on the end card stays: logo, ENTERPRISE AI, headline, BUILT FOR GCC chip and footer.
- The emptied area is rebuilt from live network taken from the empty right side of the same end
  card, over a smooth fill of the background. So the network keeps moving there with no patch or
  pop (`source/eai_gcc_v7/remove_qr.py`).
- Made from the v5 1080p (the earlier lossless masters were not kept). Every frame before
  95.7 s is the same picture as v5, re-encoded. The audio is v5's, copied unchanged.
- `end_card_v6.jpg`: the new end card.
- Files: `Solix_EAI_GCC_v7_network_bg_1080p_v6.mp4` (in git); the 4K v6 is delivered outside git.

## v7 — end card centred, BUILT FOR GCC chip removed

- The "BUILT FOR GCC · SHARED SERVICES" chip is removed.
- The Solix logo, ENTERPRISE AI and the headline move down 315 px so the group sits in the
  vertical centre of the screen. The footer line stays at the bottom.
- The vacated top area is rebuilt with live network (same method as v6). During the 0.3 s
  build-in, clean copies of the finished elements fade in at the original's staggered timing
  (`source/eai_gcc_v7/centre_endcard.py`).
- Made from the v6 master. Frames before 95.6 s and the audio are unchanged.
- Files: `Solix_EAI_GCC_v7_network_bg_1080p_v7.mp4` (in git); the 4K v7 is delivered outside git.
