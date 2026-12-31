"""Score, sound design and mix for "One visit, three notes". 100 bpm, C major. Times are in beats.
The tune is three notes, E G C: the sneeze (ah, ah, CHOO). Doctor one plucks it, doctor two bows it slowly, doctor three plays it backwards."""
from inst import *
import json, sys
H=os.path.dirname(os.path.abspath(__file__)); B=.6; TT=49.2; NN=int(TT*SR); rng=np.random.default_rng(11); globals().update(ALL)
class Bus:
    def __init__(s): s.b=np.zeros((NN+SR*5,2))
    def add(s,b,x,g=1.,pan=0.,sec=False):
        i=int(round((b if sec else b*B)*SR)); x=x if x.ndim>1 else np.stack([x,x],1)
        if i<0: x=x[-i:]; i=0
        x=x[:len(s.b)-i]; s.b[i:i+len(x)]+=x*g*np.array([np.sin((1-pan)*np.pi/4),np.sin((1+pan)*np.pi/4)])*1.4142
M,R,D=Bus(),Bus(),Bus()   # music, kit, effects
hum=lambda a:rng.normal(0,a)
def nt(I,b,n,d=.2,v=.5,pan=0.,rr=None,att=.003,rel=.25,bus=None): n=N(n) if isinstance(n,str) else n; n=n+.32 if I is CL else n; (bus or M).add(b+hum(.004),I.play(n,d*B,v*(1+hum(.05)),att,rel,rng.integers(9) if rr is None else rr),1,pan)
def ch(I,b,ns,d=.2,v=.4,pan=0.,**k): [nt(I,b,n,d,v,pan+.12*(i-1),**k) for i,n in enumerate(ns.split())]
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo/(SR/2),min(.99,hi/(SR/2))],'band',output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
def env(n,d,a=.002): t=np.arange(int(n*SR))/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def nz(L): return rng.normal(0,1,int(L*SR))
def boom(f0,f1,d,L=1.2,click=.0): t=np.arange(int(L*SR))/SR; f=f1+(f0-f1)*np.exp(-t/(d*.25)); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(L,d)+click*lp(nz(L),900)*env(L,.012)
def whoosh(L,v=1.,f0=300,f1=3800,peak=.75):
    n=int(L*SR); t=np.linspace(0,1,n); x=rng.normal(0,1,n); o=np.zeros(n); K=16; w=n//K
    for i in range(K+1):
        c=i*w; f=f0*(f1/f0)**min(i/K/peak,1); q=slice(max(0,c-w),min(n,c+w)); y=bp(x[q],f*.55,f*1.7); o[q]+=y*np.clip(1-np.abs(np.arange(q.start,q.stop)-c)/w,0,1)
    return o*np.where(t<peak,(t/peak)**2.2,np.maximum(0,1-(t-peak)/(1-peak))**1.6)*v
def zip_(L,f0,f1,v=.3): t=np.arange(int(L*SR))/SR; f=f0*(f1/f0)**(t/L); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.minimum(1,t/L))**.6*v
def pop(f=520,v=.4): t=np.arange(int(.09*SR))/SR; return np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t/.012)))/SR)*env(.09,.022)*v
def tick(v=.3): return bp(nz(.03),2500,9000)*env(.03,.004,.0005)*v
def scratch(a,b,v,rate=6.):   # pen on paper, times in beats
    L=(b-a)*B; n=int(L*SR); t=np.arange(n)/SR; s=np.abs(np.sin(np.pi*np.cumsum(rate+2*np.sin(t*9))/SR)); return bp(rng.normal(0,1,n),1700,6800)*(.18+.82*s**1.5)*np.minimum(1,np.minimum(t/.02,np.maximum(0,L-t)/.04))*v
