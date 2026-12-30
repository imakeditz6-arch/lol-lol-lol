"""panels.py <dragon> <scale> <spp> <threads> <outdir> <panel ...>   renders and finishes the sheet's pictures"""
import sys, os, math, time
n,sc,sp,th,out=sys.argv[1:6]; names=sys.argv[6:]; os.environ['DRAGON']=n; sys.path.insert(0,'/home/user/blender-on-claude-computer/dragons/scripts'); n=int(n); sc=float(sc)
import bpy, numpy as np, drig, dscene, denv, poses, dcomp as C; from shots import HERO; from mathutils import Vector, Euler; from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True); D=drig.Dragon(f'/home/user/blender-on-claude-computer/dragons/build/d{n}.npz'); A=dscene.Actor(D); S=HERO[n]; denv.build(n,S['glow'],strength=S['sky'],keep=S['keep']+[(0,0,8.5)] if names[0]!='hero' else S['keep']); s=bpy.context.scene; G=[math.radians(a) for a in S['glow']]; cur=None; L=[]
SIZE=dict(hero=(2560,1440),front=(853,560),side=(854,560),back=(853,560),head=(1280,720),eye=(640,720),claws=(640,720))
hot=n==1
for nm in names:
    ps=('threat' if n==1 else 'prowl') if nm in('hero','head','eye') else ('side' if nm=='side' else 'stand')
    if ps!=cur: P,kw=poses.get(ps,D); D.fk(P,**kw.pop('fk',{})); ht=kw.pop('heat',0.); A.update(**kw); cur=ps
    A.heat(ht*S['heat'] if nm in('hero',) else (.32 if nm=='head' else 0.))
    for o in L: bpy.data.objects.remove(o,do_unlink=True)
    L=[]; w,h=SIZE[nm]; denv.setup(int(w*sc),int(h*sc),int(sp),int(th)); amt=1.; dof=None
    if nm=='hero': L=[denv.light(*l) for l in S['lights']]; denv.camera(*S['cam'])
    else:
        sg=-1 if hot else 1; hd=D.at('head',D.d['eye_c'][0 if sg>0 else 1]); mz=D.M[D.I['head']][:3,:3]
        import dp; fwd=mz@dp.HF; az0=math.degrees(math.atan2(fwd[0],-fwd[1]))
        V={'front':(0,3,15.5 if hot else 16.5,(0,-.4,3.15 if hot else 3.35),40,0),'side':(-90,2,18.5 if hot else 20.5,(0,1.45 if hot else 1.75,3.75 if hot else 4.0),44,0),'back':(180,9,17.5 if hot else 18.5,(0,1.2,3.0 if hot else 3.2),40,0),
           'head':(az0+sg*(44 if hot else 60),-1 if hot else 2,4.9 if hot else 5.0,tuple(D.at('head',dp.h2w([0,.42,-.06]))),62 if hot else 60,sg*-2),'eye':(az0+sg*66,5,1.75,tuple(hd+fwd*.10),78 if hot else 88,0),'claws':(-34,11,3.4,tuple(D.M[D.I['fRt']][:3,3]*1+D.M[D.I['fRt']][:3,:3]@D.J[D.I['fRt']]+[0,-.18,.28]),50,0)}[nm]
        az,el,di,T,lens,roll=V; a,e=math.radians(az),math.radians(el); T=Vector(T); dr=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); k=max(di/11*50/lens,.10); amt=.60
        for p,en,col,sz in (((-5*sg*-1,-7,6),2500,(.95,.97,1),3),((7*sg*-1,3,3.5),2000,(1,.45,.16) if hot else (.55,.78,1),3),((4*sg,7,6),3200,(1,.5,.2) if hot else (.62,.82,1),2.5)):
            q=Vector(p); q.rotate(Euler((0,0,a))); lo=T+q*k; lo.z=max(lo.z,.5); L.append(denv.light('AREA',lo,T,en*k*k*(1.25 if hot else .85)*(.62 if nm=='claws' and hot else 1),col,sz*k))
        cl=T+dr*di; cam=denv.camera(cl,T,lens,roll)
        if nm in('head','eye','claws'): cam.data.dof.use_dof=True; cam.data.dof.focus_distance=di-(.35 if nm=='head' else .05); cam.data.dof.aperture_fstop={'head':.9,'eye':1.1,'claws':2.2}[nm]
        else: cam.data.dof.use_dof=False
    if nm=='hero': s.camera.data.dof.use_dof=False
    p=f'{out}/p{n}_{nm}.exr'; t=time.time(); denv.shoot(p); c,z=C.load(p); H,W=z.shape; q=np.load(p.replace('.exr','_cam.npz')); cam=C.Cam(q['M'],float(q['lens']),W,H); dn=nm in('head','eye','claws'); c=C.haze(c,z,cam,n,*G,amt,14. if dn else .8,0. if dn else 9.)
    m=cam.M[:3,3]; near=nm in('head','eye','claws'); sz_=1. if not near else .30; b=((-14,-14,0),(14,16,10)) if not near else tuple(np.array([np.minimum(m,np.array(T))-2.2,np.maximum(m,np.array(T))+2.2]))
    c=C.specks(c,z,cam,5,((1100 if nm=='hero' else 420) if hot else 4600) if not near else (260 if hot else 900),b,(1,.26,.035) if hot else (.80,.90,1),(.0085 if hot else .012)*sz_,22. if hot else .95,(1.6*sz_,.4,2.0*sz_) if hot else (-5.2*sz_,1.2*sz_,-2.0*sz_),1/45 if hot else 1/70)
    c=C.glow(c); Image.fromarray(C.grade(c,1,ex=1.25 if hot else 1.,vig=.38 if nm=='hero' else .25)).save(p.replace('.exr','.png')); print(nm,round(time.time()-t,1),flush=True)
