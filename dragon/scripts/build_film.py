"""Film the dragon being put together inside the Blender window.  args: <blend> <out dir> <framebuffer dir> <frames a,b,c | start:step>"""
import bpy, sys, os, math, mmap, time, numpy as np
from mathutils import Euler, Vector, Matrix
from PIL import Image
from scipy.interpolate import PchipInterpolator as Pchip
sys.path.insert(0, '/home/user/blender-on-claude-computer/dragon/scripts'); import params as P
BLEND, OUT, FB, FR = sys.argv[-4:]; FPS = 24; GROW = 7.1
T_COL, T_STU, T_END = 12.4, 14.0, 15.7
frames = range(int(FR.split(':')[0]), int(T_END*FPS), int(FR.split(':')[1])) if ':' in FR else range(int(FR.split('-')[0]), int(FR.split('-')[1])+1) if '-' in FR else [int(x) for x in FR.split(',')]
p = bpy.context.preferences; p.view.show_splash = False; p.view.ui_scale = 1.45; p.view.show_developer_ui = False; p.view.show_tooltips = False; p.system.viewport_aa = '8'
W = lambda: bpy.context.window_manager.windows[0]
def areas(t): return [a for a in W().screen.areas if a.type == t]
def ov(a): return bpy.context.temp_override(window=W(), screen=W().screen, area=a, region=next(r for r in a.regions if r.type == 'WINDOW'))
def layout():
    for t in ('OUTLINER','DOPESHEET_EDITOR','PROPERTIES'):
        with ov(areas(t)[0]): bpy.ops.screen.area_close()
        yield .3
    with ov(areas('VIEW_3D')[0]): bpy.ops.screen.area_split(direction='HORIZONTAL', factor=.21)
    yield .3
    low = min(W().screen.areas, key=lambda a: a.y); low.type = 'OUTLINER'; yield .3
    with ov(low): bpy.ops.screen.area_split(direction='VERTICAL', factor=.5)
    yield .3
    max(areas('OUTLINER'), key=lambda a: a.x).type = 'PROPERTIES'; yield .5
WARM = set()
def shot():
    with open(f'{FB}/Xvfb_screen0','rb') as fh: b = fh.read()
    h = np.frombuffer(b, '>u4', 25); w, hh, bpl, nc = int(h[4]), int(h[5]), int(h[12]), int(h[19]); off = int(h[0])+nc*12
    a = np.frombuffer(b, np.uint8, bpl*hh, off).reshape(hh, bpl)[:, :w*4].reshape(hh, w, 4)[..., 2::-1]
    return np.ascontiguousarray(a)
def grab(path): Image.fromarray(shot()).save(path, compress_level=1)
smooth = lambda u: (lambda c: c*c*(3-2*c))(min(max(u,0.),1.))
def pop(u, c=1.9): u = min(max(u,0.),1.); return max(1+(c+1)*(u-1)**3+c*(u-1)**2, 0.) if u > 0 else 0.
class Part:
    """object whose pieces (loose islands) grow out of their own base point"""
    def __init__(s, o, t0, dur, stagger=0., base=16, size=None):
        s.o, s.t0, s.dur, s.st = o, t0, dur, stagger; n = len(o.data.vertices); V = np.empty(n*3, np.float32); o.data.vertices.foreach_get('co', V); s.V = V.reshape(-1,3)
        k = size or n; s.id = np.arange(n)//k; m = s.id.max()+1; s.n = m
        s.B = np.array([s.V[s.id == i][:base].mean(0) if isinstance(base, int) else np.asarray(base, np.float32) for i in range(m)], np.float32); s.last = None
    def set(s, t):
        g = np.array([pop((t-s.t0-i*s.st)/s.dur) for i in range(s.n)], np.float32)[s.id][:,None]; b = s.B[s.id]; v = b+(s.V-b)*np.maximum(g,1e-3)
        s.o.data.vertices.foreach_set('co', v.ravel()); s.o.data.update()
    end = property(lambda s: s.t0+s.dur+s.st*(s.n-1))
