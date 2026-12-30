"""Render dragon frames as linear EXR with depth.  usage: fire_render.py <blend> <out prefix> <width> <samples> <threads> <frame,frame,... | start:step>"""
import sys, bpy
blend, out, w, sp, th, fr = sys.argv[-6:]
bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; r = s.render
r.resolution_x = int(w); r.resolution_y = int(int(w)*16/9); s.cycles.samples = int(sp); r.threads_mode = 'FIXED'; r.threads = int(th); r.use_persistent_data = True
i = r.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'; i.exr_codec = 'ZIP'
frames = range(int(fr.split(':')[0]), s.frame_end+1, int(fr.split(':')[1])) if ':' in fr else map(int, fr.split(','))
import os
for f in frames:
    if os.path.exists(f'{out}{f:04d}.exr'): continue
    s.frame_set(f); r.filepath = f'{out}{f:04d}.exr'; bpy.ops.render.render(write_still=True); print('frame', f, flush=True)
