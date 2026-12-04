# The Request — SAP & Oracle EBS (v4)

Two 4K versions (3840×2160, 30 fps), built from the two ElevenLabs takes of each line:

| File | Voice-over | Length |
|---|---|---|
| `The_Request_v4A_4K.mp4` | Take A of every line | 1:34.6 |
| `The_Request_v4B_4K.mp4` | Take B of every line | 1:34.8 |

Voices (ElevenLabs, eleven_v4 with inline emotion tags):
- **Her (problem → relief):** Tiffany
- **Him (solution):** Tommy – Warm, Confident American Narrator

Captions match the spoken words one-to-one and light up word by word.

## Emotional arc

**Act 1 — the problem (red, stressed).** She grows more panicked, frustrated, tired and desperate with each line.

| # | Who | Emotion | Line |
|---|---|---|---|
| 1 | F | nervous → anxious → panicked, trembling | It's Monday morning and the auditors want every invoice from five years ago that was paid without a goods receipt. By Friday, |
| 2 | F | frustrated → exasperated → sigh → tired → desperate | Records are stuck in two old systems, Oracle E-Business Suite and SAP ECC. Read-only since 2023. We keep paying to run them, and almost nobody left can still report on them. |

**Act 2 — the solution (blue, warm, then happier and happier).**

| # | Who | Emotion | Line |
|---|---|---|---|
| 3 | M | warm, soft, reassuring → confident → proud | Hey, take a breath. This is exactly what Solix CDP was built for. More than 20 years of Enterprise Application Archiving. |
| 4 | M | confident → satisfied → happy | For Oracle E-Business Suite and SAP, Solix archives the inactive data, then retires the old system for good. |
| 5 | M | upbeat → excited | Data moves out on policy and stays searchable for as long as the law requires. Your databases get 30–60% smaller, |
| 6 | M | excited → cheerful → amazed | and Data Sense maps those cryptic tables to plain business terms. Invoice, Goods Receipt, Payment. Dark data → readable! |
| 7 | F | surprised, curious | Wait... so I can just ask it? |
| 8 | M | chuckle → happy → confident | Just ask. Every answer cites its source, and every question is permission-checked and audit-logged. |
| 9 | F | amazed, laughing → joyful → excited | That's it? Our application history isn't dead weight anymore. It's AI-activated data! |

## Final screen (9.5 s)

The final screen is longer and fully animated. See `final_screen_preview.png` for frames from it. It shows, in order:

1. Rotating light rays and a pulsing halo behind the Solix logo.
2. The logo scales in with a light sweep and a particle burst.
3. Two orbit rings with sparks travelling around them, red to blue.
4. The tagline, one word at a time: **Solix CDP.** *Built for enterprise applications.*
5. A gradient underline drawing across, with a glowing spark at its tip.
6. Platform chips popping in one by one:
   - Oracle Applications and SAP;
   - then IBM Mainframe, Dynamics 365, Baan, Salesforce and "and many more".
7. A red→blue **"Talk to us at the booth →"** button, with a repeating shine, a pulse ring and a nudging arrow.
8. Twinkling sparkles. The music moves to a second chord with a bell shimmer when the button lands.

## Files

- `voiceover/NN_X_a.mp3` and `NN_X_b.mp3` — the raw ElevenLabs takes.
- `../../source/build_request_v4/`:
  - The renderer, music, mix and timeline code.
  - Run with `TAKE=a` or `TAKE=b`. Word timings are in `words_a/` and `words_b/`.
