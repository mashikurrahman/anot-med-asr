"""Instruments for the score: real CC0 samples (VSCO 2 Community Edition), pitched by name."""
import numpy as np, soundfile as sf, glob, re, os
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
V=os.environ.get('VSCO','VSCO-2-CE/'); SR=48000; NAME={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def N(s): g=re.match(r'([A-G])(#|b)?(-?\d)',s); return 12+12*int(g[3])+NAME[g[1]]+{'#':1,'b':-1,None:0}[g[2]]
def load(f):
    a,sr=sf.read(f,dtype='float32'); a=a if a.ndim>1 else np.stack([a,a],1); a=a[:,:2]; a=resample_poly(a,160,147,axis=0).astype(np.float32) if sr==44100 else a
    e=np.abs(a).max(1); i=int(np.argmax(e>.06*e.max())); return a[max(0,i-96):]
class Inst:
    def __init__(s,pat,octave=12):
        s.m={}; s.c={}
        for f in sorted(glob.glob(V+pat)):
            b=os.path.basename(f); g=re.search(r'_([A-G])(#?)(-?\d)(?:_|\.)',b); n=21+2*int(b[-7:-4]) if 'Player' in b else 12+12*int(g[3])+NAME[g[1]]+(g[2]=='#')+octave; s.m.setdefault(n,[]).append(f)
        assert s.m,pat; ks=sorted(s.m); s.g=1; s.g=.5/np.abs(s.get(ks[len(ks)//2],0)).max()
    def get(s,k,rr):
        f=s.m[k][rr%len(s.m[k])]
        if f not in s.c: s.c[f]=load(f)
        return s.c[f]
    def play(s,n,dur,vel=.6,att=.003,rel=.25,rr=0):
        k=min(s.m,key=lambda q:abs(q-n)+(.1 if q>n else 0)); a=s.get(k,rr); r=2**((n-k)/12); L=int((dur+rel)*SR); L=min(L,int((len(a)-2)/r)); q=np.arange(L)*r; o=np.stack([np.interp(q,np.arange(len(a)),a[:,c]) for c in (0,1)],1); t=np.arange(L)/SR; end=min(dur,L/SR-.02)
        env=np.minimum(1,t/max(att,1e-4))**1.3*np.where(t<end,1,np.exp(-(t-end)*4.6/rel)); env*=np.minimum(1,(L-np.arange(L))/960); pk=np.abs(a).max()+1e-9; return o*env[:,None]*(.5/pk*.6+s.g*.4)*vel
P_='Strings/'; W_='Woodwinds/'
ALL=dict(PZ=Inst(P_+'Violin Section/Pizz/*_v2_*.wav'),PA=Inst(P_+'Viola Section/pizz/*_v2_*.wav'),PC=Inst(P_+'Cello Section/pizzT/*_v2_*.wav'),PB=Inst(P_+'Solo Contrabass/Pizz/*_v1_*.wav'),
 SV=Inst(P_+'Violin Section/Spic/*_v2_*.wav'),SA=Inst(P_+'Viola Section/spic/*_v2_*.wav'),SC=Inst(P_+'Cello Section/spic/*_v2_*.wav'),SB=Inst(P_+'Solo Contrabass/Spic/*_v1_*.wav'),
 VN=Inst(P_+'Violin Section/susVib/*_v1.wav'),VA=Inst(P_+'Viola Section/susvib/*_v1_1.wav'),VC=Inst(P_+'Cello Section/susvib/*_v1_1.wav'),VCf=Inst(P_+'Cello Section/susvib/*_v3_1.wav'),CB=Inst(P_+'Solo Contrabass/SusVib/*_v1_rr1.wav'),
 CL=Inst(W_+'Clarinet/stac/*_v2_*.wav'),BN=Inst(W_+'Bassoon/stac/*_v2_*.wav'),FL=Inst(W_+'Flute/stac/*_v2_*.wav'),FLs=Inst(W_+'Flute/susvib/*_1.wav'),CLs=Inst(W_+'Clarinet/susLong/*_v2_*.wav'),
 HN=Inst('Brass/F Horn/stac/*_v2_*.wav'),HNs=Inst('Brass/F Horn/sus/*_v2_1.wav'),GL=Inst('Percussion/Glock/*.wav'),XY=Inst('Percussion/Xylo/*.wav'),MA=Inst('Percussion/Marimba/*.wav'),HP=Inst(P_+'Harp/*.wav',0),PN=Inst('Keys/Upright Piano/Player_dyn3_rr1_*.wav'),PS=Inst('Keys/Upright Piano/Player_dyn1_rr1_*.wav'))
