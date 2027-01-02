import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); W=os.environ.get('NAMEFIX','/home/user/anot-med-asr/youtube/name-fix'); sys.path[:0]=[W]
import numpy as np, soundfile as sf
from pron import say,k
import asr
from scipy.signal import resample_poly
O=H+'/vo/'
def trim(a,d=42):
    e=20*np.log10(np.sqrt(np.convolve(a**2,np.ones(240)/240,'same'))+1e-7); on=np.flatnonzero(e>e.max()-d); return a[max(0,on[0]-200):on[-1]+600]
def f0(a,sr=24000):
    o=[]
    for i in range(0,len(a)-1200,240):
        x=a[i:i+1200]*np.hanning(1200)
        if np.sqrt((x**2).mean())<.01: continue
        r=np.correlate(x,x,'full')[1199:]; lo,hi=sr//420,sr//75; j=lo+np.argmax(r[lo:hi])
        if r[j]>.45*r[0]: o.append(sr/j)
    return (int(np.percentile(o,10)),int(np.median(o)),int(np.percentile(o,90))) if o else None
def hear(a): r=asr.run(np.repeat(np.r_[np.zeros(4800),a,np.zeros(9600)].astype(np.float32),2),48000); return r.text,' '.join('%s@%.2f'%(x,b-.2+.13) for x,b in zip(r.tokens,r.timestamps))
if __name__=='__main__':
    L=[]
    for v in ('bf_emma','bf_isabella','af_kore','am_michael'): L+=[(f'nx_{v}',"Next, please.",v,1.0),(f'nx2_{v}',"Next, please!",v,1.15),(f'n1_{v}',"Next!",v,1.1),(f'hb_{v}',"That's the heartbeat.",v,.92)]
    for v in ('am_puck','bm_george','af_bella','am_fenrir'): L+=[(f'nx2_{v}',"Next, please!",v,1.1),(f'n1_{v}',"Next!",v,1.1)]
    for v in ('af_bella','af_sky','af_nicole'): L+=[(f'an_{v}',"Is that...?",v,.9),(f'hic_{v}',"Hic!",v,1.2)]
    L+=[('v1',"Every clinic day has a beat.",'af_heart',1.02),('v2',"In here, take your time.",'af_heart',.9),('v3',"And in between?",'af_heart',1.0),('v4',"Sign.",'af_heart',.95),('v5',"Copy and Next.",'af_heart',.95),('v6',"One tap copies the note, and opens the next patient.",'af_heart',1.05),('v7',"Copy and Next keeps it going.",'af_heart',1.03)]
    D={}
    for i,t,v,sp in L:
        a,ph=say(t,'ˈænˌoʊt',sp,v); a=trim(a); sf.write(O+i+'.wav',resample_poly(a,2,1).astype(np.float32),48000); D[i]=dict(t=t,v=v,d=round(len(a)/24000,3)); h=hear(a); print(i.ljust(16),D[i]['d'],f0(a),'|',h[0],'|',h[1] if i[0]=='v' or i[:2] in('nx','hb','an') else '',flush=True)
    json.dump(D,open(O+'d.json','w'))
