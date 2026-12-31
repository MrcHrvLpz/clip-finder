"""Timeline, camera keys and puppet acting. One primary camera move per shot; acting lives in the pose functions."""
import json,math,os,re
FPS=30
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def ss(a,b,t): x=clamp((t-a)/(b-a) if b!=a else float(t>=a));return x*x*(3-2*x)          # smooth step
def out(a,b,t): x=clamp((t-a)/(b-a));return 1-(1-x)**3
def back(a,b,t): x=clamp((t-a)/(b-a));return 1+2.2*(x-1)**3+1.2*(x-1)**2                  # overshoot
def mix(a,b,k): return tuple(p+(q-p)*k for p,q in zip(a,b)) if isinstance(a,(tuple,list)) else a+(b-a)*k
def sway(t,f=.5,p=0): return math.sin(6.2832*f*t+p)
VIS={'a':(.85,1.,0),'e':(.5,1.12,0),'i':(.32,1.2,0),'o':(.68,.9,.75),'u':(.42,.8,1),'m':(0,1,0),'b':(0,1,0),'p':(0,1,0),'w':(.3,.8,1)}
class Film:
    def __init__(s,align):
        A=json.load(open(align));s.A=A;g=dict(m1=.35,n1=.22,n2=.15,b1=.30,m2=.18,b2=.22,n3=.30,m3=.25,b3=.18,n4=.28,n5=.45,n6=.10);t=0;s.L={}
        for i in('m1','n1','n2','b1','m2','b2','n3','m3','b3','n4','n5','n6'): t+=g[i];s.L[i]=t;t+=A[i]['dur']
        s.w=lambda i,k:s.L[i]+A[i]['words'][k][1];s.e=lambda i:s.L[i]+A[i]['dur'];s.end=t+1.9
        W=lambda i,sub:next(s.L[i]+w[1] for w in A[i]['words'] if sub.lower() in w[0].lower())
        s.W=W;c=[('s1a',0),('s1b',W('m1','bakit')-.02),('s2a',s.L['n1']-.12),('s2b',W('n1','Pagdating')-.05),('s3',s.L['n2']-.08),('s4',s.L['b1']-.18),('s5',s.L['m2']-.10),('s6',s.L['b2']-.12),('s7a',s.L['n3']-.15),('s7b',W('n3','Pinulot')-.10),('s8',s.L['m3']-.14),('s9',s.L['b3']-.10),('s10',s.L['n4']-.14),('s11',s.L['n5']-.25),('s12',s.L['n6']-.06)]
        s.shots={};f=lambda x:int(round(x*FPS))
        for k,(i,a) in enumerate(c): b=c[k+1][1] if k+1<len(c) else s.end;s.shots[i]=(f(a),f(b))
        s.nframes=f(s.end)
    def mouth(s,ids,T,c=0.,gain=1.):
        for i in ids:
            for w,a,b in s.A[i]['words']:
                a+=s.L[i];b+=s.L[i]
                if a-.03<=T<=b+.05:
                    L=[ch for ch in re.sub(r'[^a-zñ]','',w.lower())];n=len(L);x=clamp((T-a)/max(b-a,.05))*n;v=[0,0,0];tw=0
                    for j,ch in enumerate(L):
                        wt=max(0,1-abs(x-(j+.5))/1.15)*(1.6 if ch in'aeioumbp' else .6);q=VIS.get(ch,(.2,1,0));tw+=wt;v=[v[z]+q[z]*wt for z in range(3)]
                    if tw: o=v[0]/tw*gain;return dict(o=round(o if o>.09 else 0,3),w=round(v[1]/tw,3),r=round(v[2]/tw,3),c=c)
        return dict(o=0,c=c)
    def blink(s,T,seed=0):
        for k in range(200):
            q=1.1+k*2.7+((k*7+seed*3)%5)*.31
            if abs(T-q)<.09: return abs(T-q)/.09
        return 1
    # ---- acting: returns [(name, pose, light, world(x,y,z), scale, facing)] ; t = seconds inside shot, T = film time
    def acts(s,sh,t,T):
        d=(s.shots[sh][1]-s.shots[sh][0])/FPS;br=sway(t,.35);bl=s.blink(T);G=dict(side=-1,shade=.8,rim=.0);BK=dict(side=1,shade=.75,rim=.75,rimCol='#ffc27a');DK=dict(side=1,shade=.9,rim=.8,rimCol='#ff9f6a');DF=dict(side=-1,shade=1.,rim=.35,rimCol='#ffb27a')
        if sh=='s1b':
            tk=s.mouth(['m1'],T,-.3);n=sway(t,2.1)*.012*(tk['o']>0)
            return[('maya',dict(yaw=.42-.25*ss(.5,.9,t),tilt=.05+n,hy=-tk['o']*8,open=1.05*bl,lookx=.6-.7*ss(.35,.55,t),looky=.35*(1-ss(.35,.6,t)),brow=.75,raise_=.25,mouth=tk,pack=1,handL=(518,1240),handR=(882,1240),breath=br,sway=sway(t,.6)),BK,(.05,-.95,0),.88,'cam')]
        if sh=='s2a': return[('maya',dict(back=True,pack=1,tilt=.02*sway(t,.4)-.05*ss(.6,1.2,t),handL=(520,1245),handR=(880,1245),breath=br,sway=sway(t,.5),bendL=.8,bendR=-.8),dict(side=-1,shade=.6,rim=.4,rimCol='#ffd9a0'),(.12,-.85,0),.88,'cam')]
        if sh=='s2b':
            k=ss(.5,1.0,t)-1.9*ss(1.5,2.1,t);dr=ss(2.2,2.8,t);return[('maya',dict(yaw=.75*k,tilt=.05*k,open=1.1*bl,lookx=.8*k,looky=.5,brow=.9,raise_=.2,mouth=dict(o=.18*(1-dr),c=-.7),pack=1,handL=(430+20*dr,1120+40*dr),handR=(970-20*dr,1120+40*dr),bendL=.9,bendR=-.9,breath=br,lean=.02*k),dict(side=-1,shade=.6,rim=.35,rimCol='#ffe0b0'),(0,-.68,0),.88,'cam')]
        if sh=='s3':
            w=ss(2.2,2.55,t)*(1-ss(3.25,3.6,t));return[('maya',dict(yaw=-.35+.15*sway(t,.25),tilt=-.05+.07*w,open=(.72-.25*w)*bl,lookx=-.5,looky=.7*(1-w),brow=.55,mouth=dict(o=.0,c=-.25),handL=(345,770+5*sway(t,3)),handR=mix((985,1080),(885,400),w),bendR=-1,bendL=.8,breath=br,sway=.4*sway(t,.4)),dict(side=1,shade=.55,rim=.35,rimCol='#d8f4ff'),(.06,1.95,0),.88,'cam')]
        if sh=='s4':
            tk=s.mouth(['b1'],T,-.35);return[('berto',dict(yaw=-.15+.3*ss(d*.5,d*.6,t),tilt=.045*sway(t,.55)+.03*tk['o'],hy=-tk['o']*7,open=.86*bl,brow=-.75,raise_=.1+.25*ss(d*.52,d*.6,t),mouth=tk,cross=True,breath=br,lookx=.15),G,(.02,.95,.02),.90,'cam')]
        if sh=='s5':
            tk=s.mouth(['m2'],T,-.5,1.15);p=back(0,.22,t);h=ss(.75,1.0,t);return[('maya',dict(yaw=-.18-.12*h,tilt=-.07*p+.08*h,hy=-18*p*(1-ss(.3,.7,t))-tk['o']*9,open=1.0+.32*p-.12*h,pupil=27-8*p+4*h,lookx=0,looky=-.1,brow=.8-1.0*h,raise_=.95*p-.6*h,mouth=tk,pack=1,handL=mix((515,1250),(330,850),out(.6,.95,t)),handR=mix((885,1250),mix((1070,850),(770,900),ss(1.4,1.7,t)),out(.6,.95,t)),bendL=1-2*ss(.55,.8,t),bendR=-1+2*ss(.55,.8,t),breath=br,sway=sway(t,.9)),BK,(.05,-.95,0),.88,'cam')]
        if sh=='s6':
            tk=s.mouth(['b2'],T,.55);return[('berto',dict(yaw=.38,tilt=.07*ss(.2,.6,t)+.02*sway(t,.6),hy=-tk['o']*7,open=.78*bl,brow=-.35,raise_=.45,mouth=dict(tk,skew=.6),propL='key',handL=(372,800+10*sway(t,1.4)),bendL=1,wave=.30*sway(t,1.5),handR=(915,1240),breath=br,lookx=.5),G,(.42,1.0,.02),.90,'cam'),('maya',dict(back=True,pack=1,tilt=.03*sway(t,.5),breath=br,sway=.5*sway(t,.5)),dict(side=-1,shade=.7,rim=.5,rimCol='#ffd9a0'),(-.60,-.75,0),.88,'cam')]
        if sh=='s7a': return[('maya',dict(yaw=.0,back=True,pack=1,tilt=-.04,breath=br),DF,(.25,-.80,0),.88,'cam'),('berto',dict(yaw=-.1,cross=True,brow=-.6,open=.85,mouth=dict(o=0,c=-.4),breath=br),DF,(.78,.75,.02),.90,'cam')]
        if sh=='s7b':
            up=ss(.45,1.15,t);sm=ss(d-1.15,d-.55,t);return[('maya',dict(yaw=.25-.45*sm,tilt=.10*(1-up)*ss(0,.4,t)-.03*sm,hy=22*ss(.0,.4,t)*(1-up),open=(.62+.4*up)*bl,looky=.8*(1-up),lookx=.4*(1-up),brow=.45-.85*sm,mouth=dict(o=0,c=-.45+1.35*sm,skew=.35*sm),pack=1,propL='bag',handL=(455,mix(1500,1130,back(.45,1.25,t))),bendL=.6,wave=.10*sway(t,.8)*(1-sm*.6),handR=(885,1250),breath=br,sway=sway(t,.55)),DK,(.1,-1.0,0),.88,'cam')]
        if sh=='s8':
            tk=s.mouth(['m3'],T,.55);k=ss(.9,1.25,t);return[('maya',dict(yaw=-.30+.12*k,tilt=.05-.09*k,hy=-tk['o']*6,open=.88*bl,brow=-.62,raise_=.12*k,mouth=dict(tk,skew=.3),pack=1,breath=br,lookx=-.35+.2*k,sway=sway(t,.5)),DK,(.05,-1.0,0),.88,'cam')]
        if sh=='s9':
            tk=s.mouth(['b3'],T,-.5,1.2);p=out(0,.25,t);return[('berto',dict(yaw=.12*sway(t,1.1),tilt=.06*sway(t,2.4)*(1-ss(d-.4,d,t)),hy=-tk['o']*12-10*p,open=1.0,brow=-1.,raise_=.0,mouth=dict(tk,grit=1 if .1<tk['o']<.36 else 0,w=1.12),handL=mix((330,930),(255,720+14*sway(t,3)),p),handR=mix((1070,930),(1145,720-14*sway(t,3)),p),bendL=-1,bendR=1,breath=br,lean=.025*sway(t,1.2)),DF,(.02,.95,.02),.90,'cam')]
        if sh=='s11':
            c=t*2.6;f_=c-math.floor(c);return[('berto',dict(yaw=.22+.05*sway(t,.6),tilt=.06+.03*sway(t,1.3),hy=6*abs(sway(t,1.3)),open=.62*bl,looky=.9,lookx=.3,brow=-.1,raise_=.3,mouth=dict(o=.22+.12*abs(sway(t,1.3)),w=1.1,c=1.),legs='sit',propR='cash',handR=(800,945),handL=(620+60*abs(math.sin(f_*3.14)),900-46*abs(math.sin(f_*3.14))),bendL=1.,bendR=-1.,breath=br),dict(side=1,shade=.75,rim=.7,rimCol='#ffc070'),(.10,2.22,-.22),.88,'cam')]
        return[]
    # ---- camera: (pos, target, vertical fov, roll)
    def cam(s,sh,t):
        d=(s.shots[sh][1]-s.shots[sh][0])/FPS;k=ss(0,d,t);l=clamp(t/d);hh=(.004*sway(t,.31),.004*sway(t,.23,1.),.005*sway(t,.37,2.))   # breath of hand-held
        def R(p0,p1,t0,t1,f0,f1,r0=0,r1=0,e=None): e=k if e is None else e;p=mix(p0,p1,e);return(tuple(a+b for a,b in zip(p,hh)),mix(t0,t1,e),mix(f0,f1,e),mix(r0,r1,e))
        if sh=='s1a': return R((.34,-.86,1.36),(.22,-.70,1.31),(.0,0,1.165),(.0,0,1.175),36,34,-.10,-.05,l)
        if sh=='s1b': return R((1.05,.62,1.02),(.88,.40,1.06),(-.04,-1,1.42),(-.02,-1,1.44),46,43,.03,.0)
        if sh=='s2a': return R((1.75,-6.0,.34),(1.25,-5.1,.38),(.25,0,2.15),(.2,0,1.95),50,50,.03,.0,l)
        if sh=='s2b': return R((.55,1.15,5.2),(.25,.95,4.35),(.08,-1.3,.35),(.05,-1.15,.55),47,45,-.05,.02,l)
        if sh=='s3': return R((1.15,-1.55,1.62),(.35,-1.30,1.52),(-.02,2.2,1.30),(-.14,2.0,1.32),48,44,.02,0,l)
        if sh=='s4': return R((-.40,-2.55,.66),(-.20,-1.45,.98),(.04,1,1.36),(.03,1,1.40),50,46,-.03,.0,l)
        if sh=='s5': e=out(0,.32,t)*.82+.18*l;return R((1.30,1.15,1.20),(.98,.56,1.22),(.0,-1,1.26),(-.02,-1,1.40),46,43,0,-.03,e)
        if sh=='s6': return R((-.52,-2.22,1.58),(-.42,-2.06,1.55),(.20,1,1.33),(.23,1,1.36),42,39,.02,.02,l)
        if sh=='s7a': return R((2.40,-8.93,2.30),(2.375,-8.88,2.29),(.12,0,1.55),(.12,0,1.50),33,32,0,0,l)
        if sh=='s7b': return R((1.02,1.25,.95),(.92,.98,1.12),(-.05,-1,1.0),(-.02,-1,1.16),50,47,.03,.0)
        if sh=='s8': return R((.95,.62,1.24),(.80,.32,1.33),(-.04,-1,1.38),(-.01,-1,1.40),45,43,0,.02,l)
        if sh=='s9': return R((.10,-2.5,.50),(.05,-2.0,.62),(.02,1,1.45),(.02,1,1.48),58,56,.05,-.03,l)
        if sh=='s10': e=ss(0,d,t);return R((.75,-4.6,.45),(.0,-3.7,-.05),(0,0,.0),(0,0,-.04),40,37,.05,0,e)
        if sh=='s11': return R((-1.25,-1.55,1.55),(-.65,-.85,1.32),(.1,2.4,.92),(.10,2.4,.95),52,47,-.02,.0,l)
        if sh=='s12': e=ss(.2,d*.80,t);p=R((.16,-.66,.88),(.115,-.36,.50),(.02,.08,0),(.088,-.098,0),40,34,.05,-.07,e);return p
