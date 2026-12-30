import bpy, sys, os, subprocess, math, numpy as np
from mathutils import Euler, Vector, Quaternion
S, OUT, only = sys.argv[-3:]
p = bpy.context.preferences; p.view.show_splash = False; p.view.ui_scale = 1.35; p.view.show_developer_ui = False
def win(): return bpy.context.window_manager.windows[0]
def areas(t): return [a for a in win().screen.areas if a.type == t]
def snap(name): subprocess.run(['import','-window','root',f'{OUT}/{name}.png']); print('SHOT', name, flush=True)
def view(shade, target=(0,.1,1.0), dist=5.2, az=22, el=8, wire=False, overlays=True, cam=False):
    for a in areas('VIEW_3D'):
        sp = a.spaces.active; r = sp.region_3d; sp.shading.type = shade; sp.overlay.show_wireframes = wire; sp.overlay.wireframe_threshold = 1.0; sp.overlay.show_overlays = overlays; sp.lens = 60; sp.overlay.show_extras = overlays; sp.overlay.show_relationship_lines = False
        if cam: r.view_perspective = 'CAMERA'
        else:
            r.view_perspective = 'PERSP'; r.view_location = Vector(target); r.view_distance = dist; r.view_rotation = Euler((math.radians(90-el), 0, math.radians(az))).to_quaternion()
        yield_sp.append(sp)
yield_sp = []
def activate(o, sel=True):
    for x in bpy.data.objects: x.select_set(False) if x.name in bpy.context.view_layer.objects else None
    bpy.context.view_layer.objects.active = o
    if sel: o.select_set(True)
def steps():
    bpy.ops.wm.open_mainfile(filepath=f'{S}/d40.blend', load_ui=False); yield 2
    print('OBJ', [(o.name, o.type) for o in bpy.data.objects], flush=True)
    D = bpy.data.objects; skin = max((o for o in D if o.type == 'MESH'), key=lambda o: len(o.data.vertices)); studio = [o for o in D if any(c.name == 'Studio' for c in o.users_collection)]
    parts = [o for o in D if o not in studio and o is not skin]
    bpy.context.scene.frame_set(1)
    def vis(l, on):
        for o in l: o.hide_set(not on)
    # 1 rough shape with its grid
    z = np.load('/home/user/blender-on-claude-computer/dragon/build/skin_lo.npz'); kv = [k for k in z.files if z[k].ndim == 2 and z[k].shape[1] == 3 and z[k].dtype.kind == 'f'][0]; kf = [k for k in z.files if z[k].ndim == 2 and z[k].shape[1] == 4][0]
    me = bpy.data.meshes.new('Rough_Shape'); me.from_pydata(z[kv].tolist(), [], z[kf].tolist()); me.shade_smooth(); ro = D.new('Rough_Shape', me); bpy.data.collections['Dragon'].objects.link(ro)
    vis(studio+parts+[skin], False); activate(ro, False); yield 1
    view('SOLID', wire=True, target=(0,0,1.25), dist=4.0); 
    for a in areas('VIEW_3D'): a.spaces.active.shading.light = 'STUDIO'
    if only in ('all','a'): yield 4; snap('1_rough_shape')
    D.remove(ro)
    # 2 smooth body
    vis([skin], True); activate(skin); 
    for a in areas('VIEW_3D'): a.spaces.active.shading.light = 'MATCAP'; a.spaces.active.shading.studio_light = 'basic_1.exr'
    view('SOLID')
    if only == 'all': yield 4; snap('2_smooth_body')
    # 3 all parts
    vis(parts, True); vis([o for o in parts if o.type == 'EMPTY'], False); activate(skin, False); view('SOLID', dist=6.2)
    if only == 'all': yield 4; snap('3_parts_added')
    if only in ('all','a'):
        # 4 colours: shading workspace with the skin material nodes
        activate(skin); win().workspace = bpy.data.workspaces['Shading']; yield 3
        view('MATERIAL', target=(0,.1,1.12), dist=9.0, overlays=False); yield 12
        for a in areas('NODE_EDITOR'):
            rg = next(r for r in a.regions if r.type == 'WINDOW')
            with bpy.context.temp_override(window=win(), area=a, region=rg): bpy.ops.node.view_all()
        yield 25; snap('4_painting_colours')
    if only == 'a': return
    # 5 studio and lights, live render
    win().workspace = bpy.data.workspaces['Layout']; yield 2
    vis(studio, True); bpy.context.scene.render.engine = 'CYCLES'; bpy.context.scene.cycles.preview_samples = 400; bpy.context.scene.camera = D['Cam_Hero']
    view('SOLID', target=(0,.3,1.3), dist=13, az=38, el=18); 
    if only == 'all': yield 4; snap('5_lights_and_camera')
    view('RENDERED', dist=6.2, overlays=False); yield 140; snap('6_final_look')
g = steps()
def tick():
    try: return next(g)
    except StopIteration: pass
    except Exception:
        import traceback; traceback.print_exc()
    sys.stdout.flush(); os._exit(0)
bpy.app.timers.register(tick, first_interval=3, persistent=True)
