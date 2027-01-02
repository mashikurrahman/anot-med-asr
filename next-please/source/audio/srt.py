import json,sys
L={r['id']+'@%.2f'%r['b']:r for r in json.load(open('lines.json'))}; r=sorted(L.values(),key=lambda x:x['t'])
T=[('Doctor: Next, please.',2.0,3.9),('Every clinic day has a beat.',4.5,8.2),('Doctor: Next, please.',8.5,10.1),('[hiccup]',10.4,13.8),('Doctor: Next, please.',14.5,16.1),('[squeak]',16.15,19.0),('Doctor: Next!',19.36,20.25),('Patient: Ahem.',20.3,21.3),('In here, take your time.',25.0,28.6),('Patient: Is that...?',29.7,31.0),('Doctor: That’s the heartbeat.',31.05,33.9),('And in between?',34.4,36.1),('Sign.',36.28,37.4),('Copy & Next.',37.5,39.9),('One tap copies the note,',40.25,42.95),('and opens the next patient.',43.0,46.3),('Doctor: Next, please.',46.46,48.6),('Copy & Next keeps it going.',49.75,53.2),('Everyone: Next, please!',54.5,56.3),('Anot Health.',56.45,58.3),('Book a demo today.',58.5,61.0),('[hiccup] [knock, knock]',61.4,63.9)]
f=lambda b:(lambda m:'%02d:%02d:%02d,%03d'%(m//3600000,m//60000%60,m//1000%60,m%1000))(int(round(b*500)))
open(sys.argv[1],'w').write('\n'.join('%d\n%s --> %s\n%s\n'%(i+1,f(a),f(z),t) for i,(t,a,z) in enumerate(T)))
for x in r: print(x['id'],x['b'],'%.2f'%(x['b']+x['d']*2),end=' | ')
assert all(T[i][2]<=T[i+1][1] for i in range(len(T)-1))
