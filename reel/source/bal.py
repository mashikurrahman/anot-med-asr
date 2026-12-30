import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import welch
B=[(20,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)]
def rd(f): r,x=wavfile.read(f); return r,(x.astype(float)/(np.iinfo(x.dtype).max if x.dtype.kind=='i' else 1))
def bal(x,r):
    x=x.mean(1) if x.ndim>1 else x; f,p=welch(x,r,nperseg=8192); t=p[(f>20)&(f<16000)].sum(); return [10*np.log10(p[(f>=a)&(f<b)].sum()/t+1e-12) for a,b in B]
print(' '*18+' '.join('%6d'%a for a,_ in B)); r,x=rd('../ref2/a.wav')
for n,a,b in (('ref intro',0,3.5),('ref drop',4,14),('ref break',20,22),('ref full',23,33)): print('%-18s'%n+' '.join('%6.1f'%v for v in bal(x[int(a*r):int(b*r)],r)))
r,x=rd(sys.argv[1]); q=35/60
for n,a,b in (('mine intro',0,7.8),('mine A 8-20',8,20),('mine B 20-30',20,30),('mine break 30-38',30,38),('mine full 40-51',40,51),('mine montage',51,56),('mine name',56,62)): print('%-18s'%n+' '.join('%6.1f'%v for v in bal(x[int(a*q*r):int(b*q*r)],r)))
