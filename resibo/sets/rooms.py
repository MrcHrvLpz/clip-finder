"""Interiors and inserts: water station (cool fluorescent), sala (warm lamp), padlock cutaway, biscuit-tin receipts."""
import math,random,os
from kit import *
import street
def jug(x,y,z,m,cap,s=1.):
    cyl((x,y,z+.17*s),.135*s,.34*s,m,seg=28);[tube([(x+math.cos(a*math.pi/12)*.137*s,y+math.sin(a*math.pi/12)*.137*s,z+q*s) for a in range(24)],.010*s,m,cyclic=True,res=2) for q in(.03,.11,.19,.27,.33)]
    cyl((x,y,z+.385*s),.135*s,.09*s,m,r2=.045*s,seg=28);cyl((x,y,z+.45*s),.034*s,.07*s,m,seg=20);cyl((x,y,z+.49*s),.040*s,.03*s,cap,seg=20)
def station():
    tw=mat('tw','#e6f0f2',.35,.5,kind='tile',col2='#cfe0e6',size=.16,u=(1,.0,0),grout='#a9bcc4');ts=mat('ts','#dfeaee',.35,.5,kind='tile',col2='#c6d8e0',size=.16,u=(0,1,0),grout='#a9bcc4');tb=mat('tb','#3d8fd0',.3,.5,kind='tile',col2='#1f5b9c',size=.075,u=(1,0,0),var=.9,grout='#cfe3ee')
    fl=mat('fl','#8fa9b4',.5,.4,kind='tile',col2='#6f8b98',size=.33,u=(1,0,0),v=(0,1,0),grout='#5d747e');cl=mat('cl','#dfe8ea',.9,.1,kind='plaster',col2='#b9c6ca',z0=-9);st=mat('steel','#aeb9c0',.3,.6,0,kind='mottle',col2='#7f8d96',s=4);sd=mat('steeld','#46535c',.4,.5);bl=mat('jug','#3a93e0',.2,.7);cp=mat('cap','#f2f6f8',.4,.4);pv=mat('pvc','#2f74c4',.4,.4);wht=mat('wht','#f3f6f6',.6,.3)
    box(-2.6,2.6,-3,3.4,-.1,0,fl);box(-2.6,2.6,3.4,3.5,0,1.55,tw);box(-2.6,2.6,3.36,3.5,1.55,1.63,tb);box(-2.6,2.6,3.4,3.5,1.63,2.9,cl);box(-2.7,-2.6,-3,3.5,0,2.9,ts);box(2.6,2.7,-3,3.5,0,2.9,ts);box(-2.6,2.6,-3,3.5,2.9,3,cl)
    # counter with mosaic front
    box(-2.6,2.6,.85,1.5,0,.86,tb);box(-2.6,2.6,.78,1.56,.86,.92,st,bev=.012);[box(-1.6+i*.09,-1.56+i*.09,.86,1.46,.921,.93,sd) for i in range(36)]
    # shelves of jugs
    for z in(.75,1.42): box(-2.3,.35,3.0,3.38,z-.035,z,st)
    for z in(0.02,.75,1.42):
        for i in range(8): jug(-2.12+i*.325,3.17,z,bl,cp,.98)
    # tank, filters, pipes
    cyl((1.55,2.9,.98),.36,1.5,st,seg=36);cyl((1.55,2.9,1.80),.36,.16,st,r2=.12,seg=36);[cyl((1.55,2.9,z),.366,.02,sd,seg=36) for z in(.45,1.0,1.55)]
    for i in range(3): x=2.18;y=2.75-i*.34;cyl((x+.2,y,1.45),.075,.5,pv,seg=20);cyl((x+.2,y,1.73),.085,.08,wht,seg=20)
    tube([(1.55,2.9,1.86),(1.55,2.9,2.35),(-2.3,3.3,2.35)],.022,pv);tube([(1.55,2.9,2.35),(2.38,2.75,2.35),(2.38,2.75,1.76)],.022,pv);tube([(2.38,1.2,2.3),(2.38,2.6,2.3)],.022,pv)
    for x in(-1.25,-.35,.62):   # goosenecks on the counter
        cyl((x,1.42,.95),.03,.06,sd);tube([(x,1.42,.95),(x,1.42,1.52)]+[(x,1.42-.10+.10*math.cos(a*math.pi/8),1.52+.10*math.sin(a*math.pi/8)) for a in range(1,8)]+[(x,1.22,1.52),(x,1.22,1.46)],.015,st);box(x-.05,x+.05,1.40,1.44,1.12,1.14,pv)
    jug(-1.25,1.22,.93,bl,cp,.95);jug(1.35,1.15,.93,bl,cp,.95);jug(1.72,1.22,.93,bl,cp,.95)
    sg=street.text_img(os.path.join(street.TMP,'sg2.png'),900,300,'#1f78c8',[('TUBIG NI ATE',450,110,104,'#ffffff'),('WATER REFILLING STATION',450,215,50,'#bfe6ff')]);plane((-.85,3.39,2.2-.0),(.72,0,0),(0,0,.24),mat('sg2','#ffffff',.5,.3,img=sg,static=False))
    tubeM=mat('fluo','#e9fbff',emit=9.,static=False)
    for x in(-1.0,1.1): box(x-.62,x+.62,1.55,1.73,2.82,2.9,wht);cyl((x,1.6,2.80),.02,1.16,tubeM,axis='X');cyl((x,1.68,2.80),.02,1.16,tubeM,axis='X')
