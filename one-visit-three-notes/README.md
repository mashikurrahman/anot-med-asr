# One visit, three notes

A 49-second film for **Templates with AI instructions**. Three doctors hear the same conversation, and each one gets the note in their own style: short lines, full sentences, or plan first.

One blue line carries the whole film. It records the voices, draws the three doctors, writes their notes, signs them, and becomes the pulse in the Anot.Health logo.

| File | What it is |
|---|---|
| `anot-health-one-visit-three-notes-4k.mp4` | Master, 3840x2160, 60 fps |
| `anot-health-one-visit-three-notes-1080p.mp4` | 1920x1080, 60 fps, for LinkedIn, Facebook, YouTube and the website |
| `anot-health-one-visit-three-notes-vertical.mp4` | 1080x1920, 60 fps, for Reels, Shorts and Stories. Every scene is laid out again for the tall screen |
| `anot-health-one-visit-three-notes.srt` | Captions, for both shapes |
| `anot-health-one-visit-three-notes-thumbnail.png` | Thumbnail, 1920x1080 |
| `anot-health-one-visit-three-notes-vertical-cover.png` | Cover, 1080x1920 |

## Beat map

100 beats per minute, 36 frames per beat, 82 beats.

| Beats | Picture |
|---|---|
| 0-4 | A sneeze: "Ah... ah... CHOO!" Everything bursts, slows down, and folds back into the line |
| 4-18 | The visit. The line is drawn by the real loudness of the voices |
| 18-26 | "One visit." "Three doctors." "Three ways to write it down." |
| 26-34 | Doctor one keeps it short: five lines on five hits, then taps the pen and waits |
| 34-46 | Doctor two likes full sentences: slow section, one unbroken pen stroke |
| 46-54 | Doctor three puts the plan first. Always |
| 54-64 | Templates with AI instructions. The next visit is written in each doctor's style |
| 64-68 | "Every note sounds like you.", with "you." in all three styles |
| 68-73 | "You review." "You sign." |
| 73-82 | Logo, Book a demo today, anot.health, and one last sneeze |

## Sound

- **Music:** original, in C. The tune is the sneeze itself, three notes (E, G, C). Doctor one plucks it, doctor two bows it as a slow waltz, doctor three plays it backwards on the bassoon, and all three notes sound together on the logo. Played with real recorded instruments from VSCO 2 Community Edition, which is CC0 (free for any use).
- **Voices:** Kokoro, free and open source: `af_heart` (narrator), `af_bella` (patient), `am_michael` (doctor). The recordings are in `source/audio/vo/`.
- **The name:** Anot is said **AN-oht**, অ্যানোট: the second half rhymes with "note", and it runs straight into "Health".
- **Loudness:** -14 LUFS.

## Rules it follows

- Official blue `#006DFD`, white, ink and a pale blue tint. No gradients, no dark theme.
- The patient is fictional and marked "Demo data". No faces, no names.
- No numbers, customers, testimonials or certifications are claimed. The doctor reviews and signs.

## Build it again

```
cd source/film && npm install          # fonts only; Playwright with Chromium and ffmpeg are also needed
node render.js uhd 2 7 4 w             # wide, 4K, 7 sub-frames per frame for real motion blur
node render.js ver 1 7 4 v             # vertical
VSCO=/path/to/VSCO-2-CE/ python ../audio/score.py   # music, effects, voices and mix -> three.wav
bash ../master.sh uhd three.wav wide ../..
bash ../master.sh ver three.wav vertical ../..
python ../check.py <file> 3840x2160    # size, frame count, decode errors, colour, stillness, flashes
```
