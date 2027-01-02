"""Score, sound design and mix for "Next, please." 120 bpm, G major. Times are in beats.
A clinic day as a loop station: each patient brings one sound, and it stays in the groove after they have gone.
The hook is two notes, D then G: "Next, please."  Silence in the middle belongs to one small heart."""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get('INST',H+'/../three')]
from inst import *
import json
B=.5; TT=32.0; NN=int(TT*SR); rng=np.random.default_rng(7); globals().update(ALL)
class Bus:
    def __init__(s): s.b=np.zeros((NN+SR*5,2))
    def add(s,b,x,g=1.,pan=0.,sec=False):
        i=int(round((b if sec else b*B)*SR)); x=x if x.ndim>1 else np.stack([x,x],1)
        if i<0: x=x[-i:]; i=0
        x=x[:len(s.b)-i]; s.b[i:i+len(x)]+=x*g*np.array([np.sin((1-pan)*np.pi/4),np.sin((1+pan)*np.pi/4)])*1.4142
M,R,D,F=Bus(),Bus(),Bus(),Bus()   # music, kit, effects that hit the picture, found-sound loop
hum=lambda a:rng.normal(0,a)
def nt(I,b,n,d=.2,v=.5,pan=0.,rr=None,att=.003,rel=.25,bus=None): n=N(n) if isinstance(n,str) else n; n=n+.32 if I is CL else n; (bus or M).add(b+hum(.004),I.play(n,d*B,v*(1+hum(.05)),att,rel,rng.integers(9) if rr is None else rr),1,pan)
def ch(I,b,ns,d=.2,v=.4,pan=0.,**k): [nt(I,b,n,d,v,pan+.12*(i-1),**k) for i,n in enumerate(ns.split())]
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo/(SR/2),min(.99,hi/(SR/2))],'band',output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
def env(n,d,a=.002): t=np.arange(int(n*SR))/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def nz(L): return rng.normal(0,1,int(L*SR))
def sn(L,f): return np.sin(2*np.pi*f*np.arange(int(L*SR))/SR)
def boom(f0,f1,d,L=1.2,click=.0): t=np.arange(int(L*SR))/SR; f=f1+(f0-f1)*np.exp(-t/(d*.25)); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(L,d)+click*lp(nz(L),900)*env(L,.012)
def whoosh(L,v=1.,f0=300,f1=3800,peak=.75):
    n=int(L*SR); t=np.linspace(0,1,n); x=rng.normal(0,1,n); o=np.zeros(n); K=16; w=n//K
    for i in range(K+1):
        c=i*w; f=f0*(f1/f0)**min(i/K/peak,1); q=slice(max(0,c-w),min(n,c+w)); y=bp(x[q],f*.55,f*1.7); o[q]+=y*np.clip(1-np.abs(np.arange(q.start,q.stop)-c)/w,0,1)
    return o*np.where(t<peak,(t/peak)**2.2,np.maximum(0,1-(t-peak)/(1-peak))**1.6)*v
def zip_(L,f0,f1,v=.3): t=np.arange(int(L*SR))/SR; f=f0*(f1/f0)**(t/L); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.minimum(1,t/L))**.6*v
def pop(f=520,v=.4): t=np.arange(int(.09*SR))/SR; return np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t/.012)))/SR)*env(.09,.022)*v
def tick(v=.3): return bp(nz(.03),2500,9000)*env(.03,.004,.0005)*v
def smp(p,i=0): f=sorted(glob.glob(V+'Percussion/'+p)); a=load(f[i%len(f)]); return a/np.abs(a).max()
def scratch(a,b,v,rate=6.):
    L=(b-a)*B; n=int(L*SR); t=np.arange(n)/SR; s=np.abs(np.sin(np.pi*np.cumsum(rate+2*np.sin(t*9))/SR)); return bp(rng.normal(0,1,n),1700,6800)*(.18+.82*s**1.5)*np.minimum(1,np.minimum(t/.02,np.maximum(0,L-t)/.04))*v
snap=lambda v:(bp(nz(.12),1500,5200)*env(.12,.012,.0004)+.5*bp(nz(.12),900,2400)*env(.12,.03,.001))*v
kick=boom(108,47,.10,.45,.3)
# ---------- the found sounds ----------
def knock(v=1.,p=1.):   # knuckles on a hollow door
    L=.28; return (sn(L,176*p)*env(L,.045)+.7*sn(L,318*p)*env(L,.028)+.45*sn(L,523*p)*env(L,.018)+.6*bp(nz(L),300,2600)*env(L,.007,.0006))*v
def slam(v=1.,p=1.):    # the door: weight, wood, then the latch
    L=.7; x=boom(118*p,48*p,.075,L,.9)*.62+.70*bp(nz(L),160,1700)*env(L,.05,.001)+.28*sn(L,236*p)*env(L,.05); c=bp(nz(.05),1800,7000)*env(.05,.006,.0004); x[:len(c)]+=.5*c; i=int(.052*SR); x[i:i+len(c)]+=.30*c; return x*v
