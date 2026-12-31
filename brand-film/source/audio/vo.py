"""Kokoro voice-over for the LinkedIn videos. Usage: python vo.py <lines.json> <vo_dir> <out_dir>
Writes <id>.wav (48 kHz, trimmed) and durations.json."""
import json, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro

lines, vo, out = sys.argv[1:4]
k = Kokoro(vo + "/kokoro-q8.onnx", vo + "/voices.npz")
ANOT = "ˈænoʊt"  # AN-oht, অ্যানোট: rhymes with "note". Not ˈænɑt ("ANN-ot"), which was wrong
dur = {}
for sid, text in json.load(open(lines)).items():
    if "@ANOT" in text:
        ph = k.tokenizer.phonemize(text.replace("@ANOT", "Xanot"), "en-us")
        ph = ph.replace(k.tokenizer.phonemize("Xanot", "en-us").strip(), ANOT)
        a, sr = k.create(ph, voice="af_heart", speed=float(sys.argv[4]) if len(sys.argv)>4 else 1.0, is_phonemes=True)
    else:
        a, sr = k.create(text, voice="af_heart", speed=float(sys.argv[4]) if len(sys.argv)>4 else 1.0, lang="en-us")
    a = np.asarray(a, dtype=np.float32)
    env = np.convolve(np.abs(a), np.ones(240) / 240, "same")
    idx = np.where(env > 10 ** (-45 / 20) * np.abs(a).max())[0]
    a = a[max(0, idx[0] - 480): idx[-1] + 1440]
    a = resample_poly(a, 2, 1).astype(np.float32)
    sf.write(f"{out}/{sid}.wav", a, 48000)
    dur[sid] = round(len(a) / 48000, 3)
    print(sid, dur[sid], text)
json.dump(dur, open(f"{out}/durations.json", "w"), indent=1)
