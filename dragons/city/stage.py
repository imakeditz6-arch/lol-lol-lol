"""kit meshes -> Blender objects, materials, sky, camera, render"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from kit import lin
HERE='/home/user/blender-on-claude-computer/dragons/city/'
class G:
    def __init__(s,mat): mat.use_nodes=True; s.t=mat.node_tree; s.t.nodes.clear()
    def n(s,k,**a):
        q=s.t.nodes.new(k)
        for i,v in a.items(): setattr(q,i,v)
        return q
    def l(s,a,b): s.t.links.new(a,b)
    def m(s,op,a,b=None,clamp=False):
        q=s.n('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: s.l(v,q.inputs[i])
        return q.outputs[0]
def material(name,night,haze):
    M=bpy.data.materials.new(name); g=G(M); at=g.n('ShaderNodeAttribute',attribute_name='col'); b=g.n('ShaderNodeBsdfPrincipled'); I=b.inputs; pos=g.n('ShaderNodeNewGeometry').outputs['Position']; col=at.outputs['Color']
    if name in 'pa':                                                                         # plastic with a very faint unevenness
        nz=g.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.09 if name=='p' else .06; nz.inputs['Detail'].default_value=4; g.l(pos,nz.inputs['Vector']); f=g.m('ADD',g.m('MULTIPLY',nz.outputs[0],.22 if name=='p' else .5),.89 if name=='p' else .75); mx=g.n('ShaderNodeVectorMath',operation='SCALE'); g.l(col,mx.inputs[0]); g.l(f,mx.inputs['Scale']); g.l(mx.outputs[0],I['Base Color']); I['Roughness'].default_value=.36 if name=='p' else .72; I['Specular IOR Level'].default_value=.5
    elif name=='c': g.l(col,I['Base Color']); I['Roughness'].default_value=.9; I['Emission Color'].default_value=(.75,.87,1,1); I['Emission Strength'].default_value=.0 if night else .30
    elif name=='g': g.l(col,I['Base Color']); I['Roughness'].default_value=.07; I['Specular IOR Level'].default_value=1.; I['Emission Color'].default_value=(*lin('#FFC46B'),1); g.l(g.m('MULTIPLY',at.outputs['Alpha'],2.6 if night else .10),I['Emission Strength'])
    elif name=='m': g.l(col,I['Base Color']); I['Metallic'].default_value=.85; I['Roughness'].default_value=.26
    elif name=='n': g.l(col,I['Base Color']); g.l(col,I['Emission Color']); I['Roughness'].default_value=.4; g.l(g.m('ADD',g.m('MULTIPLY',at.outputs['Alpha'],7. if night else 1.0),3.2 if night else .55),I['Emission Strength'])
    elif name=='w':
        nz=g.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.55; nz.inputs['Detail'].default_value=3; g.l(pos,nz.inputs['Vector']); bp=g.n('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; g.l(nz.outputs[0],bp.inputs['Height']); g.l(bp.outputs[0],I['Normal']); g.l(col,I['Base Color']); I['Roughness'].default_value=.06; I['Specular IOR Level'].default_value=.9
    cd=g.n('ShaderNodeCameraData'); lp=g.n('ShaderNodeLightPath'); d=g.m('MAXIMUM',g.m('SUBTRACT',cd.outputs['View Distance'],haze[1]),0.); f=g.m('MULTIPLY',g.m('SUBTRACT',1.,g.m('EXPONENT',g.m('DIVIDE',d,-haze[2]))),lp.outputs['Is Camera Ray']); f=g.m('MULTIPLY',f,.55) if name=='c' else f
    e=g.n('ShaderNodeEmission'); e.inputs[0].default_value=(*haze[0],1); mx=g.n('ShaderNodeMixShader'); g.l(f,mx.inputs[0]); g.l(b.outputs[0],mx.inputs[1]); g.l(e.outputs[0],mx.inputs[2]); o=g.n('ShaderNodeOutputMaterial'); g.l(mx.outputs[0],o.inputs[0]); return M
def build(K,night=False,haze=((.55,.76,1.),260.,2600.),sun=(-38,46),sky=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; MT={k:material(k,night,haze) for k in 'pagmnwc'}
    for m,(V,N,C,L,S) in K.meshes().items():
        me=bpy.data.meshes.new(m); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype(np.int32)); me.polygons.add(len(S)); me.polygons.foreach_set('loop_start',S.astype(np.int32)); me.update(calc_edges=True)
        me.attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',C.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(S),bool)); me.normals_split_custom_set_from_vertices(N.astype(np.float32)); me.materials.append(MT[m]); sc.collection.objects.link(bpy.data.objects.new(m,me)); print(m,len(V),len(S),flush=True)
    FN={n:bpy.data.fonts.load(HERE+f'fonts/{n}.ttf') for n in ('LuckiestGuy','Fredoka-Bold')}; tm={}
    for t,p,Rm,size,c,m,font,w,d in K.texts:
        m=m if night else 'p'; k=(m,c)
        if k not in tm:
            M=MT[m].copy(); tm[k]=M
            for q in list(M.node_tree.nodes):
                if q.type=='ATTRIBUTE':
                    v=M.node_tree.nodes.new('ShaderNodeRGB'); v.outputs[0].default_value=(*c,1); a=M.node_tree.nodes.new('ShaderNodeValue'); a.outputs[0].default_value=.6
                    for l in list(M.node_tree.links):
                        if l.from_node==q: M.node_tree.links.new((v if l.from_socket.name=='Color' else a).outputs[0],l.to_socket)
        cu=bpy.data.curves.new('t','FONT'); cu.body=t; cu.font=FN[font]; cu.size=size; cu.extrude=d/2; cu.space_character=1.10; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.bevel_depth=min(.04,size*.012) if d>.1 else 0; cu.materials.append(tm[k]); o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); bpy.context.view_layer.update(); s=1.
        if w and o.dimensions.x>w: s=w/o.dimensions.x
        o.matrix_world=Matrix.Translation(Vector(p))@Matrix(Rm.tolist()).to_4x4()@Matrix.Diagonal((s,max(s,.8) if w else s,1,1))
    w=bpy.data.worlds.new('w'); sc.world=w; g=G(w); tc=g.n('ShaderNodeTexCoord'); sp=g.n('ShaderNodeSeparateXYZ'); g.l(tc.outputs['Generated'],sp.inputs[0]); r=g.n('ShaderNodeValToRGB'); g.l(sp.outputs[2],r.inputs[0]); sky=sky or ((0.,haze[0]),(.10,lin('#A9DCFF')),(.32,lin('#4FB0FF')),(.8,lin('#1B74E8'))); e=r.color_ramp.elements
    while len(e)<len(sky): e.new(.5)
    for q,(p,c) in zip(e,sky): q.position=p; q.color=(*c,1)
    bg=g.n('ShaderNodeBackground'); g.l(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.; o=g.n('ShaderNodeOutputWorld'); g.l(bg.outputs[0],o.inputs[0])
    if sun:
        l=bpy.data.lights.new('sun','SUN'); l.energy=4.6 if not night else .35; l.angle=math.radians(1.1); l.color=(1,.90,.74) if not night else (.55,.68,1.); o=bpy.data.objects.new('sun',l); a,h=map(math.radians,sun); dv=Vector((math.sin(a)*math.cos(h),-math.cos(a)*math.cos(h),math.sin(h))); o.rotation_euler=dv.to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
    if night:
        for k,p,pw,c,rd in K.lights: l=bpy.data.lights.new('l','SPOT'); l.energy=5200*pw; l.color=c; l.shadow_soft_size=rd; l.spot_size=math.radians(140); l.spot_blend=.6; o=bpy.data.objects.new('l',l); o.location=p; sc.collection.objects.link(o)
    return sc
def camera(sc,eye,tgt,fov,roll=0): c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; o.location=eye; o.rotation_euler=(Vector(tgt)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(fov); c.clip_end=20000; return o
def render(sc,path,w,h,spp,exposure=0.,look=None,threads=4):
    r=sc.render; r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=3; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False; r.threads_mode='FIXED'; r.threads=threads
    sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=exposure; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.filepath=path; bpy.ops.render.render(write_still=True)
