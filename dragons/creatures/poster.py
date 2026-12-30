"""Cycles pictures from the finished 3D files.  poster.py thumb <name> | group W H SPP out"""
import bpy, sys, math, os, numpy as np
from mathutils import Vector, Euler
H='/home/user/blender-on-claude-computer/dragons/creatures/'; mode=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
def load(n,clip,t,loc=(0,0,0),turn=0,s=1.,tweak={}):
    a0=set(bpy.data.actions); o0=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=H+f'out/{n}.glb'); new=[o for o in bpy.data.objects if o not in o0]; arm=[o for o in new if o.type=='ARMATURE'][0]; act=[a for a in bpy.data.actions if a not in a0 and a.name.split('.')[0].startswith(clip)]
    ad=arm.animation_data or arm.animation_data_create(); [ad.nla_tracks.remove(k) for k in list(ad.nla_tracks)]; ad.action=act[0]
    if hasattr(ad,'action_slot') and act[0].slots: ad.action_slot=act[0].slots[0]
    top=arm
    while top.parent: top=top.parent
    r=bpy.data.objects.new('r',None); sc.collection.objects.link(r); top.parent=r; r.location=loc; r.rotation_euler=(0,0,math.radians(turn)); r.scale=(s,)*3
    for o in new:
        if o.type=='MESH' and not o.find_armature(): o.hide_render=True                      # bone display shapes
    # freeze this pose as a plain mesh
    sc.frame_set(int(round(t*30))); bpy.context.view_layer.update()
    if tweak:
        from mathutils import Matrix
        M0={b.name:b.matrix_basis.copy() for b in arm.pose.bones}; ad.action=None
        for b in arm.pose.bones: b.matrix_basis=M0[b.name]
        bpy.context.view_layer.update(); wm=arm.matrix_world.to_3x3().normalized()
        for k,(nod,yaw) in tweak.items(): b=arm.pose.bones[k]; ax=(wm.inverted()@(top.matrix_world.to_3x3().normalized()@Vector((1,0,0)))).normalized(); zz=(wm.inverted()@Vector((0,0,1))).normalized(); p=b.head.copy(); b.matrix=Matrix.Translation(p)@Matrix.Rotation(math.radians(yaw),4,zz)@Matrix.Rotation(math.radians(nod),4,ax)@Matrix.Translation(-p)@b.matrix; bpy.context.view_layer.update()
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); out=[]
    for o in new:
        if o.type=='MESH' and o.find_armature():
            e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e,depsgraph=dg); q=bpy.data.objects.new(n,me); q.matrix_world=o.matrix_world.copy(); sc.collection.objects.link(q); out.append(q)
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    return out
def haze(col,near,far,mx):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        t=m.node_tree; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=o.inputs[0].links[0].from_socket; cd=t.nodes.new('ShaderNodeCameraData'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=near; mr.inputs[2].default_value=far; mr.inputs[4].default_value=mx; t.links.new(cd.outputs['View Distance'],mr.inputs[0]); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); mix=t.nodes.new('ShaderNodeMixShader'); t.links.new(mr.outputs[0],mix.inputs[0]); t.links.new(src,mix.inputs[1]); t.links.new(e.outputs[0],mix.inputs[2]); t.links.new(mix.outputs[0],o.inputs[0])
def lamp(loc,to,e,size,col,kind='AREA'):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
def ground():
    bpy.ops.mesh.primitive_plane_add(size=60); g=bpy.context.object; m=bpy.data.materials.new('g'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; g.data.materials.append(m); N=t.nodes.new; tc=N('ShaderNodeTexCoord')
    def nz(s,d,r=.6): n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; t.links.new(tc.outputs['Object'],n.inputs['Vector']); return n
    a=nz(.55,8); c=nz(5.,12,.7); cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.38; cr.color_ramp.elements[0].color=(.010,.009,.010,1); cr.color_ramp.elements[1].position=.66; cr.color_ramp.elements[1].color=(.075,.062,.055,1); t.links.new(c.outputs[0],cr.inputs[0]); t.links.new(cr.outputs[0],b.inputs['Base Color'])
    rr=N('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position=.44; rr.color_ramp.elements[0].color=(.05,)*3+(1,); rr.color_ramp.elements[1].position=.56; rr.color_ramp.elements[1].color=(.75,)*3+(1,); t.links.new(a.outputs[0],rr.inputs[0]); t.links.new(rr.outputs[0],b.inputs['Roughness'])   # wet puddles
    v=N('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=1.5; t.links.new(tc.outputs['Object'],v.inputs['Vector']); mm=N('ShaderNodeMapRange'); mm.inputs[2].default_value=.05; t.links.new(v.outputs[0],mm.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=.5; t.links.new(mm.outputs[0],mu.inputs[0]); t.links.new(c.outputs[0],mu.inputs[2]); m2=N('ShaderNodeMath'); m2.operation='MULTIPLY'; t.links.new(mu.outputs[0],m2.inputs[0]); t.links.new(rr.outputs[0],m2.inputs[1]); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.05; t.links.new(m2.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
def cam(loc,to,lens,w,h,spp,out,bg,bs=1.):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o; W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(*bg,1); W.node_tree.nodes['Background'].inputs[1].default_value=bs
    r=sc.render; r.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=5; sc.cycles.sample_clamp_indirect=4; r.resolution_x=w; r.resolution_y=h; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; r.image_settings.file_format='PNG'; r.filepath=out; bpy.ops.render.render(write_still=True)
if mode=='thumb':
    n=sys.argv[2]; T=dict(gaunt=('idle',.3,(-.55,-2.05,2.62),(0,-.40,2.50),55),ripjaw=('idle',.3,(-1.0,-2.45,1.35),(0,-.98,1.30),62),widow=('idle',.3,(-.45,-1.95,1.18),(0,-.62,1.05),58),gorgeworm=('scream',1.25,(-.7,-3.0,2.25),(0,-.30,2.30),62),drowner=('idle',.3,(-1.15,-2.3,1.55),(0,-.30,1.56),50))[n]
    load(n,T[0],T[1]); l=Vector(T[3]); lamp(l+Vector((1.2,-1.6,1.5)),l,75,.7,(1,.86,.70)); lamp(l+Vector((-1.7,1.,1.1)),l,150,.5,(1,.13,.06) if n!='drowner' else (.05,.8,1)); lamp(l+Vector((1.7,1.1,.6)),l,95,.5,(.45,.62,1)); cam(T[2],T[3],T[4],300,300,48,H+f'build/th_{n}.png',(.012,.008,.009),1.)
    from PIL import Image; Image.open(H+f'build/th_{n}.png').convert('RGB').resize((132,132),Image.LANCZOS).save(H+f'page/img/{n}.jpg',quality=86)
else:
    w,h,spp=map(int,sys.argv[2:5]); load('gorgeworm','scream',1.25,(.10,2.3,-.02),-6,1.34); load('gaunt','scream',1.55,(-2.62,.75,0),20,1.03,{'neck2':(14,0),'head':(24,0),'jaw':(-8,0)}); load('ripjaw','roar',1.3,(-1.12,-1.1,0),44,1.0,{'neck1':(10,-10),'head':(4,-12)}); load('widow','scream',1.35,(1.62,-.55,0),-24,.95); load('drowner','attack',.45,(2.72,1.6,.92),-42,1.08); ground()
    haze((.020,.0095,.0095),7.5,17,.90); lamp((-3.2,-5.2,4.6),(-.4,0,1.2),620,1.6,(1,.80,.62)); lamp((3.6,-4.6,2.6),(1.5,0,1.),200,1.5,(.72,.80,1)); lamp((-4.6,4.6,4.2),(-.8,0,1.3),1500,1.4,(1,.10,.05)); lamp((5.2,3.8,3.8),(1.2,0,1.4),1050,1.4,(.28,.50,1)); lamp((0,6.4,5.4),(0,1.5,1.8),1200,2.,(1,.20,.10)); 
    cam((.10,-9.0,1.10),(.10,0,1.80),40,w,h,spp,sys.argv[5],(.016,.0075,.0075),1.)
