import soundfile as sf, numpy as np, re, sys
V='/home/user/sgossner/vsco-2-ce/'; N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def f0(f, guess):
    a,sr=sf.read(f); a=a.mean(1) if a.ndim>1 else a; i=np.argmax(np.abs(a)); a=a[i+int(.05*sr):i+int(.35*sr)]; a=a*np.hanning(len(a)); X=np.abs(np.fft.rfft(a,1<<18)); fr=np.fft.rfftfreq(1<<18,1/sr); best=[]
    for o in (-1,0,1,2):
        g=guess*2.**o; s=0
        for h in range(1,7):
            m=(fr>g*h*.97)&(fr<g*h*1.03); s+=np.log(X[m].max()+1e-9) if m.any() else 0
        sub=(fr>g*.47)&(fr<g*.53); best.append((s/6-.0*np.log(X[sub].max()+1e-9),o,np.log(X[(fr>g*.97)&(fr<g*1.03)].max()+1e-9)))
    p=fr[np.argmax(X)]; return p,sr
for f in ['Strings/Violin Section/susVib/VlnEns_susVib_A3_v1.wav','Strings/Violin Section/Spic/VlnEns_Spic_A3_v2_rr1.wav','Strings/Viola Section/susvib/ViolaEns_susvib_A3_v1_1.wav','Strings/Viola Section/spic/Violas_spic_A3_v2_rr1.wav','Strings/Cello Section/susvib/susvib_A2_v1_1.wav','Strings/Cello Section/spic/spic_A2_v2_RR1.wav','Strings/Cello Section/pizzT/pizzT_A2_v2_RR1.wav','Strings/Solo Contrabass/SusVib/BKCtbss_SusVib_A1_v1_rr1.wav','Strings/Solo Contrabass/Pizz/BKCtbss_Pizz_A1_v1_rr1.wav','Strings/Harp/KSHarp_A4_mf.wav','Percussion/Glock/glock_medium_C6.wav','Percussion/Marimba/Marimba_hit_Outrigger_C4_loud_01.wav','Keys/Upright Nr1/UR1_C4_mf_RR1.wav','Keys/Upright Piano/Player_dyn1_rr1_016.wav']:
    m=re.search(r'_([A-G])(#?)(\d)_|_([A-G])(#?)(\d)\.wav',f); n=60
    if m: g=[x for x in m.groups() if x is not None]; n=12+12*int(g[-1])+N[g[0]]+(1 if '#' in g else 0)
    p,sr=f0(V+f,440*2**((n-69)/12)); d,_=sf.read(V+f); print(f.split('/')[-1],'named',n,'peak',round(p,1),'midi',round(69+12*np.log2(p/440),2),'len',round(len(d)/sr,2),'peakamp',round(np.abs(d).max(),3))