def latch(v=.3): L=.10; x=bp(nz(L),1500,6500)*env(L,.005,.0004); i=int(.032*SR); x[i:]+=.7*(bp(nz(L),900,4200)*env(L,.008,.0005))[:len(x)-i]; return x*v
def creak(L,v=.2,f0=92,f1=150):   # an old hinge: slow stick and slip through a wooden body
    n=int(L*SR); t=np.arange(n)/SR; f=f0+(f1-f0)*(.5-.5*np.cos(np.pi*t/L))+14*np.sin(2*np.pi*1.3*t)+9*np.sin(2*np.pi*3.1*t+1); ph=np.cumsum(f)/SR; imp=(np.diff(np.floor(ph),prepend=0)>0)*(1+.3*rng.normal(0,1,n)); return (bp(imp,520,900)*9+bp(imp,1150,1700)*6+bp(imp,2300,3000)*3)*np.sin(np.pi*t/L)**.8*v
def cane(v=1.,i=0): c=smp('Claves1_Hit_v2*',i); c=c[:int(.2*SR)]; x=np.zeros((int(.3*SR),2)); r=resample_poly(c,3,2,axis=0)[:len(x)]; x[:len(r)]+=.55*r; k=knock(.45,.72)[:len(x)]; x[:len(k)]+=k[:,None]; return x*v
def squeak(n,v=.2,up=1.32,L=.11): t=np.arange(int(L*SR))/SR; f0=440*2**((N(n)-69)/12); f=f0*(1+(up-1)*np.sin(np.pi*.5*t/L))*(1+.012*np.sin(2*np.pi*31*t)); p=2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+.35*np.sin(2*p)+.18*np.sin(3*p))*np.minimum(1,t/.008)*np.minimum(1,(L-t)/.03)*v
def needle(v=.3,k=0): L=.07; f=(3650,4150)[k%2]; return (sn(L,f)*env(L,.010,.0004)+.6*sn(L,f*1.53)*env(L,.006,.0004)+.5*bp(nz(L),4000,11000)*env(L,.002,.0003))*v
def rattle(v=.3,L=.11): x=np.zeros(int((L+.03)*SR)); [x.__setitem__(slice(i,i+len(q)),x[i:i+len(q)]+q*a) for i,q,a in ((int((L*u**.7)*SR),bp(nz(.02),3200,9500)*env(.02,.0035,.0003),rng.uniform(.4,1)) for u in rng.uniform(0,1,16))]; return x*v
def clap(v=.5): L=.22; x=np.zeros(int(L*SR)); [x.__setitem__(slice(i,None),x[i:]+(bp(nz(L),850,3400)*env(L,(.010,.010,.045)[j],.0006))[:len(x)-i]) for j,i in enumerate((0,int(.011*SR),int(.023*SR)))]; return x*v
def ding(n='D5',v=.3): f=440*2**((N(n)-69)/12); L=1.0; return (sn(L,f)*env(L,.26,.001)+.55*sn(L,f*2.41)*env(L,.15,.001)+.35*sn(L,f*4.1)*env(L,.07,.001)+.5*bp(nz(L),900,5000)*env(L,.006,.0005))*v
def bell(v=.2): L=.5; t=np.arange(int(L*SR))/SR; am=.5+.5*np.sign(np.sin(2*np.pi*15*t))*(t<.34); return (np.sin(2*np.pi*2349*t)+.6*np.sin(2*np.pi*3136*t)+.3*np.sin(2*np.pi*5274*t))*lp(am+0.,120)*env(L,.20,.001)*v
def foot(v=.5): return boom(150,78,.05,.25,.8)*v+.35*v*np.r_[bp(nz(.06),700,3000)*env(.06,.006),np.zeros(int(.25*SR)-int(.06*SR))]
def penclick(v=.5): x=np.zeros(int(.16*SR)); [x.__setitem__(slice(i,i+len(q)),x[i:i+len(q)]+q) for i,q in ((0,(sn(.03,2900)*env(.03,.004,.0003)+bp(nz(.03),2000,9000)*env(.03,.003,.0003))),(int(.07*SR),.7*(sn(.03,2300)*env(.03,.005,.0003)+bp(nz(.03),1500,8000)*env(.03,.003,.0003))))]; return x*v
def stamp(v=.6): L=.3; return (boom(150,62,.05,L,1.)+.5*bp(nz(L),400,2600)*env(L,.014,.0008))*v
def lub(v=1.,f=1.,gap=.15): x=np.zeros(int(.7*SR)); a=boom(74*f,46*f,.075,.4); b=boom(88*f,58*f,.05,.3)*.72; x[:len(a)]+=a; i=int(gap*SR); x[i:i+len(b)]+=b; return x*v
def paper(v=.3,L=.16): t=np.linspace(0,1,int(L*SR)); return bp(nz(L),1400,7800)*(np.sin(np.pi*t)**1.5)*(.6+.4*np.sin(2*np.pi*38*t*L))*v
# ---------- the loop station: every patient's rhythm inside a four-beat bar (same numbers as the picture) ----------
HITS=dict(harold=[0,1,2,3],mia=[.5,1.5,2.5,3.5],jo=[0,.75,1.5,2,2.75,3.5],sam=[1,3,3.25],edith=[i/4 for i in range(16)],leo=[i/2 for i in range(8)],kai=[0,1.5,2,3.5],ben=[0,2.5,2.75],rosa=[1,2.5,3],tom=[.5,2,3.5],ivy=[0,.5])
rd=lambda f:sf.read(f'{H}/vo/{f}.wav')[0]
hic_=rd('hic_af_bella'); hic_/=np.abs(hic_).max(); ahem_=rd('ahem_am_puck'); ahem_/=np.abs(ahem_).max()
def hic(v=.5): a=hic_*v; z=zip_(.10,420,980,.16*v); a=a.copy(); a[:len(z)]+=z; return a
SQ=('D6','G6','B5','D6','E6','B5')
def play(k,a,z,v=1.,pan=0.,bus=None):
    b0=a
    while b0<z:
        for j,h in enumerate(HITS[k]):
            b=b0+h
            if b>=z-1e-6: break
            x=dict(harold=lambda:cane(.50,j),mia=lambda:hic(.30),jo=lambda:squeak(SQ[j],.16),sam=lambda:smp('Guiro-Hit_v1*',j)*.20,edith=lambda:needle(.17 if j%4==0 else .11 if j%2==0 else .075,j),leo=lambda:rattle(.20 if j%2 else .13),kai=lambda:np.zeros(10),ben=lambda:foot(.5),rosa=lambda:clap(.34),tom=lambda:ding(('D5','G5','B5')[j],.13),ivy=lambda:bell(.07) if j==0 else np.zeros(10))[k]()
            (bus or F).add(b+hum(.002),x,v,pan)
        b0+=4
