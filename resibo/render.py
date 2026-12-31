"""Blender (bpy) renderer. render.py WORK shot[,shot] [mode]   mode: all | N (N evenly spaced test frames) | bake
WORK/ holds align.json (as vo/align.json), spr/, lm/, fr/"""
import sys,os,math,time,random;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/sets']
import bpy,street,rooms,kit;from kit import *;from shots import Film,FPS,ss,back,mix as lmix,sway,out
W=sys.argv[1];SH=sys.argv[2].split(',');MODE=sys.argv[3] if len(sys.argv)>3 else 'all';SCALE=float(os.environ.get('SCALE','1'));SPP=int(os.environ.get('SPP','8'));TH=int(os.environ.get('THREADS','4'));WK=os.environ.get('WK','0/1').split('/')
street.TMP=W+'/tex';[os.makedirs(W+'/'+d,exist_ok=True) for d in('tex','lm','fr')];F=Film(W+'/vo/align.json')
SET=dict(s1a='day',s1b='day',s2a='day',s2b='day',s4='day',s5='day',s6='day',s7a='dusk',s7b='dusk',s8='dusk',s9='dusk',s3='station',s11='sala',s12='tin',s10='cut')
def setup(kind):
    MATS.clear();s=reset();s.render.threads_mode='FIXED';s.render.threads=TH;keys=[];sk=(.62,.66,.82);gd=(.50,.40,.32);amb=1.;tint=(1,1,1)
    if kind=='day':
        street.build(False);sky('#2c6cc0','#86b6e2','#f6d9ae','#fff4e2','#c9bad0',.95,(-.62,-.62,.42),'#ffe9b8',cov=.56,glow=.42);keys=[sun((-.60,-.62,.53),4.5,(1,.72,.42),.6)];tint=(1.03,.98,.91);amb=.95
    if kind=='dusk':
        street.build(True);sky('#26307c','#7a68b4','#ff9f72','#ffb48e','#6d5a9c',.70,(-.62,-.72,.12),'#ffa860',cov=.56);keys=[sun((-.80,-.52,.19),1.7,(1,.46,.26),1.2)];amb=.60;tint=(.90,.78,.84);sk=(.50,.46,.78);gd=(.52,.34,.30)
        lamp((-1.35,-7.7,5.8),260,(1,.70,.38),.4,'POINT');[lamp((x,-.25,2.6),9,(1,.70,.36),.12,'POINT') for x in(-1.6,1.6)];lamp((0,1.7,2.6),34,(1,.72,.42),.9,tgt=(0,1.7,0))
    if kind=='station': rooms.station();sky('#9fc4e8','#cfe4f2','#f0f4f4','#ffffff','#dddddd',.35);lamp((-.6,-2.6,2.3),60,(.78,.92,1),1.6,tgt=(0,2,1));k=lamp((.9,-.6,2.75),26,(.86,.96,1),.5,tgt=(-.2,2.2,.8));keys=[k];amb=.8;sk=(.8,.95,1);gd=(.4,.5,.6);tint=(.88,.96,1.0)
    if kind=='sala': rooms.sala();sky('#101522','#101522','#101522','#101522','#101522',.1);lamp((2.15,2.85,1.52),72,(1,.62,.28),.18,'POINT');lamp((-1,-2.5,2.6),75,(1,.76,.52),1.4,tgt=(0,2,.4));k=lamp((1.9,1.0,2.3),34,(1,.66,.34),.22,tgt=(0,2.0,.4));keys=[k];amb=.55;sk=(1,.8,.6);gd=(.6,.35,.25);tint=(1.0,.86,.70)
    if kind=='tin': rooms.tin_table();sky('#0c0f1c','#0c0f1c','#0c0f1c','#0c0f1c','#0c0f1c',.3);lamp((.9,-.9,1.4),4.5,(.5,.62,1),1,tgt=(0,0,0));k=lamp((-.9,.75,1.15),19,(1,.72,.42),.14,tgt=(.05,-.05,0));keys=[k];amb=.34;sk=(.9,.78,.80);gd=(.4,.3,.3)
    if kind=='cut': sky('#0f0d14','#1d1922','#2a2330','#1a1720','#1a1720',.0)
    if kind not in('cut',):
        st=[o for o in D.objects if is_static(o)];p=f'{W}/lm/{kind}.png';sz=dict(day=2560,dusk=2560,station=1536,sala=1536,tin=1024)[kind];o=bake(st,p,sz,dict(day=14,dusk=18,station=28,sala=36,tin=48)[kind],keys);lm=load_lm(p)
    else: lm=None
    dyn(kind)
    for m in list(D.materials):
        if m.use_nodes and 'ALB' in m.node_tree.nodes: finalize(m,lm,sk,gd,amb)
    # lamps other than the key are already in the lightmap
    for l in [o for o in D.objects if o.type=='LIGHT' and o not in keys]:
        if kind!='cut': D.objects.remove(l)
    c=s.cycles;c.samples=SPP;c.use_adaptive_sampling=False;c.use_denoising=False;c.max_bounces=0;c.diffuse_bounces=c.glossy_bounces=c.transmission_bounces=0;c.transparent_max_bounces=12;c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.4;c.seed=3
    c.use_light_tree=False;c.use_guiding=False;s.world.cycles.sampling_method='NONE';s.render.use_persistent_data=True;s.render.resolution_x=int(1080*SCALE);s.render.resolution_y=int(1920*SCALE);s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8';s.render.image_settings.compression=20
    return s,tint
