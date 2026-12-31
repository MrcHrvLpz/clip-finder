"""Exterior: two-storey rental house, gate, street, neighbours. Gate line y=0, house front y=3.2, street y<-1.2, far side y=-9."""
import math,random
from kit import *
import kit
def text_img(path,w,h,bg,items):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
    for t,x,y,s,c in items: d.text((x,y),t,font=ImageFont.truetype(FONT,s),fill=c,anchor='mm')
    im.save(path);return path
import os
FONT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'sprites/ArchivoBlack.ttf')
def window(x,y,z,w,h,face,lit,trim,frame,grille=True,curtain='#c9b48a'):
    """face=-1 looks toward -y, +1 toward +y"""
    f=face;t=.09
    A=lambda x0,x1,z0,z1,d0,d1,m,b=0.012:box(x0,x1,min(y+f*d0,y+f*d1),max(y+f*d0,y+f*d1),z0,z1,m,bev=b)
    A(x-w/2-t,x+w/2+t,z+h/2,z+h/2+t,0,.09,trim);A(x-w/2-t-.04,x+w/2+t+.04,z-h/2-t,z-h/2,0,.15,trim)
    A(x-w/2-t,x-w/2,z-h/2,z+h/2,0,.09,trim);A(x+w/2,x+w/2+t,z-h/2,z+h/2,0,.09,trim)
    A(x-w/2,x+w/2,z-h/2,z+h/2,.0,.012,lit,0)
    for i in range(3):
        q=x-w/2+w*i/2;A(q-.02,q+.02,z-h/2,z+h/2,.012,.05,frame,0)
    for q in(z-h/2+.02,z+h*.18,z+h/2-.02): A(x-w/2,x+w/2,q-.02,q+.02,.012,.05,frame,0)
    if grille:
        n=max(3,int(w/.16))
        for i in range(n+1): cyl((x-w/2+w*i/n,y+f*.11,z),.007,h,frame,seg=6)
        for q in(-.3,.3): cyl((x,y+f*.11,z+h*q),.007,w,frame,axis='X',seg=6)
def aircon(x,y,z,f,body,dark):
    box(x-.42,x+.42,y if f>0 else y-.36,y+.36 if f>0 else y,z,z+.58,body,bev=.02);yy=y+f*.365
    cyl((x-.10,yy,z+.29),.225,.012,dark,axis='Y',seg=32)
    for r in(.06,.11,.16,.21): tube([(x-.10+math.cos(a*math.pi/16)*r,yy+f*.012,z+.29+math.sin(a*math.pi/16)*r) for a in range(32)],.006,body,cyclic=True,res=1)
    for i in range(6): box(x+.2,x+.37,min(yy,yy+f*.008),max(yy,yy+f*.008),z+.12+i*.06,z+.14+i*.06,dark)
    for s in(-.3,.3): box(x+s-.02,x+s+.02,min(y,y+f*.4),max(y,y+f*.4),z-.05,z,dark);tube([(x+s,y,z-.34),(x+s,y+f*.36,z-.04)],.014,dark,res=2)
def pot(x,y,r,h,m,leafs,rs,kind='bush'):
    cyl((x,y,h/2),r*.72,h,m,r2=r,seg=20);cyl((x,y,h-.03),r*1.08,.07,m,seg=20)
    R=random.Random(rs);vs=[];fs=[];mi=[]
    for i in range(110 if kind=='bush' else 26):
        a=R.random()*6.283;el=R.random()
        if kind=='bush':
            rr=(.28+.42*R.random())*1.1;c=Vector((x+math.cos(a)*rr*.62*math.sin(el*3.1),y+math.sin(a)*rr*.62*math.sin(el*3.1),h+.08+el*.95));L=.10+R.random()*.07;d=Vector((math.cos(a),math.sin(a),R.random()*1.2-.3)).normalized();W=.4
        else:
            c=Vector((x,y,h));L=.35+R.random()*.35;d=Vector((math.cos(a)*.6,math.sin(a)*.6,.9+R.random()*.5)).normalized();W=.13
        u=d.cross(Vector((R.random()-.5,R.random()-.5,R.random()+.2))).normalized()*L*W;n=len(vs);dr=Vector((0,0,-L*.18));vs+=[c,c+d*L*.5+u,c+d*L+dr,c+d*L*.5-u];fs.append((n,n+1,n+2,n+3));mi.append(R.choice([0,0,1,1,2] if kind=='bush' else [0,1,3]))
    me=D.meshes.new('leaf');me.from_pydata(vs,[],fs);o=obj('leaf',me)
    for l in leafs: me.materials.append(l)
    for p,k in zip(me.polygons,mi): p.material_index=k
    return o
