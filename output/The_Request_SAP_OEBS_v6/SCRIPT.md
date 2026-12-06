# The Request — SAP & Oracle EBS (v6)

`The_Request_v6_4K.mp4` is 3840×2160 at 30 fps and runs 1:28.2.

v6 makes only the six changes the client listed. Everything else is unchanged from v5.

| # | Client change | What was done |
|---|---|---|
| 1 | Include only the necessary captions | Captions follow the updated caption list (`SolixEmpower_Pune_Video_Edits.xlsx`). Two captions were removed: "Dark data → readable" and "It's AI-activated data!". Both are still spoken and still appear as big on-screen titles. Line 4 uses the new script, read by the same male voice (Tommy): *"For Oracle and SAP, Solix archives inactive data from live systems, and retires legacy applications for good."* |
| 2 | Music overpowers in the middle | The piano arpeggio and the beat are gone from the middle. Only soft pads and a light bass stay under the voice, and the music level is lower overall. |
| 3 | Ending should be shorter | The final screen is now 5.5 s instead of 9.5 s, with the same content arriving faster. |
| 4 | No confetti | The logo burst, floating sparkles, orbit sparks and the "AI-activated" sparkle burst are all removed. |
| 5 | New Data Ask screen | It uses the client's screen recording (`DataAsk_Screen_1080p_alpha_1.webm`), retimed to the voice. |
| 6 | New Oracle and SAP screen | A new layout: **Live systems** (Oracle E-Business Suite, SAP) → **Solix archive** ← **Legacy applications** (Oracle E-Business Suite, SAP ECC). See the details below. |

## Data Ask timing

| Moment in the voice-over | What the recording shows |
|---|---|
| "Wait..." | The window opens. |
| "...just ask it?" | The question is typed. |
| "Just ask" | The question is sent. |
| "Every answer..." | The answer tables fill in. |
| "...source" | The source links appear. |
| "permission-checked" / "audit-logged" | The matching badges appear. |

## How the new Oracle and SAP screen plays

1. The two live systems slide in as their names are spoken.
2. Their inactive rows (tagged *inactive*) fly into the Solix archive on "archives inactive data".
3. The green Live dots pulse on "live systems".
4. The legacy applications slide in. Their data moves into the archive on "retires".
5. They power off on "applications".
6. **Retired for good** lands on "for good".

## Files

- `voiceover/` holds the voice clips used in the video. Only `04_M.mp3` is new.
- `preview_changed_scenes.png` and `preview_ending.png` show frames of the changes.
- The build code is in `../../source/build_request_v6/`.
