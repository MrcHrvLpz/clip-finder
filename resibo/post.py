"""grade + bloom + captions + titles, piped to ffmpeg.  post.py WORK out.mp4 [WxH] | post.py WORK sheet.png frame,frame,..."""
import sys,os,subprocess,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont;from script import LINES;from shots import Film,FPS,ss,back
W,OUT=sys.argv[1:3];F=Film(W+'/vo/align.json');FT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sprites/ArchivoBlack.ttf');X,Y=1080,1920
# captions ---------------------------------------------------------------
CAP=[]
for i,s,t,ch in LINES:
    k=0;w=F.A[i]['words'];o=F.L[i];st=[];cut=min([a/FPS for a,_ in F.shots.values() if a/FPS>F.e(i)-.12]+[1e9])
    for c in ch: n=len(c.split());st.append((c,o+w[k][1]));k+=n
    assert k==len(w),(i,k,len(w))
    for j,(c,a) in enumerate(st): CAP.append((c,a-.04,min(st[j+1][1]-.04 if j+1<len(st) else min(F.e(i)+.30,cut),a+2.6)))
CAP=[(c,a,min(b,CAP[k+1][1]) if k+1<len(CAP) else b) for k,(c,a,b) in enumerate(CAP)]
def layer(draw): im=Image.new('RGBA',(X,Y),(0,0,0,0));draw(ImageDraw.Draw(im));return np.asarray(im).astype('f4')/255
_c={}
def cap_img(c):
    if c in _c: return _c[c]
    parts=[];hl=False
    for w in c.split():
        a=w.startswith('*');hl=hl or a;parts.append((w.replace('*',''),hl));hl=hl and not w.endswith('*')
    size=74;f=ImageFont.truetype(FT,size)
    while sum(f.getlength(w+' ') for w,_ in parts)>X*.87: size-=2;f=ImageFont.truetype(FT,size)
    tot=f.getlength(' '.join(w for w,_ in parts));pad=40;im=Image.new('RGBA',(int(tot)+pad*2,150),(0,0,0,0));sh=Image.new('RGBA',im.size,(0,0,0,0))
    for q,img in((0,sh),(1,im)):
        d=ImageDraw.Draw(img);x=pad
        for w,h in parts:
            if q==0: d.text((x,82),w,font=f,fill=(0,0,0,210),anchor='lm',stroke_width=10,stroke_fill=(0,0,0,210))
            else: d.text((x,75),w,font=f,fill='#ffd23c' if h else '#ffffff',anchor='lm',stroke_width=8,stroke_fill='#120d14')
            x+=f.getlength(w+' ')
    a=np.asarray(sh).astype('f4')/255;a=cv2.GaussianBlur(a,(0,0),5);b=np.asarray(im).astype('f4')/255;b=b.copy();b[...,:3]*=b[...,3:];a[...,:3]*=0;r=b+a*(1-b[...,3:]);_c[c]=r;return r
def over(img,l,cx,cy,sc=1,al=1):
    h,w=l.shape[:2]
    if abs(sc-1)>.002: l=cv2.resize(l,(max(2,int(w*sc)),max(2,int(h*sc))),interpolation=cv2.INTER_LINEAR);h,w=l.shape[:2]
    x0=int(cx-w/2);y0=int(cy-h/2);a0,b0=max(0,-x0),max(0,-y0);a1,b1=min(w,X-x0),min(h,Y-y0)
    if a1<=a0 or b1<=b0: return
    l=l[b0:b1,a0:a1]*al;r=img[y0+b0:y0+b1,x0+a0:x0+a1];r*=1-l[...,3:];r+=l[...,:3]
