// 2.5D ink-outline puppets. Units: 1px = 1mm. Canvas 1400 x 2050, feet at y=1990, centre x=700.
const INK='#15101a', LIMB='#171325';
let c;                                                   // current 2d context
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const lerp=(a,b,t)=>a+(b-a)*t;
// smooth closed/open path through points
function blob(p,closed=true){const n=p.length,P=new Path2D();const g=i=>closed?p[(i+n)%n]:p[Math.max(0,Math.min(n-1,i))];
  P.moveTo(p[0][0],p[0][1]);for(let i=0;i<(closed?n:n-1);i++){const a=g(i-1),b=g(i),d=g(i+1),e=g(i+2),k=1/6;
  P.bezierCurveTo(b[0]+(d[0]-a[0])*k,b[1]+(d[1]-a[1])*k,d[0]-(e[0]-b[0])*k,d[1]-(e[1]-b[1])*k,d[0],d[1])}if(closed)P.closePath();return P}
function ink(P,w=15){c.strokeStyle=INK;c.lineWidth=w;c.lineJoin=c.lineCap='round';c.stroke(P)}
function fillInk(P,f,w=15){ink(P,w*2);c.fillStyle=f;c.fill(P)}
function line(pts,w,col,a=1){c.save();c.globalAlpha=a;c.strokeStyle=col;c.lineWidth=w;c.lineCap='round';c.stroke(blob(pts,false));c.restore()}
function inside(P,fn){c.save();c.clip(P);fn();c.restore()}
function radial(x,y,r0,r1,stops){const g=c.createRadialGradient(x,y,r0,x,y,r1);stops.forEach(([o,k])=>g.addColorStop(o,k));return g}
function linear(x0,y0,x1,y1,stops){const g=c.createLinearGradient(x0,y0,x1,y1);stops.forEach(([o,k])=>g.addColorStop(o,k));return g}
// volume: soft shade on the side away from the key, warm light on the key side
function volume(P,b,L){inside(P,()=>{const s=L.side;
  c.fillStyle=linear(s>0?b[0]:b[2],b[1],s>0?b[2]:b[0],b[1],[[0,`rgba(35,12,48,${.50*L.shade})`],[.45,'rgba(35,12,48,0)'],[1,'rgba(0,0,0,0)']]);c.fillRect(b[0]-60,b[1]-60,b[2]-b[0]+120,b[3]-b[1]+120);
  c.fillStyle=linear(0,b[1],0,b[3],[[0,'rgba(255,240,210,.10)'],[.5,'rgba(0,0,0,0)'],[1,'rgba(30,10,45,.30)']]);c.fillRect(b[0]-60,b[1]-60,b[2]-b[0]+120,b[3]-b[1]+120);
  if(L.rim>0){c.save();c.globalAlpha=L.rim;c.filter='blur(4px)';c.lineWidth=22;const m=s>0?[(b[0]+b[2])/2,b[2]]:[(b[0]+b[2])/2,b[0]];const g=c.createLinearGradient(m[0],0,m[1],0);
    g.addColorStop(0,'rgba(255,215,160,0)');g.addColorStop(.55,'rgba(255,215,160,.25)');g.addColorStop(1,L.rimCol);c.strokeStyle=g;c.stroke(P);c.restore()}});}
function limb(pts,w,L){const P=blob(pts,false);c.lineCap=c.lineJoin='round';c.strokeStyle=INK;c.lineWidth=w+10;c.stroke(P);c.strokeStyle=LIMB;c.lineWidth=w;c.stroke(P);
  c.save();c.translate(L.side*w*.24,-3);c.globalAlpha=.55+.35*L.rim;c.strokeStyle=L.rim>.2?L.rimCol:'#4a4468';c.lineWidth=w*.13;c.stroke(P);c.restore()}