def build(dusk):
    lit1=mat('lit1','#ffd27a' if dusk else '#2a3036',static=False,emit=2.6 if dusk else 1.);lit2=mat('lit2','#ffbf66' if dusk else '#232b33',emit=2.0 if dusk else 1.,static=False);cold=mat('lit3','#9fe0ff' if dusk else '#28323a',emit=1.5 if dusk else 1.,static=False)
    if not dusk:   # daytime glass: dark, faintly reflecting sky
        for m in(lit1,lit2,cold): m.node_tree.nodes['E'].inputs['Strength'].default_value=.9
    mint=mat('mint','#8fc7b0',.9,.1,kind='stucco',col2='#5f8f7d',bump=.25);cream=mat('cream','#eadfc4',.85,.15,kind='plaster',col2='#b39d78',bump=.12);lower=mat('lower','#d9b98a',.9,.1,kind='stucco',col2='#96754f',bump=.25)
    trim=mat('trim','#d8662f',.6,.3,kind='mottle',col2='#b04a20');frame=mat('frame','#231d22',.5,.4);dark=mat('dark','#2b272c',.6,.3);body=mat('acbody','#e7e2d4',.5,.4,kind='mottle',col2='#c9bfa8',s=5)
    wall=mat('wall','#cfc4b1',.9,.1,kind='stucco',col2='#8c7f70',bump=.3);cap=mat('cap','#b8ab97',.9,.1,kind='concrete',col2='#85796a')
    pave=mat('pave','#c2ab8c',.85,.2,kind='concrete',col2='#8f7a62',joint=.62,bump=.1);walk=mat('walk','#a89a88',.9,.15,kind='concrete',col2='#6f6358',joint=1.2,bump=.2);curb=mat('curb','#b5aa9b',.9,.1,kind='concrete',col2='#756a5f')
    asph=mat('asph','#ab937b',.92,.2,kind='asphalt',col2='#857160',bump=.35);roof=mat('roof','#7a3b2c',.6,.3,kind='corr',col2='#4c231b',axis='X',bump=.4);roof2=mat('roof2','#3f7f78',.6,.3,kind='corr',col2='#71543c',axis='X',bump=.4)
    door=mat('door','#6d3a22',.6,.3,kind='wood',col2='#42200f',axis='Z',bump=.15);wood=mat('polew','#6b5645',.9,.1,kind='wood',col2='#40322a',axis='Z',bump=.3);cab=mat('cable','#141217',.7,.2,static=False)
    # ground
    box(-24,24,-7.4,-1.35,-.3,-.12,asph);box(-24,24,-1.35,-1.2,-.3,.0,curb,bev=.02);box(-24,24,-1.2,.12,-.3,-.001,walk);box(-4.6,4.6,.12,3.4,-.3,0.02,pave);box(-24,-4.6,.12,4,-.3,0,walk);box(4.6,24,.12,4,-.3,0,walk);box(-24,24,-7.55,-7.4,-.3,0,curb,bev=.02);box(-24,24,-9,-7.55,-.3,-.001,walk)
    dash=mat('dash','#c9b05c',.9,.1,kind='mottle',col2='#5a4f4c',s=6)
    for i in range(-6,7): box(i*3.2-.7,i*3.2+.7,-4.45,-4.33,-.121,-.116,dash)
    # house: ground floor recessed, upper floor overhangs
    box(-4.6,4.6,3.3,3.5,0,2.75,lower);box(-4.6,4.6,2.25,2.5,2.95,5.9,mint);box(-4.6,4.6,2.1,3.5,2.72,2.98,cream,bev=.02);box(-4.6,-4.4,2.5,8,2.95,5.9,mint);box(4.4,4.6,2.5,8,2.95,5.9,mint);box(-4.6,-4.42,3.3,8,0,2.8,lower);box(4.42,4.6,3.3,8,0,2.8,lower)
    box(-4.75,4.75,2.12,2.5,5.75,5.95,cream,bev=.02);box(-4.9,4.9,1.75,8,5.95,6.02,roof);box(-4.95,4.95,1.70,1.78,5.88,6.06,trim);box(-4.6,4.6,2.18,2.26,4.55,4.62,cream)
    for x in(-4.3,4.3): box(x-.14,x+.14,2.2,2.48,0,2.75,cream,bev=.015)
    window(-2.3,2.25,4.0,1.55,1.15,-1,lit1,trim,frame);window(2.6,2.25,4.05,1.15,.95,-1,cold,trim,frame);window(2.35,3.3,1.5,1.25,1.05,-1,lit2,cream,frame)
    aircon(.35,2.25,3.75,-1,body,dark);tube([(.72,2.2,3.8),(1.0,2.2,3.5),(1.0,2.2,3.0)],.022,body)
    box(-1.62,-.66,3.24,3.3,0,2.12,cream,bev=.01);box(-1.55,-.73,3.2,3.26,.02,2.05,door,bev=.01)
    for a,b in((.2,.95),(1.1,1.9)):
        for q in(-1.45,-1.10): box(q,q+.27,3.185,3.21,a,b,door,bev=.012)
    cyl((-.82,3.15,1.02),.03,.08,mat('brass','#d9a441',.3,.6,1,static=False),axis='Y')
    # upstairs clothes line
    shirt=[mat('cl%d'%i,c,.95,.05,static=False) for i,c in enumerate(['#e4573d','#f3c246','#5fa7d8','#f4eee0','#7f57a5','#48a884'])]
    cable((-4.2,1.75,5.35),(4.2,1.75,5.3),.10,cab,.008)
    R=random.Random(5)
    for i in range(9):
        x=-3.9+i*.52+R.random()*.12;
        if -3.2<x<-1.4: continue
        h=.38+R.random()*.25;w=.17+R.random()*.06;box(x-w,x+w,1.74,1.755,5.27-h,5.27,shirt[i%6],rot=(R.random()*.12-.06,0,0))
    # front wall + posts
    for a,b in((-4.6,-1.75),(1.75,4.6)): box(a,b,-.06,.12,0,1.55,wall);box(a,b,-.10,.16,1.55,1.63,cap,bev=.012)
    gi=mat('girl','#35222a',.45,.45,static=False)
    for a,b in((-4.55,-1.8),(1.8,4.55)):
        n=int((b-a)/.13)
        for i in range(n+1): x=a+(b-a)*i/n;cyl((x,.03,1.95),.011,.64,gi,seg=6);cyl((x,.03,2.31),.018,.09,gi,seg=6,r2=.0)
        for z in(1.72,2.18): cyl(((a+b)/2,.03,z),.013,b-a,gi,axis='X',seg=6)
    for x in(-1.6,1.6): box(x-.17,x+.17,-.14,.2,0,2.35,wall,bev=.015);box(x-.23,x+.23,-.2,.26,2.35,2.46,cap,bev=.02);lampm=mat('globe','#ffe1a0' if dusk else '#e9e2cf',emit=5. if dusk else .9,static=False);bpy.ops.mesh.primitive_uv_sphere_add(radius=.11,location=(x,.03,2.58),segments=20,ring_count=12);o=bpy.context.object;o.data.materials.append(lampm);[setattr(p,'use_smooth',True) for p in o.data.polygons]
    # plants
    lf=[mat('lf%d'%i,c,.7,.2,static=False) for i,c in enumerate(['#3f7a35','#5b9a3c','#e8468a','#c8452e'])];terra=mat('terra','#a8502f',.8,.2,kind='mottle',col2='#73321d')
    pot(-2.25,-.45,.24,.42,terra,lf,1);pot(2.35,-.42,.2,.36,terra,lf,2,'spike');pot(3.0,-.45,.24,.42,terra,lf,3);pot(-3.8,2.9,.2,.36,terra,lf,4,'spike');pot(1.3,2.95,.2,.34,terra,lf,6,'spike')
    # sari-sari store, left neighbour
    pink=mat('pink','#e3a27f',.9,.1,kind='stucco',col2='#a9684c',bump=.25);blue=mat('blueh','#8fa6bd',.9,.1,kind='stucco',col2='#5e7186',bump=.25)
    box(-11.6,-4.9,1.2,7,0,3.3,pink);box(-11.6,-4.9,1.9,7,3.3,5.3,blue);box(-11.8,-4.7,1.0,7,3.25,3.42,cream,bev=.02);box(-11.9,-4.7,1.5,7,5.3,5.4,roof2)
    window(-6.6,1.9,4.35,1.1,.9,-1,lit2,cream,frame);window(-9.4,1.9,4.35,1.1,.9,-1,cold,cream,frame)
    box(-8.7,-5.5,1.15,1.2,.95,2.35,dark);sh=mat('shelf','#ffcf7a' if dusk else '#6b5138',emit=1.6 if dusk else .7,static=False);box(-8.6,-5.6,1.13,1.15,1.05,2.25,sh)
    for i in range(16):
        for k in range(3): x=-8.45+i*.185;box(x,x+.12,1.08,1.13,1.1+k*.38,1.1+k*.38+.2+R.random()*.08,shirt[R.randrange(6)])
    for i in range(15): box(-8.7+i*.23-.008,-8.7+i*.23+.008,1.02,1.036,.95,2.35,frame)
    aw=[mat('aw0','#d6433a',.8,.1),mat('aw1','#f4ead2',.8,.1)]
    for i in range(12): box(-8.8+i*.29,-8.8+(i+1)*.29,.15,1.2,2.5,2.53,aw[i%2],rot=(.42,0,0))
    sg=text_img(os.path.join(TMP,'sign.png'),1024,220,'#f3c437',[('ALING CORA',512,84,108,'#b3242b'),('SARI-SARI STORE',512,172,52,'#20407a')]);plane((-7.1,.98,2.98),(1.35,0,0),(0,0,.29),mat('sign','#ffffff',.6,.2,img=sg,static=False))
    # right neighbour
    box(4.9,11.5,1.6,7,0,5.0,cream);box(4.8,11.7,1.2,7,5.0,5.1,roof2);window(6.4,1.6,3.6,1.2,1,-1,lit1,trim,frame);window(9.2,1.6,3.6,1.2,1,-1,lit2,trim,frame);window(6.4,1.6,1.4,1.2,1,-1,cold,trim,frame)
    # far side of the street (behind Maya)
    cols=[pink,mint,cream,blue,lower,pink];x=-17.5;hs=[3.1,4.9,3.4,5.0,3.2,4.6];ws=[5.6,6,5.4,6.2,5.8,6]
    for i in range(6):
        w=ws[i];h=hs[i];yf=-9-(i%2)*.7;box(x,x+w-.25,-15,yf,0,h,cols[i]);box(x-.15,x+w-.1,-15,yf+.45,h,h+.09,roof if i%2 else roof2)
        for fl in range(1 if h<4 else 2):
            for q in(.28,.72): window(x+w*q,yf,1.45+fl*2.3,1.05,.95,1,[lit1,lit2,cold,lit2][(i*2+fl+int(q*3))%4],[trim,cream][i%2],frame,grille=(fl==0))
        if h>4: box(x+.2,x+w-.45,yf,yf+.75,2.55,2.66,cap);[cyl((x+.3+k*.2,yf+.7,3.0),.012,.7,gi,seg=6) for k in range(int((w-.8)/.2))];cyl((x+w/2-.1,yf+.7,3.35),.02,w-.7,gi,axis='X')
        x+=w
    for i in range(14):
        xx=-16+i*2.45;box(xx,xx+2.3,-8.55,-8.42,0,.75,wall);box(xx,xx+2.3,-8.58,-8.39,.75,.82,cap);[cyl((xx+.1+k*.21,-8.48,1.1),.01,.56,gi,seg=6) for k in range(11)]
    # poles + tangle of wires
    for px,py in((-5.3,-.75),(9.5,-.75),(-2.4,-7.9),(12,-7.9)):
        cyl((px,py,4.1),.13,8.4,wood,r2=.09,seg=12);box(px-.95,px+.95,py-.06,py+.06,7.3,7.42,wood);box(px-.7,px+.7,py-.05,py+.05,6.6,6.7,wood)
        for q in(-.8,-.3,.3,.8): cyl((px+q,py,7.48),.035,.13,body,seg=8)
        cyl((px+.32,py-.1,5.9),.2,.6,dark,seg=16)
    for z,s,o in((7.5,.5,-.8),(7.5,.55,-.3),(7.5,.45,.3),(7.5,.6,.8),(6.7,.7,-.5),(6.7,.8,.4),(6.3,.9,0)):
        cable((-5.3+o*.2,-.75+o*.3,z),(9.5+o*.2,-.75+o*.3,z),s,cab);cable((-24,-.75+o*.3,z),(-5.3,-.75+o*.3,z),s,cab);cable((-2.4,-7.9+o*.3,z),(12,-7.9+o*.3,z),s,cab);cable((-24,-7.9+o*.3,z),(-2.4,-7.9+o*.3,z),s,cab)
    for q in range(4): cable((-5.3,-.75,6.6+q*.15),(-3.6+q*2.2,2.2,5.6),.25,cab,.009);cable((-2.4,-7.9,6.8+q*.12),(-5.3,-.75,6.9+q*.1),.3,cab,.009)
    # parked tricycle-ish van on the far side
    vb=mat('van','#d9dfe0',.35,.5,kind='mottle',col2='#a9aeb2',s=3);tyre=mat('tyre','#17151a',.8,.2)
    box(3.0,6.6,-7.1,-5.6,.25,.98,vb,bev=.12);box(3.5,6.3,-7.0,-5.7,.95,1.6,vb,bev=.16);box(3.7,4.75,-5.715,-5.69,1.05,1.48,dark,bev=.01);box(4.9,6.05,-5.715,-5.69,1.05,1.48,dark,bev=.01);box(6.55,6.63,-6.95,-5.75,.35,.5,dark,bev=.02)
    for x in(3.75,5.9): cyl((x,-5.66,.2),.32,.18,tyre,axis='Y',seg=24);cyl((x,-5.56,.2),.17,.03,vb,axis='Y',seg=16)
    belongings(leafs=lf,cloth=shirt)
    if dusk:
        lm=mat('strl','#ffd9a0',emit=14.,static=False);box(-2.4,-1.4,-7.95,-7.85,6.02,6.08,dark);box(-1.55,-1.15,-8.0,-7.8,5.95,6.03,lm)
