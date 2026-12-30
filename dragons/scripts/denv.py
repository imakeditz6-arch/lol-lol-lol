"""World around the dragons: storm sky, jagged ground, boulders.  kind 1 volcano, 2 ice, 3 battle"""
import os, math, numpy as np, bpy, OpenEXR
from mathutils import Vector
import dnoise as Z, dscene; from dscene import N, lin, mesh
HERE='/home/user/blender-on-claude-computer/dragons'
def sky_file(k,gaz,gel):
    p=f'{HERE}/tex/sky{k}_{int(gaz)}_{int(gel)}.exr'
    if not os.path.exists(p): a=Z.sky(4096,2048,k,math.radians(gaz),math.radians(gel)); t=p+f'.{os.getpid()}'; OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':a.astype(np.float16)}).write(t); os.replace(t,p)
    return p
def rock_mat(k):
    n=N(f'Rock_{k}'); g=n.n('NewGeometry'); P=g.outputs['Position']; nz=n.n('SeparateXYZ'); n.put(nz.inputs[0],g.outputs['Normal']); a=n.tex('noise.exr',P,True,.11); b=n.tex('noise.exr',P,True,.47); c=n.tex('pebble.exr',P,True,.21); far=n.tex('noise.exr',P,True,.012)
    if k==2: d,m,l=lin('#15181C'),lin('#30363D'),lin('#5F6870')
    elif k==1: d,m,l=lin('#070606'),lin('#191514'),lin('#3A322E')
    else: d,m,l=lin('#0A0A0B'),lin('#211F1F'),lin('#4C4744')
    col=n.mix(n.rng(n.add(n.mul(a[0],.6),n.mul(b[0],.5)),.35,.80),d,m); col=n.mix(n.mul(n.rng(b[1],.62,.9),.55),col,l); col=n.mix(n.mul(c[2],.55),col,d); h=n.add(n.add(n.mul(a[1],.55),n.mul(b[1],.24)),n.add(n.mul(c[0],.10),n.mul(b[2],.06))); nb=n.bump(h,.42); ro=n.rng(a[0],.35,.7,.34 if k!=2 else .45,.80); em=0.; ec=(1,.2,.02,1)
    if k!=1:
        lim=(.62,.86) if k==2 else (.80,.95); s=n.rng(n.add(nz.outputs[2],n.mul(n.m_('SUBTRACT',n.add(n.mul(a[0],.6),n.mul(far[0],.4)),.5),.75 if k==2 else 1.1)),*lim); s=n.mul(s,1. if k==2 else .30); col=n.mix(s,col,lin('#C9D6E2') if k==2 else lin('#8F98A2')); ro=n.fmix(s,ro,.62)
    if k!=2:
        w=n.n('TexNoise'); n.put(w.inputs['Vector'],P); w.inputs['Scale'].default_value=.55; w.inputs['Detail'].default_value=5; v=n.n('VectorMath',operation='SCALE'); n.put(v.inputs[0],w.outputs[1]); v.inputs['Scale'].default_value=2.3; q=n.n('VectorMath',operation='ADD'); n.put(q.inputs[0],P); n.put(q.inputs[1],v.outputs[0]); fl=n.n('VectorMath',operation='MULTIPLY'); n.put(fl.inputs[0],q.outputs[0]); fl.inputs[1].default_value=(1,1,.0)
        o=n.n('TexVoronoi',feature='DISTANCE_TO_EDGE'); n.put(o.inputs['Vector'],fl.outputs[0]); o.inputs['Scale'].default_value=.23 if k==1 else .16; mk=n.rng(n.add(a[0],n.mul(far[0],.5)),(.80 if k==1 else .90),(.98 if k==1 else 1.06)); rad=n.n('VectorMath',operation='LENGTH'); n.put(rad.inputs[0],P); mk=n.mul(mk,n.rng(rad.outputs['Value'],70.,26.)); wd=n.mul(mk,.045 if k==1 else .035); e=n.m_('SUBTRACT',1.,n.m_('DIVIDE',o.outputs[0],n.add(wd,1e-4)),clamp=True); e=n.mul(e,n.rng(nz.outputs[2],.55,.85)); core=n.m_('POWER',e,1.5); lv=n.n('Value'); lv.name='LAVA'; lv.outputs[0].default_value=1.
        em=n.mul(n.mul(core,lv.outputs[0]),17.); ec=n.mix(core,(1,.045,.002,1),(1,.36,.045,1)); col=n.mix(n.rng(e,0,.3),col,(.004,.003,.003,1))
    return n.done(n.bsdf(Base_Color=col,Roughness=ro,Specular_IOR_Level=.45,Normal=nb,Emission_Color=ec,Emission_Strength=em))
def boulder(seed,sharp):
    r=np.random.default_rng(seed); a,b=40,56; u=np.linspace(.001,np.pi-.001,a); w=np.linspace(0,2*np.pi,b,endpoint=False); L=np.array([[math.sin(p)*math.cos(q),math.sin(p)*math.sin(q),math.cos(p)] for p in u for q in w]); R=np.full(len(L),1e9)
    for _ in range(17): d=r.normal(size=3); d/=np.linalg.norm(d); k=L@d; R=np.minimum(R,np.where(k>.05,r.uniform(.62,1.)/np.maximum(k,.05),1e9))
    V=L*np.minimum(R,1.5)[:,None]; V*=1+.10*np.array([Z.fbm(p[0]*2.3+p[2]*1.7,p[1]*2.3-p[2]*1.3,seed,5) for p in V])[:,None]; V[:,2]*=sharp
    if sharp>1.4: V[:,:2]*=np.interp(V[:,2]/V[:,2].max(),(-1,0,1),(1,1,.18))[:,None]
    return V,np.array([(i*b+j,(i+1)*b+j,(i+1)*b+(j+1)%b,i*b+(j+1)%b) for i in range(a-1) for j in range(b)])
