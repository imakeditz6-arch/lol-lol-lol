"""Blender side: dragon objects with their materials, updated from a pose."""
import bpy, math, numpy as np, os
from mathutils import Matrix
HERE='/home/user/blender-on-claude-computer/dragons'
FOG=None                                                                   # set to a dict to bake distance haze into every material
def lin(h): h=h.lstrip('#'); return tuple((lambda x: x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
class N:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.n('OutputMaterial')
    def n(s,k,**kw):
        x=s.t.nodes.new('ShaderNode'+k)
        for a,b in kw.items(): setattr(x,a,b)
        return x
    def put(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        elif v is not None: sock.default_value=v
    def attr(s,name,vec=False): return s.n('Attribute',attribute_name=name).outputs['Vector' if vec else 'Fac']
    def m_(s,op,a,b=0.,c=0.,clamp=False):
        x=s.n('Math',operation=op,use_clamp=clamp); s.put(x.inputs[0],a); s.put(x.inputs[1],b); s.put(x.inputs[2],c); return x.outputs[0]
    def mul(s,a,b): return s.m_('MULTIPLY',a,b)
    def add(s,a,b): return s.m_('ADD',a,b)
    def rng(s,v,a,b,lo=0.,hi=1.):
        x=s.n('MapRange',interpolation_type='SMOOTHSTEP'); s.put(x.inputs[0],v)
        for i,q in zip((1,2,3,4),(a,b,lo,hi)): s.put(x.inputs[i],q)
        return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode); s.put(x.inputs[0],f); s.put(x.inputs[6],a); s.put(x.inputs[7],b); return x.outputs[2]
    def fmix(s,f,a,b): x=s.n('Mix',data_type='FLOAT'); s.put(x.inputs[0],f); s.put(x.inputs[2],a); s.put(x.inputs[3],b); return x.outputs[0]
    def tex(s,name,vec,box=False,scale=None):
        im=bpy.data.images.get(name) or bpy.data.images.load(f'{HERE}/tex/{name}'); im.colorspace_settings.name='Non-Color'; x=s.n('TexImage',image=im,interpolation='Linear')
        if box: x.projection='BOX'; x.projection_blend=.25
        if scale: mp=s.n('Mapping'); mp.inputs['Scale'].default_value=scale if isinstance(scale,tuple) else (scale,)*3; s.put(mp.inputs[0],vec); vec=mp.outputs[0]
        s.put(x.inputs[0],vec); q=s.n('SeparateColor'); s.put(q.inputs[0],x.outputs[0]); return q.outputs
    def bump(s,h,dist,strength=1.,normal=None): x=s.n('Bump'); s.put(x.inputs['Height'],h); s.put(x.inputs['Distance'],dist); s.put(x.inputs['Strength'],strength); s.put(x.inputs['Normal'],normal) if normal else None; return x.outputs[0]
    def bsdf(s,**kw):
        b=s.n('BsdfPrincipled')
        for k,v in kw.items(): s.put(b.inputs[k.replace('_',' ')],v)
        return b.outputs[0]
    def done(s,sh):
        if FOG: sh=s.fog(sh)
        s.t.links.new(sh,s.out.inputs[0]); return s.m
    def fog(s,sh):
        F=FOG; m=s.m_; ge=s.n('NewGeometry'); sp=s.n('SeparateXYZ'); s.put(sp.inputs[0],ge.outputs['Incoming']); up=m('MULTIPLY',sp.outputs[2],-1.); cd=s.n('CameraData'); t=m('MAXIMUM',s.add(cd.outputs['View Distance'],-F['start']),0.); po=s.n('SeparateXYZ'); s.put(po.inputs[0],ge.outputs['Position'])
        o=m('SUBTRACT',po.outputs[2],s.mul(up,cd.outputs['View Distance'])); k=m('DIVIDE',up,F['h']); k=m('MULTIPLY',m('SIGN',s.add(k,1e-7)),m('MAXIMUM',m('ABSOLUTE',k),1e-4)); q=m('DIVIDE',m('SUBTRACT',1.,m('EXPONENT',m('MULTIPLY',s.mul(k,t),-1.))),k); q=s.mul(q,m('EXPONENT',m('DIVIDE',m('MAXIMUM',o,0.),-F['h']))); a=m('SUBTRACT',1.,m('EXPONENT',m('DIVIDE',m('MAXIMUM',q,0.),-F['d'])))
        dt=s.n('VectorMath',operation='DOT_PRODUCT'); s.put(dt.inputs[0],ge.outputs['Incoming']); dt.inputs[1].default_value=tuple(-x for x in F['g']); gl=m('EXPONENT',s.mul(m('SUBTRACT',dt.outputs['Value'],1.),4.5)); c=s.n('VectorMath',operation='SCALE'); c.inputs[0].default_value=F['glow']; s.put(c.inputs['Scale'],gl); c2=s.n('VectorMath',operation='ADD'); c2.inputs[0].default_value=F['col']; s.put(c2.inputs[1],c.outputs[0]); e=s.n('Emission'); s.put(e.inputs[0],c2.outputs[0]); e.inputs[1].default_value=1.
        lp=s.n('LightPath'); mx=s.n('MixShader'); s.put(mx.inputs[0],s.mul(a,lp.outputs['Is Camera Ray'])); s.put(mx.inputs[1],sh); s.put(mx.inputs[2],e.outputs[0]); return mx.outputs[0]
def skin_mat(hv):
    n=N(f'Hide_{1 if hv else 2}'); A=n.attr; lb,hb,pl,mo,top=A('lb'),A('hb'),A('pl'),A('mo'),A('top')
    a=n.tex('scales.exr',A('uva',True)); b=n.tex('scales.exr',A('uvb',True)); c=n.tex('pebble.exr',A('rest',True),True,1.25 if hv else 1.55); z=n.tex('noise.exr',A('rest',True),True,.45); z2=n.tex('noise.exr',A('rest',True),True,1.9)
    ch=lambda i: n.fmix(hb,n.fmix(lb,a[i],b[i]),c[i]); h,idr,e=ch(0),ch(1),ch(2); soft=n.m_('SUBTRACT',1.,n.mul(pl,.72)); h=n.add(n.mul(h,soft),n.mul(z2[1],.22)); e=n.mul(e,soft)
    if hv: dark,mid,lite,belly,crack=lin('#060607'),lin('#0F0E10'),lin('#292424'),lin('#2A201C'),lin('#040304')
    else: dark,mid,lite,belly,crack=lin('#4C5560'),lin('#9A9C9B'),lin('#D9D4C8'),lin('#C6BBA6'),lin('#1D2026')
    tone=n.rng(n.add(n.mul(idr,.55),n.mul(z[0],.75)),.30,.95); col=n.mix(tone,dark,mid); col=n.mix(n.mul(n.rng(top,.52,.92),.80 if hv else .72),col,dark if hv else lin('#39424F')); col=n.mix(n.mul(n.rng(h,.62,1.05),.50 if hv else .55),col,lite)
    col=n.mix(n.mul(n.rng(top,.40,.12),.75),col,belly); col=n.mix(n.mul(n.rng(z[2],.60,.80),.35),col,lin('#3A1A14') if hv else lin('#6B5148')); col=n.mix(n.mul(e,.88),col,crack)
    # old battle scars
    sc=n.mul(n.rng(z2[1],.66,.86),n.rng(z[1],.52,.72)); col=n.mix(n.mul(sc,.55),col,lin('#5A3A34') if hv else lin('#8A4A42'))
    cut=n.rng(n.add(A('scar'),n.mul(n.m_('SUBTRACT',z2[0],.5),.35)),.40,.62); rim=n.mul(n.rng(n.add(A('scar'),n.mul(n.m_('SUBTRACT',z2[0],.5),.35)),.10,.40),n.m_('SUBTRACT',1.,cut)); col=n.mix(n.mul(rim,.55),col,lin('#1C1413') if hv else lin('#7D625C')); col=n.mix(n.mul(cut,.92),col,lin('#33201F') if hv else lin('#6B3A38')); h=n.m_('SUBTRACT',n.fmix(cut,h,n.mul(z2[1],.35)),n.mul(cut,.35))
    col=n.mix(mo,col,n.mix(n.rng(z2[0],.3,.7),lin('#3E0B0C'),lin('#7A2320'))); ro=n.fmix(mo,n.add(n.fmix(e,.36 if hv else .42,.72),n.mul(z2[0],.16)),.22)
    nb=n.bump(n.fmix(mo,h,n.mul(z2[1],.5)),n.mul(A('size'),.175 if hv else .120),1.); nb=n.bump(z2[2],.006,.6,nb)
    # fire showing between the scales of throat and chest when it is about to breathe
    heat=n.n('Value'); heat.name=heat.label='HEAT'; heat.outputs[0].default_value=0.; g=n.mul(n.mul(heat.outputs[0],A('glow')),n.add(n.mul(n.rng(e,.35,.95),1.),n.mul(mo,.8)))
    s=n.bsdf(Base_Color=col,Roughness=ro,Specular_IOR_Level=.55,Normal=nb,Emission_Color=(1,.13,.010,1) if hv else (.06,.34,1,1),Emission_Strength=n.mul(n.mul(g,g),9.)); return n.done(s)
def horn_mat(hv):
    n=N(f'Horn_{1 if hv else 2}'); s=n.attr('s'); z=n.tex('noise.exr',n.attr('rest',True),True,1.6); f=n.add(s,n.mul(n.m_('SUBTRACT',z[0],.5),.35))
    c=n.mix(n.rng(f,.05,.75),lin('#2A2320') if hv else lin('#5A5048'),lin('#0A0909') if hv else lin('#CFC2A6')); c=n.mix(n.rng(f,.80,1.02),c,lin('#4A3E35') if hv else lin('#2A2624')) ; c=n.mix(n.mul(n.rng(z[1],.6,.85),.5),c,lin('#050404') if hv else lin('#3B3028'))
    return n.done(n.bsdf(Base_Color=c,Roughness=n.add(.30,n.mul(z[2],.25)),Specular_IOR_Level=.5,Normal=n.bump(n.add(n.mul(z[1],.6),n.mul(z[2],.4)),.022)))
def tooth_mat():
    n=N('Tooth'); s=n.attr('s'); z=n.tex('noise.exr',n.attr('rest',True),True,2.5); c=n.mix(n.rng(n.add(s,n.mul(z[0],.3)),.12,.65),lin('#5E3420'),lin('#D8C79E')); return n.done(n.bsdf(Base_Color=c,Roughness=.24,Specular_IOR_Level=.6,Subsurface_Weight=.0,Normal=n.bump(z[2],.004)))
def tongue_mat():
    n=N('Tongue'); z=n.tex('noise.exr',n.attr('rest',True),True,2.2); return n.done(n.bsdf(Base_Color=n.mix(z[0],lin('#4A1014'),lin('#8E2C2C')),Roughness=.2,Specular_IOR_Level=.7,Normal=n.bump(z[2],.012)))
def eye_mat(hv):
    n=N(f'Eye_{1 if hv else 2}'); q=n.n('SeparateXYZ'); n.put(q.inputs[0],n.attr('loc',True)); x,y,zf=q.outputs; r=n.m_('SQRT',n.add(n.mul(x,x),n.mul(y,y))); w=n.n('TexNoise'); mp=n.n('CombineXYZ'); n.put(mp.inputs[0],n.mul(n.m_('ARCTAN2',y,x),5.)); n.put(mp.inputs[1],n.mul(r,2.2)); n.put(w.inputs['Vector'],mp.outputs[0]); w.inputs['Scale'].default_value=3.
    c=n.mix(n.rng(r,.18,.62),lin('#FFC21A') if hv else lin('#CFF6FF'),lin('#E85A00') if hv else lin('#1E7FE0')); c=n.mix(n.mul(n.rng(w.outputs[0],.45,.7),.6),c,lin('#5A0A00') if hv else lin('#0A2A66')); c=n.mix(n.rng(r,.66,.80),c,lin('#0A0504'))
    slit=n.rng(n.add(n.m_('ABSOLUTE',x),n.mul(n.mul(y,y),.34)),.115,.150); up=n.rng(zf,-.05,.1); c=n.mix(slit,(0,0,0,1),c); em=n.mul(n.mul(slit,n.rng(r,.78,.60)),up)
    return n.done(n.bsdf(Base_Color=c,Roughness=.06,Specular_IOR_Level=.8,Coat_Weight=1.,Emission_Color=c,Emission_Strength=n.mul(em,1.15 if hv else 1.7)))
def mem_mat(hv):
    n=N(f'Membrane_{1 if hv else 2}'); uv=n.attr('uv',True); q=n.n('SeparateXYZ'); n.put(q.inputs[0],uv); z=n.tex('noise.exr',uv,False,(.55,.42,1)); z2=n.tex('noise.exr',uv,False,(1.1,1.5,1)); p=n.tex('pebble.exr',uv,False,(1.1,2.6,1)); t=n.m_('FRACT',q.outputs[0]); v=q.outputs[1]
    # branching blood vessels: cell borders of a stretched, warped pattern, two sizes
    def veins(sx,sy,wd):
        w=n.n('VectorMath',operation='ADD'); n.put(w.inputs[0],uv); sc=n.n('CombineXYZ'); n.put(sc.inputs[0],n.mul(n.m_('SUBTRACT',z[0],.5),.55)); n.put(sc.inputs[1],n.mul(n.m_('SUBTRACT',z2[0],.5),.30)); n.put(w.inputs[1],sc.outputs[0]); mp=n.n('Mapping'); mp.inputs['Scale'].default_value=(sx,sy,1); n.put(mp.inputs[0],w.outputs[0]); o=n.n('TexVoronoi',feature='DISTANCE_TO_EDGE'); n.put(o.inputs['Vector'],mp.outputs[0]); o.inputs['Scale'].default_value=1.; return n.rng(o.outputs[0],wd,0.)
    vein=n.m_('MAXIMUM',n.mul(veins(3.2,2.3,.055),.9),n.mul(veins(9.,8.,.075),.42)); edge=n.rng(v,.72,1.); bone=n.rng(n.m_('ABSOLUTE',n.m_('SUBTRACT',t,.5)),.40,.50)
    c=n.mix(z2[0],lin('#0E0808') if hv else lin('#39424E'),lin('#1E0D0B') if hv else lin('#6E7983')); c=n.mix(n.mul(vein,.5),c,lin('#080405') if hv else lin('#232836')); c=n.mix(n.mul(bone,.6),c,lin('#0C0909') if hv else lin('#4E5862')); tr=n.mix(z2[0],lin('#3A0805') if hv else lin('#4B6B8C'),lin('#741509') if hv else lin('#93A9BC')); tr=n.mix(n.mul(vein,.85),tr,lin('#1A0403') if hv else lin('#2A2036')); tr=n.mix(n.mul(bone,.75),tr,(0.01,.01,.01,1)); tr=n.mix(n.mul(edge,.5),tr,lin('#1A0504') if hv else lin('#33465C'))
    fold=n.m_('SINE',n.mul(t,31.)); nb=n.bump(n.add(n.add(n.mul(vein,.55),n.mul(p[0],.16)),n.add(n.mul(z2[2],.25),n.mul(n.mul(fold,n.rng(v,.05,.6)),.16))),.060); a=n.bsdf(Base_Color=c,Roughness=.44,Specular_IOR_Level=.45,Normal=nb); b=n.n('BsdfTranslucent'); n.put(b.inputs[0],tr); n.put(b.inputs[1],nb); mx=n.n('MixShader'); n.put(mx.inputs[0],.40); n.put(mx.inputs[1],a); n.put(mx.inputs[2],b.outputs[0])
    # small holes near the ragged edge
    hole=n.rng(n.add(z2[0],n.mul(edge,.16)),(.93 if hv else .87),(.945 if hv else .885)); tp=n.n('BsdfTransparent'); m2=n.n('MixShader'); n.put(m2.inputs[0],hole); n.put(m2.inputs[1],mx.outputs[0]); n.put(m2.inputs[2],tp.outputs[0]); return n.done(m2.outputs[0])
def bone_mat(hv):
    n=N(f'WingBone_{1 if hv else 2}'); s=n.attr('s'); z=n.tex('pebble.exr',n.attr('rest',True),True,1.8); z2=n.tex('noise.exr',n.attr('rest',True),True,1.2); c=n.mix(n.add(n.mul(z[1],.5),n.mul(z2[0],.5)),lin('#0E0D0E') if hv else lin('#4B535C'),lin('#2C2523') if hv else lin('#A09F99')); c=n.mix(n.mul(z[2],.8),c,lin('#050404') if hv else lin('#20232A')); c=n.mix(n.rng(s,.93,.99),c,lin('#050404') if hv else lin('#CFC2A6')); return n.done(n.bsdf(Base_Color=c,Roughness=.42,Specular_IOR_Level=.5,Normal=n.bump(z[0],.030)))
def mesh(name,V,F,mat,attrs,coll):
    me=bpy.data.meshes.new(name); F=np.asarray(F,np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(); me.shade_smooth()
    for k,a in attrs.items(): a=np.asarray(a,np.float32); at=me.attributes.new(k,'FLOAT_VECTOR' if a.ndim==2 else 'FLOAT','POINT'); at.data.foreach_set('vector' if a.ndim==2 else 'value',a.ravel())
    me.materials.append(mat); o=bpy.data.objects.new(name,me); coll.objects.link(o); return o
def scars(V,var):
    """old claw slashes: (side, y0,z0, y1,z1, width) as strips across the hide"""
    S=[(1,-2.62,4.35,-1.72,3.62,.017),(1,-2.44,4.06,-1.52,3.30,.021),(1,-2.24,3.74,-1.36,3.02,.016),(1,.30,2.95,1.10,2.05,.018),(1,.47,3.0,1.24,2.14,.021),(1,.64,3.0,1.32,2.28,.014),(1,-4.62,5.40,-4.18,4.90,.010),(1,-4.52,5.42,-4.09,4.94,.012),(-1,-1.75,3.55,-1.05,2.45,.020),(-1,-1.58,3.55,-.90,2.48,.022),(-1,-1.42,3.52,-.78,2.55,.016)] if var==2 else [(-1,-2.05,3.9,-1.25,3.1,.020),(-1,-1.86,3.88,-1.07,3.05,.022),(-1,-1.68,3.82,-.95,3.05,.015),(-1,-4.62,4.92,-4.20,4.50,.011),(1,-1.2,3.1,-.4,2.1,.02)]
    o=np.zeros(len(V))
    for sd,a,b,c,e,w in S:
        u,v=c-a,e-b; L=math.hypot(u,v); t=((V[:,1]-a)*u+(V[:,2]-b)*v)/L/L; q=np.abs((V[:,1]-a)*v-(V[:,2]-b)*u)/L+.03*np.sin(t*7+a)*np.sign(sd); q=np.abs(q); tp=np.sqrt(np.clip(4*t*(1-t),0,1)); o=np.maximum(o,np.clip(1-q/(2*w*tp+1e-6),0,1)*(t>0)*(t<1)*(V[:,0]*sd>.05))
    return o
class Actor:
    def __init__(s,D):
        s.D=D; d=D.d; hv=D.hv; c=bpy.data.collections.new(f'Dragon_{D.var}'); bpy.context.scene.collection.children.link(c); s.c=c; A=d['skin_A']; V=d['skin_V']; ap=np.abs(A[:,1]); lim=np.abs(A[:,4]); k=(17 if hv else 15)/16/np.pi; kl=9/16/np.pi
        y=V[:,1]; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); import dp
        R=np.interp(A[:,0],np.arange(len(dp.SPINE)),dp.SPINE[:,2]) if dp.VAR==D.var else np.full(len(V),.4)
        size=np.clip(R*(1-A[:,3])+.16*A[:,3],.05,.8); size=size*(1-A[:,6])+.17*A[:,6]
        at=dict(uva=np.stack([ap*k,A[:,2]*k*.8*1.25,0*ap],1),uvb=np.stack([lim*kl,A[:,5]*kl,0*ap],1),rest=V,lb=A[:,3],hb=A[:,6],pl=A[:,7],mo=A[:,8],top=ap/np.pi*(1-.55*A[:,3])+.30*A[:,3],size=size,scar=scars(V,D.var),glow=ss(-.2,-1.5,y)*ss(.75,.30,ap/np.pi)*(1-A[:,3])*(1-.75*A[:,6])+A[:,8]*.9)
        s.o=dict(skin=mesh('Hide',V,d['skin_F'],skin_mat(hv),at,c)); hm=horn_mat(hv)
        for k_,m in (('horn',hm),('tooth',tooth_mat()),('claw',hm),('tongue',tongue_mat())): s.o[k_]=mesh(k_.title(),d[f'{k_}_V'],d[f'{k_}_F'],m,dict(s=d[f'{k_}_s'],rest=d[f'{k_}_V']),c)
        D.fk({}); mV,bV=D.wings(); s.o['mem']=mesh('Membrane',mV,D.mF,mem_mat(hv),dict(uv=D.mUV),c); s.o['bone']=mesh('Wing_Bones',bV,D.bF,bone_mat(hv),dict(s=D.bS,rest=bV),c); em=eye_mat(hv); s.eyes=[]
        u=np.linspace(0,np.pi,33); w=np.linspace(0,2*np.pi,49)[:-1]; L=np.array([[math.sin(a)*math.cos(b),math.sin(a)*math.sin(b),math.cos(a)] for a in u for b in w]); F=[(i*48+j,i*48+(j+1)%48,(i+1)*48+(j+1)%48,(i+1)*48+j) for i in range(32) for j in range(48)]
        s.eL=L*float(d['eye_r'])
        for i in range(2): s.eyes.append(mesh(f'Eye_{i}',L*float(d['eye_r']),np.array(F)[:,::-1],em,dict(loc=L),c))
    def verts(s,**kw):
        o=s.D.mesh(**kw); g=s.D.M[s.D.I['head']]; d=s.D.d
        for i in range(2): f=d['eye_f'][i]; u=d['eye_u']; u=u-np.dot(u,f)*f; u/=np.linalg.norm(u); x=np.cross(u,f); R=np.stack([x,u,f],1); o[f'eye{i}']=((g[:3,:3]@(R@s.eL.T)).T+g[:3,:3]@d['eye_c'][i]+g[:3,3]).astype(np.float32)
        return o
    def push(s,o,vel=None):
        for k,V in o.items():
            me=(s.o[k] if k in s.o else s.eyes[int(k[3])]).data; me.vertices.foreach_set('co',V.ravel())
            if vel is not None: at=me.attributes.get('velocity') or me.attributes.new('velocity','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',vel[k].astype(np.float32).ravel())
            me.update()
    def update(s,**kw): s.push(s.verts(**kw))
    def heat(s,v): s.o['skin'].data.materials[0].node_tree.nodes['HEAT'].outputs[0].default_value=v
