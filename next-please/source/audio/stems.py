import numpy as np
st=np.load('stems.npz')
for a,b,n in ((0,4,'knock'),(4,8,'Harold'),(10,14,'Mia'),(16,19,'Jo'),(20,24,'montage'),(24.2,28,'visit'),(28,34,'heart'),(34.4,40,'between'),(40,45.5,'tap'),(45.5,48,'list'),(48,53,'all'),(53,56,'slams'),(56,61,'name'),(61,64,'end')): print(n.ljust(9),' '.join('%s %5.1f'%(k,20*np.log10(np.sqrt((st[k][int(a*.5*48000):int(b*.5*48000)]**2).mean())+1e-9)) for k in st.files))