G={}
def dyn(kind):
    G.clear()
    if kind in('day','dusk'):
        gm=mat('gate','#6b3128',.5,.4,static=False,kind='wood',col2='#40191a',axis='X');gf=mat('girl','#35222a');G['gl'],G['gr']=street.gate_leaf(-1,gm,gf),street.gate_leaf(1,gm,gf)
        br=matcap('brassm','#5a3508','#c88c2a','#ffe6a4');st=matcap('steelm','#30343e','#98a2b0','#ffffff')
        bolt=join([cyl((0,-.052,1.262),.011,.36,st,axis='X',seg=16),box(-.115,-.085,-.075,-.02,1.235,1.29,gf,bev=.004),box(.085,.115,-.075,-.02,1.235,1.29,gf,bev=.004),box(-.035,-.022,-.082,-.03,1.225,1.30,st,bev=.003),box(.022,.035,-.082,-.03,1.225,1.30,st,bev=.003)],'bolt');lk=street.padlock(br,st,1.75);lk.location=(0,-.088,1.215);lk.rotation_euler=(0,0,.12);G['bolt'],G['lock']=bolt,lk
        lm_=mat('limb3','#171325',.5,.5,static=False);arm=join([tube([(.9,-1.5,.95),(.55,-.75,.98),(.25,-.36,1.02),(.085,-.20,1.075)],.034,lm_,res=6)]+[ball3((.075,-.185,1.078),.048,lm_)],'arm');G['arm']=arm
        arm2=join([tube([(-1.0,-1.4,1.0),(-.55,-.8,1.18),(-.24,-.36,1.27),(-.10,-.17,1.245)],.034,lm_,res=6),ball3((-.092,-.155,1.24),.046,lm_)],'arm2');G['arm2']=arm2
        kb=matcap('keym','#6a4a10','#e0ac3e','#fff2c0');key=join([cyl((0,0,-.030),.0055,.075,kb),box(-.0045,.0045,-.002,.002,-.008,.008,kb),box(0,.012,-.002,.002,-.004,.004,kb),box(0,.010,-.002,.002,-.016,-.010,kb),cyl((0,0,-.082),.021,.006,kb,axis='Y',seg=24)],'key');G['key']=key
        if kind=='dusk':
            # dark room frame for the neighbour's point of view
            bk=mat('room','#1a121c',.9,.05,static=False);cu=mat('curt2','#6a4a5c',.95,.05,static=False);gh=mat('lola','#5d5668',.9,.1,static=False,kind='mottle',col2='#37313f',s=40);sk_=mat('lolas','#4a2f30',.9,.1,static=False);n0=set(D.objects);y=-8.10;cx,cz=2.24,2.235
            for x0,x1,z0,z1 in((-1,1,.215,1),(-1,1,-1,-.20),(-1,-.118,-1,1),(.118,1,-1,1)): box(cx+x0,cx+x1,y-.012,y+.012,cz+z0,cz+z1,bk)
            for q in(-.045,.040): box(cx+q-.0035,cx+q+.0035,y-.005,y+.005,cz-.22,cz+.22,bk)
            for q in(-.06,.085): box(cx-.12,cx+.12,y-.005,y+.005,cz+q-.0035,cz+q+.0035,bk)
            for i in range(7): cyl((cx+.082+i*.0095,y-.03,cz),.007,.46,cu,seg=10)
            for i in range(3): cyl((cx-.120+i*.0095,y-.03,cz),.007,.46,cu,seg=10)
            ball3((cx-.068,y-.16,cz-.090),.047,gh);ball3((cx-.070,y-.175,cz-.036),.020,gh);ball3((cx-.022,y-.165,cz-.100),.009,sk_);box(cx-.135,cx-.005,y-.20,y-.12,cz-.30,cz-.133,sk_,bev=.03)
            G['roomobjs']=[o for o in D.objects if o not in n0]
    if kind=='station':
        wm=mat('stream','#bfeaff',emit=1.15,static=False);G['stream']=cyl((-.35,1.22,1.36),.012,.2,wm,seg=12);j=mat('jugc','#5db0ee',.2,.8,static=False);cp=mat('cap');G['jug']=[];n0=set(D.objects);rooms.jug(-.35,1.20,.93,j,cp,.95);G['jugo']=join([o for o in D.objects if o not in n0],'jugfill');G['cap']=None
        G['level']=cyl((-.35,1.065,1.08),.001,.001,wm,seg=8)
    if kind=='tin': G['rc']=[rooms.receipt(i) for i in range(6)]
    if kind=='cut':
        G['cut']=rooms.cutaway();bg=mat('cbg','#3a2f3c',.9,.1,static=False,kind='mottle',col2='#251d2a',s=1.2);bx=box(-8,8,1.2,1.3,-8,8,bg);p=bg.node_tree;g=N(bg)
        # vignetted backdrop
        co=g.add('ShaderNodeNewGeometry').outputs['Position'];r=g.add('ShaderNodeVectorMath',operation='LENGTH',i={0:g.add('ShaderNodeVectorMath',operation='SUBTRACT',i={0:co,1:(-.25,1.2,.25)}).outputs[0]}).outputs['Value'];e=g.add('ShaderNodeEmission',i={0:g.mix(g.ramp(r,.1,2.4),rgb('#6b4a4e'),rgb('#141019'))});g.l.new(e.outputs[0],g.n['O'].inputs[0]);bg['done']=1
        lamp((-1.4,-2.6,1.8),190,(1,.86,.66),.35,tgt=(0,0,-.2));lamp((1.9,-1.4,.3),70,(.45,.6,1),.4,tgt=(0,0,-.2))
