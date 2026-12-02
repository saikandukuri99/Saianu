# The Request: SAP & Oracle EBS (v2: two-voice, emotional)

**Final video:** `The_Request_v2_FINAL_1080p.mp4` (1920×1080, 30 fps, 1:32), with the voice-over, music and sound effects mixed in. The voice-over clips are in `voiceover/`.

**Voice-over in this cut:** local neural TTS (Kokoro; female `af_heart`, male `am_michael`). Each phrase is shaped for emotion: speed, pitch (formant-preserving), an anxious tremolo for the stress, warm or bright EQ, real pauses, and added sighs, breaths and a soft chuckle. The ElevenLabs takes below are generated too, and `source/build_request_v2/mix.py` can swap them in once their audio host is reachable from this environment.

ElevenLabs voices (model eleven_v3, with emotion tags):
- **Female, Finance Lead**: *Tiffany – Warm, Conversational Narrator*. She carries the **problem**: stressed, frustrated, then curious, then relieved and happy.
- **Male, Solix**: *Tommy – Warm, Confident American Narrator*. He carries the **solution**: warm, happy, confident, excited.

| # | Voice | Emotion | Line | On screen |
|---|-------|---------|------|-----------|
| 1 | Female | stressed, sighs | It's Monday morning... and the auditors want every invoice from five years ago that was paid without a goods receipt. *(sigh)* By Friday. | Red mood, ticking clock, flying invoices, audit request card drops in, "DUE FRIDAY" stamp slams down |
| 2 | Female | frustrated | Those records are stuck in two old systems, Oracle E-Business Suite and SAP ECC. Read-only since 2023. *(sigh)* We keep paying to run them... and almost nobody left can still report on them. | Oracle EBS and SAP ECC server towers, padlocks, "Read-only since 2023", rising cost meter, people icons disappearing, flicker and glitch |
| 3 | Male | warm, then happy | Hey, take a breath. This is exactly what Solix CDP was built for. More than twenty years of enterprise application archiving. | Light ring sweeps the screen, red turns to blue, Solix logo, "Solix CDP", 20+ years count-up |
| 4 | Male | confident, happy | For Oracle E-Business Suite and SAP, Solix archives the inactive data... then retires the old system. For good. | For Oracle / For SAP: Archive and Retire cards, data flowing, "Switched off", to Oracle Cloud / S/4HANA, green checks with sparkles |
| 5 | Male | upbeat | Data moves out on policy, and stays searchable for as long as the law requires. Your databases get 30–60% smaller. | Sources stream into the Solix Archive (Searchable, Retention policy, Legal hold, Purge when due), then a big "30–60% smaller" |
| 6 | Male | excited | And Data Sense maps those cryptic tables to plain business terms. Invoice. Goods receipt. Payment. Dark data becomes readable. | Glitchy table names (AP_INVOICES_ALL, RBKP...) turn into Invoice / Goods receipt / Payment triangles, light sweep |
| 7 | Female | curious, hopeful | Wait... so I can just ask it? Which FY 2021-22 invoices were paid without a goods receipt? | Search bar typing the question |
| 8 | Male | happy | Just ask. Every answer cites its source, and every question is permission-checked and audit-logged. | Answer cards (sample data) with ₹ totals counting up, plus badges |
| 9 | Female | relieved laugh, happy | That's it? Our application history isn't dead weight anymore. It's AI-activated data! | "DONE ✓" stamp on the audit card, "AI-activated" headline, confetti |
| 10 | Male | warm, excited | Solix CDP. Built for enterprise applications. Oracle, SAP, and many more. Come talk to us at the booth! | End card: logo, Oracle Applications / SAP pills, other platforms, booth call to action, trademark notice |

Music and sound effects are original, generated in code (royalty-free). The problem act has a tense D-minor drone, a ticking clock, a heartbeat and a stamp hit. The solution act has warm D-major pads, a plucked arpeggio, a light beat and sparkles. The music ducks under the voices.