PAN=dict(harold=-.25,mia=.35,jo=-.45,sam=.3,edith=.5,leo=-.5,kai=0,ben=.15,rosa=-.2,tom=.45,ivy=-.55)
def groove(a,z,v=1.,full=True):   # second-line kit under the found sounds
    b=a
    while b<z-1e-6:
        k=round((b-a)*4)%16
        if k in(0,6,8,14) or (full and k==3): R.add(b,kick,(.62 if k in(0,8) else .40)*v)
        if k in(4,12): R.add(b,snap(.50*v),1,.05); R.add(b,clap(.30*v),1,-.15)
        if full and k in(7,9,15): R.add(b,snap(.13*v),1,.05)
        if k%2==0: R.add(b+hum(.003),bp(nz(.05),5400,12500)*env(.05,.011 if k%4 else .007),(.11 if k%4==2 else .06)*v,.3)
        b+=.25
def bass(b,root,v=1.,walk=(0,4,7,9)):   # the boogie walk: 1 3 5 6
    r=N(root)
    for i,s in enumerate(walk): nt(PB,b+i,r+s,.8,.66*v); nt(PC,b+i,r+12+s,.45,.34*v,.1); nt(PN,b+i,r+s,.5,.22*v,-.1)
    nt(PB,b+1.5,r+walk[1],.3,.34*v); nt(PB,b+3.5,r+walk[3]+1 if walk[3]<11 else r+walk[2],.3,.34*v)
def hook(b,v=1.,hi=False,lead=(XY,PZ)):   # "Next, / please."
    for I in lead: nt(I,b,'D5' if not hi else 'D6',.3,.6*v,-.1)
def callmus(t1,t2,v=1.,c1='A3 C4 F#4',c2='B3 D4 G4'):   # the doctor's two words are two hits
    for t,c,lo,top in ((t1,c1,'D2','D5'),(t2,c2,'G2','G5')): ch(SA,t,c,.16,.44*v,.2); ch(HN,t,c,.18,.26*v,.1); nt(SC,t,lo[0]+'3',.16,.60*v); nt(PB,t,lo,.3,.72*v); nt(XY,t,top,.2,.34*v,-.2); nt(PZ,t,top,.2,.5*v,-.2); R.add(t,kick,.62*v); R.add(t,snap(.34*v))
