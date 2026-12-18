// B2W — Sound in Motion. A deterministic 30-second composition, t in seconds.
const canvas = document.querySelector('canvas');
const c = canvas.getContext('2d', {alpha:false});
const design = {
  text:'B2\nW', font:'stg:cellmotion-square', fontSize:1, fontHeight:.80,
  tracking:.015, extraBold:.015, lineHeight:1.22, background:'#000000',
  metalTint:'#c1c8cb', coolTint:'#8bc4ff', warmTint:'#ffdbad',
  bevel:.07, shine:1, lightWidth:.28, lightAmplitude:.28, lightSpeed:1.5,
  direction:'forward', revealMode:'scan', writeDuration:1.50, sweep:3.6, hold:.6
};
const params = {...design};
const beat = 60/130, first=.74;
// Bell attacks from the arrangement, with the reflection's horizontal position and row.
const notes = [
  [16.54769,77,'F5',.19,0],[16.89385,79,'G5',.71,0],
  [18.50923,74,'D5',.32,1],[18.74,70,'B♭4',.72,1],
  [19.89385,70,'B♭4',.32,1],[20.24,75,'E♭5',.42,0],[20.58615,77,'F5',.85,0],
  [21.04769,75,'E♭5',.76,0],[21.74,72,'C5',.54,1],[22.08615,70,'B♭4',.28,1],
  [23.58615,75,'E♭5',.12,0],[23.93231,77,'F5',.40,0],[24.27846,79,'G5',.85,0],
  [25.08615,77,'F5',.81,0],[25.89385,74,'D5',.62,1],[26.12462,70,'B♭4',.31,1],
  [26.93231,70,'B♭4',.28,1],[27.27846,74,'D5',.46,1],
  [27.62462,77,'F5',.56,0],[27.97077,79,'G5',.88,0],
  [28.43231,75,'E♭5',.81,0],[29.12462,72,'C5',.55,1],[29.47077,70,'B♭4',.31,1]
];
const clamp = a=>Math.min(1,Math.max(0,a));
const fade = a=>clamp(a)**2*(3-2*clamp(a));
const pad = (n,d=2)=>String(n).padStart(d,'0');
const white='#f3f5f6', grey='#a2a6a9', dim='#73797d', ice='#daedff';
let paper=false,ink=white;
function type(s,x,y,size=22,col=ink,align='left',spacing=0){
  c.font=size+'px Consolas, "Courier New", monospace';
  c.letterSpacing=spacing+'px'; c.textBaseline='middle'; c.textAlign=align;
  c.fillStyle=col; c.fillText(s,x,y);
}
function line(x,y,u,v,col=dim,w=1){
  c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.strokeStyle=col;c.lineWidth=w;c.stroke();
}
function grad(x,y,u,v,colors){
  const g=c.createLinearGradient(x,y,u,v);
  colors.forEach((a,i)=>g.addColorStop(i/(colors.length-1),a));return g;
}
function path(x,w,fn,col,lw=1,dx=1){
  c.beginPath(); for(let j=0;j<=w;j+=dx)c.lineTo(x+j,fn(j));
  c.strokeStyle=col;c.lineWidth=lw;c.stroke();
}
function label(s,x,y){type(s,x,y,23,ink,'left',2.4)}
const tracks=signals.levels.map(a=>a.map(n=>n/255));
// Locate real hits on the 130 bpm grid, ignoring tails between consecutive hits.
const hits=[];
function attack(track,n){
  const peak=Math.max(...track.slice(n,n+4));
  return peak>.55 && peak-Math.min(track[n-3],track[n-2])>.16 ? peak:0;
}
for(let j=0;first+j*beat/4<30;j++){
  const at=first+j*beat/4, n=Math.round(at*60);
  const drum=attack(tracks[0],n),clap=attack(tracks[1],n);
  const chord=[0,3,6,9,12].includes(j%16)?Math.max(...tracks[4].slice(n,n+7)):0;
  if(drum||clap||chord)hits.push({at,drum,clap,chord});
}
// Keep the reflection moving between beats. A smooth position curve adds momentum.
function pulse(age,rise,tail){
  return fade(1+age/rise)*(1-fade(age/tail));
}
// The opening clap and the next bass note frame a short white cut after the reveal.
const whiteCuts=[[first+2*beat,first+2.25*beat]];
// Alternate on consecutive strong kicks and claps for the rest of the track.
const accents=hits.filter(h=>Math.max(h.drum,h.clap)>=.65);
for(let i=1;i<accents.length;i++){
  const a=accents[i-1].at,b=accents[i].at;
  if(b-a>beat/2+.001)continue;
  whiteCuts.push([a,b]);
  i++;
}
function lightAt(t) {
  const cruise=1/2.1;
  let travel=cruise*t,rate=cruise,thump=0,snap=0,strike=0,sweep=0;
  let arc=[0,0,.023];
  // Integrate the speed envelope so a fast attack never resets the ribbon position.
  const area=u=>u*u*u*(1-.5*u);
  function push(age,rise,tail,peak){
    const up=clamp(1+age/rise),down=clamp(1-age/tail);
    travel+=peak*(rise*area(up)+tail*(.5-area(down)));
    rate+=peak*fade(up)*fade(down);
  }
  for(const h of hits){
    const age=t-h.at;
    if(age<-.085)break;
    if(h.drum)push(age-.030,.043,.126,2.85*h.drum);
    if(h.clap)push(age-.020,.032,.080,2.55*h.clap);
    if(age>.29)continue;
    // Sweep a narrow reflection across the bevel without changing the main wave.
    const tail=h.drum?.155:.112;
    const power=(h.drum||h.clap)*pulse(age-.012,.020,tail);
    if(power>arc[0]){
      const u=clamp(age/tail);
      arc=[power,-.32+.56*u,h.drum?.024:.017];
    }
    thump+=h.drum*pulse(age-.035,.105,.25);
    strike+=h.chord*pulse(age-.038,.12,.25);
    const flash=h.clap*pulse(age-.024,.064,.172);
    if(flash>snap){
      snap=flash;
      sweep=fade((age+.04)/.26);
    }
  }
  return {travel,rate,thump,snap,strike,sweep,arc};
}
// The meter still follows individual notes. The broad reflection follows the phrase.
const smoothBass=tracks[3].map((_,i,a)=>{
  let sum=0;
  for(let j=-8;j<=8;j++)sum+=a[Math.max(0,Math.min(i+j,a.length-1))]*(9-Math.abs(j));
  return sum/81;
});
function signal(n,t){
  const [kick,snare,hat,bass,keys]=tracks.map(a=>a[n]);
  const note=notes.findLast(a=>t>=a[0]-.003 && t<a[0]+.51);
  const glow=note?Math.exp(-Math.max(0,t-note[0])*6.3):0;
  const {travel,rate,thump,snap,strike,sweep,arc}=lightAt(t);
  const flow=params.lightAmplitude+.025*(smoothBass[n]-.55)+.024*thump+.006*strike;
  const accent=note?pulse(t-note[0]-.05,.05,.18):0;
  const light=whiteCuts.some(([a,b])=>t>=a-1/120 && t<b-1/120);
  return {kick,snare,hat,bass,keys,flow,note,glow,speed:rate*params.lightSpeed*1.4,
    scene:{...params,background:light?'#ffffff':design.background,lightAmplitude:flow,phase:(.09+travel*params.lightSpeed/1.5)%1,
    lightWidth:params.lightWidth-.02+.082*thump+.018*strike+.036*accent,
    shine:params.shine*(.96+.39*thump+.10*strike),
    sound:[thump,snap*.41,sweep,hat*.7],arc,
    note:note?[note[3],note[4],accent,note[4]]:[0,0,0,0]}};
}
function logo(t,s,k){
  const w=Math.round(866*k),h=Math.round(626*k);
  const scale=1+s.scene.sound[0]*.003;
  c.save();c.setTransform(scale,0,0,scale,943*k-w*scale/2,425*k-h*scale/2);
  MetallicTextRenderer.draw(c,s,t,w,h);
  c.restore();
}
function code(t,s){
  label('01  /  SOURCE CODE',62,138);
  const rows=[
    'const metal = {',
    '  text: "'+params.text.replace(/\n/g,'')+'",',
    '  flow: '+params.lightAmplitude.toFixed(2)+',',
    '  speed: '+params.lightSpeed.toFixed(2),
    '}',
    '',
    'const kick = audio.kick',
    'const bass = audio.bass',
    'const keys = audio.keys',
    '',
    'light.push(kick, 2.85)',
    'light.push(audio.snare, 2.55)',
    'light.follow(keys)',
    'render(metal)',
    '',
    'const note = keys.current',
    'light.focus(note)',
    'frame.draw()',
    '',
    'const hits = kick+audio.snare',
    'if (paired(hits)) {',
    '  paper = !paper',
    '  ink = paper ? black',
    '              : white',
    '}',
    '',
    'light.focus(keys.current)',
    'metal.flow(light.phase)',
    'frame.draw()'
  ];
  const times=[0,.93,1.91,2.88,3.95,4.18,4.41,6.11,7.86,9.54,9.8,11.78,13.64,14.99,15.7,15.94,17.62,18.85,
    19.77,20.12,21.51,22.43,23.59,24.74,25.66,26.12,26.36,27.97,29.12,29.82];
  const cur=Math.min(rows.length-1,times.findLastIndex(a=>t>=a));
  let roll=0;
  for(let i=14;i<=cur;i++)roll+=fade((t-times[i])/.32);
  c.save();c.beginPath();c.rect(50,181,463,529);c.clip();
  for(let i=0;i<=cur;i++){
    const y=213+36.55*(i-roll),active=i===cur;
    if(y<192) continue;
    c.globalAlpha=fade((y-192)/19)*fade((t+.06)/.48);
    const n=active?Math.ceil(clamp((t-times[i])/(times[i+1]-times[i]) *1.12)*rows[i].length):rows[i].length;
    let str=rows[i].slice(0,n);
    const live=(i===10&&s.kick>.55)||(i===11&&s.snare>.45)||(i===12&&s.glow>.12);
    type(pad(i+1),66,y,23,active?ink:dim);
    type(str,136,y,23,active?ink:paper?(live?'#071d33':'#24272a'):live?ice:'#c6cace');
    if(active && t<29.96){
      c.fillStyle=paper?ink:ice;c.fillRect(138+c.measureText(str).width,y-13,2.8,26);
    }
  }
  c.restore();
}
function instruments(t,n,s){
  const x=1460,w=389;
  label('02  /  AUDIO SIGNAL',x,138);
  const names=['KICK','SNARE','HI-HAT','BASS','KEYS'];
  for(let i=0;i<5;i++)type(names[i],x,191+114*i,21,ink,'left',2.1);
  const y=247;
  for(let j=0;j<5;j++){
    const r=5+j*6.4+s.kick*(2+1.1*j);
    c.beginPath();c.arc(x+38,y,r,0,Math.PI*2);
    c.strokeStyle=grad(x+11,y-23,x+60,y+27,['#494f54','#f2f3f4','#616468','#eef1f6','#393c3e']);
    c.lineWidth=3.5+1.8*s.kick;c.stroke();
  }
  c.fillStyle=ice;c.beginPath();c.arc(x+38,y,s.kick*4.5,0,Math.PI*2);c.fill();
  for(let j=0;j<300;j+=6){
    const r=1+(19+21*s.kick)*Math.exp(-j/84)*(.78+.22*Math.cos(j/19-t*12));
    line(x+91+j,y-r,x+91+j,y+r,grad(0,y-r,0,y+r,['#373b41','#fff','#474a50']),2.7);
  }
  // The scrolling traces are sampled from the snare, high percussion and bass tracks.
  const sy=358;
  line(x,sy,x+w,sy,'#505359');
  path(x,w,j=>{
    let u=(j-w*.9)/75,ix=Math.round(60*(t+u));
    if(ix<0||ix>=1800)return sy;
    return sy-38*tracks[1][ix]**1.85*(.72*Math.cos(118*u)+.28*Math.cos(71*u));
  },ink,1.45,.5);
  const hy=472;
  for(let j=0;j<69;j++){
    const i=Math.round(n+(j-63)*1.55);
    const v=tracks[2][i]||0;
    const r=2+Math.pow(v,.78)*(17+17*Math.cos(j*2.34)**2);
    const xx=x+j*5.68;
    line(xx,hy-r,xx,hy+r,grad(0,hy-r,0,hy+r,['#626972','#ffffff','#818689']),2.3);
  }
  const by=584;
  c.save();
  for(let j=0;j<26;j++){
    const a=j/25;
    path(x,w,i=>{
      const f=i/w;
      return by+Math.sin(Math.PI*f)**.68*(12+18*s.bass)*Math.sin(f*9.6-t*3.1+a*2.3)*(.73+.26*Math.cos(3*f+a*5));
    },(paper?'rgba(29,35,41,':'rgba(223,231,239,')+(.14+.64*a*a)+')',1.05,2);
  }
  c.restore();
  piano(t,n,s,x,662);
}
function piano(t,n,s,x,y){
  const black=m=>[1,3,6,8,10].includes(m%12);
  const keyW=330/18;
  let whites=0, last=0;
  for(const sharp of [false,true]){
    whites=0;
    for(let m=55;m<=84;m++){
      const isBlack=black(m);
      if(isBlack===sharp){
        const lit=s.note && m===s.note[1] && s.glow>.055;
        const value=lit?s.glow: (signals.keys[m-58]?.[n]||0)/255*(s.glow>.06?.09:.46);
        const xx=x+whites*keyW-(sharp?keyW*.34:0);
        const w=keyW*(sharp?.66:1)-1.2,h=sharp?34:58;
        c.fillStyle=grad(0,y,0,y+h,sharp?['#050607','#0b0c0e','#24272b','#09090a']:['#494b50','#83868a','#e4e5e6','#a4a7aa']);
        c.fillRect(xx,y,w,h);
        if(lit){c.shadowColor='#b8dfff';c.shadowBlur=18;}
        c.fillStyle='rgba(218,239,255,'+(lit?.78+.22*value:value)+')';c.fillRect(xx,y,w,h);
        c.shadowBlur=0;
        if(lit){c.fillStyle=white;c.fillRect(xx,y+h-4,w,4);}
        if(value>last)last=value;
      }
      if(!isBlack)whites++;
    }
  }
  let idx=0;
  for(let i=1;i<27;i++)if(signals.keys[i][n]>signals.keys[idx][n])idx=i;
  const m=idx+58;
  const pitch=['C','C♯','D','E♭','E','F','F♯','G','A♭','A','B♭','B'][m%12]+(Math.floor(m/12)-1);
  type(s.note?s.note[2]:last>.04?pitch:'–',1855,y+28,21,s.note||paper?ink:grey,'right');
}
function timeline(t,s){
  line(60,800,1859,800,'#73787b');line(60,859,1859,859,'#73787b');
  const tick=Math.floor((t-first)/beat+1e-6);
  for(let i=0;i<4;i++){
    const on=tick>=0&&i===tick%4;
    c.fillStyle=on?ink:paper?'#c6c9cb':'#565a5e';c.fillRect(63+i*25,825,10,10);
  }
  type('130 BPM',196,831,23,ink,'left',1.9);type('4/4',361,831,23,ink,'left',2);
  type('FLOW '+pad(Math.round(s.flow*100))+'%',1520,831,22,ink,'left',1.6);
  type('SPEED '+s.speed.toFixed(1)+'×',1859,831,22,ink,'right',1.6);
  const sx=61,w=1798,px=sx+w*t/30,cy=932;
  signals.wave.forEach((a,i)=>{
    const x=sx+w*i/(signals.wave.length-1),h=.8+48*(a/255)**2.05;
    line(x,cy-h,x,cy+h,x<px?(paper?'#34393d':'#ccd2d6'):(paper?'#b6bbbf':'#51565a'),1.85);
  });
  line(px,881,px,1002,ink,1.8);
  c.fillStyle=ink;c.beginPath();c.moveTo(px-8,873);c.lineTo(px+8,873);c.lineTo(px,884);c.fill();
  line(sx,1002,1859,1002,'#888d91');
  for(let i=0;i<=30;i++){
    const x=sx+w*i/30;line(x,1002,x,i%5?1007:1018,i%5?dim:grey);
    if(!(i%5))type(pad(i),x,1036,22,paper?ink:'#c7cbcf','center');
  }
}
function draw(t){
  t=Math.max(0,Math.min(t,30));
  const n=Math.min(1799,Math.round(t*60)),s=signal(n,t),k=canvas.width/1920;
  paper=s.scene.background==='#ffffff';
  ink=paper?'#000000':white;
  c.setTransform(k,0,0,k,0,0);c.fillStyle=s.scene.background;c.fillRect(0,0,1920,1080);
  logo(t,s,k);
  c.globalAlpha=fade((t+.06)/.48);
  type('B2W   BACK 2 WORK',62,32,24,ink,'left',2.6);
  type('SOUND IN MOTION',960,32,24,ink,'center',2.7);
  const ms=Math.round(t*1000);
  type('00:'+pad(Math.floor(ms/1000))+'.'+pad(ms%1000,3)+'  /  00:30.000',1859,32,23,ink,'right',1.45);
  line(60,63,1859,63,'#83898f',1.15);
  code(t,s);
  c.globalAlpha=fade((t-.15)/1.30);
  instruments(t,n,s);
  c.globalAlpha=fade(t/.65);
  timeline(t,s);c.globalAlpha=1;
}


