# mean critic, by numbers: python crit.py <preview file>
import subprocess as sp,sys,numpy as np,soundfile as sf
f=sys.argv[1]; w,h=(180,320) if '_v' in f else (320,180); raw=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,h,w).astype(np.int16); n=len(raw); print('frames',n)
d=np.abs(np.diff(raw,axis=0)); mv=(d>12).mean((1,2))*100; z=d.max((1,2))<=3; runs=[]; i=0
while i<len(z):
    if z[i]:
        j=i
        while j<len(z) and z[j]: j+=1
        if j-i>=18: runs.append((round(i/30,1),round((j-i)/60,2)))
        i=j
    else: i+=1
print('still stretches (beat, seconds):',runs); b=raw.mean((1,2)); cut=np.where(np.abs(np.diff(b))>30)[0]+1; print('big flips at beats',[round(c/30,2) for c in cut])
print('motion per beat:',' '.join('%d:%.1f'%(k,mv[k*30:(k+1)*30].mean()) for k in range(n//30)))