def hazed_sky(k,gaz,gel):
    """the sky picture with the same haze as the ground, so the horizon melts together"""
    import dcomp
    src=sky_file(k,gaz,gel); p=src.replace('.exr','_h.exr')
    if not os.path.exists(p):
        a=np.asarray(OpenEXR.File(src).channels()['RGB'].pixels,np.float32); H,W=a.shape[:2]; el=(.5-(np.arange(H)+.5)/H)*np.pi; az=(.5-(np.arange(W)+.5)/W)*2*np.pi; F=dcomp.HAZE[k]; s=np.maximum(np.sin(el),-.02)[:,None]; q=np.where(np.abs(s)>1e-4,math.exp(-2/F['h'])*(1-np.exp(-np.clip(s*400/F['h'],-6,30)))/np.where(np.abs(s)>1e-4,s/F['h'],1),400.); al=1-np.exp(-q/F['d']); g=haze_dir(gaz,gel); u=np.cos(az)[None]*np.cos(el)[:,None]*g[0]+np.sin(az)[None]*np.cos(el)[:,None]*g[1]+np.sin(el)[:,None]*g[2]; f=np.array(F['col'])+np.array(F['glow'])*np.exp((u-1)*4.5)[...,None]; a=a*(1-al[...,None])+f*al[...,None]; t=p+f'.{os.getpid()}'; OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':a.astype(np.float16)}).write(t); os.replace(t,p)
    return p
def haze_dir(gaz,gel): a,e=math.radians(gaz),math.radians(gel); return (math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))
def build(k,glow=(150,4),na=900,nr=640,clear=7.5,strength=1.,center=(0,0),rocks=150,spires=26,keep=None):
    """keep: list of (x,y,radius) circles free of boulders"""
    sc=bpy.context.scene; w=bpy.data.worlds.new('Sky'); sc.world=w; w.use_nodes=True; t=w.node_tree; e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(sky_file(k,*glow) if not dscene.FOG else hazed_sky(k,*glow)); t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value=strength
    m=rock_mat(k); c=bpy.data.collections.new('World'); sc.collection.children.link(c); r=np.r_[np.linspace(0,14,int(nr*.42),endpoint=False),14*np.exp(np.linspace(0,math.log(420/14),nr-int(nr*.42)))]; an=np.linspace(0,2*np.pi,na,endpoint=False); R,A=np.meshgrid(r,an,indexing='ij'); X,Y=(R*np.cos(A)+center[0]).ravel(),(R*np.sin(A)+center[1]).ravel(); V=np.stack([X,Y,Z.heights(X,Y,k)],1); i,j=np.meshgrid(np.arange(nr-1),np.arange(na),indexing='ij'); F=np.stack([i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na],-1).reshape(-1,4); mesh('Ground',V,F,m,{},c)
    rg=np.random.default_rng(100+k); pro=[mesh(f'Boulder_{s}',*boulder(200+s+10*k,1. if s<5 else 2.6),m,{},c) for s in range(8)]
    for o in pro: o.location=(0,0,-900)
    keep=keep or [(0,0,clear)]; n=0
    while n<rocks+spires:
        sp=n>=rocks; rr=rg.uniform(16,75) if sp else 5+55*rg.random()**1.7; th=rg.uniform(0,2*np.pi); x,y=rr*math.cos(th),rr*math.sin(th); s=(rg.uniform(1.2,3.4)*(rr/30)**.5 if sp else .12+.95*rg.random()**3.2*(1+rr/22))
        if any(math.hypot(x-a,y-b)<q+s*1.4 for a,b,q in keep): n+=.02 if not sp else .05; continue
        o=bpy.data.objects.new('Rock',pro[5+int(rg.integers(3)) if sp else int(rg.integers(5))].data); o.location=(x,y,Z.ground(x,y,k)+(-.05 if not sp else -.6)*s); o.rotation_euler=(rg.normal(0,.16) if sp else rg.uniform(0,.8),rg.normal(0,.16) if sp else rg.uniform(0,.8),rg.uniform(0,6.28)); o.scale=(s*rg.uniform(.8,1.3),s*rg.uniform(.8,1.3),s*rg.uniform(.7,1.2)); c.objects.link(o); n+=1
    return m
def light(kind,loc,target,energy,color,size=2.,name='L'):
    l=bpy.data.lights.new(name,kind); l.energy=energy; l.color=color
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,target,lens,roll=0.):
    sc=bpy.context.scene; o=sc.camera
    if o is None: o=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(o); sc.camera=o
    o.location=loc; q=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y'); q=q@__import__('mathutils').Quaternion((0,0,1),math.radians(roll)); o.rotation_euler=q.to_euler(); o.data.lens=lens; o.data.clip_end=2000; return o
def setup(w,h,spp,threads=0,bounces=4,fast=False):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.use_denoising=True; c.max_bounces=bounces; c.diffuse_bounces=2 if not fast else 1; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=6; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4.
    if fast: c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'
    r.resolution_x=w; r.resolution_y=h; r.use_persistent_data=True; s.view_layers[0].use_pass_z=True
    if threads: r.threads_mode='FIXED'; r.threads=threads
    i=r.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='ZIP'
def shoot(path):
    s=bpy.context.scene; bpy.context.view_layer.update(); s.render.filepath=path; bpy.ops.render.render(write_still=True); c=s.camera; np.savez(path.replace('.exr','_cam.npz'),M=np.array(c.matrix_world),lens=c.data.lens,sensor=c.data.sensor_width)