# ================= the day =================
# knock, knock (0-2)
D.add(0.0,knock(1.0),.95,-.06); D.add(.5,knock(.92,1.07),.95,.06); D.add(1.72,whoosh(.20,.34,260,3000,.9))
callmus(2,2.95); nt(GL,2.95,'G6',1,.16,.3); D.add(3.66,latch(.5)); D.add(3.72,whoosh(.26,.30,380,2600,.55))
# Harold: the cane is the metronome (4-8)
play('harold',4,8,1.5,0,D); bass(4,'G1',.8) if False else [nt(PB,4+i,n,.7,.6) for i,n in enumerate(('G1','B1','D2','E2'))]; [nt(BN,b,n,.18,.36,.25) for b,n in ((4.5,'D3'),(5.5,'D3'),(6.5,'D3'),(7.25,'E3'),(7.5,'F#3'))]
D.add(7.80,whoosh(.10,.22,700,300,.8)); D.add(8,slam(1.),.95); D.add(8.28,whoosh(.16,.28,260,3000,.9)); callmus(8.5,9.45,.95)
D.add(9.66,latch(.5)); D.add(9.72,whoosh(.26,.26,380,2600,.55))
# Mia: hiccups land off the beat (10-14)
for b in (10.5,11.5,12.5,13.5): D.add(b,hic(.62),1,.05); nt(MA,b,'G5',.2,.34,.2); D.add(b+.02,pop(660,.14),1,.1)
for b in range(10,14): F.add(b,cane(.40,b),1,-.25)
[nt(PB,10+i,n,.7,.6) for i,n in enumerate(('C2','E2','G2','A2'))]; [ch(PA,b,'E4 G4 C5',.15,.26,.2) for b in (10.5,11.5,12.5,13.5)]; [nt(CL,b,n,.16,.30,-.3) for b,n in ((10,'E5'),(10.25,'G5'),(11,'A5'),(12,'G5'),(12.25,'E5'),(13,'C5'))]
D.add(13.80,whoosh(.10,.22,700,300,.8)); D.add(14,slam(1.,1.05),.95); D.add(14.28,whoosh(.16,.28,260,3000,.9)); callmus(14.5,15.45,.95); D.add(15.66,latch(.5)); D.add(15.72,whoosh(.26,.26,380,2600,.55))
# Jo: the knee is in tune (16-19)
for h,n in zip(HITS['jo'],SQ):
    if h<2.9: D.add(16+h,squeak(n,.34),1,.1); nt(MA,16+h,N(n)-12,.25,.46,.1); nt(XY,16+h,N(n)-12,.15,.16,.1)
for b in range(16,19): F.add(b,cane(.38,b),1,-.25); F.add(b+.5,hic(.20),1,.4); R.add(b,kick,.5)
R.add(17,clap(.34),1,-.1); [nt(PB,16+i,n,.7,.62) for i,n in enumerate(('G1','B1','D2'))]; [ch(PA,b,'D4 G4 B4',.15,.26,.2) for b in (16.5,17.5,18.5)]
D.add(18.80,whoosh(.10,.22,700,300,.8)); D.add(19,slam(1.,.97),.95); D.add(19.18,whoosh(.14,.30,260,3200,.9))
ch(SA,19.4,'A3 C4 F#4',.3,.5,.2); ch(HN,19.4,'A3 C4 F#4',.3,.34,.1); nt(SC,19.4,'D3',.3,.66); nt(PB,19.4,'D2',.4,.8); nt(XY,19.4,'D6',.2,.44,-.2); R.add(19.4,kick,.66); R.add(19.4,snap(.5)); D.add(19.84,latch(.5))
# one a beat (20-24): the loop stacks up, the bass climbs
for i,(k,r,c) in enumerate((('sam','D2','A3 D4 F#4'),('edith','E2','B3 E4 G4'),('leo','F#2','C4 D4 A4'),('kai','A2','C4 F#4 D5'))):
    b=20+i; nt(PB,b,r,.45,.74); nt(SC,b,r[:-1]+'3',.14,.62); nt(SC,b+.5,r[:-1]+'3',.14,.40); ch(SA,b,c,.12,.40+.05*i,.2); ch(SV,b+.5,c,.12,.24+.06*i,-.25); R.add(b,kick,.55); R.add(b+.5,clap(.24+.05*i),1,-.1); F.add(b,cane(.42,i),1,-.25); F.add(b+.5,hic(.20),1,.4)
    D.add(b+.86,slam(.72,1+.06*i),.9,(-.15,.15,-.15,.1)[i]); D.add(b-.1,whoosh(.20,.22,420,3000,.5),1,(-.3,.3)[i%2])
    for h,n in zip(HITS['jo'],SQ):
        if int(h)==i: F.add(20+h,squeak(n,.13),1,-.45)
