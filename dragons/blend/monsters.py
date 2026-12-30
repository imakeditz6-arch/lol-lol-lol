"""blender -b --python monsters.py -- <name> : ../creatures/out/<name>.glb -> ../../monsters/<name>.blend with skeleton, moves, textures, lights and camera"""
import sys, os; sys.path[:0]=['/home/user/bl40py',os.path.dirname(os.path.abspath(__file__))]
import bpy, common
from mathutils import Vector
n=sys.argv[sys.argv.index('--')+1]; TITLE=dict(gaunt='The Gaunt',ripjaw='Ripjaw',widow='Bonewidow',gorgeworm='Gorgeworm',drowner='The Drowner')[n]
bpy.ops.wm.read_homefile(use_factory_startup=True); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; [bpy.data.collections.remove(c) for c in list(bpy.data.collections)]
bpy.context.scene.render.fps=30; bpy.ops.import_scene.gltf(filepath=f'{common.HERE}creatures/out/{n}.glb',bone_heuristic='TEMPERANCE'); s=bpy.context.scene
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; body=[o for o in bpy.data.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)][0]
for b in arm.pose.bones: b.custom_shape=None
for o in list(bpy.data.objects):
    if o.type=='MESH' and o is not body: bpy.data.objects.remove(o,do_unlink=True)                # the importer's helper shape
c=bpy.data.collections.new(TITLE); s.collection.children.link(c)
for o in (arm,body):
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o)
for q in list(bpy.data.collections):
    if not q.objects and not q.children and q is not c: bpy.data.collections.remove(q)
arm.name=arm.data.name=f'{TITLE} skeleton'; body.name=body.data.name=TITLE; arm.show_in_front=True; arm.data.display_type='STICK'
for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
if body.animation_data: body.animation_data_clear()
A={}
for a in bpy.data.actions: k=a.name.split('_')[0].split('.')[0]; a.name=k; a.use_fake_user=True; A[k]=a
for m in body.data.materials: m.name=f'{TITLE} {m.name}'
s.render.fps=30; idle=A['idle']; arm.animation_data.action=idle; s.frame_start=0; s.frame_end=int(idle.frame_range[1]); s.frame_set(0); dg=bpy.context.evaluated_depsgraph_get(); me=body.evaluated_get(dg).to_mesh(); P=[body.matrix_world@v.co for v in me.vertices]
lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]
common.studio(lo,hi,front=dict(gorgeworm=(.9,-1,.35),widow=(.7,-1,.55)).get(n,(.62,-1,.2))); bpy.context.view_layer.objects.active=arm; arm.select_set(True)
moves=[f'{k}: frames 0 to {int(a.frame_range[1])}' for k,a in A.items()]
common.view(f"{TITLE}\n\nMoves, 30 frames a second:\n  "+"\n  ".join(moves)+"\n\nTo change the move: click the skeleton, open the Dope Sheet, switch it to Action Editor and pick a move from the list.\nTo pose it yourself: click the skeleton, press Ctrl+Tab for Pose Mode, then R to turn a bone.\n",0)
common.save(f'{common.HERE}../monsters/{n}.blend'); print('INFO',n,len(arm.data.bones),'bones',len(body.data.polygons),'faces',moves,'size',[round(b-a,2) for a,b in zip(lo,hi)])