def prepare():
    g = globals(); D = bpy.data.objects; g['D'] = D; sc = bpy.context.scene
    for o in list(D):
        if o.animation_data: o.animation_data_clear()
    D['Dragon_Root'].rotation_euler = (0,0,0); [setattr(D[f'Wing_Pivot_{k}'],'rotation_euler',(0,0,0)) for k in 'LR']; bpy.context.view_layer.update()
    for o in list(D):                      # flat list, so every new part shows up in the outliner
        if o.parent and o.parent.name in ('Dragon_Root','Head_Ctrl'): m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
    for n in ('Dragon_Root','Head_Ctrl'): D.remove(D[n])
    for m in [o.modifiers for o in D if o.type == 'MESH']:
        for q in m:
            if q.type == 'SUBSURF': q.levels = 1
    tw = lambda q: P.head_to_world(np.array(q)); ns = len(D['Spikes'].data.vertices)//19; nc = len(D['Claws'].data.vertices)//14; print('spike verts', len(D['Spikes'].data.vertices)/19, 'claw verts', len(D['Claws'].data.vertices)/14)
    g['PARTS'] = [Part(D['Brow_L'],8.05,.28,base=9999), Part(D['Brow_R'],8.15,.28,base=9999), Part(D['Tongue'],8.35,.3,base=tw((0,-.28,-.33))), Part(D['Fang_L'],8.55,.25), Part(D['Fang_R'],8.65,.25),
        Part(D['Horn_L'],8.85,.45,base=28), Part(D['Horn_R'],9.0,.45,base=28), Part(D['Claws'],9.35,.22,.030,size=nc), Part(D['Spikes'],10.0,.26,.045,base=20,size=ns), Part(D['Tail_Spade'],10.85,.35,base=P.TAIL[-1,:3])]
    g['EYES'] = [(D['Eye_L'],7.65), (D['Eye_R'],7.80)]; g['T_WING'] = 11.15
    g['WINGS'] = {k: [D[f'Wing_{k}'], D[f'Wing_Bones_{k}'], D[f'Wing_Claw_{k}'], D[f'Wing_Pivot_{k}']] for k in 'LR'}; g['BODY'] = D['Dragon_Body']; g['SKIN'] = BODY.data
    g['CD'], g['CS'] = bpy.data.collections['Dragon'], bpy.data.collections['Studio']; g['STUDIO'] = list(CS.objects)
    g['LIGHTS'] = [(D[n], D[n].data.energy, t) for n, t in (('Key',14.20),('Fill',14.45),('Rim_L',14.70),('Rim_R',14.85),('Backdrop_Glow',15.05))]
    # paint that rises up over grey clay
    g['SWEEP'] = []
    for m in {s.material for o in CD.objects for s in o.material_slots if s.material}:
        t = m.node_tree; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output); src = out.inputs[0].links[0].from_socket; new = t.nodes.new
        clay = new('ShaderNodeBsdfPrincipled'); clay.inputs['Base Color'].default_value = (.62,.565,.53,1); clay.inputs['Roughness'].default_value = .55
        geo, sep, val, sub, mr, mix = new('ShaderNodeNewGeometry'), new('ShaderNodeSeparateXYZ'), new('ShaderNodeValue'), new('ShaderNodeMath'), new('ShaderNodeMapRange'), new('ShaderNodeMixShader')
        t.links.new(geo.outputs['Position'], sep.inputs[0]); sub.operation = 'SUBTRACT'; t.links.new(val.outputs[0], sub.inputs[0]); t.links.new(sep.outputs['Z'], sub.inputs[1])
        mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .035; t.links.new(sub.outputs[0], mr.inputs[0]); t.links.new(mr.outputs[0], mix.inputs[0]); t.links.new(clay.outputs[0], mix.inputs[1]); t.links.new(src, mix.inputs[2])
        # bright edge where the paint is arriving
        em, add, bell = new('ShaderNodeEmission'), new('ShaderNodeAddShader'), new('ShaderNodeMapRange'); em.inputs[0].default_value = (.55,1,.85,1); ab = new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
        t.links.new(sub.outputs[0], ab.inputs[0]); t.links.new(ab.outputs[0], bell.inputs[0]); bell.inputs[1].default_value = 0; bell.inputs[2].default_value = .030; bell.inputs[3].default_value = 1.6; bell.inputs[4].default_value = 0
        t.links.new(bell.outputs[0], em.inputs[1]); t.links.new(mix.outputs[0], add.inputs[0]); t.links.new(em.outputs[0], add.inputs[1]); t.links.new(add.outputs[0], out.inputs[0]); SWEEP.append(val.outputs[0])
    e = sc.eevee; e.use_gtao = True; e.gtao_distance = .35; e.use_soft_shadows = True; e.taa_samples = 32; sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.exposure = -.12
    K = np.array([  # t, azimuth, elevation, distance, target x, z
        (0,34,14,5.0,0,.62),(1.2,26,11,5.4,0,.85),(2.6,10,8,6.0,0,1.02),(4.4,24,7,6.7,.06,1.03),(5.6,-6,5,6.2,0,1.10),(6.6,-14,5,5.9,0,1.12),(7.6,2,4,5.0,0,1.30),(8.8,14,5,5.3,0,1.28),(9.6,26,8,6.5,.04,1.12),
        (10.35,150,14,6.9,.08,1.10),(11.1,196,12,7.2,.05,1.12),(12.2,340,7,6.7,.05,1.15),(13.9,374,5,6.4,.05,1.16),(15.7,382,5,6.1,.05,1.17)])
    g['CAM'] = Pchip(K[:,0], K[:,1:])
