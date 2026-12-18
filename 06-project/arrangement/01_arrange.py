from pathlib import Path
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
S=44100; U=15/130; B=16*U; T=60; N=S*T; first=.74; t0=4.904
root=Path(__file__).resolve().parent
out=root/'generated'/'standard'
out.mkdir(parents=True,exist_ok=True)
def sec(a):return round(a*S)
def time(d):return np.arange(sec(d))/S
def env(t,a,b):return np.clip((t-a)/(b-a),0,1)
def cut(x,hp=0,lp=0,order=2):
 if hp:x=sosfiltfilt(butter(order,hp,btype='highpass',fs=S,output='sos'),x)
 if lp:x=sosfiltfilt(butter(order,lp,fs=S,output='sos'),x)
 return x
def sine(x):return np.sin(2*np.pi*x)
def hz(m):return 440*2**((m-69)/12)
d,b,o=[sf.read(root/'input'/(n+'.wav'))[0][:sec(15.97)] for n in ['drums','bass','other']]
d=cut(d,28);b=cut(b,38,1400);o=cut(o,125)
stems=np.zeros((5,N,2),dtype=np.float32)
def at(k,j=0):return first+k*B+j*U
def put(i,t,x,g=1,p=0):
 a=sec(t);n=min(len(x),N-a)
 if n<=0:return
 stems[i,a:a+n]+=x[:n,None]*np.array([np.sqrt(1-p),np.sqrt(1+p)])*g
def sliceof(y,k,pre=.011):
 a=sec(t0+B*k-pre);x=y[a:a+sec(B)].copy()
 edge=sec(.004)
 x[:edge]*=np.linspace(0,1,edge);x[-edge:]*=np.linspace(1,0,edge)
 return x
def sample(y,k,j,l,lead=.008):
 a=sec(t0+(16*k+j)*U-lead);x=y[a:a+sec(l+lead)].copy()
 edge=sec(.002)
 x[:edge]*=np.linspace(0,1,edge);x[-edge*5:]*=np.linspace(1,0,edge*5)
 return x
kick=sample(d,1,4,.218)
sn=sample(d,1,8,.218)
tick=sample(d,2,5,.071)
hat=sample(d,2,4,.09)
rng=np.random.default_rng(122)
def noise(d,h,l):return cut(rng.normal(size=sec(d)),h,l)
def rise(t,length,g):
 z=time(length);x=noise(length,2000,11500)*(z/length)**3*env(z,length,length-.008)
 put(2,t-length,x,g)
def crash(t,g):
 z=time(1.9)
 for p in [-.56,.56]:
  x=noise(1.9,5700,14500)*np.exp(-3.4*z)*env(z,0,.004)
  put(2,t,x,g,p)
def bell(t,m,g,p,dur=.26):
 z=time(.73);f=hz(m)
 a=z*f
 y=(sine(a+.155*sine(a*2.001)*np.exp(-23*z))+.31*sine(a*2.005)+.085*sine(3*a))*env(z,0,.004)*np.exp(-5.8*z)*np.exp(-np.maximum(z-dur,0)*28)
 put(4,t,y,g,p);put(4,t+3*U,y,g*.22,-p);put(4,t+6*U,y,g*.09,p)
