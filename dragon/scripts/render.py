"""usage: render.py <blend> <out prefix> <width> <samples> <threads> <view,view,...>
view = camera name (Hero, Front, Face) with an optional turn in degrees, e.g. Front90 = right side"""
import sys, time, re, math, bpy
blend, out, w, sp, th, views = sys.argv[-6:]
bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; r = s.render; root = bpy.data.objects['Dragon_Root']; root.animation_data_clear()
r.resolution_x = int(w); r.resolution_y = int(int(w)*1.25); r.resolution_percentage = 100
s.cycles.samples = int(sp); r.threads_mode = 'FIXED'; r.threads = int(th); r.use_persistent_data = True
for v in views.split(','):
    t = time.time(); c, a = re.match(r'([A-Za-z]+)(-?\d*)$', v).groups()
    root.rotation_euler.z = -math.radians(float(a or 0)); s.camera = bpy.data.objects['Cam_'+c]
    r.filepath = f'{out}{v}.png'; bpy.ops.render.render(write_still=True); print('done', v, round(time.time()-t,1), 's', flush=True)
