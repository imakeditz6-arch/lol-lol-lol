"""shared bits for the .blend files: a dark studio with lights and camera, saving, and a test picture"""
import bpy, math, os
from mathutils import Vector
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
def studio(lo,hi,front=(.75,-1.,.28),lens=55,warm=(1,.62,.36),cool=(.45,.65,1),power=1.):
    """lo, hi: box around the model.  Puts floor, three lights and a camera around it, in their own collection"""
    s=bpy.context.scene; c=bpy.data.collections.new('Studio'); s.collection.children.link(c); lo,hi=Vector(lo),Vector(hi); C=(lo+hi)/2; R=(hi-lo).length/2
    m=bpy.data.materials.new('Floor'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.035,.035,.04,1); b.inputs['Roughness'].default_value=.55
    me=bpy.data.meshes.new('Floor'); r=R*150; me.from_pydata([(-r,-r,0),(r,-r,0),(r,r,0),(-r,r,0)],[],[(0,1,2,3)]); me.materials.append(m); f=bpy.data.objects.new('Floor',me); f.location=(C.x,C.y,lo.z); f.hide_select=True; c.objects.link(f)
    d=Vector(front).normalized(); side=d.cross(Vector((0,0,1))).normalized()
    for nm,v,e,col,sz in (('Key',d*1.5-side*1.5+Vector((0,0,1.7)),95,(1,.95,.88),1.),('Rim warm',-d*1.7+side*1.3+Vector((0,0,1.)),150,warm,.9),('Rim cool',-d*1.3-side*1.9+Vector((0,0,1.4)),120,cool,.9),('Fill',d*1.6+side*1.7+Vector((0,0,.3)),22,cool,1.6)):
        l=bpy.data.lights.new(nm,'AREA'); l.energy=e*R*R*power; l.color=col; l.size=sz*R; o=bpy.data.objects.new(nm,l); o.location=C+v*R; o.rotation_euler=(C-o.location).to_track_quat('-Z','Y').to_euler(); c.objects.link(o)
    ca=bpy.data.cameras.new('Camera'); ca.lens=lens; o=bpy.data.objects.new('Camera',ca); rt=(-d).cross(Vector((0,0,1))).normalized(); up=rt.cross(-d); th=math.tan(ca.angle/2); tv=th*9/16; K=[Vector((x,y,z))-C for x in (lo.x,hi.x) for y in (lo.y,hi.y) for z in (lo.z,hi.z)]; dist=max(max(q.dot(d)+abs(q.dot(rt))/(th*.82),q.dot(d)+abs(q.dot(up))/(tv*.82)) for q in K); o.location=C+d*dist; o.location.z=max(o.location.z,lo.z+R*.08); o.rotation_euler=(C-o.location).to_track_quat('-Z','Y').to_euler(); ca.clip_end=dist*20; c.objects.link(o); s.camera=o
    w=s.world or bpy.data.worlds.new('World'); s.world=w; w.use_nodes=True; g=w.node_tree.nodes['Background']; g.inputs[0].default_value=(.0025,.003,.004,1); g.inputs[1].default_value=1.
    r=s.render; r.resolution_x,r.resolution_y=1920,1080; r.fps=30; r.engine='CYCLES'; s.cycles.samples=128; s.cycles.use_denoising=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
def view(txt,front):
    """what is seen when the file opens: solid model from the camera side, and a short note in the text editor"""
    t=bpy.data.texts.new('READ ME'); t.write(txt)
    for sc in bpy.data.screens:
        for a in sc.areas:
            if a.type=='VIEW_3D':
                for sp in a.spaces:
                    if sp.type=='VIEW_3D': sp.shading.type='MATERIAL'; sp.clip_end=5000; sp.region_3d.view_perspective='CAMERA'
def save(path):
    for i in bpy.data.images:
        if i.source=='FILE' and not i.packed_file: i.pack()
    bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=path,compress=True,relative_remap=True); print('SAVED',os.path.basename(path),'%.1f MB'%(os.path.getsize(path)/1048576),flush=True)
