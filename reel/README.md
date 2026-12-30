# The Dot: Anot Health product reel

A 40-second, beat-cut reel with music and no voice. One dot carries the whole film. It is never cut away: it becomes the full stop of "Listen.", the record button, a patient on the stairs, the tip of an ECG trace, the "." that opens a SmartPhrase, a lens, a pen, a keyhole, a print head, and finally the dot in Anot.Health. That dot is a separate shape in the official logo.

| File | What it is |
|---|---|
| `anot-health-the-dot-4k.mp4` | Master, 3840x2160, 60 fps |
| `anot-health-the-dot-1080p.mp4` | 1920x1080, 60 fps, for LinkedIn, Facebook and the website |
| `anot-health-the-dot-thumbnail.png` | Thumbnail, 1920x1080 |

The first and last frames are the same blue, so it loops cleanly.

## Beat map

102.86 beats per minute, 35 frames per beat, 68 beats.

| Beats | Picture |
|---|---|
| 0-8 | A heartbeat. "Listen." "Medicine starts with listening." "just talk." A field of dots that hears |
| 8-16 | The visit: record, "What brings you in today?", "I get winded on the stairs.", 152/94, ECG |
| 16-20 | The note, drafted (SOAP), then Quick Add: Follow-up |
| 20-24 | SmartPhrases: type a dot, pick a phrase, the text fills in |
| 24-30 | Summarize Note, Encounter Summary (one visit divides into two), Sick Note |
| 30-40 | Slow section: "You review." "You sign." Sign & Lock |
| 40-46 | Print, then the team behind you: scribing, coding, billing |
| 46-56 | "We handle the data." "You handle the care." "Look at your patient." Twelve meanings of one dot |
| 56-60 | "A note" loses its "e" and becomes "Anot.Health" |
| 60-68 | Logo, Book a demo, anot.health |

## Rules it follows

- Official blue `#006DFD`, white and near-black text. No gradients, no dark theme.
- Wording comes from the approved scripts. No new claims, numbers, customers or certifications.
- The patient, the doctor and the visit are fictional, and the product shots say so on screen.
- Scribing, coding and billing are shown as a team behind you, not as software.
- Music and sound effects are original. `source/music.py` synthesises everything; there are no samples or third-party recordings.
- Fonts: Anybody, Montserrat, Inter and JetBrains Mono, all under the SIL Open Font License.

## Rebuild

From `source/`, with Node, Playwright, ffmpeg, and Python with numpy and scipy:

```
npm install
python music.py                    # writes dot.wav
node render.js uhd 2 8 4           # true 4K, eight sub-frames of motion blur, four workers
bash master.sh                     # joins the parts, adds the sound, writes the 4K and 1080p files
python check.py anot-health-the-dot-4k.mp4 3840x2160
```

`node snap.js sheet.jpg 0 8 0.25` makes a contact sheet of beats 0 to 8. `python sync.py` measures how closely the sounds land on the beats.
