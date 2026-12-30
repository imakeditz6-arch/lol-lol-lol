"""look.py <n> <out prefix> <w> <h> <spp> <pose name> <az,el,dist,x,y,z,lens ...>"""
import sys, math, os
n, out, w, h, sp, ps = sys.argv[1:7]; os.environ['DRAGON']=n; sys.path.insert(0,'/home/user/blender-on-claude-computer/dragons/scripts')
import bpy, numpy as np; from mathutils import Vector, Euler; import drig, dscene, poses
views=[list(map(float,a.split(','))) for a in sys.argv[7:]]
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; D=drig.Dragon(f'/home/user/blender-on-claude-computer/dragons/build/d{n}.npz'); A=dscene.Actor(D); pose,kw=poses.get(ps,D); D.fk(pose,**kw.pop('fk',{})); ht=kw.pop('heat',0.); A.update(**kw); A.heat(ht)
wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.10,.12,.15,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.9
c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c; L=[]
for p,e,col,sz in (((-5,-6,7),2600,(1,.93,.85),3),((7,1,4),1500,(.55,.72,1),3),((-4,7,6),2600,(1,.72,.5),2.5)):
    l=bpy.data.lights.new('l','AREA'); l.color=col; lo=bpy.data.objects.new('l',l); s.collection.objects.link(lo); L.append((lo,Vector(p),e,sz))
r=s.render; r.engine='CYCLES'; s.cycles.samples=int(sp); s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.cycles.transparent_max_bounces=6; r.resolution_x=int(w); r.resolution_y=int(h); r.use_persistent_data=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
if os.environ.get('TH'): r.threads_mode='FIXED'; r.threads=int(os.environ['TH'])
for i,(az,el,di,x,y,z,lens) in enumerate(views):
    a,e=math.radians(az),math.radians(el); T=Vector((x,y,z)); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); c.location=T+d*di; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; k=max(di/11*50/lens,.25)
    for lo,p,en,sz in L: q=p.copy(); q.rotate(Euler((0,0,a))); lo.location=T+q*k; lo.rotation_euler=(T-lo.location).to_track_quat('-Z','Y').to_euler(); lo.data.size=sz*k; lo.data.energy=en*k*k
    r.filepath=f'{out}_{i}.png'; bpy.ops.render.render(write_still=True)