D.add(20.35,ahem_*.62,1,.1); play('edith',21,24,1.6,.25,D); [D.add(22+j/2,rattle(.52),1,.1) for j in range(4)]; D.add(23,boom(82,44,.28,1.0,.2),.62); [D.add(23+j/4,bp(nz(.05),6000,13000)*env(.05,.012),.10,.1) for j in range(4)]; D.add(23.0,whoosh(.44,.20,500,5200,.98))
D.add(23.9,slam(1.25,.9),1.05)   # ...and nothing
# ================= the visit (24-34) =================
D.add(24.45,latch(.34)); D.add(24.6,creak(1.15,.13),1,-.15); D.add(25.7,creak(.55,.07,120,170),1,-.15)
for b,ns in ((26,'G2 D3 B3 D4'),(28,'E2 B2 G3 D4'),(30,'C3 G3 E4 B4'),(32,'G2 D3 B3 G4')): [nt(PS,b+i*.5,n,2.6-i*.3,.62-.05*i,-.1+.08*i,rel=1.2) for i,n in enumerate(ns.split())]; [nt(HP,b+i*.5,n,1.8,.16,.3,rel=1) for i,n in enumerate(ns.split())]
for b,d,ns in ((26.4,1.9,'G3 D4 B4'),(28,2.1,'G3 B3 F#4'),(30,2.1,'E4 G4 B4'),(32,1.95,'D4 G4 B4')): [nt(VA,b,n,d,.12,.25,att=.55,rel=.8) for n in ns.split()[:2]]; nt(VN,b,ns.split()[2],d,.12,-.25,att=.6,rel=.8); nt(VC,b,ns.split()[0],d,.10,.1,att=.5,rel=.8)
D.add(28.1,lub(1.),.50); D.add(28.02,tick(.12))
for i,b in enumerate((29,30,31,32,33)): D.add(b,lub(1.,1.75,.10),.40+.05*min(i,2)); F.add(b,bp(nz(.2),300,1100)*env(.2,.05,.02),.07); nt(GL,b+.02,('D6','G6','B6','D7','G6')[i],1.4,.085+.01*i,.3)
nt(FLs,31,'D5',1,.13,-.1,att=.12,rel=.3); nt(FLs,32,'G5',1.6,.15,-.1,att=.12,rel=.6)   # the hook, as a lullaby
D.add(33.15,zip_(.30,500,760,.05)); D.add(33.55,whoosh(.42,.40,240,4200,.80)); D.add(34.95,stamp(.34)); D.add(34.95,latch(.25))
# ================= in between (34-40) =================
[F.add(35+i,cane(.46,i),1,-.25) for i in range(5)]; [F.add(35.5+i*.5,needle(.14 if i%2 else .09,i),1,.5) for i in range(8)]; [nt(PB,35+i,n,.5,.56) for i,n in enumerate(('G1','B1','D2','E2'))]; [ch(PA,35.5+i,'D4 G4 B4',.12,.20,.2) for i in range(4)]
D.add(35.58,whoosh(.18,.24,2400,500,.35)); D.add(35.98,paper(.30)); D.add(36.0,pop(260,.34)); D.add(36.25,pop(200,.26),1,-.1)
D.add(36.32,penclick(.62),1,-.1); D.add(36.45,scratch(36.45,37.25,.24,7.5),1,-.1); D.add(37.22,stamp(.80),1,.1); nt(XY,37.22,'B5',.2,.30,.2)
D.add(37.4,zip_(.34,260,620,.15)); [D.add(b,pop(f,.26),1,0) for b,f in ((37.68,430),(38.48,560),(38.96,720))]; [nt(MA,b,n,.3,.40,0) for b,n in ((37.68,'D5'),(38.48,'E5'),(38.96,'G5'))]
for i in range(8): b=39+i/8; F.add(b,needle(.10+.02*i,i),1,.4); R.add(b,snap(.10+.035*i),1,.1); nt(SV,b,('D5','E5','F#5','G5','A5','B5','C6','C#6')[i],.07,.16+.035*i,-.2)
[nt(I,38.5,n,1.34,v,p,att=.8,rel=.02) for I,n,v,p in ((VA,'F#4',.34,.2),(VN,'C5',.32,-.2),(VC,'D3',.34,.1))]; D.add(39.15,whoosh(.40,.52,260,5200,.97))
# ================= the tap (40): everybody in =================
def stab(b,root,c,v=1.,cy=True): nt(PN,b,root+'1',1.5,.66*v); nt(SB,b,root+'2',.3,.7*v); nt(SC,b,root+'3',.24,.72*v); ch(SA,b,c,.24,.50*v,.2); ch(SV,b,' '.join(q[:-1]+str(int(q[-1])+1) for q in c.split()),.24,.42*v,-.25); ch(HN,b,c,.26,.40*v,.15); R.add(b,kick,.7*v); D.add(b,boom(100,40,.18,1.0,.5),.5*v); cy and D.add(b,smp('cymbal-crash1_mf*'),.15*v)
D.add(40,penclick(.8)); D.add(40,pop(820,.34)); stab(40,'G','B3 D4 G4',1.15); nt(GL,40,'G6',1.2,.24,.2)
groove(40,45.4,.92); bass(40,'G1'); [play(k,40,44,v,PAN[k]) for k,v in (('harold',.8),('mia',.55),('jo',.55),('edith',1.),('leo',.9))]; bass(44,'C2',.9,(0,4,7,9)) if False else [nt(PB,44+i*.5,n,.4,.60) for i,n in enumerate(('C2','E2','G2'))]; [nt(PC,44+i*.5,n,.3,.34) for i,n in enumerate(('C3','E3','G3'))]; [play(k,44,45.5,v,PAN[k]) for k,v in (('harold',.8),('edith',1.),('leo',.9))]
for b,c in ((40.5,'B3 D4 G4'),(41.5,'B3 D4 G4'),(42.5,'B3 D4 G4'),(43.5,'C4 E4 G4'),(44.5,'C4 E4 G4'),(45.0,'C4 E4 G4')): ch(MA,b,c.replace('3','4') if False else c,.2,.30,.15); ch(PA,b,c,.14,.24,.2)
[D.add(40.04+i*.1,paper(.34),1,(-.2,0,.2)[i]) for i in range(3)]; [D.add(40.08+i*.1,pop(480+140*i,.16),1,(-.2,0,.2)[i]) for i in range(3)]
D.add(41.5,pop(700,.34)); nt(XY,41.52,'D6',.2,.30,.2); nt(XY,41.70,'G6',.2,.30,.2); D.add(42.62,whoosh(.36,.34,500,4200,.75),1,.3); D.add(43.05,paper(.26),1,.4)
D.add(43.52,latch(.5)); D.add(43.5,whoosh(.30,.30,380,2800,.55)); R.add(43.6,kick,.3); ch(HN,43.62,'E4 G4 C5',.5,.30,.1); nt(XY,43.62,'C6',.3,.28); D.add(44,foot(.8),1,.1); nt(GL,43.62,'E6',1,.14)
# the list (45.5-48): three taps, each a step higher
D.add(45.35,whoosh(.34,.34,3000,500,.35)); D.add(46,stamp(.34)); nt(PB,45.5,'A2',.4,.5); nt(PB,46,'D2',.5,.7); groove(46,47.4,.8)
for b,n,c in ((46.5,'D6','A3 D4 F#4'),(47,'F#6','C4 D4 F#4'),(47.5,'A6','C4 F#4 A4')): D.add(b,penclick(.66)); D.add(b,pop(760,.22)); nt(XY,b,N(n)-12,.2,.42,.1); nt(GL,b+.05,n,.8,.18,.3); ch(SA,b,c,.12,.40,.2); nt(SC,b,'D3',.12,.55); nt(PB,b,'D2',.2,.55); D.add(b+.06,tick(.5),1,.3)
[R.add(47.5+i/8,snap(.16+.05*i),1,.1) for i in range(4)]; [nt(SV,47.5+i/8,n,.07,.3+.05*i,-.2) for i,n in enumerate(('A5','B5','C6','C#6'))]; D.add(47.55,whoosh(.24,.44,500,5000,.96))
# ================= the whole day at once (48-54) =================
stab(48,'G','B3 D4 G4',1.2); groove(48,53,1.05); bass(48,'G1',1.05); nt(PB,52,'C2',.8,.66); nt(PC,52,'C3',.45,.34); nt(PB,52.5,'E2',.4,.5); nt(PN,52,'C2',.5,.3)
for k in HITS: play(k,48,53,dict(harold=.95,mia=.70,jo=.62,sam=.9,edith=1.1,leo=1.,kai=1,ben=.9,rosa=1.,tom=1.,ivy=1.)[k],PAN[k])
[R.add(b,boom(74,41,.22,.7,.1),.34) for b in (48,49.5,50,51.5,52)]
for b,n,d in ((48,'G5',.3),(48.5,'B5',.2),(48.75,'D6',.3),(49.25,'E6',.2),(49.5,'D6',.3)): nt(SV,b,n,.14,.46,-.25); nt(XY,b,n,.2,.34,.1); nt(HN,b,N(n)-12,.2,.34,.2); nt(MA,b,N(n)-12,.3,.40,.1)
for i in range(12): D.add(48.1+i*.125,latch(.20),1,-.5+i/11); nt(MA,48.1+i*.125,N('G4')+(0,2,4,7,9,12,14,16,19,21,24,26)[i],.2,.14,-.5+i/11)
for b,c in ((50.5,'B3 D4 G4'),(51.5,'B3 D4 G4'),(52.5,'C4 E4 G4')): ch(PA,b,c,.14,.30,.2); ch(MA,b,c,.2,.30,-.1)
[nt(HN,52+i*.25,n,.16,.30+.06*i,.15) for i,n in enumerate(('C4','D4','E4','G4'))]; [nt(SV,52+i*.25,n,.10,.30+.06*i,-.2) for i,n in enumerate(('C5','D5','E5','G5'))]; stab(52,'C','C4 E4 G4',.7,False)
# five slams, a drum fill (53-54), then twelve handles become one
for i in range(5): b=53+i*.25; D.add(b,slam((.66,.66,.74,.84,1.25)[i],(1.22,1.14,1.06,.98,.84)[i]),.95,(-.4,-.15,.1,.35,0)[i]); nt(SC,b,('G3','F#3','E3','D3','D3')[i],.12,.5+.06*i); nt(PB,b,('G2','F#2','E2','D2','D2')[i],.2,.5+.06*i)
D.add(54.02,whoosh(.25,.40,3600,420,.5)); [D.add(54.26+i*.03,pop(900-40*i,.10),1,-.5+i/11) for i in range(12)]
callmus(54.5,55.25,1.15); nt(SV,55.25,'G5',.2,.5,-.2); D.add(55.5,whoosh(.25,.46,300,4600,.95)); [R.add(55.5+i/8,snap(.14+.07*i),1,.1) for i in range(4)]; D.add(55.94,latch(.6))
# ================= the name (56-64) =================
stab(56,'G','B3 D4 G4',1.25); D.add(56,whoosh(.55,.36,3800,420,.08)); [nt(I,56,n,3.0,v*.72,p,att=.03,rel=1.2) for I,n,v,p in ((CB,'G2',.36,0),(VC,'G3',.24,.1),(VC,'D3',.22,.1),(VA,'B3',.2,.2),(VA,'D4',.2,.2),(VN,'G4',.2,-.2),(VN,'D5',.2,-.3),(HNs,'D4',.18,.2),(HNs,'B3',.18,.2))]; [nt(GL,56.25+i*.14,n,2,.18,.2) for i,n in enumerate(('D6','G6','B6','D7'))]; [nt(HP,56+i*.1,n,2.2,.30,.2,rel=1) for i,n in enumerate(('G2','D3','G3','B3','D4','G4'))]
groove(58,61,.62,False); [play(k,58,61,v,PAN[k]) for k,v in (('harold',.6),('edith',.7),('leo',.6))]; [nt(PB,58+i,n,.7,.56) for i,n in enumerate(('C2','E2','D2'))]; [ch(PA,b,c,.14,.22,.2) for b,c in ((58.5,'C4 E4 G4'),(59.5,'C4 E4 G4'),(60.5,'C4 D4 F#4'))]; D.add(58.6,pop(420,.30)); nt(MA,58.62,'G5',.3,.30); D.add(60.5,penclick(.6)); D.add(60.5,pop(760,.24)); nt(XY,60.5,'D6',.2,.3)
# the last word goes to Mia; the answer is a knock
D.add(60.96,whoosh(.18,.18,500,1800,.7),1,-.4); D.add(61.5,hic(.66),1,-.35); nt(MA,61.5,'G5',.2,.34,-.3); D.add(61.55,pop(560,.24))
for b,n,l,c,p in ((62.5,'D5','D2','A3 C4 F#4',1.),(63,'G5','G1','B3 D4 G4',1.07)): D.add(b,knock(.95,p),.9); nt(PZ,b,n,.3,.6,-.1); nt(XY,b,n,.2,.34,.1); nt(PB,b,l,.5,.7); ch(PA,b,c,.2,.34,.2); nt(BN,b,N(l)+12,.2,.34,.2)
nt(GL,63,'G6',.9,.14,.2)
# ================= voices =================
import pyloudnorm as pyln; mt=pyln.Meter(SR); VB,TB=Bus(),Bus()
LINES=[('nx_bf_isabella_a',2.0,1),('nx2_bf_isabella_b',2.95,1),('v1',4.5,0),('nx_bf_isabella_a',8.5,1),('nx2_bf_isabella_b',9.45,1),('nx_bf_isabella_a',14.5,1),('nx2_bf_isabella_b',15.45,1),('nx_bf_isabella_a',19.36,1),('v2',25.0,0),('an_af_bella',29.7,2),('hb_bf_isabella',31.05,1),('v3',34.4,0),('v4',36.28,0),('v5',37.5,0),('v6b',40.25,0),('nx_bf_isabella_a',46.46,1),('nx2_bf_isabella_b',46.97,1),('v7b',49.75,0),('e1',56.45,0),('e2',58.5,0)]
def voice(a,lufs): a=hp(a,75); a=a+.22*bp(a,2600,7000); e=np.sqrt(lp(a*a,12,1).clip(1e-9)); a=a*(np.maximum(e,.02)/.1).clip(.25,4)**-.28; q=np.tile(a,int(np.ceil(2*SR/len(a)))) if len(a)<2*SR else a; return a*10**((lufs-mt.integrated_loudness(q))/20)
spans=[]; out_=[]
for n,b,who in LINES:
    a=voice(rd(n),{0:-17.5,1:-17.3 if b!=31.05 else -18.6,2:-19.5}[who]); (TB if who else VB).add(b,a,1,{0:0,1:.10 if b<28 else .18,2:-.2}[who]); spans.append((b*B,b*B+len(a)/SR,n)); out_.append(dict(id=n,b=b,t=b*B,d=round(len(a)/SR,3)))
