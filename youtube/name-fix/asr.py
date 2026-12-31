import sys,json,numpy as np,sherpa_onnx as so,soundfile as sf
from scipy.signal import resample_poly
M='/tmp/claude-0/s/051638110813/scratchpad/kok/asr/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'
r=so.OfflineRecognizer.from_transducer(M+'encoder.int8.onnx',M+'decoder.int8.onnx',M+'joiner.int8.onnx',M+'tokens.txt',num_threads=2,model_type='nemo_transducer')
def run(x,sr):
    x=resample_poly(x,1,sr//16000).astype(np.float32); s=r.create_stream(); s.accept_waveform(16000,x); r.decode_stream(s); return s.result
if __name__=='__main__':
  for f in sys.argv[1:]:
    x,sr=sf.read(f); x=x.mean(1) if x.ndim>1 else x; W=[]
    step=30; t=0
    while t<len(x)/sr:
        q=run(x[int(t*sr):int((t+step+3)*sr)],sr)
        for a,b in zip(q.tokens,q.timestamps):
            if b<step: W.append((round(t+b,2),a))
        t+=step
    # words
    w=[]
    for tm,k in W:
        if k.startswith((' ','▁')) or not w: w.append([tm,k.strip(' ▁')])
        else: w[-1][1]+=k
    json.dump(w,open('/tmp/claude-0/s/051638110813/scratchpad/kok/w/'+f.split('/')[-1][:-4]+'.json','w'))
    print('##',f.split('/')[-1]); print(' '.join(('\n[%.1f] '%tm if i%14==0 else '')+k for i,(tm,k) in enumerate(w)))
