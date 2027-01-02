# Next, please.

A 32-second film for **Copy & Next** and **Today's encounters**. A clinic day is a rhythm track, and one blue door keeps the time.

Every patient brings one sound. When they leave, the sound stays in the loop, and a small rhythm track on screen shows it building up. Then the day goes quiet for one small heartbeat. After that, one tap brings everybody in. It starts with a knock at the door and ends with one, so it loops.

| File | What it is |
|---|---|
| `anot-health-next-please-vertical.mp4` | 1080x1920, 60 fps, for Reels, Shorts and Stories |
| `anot-health-next-please-1080p.mp4` | 1920x1080, 60 fps, for LinkedIn, Facebook, YouTube and the website |
| `anot-health-next-please-4k.mp4` | Master, 3840x2160, 60 fps |
| `anot-health-next-please.srt` | Captions, for both shapes |
| `anot-health-next-please-vertical-cover.png` | Cover, 1080x1920 |
| `anot-health-next-please-thumbnail.png` | Thumbnail, 1920x1080 |

## To confirm

The film says that Copy & Next copies the note **and opens the next patient**. That comes from the name of the button and has not been checked in the product. Please confirm it before publishing.

## Beat map

120 beats per minute, 30 frames per beat, 64 beats.

| Beats | Picture |
|---|---|
| 0-4 | Knock, knock. "Next, please." The door handle is the full stop |
| 4-8 | Harold and his cane. "Every clinic day has a beat." |
| 8-19 | Mia has the hiccups. Jo has a squeaky knee. Each one adds a row to the rhythm track |
| 19-24 | Fast: a cough, knitting needles, a rattle, loud headphones. Then one big slam, and silence |
| 24-34 | Slow: "In here, take your time." The stethoscope finds a second, tiny heartbeat |
| 34-40 | "And in between?" The note hangs on the door. Sign. The door handle becomes the button |
| 40-46 | The tap, and the full band. "It copies the note." "And opens the next patient." |
| 46-48 | Today's encounters: three taps, three patients |
| 48-54 | The whole day plays together behind twelve doors. "Copy & Next keeps it going." |
| 54-64 | Twelve doors become one, and it opens on the logo. Book a demo today. One last hiccup |

## Sound

- **Music:** original, in G, in the style of a New Orleans street band. The tune is two notes, D and G: "Next, please." Played with real recorded instruments from VSCO 2 Community Edition, which is CC0 (free for any use).
- **The loop:** the cane, hiccups, squeaks, needles, rattle, claps and doors are made in code. The picture and the sound read the same rhythm numbers.
- **Voices:** Kokoro, free and open source: `af_heart` (narrator), `bf_isabella` (doctor), `af_bella` (Ana and the hiccup), `am_puck` (the cough), and five voices together on the last "Next, please!". The recordings are in `source/audio/vo/`.
- **The name:** Anot is said **AN-oht**, অ্যানোট: the second half rhymes with "note", and it runs straight into "Health".
- **Loudness:** -14 LUFS.

## Rules it follows

- Official blue `#006DFD`, white, ink and pale blue tints. No gradients, no dark theme.
- The patients are fictional and marked "Demo data". No real faces or names.
- No numbers, customers, testimonials, certifications or EMR connection are claimed.

## Build it again

```
cd source/film && npm install          # Playwright with Chromium and ffmpeg are also needed
node render.js ver 1 7 4 v             # vertical, 7 sub-frames per frame for real motion blur
node render.js uhd 2 7 4 w             # wide, 4K
VSCO=/path/to/VSCO-2-CE/ python ../audio/score.py   # music, effects, voices and mix -> next.wav
bash ../master.sh ver ../audio/next.wav vertical ../..
bash ../master.sh uhd ../audio/next.wav wide ../..
python ../check.py <file> 1080x1920    # size, frame count, decode errors, colour, stillness, flashes
node cover.js <out.png> [v]            # thumbnail, or the vertical cover with "v"
```
