# how far each sound lands from its picture beat
import numpy as np
st=np.load('stems.npz'); a=(st['mus']+st['kit']+st['fx']+st['loop']).mean(1); sr=48000; h=96
e=np.sqrt(np.convolve(a**2,np.ones(192)/192,'same')[::h]); d=np.diff(np.log(e+1e-3),prepend=0); d=np.convolve(d,np.ones(3)/3,'same'); o=[]
for n,b in {'knock 2':.5,'Next':2,'please':2.95,'cane':5,'slam 1':8,'hic':11.5,'slam 2':14,'squeak':16.75,'slam 3':19,'Next!':19.4,'slam 7':23.9,'heart':29,'heart 2':31,'signed':37.22,'TAP':40,'tap 2':46.5,'tap 3':47,'all doors':48,'slam':53,'last slam':54,'Next, ':54.5,'please. ':55.25,'name':56,'last hic':61.5,'knock':62.5,'knock ':63}.items():
    i=int(b*.5*sr/h); w=d[max(0,i-40):i+41]; o.append('%s %+d'%(n,(int(np.argmax(w))-min(40,i))*h/sr*1000))
print('ms: '+' | '.join(o))