def ball3(p,r,m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=24,ring_count=16);o=bpy.context.object;o.data.materials.append(m);[setattr(q,'use_smooth',True) for q in o.data.polygons];return o
def sprite_mat(name,tint,shadow=False):
    m=D.materials.new(name);m.use_nodes=True;g=N(m);g.n.clear();t=g.add('ShaderNodeTexImage',interpolation='Linear',extension='CLIP',i={0:g.add('ShaderNodeUVMap',uv_map='UVMap').outputs[0]});t.name='T'
    tr=g.add('ShaderNodeBsdfTransparent');e=g.add('ShaderNodeEmission',i={0:g.mix(1.,t.outputs[0],tuple(tint)+(1,),'MULTIPLY'),'Strength':g.add('ShaderNodeLightPath').outputs['Is Camera Ray']});mx=g.add('ShaderNodeMixShader',i={0:t.outputs[1],1:tr.outputs[0],2:e.outputs[0]});g.add('ShaderNodeOutputMaterial',i={0:mx.outputs[0]});return m,t
def blob_mat():
    m=D.materials.new('blob');m.use_nodes=True;g=N(m);g.n.clear();uv=g.add('ShaderNodeUVMap',uv_map='UVMap').outputs[0];r=g.add('ShaderNodeVectorMath',operation='DISTANCE',i={0:uv,1:(.5,.5,0)}).outputs['Value'];a=g.math('MULTIPLY',g.math('POWER',g.math('SUBTRACT',1,g.ramp(r,.0,.5)),1.6),.62)
    g.add('ShaderNodeOutputMaterial',i={0:g.add('ShaderNodeMixShader',i={0:a,1:g.add('ShaderNodeBsdfTransparent').outputs[0],2:g.add('ShaderNodeEmission',i={0:rgb('#140d16')}).outputs[0]}).outputs[0]});return m