function ball(x,y,r,L){c.fillStyle=INK;c.beginPath();c.arc(x,y,r+5,0,7);c.fill();c.fillStyle=radial(x+L.side*r*.35,y-r*.4,2,r*1.2,[[0,'#4b4569'],[.6,LIMB],[1,'#0e0b17']]);c.beginPath();c.arc(x,y,r,0,7);c.fill()}
function elbow(a,b,len,bend){const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.min(Math.hypot(dx,dy),len*.999),h=Math.sqrt(Math.max(0,len*len-d*d))/2,n=Math.hypot(dx,dy)||1;return[(a[0]+b[0])/2-dy/n*h*bend,(a[1]+b[1])/2+dx/n*h*bend]}

// ---------- props held in the hand ----------
const PROP={
 receipts(x,y,p){for(let i=2;i>=0;i--){c.save();c.translate(x,y);c.rotate(-.34+i*.27+(p.wave||0));receiptArt(-88,-330,176,300,i);c.restore()}},
 cash(x,y,p){for(let i=5;i>=0;i--){c.save();c.translate(x,y);c.rotate(-.62+i*.21);const P=new Path2D();P.roundRect(-46,-205,92,190,8);fillInk(P,i%2?'#7fae86':'#92bf93',6);
   c.strokeStyle='#41704d';c.lineWidth=5;c.strokeRect(-34,-193,68,166);c.beginPath();c.arc(0,-110,21,0,7);c.stroke();c.restore()}},
 key(x,y,p){c.save();c.translate(x,y+22);c.rotate(p.wave||0);c.strokeStyle=INK;c.lineWidth=18;c.beginPath();c.arc(0,18,20,0,7);c.stroke();c.strokeStyle='#d8dbe2';c.lineWidth=8;c.stroke();
   const P=new Path2D();P.arc(0,64,27,0,7);P.rect(-9,84,18,88);P.rect(6,130,18,12);P.rect(6,152,22,12);fillInk(P,'#dda63a',6);c.fillStyle='#7b5311';c.beginPath();c.arc(0,58,9,0,7);c.fill();c.restore()},
 bag(x,y,p){c.save();c.translate(x,y);c.rotate(p.wave||0);c.strokeStyle=INK;c.lineWidth=26;c.beginPath();c.ellipse(0,60,70,70,0,Math.PI,0);c.stroke();c.strokeStyle='#e08a2e';c.lineWidth=13;c.stroke();
   const P=blob([[-170,70],[0,52],[170,70],[190,190],[160,290],[0,300],[-160,290],[-190,190]]);fillInk(P,linear(0,50,0,300,[[0,'#f0a13c'],[1,'#c4631f']]));
   line([[-150,120],[0,106],[150,120]],7,'#7a3510',.8);line([[-60,110],[-66,290]],14,'#ffd98a',.8);line([[60,110],[66,290]],14,'#ffd98a',.8);c.restore()}
};
function receiptArt(x,y,w,h,i){const P=new Path2D();P.moveTo(x,y);P.lineTo(x+w,y);P.lineTo(x+w,y+h);for(let k=8;k>0;k--)P.lineTo(x+w*(k-.5)/8,y+h+(k%2?10:0));P.lineTo(x,y+h);P.closePath();fillInk(P,'#f6f0df',6);
  c.fillStyle='#3b3340';c.font='900 24px Archivo Black';c.textAlign='center';c.fillText('RESIBO',x+w/2,y+36);c.fillStyle='#8a8290';for(let k=0;k<5;k++)c.fillRect(x+18,y+58+k*24,w-(k%2?70:36),6);
  c.save();c.translate(x+w/2,y+h-70);c.rotate(-.16);c.strokeStyle=c.fillStyle='#c9252d';c.lineWidth=7;c.strokeRect(-62,-26,124,52);c.font='900 36px Archivo Black';c.fillText('PAID',0,13);c.restore();c.textAlign='left'}