# Only the first six instrumental bars are used.
x=d[sec(t0-first):sec(t0-.008)]
put(2,0,x*env(np.arange(len(x))/S,0,.08),.78)
for bar in range(32):
 k=bar%4
 idx=4+k if k<2 and bar in [4,5,8,9,12,13,20,21,24,25,28,29] else k
 t=at(bar); q=bar//4
 end=bar==31
 drumindex=2 if k==0 and bar>0 else k
 dr=sliceof(d,drumindex)
 z=np.arange(len(dr))/S-.011
 def window(j,tail):
  a=z-j*U
  return env(a,-.009,-.002)*env(a,tail,tail-.023)
 kicks=([0],[4,14],[0],[4,10,14])[k]
 snares=([8],[8],[8,10],[8,12,13])[k]
 km=sum(window(j,.218) for j in kicks)
 sm=sum(window(j,.19) for j in snares)
 if k==0 and bar>0:sm+=window(10,.19)
 sm=np.minimum(sm,1-km)
 g=env(z,8*U-.01,8*U-.08) if end else np.ones_like(z)
 if bar==19:g*=env(z,12*U,12*U-.034)
 if bar==23:g*=env(z,14*U,14*U-.025)
 put(0,t-.011,dr*km*g,.58)
 put(1,t-.011,dr*sm*g,.86)
 put(2,t-.011,dr*(1-km-sm)*g,1.13)
 if bar in [9,13,17,21,25,29]:put(0,at(bar,0)-.008,kick,.41)
 if bar in [10,14,22,26,30]:put(0,at(bar,6)-.008,kick,.44)
 if bar in [7,15,23,27]:
  for j,vel in [(9,.19),(11,.26),(13,.20),(14,.32),(15,.44)]:
   if bar==23 and j>13:continue
   put(1,at(bar,j)-.008,sn,vel,.14*(-1)**j)
 if 8<=bar<=15 or 20<=bar<=30:
  for j in [2,6,10,14]:
   if bar==23 and j==14:continue
   put(2,at(bar,j)-.008,hat,.93 if j%8==2 else 1.3,.36 if j%8==2 else -.36)
   z1=time(.09);put(2,at(bar,j),noise(.09,6800,14000)*np.exp(-65*z1),.035,.39 if j%8==2 else -.39)
 if bar in [16,17,18,19,20,21,22,24,26,28,30]:
  for j in [3,6,9,12]:
   if bar==19 and j==12:continue
   put(2,at(bar,j)-.008,tick,.87 if j==9 else .6,.32*(-1)**j)
 bass=sliceof(b,idx)
 layer=sliceof(o,idx)
 # Match levels across the phone recording.
 bass*=.143/np.std(bass)
 layer*=.139/np.std(layer)
 if bar in [16,17]:
  layer=cut(layer,lp=530)*(.16 if bar==16 else .29)
 if bar in [18,19]:layer=cut(layer,lp=760)*.62
 if 20<=bar<=23:layer=cut(layer,lp=[810,1050,1510,2600][bar-20])
 if q in [2,3,6,7]:
  layer=layer+.35*cut(layer,1100)
 if bar in [23,19,31]:
  fade=({19:12,23:14,31:8}[bar])*U
  layer*=env(z,fade,fade-.07);bass*=env(z,fade,fade-.05)
 for j in kicks:
  duck=1-.32*window(j,.12)
  bass*=duck;layer*=1-(1-duck)*.6
 put(3,t-.011,bass,1 if q!=4 else .89)
 put(4,t-.011,layer,1 if q!=0 else .96)
 if bar in [8,9,10,11,12,13,14,15,21,22,24,25,26,27,28,29,30]:
  seq=[[(6,75),(9,77),(12,79)],[(3,77),(10,74),(12,70)],[(6,70),(9,75),(12,77)],[(0,75),(6,72),(9,70)]][k]
  if bar in [8,9,21,22]:seq=seq[-2:]
  if bar in [14,26,30]:seq=[(3,70),(6,74),(9,77),(12,79)]
  for j,m in seq:
   bell(at(bar,j),m,.071 if bar<24 else .094,.24*(-1)**j)
 if 24<=bar<=30 or 12<=bar<=15:
  # A soft brighter layer following the short chord hits.
  for j in [0,3,6,9,12]:
   zz=time(.36);e=env(zz,0,.008)*np.exp(-7*zz)*env(zz,.355,.208)
   for m in [[63,70,72],[62,65,70],[62,65,70],[63,67,70]][k]:
    for p in [-.7,.7]:
     a=hz(m)*(1+p*.007)*zz
     y=sum(sine(a*i)/i for i in [1,2,3,4,5,6])
     put(4,at(bar,j),y*e,.017 if bar>=24 else .011,p)
for j in [8,16,24]:
 rise(at(j),B*.77,.084 if j!=16 else .056)
 crash(at(j),.043 if j!=16 else .024)
for j in [4,12,20,28]:crash(at(j),.021)
# Finish on a single C-minor hit with a finite tail.
end=at(31,8)
put(0,end-.008,kick,.69)
put(1,end-.008,sn,.52)
crash(end,.05)
for i,y,level in [(3,b,.159),(4,o,.175)]:
 x=sliceof(y,3);x*=level/np.std(x)
 z=np.arange(len(x))/S-.011
 x*=env(z,.346,.253)
 put(i,end-.011,x)
z=time(T-end)
put(3,end,sine(z*hz(36))*.14*np.exp(-4*z)*env(z,0,.055))
for m in [55,60,63,70,75]:
 for p in [-.69,.69]:
  put(4,end,sine(z*hz(m)*(1+p*.005))*.052*env(z,0,.01)*np.exp(-3.5*z),1,p)
for m in [72,75,79]:bell(end,m,.079,.27)
for i in [1,4]:
 y=stems[i].copy()
 for delay,p,gain in [(.014,0,.072),(.021,1,.068),(.042,0,.04),(.054,1,.045),(.087,0,.032),(.098,1,.033),(.17,1,.022),(.19,0,.02)]:
  n=sec(delay);stems[i,n:,p]+=y[:-n,1-p]*gain*1.38
stems[:,-sec(.16):]*=np.linspace(1,0,sec(.16))[None,:,None]
mix=stems.sum(0)
peak=maximum_filter1d(abs(mix).max(1),size=sec(.028))
gain=uniform_filter1d(np.minimum(1.12,.84/np.maximum(peak,.0001)),size=sec(.013))
stems*=gain[None,:,None]
mix=stems.sum(0)
sf.write(out/'We-Rock-60s.wav',mix,S,subtype='PCM_24')
for i,x in enumerate(stems):sf.write(out/('layer%d.wav'%i),x,S,subtype='PCM_24')
print('peak',abs(mix).max(),'rms',mix.std(),'stereo',np.corrcoef(mix.T)[0,1])
for i in range(32):
 x=stems[:,sec(at(i)):sec(at(i+1))]
 print(i+1, np.round(20*np.log10(x.std(axis=(1,2))),1),round(20*np.log10(x.sum(0).std()),2))
