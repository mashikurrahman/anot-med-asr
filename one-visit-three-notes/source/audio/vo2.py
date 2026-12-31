import sys,json,numpy as np,soundfile as sf
import os; H=os.path.dirname(os.path.abspath(__file__)); W=H+'/../../../youtube/name-fix'; sys.path.insert(0,W)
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
        r=np.correlate(x,x,'full')[1199:]; lo,hi=sr//420,sr//75; j=lo+np.argmax(r[lo:hi]); 
        if r[j]>.45*r[0]: o.append(sr/j)
    return (int(np.percentile(o,10)),int(np.median(o)),int(np.percentile(o,90))) if o else None
def hear(a): r=asr.run(np.repeat(np.r_[np.zeros(4800),a,np.zeros(9600)].astype(np.float32),2),48000); return r.text,' '.join('%s@%.2f'%(x,b-.2+.13) for x,b in zip(r.tokens,r.timestamps))
if __name__=='__main__':
    L=[]
    for v in ('am_puck','af_bella','am_fenrir'):
        L+=[(f'sn_{v}_0',"Ah... ah... choo!",v,1.0),(f'sn_{v}_1',"Aaah... aaah... CHOO!",v,.9),(f'sn_{v}_2',"Achoo!",v,.9),(f'p1_{v}',"Two weeks of this. And itchy eyes.",v,1.12),(f'p2_{v}',"No.",v,1.0)]
    for v in ('am_michael','bf_emma','af_kore'):
        L+=[(f'd0_{v}',"Bless you.",v,1.05),(f'd1_{v}',"Any fever?",v,1.08),(f'd2_{v}',"Seasonal allergies. Let's start cetirizine. Ten milligrams, once a day.",v,1.12)]
    L+=[('n1',"One visit.",'af_heart',1.0),('n2',"Three doctors.",'af_heart',1.0),('n3',"Three ways to write it down.",'af_heart',1.05),('a1',"Doctor one keeps it short.",'af_heart',1.08),('a2',"Doctor two likes full sentences,",'af_heart',.95),('a2b',"start to finish.",'af_heart',.92),('a3',"Doctor three?",'af_heart',1.05),('a3b',"Plan first.",'af_heart',1.05),('a3c',"Always.",'af_heart',1.0),
    ('s1',"Choose a template.",'af_heart',1.05),('s2',"Add your instructions.",'af_heart',1.05),('s3',"And your next note follows them.",'af_heart',1.05),('y',"Every note sounds like you.",'af_heart',1.0),('r1',"You review.",'af_heart',1.0),('r2',"You sign.",'af_heart',1.0),('e1',"@ANOT Health.",'af_heart',.95),('e2',"Book a demo today.",'af_heart',1.0)]
    D={}
    for i,t,v,sp in L:
        a,ph=say(t,'ˈænˌoʊt',sp,v); a=trim(a); sf.write(O+i+'.wav',resample_poly(a,2,1).astype(np.float32),48000); D[i]=dict(t=t,v=v,d=round(len(a)/24000,3)); h=hear(a); print(i.ljust(14),D[i]['d'],f0(a),'|',h[0],'|',h[1] if i[:2] in('sn','d2','p1') else '',ph if i[:2]=='sn' else '')
    json.dump(D,open(O+'d2.json','w'))
