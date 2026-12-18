import numpy as np,soundfile as sf,cv2,subprocess,math,json,sys
from PIL import Image, ImageDraw,ImageFont
from pathlib import Path
import os
out=Path(__file__).resolve().parent/'generated'/'louder'
os.chdir(out)
ff='ffmpeg'
W,H=1600,900
bg='#F9F7EF';ink='#1A1A1B'
colors=['#FF6036','#AF8BFA','#FFCE27','#538AFF','#31C696']
names=['咚','啪','哒','嗡','弹']
subs=['重重落地的大鼓','像拍手的脆响','细碎的小敲击','低低震动的声音','会变调的弹跳声']
xs=[200,500,800,1100,1400]
Y=316
stamps=[0,.74+8*24/13,.74+16*24/13,.74+20*24/13,.74+24*24/13,.74+31.5*24/13]
cues=['先听「咚」和「啪」怎样轮流出现','留意「弹」上面新加的几颗亮音','旋律退后了，仔细听鼓和小敲击','一层一层加回来，准备一起落下','五种声音合在一起，跟着拍手试试','最后一击，让声音慢慢散开']
def font(n,kind='cn'):
 return ImageFont.truetype('C:/Windows/Fonts/'+{'cn':'msyhbd.ttc','light':'msyh.ttc','en':'arialbd.ttf','bold':'impact.ttf'}[kind],n)
def bgr(s):return tuple(bytes.fromhex(s[1:]))[::-1]
def cv(p):return cv2.cvtColor(np.asarray(p),cv2.COLOR_RGB2BGR)
def text(d,x,y,s,n=24,kind='cn',color=ink,anchor='mm'):
 d.text((x,y),s,font=font(n,kind),fill=color,anchor=anchor)
mix=[]
for i in range(5):
 a=sf.read('layer%d.wav'%i,dtype='float32')[0]
 mix.append(np.sqrt(np.mean(a.reshape(-1,147,2)**2,axis=(1,2))))
a=np.array(mix)
strength=np.clip(a/(np.percentile(a,99.6,axis=1)[:,None]+.0001),0,1)
amp=np.max(strength.reshape(5,1800,10),axis=2)
for j in range(1,1800):amp[:,j]=np.maximum(amp[:,j],amp[:,j-1]*[.80,.75,.71,.77,.72])
amps=np.rint(amp**.78*24).astype(int)
base=Image.new('RGB',(W,H),bg)
d=ImageDraw.Draw(base)
text(d,57,64,'WE ROCK',66,'bold',anchor='lm')
d.line((337,32,337,99),fill=ink,width=2)
text(d,366,66,'前奏再来一分钟',38,anchor='lm')
text(d,1542,63,'60 秒纯音乐    /    五种声音',24,'cn',anchor='rm')
d.line((57,126,1543,126),fill=ink,width=3)
for i,x in enumerate(xs):
 if i:d.line((x-150,207,x-150,530),fill='#D5D3CB',width=2)
 text(d,x,470,names[i],48)
 text(d,x,524,subs[i],24,'light')

text(d,1540,872,'每行的波纹越高，这种声音越响',20,'light','#5F5C55','rm')
x0,x1=135,1540; L=x1-x0
for j in range(7):
 x=round(x0+j*L/6)
 text(d,x,593,('0:%02d'%(10*j)) if j!=6 else '1:00',19,'en','#5F5C55')
 d.line((x,620,x,849),fill='#D5D3CB',width=1)
for i,c in enumerate(colors):
 y=645+i*45
 text(d,77,y,names[i],24)
 d.line((x0,y,x1,y),fill='#D3D1CB',width=1)
 heights=np.max(strength[i].reshape(900,20),axis=1)**.68*17
 for j,v in enumerate(heights):
  x=x0+round(j*L/900)
  if v>=.9:d.line((x,y-round(v),x,y+round(v)),fill=c,width=2)
for t in stamps[1:-1]:
 x=x0+round(t/60*L)
 for y in range(621,850,10):d.line((x,y,x,y+4),fill='#8C8A7E',width=1)
