# Solix Enterprise AI: GCC film v7 with the network background (1080p review cut)

**File:** `Solix_EAI_GCC_v7_network_bg_1080p.mp4`, 1920x1080, 30 fps, 99.13 s (2974 frames), H.264 High at about 7 Mbps, AAC 192k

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
