"""usage: spin.py <blend> <out prefix> <width> <samples> <threads> <first> <step>   (renders every <step>th frame)"""
import sys, bpy
blend, out, w, sp, th, a, st = sys.argv[-7:]
bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; r = s.render; s.camera = bpy.data.objects['Cam_Spin']
r.resolution_x = int(w); r.resolution_y = int(int(w)*1.25); s.cycles.samples = int(sp); r.threads_mode = 'FIXED'; r.threads = int(th); r.use_persistent_data = True
for f in range(int(a), s.frame_end+1, int(st)):
    s.frame_set(f); r.filepath = f'{out}{f:04d}.png'; bpy.ops.render.render(write_still=True); print('frame', f, flush=True)
