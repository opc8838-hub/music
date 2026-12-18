import numpy as np,soundfile as sf
from pathlib import Path
from scipy.ndimage import maximum_filter1d,uniform_filter1d
root=Path(__file__).resolve().parent/'generated'
src=root/'standard'
out=root/'louder'
out.mkdir(exist_ok=True)
a,S=sf.read(src/'We-Rock-60s.wav')
n=5*S
t=np.arange(n)/S
target=10**(np.interp(t,[0,.22,.45,.71,.74,2.2,5],[10,8,6,3,2.5,2.5,0])/20)
peak=maximum_filter1d(np.max(abs(a[:n]),axis=1)*target,size=439)
gain=target*uniform_filter1d(np.minimum(1,.878/np.maximum(peak,.0001)),size=345)
m=a.copy()
m[:n]*=gain[:,None]
sf.write(out/'We-Rock-60s.wav',m,S,subtype='PCM_24')
for i,j in [(0,.73),(.74,1.65),(.74,3),(0,5)]:
 r=slice(round(i*S),round(j*S))
 print(i,j,20*np.log10(m[r].std()/a[r].std()))
print('peak',np.max(abs(m)), 'unchanged',np.array_equal(sf.read(out/'We-Rock-60s.wav')[0][n:],a[n:]))
check=0
for i in range(5):
 p=f'layer{i}.wav'
 x=sf.read(src/p)[0]
 x[:n]*=gain[:,None]
 print(i,np.max(abs(x)))
 check=check+x
 sf.write(out/p,x,S,subtype='PCM_24')
print('stems max err',abs(check-m).max())
