"""zoomed check: region.py <blend> <out prefix> <samples> <threads> name:x0,y0,x1,y1 ...   (pixels in the 2160x2700 picture, y down)"""
import sys, bpy
blend, out, sp, th = sys.argv[1:5]; bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; r = s.render
s.camera = bpy.data.objects['Cam_Hero']; r.resolution_x, r.resolution_y = 2160, 2700; r.use_border = r.use_crop_to_border = True
s.cycles.samples = int(sp); r.threads_mode = 'FIXED'; r.threads = int(th); r.use_persistent_data = True
for a in sys.argv[5:]:
    n, b = a.split(':'); x0, y0, x1, y1 = map(int, b.split(','))
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0/2160, x1/2160, 1-y1/2700, 1-y0/2700
    r.filepath = f'{out}{n}.png'; bpy.ops.render.render(write_still=True); print('done', n, flush=True)
