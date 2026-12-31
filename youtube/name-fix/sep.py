import sys,time,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import time,numpy as np,soundfile as sf,sherpa_onnx as so
from scipy.signal import resample_poly
D='/tmp/claude-0/s/051638110813/scratchpad/kok/'
def model(m,t=2):
    c=so.OfflineSourceSeparationConfig(model=so.OfflineSourceSeparationModelConfig(uvr=so.OfflineSourceSeparationUvrModelConfig(model=D+'sep/%s.onnx'%m),num_threads=t,debug=False,provider='cpu')); assert c.validate(); return so.OfflineSourceSeparation(c)
def sep(M,x):  # x 48k stereo -> estimated voice, 48k, same length
    y=resample_poly(x,147,160,axis=0).astype(np.float32); o=M.process(sample_rate=44100,samples=np.ascontiguousarray(y.T)); S=[np.stack([np.asarray(q) for q in s.data]).T if not isinstance(s.data,np.ndarray) else (s.data if s.data.shape[1]==2 else s.data.T) for s in o.stems]
    return [resample_poly(s,160,147,axis=0)[:len(x)] for s in S]
if __name__=='__main__':
    m=sys.argv[1]; M=model(m,1)
    for f,a,b in (('01-anot-health-overview-16x9',3,15),('02-sick-note-16x9',30,38),('anot-health-brand-film_1080p',30,38)):
        x,sr=sf.read(D+'au/'+f+'.wav',start=int(a*48000),stop=int(b*48000)); t=time.time(); S=sep(M,x); L=min(len(s) for s in S)
        db=lambda q:round(10*np.log10((q**2).mean()+1e-12),1)
        print(m,f,'%.0fs'%(time.time()-t),[db(s[:L]) for s in S],'mix',db(x),'sum err',db(x[:L]-sum(s[:L] for s in S)),flush=True)
        for i,s in enumerate(S): sf.write(D+'w/t_%s_%s_%d.wav'%(m,f[:5],i),s,48000)
