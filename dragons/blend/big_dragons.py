"""blender -b --python big_dragons.py -- <1|2> : ../build/blend/d<n>.npz -> ../../monsters/black_dragon.blend, white_dragon.blend with a skeleton, poses, materials, lights and camera"""
import sys, os, types; sys.path[:0]=['/home/user/bl40py',os.path.dirname(os.path.abspath(__file__))]
import bpy, numpy as np, common; from mathutils import Matrix, Vector
sys.path.insert(0,common.HERE+'scripts'); n=int(sys.argv[sys.argv.index('--')+1]); TITLE={1:'Black Dragon',2:'White Dragon'}[n]; Z=dict(np.load(f'{common.HERE}build/blend/d{n}.npz')); names=[str(b) for b in Z['names']]; nb=len(names)
sys.modules['dp']=types.SimpleNamespace(SPINE=Z['SPINE'],VAR=n)
import dscene
def mesh(name,V,F,mat,attrs,coll):                                         # same as dscene.mesh, for Blender 4.0
    me=bpy.data.meshes.new(name); F=np.asarray(F,np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(); me.validate()
    for k,a in attrs.items(): a=np.asarray(a,np.float32); at=me.attributes.new(k,'FLOAT_VECTOR' if a.ndim==2 else 'FLOAT','POINT'); at.data.foreach_set('vector' if a.ndim==2 else 'value',a.ravel())
    me.materials.append(mat); o=bpy.data.objects.new(name,me); coll.objects.link(o); return o
dscene.mesh=mesh
bpy.ops.wm.read_homefile(use_factory_startup=True); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; [bpy.data.collections.remove(c) for c in list(bpy.data.collections)]
D=types.SimpleNamespace(d=Z,hv=n==1,var=n,fk=lambda p:None,wings=lambda:(Z['mV'],Z['bV']),mF=Z['mF'],mUV=Z['mUV'],bF=Z['bF'],bS=Z['bS']); A=dscene.Actor(D); s=bpy.context.scene; c=A.c; c.name=TITLE
wm=A.o['mem'].data; wm.attributes['uv'].name='wing_uv'                    # Blender 4.0 keeps the name 'uv' for itself
for nd in wm.materials[0].node_tree.nodes:
    if nd.type=='ATTRIBUTE' and nd.attribute_name=='uv': nd.attribute_name='wing_uv'
# eyes sit in the head
I={b:i for i,b in enumerate(names)}
for i,o in enumerate(A.eyes):
    f=Z['eye_f'][i]; u=Z['eye_u']; u=u-np.dot(u,f)*f; u/=np.linalg.norm(u); x=np.cross(u,f); R=np.stack([x,u,f],1); o.data.vertices.foreach_set('co',((R@A.eL.T).T+Z['eye_c'][i]).astype(np.float32).ravel()); o.data.update()
# skeleton
ad=bpy.data.armatures.new(f'{TITLE} skeleton'); arm=bpy.data.objects.new(ad.name,ad); c.objects.link(arm); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); eb=[]
for i,b in enumerate(names):
    e=ad.edit_bones.new(b); e.head=Z['head'][i]; e.tail=Z['tail'][i]; e.roll=0
    if Z['par'][i]>=0: e.parent=eb[Z['par'][i]]
    eb.append(e)