// ---------- face ----------
function eye(x,y,sx,o,S,far){ // S: pose
  const w=43*sx*(S.eyeW||1),h=50*(S.eyeH||1);const lid=Math.max(0,Math.min(1.35,o));
  if(lid<.12){line([[x-w,y+6],[x,y+20],[x+w,y+6]],11,INK);line([[x-w*.6,y+38],[x,y+46],[x+w*.6,y+38]],5,'#7a3f2c',.6);return}
  const top=y-h*lid,bot=y+h*Math.min(1,.55+lid*.45);
  const P=blob([[x-w,y+3],[x-w*.62,lerp(y,top,.86)],[x,top],[x+w*.62,lerp(y,top,.86)],[x+w,y+3],[x+w*.62,lerp(y,bot,.86)],[x,bot],[x-w*.62,lerp(y,bot,.86)]]);
  c.strokeStyle=INK;c.lineWidth=11;c.stroke(P);c.fillStyle='#fffaf2';c.fill(P);
  inside(P,()=>{const pr=(S.pupil||27),px=x+S.lookx*17*sx,py=y+S.looky*17;c.fillStyle='#120c12';c.beginPath();c.ellipse(px,py,pr*Math.min(1,sx+.08),pr*1.08,0,0,7);c.fill();
    c.fillStyle='#5b3423';c.beginPath();c.ellipse(px,py+9,pr*.62*sx,pr*.5,0,0,7);c.fill();c.fillStyle='#120c12';c.beginPath();c.arc(px,py,pr*.5,0,7);c.fill();
    c.fillStyle='#fff';c.beginPath();c.arc(px+8*sx,py-11,9,0,7);c.fill();c.beginPath();c.arc(px-9*sx,py+9,4.5,0,7);c.fill();
    c.fillStyle='rgba(40,15,45,.28)';c.fillRect(x-w-9,top-6,w*2+18,17)});
  line([[x-w-5,y+0],[x-w*.6,lerp(y,top,.9)-2],[x,top-3],[x+w*.6,lerp(y,top,.9)-2],[x+w+5,y+0]],14,INK)}
function brow(x,y,sx,out,S,W,len){ // out=+1 right eye, -1 left. brow: -1 angry .. +1 sad
  const inn=[x-out*len*.5*sx,y-S.brow*24-S.raise*30],o2=[x+out*len*.55*sx,y+S.brow*17-S.raise*22-(S.brow<0?6:0)];const m=[(inn[0]+o2[0])/2,(inn[1]+o2[1])/2-12];
  line([inn,m,o2],W,INK);line([[inn[0],inn[1]-2],[m[0],m[1]-2]],W*.35,'#4a3030',.7)}
function mouth(x,y,sx,M,must){ // M:{o:open,w:width,c:curve(+smile),r:round,t:teeth,wob,skew}
  const w=lerp(62,30,M.r||0)*(M.w??1)*sx,o=M.o||0,cv=(M.c||0)*22,sk=(M.skew||0)*16;
  if(o<.07){ if(M.wob){const p=[];for(let i=0;i<=6;i++)p.push([x-w*.7+w*1.4*i/6,y+(i%2?7:-7)]);line(p,10,INK);return}
    line([[x-w,y-cv-sk],[x-w*.4,y+cv*.45-sk*.4],[x+w*.4,y+cv*.45+sk*.4],[x+w,y-cv+sk]],11,INK);line([[x-w*.3,y+26],[x+w*.3,y+26]],6,'#7a3f2c',.45);return}
  const h=62*o;const P=blob([[x-w,y-cv*.7-sk],[x-w*.5,y-h*.42-sk*.5],[x,y-h*.45],[x+w*.5,y-h*.42+sk*.5],[x+w,y-cv*.7+sk],[x+w*.62,y+h*.62],[x,y+h*.92],[x-w*.62,y+h*.62]]);
  c.strokeStyle=INK;c.lineWidth=20;c.stroke(P);c.fillStyle='#4d1420';c.fill(P);inside(P,()=>{c.fillStyle='#d8606a';c.beginPath();c.ellipse(x,y+h*.95,w*.62,h*.5,0,0,7);c.fill();
    if(M.t!==0){c.fillStyle='#fffaf0';c.beginPath();c.roundRect(x-w*.8,y-h*.62-4,w*1.6,h*.42+7,8);c.fill()} if(M.grit){c.fillStyle='#fffaf0';c.fillRect(x-w,y-h,w*2,h*2);line([[x-w,y+3],[x+w,y+3]],6,INK);for(let i=-2;i<3;i++)line([[x+i*w*.36,y-h],[x+i*w*.36,y+h]],5,INK)}})}