def sala():
    wl=mat('swall','#c9a983',.9,.1,kind='plaster',col2='#a5835c',bump=.1,z0=-9);fl=mat('sfl','#8a5a3c',.45,.4,kind='wood',col2='#5c3823',axis='X');cl=mat('scl','#d8c6a6',.9,.1);wd=mat('swd','#5a2f1c',.35,.5,kind='wood',col2='#341708',axis='X');le=mat('leather','#5b3020',.38,.55,kind='mottle',col2='#3d1d12',s=3,bump=.05);cu=mat('cush','#e8a531',.9,.1,kind='mottle',col2='#c67f1d',s=16);rug=mat('rug','#96232a',.95,.05,kind='mottle',col2='#6d141d',s=30,bump=.2);rg2=mat('rug2','#dcae5a',.95,.05);wh=mat('swh','#ece5d5',.5,.4);dk=mat('sdk','#2a1a14',.5,.4)
    box(-3,3,-3,3.4,-.1,0,fl);box(-3,3,3.4,3.5,0,2.9,wl);box(-3.1,-3,-3,3.5,0,2.9,wl);box(3,3.1,-3,3.5,0,2.9,wl);box(-3,3,-3,3.5,2.9,3,cl);box(-3,3,3.36,3.4,0,.12,wd)
    box(-1.9,1.9,-.2,2.2,0,.015,rug);[box(-1.78,1.78,a,a+.04,.015,.018,rg2) for a in(-.1,2.06)]
    # sofa
    box(-1.35,1.35,2.35,3.25,.12,.42,le,bev=.05);[box(-1.32+i*.885,-1.32+i*.885+.865,2.28,2.98,.38,.56,le,bev=.06) for i in range(3)];[box(-1.32+i*.885,-1.32+i*.885+.865,2.92,3.22,.5,1.05,le,bev=.09) for i in range(3)];[box(s*1.5-.17,s*1.5+.17,2.3,3.25,.1,.74,le,bev=.08) for s in(-1,1)]
    [cyl((-1.32+i*.885+.2+k*.23,2.925,.80),.014,.02,dk,axis='Y') for i in range(3) for k in range(3)]
    q=box(-.19,.19,-.07,.07,-.19,.19,cu,bev=.06);q.location=(-1.02,2.78,.74);q.rotation_euler=(-.25,.35,.2);q=box(-.19,.19,-.07,.07,-.19,.19,cu,bev=.06);q.location=(1.08,2.80,.74);q.rotation_euler=(-.25,-.2,-.1)
    # table, mug, lamp, frames, window
    box(-.85,.85,.75,1.45,.40,.46,wd,bev=.012);[box(x-.035,x+.035,y-.035,y+.035,0,.4,wd) for x in(-.76,.76) for y in(.84,1.36)];cyl((-.62,1.2,.51),.045,.1,wh,seg=24)
    cyl((2.15,2.85,.02),.17,.04,dk,seg=28);cyl((2.15,2.85,.8),.014,1.5,dk);sh=mat('shade','#ffdf9e',emit=3.4,static=False);cyl((2.15,2.85,1.68),.25,.34,sh,r2=.16,seg=32)
    R=random.Random(4);pal=['#7fa7b5','#d08a5a','#8fae78']
    for i,x in enumerate((-1.0,-.35,.32)):
        z=1.78+(i%2)*.10;box(x-.21,x+.21,3.37,3.4,z-.27,z+.27,dk,bev=.008);box(x-.17,x+.17,3.36,3.372,z-.23,z+.23,wh);box(x-.13,x+.13,3.355,3.362,z-.18,z+.18,mat('ph%d'%i,pal[i],.6,.3));
        for k in(-.05,.05): cyl((x+k,3.352,z-.06),.045,.006,dk,axis='Y');cyl((x+k,3.350,z+.02),.03,.006,mat('sk','#b57a52'),axis='Y')
    gl=mat('sgl','#33408a',emit=.9,static=False);box(-2.75,-1.75,3.385,3.399,1.05,2.2,gl);[box(-2.75+i*.25-.01,-2.75+i*.25+.01,3.35,3.38,1.05,2.2,dk) for i in range(5)];cur=mat('curt','#9c4a34',.95,.05)
    for s0,s1 in((-2.95,-2.55),(-1.95,-1.55)): [cyl((s0+i*.05,3.31,1.62),.032,1.4,cur,seg=10) for i in range(int((s1-s0)/.05)+1)]
    cyl((-2.25,3.31,2.34),.014,1.6,dk,axis='X')
    # money + keys on the table
    gr=mat('peso','#8fbf8e',.8,.1,static=False);gr2=mat('peso2','#6f9fd0',.8,.1,static=False);[box(-.1,.1,-.045,.045,0,.004,[gr,gr2][i%2],rot=(0,0,R.random()*.5)).__setattr__('location',(.28+R.random()*.05,1.0+R.random()*.04,.465+i*.005)) for i in range(12)]
    [box(-.1,.1,-.045,.045,0,.004,[gr,gr2][i%2]).__setattr__('location',(-.10+i*.02,1.17+i*.01,.465+i*.004)) for i in range(7)]