bpy.ops.object.mode_set(mode='OBJECT'); arm.show_in_front=True; ad.display_type='STICK'
def bind(o,ix,w):
    me=o.data; g=[o.vertex_groups.new(name=b) for b in names]; w=np.round(w,2)                    # rounded so that equal weights can be added together
    for k in range(ix.shape[1]):
        key=ix[:,k].astype(np.int64)*1000+np.round(w[:,k]*100).astype(np.int64); order=np.argsort(key,kind='stable'); u,st=np.unique(key[order],return_index=True); st=list(st)+[len(key)]
        for j,q in enumerate(u):
            if q%1000: g[q//1000].add(order[st[j]:st[j+1]].tolist(),(q%1000)/100,'ADD')
    used=set(np.unique(ix[w>0]).tolist()); [o.vertex_groups.remove(g[i]) for i in range(nb) if i not in used]
    m=o.modifiers.new('Skeleton','ARMATURE'); m.object=arm; o.parent=arm
for k in ('skin','horn','tooth','claw','tongue'): bind(A.o[k],Z[f'{k}_ix'],Z[f'{k}_w'])
bind(A.o['mem'],Z['mem_ix'],Z['mem_w']); bind(A.o['bone'],Z['bone_ix'],Z['bone_w'])
for o in A.eyes: k=len(o.data.vertices); bind(o,np.full((k,1),I['head']),np.ones((k,1)))
NM=dict(skin='Hide',horn='Horns',tooth='Teeth',claw='Claws',tongue='Tongue',mem='Wing skin',bone='Wing bones')
for k,o in A.o.items(): o.name=o.data.name=f'{TITLE} {NM[k]}'
for i,o in enumerate(A.eyes): o.name=o.data.name=f'{TITLE} Eye {"LR"[i]}'
# poses, 30 frames apart
order=[str(p) for p in Z['poses']]; rest=[Matrix(ad.bones[b].matrix_local) for b in names]; inv=[r.inverted() for r in rest]
for q,ps in enumerate(order):
    M=[Matrix(m.tolist()) for m in Z[f'M_{ps}']]; f=1+q*40
    for i,b in enumerate(names):
        P=M[i]@rest[i]; p=int(Z['par'][i]); L=inv[i]@P if p<0 else (inv[p]@rest[i]).inverted()@((M[p]@rest[p]).inverted()@P); pb=arm.pose.bones[b]; pb.rotation_mode='QUATERNION'; lo,ro,_=L.decompose()
        if q and pb.rotation_quaternion.dot(ro)<0: ro.negate()
        pb.location=lo; pb.rotation_quaternion=ro; pb.keyframe_insert('rotation_quaternion',frame=f)
        if p<0 or b[0] in 'fh': pb.keyframe_insert('location',frame=f)
    s.timeline_markers.new(ps,frame=f)
arm.animation_data.action.name='poses'; arm.animation_data.action.use_fake_user=True; s.frame_start=1; s.frame_end=1+40*(len(order)-1)
# do the bones give the same shape as the original dragon?
dg=bpy.context.evaluated_depsgraph_get(); err=[]
for q,ps in enumerate(order):
    s.frame_set(1+q*40)
    for k in ('skin','mem','bone'): me=A.o[k].evaluated_get(dg).to_mesh(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); e=np.linalg.norm(v.reshape(-1,3)[::37]-Z[f'true_{ps}_{k}'],axis=1); err.append(f'{ps}/{k} mid {np.median(e):.3f} max {e.max():.2f}'); A.o[k].evaluated_get(dg).to_mesh_clear()
show='threat' if n==1 else 'prowl'; s.frame_set(1+order.index(show)*40); dg.update(); P=[]
for o in list(A.o.values())+A.eyes: me=o.evaluated_get(dg).to_mesh(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); P.append(v.reshape(-1,3).copy())
P=np.concatenate(P); lo,hi=P.min(0),P.max(0); A.heat(.55 if n==1 else .40)
common.studio(lo.tolist(),hi.tolist(),front=(-.62,-1,.12) if n==1 else (.72,-1,.12),lens=45,warm=(1,.45,.16) if n==1 else (.62,.82,1),cool=(.55,.70,1),power=1.3 if n==1 else .8)
for o in bpy.data.objects: o.select_set(False)
bpy.context.view_layer.objects.active=arm; arm.select_set(True)
common.view(f"{TITLE}\n\nReady poses on the timeline (30 frames a second):\n  "+"\n  ".join(f'{ps}: frame {1+q*40}' for q,ps in enumerate(order))+"\n\nTo pose it yourself: click the skeleton, press Ctrl+Tab for Pose Mode, then R to turn a bone.\nThe wings have four fingers with three bones each.\nThroat glow: Shading tab, material of the hide, the node called HEAT (0 is off, 1 is full).\nThe skin is very detailed, so choose Solid view if your computer is slow.\n",0)
fn={1:'black_dragon',2:'white_dragon'}[n]; common.save(f'{common.HERE}../monsters/{fn}.blend'); print('INFO',fn,nb,'bones',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),'faces','size',np.round(hi-lo,1)); print('INFO','; '.join(err))