// ---------- characters ----------
const CH={
maya:{skin:['#e9a674','#c97a4c'],
 torso(L,S){const x=700,P=blob([[x-92,690],[x,672],[x+92,690],[x+142,760],[x+156,930],[x+158,1130],[x+128,1192],[x,1204],[x-128,1192],[x-158,1130],[x-156,930],[x-142,760]]);
  fillInk(P,linear(0,680,0,1200,[[0,'#2fa6a4'],[1,'#1c7480']]),14);inside(P,()=>{const r=rng(4);
   for(let i=0;i<150;i++){const a=x-160+r()*320,b=680+r()*520;line([[a,b],[a+(r()-.5)*10,b+16+r()*40]],2.2,r()>.5?'#59c8c2':'#125563',.28)}
   line([[x-150,900],[x-110,1000],[x-140,1100]],8,'#125563',.7);line([[x+148,880],[x+112,960],[x+138,1050]],8,'#125563',.7);line([[x-90,1150],[x-10,1168],[x+90,1148]],6,'#125563',.6);
   if(!S.back){c.fillStyle='#f4efe2';c.beginPath();c.moveTo(x-62,676);c.lineTo(x,790);c.lineTo(x+62,676);c.closePath();c.fill();c.strokeStyle=INK;c.lineWidth=9;c.stroke();
    c.fillStyle=this.skin[1];c.beginPath();c.moveTo(x-38,670);c.lineTo(x,748);c.lineTo(x+38,670);c.closePath();c.fill();
    line([[x,790],[x,900]],7,INK,.8);c.fillStyle='#f4efe2';[830,870].forEach(b=>{c.beginPath();c.arc(x,b,7,0,7);c.fill()});
    c.save();c.translate(x+78,872);c.fillStyle='#e9f7ff';c.strokeStyle=INK;c.lineWidth=6;c.beginPath();c.moveTo(0,-38);c.bezierCurveTo(34,6,30,36,0,36);c.bezierCurveTo(-30,36,-34,6,0,-38);c.fill();c.stroke();c.fillStyle='#2b8fd6';c.beginPath();c.ellipse(-2,14,13,14,0,0,7);c.fill();c.restore();
    line([[x-60,690],[x-66,850],[x-58,960]],9,'#f2c230');c.save();c.translate(x-58,960);c.rotate(.04+(S.sway||0)*.06);const b=new Path2D();b.roundRect(-38,0,76,104,8);fillInk(b,'#fbf8ee',5);c.fillStyle='#c97a4c';c.beginPath();c.arc(0,38,17,0,7);c.fill();c.fillStyle='#2b8fd6';c.fillRect(-26,66,52,8);c.fillRect(-26,82,36,6);c.restore()}
   if(S.back||S.pack){[-1,1].forEach(s=>{if(!S.back)line([[x+s*98,684],[x+s*122,820],[x+s*140,980]],30,INK);line([[x+s*98,684],[x+s*122,820],[x+s*140,980]],19,'#b5452f')})}});
  volume(P,[x-158,680,x+158,1204],L);
  if(S.back){const B=blob([[x-104,752],[x,728],[x+104,752],[x+128,900],[x+120,1080],[x,1100],[x-120,1080],[x-128,900]]);fillInk(B,linear(0,730,0,1100,[[0,'#cf5638'],[1,'#8d2f25']]),12);const k=new Path2D();k.roundRect(x-78,926,156,120,18);ink(k,8);line([[x-82,850],[x,838],[x+82,850]],7,'#5d1a18');volume(B,[x-128,728,x+128,1100],L)}},
 hairBack(y,L,S){const x=700-y*34,sw=(S.sway||0)*16;const P=blob([[x-238,330],[x-190,190],[x,120],[x+190,190],[x+238,330],[x+262+sw,520],[x+232+sw,640],[x+120+sw*.6,664],[x-120+sw*.6,664],[x-232+sw,640],[x-262+sw,520]]);
  fillInk(P,linear(0,120,0,660,[[0,'#43261f'],[1,'#22130f']]),15);inside(P,()=>{for(let i=-9;i<=9;i++)line([[x+i*14,150],[x+i*24,350],[x+i*27+sw,660]],4,i%2?'#6b4030':'#170b09',.55)});volume(P,[x-262,120,x+262,664],L)},
 head(y,L,S){const x=700;const P=blob([[x-196,330],[x-120,226],[x,206],[x+120,226],[x+196,330],[x+202,440],[x+158,570],[x+70,640],[x+y*14,652],[x-70,640],[x-158,570],[x-202,440]]);
  fillInk(P,radial(x+L.side*60,380,30,330,[[0,'#f0b284'],[.6,this.skin[0]],[1,this.skin[1]]]),15);volume(P,[x-202,206,x+202,652],L);
  inside(P,()=>{[-1,1].forEach(s=>{c.fillStyle=radial(x+y*66+s*112,540,4,58,[[0,'rgba(226,84,70,.42)'],[1,'rgba(226,84,70,0)']]);c.fillRect(x-260,440,520,200)});const r=rng(8);c.fillStyle='rgba(120,55,30,.5)';for(let i=0;i<9;i++){c.beginPath();c.arc(x+y*66-140+r()*46+(i%2)*230,520+r()*34,3.4,0,7);c.fill()}})},
 face(y,L,S){const x=700+y*66;const d=88,e=[[-1,x-d+y*10],[1,x+d+y*10]];e.forEach(([s,ex])=>{const sx=1-Math.max(0,s*y)*.30;eye(ex,440,sx,S.open,S);
    line([[ex-26*sx,510],[ex,519],[ex+28*sx,508]],5.5,'#8b4a35',.75);
    [0,1].forEach(k=>line([[ex+s*(38+k*2)*sx,416+k*15-(S.open*18-14)],[ex+s*(62)*sx,400+k*18-(S.open*18-14)]],8,INK)); brow(ex,362,sx,s,S,16,80)});
  line([[x-9+y*22,496],[x+5+y*26,506],[x+12+y*20,498]],7,'#8b4a35',.9);mouth(x+y*12,572,1-Math.abs(y)*.12,S.mouth)},
 hairFront(y,L,S){const x=700+y*22;const P=blob([[x-212,470],[x-232,330],[x-176,196],[x,132],[x+176,196],[x+232,330],[x+212,470],[x+186,380],[x+130+y*20,318],[x+20+y*30,336],[x-90+y*30,322],[x-170,366]]);
  fillInk(P,linear(0,130,0,420,[[0,'#573227'],[1,'#2c1812']]),15);inside(P,()=>{for(let i=-10;i<=10;i++)line([[x+i*8,136],[x+i*17+y*16,240],[x+i*21+y*26,370]],i%3?4:8,i%3?'#1c0d0a':'#8a5742',i%3?.6:.55)});volume(P,[x-232,132,x+232,470],L);
  const H=blob([[x-224,300],[x-150,196],[x,152],[x+150,196],[x+224,300],[x+212,340],[x+140,246],[x,204],[x-140,246],[x-212,340]]);fillInk(H,linear(0,150,0,330,[[0,'#ffd65a'],[1,'#e39a1f']]),9);inside(H,()=>{[-150,-75,0,75,150].forEach(k=>{c.fillStyle='#fff6d8';c.beginPath();c.arc(x+k,184+Math.abs(k)*.42+Math.abs(k)*Math.abs(k)*.0012,11,0,7);c.fill()})});
  [-1,1].forEach(s=>{c.fillStyle=INK;c.beginPath();c.arc(700+s*208+y*-10,548,17,0,7);c.fill();c.fillStyle='#f2c230';c.beginPath();c.arc(700+s*208+y*-10,548,10,0,7);c.fill()})},
 headBack(L,S){this.hairBack(0,L,S);const x=700,H=blob([[x-236,318],[x-160,206],[x,156],[x+160,206],[x+236,318],[x+236,366],[x+150,262],[x,214],[x-150,262],[x-236,366]]);fillInk(H,'#f0b537',9)}
},
berto:{skin:['#c98a58','#99552f'],
 torso(L,S){const x=700,P=blob([[x-104,690],[x,674],[x+104,690],[x+168,770],[x+192,930],[x+200,1110],[x+160,1196],[x,1212],[x-160,1196],[x-200,1110],[x-192,930],[x-168,770]]);
  fillInk(P,linear(0,680,0,1210,[[0,'#d9502f'],[1,'#9c2a25']]),14);inside(P,()=>{const r=rng(21);for(let i=0;i<15;i++){const a=x-180+(i%5)*92+(i%2)*26,b=735+Math.floor(i/5)*165+r()*46,q=r()*6,s=34+r()*14;
     c.save();c.translate(a,b);c.rotate(q);[0,1].forEach(k=>{c.save();c.rotate(1+k*2.6);c.fillStyle='#1e6b58';c.strokeStyle='#12392f';c.lineWidth=4;c.beginPath();c.ellipse(s*1.15,0,s*.8,s*.3,0,0,7);c.fill();c.stroke();c.restore()});
     for(let k=0;k<5;k++){c.save();c.rotate(k*1.2566);c.fillStyle='#ffd98a';c.strokeStyle='#6b1d17';c.lineWidth=4;c.beginPath();c.ellipse(s*.55,0,s*.48,s*.34,0,0,7);c.fill();c.stroke();c.restore()}c.fillStyle='#c33a24';c.beginPath();c.arc(0,0,s*.24,0,7);c.fill();c.restore()}
   if(!S.back){c.fillStyle='#fbf4e4';c.beginPath();c.moveTo(x-66,672);c.lineTo(x,872);c.lineTo(x+66,672);c.closePath();c.fill();c.strokeStyle=INK;c.lineWidth=9;c.stroke();c.fillStyle=this.skin[1];c.beginPath();c.ellipse(x,676,58,74,0,0,Math.PI);c.fill();
    line([[x,872],[x,1212]],8,INK,.85);[930,1020,1110].forEach(b=>{c.fillStyle='#fbf4e4';c.beginPath();c.arc(x+16,b,9,0,7);c.fill();c.strokeStyle=INK;c.lineWidth=4;c.stroke()});
    line([[x-56,684],[x-34,760],[x,796],[x+34,760],[x+56,684]],14,INK);line([[x-56,684],[x-34,760],[x,796],[x+34,760],[x+56,684]],7,'#ffcf4a');c.fillStyle='#ffcf4a';c.strokeStyle=INK;c.lineWidth=5;c.beginPath();c.arc(x,806,15,0,7);c.fill();c.stroke()}
   line([[x-190,960],[x-140,1040],[x-176,1140]],8,'#5d1512',.6);line([[x+188,940],[x+140,1020],[x+178,1130]],8,'#5d1512',.6)});volume(P,[x-200,680,x+200,1212],L);
  const T=blob([[x+70,668],[x+126,676],[x+164,740],[x+178,900],[x+166,980],[x+96,984],[x+88,860],[x+58,742]]);fillInk(T,'#eef0ea',10);inside(T,()=>{line([[x+80,930],[x+190,926]],10,'#3f86c4');line([[x+80,952],[x+190,948]],6,'#3f86c4')});volume(T,[x+58,668,x+178,984],L)},
 hairBack(y,L){const x=700-y*26;const P=blob([[x-196,360],[x-186,236],[x-90,150],[x+90,150],[x+186,236],[x+196,360],[x+186,500],[x+110,560],[x-110,560],[x-186,500]]);fillInk(P,'#1f1a22',14)},
 head(y,L,S){const x=700;[-1,1].forEach(s=>{const ex=x+s*188-y*24;const E=blob([[ex-s*20,410],[ex+s*26,404],[ex+s*36,450],[ex+s*14,496],[ex-s*20,490]]);fillInk(E,this.skin[1],11)});
  const P=blob([[x-172,300],[x-110,214],[x,196],[x+110,214],[x+172,300],[x+182,440],[x+176,560],[x+112,640],[x+y*12,660],[x-112,640],[x-176,560],[x-182,440]]);
  fillInk(P,radial(x+L.side*60,370,30,340,[[0,'#d99b68'],[.6,this.skin[0]],[1,this.skin[1]]]),15);inside(P,()=>{const r=rng(3);for(let i=0;i<330;i++){const a=r()*6.283,q=Math.sqrt(r()),px=x+y*46+Math.cos(a)*q*170,py=598+Math.sin(a)*q*74;if(py<540&&Math.abs(px-x-y*50)<90)continue;c.fillStyle='rgba(45,22,20,.62)';c.beginPath();c.arc(px,py,2.9,0,7);c.fill()}
   line([[x+y*60-70,262],[x+y*60,254],[x+y*60+70,262]],6,'#8a4a2b',.6);line([[x+y*60-52,288],[x+y*60+52,288]],5,'#8a4a2b',.45)});volume(P,[x-182,196,x+182,660],L)},
 face(y,L,S){const x=700+y*62,d=80;[[-1,x-d+y*8],[1,x+d+y*8]].forEach(([s,ex])=>{const sx=1-Math.max(0,s*y)*.30;eye(ex,416,sx,S.open*.74,Object.assign({},S,{eyeW:.95,eyeH:.9,pupil:23}));
    line([[ex-32*sx,470],[ex,482],[ex+32*sx,468]],6,'#6d3520',.75);brow(ex,356,sx,s,S,27,94)});
  const n=x+y*26;line([[n-6+y*6,430],[n+y*20,476],[n+30*Math.sign(y||1)*Math.min(1,Math.abs(y)+.35),500],[n-4,514],[n-28,502]],9,'#6d3520',.95);
  mouth(x+y*12,588,1-Math.abs(y)*.12,S.mouth);
  const mx=x+y*16,up=(S.mouth.o||0)*9;const M=blob([[mx,528-up],[mx+46,526-up],[mx+92,552-up*.6],[mx+104,570],[mx+58,560-up*.5],[mx,553-up],[mx-58,560-up*.5],[mx-104,570],[mx-92,552-up*.6],[mx-46,526-up]]);fillInk(M,'#251c22',5);for(let i=-6;i<=6;i++)line([[mx+i*13,532-up+Math.abs(i)*1.5],[mx+i*15.5,548-up+Math.abs(i)*3]],3,'#66525c',.8)},
 hairFront(y,L){const x=700+y*24;const P=blob([[x-190,400],[x-206,290],[x-150,166],[x-20,112],[x+120,132],[x+196,230],[x+202,330],[x+186,400],[x+166,320],[x+120,262],[x+30,238],[x-70,250],[x-150,300]]);
  fillInk(P,linear(0,110,0,400,[[0,'#3a3340'],[1,'#17131a']]),15);inside(P,()=>{for(let i=0;i<15;i++){const a=-160+i*23;line([[x+a,300-Math.sin(i/14*3.14)*60],[x+a*.86+18,210-Math.sin(i/14*3.14)*50],[x+a*.62+52,130]],i%4==1?9:4,i%4==1?'#8d86a3':'#0c090e',i%4==1?.55:.7)}});volume(P,[x-206,112,x+202,400],L)},
 headBack(L,S){this.hairBack(0,L,S);this.hairFront(0,L,S)}
}};

