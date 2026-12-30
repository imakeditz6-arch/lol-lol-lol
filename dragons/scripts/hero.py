"""hero.py <dragon> <kind> <pose> <w> <h> <spp> <threads> <out.exr>  one big picture in its world"""
import sys, os, math
n,kind,ps,w,h,sp,th,out=sys.argv[1:9]; os.environ['DRAGON']=n; sys.path.insert(0,'/home/user/blender-on-claude-computer/dragons/scripts')
import bpy, numpy as np, drig, dscene, denv, poses, dnoise as Z
from shots import HERO
bpy.ops.wm.read_factory_settings(use_empty=True); D=drig.Dragon(f'/home/user/blender-on-claude-computer/dragons/build/d{n}.npz'); A=dscene.Actor(D); pose,kw=poses.get(ps,D); D.fk(pose,**kw.pop('fk',{})); A.heat(kw.pop('heat',0.)*HERO[int(n)].get('heat',1)); A.update(**kw); S=HERO[int(n)]
denv.build(int(kind),S['glow'],strength=S['sky'],keep=S['keep']); denv.setup(int(w),int(h),int(sp),int(th))
for l in S['lights']: denv.light(*l)
denv.camera(*S['cam']); denv.shoot(out)