RW,RH=640,960
def receipt_tex(path,month,amt,no):
    from PIL import Image,ImageDraw,ImageFont
    import numpy as np
    F=lambda s:ImageFont.truetype(street.FONT,s);im=Image.new('RGB',(RW,RH),'#f4ecd6');d=ImageDraw.Draw(im);K='#40343a';B='#23408f'
    d.rectangle((22,22,RW-22,RH-22),outline=K,width=5);d.text((RW/2,86),'RESIBO',font=F(76),fill=K,anchor='mm');d.text((RW/2,146),'UPA SA KWARTO',font=F(32),fill='#8a7b78',anchor='mm');d.text((RW-46,196),f'No. {no:04d}',font=F(28),fill='#b3242b',anchor='rm')
    for i,(a,b) in enumerate((('PANGALAN','MAYA D. RAMOS'),('BUWAN',month),('HALAGA','P '+amt))):
        y=262+i*104;d.text((48,y),a,font=F(24),fill='#8a7b78',anchor='lm');d.line((48,y+62,RW-48,y+62),fill='#b8a99a',width=3);d.text((56,y+38),b,font=F(40),fill=B,anchor='lm')
    d.text((48,650),'TINANGGAP NI',font=F(24),fill='#8a7b78',anchor='lm');d.line((48,800,RW-48,800),fill=K,width=4);d.text((RW/2,834),'BERTO M. CRUZ',font=F(32),fill=K,anchor='mm')
    # scrawled signature
    p=[];R=random.Random(no)
    for i in range(240):
        t=i/239;p.append((120+t*360+math.sin(t*38)*26*(1-t*.4),742+math.sin(t*38+1.2)*46*(1-t*.75)*(1 if t<.32 else .62)+math.sin(t*9)*8-t*18+R.random()*.6))
    for w in(8,): d.line(p,fill=B,width=w,joint='curve')
    d.line([(110,782),(300,768),(530,752)],fill=B,width=6)
    st=Image.new('RGBA',(360,170),(0,0,0,0));q=ImageDraw.Draw(st);q.rounded_rectangle((8,8,352,162),18,outline='#c9252d',width=12);q.text((180,86),'PAID',font=F(108),fill='#c9252d',anchor='mm');a=np.array(st);n=np.random.default_rng(no).random((170,360));a[...,3]=(a[...,3]*(n>.10)*.9).astype('u1');st=Image.fromarray(a).rotate(13,expand=True,resample=Image.BICUBIC);im.paste(st,(262,470),st);im.save(path);return path