def belongings(leafs,cloth):
    cloth=[mat('cs%d'%i,c,.95,.05) for i,c in enumerate(['#e4573d','#f3c246','#5fa7d8','#f4eee0'])]
    card=mat('card','#c08a52',.85,.15,kind='mottle',col2='#94622f',s=7);tape=mat('tape','#dcc08a',.4,.4);blue=mat('tub','#3b7fc0',.45,.4);white=mat('fanw','#ece8dc',.45,.4);dk=mat('fand','#39424c',.5,.3)
    def carton(x,y,z,w,d,h,r,open_=False):
        ps=[box(-w/2,w/2,-d/2,d/2,0,h,card,bev=.008),box(-.035,.035,-d/2-.003,d/2+.003,-.0,h+.003,tape)]
        if open_:
            for sx in(-1,1): f=box(-.12,.12,-d/2,d/2,-.004,.004,card);f.location=(sx*(w/2+.09),0,h+.04);f.rotation_euler=(0,sx*.55,0);ps.append(f)
            for i in range(4): ps.append(box(-w/2+.05+i*w*.22,-w/2+.05+i*w*.22+w*.2,-d*.36,d*.36,h-.02,h+.05+(i%3)*.05,cloth[i],bev=.03))
        o=join(ps,'carton');o.location=(x,y,z);o.rotation_euler=(0,0,r);return o
    carton(1.35,-.62,0,.62,.46,.44,.18);carton(1.32,-.60,.44,.50,.40,.34,-.22,True);carton(.86,-1.0,0,.44,.34,.30,.5);carton(-.92,-.88,0,.56,.44,.40,-.25,True);carton(-1.55,-.95,0,.44,.38,.34,.3)
    # electric fan
    x,y=1.98,-.92;cyl((x,y,.03),.19,.05,dk,seg=24);cyl((x,y,.42),.022,.76,white);cyl((x,y,.92),.06,.16,white,axis='Y')
    for k in(-.05,.05):
        for r in(.07,.13,.19,.24): tube([(x+math.cos(a*math.pi/14)*r,y-.08+k,.92+math.sin(a*math.pi/14)*r) for a in range(28)],.005,white,cyclic=True,res=1)
    for a in range(3): b=box(-.05,.05,-.004,.004,.04,.2,blue,bev=.003);b.location=(x,y-.08,.92);b.rotation_euler=(.3,a*2.094+.3,0)
    # rolled mat + basin
    cyl((-2.35,-.98,.12),.12,.95,mat('banig','#d9b45b',.85,.1,kind='wood',col2='#b0432f',axis='X'),axis='X',seg=20);cyl((-1.55,-.95,.40),.17,.12,blue,r2=.24,seg=24)