def run():
    order={}
    for sh in SH: order.setdefault(SET[sh],[]).append(sh)
    for kind,shots in order.items():
        t0=time.time();s,tint=setup(kind);print('set',kind,round(time.time()-t0,1),flush=True)
        if MODE=='bake': continue
        cam=camera();keysun=D.objects.get('KEY') or next((o for o in D.objects if o.type=='LIGHT'),None);sp=[]
        for k in range(2):
            m,t=sprite_mat('spr%d'%k,tint);o=plane((0,0,0),(.7,0,0),(0,0,1.025),m,'spr');o.visible_shadow=False;c=plane((0,0,0),(.7,0,0),(0,0,1.025),m,'shd');c.visible_camera=False;b=plane((0,0,0),(.36,0,0),(0,.13,0),blob_mat(),'blob');b.visible_shadow=False;sp.append((o,c,t,b))
        camera_only()
        for sh in shots:
            a,b=F.shots[sh];fr=list(range(a,b)) if MODE=='all' else [a+int((b-a-1)*q/max(1,int(MODE)-1)) for q in range(int(MODE))];fr=[f for i,f in enumerate(fr) if i%int(WK[1])==int(WK[0])];od=f"{W}/{os.environ.get('OUT','fr')}/{sh}";os.makedirs(od,exist_ok=True)
            for f in fr:
                fn=f'{od}/{f:04d}.png'
                if MODE=='all' and os.path.exists(fn) and os.path.getsize(fn)>1000: continue
                t=(f-a)/FPS;T=f/FPS;p,tg,fv,ro=F.cam(sh,t);look(cam,p,tg,fv,ro);A=F.acts(sh,t,T);state(kind,sh,t,T,(b-a)/FPS)
                for k,(o,c,tx,bl) in enumerate(sp):
                    on=k<len(A);[setattr(x,'hide_render',not on) for x in(o,c,bl)]
                    if not on: continue
                    x=A[k];im=tx.image;pth=f'{W}/spr/{sh}/{k}_{f:04d}.png'
                    if im: tx.image=None;D.images.remove(im)
                    tx.image=D.images.load(pth);sc=x[4];pos=Vector(x[3]);v=Vector(p)-pos;yaw=math.atan2(v.x,-v.y);h=1.025*sc-.06*sc;dist=math.hypot(v.x,v.y);pitch=math.atan2(max(0,p[2]-1.5),dist)*.72
                    o.scale=(sc,)*3;o.rotation_mode='XYZ';o.rotation_euler=(-pitch,0,yaw);o.location=pos+Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(-pitch,3,'X')@Vector((0,0,h))
                    if keysun:
                        d=(keysun.matrix_world.to_quaternion() if keysun.data.type!='SUN' else keysun.rotation_quaternion)@Vector((0,0,1)) if keysun.data.type=='SUN' else (keysun.location-pos);c.scale=(sc,)*3;c.rotation_euler=(0,0,math.atan2(d.x,-d.y));c.location=pos+Vector((0,0,h))
                        # mirror so the shadow keeps the same left/right as the puppet
                    bl.location=(pos.x,pos.y,max(.006,pos.z+.006));bl.rotation_euler=(0,0,yaw);bl.hide_render=sh=='s11'
                for m in D.materials: m.cycles.emission_sampling='NONE'
                s.render.filepath=fn;t1=time.time();bpy.ops.render.render(write_still=True);print(sh,f,round(time.time()-t1,2),flush=True)
