"""Render fight frames (linear light + depth).  frender.py <outdir> <width> <spp> <threads> <blur 0/1> <frames: a,b,c | start:step>"""
import sys, os, math, time; os.environ.setdefault('DRAGON','1'); sys.path.insert(0,'/home/user/blender-on-claude-computer/dragons/scripts')
import bpy, numpy as np, fight, dscene, denv, dnoise as Z; from mathutils import Matrix
out,w,sp,th,blur,fr=sys.argv[1:7]; w=int(w); blur=int(blur); frames=list(range(int(fr.split(':')[0]),fight.N,int(fr.split(':')[1]))) if ':' in fr else [int(x) for x in fr.split(',')]
import dcomp; hz=dcomp.HAZE[3]; dscene.FOG=dict(col=hz['col'],glow=hz['glow'],d=hz['d'],h=hz['h'],start=9.,g=denv.haze_dir(172,3))
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; D=fight.dragons(); AC=[dscene.Actor(D[1]),dscene.Actor(D[2])]
rk=denv.build(3,(172,3),strength=1.,na=800,nr=560,rocks=170,spires=30,keep=[(x,0,6.) for x in range(-12,16,3)]+[(0,-9,5),(4,-9,5),(-4,-11,5),(5,-6,4)]); denv.setup(w,w*9//16,int(sp),int(th),bounces=3,fast=True); bg=s.world.node_tree.nodes['Background']; s.cycles.use_adaptive_sampling=False; s.cycles.use_light_tree=False; s.cycles.max_bounces=2; s.cycles.diffuse_bounces=1; s.cycles.glossy_bounces=1; s.cycles.transparent_max_bounces=4
L=dict(key=denv.light('SUN',(-6,-9,9),(0,0,2),5.2,(.74,.84,1.),.10,'key'),rim=denv.light('SUN',(5,14,5),(0,0,3),6.5,(1,.46,.18),.06,'rim'),cool=denv.light('SUN',(-14,8,8),(0,0,3),3.2,(.45,.62,1.),.06,'cool'),bolt=denv.light('SUN',(9,16,14),(0,0,2),0.,(.80,.88,1.),.02,'bolt'))
P={k:denv.light('POINT',(0,0,-50),(0,0,0),0.,(1,1,1),.5,k) for k in('b0','b1','w0','w1','c')}
# loose rocks thrown up by the impacts
rg=np.random.default_rng(77); DB=[]
for h in fight.HIT:
    if h[3]<1:
        for i in range(int(26*h[4])): a=rg.uniform(0,6.28); v=rg.uniform(1.5,6.5)*h[4]**.4; o=bpy.data.objects.new('Debris',bpy.data.objects[f'Boulder_{int(rg.integers(5))}'].data); s.collection.objects.link(o); DB.append((o,h,np.array([v*math.cos(a),v*math.sin(a),rg.uniform(3,9.5)*h[4]**.35]),rg.uniform(-9,9,3),rg.uniform(.03,.17)*h[4]**.5,rg.uniform(0,.05)))
if blur: s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; s.render.fps=30
cam=denv.camera((0,-10,2),(0,0,2),25); cam.rotation_mode='QUATERNION'
for f in frames:
    p=f'{out}/{f:04d}.exr'
    if os.path.exists(p): continue
    t0=time.time(); q=fight.at(f); T=f/fight.FPS; V=[a.verts(**w_) for a,w_ in zip(AC,q['wing'])]; i,t=q['shot'],q['t']; v2=None
    if blur:
        e=.25/fight.FPS; e=e if t+e<=fight.CUT[i][1]/fight.FPS+.1 else -e; w2=[a.solve(t+e) for a in q['actors']]; V2=[a.verts(**w_) for a,w_ in zip(AC,w2)]; v2=[{k:(b[k]-a[k])/e for k in a} for a,b in zip(V,V2)]; [a.solve(t) for a in q['actors']]
    for a,o,z,h in zip(AC,V,v2 or (None,None),q['heat']): a.push(o,z); a.heat(h)
    s.frame_set(f); cam.animation_data_clear(); cam.data.lens=q['cam'][1]
    for k in ((-1,0,1) if blur else (0,)):
        M=Matrix(fight.camera(i,t+k/fight.FPS)[0].tolist()); cam.location=M.to_translation(); r=M.to_quaternion()
        if k>-1 and blur and r.dot(pr)<0: r=-r
        cam.rotation_quaternion=r; pr=r.copy()
        if blur: cam.keyframe_insert('location',frame=f+k); cam.keyframe_insert('rotation_quaternion',frame=f+k)
    s.frame_set(f); fl=fight.flash(f); bg.inputs[1].default_value=(1.+1.1*fl); L['bolt'].data.energy=6.*fl; fk=lambda k: .8+.35*math.sin(T*47+k*2.1)*math.sin(T*31+k)
    for o in P.values(): o.data.energy=0
    for (ps,dr,e),n,c in zip(q['breath'],'bw',((1,.36,.09),(.20,.46,1))):
        if e>.02:
            for j,(d,en) in enumerate(((1.3,330),(3.4,1900))): o=P[n+str(j)]; o.location=ps+dr*d*e+np.array([0,-.15,.15]); o.data.color=c; o.data.energy=en*e*fk(j+(n=='w')*3); o.data.shadow_soft_size=.35+.3*j
    c=P['c']
    if i==1: b=max(0,min(1,(t-.62)*6)); x=fight.clash(t); bl=math.exp(-abs(T-fight.BLAST-.03)*9) if T>=fight.BLAST-.05 else 0; c.location=(x,-.8,4.2); c.data.color=(.95,.72,.80); c.data.energy=(3200*fk(9)+26000*bl)*b; c.data.shadow_soft_size=.9
    elif i==2: c.location=(2.6,-.5,2.6); c.data.color=(1,.42,.13); c.data.energy=7000*math.exp(-t*2.6)*fk(4)+900; c.data.shadow_soft_size=1.2
    else: c.location=((-3.,5.,1.6) if i<5 else (-4,4,2)); c.data.color=(1,.38,.10); c.data.energy=1100*fk(6); c.data.shadow_soft_size=1.
    kp=((-6,-9,9),(-2,-13,7))[i==5]; L['key'].rotation_euler=(denv.Vector((0,0,2))-denv.Vector(kp)).to_track_quat('-Z','Y').to_euler()
    for o,h,v,w_,sz,dl in DB:
        tt=T-h[0]-dl; ok=0<tt<2.2 and fight.shot_of(min(int(h[0]*30),299))[0]==i; z=h[2]
        if ok:
            pz=.05+v[2]*tt-4.9*tt*tt; x,y=h[1]+v[0]*tt,h[2]+v[1]*tt
            if pz<0: te=v[2]/4.9; x,y=h[1]+v[0]*te,h[2]+v[1]*te; pz=0.; tt=te
            o.location=(x,y,pz+Z.ground(x,y,3)); o.rotation_euler=w_*tt; o.scale=(sz,)*3
        else: o.location=(0,0,-60)
    for o in list(P.values())+[L['bolt']]: o.hide_render=o.data.energy<=.01
    denv.shoot(p); np.savez(p.replace('.exr','_fx.npz'),heat=q['heat']); print(f,round(time.time()-t0,1),flush=True)
