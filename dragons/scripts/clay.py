"""clay.py <npz> <out.png> <w> <h> <samples> <az,el,dist,x,y,z,lens ...>  quick look at a skin"""
import sys, math, bpy, numpy as np
from mathutils import Vector
npz, out, w, h, sp = sys.argv[1:6]; views = [list(map(float, a.split(','))) for a in sys.argv[6:]]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; z = np.load(npz); V, Q = z['V'], z['Q']
me = bpy.data.meshes.new('d'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0,Q.size,4,dtype=np.int32)); me.update(); me.shade_smooth(); o = bpy.data.objects.new('d', me); s.collection.objects.link(o)
m = bpy.data.materials.new('c'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.36,.33,.31,1); b.inputs['Roughness'].default_value = .42; me.materials.append(m)
wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.10,.12,.16,1)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; L = []
for p, e, col, sz in (((-5,-6,7),1500,(1,.93,.85),3),((6,2,5),900,(.6,.75,1),3),((-3,7,6),900,(1,.7,.5),2)):
    l = bpy.data.lights.new('l','AREA'); l.energy = e; l.color = col; l.size = sz; lo = bpy.data.objects.new('l', l); s.collection.objects.link(lo); L.append((lo, Vector(p)))
r = s.render; r.engine = 'CYCLES'; s.cycles.samples = int(sp); s.cycles.use_denoising = True; s.cycles.max_bounces = 3; r.resolution_x = int(w); r.resolution_y = int(h); r.use_persistent_data = True; s.view_settings.view_transform = 'Khronos PBR Neutral'
for i, (az, el, di, x, y, zz, lens) in enumerate(views):
    a, e = math.radians(az), math.radians(el); T = Vector((x,y,zz)); D = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); c.location = T+D*di; c.rotation_euler = (-D).to_track_quat('-Z','Y').to_euler(); c.data.lens = lens
    k = di/11*50/lens*1.0
    for lo, p in L: q = p.copy(); q.rotate(__import__('mathutils').Euler((0,0,a))); lo.location = T+q*max(k,.25); lo.rotation_euler = (T-lo.location).to_track_quat('-Z','Y').to_euler(); lo.data.size = 3*max(k,.25); lo.scale = (1,1,1); lo.data['e0'] = lo.data.get('e0', lo.data.energy); lo.data.energy = lo.data['e0']*max(k,.25)**2
    r.filepath = f'{out}_{i}.png'; bpy.ops.render.render(write_still=True)