MONTHS=[('ENERO','4,500'),('PEBRERO','4,500'),('MARSO','4,500'),('ABRIL','4,500'),('MAYO','4,500'),('HUNYO','4,500')]
def tin_table():
    wd=mat('twd','#7a4a2c',.5,.4,kind='wood',col2='#4a2813',axis='X',bump=.12);bl=mat('tinb','#1f4fa0',.35,.6);gd=mat('ting','#e2b54a',.35,.6);ins=mat('tini','#b9bec6',.35,.6,static=False);dk=mat('tdk','#241a1c')
    box(-1.6,1.6,-1.4,1.4,-.06,0,wd);[box(-1.6,1.6,-1.4+i*.35-.003,-1.4+i*.35+.003,-.01,.0006,dk) for i in range(1,8)]
    # biscuit tin (wall ring, floor, rolled rims) and its lid
    cyl((-.02,.40,.004),.215,.008,ins,seg=48)
    n=48
    for r,m in((.22,bl),(.212,ins)):
        vs=[(math.cos(i*2*math.pi/n)*r-.02,math.sin(i*2*math.pi/n)*r+.40,z) for z in(0,.13) for i in range(n)];me=D.meshes.new('ring');me.from_pydata(vs,[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);[setattr(p,'use_smooth',True) for p in me.polygons];obj('ring',me,m)
    for z,r in((.13,.221),(.012,.221)): tube([(math.cos(i*2*math.pi/n)*r-.02,math.sin(i*2*math.pi/n)*r+.40,z) for i in range(n)],.0045,gd,cyclic=True,res=3)
    lid=cyl((.44,.42,.018),.226,.036,bl,seg=48);tube([(.44+math.cos(i*2*math.pi/n)*.226,.42+math.sin(i*2*math.pi/n)*.226,.036) for i in range(n)],.005,gd,cyclic=True,res=3);tube([(.44+math.cos(i*2*math.pi/n)*.16,.42+math.sin(i*2*math.pi/n)*.16,.037) for i in range(n)],.003,gd,cyclic=True,res=2)
    li=street.text_img(os.path.join(street.TMP,'lid.png'),600,300,'#1f4fa0',[('BISCUITS',300,120,100,'#f3d27a'),('EST. NOONG BATA KA PA',300,205,34,'#ffffff')]);plane((.44,.42,.0375),(.13,0,0),(0,.065,0),mat('lidt','#ffffff',.4,.4,img=li,static=False))
def receipt(i):
    m=mat('rc%d'%i,'#ffffff',.85,.1,img=receipt_tex(os.path.join(street.TMP,f'rc{i}.png'),*MONTHS[i],118+i*7),static=False)
    w,h,nx,ny=.17,.255,6,10;vs=[];uv=[]
    for b in range(ny+1):
        for a in range(nx+1): u=a/nx;v=b/ny;vs.append(((u-.5)*w,(v-.5)*h,.0035+.010*(2*v-1)**4+.006*(2*u-1)**2*abs(math.sin(i+v*2))));uv.append((u,v))
    fs=[(b*(nx+1)+a,b*(nx+1)+a+1,(b+1)*(nx+1)+a+1,(b+1)*(nx+1)+a) for b in range(ny) for a in range(nx)];me=D.meshes.new('rc');me.from_pydata(vs,[],fs);l=me.uv_layers.new(name='UVMap')
    for lp in me.loops: l.data[lp.index].uv=uv[lp.vertex_index]
    for p in me.polygons: p.use_smooth=True
    return obj('receipt%d'%i,me,m)
def cutaway():
    """padlock sliced open; returns (shackle, latchL, latchR, spring, pins)"""
    br=matcap('cbr','#4a2c08','#c98f2c','#ffe39a',rough=.3);bd=matcap('cbd','#2a1804','#8a5a16','#d9a544',rough=.4);st=matcap('cst','#2b2f3a','#8d97a6','#f4f8ff',rough=.2);dk=matcap('cdk','#0c0a0e','#231d20','#4a4038',rough=.5);sp=matcap('csp','#3a3f4a','#b9c2cf','#ffffff',rough=.2);cop=matcap('ccu','#4a1c0a','#c8683a','#ffc8a0',rough=.3)
    box(-.62,.62,.06,.20,-1.0,0,bd,bev=.02)                                     # back plate
    for x0,x1,z0,z1 in((-.62,-.50,-1,0),(.50,.62,-1,0),(-.5,.5,-1,-.88),(-.20,.20,-.12,0),(-.5,.5,-.50,-.40)): box(x0,x1,-.12,.08,z0,z1,br,bev=.012)
    box(-.5,.5,.045,.06,-.88,-.12,dk)
    # keyway cylinder and pin stacks
    box(-.42,.42,-.06,.05,-.86,-.72,br,bev=.02);pins=[]
    for i in range(5):
        x=-.30+i*.15;box(x-.055,x-.043,-.08,.04,-.72,-.50,bd);box(x+.043,x+.055,-.08,.04,-.72,-.50,bd);hh=.05+.022*((i*3)%4)
        a=cyl((x,-.02,-.72+hh/2),.036,hh,cop,seg=20);b=cyl((x,-.02,-.72+hh+.03),.036,.05,st,seg=20);z0=-.72+hh+.055;coil=tube([(x+math.cos(t*.62)*.028,-.02+math.sin(t*.62)*.028,z0+(-.50-z0)*t/50) for t in range(51)],.0055,sp,res=2);pins.append((a,b,coil))
    # shackle: long left leg, short right leg, with locking notches
    leg=[(-.36,0,-.385),(-.36,0,.62)]+[(-.36*math.cos(a*math.pi/20),0,.62+.36*math.sin(a*math.pi/20)) for a in range(1,20)]+[(.36,0,.62),(.36,0,-.345)]
    sh=tube(leg,.078,st,res=10);sh=join([sh]+[cyl((s*.36,0,-.27),.0805,.085,dk,seg=24) for s in(-1,1)],'shackle')
    def latch(s): return join([box(s*.10-.11,s*.10+.11,-.05,.05,-.33,-.21,st,bev=.012),cyl((s*.235,0,-.27),.05,.06,st,axis='X',seg=20)],'latch%d'%s)
    L,R=latch(-1),latch(1);spr=tube([(-.5+t/120,math.cos(t*.7)*.035,math.sin(t*.7)*.035) for t in range(121)],.008,sp,res=3);spr.location=(0,-.03,-.27)
    return sh,L,R,spr,pins
