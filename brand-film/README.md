# Anot Health brand film: "Medicine starts with listening."

80 seconds in 16:9 and 77.5 seconds in 9:16, 24 fps. A stethoscope is buried under paperwork. Then the paperwork learns to listen.

## Files

- `anot-health-brand-film_1080p.mp4`: for LinkedIn, the website and presentations
- `anot-health-brand-film_4K.mp4`: for YouTube
- `anot-health-brand-film.en.srt`: English subtitles
- `anot-health-brand-film-thumbnail.jpg`: 1280x720 thumbnail
- `anot-health-brand-film_9x16.mp4`: 1080x1920, for YouTube Shorts, Reels and TikTok
- `anot-health-brand-film_9x16.en.srt`: English subtitles for the vertical film
- `anot-health-brand-film_9x16-cover.jpg`: 1080x1920 cover picture

The videos are H.264, 24 fps, AAC 48 kHz, -14 LUFS, stored with Git LFS.

## Text for YouTube

**Title:** Medicine starts with listening. | Anot Health

**Description:**

```
Medicine starts with listening. Then came the paperwork.
What if the paperwork could listen?

Meet Anot Health. Just talk, and it drafts a structured note. You review. You sign.
And behind you, a team for scribing, coding, and billing.

We handle the data. You handle the care.
Book a demo: https://anot.health

0:00 Medicine starts with listening
0:19 What if the paperwork could listen?
0:32 Meet Anot Health
0:50 You review. You sign.
1:05 We handle the data. You handle the care.

The patient, the doctor and the visit in this film are fictional.
```

## Scenes

| Time | Scene |
|---|---|
| 0:00 | A heartbeat travels through a stethoscope. "Medicine starts with listening." |
| 0:07 | Paper falls: notes, forms, follow-ups, until the listening is buried. |
| 0:19 | "What if the paperwork could listen?" The pile bursts open and hangs in slow motion. |
| 0:32 | Meet Anot Health. A visit becomes a structured note; quick adds; a dot phrase that unfolds. |
| 0:50 | One brief for the team, one summary for the patient. You review. You sign. |
| 1:00 | The team behind you: scribing, coding, billing. |
| 1:05 | "We handle the data. You handle the care." The tube becomes the heartbeat in the logo. |

## How to say the name

The wide film says Anot as **AN-oht** (অ্যানোট, rhymes with "note"). The vertical film still has the earlier "ANN-ot" and has been left as it was.

## The vertical film

It is not a crop. Every scene is laid out and rendered again for a tall screen, with the same soundtrack.

- It starts 2.5 seconds later in the soundtrack, so the title appears after 1.7 seconds.
- Lines that are only spoken in the wide film are also on screen, so it works with the sound off.
- Captions sit above the page, and the note text is larger.

Its scenes are in `source-vertical/`. Copy `audio/`, `package.json` and the files in `tex/` from `source/` next to them first. The still pictures come from `forms.mjs`, `floor.mjs`, `dia.mjs`, `genC.mjs` and `gen.mjs sheets`. Then `tex.sh` draws the moving pages, `bl/final.sh` renders the frames and `master.sh` makes the video.

## How it is made

Everything is made from code in `source/`.

- **Picture:** modelled and animated in Python with Blender's `bpy` (Cycles). The pages, forms and lettering are drawn with `@napi-rs/canvas`.
- **Music and sound:** an original score at 96 bpm. It is played by a small sampler from CC0 recordings (VSCO 2 Community Edition). The heartbeat, paper and other effects are synthesised.
- **Voices:** Kokoro (Apache 2.0).
- **Type:** Inter and Montserrat (SIL Open Font License). The font files are not included here.

The patient, the doctor and the visit are fictional.
