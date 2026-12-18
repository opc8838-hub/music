from pathlib import Path
import numpy as np
import soundfile as sf
import json
import scipy.signal as sig
root=Path(__file__).resolve().parent/'generated'
base=root/'film'
base.mkdir(exist_ok=True)
p=root/'louder'
s=44100
x,s=sf.read(p/'We-Rock-60s.wav',frames=30*s)
layers=np.array([sf.read(p/f'layer{i}.wav',frames=30*s)[0] for i in range(5)])
assert abs(layers.sum(0)-x).max()<1e-5
t=np.arange(len(x))/s
# Keep the last clap and release the final 52 ms.
g=np.cos(np.clip((t-29.947)/.052,0,1)*np.pi/2)**2
x*=g[:,None]
layers*=g[None,:,None]
sf.write(base/'audio.wav',x,s,subtype='PCM_24')
rms=np.sqrt(np.mean(layers.reshape(5,9000,-1)**2,axis=2))
# Match the 20-second cut by keeping its normalization window.
# Envelope follower, 300 Hz. The five releases preserve quick and slow sounds.
val=np.clip(rms/np.percentile(rms[:,:6000],99.7,axis=1)[:,None],0,1)**.78
release=np.exp(-1/300/np.array([.137,.083,.044,.091,.078]))
for j in range(1,9000):val[:,j]=np.maximum(val[:,j],val[:,j-1]*release)
v=sig.resample_poly(val,1,5,axis=1).clip(0,1)
# The keys layer contains pitched stabs besides the synthesized bell notes.
# Determine sustained peaks on a keyboard spanning Bb3 to C6.
a=layers[4].mean(1)
f,ts,z=sig.stft(a,fs=s,nperseg=4096,noverlap=4096-735,nfft=8192)
bands=[]
for m in range(58,85):
 freq=440*2**((m-69)/12)
 bands.append(abs(z[np.argmin(abs(f-freq)),:1800]))
bands=np.array(bands)
bands[bands<np.maximum(.017,bands.max(0)*.44)]=0
peaks=(bands/np.percentile(bands[:,:1200],99.85)).clip(0,1)
amps=np.sqrt(np.mean(x.reshape(3000,-1)**2,axis=1))**.79
wave=np.maximum.reduceat(amps,np.floor(np.arange(520)*3000/520).astype(int))
wave/=wave.max()
data={'levels':v,'wave':wave,'keys':peaks}
(base/'signals.js').write_text('const signals='+json.dumps({k:np.rint(v*255).astype(int).tolist() for k,v in data.items()},separators=(',',':'))+';')
print('peak',np.max(abs(x)),v.shape)
