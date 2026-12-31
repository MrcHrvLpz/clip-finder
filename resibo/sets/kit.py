"""Small Blender kit: materials with baked bounce light + live key light, mesh helpers, cameras."""
import bpy,bmesh,math,os
from mathutils import Vector,Matrix
D=bpy.data
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.view_settings.view_transform='Standard';s.view_settings.look='None';return s
def rgb(h,a=1):
    h=h.lstrip('#');f=lambda v:((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
    return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))+(a,)
MATS={}          # name -> material; m['static'] tells the baker which ones carry a lightmap
class N:
    def __init__(s,m): s.t=m.node_tree;s.n=s.t.nodes;s.l=s.t.links
    def add(s,k,**kw):
        n=s.n.new(k);ins=kw.pop('i',{})
        for a,v in kw.items(): setattr(n,a,v)
        for a,v in ins.items():
            if hasattr(v,'links') or hasattr(v,'is_linked'): s.l.new(v,n.inputs[a])
            else: n.inputs[a].default_value=v
        return n
    def mix(s,f,a,b,mode='MIX'):
        n=s.n.new('ShaderNodeMix');n.data_type='RGBA';n.blend_type=mode;n.clamp_factor=True
        for idx,v in((0,f),(6,a),(7,b)):
            if hasattr(v,'is_linked'): s.l.new(v,n.inputs[idx])
            else: n.inputs[idx].default_value=v
        return n.outputs[2]
    def math(s,op,a,b=0.,cl=False):
        n=s.n.new('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for idx,v in((0,a),(1,b)):
            if hasattr(v,'is_linked'): s.l.new(v,n.inputs[idx])
            else: n.inputs[idx].default_value=v
        return n.outputs[0]
    def ramp(s,f,a,b): return s.math('DIVIDE',s.math('SUBTRACT',f,a),b-a,True)
    def noise(s,co,scale,det=4,rough=.55):
        det=min(det,3)
        return s.add('ShaderNodeTexNoise',i={'Vector':co,'Scale':scale,'Detail':det,'Roughness':rough}).outputs[0]
def mat(name,col=None,rough=.8,spec=.3,metal=0,kind=None,static=True,emit=0,bump=.0,col2=None,img=None,**o):
    if name in MATS: return MATS[name]
    m=D.materials.new(name);MATS[name]=m;m.use_nodes=True;g=N(m);g.n.clear()
    c=rgb(col) if isinstance(col,str) else col;c2=rgb(col2) if col2 else tuple(v*.55 for v in c[:3])+(1,)
    geo=g.add('ShaderNodeNewGeometry');pos=geo.outputs['Position'] if static else g.add('ShaderNodeTexCoord').outputs['Object']
    sep=g.add('ShaderNodeSeparateXYZ',i={0:pos});X,Y,Z=sep.outputs;h=None;base=c
    if kind in('stucco','plaster'):
        a=g.noise(pos,1.1,5);b=g.noise(pos,14 if kind=='plaster' else 38,3);f=g.noise(pos,5,6,.7)
        base=g.mix(g.math('MULTIPLY',g.ramp(a,.42,.75),.42),c,c2);base=g.mix(g.math('MULTIPLY',g.ramp(f,.60,.70),.30),base,c2)
        # rain streaks under ledges, grime near the ground
        st=g.add('ShaderNodeCombineXYZ',i={0:g.math('MULTIPLY',g.math('ADD',X,Y),5.),1:g.math('MULTIPLY',Z,.35)}).outputs[0]
        base=g.mix(g.math('MULTIPLY',g.ramp(g.noise(st,1.6,4),.56,.78),.34),base,c2);base=g.mix(g.math('MULTIPLY',g.math('SUBTRACT',1,g.ramp(Z,o.get('z0',0),o.get('z0',0)+.5)),.5),base,rgb('#5d5148'));h=b
    elif kind=='concrete':
        a=g.noise(pos,.9,6);b=g.noise(pos,22,5,.7);base=g.mix(g.math('MULTIPLY',g.ramp(a,.38,.72),.6),c,c2);base=g.mix(g.math('MULTIPLY',g.ramp(b,.55,.8),.35),base,c2);h=b
        if o.get('joint'):
            j=o['joint'];w=.012/j
            for ax in(X,Y):
                q=g.math('FRACT',g.math('DIVIDE',ax,j));e=g.math('LESS_THAN',q,w*1.6);base=g.mix(g.math('MULTIPLY',e,.75),base,rgb('#3a322e'))
    elif kind=='asphalt':
        a=g.noise(pos,.5,6);b=g.noise(pos,70,2,.8);v=g.add('ShaderNodeTexVoronoi',i={'Vector':pos,'Scale':90}).outputs[0]
        base=g.mix(g.math('MULTIPLY',g.ramp(a,.4,.7),.55),c,c2);base=g.mix(g.math('MULTIPLY',g.ramp(b,.5,.72),.5),base,tuple(v_*1.7 for v_ in c[:3])+(1,));h=v
        cr=g.add('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',i={'Vector':g.mix(.16,pos,g.add('ShaderNodeTexNoise',i={'Vector':pos,'Scale':2.}).outputs[1]),'Scale':.8}).outputs[0]
        base=g.mix(g.math('MULTIPLY',g.math('LESS_THAN',cr,.0028),.45),base,rgb('#2c2524'))
    elif kind=='wood':
        ax=o.get('axis','Z');sc={'X':(.7,9,9),'Y':(9,.7,9),'Z':(9,9,.7)}[ax];p=g.add('ShaderNodeVectorMath',operation='MULTIPLY',i={0:pos,1:sc}).outputs[0]
        a=g.noise(p,2.2,6,.65);base=g.mix(g.ramp(a,.35,.68),c,c2);h=a
    elif kind=='corr':
        ax={'X':X,'Y':Y}[o.get('axis','X')];w=g.math('SINE',g.math('MULTIPLY',ax,o.get('f',42)));b=g.noise(pos,2.4,6);base=g.mix(g.math('MULTIPLY',g.ramp(b,.5,.7),.75),c,c2);base=g.mix(g.math('MULTIPLY',g.ramp(w,-1,1),.35),base,tuple(v*.45 for v in c[:3])+(1,));h=w
    elif kind=='tile':
        s_=o.get('size',.2);u=o.get('u',(1,0,0));v=o.get('v',(0,0,1));U=g.add('ShaderNodeVectorMath',operation='DOT_PRODUCT',i={0:pos,1:u}).outputs['Value'];V=g.add('ShaderNodeVectorMath',operation='DOT_PRODUCT',i={0:pos,1:v}).outputs['Value']
        fu=g.math('DIVIDE',U,s_);fv=g.math('DIVIDE',V,s_);cell=g.add('ShaderNodeCombineXYZ',i={0:g.math('FLOOR',fu),1:g.math('FLOOR',fv)}).outputs[0];wn=g.add('ShaderNodeTexWhiteNoise',i={0:cell}).outputs[0]
        base=g.mix(g.math('MULTIPLY',wn,o.get('var',.5)),c,c2)
        for q in(fu,fv):
            fr=g.math('FRACT',q);base=g.mix(g.math('LESS_THAN',fr,.045),base,rgb(o.get('grout','#cfd6d6')))
    elif kind=='mottle':
        b=g.noise(pos,o.get('s',9),5,.65);base=g.mix(g.ramp(b,.35,.7),c,c2);h=b
    if img:
        im=D.images.load(img,check_existing=True);t=g.add('ShaderNodeTexImage',image=im,interpolation='Linear');t.extension='EXTEND';uv=g.add('ShaderNodeUVMap',uv_map='UVMap');g.l.new(uv.outputs[0],t.inputs[0]);base=t.outputs[0]
    pr=g.add('ShaderNodeBsdfPrincipled');pr.name='P'
    if hasattr(base,'is_linked'): g.l.new(base,pr.inputs['Base Color'])
    else: pr.inputs['Base Color'].default_value=base
    pr.inputs['Roughness'].default_value=rough;pr.inputs['Metallic'].default_value=metal;pr.inputs['Specular IOR Level'].default_value=spec
    if bump and h is not None:
        b=g.add('ShaderNodeBump',i={'Height':h,'Strength':bump,'Distance':.02});g.l.new(b.outputs[0],pr.inputs['Normal'])
    out=g.add('ShaderNodeOutputMaterial');out.name='O';m['static']=static;m['emit']=emit;m['bumpy']=int(kind in('asphalt','corr'));m['gloss']=1 if rough<=.5 else 0
    if emit:
        e=g.add('ShaderNodeEmission',i={'Strength':emit});e.name='E'
        if hasattr(base,'is_linked'): g.l.new(base,e.inputs[0])
        else: e.inputs[0].default_value=base
        g.l.new(e.outputs[0],out.inputs[0])
    else: g.l.new(pr.outputs[0],out.inputs[0])
    keep=g.add('NodeReroute');keep.name='ALB'
    if hasattr(base,'is_linked'): g.l.new(base,keep.inputs[0])
    else:
        r=g.add('ShaderNodeRGB');r.outputs[0].default_value=base;g.l.new(r.outputs[0],keep.inputs[0])
    return m
def finalize(m,lm=None,sky=(.5,.55,.75),gnd=(.35,.28,.24),amb=1.,scale=8.):
    """bake material -> render material: emission(albedo*baked light) + key-lit principled"""
    if m.get('emit') or m.get('done'): return
    g=N(m);m['done']=1;alb=g.n['ALB'].outputs[0];pr=g.n['P'];out=g.n['O']
    if lm and m['static']:
        t=g.add('ShaderNodeTexImage',image=lm,interpolation='Linear',i={0:g.add('ShaderNodeUVMap',uv_map='LM').outputs[0]});light=t.outputs[0];k=scale
    else:
        nz=g.add('ShaderNodeSeparateXYZ',i={0:g.add('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2];light=g.mix(g.math('ADD',g.math('MULTIPLY',nz,.5),.5),tuple(gnd)+(1,),tuple(sky)+(1,));k=amb
    if not m.get('gloss'):
        df=g.add('ShaderNodeBsdfDiffuse');g.l.new(alb,df.inputs[0])
        if pr.inputs['Normal'].is_linked and m.get('bumpy'): g.l.new(pr.inputs['Normal'].links[0].from_socket,df.inputs['Normal'])
        g.n.remove(pr);pr=df
    elif pr.inputs['Normal'].is_linked: g.l.remove(pr.inputs['Normal'].links[0])
    e=g.add('ShaderNodeEmission',i={0:g.mix(1.,alb,light,'MULTIPLY'),'Strength':k});a=g.add('ShaderNodeAddShader',i={0:e.outputs[0],1:pr.outputs[0]});g.l.new(a.outputs[0],out.inputs[0])
# ---------------- geometry ----------------
def obj(name,me,m=None,coll=None):
    o=D.objects.new(name,me);(coll or bpy.context.scene.collection).objects.link(o)
    if m is not None: me.materials.append(m)
    return o
def box(x0,x1,y0,y1,z0,z1,m,name='box',bev=0,rot=None,uv=False):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(x1-x0,y1-y0,z1-z0),verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES',profile=.7)
    me=D.meshes.new(name);bm.to_mesh(me);bm.free();o=obj(name,me,m);o.location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
    if rot: o.rotation_euler=rot
    return o
def cyl(p,r,h,m,axis='Z',seg=16,r2=None,name='cyl',smooth=True):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h);me=D.meshes.new(name);bm.to_mesh(me);bm.free()
    if smooth:
        for f in me.polygons: f.use_smooth=len(f.vertices)==4
    o=obj(name,me,m);o.location=p;o.rotation_euler={'Z':(0,0,0),'X':(0,math.pi/2,0),'Y':(math.pi/2,0,0)}[axis];return o
def tube(pts,r,m,name='tube',cyclic=False,res=4,kind='POLY'):
    cu=D.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=True;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    sp.use_cyclic_u=cyclic;sp.use_smooth=True;o=D.objects.new(name,cu);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=D.meshes.new_from_object(o.evaluated_get(dg));D.objects.remove(o);D.curves.remove(cu)
    me.materials.clear();return obj(name,me,m)
def plane(center,u,v,m,name='plane'):
    c,u,v=map(Vector,(center,u,v));me=D.meshes.new(name);me.from_pydata([c-u-v,c+u-v,c+u+v,c-u+v],[],[(0,1,2,3)]);uv=me.uv_layers.new(name='UVMap')
    for l,q in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]): l.uv=q
    return obj(name,me,m)
def cable(a,b,sag,m,r=.012,n=14):
    a,b=Vector(a),Vector(b);return tube([a.lerp(b,i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)],r,m,'cable',res=1)
def join(objs,name):
    # collapse transforms, keep materials
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.view_layer.objects.active;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.name=name;return o
def is_static(o): return o.type=='MESH' and len(o.data.materials)>0 and all(m and m.get('static') and not m.get('emit') for m in o.data.materials)
def bake(objs,path,size=2048,samples=64,key=None,scale=8.):
    """irradiance atlas = (key bounce) + (sky/lamps direct). The key's own direct light stays live."""
    import numpy as np
    s=bpy.context.scene;o=join(objs,'STATIC');uv=o.data.uv_layers.new(name='LM');o.data.uv_layers.active=uv
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0012,area_weight=0,correct_aspect=True);bpy.ops.object.mode_set(mode='OBJECT')
    if os.path.exists(path): return o
    im=D.images.new('LMb',size,size,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color'
    for m in o.data.materials:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.name='BK';t.image=im;m.node_tree.nodes.active=t
    c=s.cycles;c.samples=samples;c.use_denoising=False;c.max_bounces=4;c.diffuse_bounces=4;c.use_adaptive_sampling=False;c.sample_clamp_indirect=4;s.render.bake.margin=6;tot=None
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    for f in(({'INDIRECT'},1),({'DIRECT'},0)):
        for k in key or []: k.hide_render=not f[1]
        if f[1] and not key: continue
        pf=f[0] if key else {'DIRECT','INDIRECT'}
        bpy.ops.object.bake(type='DIFFUSE',pass_filter=pf,use_clear=True,margin=6);a=np.empty(size*size*4,'f');im.pixels.foreach_get(a);tot=a if tot is None else tot+a
    for k in key or []: k.hide_render=False
    a=tot.reshape(size,size,4)[...,:3];a=soften(a)
    np.save(path+'.npy',a.astype('f2'));q=np.ones((size,size,4),'f');q[...,:3]=np.clip(a/scale,0,1)**.5   # sqrt-coded 16-bit png
    w=D.images.new('LMw',size,size,float_buffer=True,alpha=False);w.colorspace_settings.name='Non-Color';w.pixels.foreach_set(q.ravel());w.filepath_raw=path;w.file_format='PNG'
    st=s.render.image_settings;st.file_format='PNG';st.color_depth='16';st.color_mode='RGB';w.save_render(path,scene=s) if False else w.save()
    for m in o.data.materials: m.node_tree.nodes.remove(m.node_tree.nodes['BK'])
    return o
def soften(a):
    """edge-aware clean-up of bake noise inside each uv island"""
    import numpy as np
    from scipy.ndimage import gaussian_filter as G
    mask=(a.sum(2)>1e-6).astype('f');base=a.copy();l=np.log1p(a.mean(2)*4)
    for r,sg in((2.2,.22),(3.5,.16)):
        lo=G(l*mask,1.2)/np.maximum(G(mask,1.2),1e-4);num=np.zeros_like(a);den=np.zeros_like(l)
        for lv in np.linspace(lo.min(),lo.max(),14):
            w=np.exp(-((lo-lv)/(sg*2))**2)*mask;gw=G(w,r);sel=np.exp(-((lo-lv)/(sg*2))**2)
            for i in range(3): num[...,i]+=sel*G(base[...,i]*w,r)
            den+=sel*gw
        base=np.where(mask[...,None]>0,num/np.maximum(den,1e-5)[...,None],a);l=np.log1p(base.mean(2)*4)
    return base
def load_lm(path,scale=8.):
    import numpy as np
    a=np.load(path+'.npy').astype('f');n=a.shape[0];im=D.images.new('LM',n,n,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color';q=np.ones((n,n,4),'f');q[...,:3]=a/scale;im.pixels.foreach_set(q.ravel());im.pack();return im
def look(cam,pos,tgt,fov,roll=0):
    p,t=Vector(pos),Vector(tgt);q=(t-p).to_track_quat('-Z','Y');cam.location=p;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=q@Matrix.Rotation(roll,4,'Z').to_quaternion() if roll else q
    cam.data.sensor_fit='VERTICAL';cam.data.angle=math.radians(fov);cam.data.clip_start=.02
def camera():
    c=D.objects.new('CAM',D.cameras.new('CAM'));bpy.context.scene.collection.objects.link(c);bpy.context.scene.camera=c;return c
def sun(d,energy,col,angle=.6,name='KEY'):
    l=D.lights.new(name,'SUN');l.energy=energy;l.color=col;l.angle=math.radians(angle);o=D.objects.new(name,l);bpy.context.scene.collection.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(d).to_track_quat('Z','Y');return o
def lamp(p,energy,col,size=.3,kind='AREA',tgt=None,name='LAMP'):
    l=D.lights.new(name,kind);l.energy=energy;l.color=col
    if kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    o=D.objects.new(name,l);bpy.context.scene.collection.objects.link(o);o.location=p
    if tgt: o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(p)-Vector(tgt)).to_track_quat('Z','Y')
    return o
def sky(top,mid,hor,cloud,cloudlo,strength=1.,sunpos=None,suncol=None,cov=.5,seed=0.,glow=.8):
    w=D.worlds.new('SKY');bpy.context.scene.world=w;w.use_nodes=True;g=N(w);g.n.clear();dv=g.add('ShaderNodeTexCoord').outputs['Generated'];sp=g.add('ShaderNodeSeparateXYZ',i={0:dv});z=sp.outputs[2]
    c=g.mix(g.ramp(z,-.02,.22),rgb(hor),rgb(mid));c=g.mix(g.ramp(z,.18,.75),c,rgb(top))
    zz=g.math('ADD',g.math('MAXIMUM',z,0),.16);pv=g.add('ShaderNodeCombineXYZ',i={0:g.math('DIVIDE',sp.outputs[0],zz),1:g.math('DIVIDE',sp.outputs[1],zz),2:seed}).outputs[0]
    n=g.noise(pv,.95,7,.56);n2=g.noise(g.add('ShaderNodeVectorMath',operation='ADD',i={0:pv,1:(.10,.12,.05)}).outputs[0],.95,5,.5)
    a=g.math('MULTIPLY',g.ramp(n,1-cov-.03,1-cov+.20),g.ramp(z,.0,.16));shade=g.ramp(g.math('SUBTRACT',n,n2),-.10,.10);c=g.mix(g.math('MULTIPLY',a,.92),c,g.mix(shade,rgb(cloudlo),rgb(cloud)))
    if sunpos:
        d=g.add('ShaderNodeVectorMath',operation='DOT_PRODUCT',i={0:g.add('ShaderNodeVectorMath',operation='NORMALIZE',i={0:dv}).outputs[0],1:Vector(sunpos).normalized()}).outputs['Value'];gl=g.math('POWER',g.math('MAXIMUM',d,0),26);c=g.mix(g.math('MULTIPLY',gl,glow),c,rgb(suncol));c=g.mix(g.math('POWER',g.math('MAXIMUM',d,0),900),c,(3,2.4,1.6,1))
    b=g.add('ShaderNodeBackground',i={0:c,'Strength':strength});o=g.add('ShaderNodeOutputWorld',i={0:b.outputs[0]});return w

def matcap(name,lo,mid,hi,spec=1.,rough=.25):
    """noise-free fake metal: gradient looked up by reflection direction, plus the live key highlight"""
    if name in MATS: return MATS[name]
    m=D.materials.new(name);MATS[name]=m;m.use_nodes=True;g=N(m);g.n.clear();m['static']=False;m['emit']=0;m['done']=1
    r=g.add('ShaderNodeTexCoord').outputs['Reflection'];sp=g.add('ShaderNodeSeparateXYZ',i={0:r});z=g.math('ADD',sp.outputs[2],g.math('MULTIPLY',g.noise(g.add('ShaderNodeTexCoord').outputs['Object'],60,3),.12))
    z=g.math('ADD',z,g.math('MULTIPLY',sp.outputs[0],.35));c=g.mix(g.ramp(z,-.55,.12),rgb(lo),rgb(mid));c=g.mix(g.ramp(z,.10,.38),c,rgb(hi));c=g.mix(g.ramp(z,.55,.8),c,rgb(mid));e=g.add('ShaderNodeEmission',i={0:c})
    p=g.add('ShaderNodeBsdfPrincipled',i={'Base Color':rgb(mid),'Metallic':1.,'Roughness':rough});a=g.add('ShaderNodeAddShader',i={0:e.outputs[0],1:p.outputs[0]});g.add('ShaderNodeOutputMaterial',i={0:a.outputs[0]});return m

def camera_only():
    """bounce rays must see black: all bounced light already lives in the lightmap"""
    for m in D.materials:
        if m.get('camonly') or not m.node_tree or m.name.startswith('spr') or m.name=='blob': continue
        g=N(m);o=next((n for n in g.n if n.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].is_linked: continue
        src=o.inputs[0].links[0].from_socket;x=g.add('ShaderNodeMixShader',i={0:g.add('ShaderNodeLightPath').outputs['Is Camera Ray']});g.l.new(src,x.inputs[2]);g.l.new(x.outputs[0],o.inputs[0]);m['camonly']=1
    w=bpy.context.scene.world;g=N(w);b=next(n for n in g.n if n.type=='BACKGROUND')
    b.inputs['Strength'].default_value=b.inputs['Strength'].default_value;g.l.new(g.math('MULTIPLY',g.add('ShaderNodeLightPath').outputs['Is Camera Ray'],b.inputs['Strength'].default_value),b.inputs['Strength'])
