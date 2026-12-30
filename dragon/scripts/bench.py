"""Time render settings.  usage: bench.py <tag> <samples> <light:0/1> <prefilter> <frames>"""
import sys, time, bpy
tag, sp, light, pre, fr = sys.argv[-5:]
bpy.ops.wm.open_mainfile(filepath='build/fire.blend'); s = bpy.context.scene; r = s.render; c = s.cycles
if tag == 'info': print({k: getattr(c, k) for k in ('samples','max_bounces','diffuse_bounces','glossy_bounces','transmission_bounces','denoising_prefilter','denoising_quality','use_adaptive_sampling','adaptive_threshold','use_light_tree','caustics_reflective')}, 'motion blur', r.use_motion_blur); sys.exit()
r.resolution_x, r.resolution_y = 720, 1280; c.samples = int(sp); r.threads_mode = 'FIXED'; r.threads = 2; r.use_persistent_data = True; c.denoising_prefilter = pre
if light == '1': c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.denoising_quality = 'BALANCED'
i = r.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'; i.exr_codec = 'ZIP'
T = []
for f in map(int, fr.split(',')):
    t = time.time(); s.frame_set(f); a = time.time()-t; r.filepath = f'build/bench/{tag}_{f:04d}.exr'; bpy.ops.render.render(write_still=True); T.append(time.time()-t)
print(f'RESULT {tag:10s} first {T[0]:.1f}s, then', ' '.join(f'{x:.1f}' for x in T[1:]), f's per frame on 2 cores (pose {a:.2f}s) -> {sum(T[1:])/len(T[1:])/2:.1f}s per frame for the whole computer')