def state(kind,sh,t,T,d):
    if kind in('day','dusk'):
        op=dict(s4=1.75,s6=1.75,s7a=1.75).get(sh,0.)
        if sh in('s1b','s5','s7b','s8'): op=1.9
        if sh=='s9': op=1.75*(1-ss(d-.42,d-.02,t)**1.6)+.0
        G['gl'].rotation_euler=(0,0,op);G['gr'].rotation_euler=(0,0,-op)
        cl=op<.01 and sh!='s9';[setattr(G[k],'hide_render',not cl) for k in('bolt','lock')];hand=sh=='s1a';[setattr(G[k],'hide_render',not hand) for k in('arm','arm2','key')]
        if hand:
            j=sway(t,5.2)*ss(.25,.4,t)*(1-ss(1.15,1.3,t));ins=ss(.0,.28,t)*.02-.022*ss(1.2,1.4,t);G['key'].location=(.0,-.108,1.10-.012+ins);G['key'].rotation_euler=(0,0,.5+.9*j);G['arm'].location=(-.072+.006*j,.075,-.060+ins-.004*abs(j));G['lock'].rotation_euler=(.03*j,.06*j,.12+.10*j);G['arm2'].location=(.018,.0,.0)
        for o in G.get('roomobjs',[]): o.hide_render=sh!='s7a'
    if kind=='station': st=G['stream'];st.scale=(1+.12*sway(t,9),1+.12*sway(t,7),1)
    if kind=='tin':
        for i,o in enumerate(G['rc']):
            t0=-.55+i*.30;k=ss(t0,t0+.34,t);e=(1-k);R=random.Random(i*5+1);fx,fy,fr=[(-.20,-.13,.42),(-.12,-.02,.22),(-.05,-.15,.10),(.045,.005,-.06),(.16,-.13,-.30),(.075,-.075,-.05)][i];o.location=(fx+.25*e,fy-.55*e,.002+i*.0165+.30*e);o.rotation_euler=(.5*e*(R.random()-.2),.4*e*(R.random()-.5),fr+1.0*e*(R.random()-.5));o.hide_render=t<t0
    if kind=='cut':
        sh_,L,R,spr,pins=G['cut'];kt=.62;dn=ss(.22,kt,t)**1.5;sh_.location=(0,0,.30*(1-dn)+.012*math.exp(-9*max(0,t-kt))*math.sin(60*max(0,t-kt))*(t>kt));push=.085*ss(.40,.55,t)*(1-ss(kt-.01,kt+.05,t));sn=back(kt,kt+.16,t) if t>kt else 0
        x=-.045+.07*sn-push*.3;L.location=(-x,0,0);R.location=(x,0,0);spr.scale=(.20+.12*sn,1,1)
        for i,(a,b,c) in enumerate(pins): z=.012*math.exp(-7*max(0,t-kt))*math.sin(48*max(0,t-kt)+i)*(t>kt);a.location.z+=0;b.delta_location=(0,0,z);a.delta_location=(0,0,z)
run()