base.save('base.png')
base=cv(base)
def sprite(i,q):
 f=q/24;col=colors[i];S=3
 b=Image.new('RGB',(270*S,250*S),bg);g=ImageDraw.Draw(b)
 def pts(a):return [(round((x+135)*S),round((y+125)*S)) for x,y in a]
 def line(a,w=4,c=ink):
  g.line(pts(a),fill=c,width=w*S,joint='curve')
 def poly(a,c,w=4):
  g.polygon(pts(a),fill=c)
  if w:line(a+[a[0]],w)
 def box(x,y,w,h,r,c,stroke=4):
  g.rounded_rectangle(pts([(x-w/2,y-h/2),(x+w/2,y+h/2)]),int(r*S),fill=c,outline=ink,width=stroke*S)
 def oval(x,y,w,h,c,sw=4):g.ellipse(pts([(x-w,y-h),(x+w,y+h)]),fill=c,outline=ink,width=sw*S)
 def streaks(x,y,sign):
  if f<.23:return
  for j in [-1,0,1]:
   line([(x+sign*6,y+8*j),(x+sign*(9+15*f),y+j*(10+12*f))],3)
 if i==0:
  r=74+25*f
  oval(4,10,r,r,ink);oval(0,0,r,r,col)
  oval(0,0,r*.79,r*.79,'#FF875A')
  oval(0,0,r*.42,r*.42,ink)
  oval(0,0,r*(.15+.12*f),r*(.15+.12*f),bg,0)
  for a in range(0,360,45):
   v=np.deg2rad(a)
   oval(.89*r*np.cos(v),.89*r*np.sin(v),3.6,3.6,ink,0)
 if i==1:
  for sign in [-1,1]:
   h=22+33*(1-f);p=[(-84,h+3),(84,h-14),(94,h+19),(-74,h+36)]
   p=[(x,sign*y) for x,y in p]
   poly([(x+5,y+6) for x,y in p],ink);poly(p,col)
   for x in [-55,-12,31,74]:line([(x-10,sign*(h-x*.1+3)),(x+2,sign*(h-x*.1+21))],5)
  for sign in [-1,1]:streaks(sign*94,0,sign)
 if i==2:
  line([(0,-81),(0,94)],6);box(0,89,76,10,4,ink)
  for h in [24,-28+37*f]:
   oval(3,h+5,91,23,ink);oval(0,h,91,23,col)
   oval(0,h-5,29,11,'#FFE989',3)
   line([(-68,h),(-43,h)],3)
  line([(0,-79),(0,-20+33*f)],5);box(0,-80,26,10,4,ink)
  for sign in [-1,1]:streaks(sign*91,-8,sign)
 if i==3:
  for j in range(-3,4):
   h=24+(1-abs(j)/4)*(46+94*f)+np.sin(j*1.75+f*5)*17
   x=j*28
   box(x+4,6,24,h,12,ink)
   box(x,0,24,h,12,col,3)
 if i==4:
  for j in range(-2,3):
   a=math.radians(j*(15+5*f))
   p=[]
   h=136+19*math.cos(j*1.6)+f*31
   for x,y in [(-13,-h),(13,-h),(9,-14),(-9,-14)]:
    p.append((math.cos(a)*x-math.sin(a)*y,83+math.sin(a)*x+math.cos(a)*y))
   poly([(x+3,y+4) for x,y in p],ink);poly(p,col)
   oval(math.sin(a)*(h-16),83-math.cos(a)*(h-16),4,4,ink,0)
  oval(0,65,28,27,ink);oval(0,65,13,13,bg,0)
 return cv(b.resize((270,250),Image.Resampling.LANCZOS))
sprites=np.stack([[sprite(i,q) for q in range(25)] for i in range(5)])
cv2.imwrite('sprites.png',np.vstack([np.hstack([sprite for sprite in row]) for row in sprites]))
def caption(t):
 b=Image.new('RGB',(1480,57),bg);g=ImageDraw.Draw(b)
 idx=sum(t>=a for a in stamps)-1
 text(g,0,30,cues[idx],29,anchor='lm')
 text(g,1480,30,'%02d:%02d  /  01:00'%(int(t)//60,int(t)%60),28,'en',anchor='rm')
 return cv(b)
captions=[caption(t) for t in np.arange(0,60,.1)]
def frame(n):
 im=base.copy()
 for i,x in enumerate(xs):im[Y-125:Y+125,x-135:x+135]=sprites[i,amps[i,n]]
 im[141:198,60:1540]=captions[n//3]
 pos=x0+round(n/1800*L)
 cv2.line(im,(pos,621),(pos,847),bgr(ink),3,cv2.LINE_AA)
 cv2.fillConvexPoly(im,np.array([[pos-8,615],[pos+8,615],[pos,628]],np.int32),bgr(ink),cv2.LINE_AA)
 return im
cv2.imwrite('review.png',cv2.resize(frame(490),(1200,675),interpolation=cv2.INTER_AREA))
Path('motion.json').write_text(json.dumps(dict(amps=amps.tolist(),stamps=stamps,cues=cues)),encoding='utf8')
if 'run' in sys.argv:
 p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1600x900','-r','30','-i','-','-i',str(out/'We-Rock-60s.wav'),'-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',str(out/'We-Rock-Visual.mp4')],stdin=subprocess.PIPE)
 for j in range(1800):p.stdin.write(frame(j).data)
 p.stdin.close();assert p.wait()==0