def smp(p,i=0): f=sorted(glob.glob(V+'Percussion/'+p)); a=load(f[i%len(f)]); return a/np.abs(a).max()
def slap(v=1.,w=1.): return (bp(nz(.32),500,5200)*env(.32,.022*w,.001)*1.1+bp(nz(.32),1800,9000)*env(.32,.07*w,.003)*.3+boom(170,95,.03,.32)*.55)*v
snap=lambda v:(bp(nz(.12),1500,5200)*env(.12,.012,.0004)+.5*bp(nz(.12),900,2400)*env(.12,.03,.001))*v
kick=boom(105,46,.10,.45,.3)
def tutti(b,root,chord,v=1.,cy=True): nt(PN,b,root+'1',2,.7*v); nt(PN,b,root+'2',2,.6*v); nt(SB,b,root+'2',.3,.7*v); nt(SC,b,root+'2',.3,.8*v); ch(SA,b,chord,.3,.5*v,.2); ch(SV,b,' '.join(c[:-1]+str(int(c[-1])+1) for c in chord.split()),.3,.5*v,-.25); ch(HN,b,chord,.3,.34*v,.15); D.add(b,smp('Timpani/Timpani2_Hit_v4*'),.30*v); D.add(b,boom(98,40,.2,1.2,.6),.6*v); cy and D.add(b,smp('cymbal-crash1_mf*'),.20*v)
def oom(b,root,c,v=1.): nt(PB,b,root+'2',.8,.62*v); nt(PC,b,root+'3',.4,.30*v,.1); ch(PA,b+1,c,.3,.30*v,.25)                         # bass, then chord: two beats
def groove(a,z,v=1.,full=True):
    b=a
    while b<z-1e-6:
        k=round((b-a)*4)
        if k%8==0: R.add(b,kick,.50*v)
        if k%8==6 and full: R.add(b,kick,.26*v)
        if k%8==4: R.add(b,snap(.50*v),1,.1); full and R.add(b,smp('Tamb1-Hit_v1*',k//8),.07*v,-.3)
        if k%2==0 or full: R.add(b+hum(.003),bp(nz(.05),5200,12500)*env(.05,.010),(.11 if k%4==2 else .06)*v,.35)
        b+=.25
# ---- the sneeze (0-3.6): the three notes, then everything stops
nt(PZ,.12,'E4',.6,.8); nt(MA,.12,'E4',.6,.35); nt(CL,.12,'E4',.25,.3); nt(PZ,1.02,'G4',.6,.9); nt(MA,1.02,'G4',.6,.4); nt(CL,1.02,'G4',.25,.35)
for n in ('E4','G4','B4'): nt(VN,.55,n,1.42,.30,-.2,att=.75,rel=.02)
D.add(.45,smp('susCymb1-cresc-Short*'),.0); D.add(.35,whoosh(.98,.26,240,3600,.97))
tutti(2,'C','E4 G4 C5',1.25); D.add(1.98,bp(nz(.5),900,9500)*env(.5,.085,.004),.62); D.add(2,whoosh(1.0,.42,4200,500,.05)); D.add(2,boom(120,34,.32,1.6,.8),.75)
nt(GL,2.05,'C6',2,.18,.3); D.add(3.12,whoosh(.33,.42,2600,260,.8)); D.add(3.12,zip_(.30,1300,150,.20)); D.add(3.62,pop(240,.55))
# ---- the visit (3.6-18): almost nothing, so the voices lead. pizzicato bass and a soft tick
for b,r,c in ((5,'C','E4 G4 C5'),(7,'A','E4 A4 C5'),(9,'F','F4 A4 C5'),(11,'D','F4 A4 D5'),(13,'G','F4 G4 B4'),(15,'G','F4 G4 D5')): oom(b,r,c,.72)
for k in range(5*2,17*2): R.add(k/2,bp(nz(.05),5200,12500)*env(.05,.009),.07 if k%2 else .04,.35)
for b,n in ((8.0,'E5'),(8.25,'G5'),(9.55,'A5'),(10.6,'C5'),(12.85,'D5'),(13.1,'F5')): nt(CL,b,n,.18,.24,.35)
for i in range(4): nt(PZ,16.5+i*.375,['G4','B4','D5','F5'][i],.3,.35+.08*i,-.2)
D.add(16.75,whoosh(.72,.22,300,3200,.8)); [nt(I,16.6,n,1.35,.2,att=.7,rel=.05) for I,n in ((VA,'F4'),(VA,'B3'),(VN,'D5'))]
# ---- one visit, three doctors, three ways (18-26)
groove(18,25,.92); [oom(b,r,c) for b,r,c in ((18,'C','E4 G4 C5'),(20,'A','E4 A4 C5'),(22,'F','F4 A4 C5'),(24,'G','F4 G4 B4'))]
nt(GL,18,'E6',1,.20,.3); nt(PZ,18,'E5',.5,.6,-.2); nt(PZ,18.5,'G5',.5,.55,-.2); nt(PZ,19,'C6',.5,.6,-.2); [nt(PA,19+i*.25,n,.2,.3,.2) for i,n in enumerate(('G4','E4','C4'))]
D.add(19.3,whoosh(.42,.24,2400,300,.8)); D.add(19.95,pop(260,.35)); D.add(20.05,scratch(20.05,21.9,.13,9))
for b,I,n in ((20.80,PZ,'E5'),(21.03,CL,'G5'),(21.28,BN,'C5')): nt(I,b,n,.3,.7); nt(XY,b,n,.3,.22); D.add(b,pop(620,.20))
for i in range(4): nt(PZ,22.5+i*.25,['E5','E5','G5','E5'][i],.12,.5,-.5); D.add(22.5+i*.25,tick(.4),1,-.5)
nt(FLs,22.62,'G5',.62,.22,0,att=.08); nt(FLs,23.24,'A5',.5,.22,0,att=.08); nt(FLs,23.72,'C6',.75,.24,0,att=.08,rel=.4); D.add(22.6,scratch(22.6,24.35,.09,7))
for i,n in enumerate(('C4','G3','E3')): nt(BN,23.2+i*.22,n,.18,.55,.5); D.add(23.2+i*.22,slap(.20,.5),1,.5)
D.add(23.98,zip_(.17,300,900,.10),1,.5); nt(XY,24.33,'C6',.3,.28,.5); nt(GL,24.33,'C7',1,.12,.5)
D.add(24.6,whoosh(.83,.46,220,5200,.96)); [R.add(25+i/8,snap(.12+.045*i),1,.1) for i in range(8)]; [nt(SV,25+i*.25,n,.12,.5+.12*i,-.2) for i,n in enumerate(('G4','A4','B4','D5'))]; [nt(SC,25+i*.25,'G2',.12,.45+.12*i,.1) for i in range(4)]; [nt(I,24.7,n,1.24,.42,p,att=.8,rel=.04) for I,n,p in ((VA,'F4',.2),(VN,'B4',-.2),(VN,'G5',-.3))]
# ---- doctor one (26-34): everything short
tutti(26,'C','E4 G4 C5',.95); 
for b,r in ((26.5,'C'),(27,'G'),(27.55,'C'),(28.25,'G')): nt(PB,b,r+'2',.25,.6); nt(PC,b,r+'3',.2,.35)
for b,c in ((27.55,'E4 G4 C5'),(28.25,'F4 G4 B4')): ch(SA,b,c,.1,.42,.2); ch(PZ,b,c.replace('4','5').replace('C5','C6') if b<28 else 'F5 G5 B5',.1,.32,-.2); R.add(b,snap(.5))
for i,(b,m,c,r) in enumerate(((29,'E5','E4 G4 C5','C'),(29.5,'G5','D4 G4 B4','G'),(30,'C6','E4 A4 C5','A'),(30.5,'G5','F4 A4 C5','F'),(31,'E6','E4 G4 C5','C'))):
    nt(PZ,b,m,.15,.85,-.2); nt(XY,b,m,.15,.34,.1); ch(SA,b,c,.1,.40,.2); ch(SV,b,c.replace('4','5') if '5' not in c else c,.1,.28,-.3); nt(SC,b,r+'3',.1,.6); nt(PB,b,r+'2',.2,.7); R.add(b,kick,.55); R.add(b,snap(.48)); D.add(b,slap(.30,.5),1,.2)
nt(GL,31,'C7',.8,.12,.2); D.add(31,smp('Claves1_Hit_v2*'),.16)
for i,b in enumerate((31.75,32.25,32.5,33,33.5)): D.add(b,smp('Claves1_Hit_v1*',i),[.20,.22,.13,.22,.24][i],-.45); D.add(b,tick(.4),1,-.45)
nt(PB,32,'C2',.3,.45); nt(PB,33,'G2',.3,.45); nt(PZ,33.5,'C4',.3,.5)
D.add(33.4,whoosh(.36,.34,2600,260,.8)); D.add(33.98,pop(220,.4))
# ---- doctor two (34-46): a slow waltz, one long line
for b,r,c in ((34,'C2','G3 E4 B4'),(37,'A2','E3 C4 G4'),(40,'F2','F3 C4 E4'),(41.5,'D2','A3 D4 F4'),(43,'G2','G3 C4 D4'),(44.5,'G2','G3 B3 F4')):
    d=(1.55 if b in(40,41.5,43,44.5) else 3.05); nt(CB,b,r,d,.40,att=.12,rel=.5); nt(VC,b,r[0]+'3' if r!='C2' else 'C3',d,.26,.2,att=.15,rel=.5); [nt(VA,b,n,d,.17,.25,att=.22,rel=.5) for n in c.split()]
for b,ns in ((34,'C3 G3 E4 G4 B4 E5'),(37,'A2 E3 C4 E4 G4 C5'),(40,'F3 C4 E4'),(41.5,'D3 A3 F4'),(43,'G2 D4 G4'),(44.5,'G3 B3 F4')): [nt(HP,b+i*.5,n,1.6,.30,.35,rel=.8) for i,n in enumerate(ns.split())]
for b,n,d in ((34,'E4',2),(36,'G4',1),(37,'C5',2.5),(39.5,'B4',.5),(40,'A4',1.5),(41.5,'C5',.75),(42.25,'E5',.75),(43,'D5',1.9),(44.9,'B4',.85)): nt(VCf,b,n,d*1.04,.46,.1,att=.10,rel=.35); nt(VN,b,N(n)+12,d*1.04,.13+.07*(b>=40),-.3,att=.16,rel=.4); b>=40 and nt(FLs,b,N(n)+12,d,.12,.2,att=.1,rel=.3)
D.add(34.1,scratch(34.1,35.5,.06,5)); D.add(36.7,scratch(36.7,43.4,.045,6)); nt(GL,43.5,'G6',1.5,.10,.3)
D.add(45.45,whoosh(.36,.32,2600,260,.8)); D.add(45.99,pop(220,.4))
# ---- doctor three (46-54): the tune backwards, on tiptoe
for i,(b,n) in enumerate(((46,'C4'),(46.5,'G3'),(47,'E3'))): nt(BN,b,n,.2,.8,.3); nt(PC,b,N(n)-12,.3,.5,.1); nt(PB,b,['C2','G2','E2'][i],.3,.5)
nt(BN,47.35,'D#3',.12,.5,.3); D.add(46,scratch(46,47.2,.10,8))
for i,(b,n) in enumerate(((47.92,'C3'),(48.17,'G2'),(48.42,'E2'))): nt(SC,b,n,.14,.9); nt(SB,b,n,.14,.7); nt(PN,b,N(n)-(12 if i==0 else 0),.3,.6); D.add(b,slap(.55,1.2),1,(-.5,.5,-.5)[i]); D.add(b,boom(130,52,.08,.5,.5),.55); D.add(b-.22,whoosh(.15,.25,700,3500,.8))
for b,n in ((48.95,'E3'),(49.2,'F3'),(49.45,'G3')): nt(PC,b,n,.14,.45,.1); nt(BN,b,n,.12,.4,.3)
D.add(49.32,zip_(.18,420,190,.16)); D.add(49.6,whoosh(.25,.55,350,4800,.92)); D.add(49.62,zip_(.23,220,1250,.18)); tutti(50,'C','E4 G4 C5',1.15); nt(XY,50,'C6',.4,.4); nt(GL,50,'C7',1.4,.18)
D.add(50.16,slap(.30,.9)); D.add(50.30,slap(.20,.9)); nt(PB,51,'C2',.3,.5); nt(BN,51,'C3',.15,.45,.3); D.add(51.42,whoosh(.38,.32,3200,500,.35))
for i,n in enumerate(('C5','D5','E5','F5','G5','A5','B5','C6')):
    b=52.08+.2*i; p=(-.6,.5,0,.5,-.5,.6,-.6,0)[i]; nt(XY,b,n,.12,.44,p); nt(PZ,b,n,.12,.7,p); nt(SV,b,n,.08,.3,p); D.add(b,slap(.26+.02*i,.5),1,p); D.add(b-.16,zip_(.09,300+60*i,800+120*i,.05),1,p); i%2==0 and (R.add(b,kick,.5),nt(SC,b,['C3','E3','G3','C4'][i//2],.1,.55))
D.add(53.5,whoosh(.36,.42,400,4200,.85))
# ---- templates (54-64): the band together
groove(54,63.4,.95); 
for b,r,c in ((54,'C','E4 G4 C5'),(56,'A','E4 A4 C5'),(58,'F','F4 A4 C5'),(60,'C','E4 G4 C5'),(62,'G','F4 G4 B4')): oom(b,r,c,.95); [nt(I,b,n,2.05,v,p,att=.12,rel=.3) for I,n,v,p in ((VA,c.split()[0],.13,.2),(VA,c.split()[1],.13,.2),(VN,c.split()[2],.12,-.25),(VC,r+'3',.16,.1))]
for i in range(3): D.add(53.78+i*.16,whoosh(.4,.16,500,3000,.6),1,(-.5,0,.5)[i])
for b,n,p in ((55.05,'E6',-.5),(55.4,'G6',0),(55.75,'C7',.5)): nt(GL,b,n,1,.26,p); nt(MA,b,N(n)-12,.4,.35,p); D.add(b,pop(700,.18),1,p)
D.add(56.3,whoosh(.5,.18,400,2400,.6)); [D.add(56.75+i*.029*1.0+hum(.006),tick(.34),1,-.35+i*.011) for i in range(66)]; D.add(58.8,whoosh(.45,.16,2400,500,.5))
D.add(58.75,pop(520,.35),1,.5); D.add(58.6,scratch(58.6,60,.10,8)); [nt(MA,58.6+i*.25,n,.2,.24+.02*i,-.6+i*.2) for i,n in enumerate(('C5','E5','G5','C6','E6','G6'))]
for i,(n,p) in enumerate((('E5',-.5),('G5',0),('C6',.5))): nt(VN,60+i*.22,n,1.55,.26,p,att=.10,rel=.5); nt(GL,61.45+i*.22,N(n)+12,1.2,.20,p); D.add(60+i*.22,scratch(0,1.45,.10,10),1,p); nt(PZ,61.45+i*.22,n,.3,.5,p)
for i,n in enumerate(('G4','A4','B4','D5','F5','G5','B5','D6')): nt(SV,63+i*.125,n,.08,.22+.04*i,-.2)
D.add(63.38,whoosh(.38,.60,300,4600,.96)); [nt(I,62.15,n,1.8,v,p,att=.95,rel=.04) for I,n,v,p in ((VC,'G3',.62,.1),(VA,'B4',.50,.2),(VA,'F4',.42,.2),(VN,'D5',.55,-.2),(VN,'G5',.50,-.3),(HNs,'G3',.5,.2))]; [R.add(62.5+i/8,snap(.10+.050*i),1,.1) for i in range(12)]; [nt(PC,62.5+i*.25,'G2',.12,.35+.08*i) for i in range(6)]; [nt(HP,63+i/12,n,.8,.34+.02*i,.2,rel=.5) for i,n in enumerate(('G3','B3','D4','F4','G4','B4','D5','F5','G5','B5','D6'))]
# ---- every note sounds like you (64-68)
tutti(64,'F','F4 A4 C5',.75); groove(64,67.5,1.); [oom(b,r,c) for b,r,c in ((64,'F','F4 A4 C5'),(65,'G','G4 B4 D5'))]; [nt(I,64,n,1.95,v*.7,p,att=.05,rel=.2) for I,n,v,p in ((VC,'F3',.2,.1),(VA,'A4',.16,.2),(VN,'C5',.18,-.2),(VN,'F5',.16,-.3),(HNs,'C4',.16,.2))]
for b,n,c,r in ((66.15,'E6','E4 A4 C5','A'),(66.6,'G6','D4 G4 B4','G'),(67.05,'C7','E4 G4 C5','C')): nt(XY,b,N(n)-12,.3,.36); nt(GL,b,n,1.4,.2); ch(SA,b,c,.14,.5,.2); ch(SV,b,c.replace('4','5') if '5' not in c else c,.14,.4,-.25); ch(HN,b,c,.2,.42,.15); nt(SC,b,r+'3',.14,.7); nt(PB,b,r+'2',.4,.7); nt(PN,b,r+'2',.6,.5); R.add(b,kick,.6); D.add(b,slap(.34,.9)); 
D.add(67.42,whoosh(.36,.34,2600,260,.8)); D.add(67.99,pop(220,.4))
# ---- you review, you sign (68-72)
for b,r,c in ((68,'F2','A3 C4 F4'),(70,'G2','B3 D4 F4')): nt(CB,b,r,2.05,.32,att=.1,rel=.4); nt(VC,b,r[0]+'3',2.05,.2,att=.15,rel=.4); [nt(VA,b,n,2.05,.15,.2,att=.2,rel=.4) for n in c.split()]; [nt(HP,b+i*.5,n,1.2,.28,.3,rel=.7) for i,n in enumerate([r]+c.split())]
[R.add(68+k/2,bp(nz(.05),5200,12500)*env(.05,.009),.06 if k%2 else .035,.35) for k in range(7)]; [D.add(68.15+i*.13,whoosh(.75,.07,900,3200,.5),1,p) for i,p in enumerate((-.5,0,.5))]; D.add(69.5,whoosh(.45,.16,500,2600,.5))
for i,(p,r8) in enumerate(((-.55,13),(0,6),(.55,9))): D.add(70.42+i*.12,scratch(0,1.0,.24,r8),1,p); b=71.44+i*.14; nt(HP,b,['E5','G5','C6'][i],1.4,.5,p,rel=.8); nt(GL,b,['E6','G6','C7'][i],1.2,.16,p); D.add(b,tick(.5),1,p)
D.add(71.8,whoosh(.5,.26,600,3600,.7)); D.add(72,scratch(72,73,.08,7)); [nt(SV,72+i*.125,n,.08,.16+.05*i,-.2) for i,n in enumerate(('G4','A4','B4','C5','D5','E5','F5','G5'))]; [nt(I,72,n,.98,.3,att=.5,rel=.05) for I,n in ((VA,'B4'),(VN,'D5'),(VN,'G5'),(VC,'G3'))]; D.add(72.1,smp('susCymb1-cresc-Short*'),.0)
# ---- the name (73-82): all three notes at once
tutti(73,'C','E4 G4 C5',1.1); [nt(I,73,n,3.2,v*.72,p,att=.03,rel=1.3) for I,n,v,p in ((CB,'C2',.4,0),(VC,'C3',.26,.1),(VC,'G3',.22,.1),(VA,'E4',.2,.2),(VA,'G4',.2,.2),(VN,'C5',.2,-.2),(VN,'E5',.2,-.3),(VN,'G5',.18,-.3),(HNs,'E4',.2,.2),(HNs,'G3',.2,.2),(FLs,'C6',.12,.2))]; [nt(GL,73+i*.125,n,2,.22,.2) for i,n in enumerate(('E6','G6','C7'))]; [nt(HP,73+i*.125,n,2.4,.36,.2,rel=1) for i,n in enumerate(('C3','G3','C4','E4','G4','C5','E5','G5','C6'))]
groove(75,77.9,.7,False); [oom(b,r,c,.75) for b,r,c in ((75,'F','F4 A4 C5'),(77,'G','F4 G4 B4'))]; nt(PZ,75.12,'E5',.3,.0); D.add(76.7,pop(620,.30)); nt(MA,76.7,'C6',.4,.3)
# one last sneeze, answered
D.add(77.98,bp(nz(.35),1400,9000)*env(.35,.06,.003),.26,-.55); nt(XY,78,'C5',.2,.3,-.4); nt(PB,78,'C2',.4,.6); D.add(78,whoosh(.55,.18,3800,600,.06),1,-.2); R.add(78,kick,.4)
for i,(I,n) in enumerate(((PZ,'E5'),(CL,'G5'),(BN,'C4'))): nt(I,80.25+i*.25,n,.25,.62,(-.4,0,.4)[i])
nt(PC,80.75,'C3',.6,.5); nt(PB,80.75,'C2',.8,.6); nt(GL,80.75,'C7',1.2,.14)
# ================= voices =================
Z=json.load(open(H+'/lines.json')); import pyloudnorm as pyln; mt=pyln.Meter(SR); VB,TB=Bus(),Bus(); PAN={'d0_am_michael':.28,'p1_af_bella':-.28,'d1_am_michael':.28,'p2_af_bella':-.28,'d3':.28,'d4':.28}
rd=lambda f:sf.read(f'{H}/vo/{f}.wav')[0]
def voice(a,lufs): a=hp(a,75); a=a+.22*bp(a,2600,7000); e=np.sqrt(lp(a*a,12,1).clip(1e-9)); a=a*(np.maximum(e,.02)/.1).clip(.25,4)**-.28; q=np.tile(a,int(np.ceil(2*SR/len(a)))) if len(a)<2*SR else a; return a*10**((lufs-mt.integrated_loudness(q))/20)
spans=[]
for z in Z: p=PAN.get(z['id'],0); a=voice(rd(z['id']),-17.5 if not p else -17.8); (TB if p else VB).add(z['t'],a,1,p,True); spans.append((z['t'],z['t']+len(a)/SR,z['id']))
sn=rd('sn_af_bella_0'); k=lambda a,b:sn[int(a*SR):int(b*SR)]*np.minimum(1,np.minimum(np.arange(int(b*SR)-int(a*SR))/200,(int(b*SR)-int(a*SR)-np.arange(int(b*SR)-int(a*SR)))/900))
ch_=voice(k(.86,1.35),-13.5); TB.add(.05,voice(k(0,.42),-18),1,-.1,True); TB.add(.60,voice(k(.5,.84),-16.5),1,-.1,True); TB.add(1.14,ch_,1,0,True); TB.add(46.74,voice(k(.86,1.35),-18.5),1,-.45,True); bl=voice(rd('d0_am_michael'),-18); TB.add(47.3,bl,1,.45,True)
spans+=[(.05,1.65,'sneeze'),(46.74,47.2,'choo2'),(47.3,47.3+len(bl)/SR,'bless2')]; json.dump(sorted(spans),open(H+'/spans.json','w'))
def reverb(x,rt=2.,pre=.02,bright=6500,seed=1):
    r=np.random.default_rng(seed); L=int(rt*1.3*SR); t=np.arange(L)/SR; ir=r.normal(0,1,(L,2))*(np.exp(-6.9*t/rt)*np.minimum(1,t/.012))[:,None]; ir=hp(lp(ir,bright,1),180,1); ir/=np.sqrt((ir**2).sum(0)); ir=np.r_[np.zeros((int(pre*SR),2)),ir]; return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in (0,1)],1)
t=np.arange(len(M.b))/SR/B; wet=np.interp(t,[0,25.9,26,33.9,34,45.9,46,63.9,64,67.9,68,82],[.24,.24,.07,.07,.44,.44,.18,.20,.26,.26,.40,.40])[:,None]; lev=np.interp(t,[0,3,5,17,18,25,26,34,34.5,45,46,54,64,68,68.5,72,73,82],[1.2,1.2,1.35,1.35,1.0,1.0,1.0,1.0,1.12,1.30,1.05,.95,.88,.95,1.2,1.2,1.0,.95])[:,None]
mus=M.b*lev; mus=mus+.55*lp(mus,125); mus=mus+reverb(mus*wet,1.9,.02,6200,1); fx=D.b+.14*reverb(D.b,1.3,.012,5600,2); R.b=R.b+.5*lp(R.b,125); kit=R.b+.07*reverb(R.b,.7,.01,7000,3); talk=TB.b+.07*reverb(TB.b,.45,.008,5000,4); vo=VB.b+.045*reverb(VB.b,.8,.02,6000,5)
duck=np.zeros(len(M.b)); [duck.__setitem__(slice(int(max(0,a-.05)*SR),int((b+.02)*SR)),1) for a,b,n in spans if n not in('sneeze','choo2')]; DS=48; dd=duck[::DS]; at,rl=np.exp(-DS/(.06*SR)),np.exp(-DS/(.28*SR)); gg=np.zeros(len(dd)); y=0.
for i,d in enumerate(dd): c=at if d>y else rl; y=d+(y-d)*c; gg[i]=y
g=np.interp(np.arange(len(duck)),np.arange(len(dd))*DS,gg)[:,None]; stem=dict(mus=mus*.86*(1-.42*g),kit=kit*.8*(1-.25*g),fx=fx*.62*(1-.22*g),talk=talk,vo=vo)
f_=lambda x:20*np.log10(np.sqrt((bp(x,300,5000)**2).mean())+1e-9); ex=np.zeros(len(M.b))
for a_,b_,n_ in spans:
    if n_=='sneeze': continue
    i0,i1=int(a_*SR),int(b_*SR); m_=f_((stem['vo']+stem['talk'])[i0:i1])-f_((stem['mus']+stem['kit']+stem['fx'])[i0:i1]); d_=min(10,max(0,9-m_))*1.12; A,Rl=int(.07*SR),int(.32*SR); e_=np.zeros(len(ex)); e_[i0:i1]=d_; e_[i0:i0+A]=np.linspace(0,d_,A); e_[i1:i1+Rl]=d_*(.5+.5*np.cos(np.linspace(0,np.pi,Rl))); ex=np.maximum(ex,e_); print(n_.ljust(15),'voice above bed %.1f dB, extra duck %.1f'%(m_,d_))
for q in('mus','kit','fx'): stem[q]=stem[q]*(10**(-ex/20))[:,None]
mix=hp(sum(stem.values())[:NN],28); fade=np.ones(NN); q=int(.35*SR); fade[-q:]=np.cos(np.linspace(0,np.pi/2,q)); mix*=fade[:,None]; mix[:240]*=np.linspace(0,1,240)[:,None]
def limit(x,ceil):
    from scipy.ndimage import maximum_filter1d
    u=np.stack([resample_poly(x[:,c],4,1) for c in(0,1)],1); p=np.abs(u).max(1)[:len(x)*4].reshape(-1,4).max(1); g=np.minimum(1,ceil/np.maximum(p,1e-9)); L=int(.004*SR); g=-maximum_filter1d(-g,2*L+1); w=np.hanning(2*L+1); g=fftconvolve(g,w/w.sum(),'same'); rel=np.exp(-1/(.06*SR)); return x*g[:,None]
tg=-14.0; gain=10**((tg-mt.integrated_loudness(mix))/20); out=mix
for _ in range(4): out=limit(mix*gain,10**(-1.5/20)); gain*=10**((tg-mt.integrated_loudness(out))/20)
print('LUFS %.2f'%mt.integrated_loudness(out),'gain %.2f dB'%(20*np.log10(gain)),'limited samples %.2f%%'%(100*(np.abs(mix*gain).max(1)>10**(-1.5/20)).mean())); sf.write(H+'/three.wav',out,SR,subtype='PCM_24'); np.savez_compressed(H+'/stems.npz',**{k:(v[:NN]*gain).astype(np.float32) for k,v in stem.items()})
