import sys,re,json,numpy as np,soundfile as sf,glob,sherpa_onnx as so
from pron import say
from lines import T
import asr
from scipy.signal import resample_poly
M='/tmp/claude-0/s/051638110813/scratchpad/reel/vo/asr/sherpa-onnx-whisper-small.en/small.en-'
wh=so.OfflineRecognizer.from_whisper(encoder=M+'encoder.int8.onnx',decoder=M+'decoder.int8.onnx',tokens=M+'tokens.txt',num_threads=1)
def whisper(a):
    s=wh.create_stream(); s.accept_waveform(16000,resample_poly(np.r_[np.zeros(7200),a/np.abs(a).max()*.7,np.zeros(12000)],2,3).astype(np.float32)); wh.decode_stream(s); return s.result.text.strip()
def para(a): return asr.run(np.repeat(np.r_[np.zeros(7200),a,np.zeros(12000)].astype(np.float32),2),48000).text.strip()
def env(a,h=120): e=np.sqrt(np.convolve(a**2,np.ones(h*2)/(h*2),'same')); return 20*np.log10(e/ e.max()+1e-6)
def part(a,pre,post):   # cut the target phrase out of the full read at its pauses
    e=env(a); on=np.flatnonzero(e>-36); lo,hi=on[0],on[-1]; g=np.flatnonzero(np.diff(on)>1400); gaps=[(on[i],on[i+1]) for i in g]
    if pre: lo=max(gaps,key=lambda q:q[1]-q[0])[1]; gaps=[q for q in gaps if q[0]>lo]
    if post:
        c=[q for q in gaps if q[0]-lo>12000*.8]; hi=c[0][0] if c else hi
    return a[max(0,lo-120):hi+480]
D={'meet':1.064,'bmeet':1.117,'name1':1.022,'name2':1.019,'name3':.907,'bname':.90,'with':1.97,'summ':2.45,'enc':2.57,'upd':2.39,'mac':3.32,'prt':3.08,'drf':1.86}
if __name__=='__main__':
    T['name3']=T['name2']
    for key in sys.argv[1:]:
        pre,t,post=T[key]; res=[]
        for ipa in ("ˈænˌoʊt","ˈænoʊt","ˈænˌoʊtt","ˈænOt"):
            a,_=say(pre+t+post,ipa,1.0); r=(len(part(a,pre,post))/24000-.025)/D[key]
            for m in (.97,1.0,1.03):
                sp=float(np.clip(r*m,.7,1.5)); a,_=say(pre+t+post,ipa,sp); q=part(a,pre,post); d=len(q)/24000-.025
                x,w=para(q),whisper(q); ok=sum(bool(re.search(r"\b(an+ ?(n?ote?|oat)|a note)\b",z,re.I)) for z in(x,w)); res.append((ok,-abs(d-D[key]),ipa,round(sp,3),round(d,3),x,w)); sf.write('take/%s_%s_%.3f.wav'%(key,''.join('%x'%ord(c) for c in ipa),sp),q,24000)
        res.sort(key=lambda z:(-z[0],-z[1])); print('==',key,D[key]); [print('  ',*z) for z in res[:7]]; sys.stdout.flush()