def gate_leaf(side,m,frame):
    """leaf with its origin on the hinge (outer edge); side=-1 left"""
    ps=[];s=-side;W=1.42;f=.045
    for x0,x1,z0,z1,d in((.02,W-.02,.09,.14,.026),(.02,W-.02,1.40,1.46,.026),(.02,W-.02,1.98,2.02,.026),(0,f*1.3,.08,2.03,.032),(W-f*1.3,W,.08,2.03,.032)): ps.append(box(min(s*x0,s*x1),max(s*x0,s*x1),-d,d,z0,z1,frame,bev=.005))
    for i in range(9): ps.append(box(min(0,s*W),max(0,s*W),-.018,.012,.155+i*.139,.155+i*.139+.122,m,bev=.006))
    for i in range(1,10): x=s*W*i/10;ps.append(cyl((x,0,1.72),.011,.52,frame,seg=8))
    o=join(ps,'gate%d'%side);o.location=(side*1.43,.03,0);return o
def padlock(brass,steel,scale=1.):
    ps=[box(-.036,.036,-.014,.014,-.064,0,brass,bev=.006)];ps.append(tube([(-.023,0,-.004),(-.023,0,.03)]+[(.023*-math.cos(a*math.pi/14),0,.03+.023*math.sin(a*math.pi/14)) for a in range(1,14)]+[(.023,0,.03),(.023,0,-.004)],.0062,steel,res=6))
    ps.append(cyl((0,-.0145,-.045),.006,.002,steel,axis='Y'));o=join(ps,'padlock');o.scale=(scale,)*3;return o
TMP='/tmp'
