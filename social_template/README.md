# Solix Empower 2026: 8-second LinkedIn session post

One template for every keynote and panel discussion. Each post is 8 seconds long, uses the Empower colours (indigo `#30267b`, blue `#0088cf`, red `#ee2424`) and comes in two sizes:

- **4x5**: 1080×1350, light vertical (recommended for LinkedIn).
- **1x1**: 1080×1080, square.

References are in `output/social_posts/`:
- `REF1_Keynote_*`: blue KEYNOTE tag and a single-speaker lower third.
- `REF2_Panel_*`: red PANEL DISCUSSION tag, a moderator card and panelist cards.

## Timeline (8 s, 30 fps)
| Time | What happens |
|---|---|
| 0.0–1.2 s | Header, KEYNOTE / PANEL DISCUSSION tag and the session title animate in |
| 0.8–1.5 s | The centre frame opens |
| **1.0–6.0 s** | **Your clip or photo plays (5 s)** |
| 2.0–2.8 s | Lower third: name, designation and company (panel: all names) |
| 6.3–6.8 s | Content clears |
| 6.6–8.0 s | End card: SOLIX EMPOWER 2026 · PUNE · date · hashtag |

## Making the posts
1. Put the clips or photos in `social_template/media/`.
2. Add one row per session to `sessions.csv` (open it in Excel or Google Sheets and save as CSV):

| Column | Meaning |
|---|---|
| `id` | File name, e.g. `K03_Keynote_Name` |
| `type` | `keynote` or `panel` |
| `format` | `4x5`, `1x1` or `both` |
| `label` | Optional tag text instead of KEYNOTE / PANEL DISCUSSION, e.g. `Fireside Chat` |
| `title` | Session title. `*words*` turns them **blue** and `_words_` turns them **red**: `Building the *Agentic Enterprise*` |
| `media` | e.g. `media/k03.mp4` or `media/k03.jpg`. Leave it empty for the placeholder |
| `media_start` | The second in the clip where the 5 seconds start (e.g. `42.5`) |
| `media_focus` | The horizontal crop point, 0–100 (default 50). Use it when the speaker is off-centre |
| `keep_audio` | `no` mutes the clip. By default the clip's audio plays with fades |
| `name1..6`, `designation1..6`, `company1..6` | Keynote: person 1. Panel: person 1 is the **moderator**, persons 2–6 are panelists |

3. Render:
```bash
cd social_template
node render.mjs                 # every row
node render.mjs --only K03,P02  # only some rows
```
Each row produces `output/social_posts/<id>_<format>.mp4` (H.264 and AAC, ready for LinkedIn) and a `_thumb.jpg` taken at 4.2 s, which you can use as the cover image.

The date, city, hashtag and event name are in `event.json`.

Requirements: Node 18 or later, Playwright with Chromium, and ffmpeg. A post takes about 15 s to render.

To preview, open `template.html` in Chrome. It loops the animation; add `?type=panel&format=1x1` to the address to see the other versions.
