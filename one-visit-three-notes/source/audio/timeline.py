# places every voice line on the 100 bpm grid, and writes the voice track, word times and envelope for the picture
from vo2 import *
from scipy.signal import resample_poly
B=.6; R=48000; T=48.0; V=np.zeros((int(T*R),2)); rd=lambda n:sf.read(O+n+'.wav')[0]
s=rd('sn_af_bella_0'); e=20*np.log10(np.convolve(np.abs(s),np.ones(960)/960,'same')+1e-6); on=e>e.max()-26; ch=np.flatnonzero(np.diff(on.astype(int))); print('sneeze parts at',[round(c/R,3) for c in ch])
C=[ # name, start s, text words, pan
 ('d0_am_michael',2.13,'Bless you.'),('p1_af_bella',3.0,'Two weeks of this. And itchy eyes.'),('d1_am_michael',4.95,'Any fever?'),('p2_af_bella',5.88,'No.'),('d3',6.6,'Seasonal allergies.'),('d4',7.92,'Cetirizine, ten milligrams, once a day.'),
 ('n1',10.8,'One visit.'),('n2',12.0,'Three doctors.'),('n3',13.2,'Three ways to write it down.'),('a1',15.66,'Doctor one keeps it short.'),('a2',20.55,'Doctor two likes full sentences,'),('a2b',25.8,'start to finish.'),('a3',27.68,'Doctor three?'),('a3b',29.05,'Plan first.'),('a3c',30.66,'Always.'),
 ('s1',32.55,'Choose a template.'),('s2',33.95,'Add your instructions.'),('s3',35.5,'And your next note follows them.'),('y',38.5,'Every note sounds like you.'),('r1',40.95,'You review.'),('r2',42.15,'You sign.'),('e1',43.45,'@Anot Health.'),('e2',44.75,'Book a demo today.')]
Z=[]
if __name__=='__main__':
    a=[c for c in ch]; seg=[(a[i],a[i+1]) for i in range(0,len(a)-1,2)]; print('parts',[(round(x/R,2),round(y/R,2)) for x,y in seg])
    W={}; 
    for n,t,tx in C:
        x=rd(n); r=asr.run(np.r_[np.zeros(9600),x,np.zeros(19200)].astype(np.float32),R); ws=[]
        for tok,b in zip(r.tokens,r.timestamps):
            if tok.startswith(' '): ws.append([tok.strip(),b-.2+.13])
            else: 
                if ws: ws[-1][0]+=tok
        n0=len(tx.split()); Z.append(dict(id=n,t=t,d=round(len(x)/R,3),text=tx.replace('@',''),w=[round(max(0,b),2) for _,b in ws])); print(n,t,round(t+len(x)/R,2),len(ws),n0,ws)
    json.dump(Z,open(H+'/lines.json','w'),indent=0)
