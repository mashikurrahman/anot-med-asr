import sys,json,numpy as np,soundfile as sf
from scipy.signal import resample_poly,firwin2,fftconvolve,butter,sosfilt,sosfiltfilt
from spots import P,F
from lines import R
SR=48000; D='/tmp/claude-0/s/051638110813/scratchpad/kok/'
PICK={'meet':'meet_ok','bmeet':'meet_ok','name1':'name1_3_1.00','name2':'name2_0_1.03','name3':'name3_0_1.06','bname':'bname_0_1.10','with':'with_0_1.00','summ':'summ_2_0.97','enc':'enc_2_1.03','upd':'upd_1_1.10','mac':'mac_2_1.06','prt':'prt_2_1.00','drf':'drf_2_1.10'}
if len(sys.argv)>1: PICK.update(json.loads(sys.argv[1]))
env=lambda x,h=240:20*np.log10(np.sqrt(np.convolve(x**2,np.ones(h*2)/(h*2),'same'))+1e-7)
FL=firwin2(511,[0,2600,4000,7000,24000],10**(np.array([0,0,1.3,2.0,2.0])/20),fs=SR)   # the old mixes were about 2 dB brighter than the raw voice
def bp(x,a,b): return sosfiltfilt(butter(2,[a,b],'bandpass',fs=SR,output='sos'),x)
def brand(a):   # the brand film's own voice chain (score.py)
    a=sosfiltfilt(butter(2,75,'highpass',fs=SR,output='sos'),a); a=a+.22*bp(a,2600,7000); e=np.sqrt(sosfilt(butter(1,12,'lowpass',fs=SR,output='sos'),a*a).clip(1e-9)); return a*(np.maximum(e,.02)/.1).clip(.25,4)**-.28
def act(x): e=env(x); q=x[e>e.max()-20]; return 10*np.log10((q**2).mean())
def refine(m,s,t0,t1):
    e=env(m); i0,i1=int((t0-.12-s)*SR),int((t1+.05-s)*SR); mx=e[i0:i1].max(); a=np.flatnonzero(e[i0:i1]>mx-22)[0]+i0; return a/SR+s
from scipy.ndimage import maximum_filter1d,minimum_filter1d,uniform_filter1d
def limit(z,c):   # look-ahead peak limiter on the true (4x) peak, 3 ms attack, about 50 ms release
    u=np.abs(resample_poly(z,4,1,axis=0)).max(1); u=u[:len(u)//4*4].reshape(-1,4).max(1); u=np.r_[u,np.zeros(len(z)-len(u))]; g=np.minimum(1,c/np.maximum(u,1e-9))
    if g.min()>=1: return z
    g=minimum_filter1d(g,2*144+1); r=np.exp(-1/(.05*SR)); o=np.empty_like(g); v=1.
    for i,k in enumerate(g): v=k if k<v else 1-(1-v)*r; v=min(v,k); o[i]=v
    o=uniform_filter1d(o,145); return z*o[:,None]
X={}; log=[]
for n,(f,a,b,_) in enumerate(P):
    if f not in X: X[f],_sr=sf.read(D+('au/'+F[f]+'.wav' if f!='bf' else 'w/bf_mix.wav')); 
    x=X[f]; key=R[n][0]
    if n==25: key='name3'
    s=max(0,a-3.5); V=sum(np.load(D+'w/seg/'+m+'_%02d.npy'%n) for m in('UVR_MDXNET_KARA_2','UVR-MDX-NET-Inst_HQ_5'))/2; m=V.mean(1); t0=refine(m,s,R[n][1],R[n][2]); t1=R[n][2]
    y,_=sf.read(D+'w/take/'+PICK[key]+'.wav'); y=resample_poly(y,2,1); y=brand(y) if f=='bf' else fftconvolve(y,FL,'same')
    e=env(y); on=np.flatnonzero(e>e.max()-22)[0]; y=y[max(0,on-1200):]; lead=on-max(0,on-1200)
    e=env(y); y=y[:np.flatnonzero(e>e.max()-44)[-1]+480]; r=np.minimum(1,np.arange(len(y))/240)*np.minimum(1,np.arange(len(y))[::-1]/1200); y=y*r
    old=m[int((t0-s)*SR):int((t1-s)*SR)]; g=10**((act(old)-act(y))/20); 
    p=int(round(t0*SR))-lead; q=p+len(y)
    # remove the old words: from just before the onset until both old and new words are over, but never into the next word
    w0,w1=int((t0-.03)*SR),int((max(t1+.07,t0+(len(y)-lead)/SR))*SR); o=int(s*SR); e2=env(m); nx=np.flatnonzero(e2[int((t1+.06-s)*SR):]>e2.max()-24); nxt=(int((t1+.06-s)*SR)+nx[0]+o)/SR if len(nx) else 1e9
    w1=min(w1,int((nxt-.012)*SR),o+len(V)); W=np.zeros(len(V)); W[w0-o:w1-o]=1; k=np.hanning(961); W=np.convolve(W,k/k.sum(),'same')[:,None]
    x[o:o+len(V)]-=V*W; bed=x[max(0,w0-SR//2):w1+SR//2].copy(); sf.write(D+'w/chk/bed_%02d.wav'%n,bed,SR)
    y=y*g; pk0=20*np.log10(np.abs(y).max()); y=limit(y[:,None],10**(-2.6/20))[:,0]; x[p:q]+=y[:,None]; over=q/SR-nxt; z0,z1=max(0,p-4800),min(len(x),q+4800); x[z0:z1]=limit(x[z0:z1],10**(-1.35/20))
    log.append((n,f,key,round(t0,3),'old %.2f new %.2f'%(t1-t0,(len(y)-lead)/SR),'gain %.1f dB peak %.1f'%(20*np.log10(g),pk0),'next word in %.2f s'%(nxt-t0) if nxt<1e8 else 'then silence','OVERLAP %.2f'%over if over>.02 else 'ok')); print(*log[-1])
    json.dump
for f,x in X.items():
    pk=np.abs(resample_poly(x,4,1,axis=0)).max(); print(f,'true peak %.2f dB'%(20*np.log10(pk))); sf.write(D+'w/out/'+f+'.wav',x,SR,subtype='FLOAT')
json.dump([[l[0],l[1],l[2],l[3]] for l in log],open('log.json','w'))