def pre(l): l=l.copy();l[...,:3]*=l[...,3:];return l
def title(d): d.text((70,190),'RESIBO',font=ImageFont.truetype(FT,46),fill=(255,255,255,235),stroke_width=3,stroke_fill=(20,12,20,200));d.text((68,240),'EPISODE 1',font=ImageFont.truetype(FT,74),fill=(255,255,255,255),stroke_width=5,stroke_fill=(20,12,20,220))
def endc(d): d.text((X/2,400),'EPISODE 2',font=ImageFont.truetype(FT,128),fill='#ffd23c',anchor='mm',stroke_width=11,stroke_fill='#120d14');d.text((X/2,512),'BUKAS NG UMAGA',font=ImageFont.truetype(FT,64),fill='#ffffff',anchor='mm',stroke_width=8,stroke_fill='#120d14')
TI,EN=pre(layer(title)),pre(layer(endc))
yy,xx=np.mgrid[0:Y,0:X].astype('f4');VIG=np.clip(1.06-.42*(((xx/X-.5)/.72)**2+((yy/Y-.47)/.80)**2)**1.25,.35,1.06)[...,None]
GR=np.random.default_rng(1).normal(0,.011,(4,Y//1,X//1,1)).astype('f4')
# grade: (lift, gamma, gain) per BGR-less RGB
GD=dict(day=((.012,.006,.016),(1.0,1.0,.98),(1.06,1.01,.94)),dusk=((.016,.006,.030),(1.02,.98,1.03),(1.08,.98,1.06)),station=((.0,.008,.016),(1.,1.02,1.03),(.97,1.03,1.07)),sala=((.014,.006,.010),(1.06,1.02,.98),(1.07,1.0,.92)),tin=((.010,.006,.016),(1.04,1.02,1.0),(1.06,1.0,.95)),cut=((.006,.004,.010),(1,1,1),(1.04,1.,.98)))
ST=dict(s1a='day',s1b='day',s2a='day',s2b='day',s3='station',s4='day',s5='day',s6='day',s7a='dusk',s7b='dusk',s8='dusk',s9='dusk',s10='cut',s11='sala',s12='tin')
def frame(f,src='fr'):
    sh=next((k for k,(a,b) in F.shots.items() if a<=f<b),'s12');T=f/FPS;im=cv2.imread(f'{W}/{src}/{sh}/{f:04d}.png')
    if im is None: im=np.zeros((Y,X,3),'u1')
    if im.shape[1]!=X: im=cv2.resize(im,(X,Y),interpolation=cv2.INTER_LANCZOS4)
    a=im[...,::-1].astype('f4')/255;sm=cv2.resize(a,(X//4,Y//4),interpolation=cv2.INTER_AREA);br=np.clip(sm-.70,0,1);bl=cv2.GaussianBlur(br,(0,0),7)*.55+cv2.GaussianBlur(br,(0,0),26)*.75;soft=cv2.GaussianBlur(sm,(0,0),10)
    a=a+cv2.resize(bl,(X,Y));a=a*.93+cv2.resize(soft,(X,Y))*.07;l,g,k=GD[ST[sh]];a=np.clip(a,0,None);a=1-np.exp(-a*1.0*np.array(k,'f4')*1.55) if False else a*np.array(k,'f4');a=np.where(a>.8,.8+.2*np.tanh((a-.8)/.2*.9),a);a=np.power(np.clip(a,0,1),1/np.array(g,'f4'))+np.array(l,'f4')
    lum=a.mean(2,keepdims=True);a=lum+(a-lum)*1.08;a=(a-.5)*1.05+.505;a*=VIG;a=a+GR[f%4]
    t=T-F.shots[sh][0]/FPS
    if sh=='s10' and .60<t<.72: a+=.16*(1-(t-.60)/.12)
    if T<3.0: over(a,TI,X/2,Y/2,1,min(1,ss(0,.25,T))*(1-ss(2.6,3.0,T)))
    for c,p,q in CAP:
        if p<=T<q: over(a,cap_img(c),X/2,1452,.86+.14*back(0,.13,T-p),min(1,(T-p)/.05+.3));break
    e=F.end-1.25
    if T>e: a*=1-.55*ss(e,e+.3,T);over(a,EN,X/2,Y/2+(1-back(e+.1,e+.45,T))*60,1,ss(e+.1,e+.3,T))
    if T>F.end-.22: a*=1-ss(F.end-.22,F.end-.02,T)
    return (np.clip(a,0,1)*255+.5).astype('u1')
if OUT.endswith('.png'):
    fr=[int(q) for q in sys.argv[3].split(',')];src=sys.argv[4] if len(sys.argv)>4 else 'fr';n=int(sys.argv[5]) if len(sys.argv)>5 else 6;t=[cv2.resize(frame(f,src),(360,640),interpolation=cv2.INTER_AREA) for f in fr]
    while len(t)%n: t.append(np.zeros_like(t[0]))
    cv2.imwrite(OUT,np.vstack([np.hstack(t[i:i+n]) for i in range(0,len(t),n)])[...,::-1])
else:
    from concurrent.futures import ThreadPoolExecutor
    cv2.setNumThreads(1);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{X}x{Y}','-r',str(FPS),'-i','-','-i',W+'/mix.wav','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',OUT],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for i in range(0,F.nframes,16):
            for q in ex.map(frame,range(i,min(F.nframes,i+16))): p.stdin.write(q.tobytes())
    p.stdin.close();p.wait();print('frames',F.nframes)
