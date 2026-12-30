"""what a speech recogniser (Whisper small) writes down: python hear.py <wav> [start end ...]"""
import sys, glob, numpy as np, sherpa_onnx as so
from scipy.io import wavfile
from scipy.signal import resample_poly
M=glob.glob(__file__.rsplit('/',1)[0]+'/vo/asr/*/')[0]+'small.en-'; r=so.OfflineRecognizer.from_whisper(encoder=M+'encoder.int8.onnx',decoder=M+'decoder.int8.onnx',tokens=M+'tokens.txt',num_threads=2)
sr,x=wavfile.read(sys.argv[1]); x=x/2**31 if x.dtype==np.int32 else x.astype(float); x=resample_poly(x.mean(1) if x.ndim>1 else x,1,sr//16000); W=[float(v) for v in sys.argv[2:]]
for a,b in zip(W[::2],W[1::2]):
    q=x[int(a*16000):int(b*16000)]; q=np.r_[np.zeros(4800),q/np.abs(q).max()*.8,np.zeros(8000)]; s=r.create_stream(); s.accept_waveform(16000,q.astype(np.float32)); r.decode_stream(s); print('  %5.1f to %4.1f s: %s'%(a,b,s.result.text.strip()))
