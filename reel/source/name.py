"""The Dot: the brand name, edited from Beth's own recordings so it is said "AN-oht Health" in one breath.
beth-3-name has the right "oh" but a catch before it and a T that sounds like a D; her line "A note?" has the clean T."""
import numpy as np, sys, os, subprocess as sp
from scipy.io import wavfile
H=os.path.dirname(os.path.abspath(__file__)); SR=48000
load=lambda f:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{H}/voice/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def f0(x,t,w=.03):
    s=x[int((t-w/2)*SR):int((t+w/2)*SR)]*np.hanning(int((t+w/2)*SR)-int((t-w/2)*SR)); a=np.fft.irfft(abs(np.fft.rfft(s,8192))**2); lo,hi=SR//600,SR//140; k=lo+a[lo:hi].argmax(); return SR/k if a[k]>.4*a[0] else 0
def join(a,b,xf=.012,R=.004):
    """cross-fade a into b, sliding b by up to R s so the wave periods line up"""
    n=int(xf*SR); r=int(R*SR); t=a[-n:]; c=[np.dot(t,b[i:i+n])/(np.linalg.norm(b[i:i+n])+1e-9) for i in range(r)]; i=int(np.argmax(c)); w=np.linspace(0,1,n); return np.r_[a[:-n],t*np.sqrt(1-w)*1+b[i:i+n]*np.sqrt(w),b[i+n:]] if np.max(c)<.5*np.linalg.norm(t) else np.r_[a[:-n],t*(1-w)+b[i:i+n]*w,b[i+n:]]
def build(kind='A',cut=(1.585,1.640),closure=.030,burst=1.0,hb=1.6,th=2.6):
    C=load('beth-3-name'); N=load('beth-2'); g=lambda x,a,b:x[int(a*SR):int(b*SR)].copy(); fade=lambda x,i,o:x*np.minimum(1,np.arange(len(x))/(i*SR+1))*np.minimum(1,np.arange(len(x))[::-1]/(o*SR+1))
    T=fade(g(N,6.930,6.992),.002,.02)*burst
    if kind=='0': return g(C,1.335,2.68)
    if kind=='A': w=join(g(C,1.335,cut[0]),g(C,cut[1],1.79))                    # Ann + oh, same reading
    if kind=='B': w=join(g(C,1.335,1.565),g(N,6.655,6.905)*1.75)                  # Ann + "note" from "A note?"
    if kind=='N': w=g(C,1.335,1.79)                                               # only the T
    w=fade(w,.001,.012); h=g(C,1.862,2.68); m=int(.105*SR); h[:m]*=np.r_[np.full(m-960,hb),np.linspace(hb,1,960)]; k=int((2.27-1.862)*SR); h[k:]*=np.r_[np.linspace(1,th,960),np.full(len(h)-k-960,th)]; h=fade(h,.010,.03); return np.r_[w,np.zeros(int(closure*SR)),T[:-int(.012*SR)],np.r_[T[-int(.012*SR):],np.zeros(len(h)-int(.012*SR))]+h]
if __name__=='__main__':
    C=load('beth-3-name'); N=load('beth-2')
    print('pitch, name :',' '.join('%.2f:%.0f'%(t,f0(C,t)) for t in np.arange(1.38,2.3,.02))); print('pitch, note?:',' '.join('%.2f:%.0f'%(t,f0(N,t)) for t in np.arange(6.58,6.94,.02)))
    for k in ('0','N','A','B'): wavfile.write(f'{H}/vo/name-{k}.wav',SR,build(k).astype(np.float32))
