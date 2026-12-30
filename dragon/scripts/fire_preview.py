"""usage: fire_preview.py <blend> <out prefix> <width> <samples> <threads> <frame,frame,...>"""
import sys, bpy
blend, out, w, sp, th, fr = sys.argv[-6:]
bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; r = s.render
r.resolution_x = int(w); r.resolution_y = int(int(w)*16/9); s.cycles.samples = int(sp); r.threads_mode = 'FIXED'; r.threads = int(th); r.use_persistent_data = True
for f in fr.split(','): s.frame_set(int(f)); r.filepath = f'{out}{int(f):04d}.png'; bpy.ops.render.render(write_still=True); print('frame', f, flush=True)
