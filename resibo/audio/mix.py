"""Score, foley and ambience synthesised from scratch, mixed under the voices. mix.py WORK"""
import sys,os,numpy as np,soundfile as sf;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.signal import butter,sosfilt,fftconvolve;from shots import Film,FPS
W=sys.argv[1];F=Film(W+'/vo/align.json');SR=48000;N=int(F.end*SR);R=np.random.default_rng(5);S=lambda k:F.shots[k][0]/FPS;E=lambda k:F.shots[k][1]/FPS
def tt(d): return np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x)
    return x
def put(b,x,t,g=1.,pan=0.):
    i=int(t*SR);j=max(0,-i);i=max(0,i);x=x[j:j+max(0,N-i)]
    if len(x): b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.414;b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.414
def ring(fr,d,dec,am=None): t=tt(d);return sum((1/(k+1) if am is None else am[k])*np.sin(6.2832*f*t+k)*np.exp(-t*dec*(1+.35*k)) for k,f in enumerate(fr))
def click(d=.02,lo=1500,hi=None): return filt(R.normal(0,1,int(d*SR)),lo,hi)*np.exp(-tt(d)*220)
IR=filt(R.normal(0,1,(int(1.6*SR))),300,5200)*np.exp(-tt(1.6)*3.6);IR/=np.sqrt((IR**2).sum())
def verb(x,m=.25,ir=None): ir=IR if ir is None else ir;w=np.stack([fftconvolve(x[:,c],np.roll(ir,c*331))[:len(x)] for c in(0,1)],1);return x+w*m
mus,sfx,amb,vo=[np.zeros((N,2)) for _ in range(4)]
# --- score: D minor, sparse plucks over a drone, building to the twist
nf=lambda m:440*2**((m-69)/12)
def pluck(m,d=1.8,v=1.): t=tt(d);f=nf(m);e=np.exp(-t*2.6);return v*(np.sin(6.2832*f*t+1.6*np.sin(6.2832*f*2.002*t)*np.exp(-t*7))*e+.25*np.sin(6.2832*f*3*t)*np.exp(-t*8)+.15*click(.02,2500).sum()*0)*np.minimum(1,t/.004)
def pad(ms,d,v): t=tt(d);x=sum(np.sin(6.2832*nf(m)*t*(1+q)+m)*(.6 if q else 1) for m in ms for q in(0,.0031,-.0027));x=filt(x+.35*np.sign(np.sin(6.2832*nf(ms[0]-12)*t)),None,900);return v*x/len(ms)*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.7)
bpm=88;bt=60/bpm;pat=[0,None,7,None,8,None,7,3];chords=[(50,53,57),(46,50,53),(43,46,50),(45,49,52)];bar=4*bt;stop=S('s10');k=0
while k*bar<F.end:
    c=chords[k%4];T0=k*bar;inten=np.interp(T0,[0,S('s4'),S('s7a'),S('s9'),S('s11'),F.end],[.55,.8,.5,1.,.6,1.])
    put(mus,pad(c,bar+.7,.05*(.7+.5*inten)),T0)
    for q in range(8):
        n=[c[0]+12,c[1]+12,c[2]+12,c[1]+24,c[2]+12,c[0]+24,c[1]+12,c[2]+12][q]
        if (q%2==0 or inten>.75) : put(mus,pluck(n,1.6,.05*(.6+.5*inten)*(1 if q%4==0 else .62)),T0+q*bt/2,1,(-1)**q*.35)
    if inten>.7:
        for q in(0,1.5,2): t=tt(.4);put(mus,np.sin(6.2832*(48*t+14*(1-np.exp(-t*30))/30*3))*np.exp(-t*9),T0+q*bt,.16)
    k+=1