for v_,g,p in (('nx_bf_isabella',-18.5,0),('nx2_af_bella',-21,-.5),('nx2_bm_george',-20.5,.5),('nx2_am_michael',-21,.25),('nx2_am_puck',-21.5,-.25)):   # everybody: "Next, please!"
    for part,b in (('_a',54.5),('_b',55.25)): x=voice(rd(('nx2_bf_isabella' if v_=='nx_bf_isabella' and part=='_b' else v_)+part),g); TB.add(b,x,1,p)
spans+=[(54.5*B,55.0*B,'all1'),(55.25*B,56.3*B,'all2')]; json.dump(sorted(spans),open(H+'/spans.json','w')); json.dump(out_,open(H+'/lines.json','w'))
def reverb(x,rt=2.,pre=.02,bright=6500,seed=1):
    r=np.random.default_rng(seed); L=int(rt*1.3*SR); t=np.arange(L)/SR; ir=r.normal(0,1,(L,2))*(np.exp(-6.9*t/rt)*np.minimum(1,t/.012))[:,None]; ir=hp(lp(ir,bright,1),180,1); ir/=np.sqrt((ir**2).sum(0)); ir=np.r_[np.zeros((int(pre*SR),2)),ir]; return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in (0,1)],1)
t=np.arange(len(M.b))/SR/B; wet=np.interp(t,[0,23.85,23.95,33.5,34.5,39.9,40,54,56,64],[.10,.10,.45,.45,.10,.12,.13,.15,.30,.28])[:,None]; lev=np.interp(t,[0,20,24,24.1,33.8,34.5,39.9,40,48,54,56,58,64],[1.05,1.05,1.15,.95,.66,1.05,1.1,1.0,1.02,1.05,1.0,1.0,1.1])[:,None]
mus=M.b*lev; mus=mus+.5*lp(mus,125); mus=mus+reverb(mus*wet,1.7,.02,6200,1); fxr=np.interp(t,[0,23.8,24,33.5,34.5,64],[.12,.16,.42,.42,.10,.12])[:,None]; fx=D.b+reverb(D.b*fxr,1.2,.012,5600,2); R.b=R.b+.5*lp(R.b,125); kit=R.b+.07*reverb(R.b,.7,.01,7000,3); loop=F.b+.10*reverb(F.b,.6,.01,7000,6); tr=np.interp(t,[0,24,25,33.5,34.5,64],[.06,.06,.16,.16,.06,.06])[:,None]; talk=TB.b+reverb(TB.b*tr,.5,.008,5000,4); vo=VB.b+reverb(VB.b*tr*.8,.8,.02,6000,5)
duck=np.zeros(len(M.b)); [duck.__setitem__(slice(int(max(0,a-.05)*SR),int((b+.02)*SR)),1) for a,b,n in spans]; DS=48; dd=duck[::DS]; at,rl=np.exp(-DS/(.05*SR)),np.exp(-DS/(.22*SR)); gg=np.zeros(len(dd)); y=0.
for i,d in enumerate(dd): c=at if d>y else rl; y=d+(y-d)*c; gg[i]=y
g=np.interp(np.arange(len(duck)),np.arange(len(dd))*DS,gg)[:,None]; stem=dict(mus=mus*.84*(1-.40*g),kit=kit*.70*(1-.25*g),loop=loop*1.75*(1-.22*g),fx=fx*.66*(1-.20*g),talk=talk,vo=vo)
f_=lambda x:20*np.log10(np.sqrt((bp(x,300,5000)**2).mean())+1e-9); ex=np.zeros(len(M.b))
for a_,b_,n_ in spans:
    i0,i1=int(a_*SR),int(b_*SR); m_=f_((stem['vo']+stem['talk'])[i0:i1])-f_((stem['mus']+stem['kit']+stem['fx']+stem['loop'])[i0:i1]); d_=min(9,max(0,7.3-m_))*1.1; A,Rl=int(.06*SR),int(.26*SR); e_=np.zeros(len(ex)); e_[i0:i1]=d_; e_[i0:i0+A]=np.linspace(0,d_,A); e_[i1:i1+Rl]=d_*(.5+.5*np.cos(np.linspace(0,np.pi,Rl))); ex=np.maximum(ex,e_); print(n_.ljust(18),'voice above bed %.1f dB, extra duck %.1f'%(m_,d_))
