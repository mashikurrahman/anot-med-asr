import sys, soundfile as sf, numpy as np, json, glob, os
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
m = WhisperModel('WHISPER_MODEL_DIR', device='cpu', compute_type='int8', cpu_threads=2); o = {}
for f in sys.argv[1:]:
    a, sr = sf.read(f, dtype='float32'); a = resample_poly(np.r_[np.zeros(9600, np.float32), a, np.zeros(9600, np.float32)], 1, 3).astype(np.float32); seg, _ = m.transcribe(a, word_timestamps=True, beam_size=3, language='en'); w = [(q.word.strip(), round(q.start - .2, 2), round(q.end - .2, 2)) for s in seg for q in s.words]; k = os.path.basename(f)[:-4]; o[k] = w; print(k, w)
json.dump(o, open(os.path.dirname(sys.argv[1]) + '/words.json', 'w'))