g=np.ones(N);tk=S('s10')+.62;tl=np.arange(N)/SR;g*=1-.92*np.clip((tl-(S('s10')-.05))/.25,0,1)*np.clip((S('s11')+.1-tl)/.25,0,1);mus*=g[:,None]   # drop out for the lock
# --- foley
a=S('s1a')
for i in range(9): q=a+.26+i*.105+R.random()*.03;put(sfx,ring([3100+R.random()*900,5300,7400],.12,55),q,.07,.1);put(sfx,click(.015,2500),q,.05,.1)
def whoosh(d=.35,v=.12): t=tt(d);x=filt(R.normal(0,1,len(t)),350,2600);return x*np.sin(np.pi*t/d)**2.2*v
for s_ in('s1b','s2b','s5','s6','s8','s11'): put(sfx,whoosh(),S(s_)-.2)
def boom(v=.5,f=46): t=tt(1.5);return v*(np.sin(6.2832*(f*t+30*(1-np.exp(-t*22))/22))*np.exp(-t*4.2)+.18*filt(R.normal(0,1,len(t)),None,500)*np.exp(-t*24))
put(sfx,boom(.42),S('s5')-.02);put(sfx,boom(.30),S('s4'))
c=E('s9')-.06;put(sfx,ring([172,267,411,688,1130,1890,2710],1.1,7.5,[1,.8,.7,.6,.45,.3,.2]),c,.20);put(sfx,filt(R.normal(0,1,int(.25*SR)),120,3000)*np.exp(-tt(.25)*26),c,.45);put(sfx,boom(.5,55),c)
t=tt(.55);cr=np.sin(6.2832*(310*t+160*t*t)+3*np.sin(6.2832*37*t))*np.sin(np.pi*t/.55)**2;put(sfx,filt(cr,250,2600),c-.5,.030)
q=S('s10')
t=tt(.36);put(sfx,filt(R.normal(0,1,len(t)),900,5000)*(.3+.7*(np.sin(6.2832*38*t)>0))*np.sin(np.pi*t/.36),q+.24,.05)
put(sfx,ring([820,1710,2950,4630,6900],.7,15,[1,.8,.7,.5,.3]),q+.615,.23);put(sfx,click(.03,700),q+.615,.55);put(sfx,click(.02,2400),q+.655,.35);put(sfx,boom(.55,60),q+.615)
for i in range(5): put(sfx,ring([5200+i*330],.25,28),q+.70+i*.035,.018)
def paper(d=.11): t=tt(d);x=filt(R.normal(0,1,len(t)),1400,8500);return x*np.sin(np.pi*np.minimum(1,t/d*1.4))**1.*(.4+.6*(filt(R.normal(0,1,len(t)),None,90)>0))
for i in range(5): put(sfx,paper(.10),S('s11')+.12+i*.385*.62,.10,.2)
for i in range(6):
    q=S('s12')-.55+i*.30+.30
    if q>S('s12')-.05: put(sfx,paper(.16),q-.10,.10,-.1+i*.05);put(sfx,filt(R.normal(0,1,int(.09*SR)),90,900)*np.exp(-tt(.09)*60),q,.22)
put(sfx,boom(.6,40),F.W('n6','pirma')-.02);put(sfx,boom(.5,52),F.end-1.15)
put(sfx,filt(R.normal(0,1,int(.3*SR)),200,2200)*np.sin(np.pi*tt(.3)/.3)**2,S('s7b')+.72,.05)
# --- ambience beds
def bed(x,a,b,g,f=.12): e=np.clip((tl-a+f)/f,0,1)*np.clip((b+f-tl)/f,0,1);amb[:]+=x*(e*g)[:,None]
n=lambda lo,hi:np.stack([filt(R.normal(0,1,N),lo,hi) for _ in(0,1)],1)
street_=n(80,700);bed(street_,0,S('s3'),.020);bed(street_,S('s4'),S('s7a'),.020);bed(street_,S('s7a'),S('s10'),.012)
wt=n(700,5200)*(1+.5*np.stack([filt(R.normal(0,1,N),None,9)]*2,1)*20).clip(.2,2);bed(wt,S('s3'),E('s3'),.030);h=(np.sin(6.2832*120*tl)+.4*np.sin(6.2832*240*tl))[:,None]*np.ones((1,2));bed(h,S('s3'),E('s3'),.006)
for a_,b_ in((.2,S('s3')),(S('s4'),S('s7a'))):
    q=a_
    while q<b_:
        for j in range(int(R.integers(2,5))): t=tt(.07);f0=3300+R.random()*1300;put(amb,np.sin(6.2832*(f0*t+(R.random()-.3)*9000*t*t))*np.sin(np.pi*t/.07)**2,q+j*.1,.012,R.random()*1.4-.7)
        q+=.7+R.random()*1.3
cr=np.sin(6.2832*4350*tl)*(np.sin(6.2832*31*tl)>.1)*(np.sin(6.2832*1.35*tl)>-.15);cr=np.stack([cr,np.roll(cr,9000)*.7],1);bed(cr,S('s7a'),S('s10'),.0075);bed(cr,S('s11'),F.end,.0025)
room=n(60,400);bed(room,S('s11'),F.end,.012)
# --- voices
G=dict(m1=1.,m2=1.02,m3=.98,b1=1.,b2=1.,b3=1.12)
IRs=IR[:int(.35*SR)]*np.exp(-tt(.35)*9);IRs/=np.sqrt((IRs**2).sum())
for i in F.L:
    x,sr=sf.read(f'{W}/vo/t_{i}.wav');assert sr==SR;x=filt(x,85);x=x+.22*filt(x,2800);b=np.zeros((N,2));put(b,x,F.L[i],G.get(i,1.04));vo+=verb(b,.07 if i[0]=='n' else .13,IRs)
e=np.abs(vo).max(1);e=sosfilt(butter(1,5,'lp',fs=SR,output='sos'),e);dk=1/(1+7*np.clip(e,0,1));mus=verb(mus,.35)*dk[:,None];sfx=verb(sfx,.14)*(.55+.45*dk)[:,None]
m=vo*1.25+mus*1.5+sfx*.95+amb;m*=np.clip((F.end-tl)/.35,0,1)[:,None];m*=.92/np.abs(np.tanh(m)).max();m=np.tanh(m*1.25);sf.write(W+'/mix_raw.wav',m,SR);sf.write(W+'/vo_only.wav',vo/np.abs(vo).max()*.9,SR)
os.system(f'ffmpeg -v error -y -i {W}/mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 48000 {W}/mix.wav');os.system(f'ffmpeg -hide_banner -i {W}/mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:|LRA:"')
