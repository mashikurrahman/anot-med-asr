import soundfile as sf, numpy as np, sys
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
a, sr = sf.read('mix.wav', dtype='float32'); m = WhisperModel(sys.argv[1], device='cpu', compute_type='int8', cpu_threads=4)
x = resample_poly(a.mean(1), 1, 3).astype(np.float32); seg, _ = m.transcribe(x, language='en', beam_size=3, vad_filter=False)
for s in seg: print(round(s.start, 1), round(s.end, 1), s.text)
