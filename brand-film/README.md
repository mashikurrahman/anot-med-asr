# Anot Health brand film: "Medicine starts with listening."

80 seconds, 16:9, 24 fps. A stethoscope is buried under paperwork. Then the paperwork learns to listen.

## Files

- `anot-health-brand-film_1080p.mp4`: for LinkedIn, the website and presentations
- `anot-health-brand-film_4K.mp4`: for YouTube
- `anot-health-brand-film.en.srt`: English subtitles
- `anot-health-brand-film-thumbnail.jpg`: 1280x720 thumbnail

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

Everything is made from code in `source/`.

- **Picture:** modelled and animated in Python with Blender's `bpy` (Cycles). The pages, forms and lettering are drawn with `@napi-rs/canvas`.
- **Music and sound:** an original score at 96 bpm. It is played by a small sampler from CC0 recordings (VSCO 2 Community Edition). The heartbeat, paper and other effects are synthesised.
- **Voices:** Kokoro (Apache 2.0).
- **Type:** Inter and Montserrat (SIL Open Font License). The font files are not included here.

The patient, the doctor and the visit are fictional.