for q in('mus','kit','fx','loop'): stem[q]=stem[q]*(10**(-ex/20))[:,None]
air=np.interp(t,[0,24.12,24.36,24.44,24.5,39.74,39.84,39.975,39.995,64],[1,1,.16,.16,1,1,.03,.03,1,1])[:,None]   # two breaths: after the big slam, and just before the tap
for q in('mus','kit','fx','loop'): stem[q]=stem[q]*air
mix=hp(sum(stem.values())[:NN],28); mix=mix+.38*hp(mix,3200,1); fade=np.ones(NN); q=int(.25*SR); fade[-q:]=np.cos(np.linspace(0,np.pi/2,q)); mix*=fade[:,None]; mix[:48]*=np.linspace(0,1,48)[:,None]
def limit(x,ceil):
    from scipy.ndimage import maximum_filter1d
    u=np.stack([resample_poly(x[:,c],4,1) for c in(0,1)],1); p=np.abs(u).max(1)[:len(x)*4].reshape(-1,4).max(1); g=np.minimum(1,ceil/np.maximum(p,1e-9)); L=int(.004*SR); g=-maximum_filter1d(-g,2*L+1); w=np.hanning(2*L+1); g=fftconvolve(g,w/w.sum(),'same'); return x*g[:,None]
tg=-14.0; gain=10**((tg-mt.integrated_loudness(mix))/20); out=mix
for _ in range(4): out=limit(mix*gain,10**(-1.5/20)); gain*=10**((tg-mt.integrated_loudness(out))/20)
print('LUFS %.2f'%mt.integrated_loudness(out),'gain %.2f dB'%(20*np.log10(gain)),'limited samples %.2f%%'%(100*(np.abs(mix*gain).max(1)>10**(-1.5/20)).mean())); sf.write(H+'/next.wav',out,SR,subtype='PCM_24'); np.savez_compressed(H+'/stems.npz',**{k:(v[:NN]*gain).astype(np.float32) for k,v in stem.items()})