def link(c, o, on):
    has = o.name in c.objects
    if on and not has: c.objects.link(o)
    if not on and has: c.objects.unlink(o)
def warm(f):
    """load every colour before the window first draws in this mode"""
    m = 'S' if f/FPS < T_COL else 'M' if f/FPS < T_STU else 'R'
    if m == 'S' or m in WARM: return
    t0 = time.time(); WARM.add(m); state(f, False); sc = bpy.context.scene; sc.render.resolution_x = sc.render.resolution_y = 64
    with ov(areas('VIEW_3D')[0]): bpy.ops.render.opengl(view_context=True, write_still=False)
    print('colours loaded', m, round(time.time()-t0,1), flush=True)
def state(f, draw=True):
    if draw: warm(f)
    t = f/FPS; sc = bpy.context.scene; new = []
    # body: a fresh clay mesh per frame, then the finished skin
    old = BODY.data; gi = min(f, int(round(GROW*FPS)))
    if t < T_COL:
        z = np.load(f'/home/user/blender-on-claude-computer/dragon/build/grow/g{gi:04d}.npz'); V, Q, N = z['V'], z['Q'], z['N']; me = bpy.data.meshes.new('Dragon_Body')
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0,Q.size,4,dtype=np.int32)); me.update(); me.shade_smooth()
        BODY.data = me
    else: BODY.data = SKIN
    if old is not SKIN and old is not BODY.data: bpy.data.meshes.remove(old)
    def add(o, t0, t1):
        on = t >= t0; link(CD, o, on)
        if on and t < t1+.12: new.append(o)
    for o, t0 in EYES: add(o, t0, t0+.3); s = max(pop((t-t0)/.32, 2.6), .001); o.scale = (s,)*3
    for q in PARTS: add(q.o, q.t0, q.end); q.set(t)
    for k, sx in (('L',1),('R',-1)):
        *os_, pv = WINGS[k]; u = (t-T_WING-(.08 if k == 'R' else 0))/.95
        for o in os_: add(o, T_WING, T_WING+1.0)
        link(CD, pv, t >= T_WING); s = .12+.88*pop(min(max(u,0)*1.25,1), 1.3); pv.scale = (s,)*3; pv.rotation_euler = (0, 0, sx*math.radians(80*(1-pop(u, 2.2)))); pv.hide_set(True) if t >= T_WING else None
    st = t >= T_STU
    if st != (CS.name in sc.collection.children): (sc.collection.children.link if st else sc.collection.children.unlink)(CS)
    if st:
        for o in STUDIO: o.hide_set(o.type == 'CAMERA')
        for o, e, t0 in LIGHTS: o.data.energy = max(e*.92*min(pop((t-t0)/.22, 1.2), 1.15), .001)
        sc.world.node_tree.nodes['Background'].inputs[1].default_value = .10+.35*smooth((t-14.1)/.9)
    for v in SWEEP: v.default_value = -.1+2.75*smooth((t-T_COL-.10)/1.4)
    vl = bpy.context.view_layer; vl.update(); [o.select_set(False) for o in vl.objects]
    if t < GROW: act = BODY
    elif new: act = new[-1]; [o.select_set(True) for o in new] if t < T_COL else None
    else: act = BODY
    vl.objects.active = act
    a = areas('VIEW_3D')[0]; sp = a.spaces.active; r = sp.region_3d; sh = sp.shading; ovl = sp.overlay
    sh.type = 'SOLID' if t < T_COL else 'MATERIAL' if t < T_STU else 'RENDERED'
    if sh.type == 'SOLID': sh.light = 'MATCAP'; sh.studio_light = 'clay_studio.exr'; sh.color_type = 'SINGLE'; sh.single_color = (.86,.80,.76); sh.show_cavity = True; sh.cavity_type = 'BOTH'
    if sh.type == 'MATERIAL': sh.use_scene_lights = False; sh.use_scene_world = False; sh.studiolight_background_alpha = 0.; sh.studio_light = 'studio.exr'; sh.studiolight_intensity = 1.1
    if sh.type == 'RENDERED': sh.use_scene_lights_render = True; sh.use_scene_world_render = True
    w = min(max(1-abs(t-7.32)/.30, 0), 1); ovl.show_wireframes = w > .02; ovl.wireframe_threshold = 1.; ovl.wireframe_opacity = w*.55; ovl.show_floor = ovl.show_axis_x = ovl.show_axis_y = t < T_STU; ovl.show_relationship_lines = False; ovl.show_extras = False; ovl.show_cursor = False; ovl.show_object_origins = False
    az, el, di, tx, tz = CAM(t); di *= .61; sp.lens = 62; r.view_perspective = 'PERSP'; r.view_location = (tx, 0, tz); r.view_distance = di; r.view_rotation = Euler((math.radians(90-el), 0, math.radians(az))).to_quaternion()
    for q in areas('PROPERTIES'):
        try: q.spaces.active.context = 'MATERIAL' if T_COL <= t < T_STU else 'OBJECT'
        except TypeError: pass
    vl.update()
    if not draw: return
    [x.tag_redraw() for x in W().screen.areas]
    with bpy.context.temp_override(window=W()): bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=5 if t < T_COL else 5 if t < T_STU else 6)
def run():
    bpy.ops.wm.open_mainfile(filepath=BLEND, load_ui=False); yield 1
    yield from layout()
    sp = areas('VIEW_3D')[0].spaces.active; sp.show_region_tool_header = False; prepare(); W().cursor_warp(1079, 0); W().cursor_set('NONE'); yield .5
    if frames[0] >= 0: state(frames[0]); yield 1.5
    for f in frames:
        o = f'{OUT}/b{f:04d}.png'
        if os.path.exists(o): continue
        t0 = time.time(); state(f)
        if f >= T_COL*FPS:
            for _ in range(60):            # the 'Compiling Shaders' line must be gone
                if (shot()[142:168, 97:420].min(2) > 222).sum() < 25: break
                yield 1.5; state(f)
            else: print('WARN still loading', f, flush=True)
        grab(o); print('F', f, round(time.time()-t0,2), flush=True); yield .001
    print('ALL DONE', flush=True)
g_ = run()
def tick():
    try: return next(g_)
    except StopIteration: pass
    except Exception:
        import traceback; traceback.print_exc()
    sys.stdout.flush(); os._exit(0)
bpy.app.timers.register(tick, first_interval=2, persistent=True)