const DEF={yaw:.35,tilt:0,hx:0,hy:0,open:1,lookx:0,looky:0,brow:0,raise:0,mouth:{o:0,c:0},lean:0,breath:0,sway:0,handL:[518,1252],handR:[882,1252],bendL:1,bendR:-1,cross:false,legs:'stand',back:false,propL:null,propR:null,step:0};
const LIGHT={side:1,shade:1,rim:0,rimCol:'#ffd9a0'};
function drawPuppet(ctx,name,pose,light,scale){c=ctx;const C=CH[name],S=Object.assign({},DEF,pose),L=Object.assign({},LIGHT,light);S.mouth=Object.assign({o:0,c:0},S.mouth);
  c.setTransform(scale,0,0,scale,0,0);c.clearRect(0,0,1400,2050);c.save();c.translate(0,150);
  // legs
  const hip=1186;if(S.legs==='sit'){[-1,1].forEach(s=>{limb([[700+s*62,hip-10],[700+s*118,hip+110],[700+s*112,hip+270],[700+s*108,hip+420]],44,L);limb([[700+s*108,hip+420],[700+s*160,hip+430]],44,L)})}
  else if(S.legs!=='none')[-1,1].forEach(s=>{const k=S.step*s*26;limb([[700+s*58+S.lean*200,hip-20],[700+s*62+k*.4+S.lean*90,1500],[700+s*60+k,1828]],42,L);limb([[700+s*60+k,1836],[700+s*104+k,1840]],42,L)});
  c.translate(700,1840);c.rotate(S.lean);c.translate(-700,-1840);const br=S.breath*5;c.translate(0,-br);
  const shY=752,shX=name==='berto'?166:136,A=(s,h,b)=>{const a=[700+s*shX,shY],e=elbow(a,h,520,b);return[a,e,h]};
  const armL=A(-1,S.handL,S.bendL),armR=A(1,S.handR,S.bendR);
  const drawArm=(a,prop)=>{limb([a[0],[lerp(a[0][0],a[1][0],.55),lerp(a[0][1],a[1][1],.5)],a[1],[lerp(a[1][0],a[2][0],.55),lerp(a[1][1],a[2][1],.55)],a[2]],42,L);if(prop)PROP[prop](a[2][0],a[2][1],S);ball(a[2][0],a[2][1],37,L)};
  if(S.armBehind){drawArm(armL,S.propL);drawArm(armR,S.propR)}
  // neck
  c.strokeStyle=INK;c.lineWidth=92;c.lineCap='butt';c.beginPath();c.moveTo(700+S.hx*.5,610);c.lineTo(700,700);c.stroke();c.strokeStyle=C.skin[1];c.lineWidth=66;c.stroke();
  C.torso(L,S);
  if(!S.cross&&!S.armBehind){drawArm(armL,S.propL);drawArm(armR,S.propR)}
  if(S.cross){const y=880;limb([[700-shX,shY],[700-shX-58,y-20],[700-shX+10,y+58],[700+40,y+6],[700+116,y-28]],42,L);limb([[700+shX,shY],[700+shX+58,y-20],[700+shX-10,y+66],[700-30,y+36],[700-122,y-4]],42,L);ball(700+126,y-34,33,L);ball(700-130,y-10,33,L)}
  // head
  c.save();c.translate(700+S.hx,660+S.hy);c.rotate(S.tilt);c.scale(1.27,1.27*(1+(S.squash||0)));c.translate(-700,-660);
  if(S.back)C.headBack(L,S);else{C.hairBack(S.yaw,L,S);C.head(S.yaw,L,S);C.face(S.yaw,L,S);C.hairFront(S.yaw,L,S)}
  c.restore();c.restore()}
if(typeof module!=='undefined')module.exports={drawPuppet};
