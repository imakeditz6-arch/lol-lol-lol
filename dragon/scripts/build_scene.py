"""Assemble the dragon in Blender.  usage: build_scene.py <skin.npz> <out.blend>"""
import sys, math, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0])
import bpy, warnings
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import params as P
from sculpt import surface_nets
from params import norm, catmull, head_to_world
warnings.filterwarnings('ignore', category=DeprecationWarning)

skin_file, out_blend = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((x/12.92) if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c)+(a,)

COL = dict(main='#1BB89B', deep='#0B7E92', spot='#0E8A92', belly='#FFDC8C', groove='#F09A48', brow='#0A5A69', liner='#0A4B5C',
           coral='#FF6B4A', coral2='#FFA45C', mouth='#560D27', tongue='#FF6F86', ivory='#FFF0D2', horn='#F2A54A',
           blush='#FF5A74', bg='#8C82DE')

# ------------------------------------------------------------------ collections and helpers
def coll(name):
    c = bpy.data.collections.new(name); scene.collection.children.link(c); return c
C_D, C_S = coll('Dragon'), coll('Studio')
root = bpy.data.objects.new('Dragon_Root', None); root.empty_display_size = .4; C_D.objects.link(root)
headE = bpy.data.objects.new('Head_Ctrl', None); headE.empty_display_size = .25; C_D.objects.link(headE); headE.parent = root

def mesh_obj(name, V, F, mat, attrs=None, subsurf=0, parent=None):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32)
    me.from_pydata(V.tolist(), [], [tuple(int(i) for i in f) for f in F]) if not isinstance(F, np.ndarray) else fast_mesh(me, V, F)
    me.update(); me.validate()
    me.shade_smooth()
    for k, a in (attrs or {}).items():
        at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', np.asarray(a, np.float32))
    ob = bpy.data.objects.new(name, me); C_D.objects.link(ob); ob.parent = parent or root
    me.materials.append(mat)
    if subsurf:
        m = ob.modifiers.new('Smooth', 'SUBSURF'); m.levels = 1; m.render_levels = subsurf
    return ob

def fast_mesh(me, V, F):
    n, k = F.shape
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(n*k); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32))
    me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n*k, k, dtype=np.int32))

def outward(V, F):
    """flip faces if the closed shape is inside-out"""
    V = np.asarray(V); vol = 0.
    for q in F:
        for i in range(1, len(q)-1): vol += np.dot(V[q[0]], np.cross(V[q[i]], V[q[i+1]]))
    return F if vol > 0 else [tuple(reversed(q)) for q in F]

def frames(C, up):
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:,None]
    u = norm(np.asarray(up, float) - np.dot(up, T[0])*T[0]); U = [u]
    for i in range(1, len(C)):
        u = norm(u - np.dot(u, T[i])*T[i]); U.append(u)
    U = np.array(U); return T, U, np.cross(T, U)

def sweep(C, ra, rb, up=(0,0,1), m=20):
    """tube along curve C: radius ra along side axis, rb along 'up'; closed ends. Returns V, F, s"""
    C = np.asarray(C, float); n = len(C); T, U, S = frames(C, up)
    ra = np.broadcast_to(ra, n); rb = np.broadcast_to(rb, n)
    a = np.linspace(0, 2*np.pi, m, endpoint=False)
    V = (C[:,None] + S[:,None]*(np.cos(a)[None,:,None]*ra[:,None,None]) + U[:,None]*(np.sin(a)[None,:,None]*rb[:,None,None])).reshape(-1,3)
    s = np.repeat(np.linspace(0,1,n), m)
    F = [(i*m+j, i*m+(j+1)%m, (i+1)*m+(j+1)%m, (i+1)*m+j) for i in range(n-1) for j in range(m)]
    V = np.vstack([V, C[0], C[-1]]); s = np.r_[s, 0, 1]; b, e = n*m, n*m+1
    F += [(b, (j+1)%m, j) for j in range(m)] + [(e, (n-1)*m+j, (n-1)*m+(j+1)%m) for j in range(m)]
    return V, outward(V-V.mean(0), F), s

def cone_profile(n=14, p=.62):
    """0..1 stations bunched at the tip, with a soft rounded tip"""
    t = 1-(1-np.linspace(0,1,n))**1.6
    r = (1-t)**p; r[-1] = .02; return t, r

def join(parts):
    V, F, S, o = [], [], [], 0
    for v, f, s in parts:
        V.append(v); F += [tuple(i+o for i in q) for q in f]; S.append(s); o += len(v)
    return np.vstack(V), F, np.concatenate(S)

# ------------------------------------------------------------------ materials
class Nodes:
    def __init__(s, name):
        s.mat = bpy.data.materials.new(name); s.mat.use_nodes = True; s.t = s.mat.node_tree
        s.bsdf = s.t.nodes['Principled BSDF']; s.x = -300; s.mat.diffuse_color = (.5,.5,.5,1)
    def new(s, typ, **kw):
        n = s.t.nodes.new(typ); s.x -= 40; n.location = (s.x, (s.x*7) % 900-450)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def link(s, a, b): s.t.links.new(a, b); return b
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.link(v, sock)
        else: sock.default_value = v
    def attr(s, name): return s.new('ShaderNodeAttribute', attribute_name=name).outputs['Fac']
    def smooth(s, v, a, b, lo=0., hi=1.):
        n = s.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for k, x in (('Value',v),('From Min',a),('From Max',b),('To Min',lo),('To Max',hi)): s.put(n.inputs[k], x)
        return n.outputs['Result']
    def math(s, op, a, b=0.):
        n = s.new('ShaderNodeMath', operation=op); s.put(n.inputs[0], a); s.put(n.inputs[1], b); return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.new('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def set(s, **kw):
        for k, v in kw.items(): s.put(s.bsdf.inputs[k.replace('_',' ')], v)
        return s

def simple(name, color, rough=.4, sss=.15, coat=.2, **kw):
    n = Nodes(name); n.set(Base_Color=color, Roughness=rough, Subsurface_Weight=sss, Subsurface_Scale=.04,
        Subsurface_Radius=(1,.45,.3), Coat_Weight=coat, Coat_Roughness=.25, **kw)
    n.mat.diffuse_color = color if isinstance(color, tuple) else (.5,.5,.5,1); return n

def groove_mask(n):
    sp = n.new('ShaderNodeSeparateXYZ'); n.link(n.new('ShaderNodeTexCoord').outputs['Object'], sp.inputs[0])
    f = n.math('FRACT', n.math('MULTIPLY', n.math('ADD', sp.outputs[2], n.math('MULTIPLY', n.math('MULTIPLY', sp.outputs[0], sp.outputs[0]), .30)), 1/.108))
    return n.math('SUBTRACT', 1., n.math('ABSOLUTE', n.math('SUBTRACT', n.math('MULTIPLY', f, 2.), 1.)))

def skin_material():
    n = Nodes('Dragon_Skin'); c = {k: hexc(v) for k, v in COL.items()}
    col = n.mix(n.smooth(n.attr('back'), .05, 1.0, 0, .85), c['main'], c['deep'])
    col = n.mix(n.smooth(n.attr('spot'), .004, -.004, 0, .85), col, c['spot'])
    col = n.mix(n.smooth(n.attr('lid'), .013, .001, 0, .80), col, c['liner'])
    bl = n.smooth(n.attr('blush'), .118, .020, 0, .70); col = n.mix(bl, col, c['blush'])
    bel = n.mix(n.smooth(groove_mask(n), .26, .04, 0, .70), c['belly'], c['groove'])
    mb = n.smooth(n.attr('belly'), .003, -.004); col = n.mix(mb, col, bel)
    col = n.mix(n.smooth(n.attr('ear'), .012, .000), col, c['coral'])
    mm = n.smooth(n.attr('mouth'), .007, .002); sy = n.new('ShaderNodeSeparateXYZ'); n.link(n.new('ShaderNodeTexCoord').outputs['Object'], sy.inputs[0])
    col = n.mix(mm, col, n.mix(n.smooth(sy.outputs[1], -.66, -.44), c['mouth'], hexc('#1A0310')))   # darker towards the throat
    # soft scale texture, faded out on belly and face
    tc = n.new('ShaderNodeTexCoord').outputs['Object']
    vo = n.new('ShaderNodeTexVoronoi', feature='SMOOTH_F1'); n.link(tc, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 26; vo.inputs['Smoothness'].default_value = .35
    bu = n.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = .006
    n.link(n.math('MULTIPLY', n.math('SUBTRACT', 1., mb), n.smooth(n.attr('back'), .0, .7, .02, .22)), bu.inputs['Strength'])
    n.link(n.math('SUBTRACT', 1., vo.outputs['Distance']), bu.inputs['Height'])
    n.set(Base_Color=col, Roughness=n.smooth(mm, 0., 1., .50, .25), Subsurface_Weight=.18, Subsurface_Scale=.045,
          Subsurface_Radius=(.7,.8,.6), Coat_Weight=.08, Coat_Roughness=.35, Normal=bu.outputs[0])
    n.mat.diffuse_color = c['main']; return n.mat

def eye_material():
    n = Nodes('Eye'); sp = n.new('ShaderNodeSeparateXYZ'); n.link(n.new('ShaderNodeTexCoord').outputs['Object'], sp.inputs[0])
    x, y, z = sp.outputs; R = P.EYE_R
    def rad(cx, cz, sx=1., sz=1.):
        a = n.math('MULTIPLY', n.math('SUBTRACT', x, cx*R), 1/(R*sx)); b = n.math('MULTIPLY', n.math('SUBTRACT', z, cz*R), 1/(R*sz))
        return n.math('SQRT', n.math('ADD', n.math('MULTIPLY', a, a), n.math('MULTIPLY', b, b)))
    front = n.math('LESS_THAN', y, 0.)
    r = rad(0, 0); iris = n.mix(n.smooth(z, .45*R, -.58*R), hexc('#C4560A'), hexc('#FFD23A'))
    # fine iris fibres
    ang = n.math('ARCTAN2', x, z); cmb = n.new('ShaderNodeCombineXYZ'); n.link(n.math('MULTIPLY', ang, 5.), cmb.inputs[0]); n.link(n.math('MULTIPLY', r, 1.2), cmb.inputs[1])
    no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3.; n.link(cmb.outputs[0], no.inputs['Vector'])
    iris = n.mix(n.smooth(no.outputs[0], .45, .75, 0, .35), iris, hexc('#FFF0A0'))
    iris = n.mix(n.smooth(r, .58, .70), iris, hexc('#5A1E08'))
    pup = rad(0, 0, .43, .50); iris = n.mix(n.smooth(pup, 1.06, .96), iris, hexc('#140A12'))
    col = n.mix(n.math('MULTIPLY', n.smooth(r, .725, .70), front), hexc('#FFFDF8'), iris)
    hl = n.math('MAXIMUM', n.smooth(rad(-.25, .27, .180, .200), 1.06, .94), n.math('MULTIPLY', n.smooth(rad(.25, -.27, .085, .085), 1.1, .9), .85))
    hl = n.math('MULTIPLY', hl, front)
    n.set(Base_Color=n.mix(hl, col, (1,1,1,1)), Roughness=.30, Specular_IOR_Level=.0, Coat_Weight=.0, Coat_Roughness=.03, Subsurface_Weight=.0,
          Emission_Color=(1,1,1,1), Emission_Strength=n.math('MULTIPLY', hl, 1.3))
    return n.mat

def grad_material(name, attr, stops, **kw):
    n = Nodes(name); r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for el, (p, c) in zip(e, stops): el.position = p; el.color = hexc(c)
    n.link(n.attr(attr), r.inputs[0])
    d = dict(Base_Color=r.outputs[0], Roughness=.35, Subsurface_Weight=.2, Subsurface_Scale=.04, Subsurface_Radius=(1,.5,.3), Coat_Weight=.3, Coat_Roughness=.2)
    d.update(kw); n.set(**d); n.mat.diffuse_color = hexc(stops[len(stops)//2][1]); return n.mat

M_SKIN = skin_material(); M_EYE = eye_material()
M_BONE = grad_material('Wing_Bone', 's', [(0,COL['main']),(1,COL['deep'])], Roughness=.42)
M_HORN = grad_material('Horn', 's', [(0,'#C4732F'),(.35,'#F4BD6C'),(.72,'#FFE3AC'),(1,'#FFF4DA')], Roughness=.35, Subsurface_Weight=.06)
M_SPIKE = grad_material('Spikes', 's', [(0,'#F0502F'),(.45,COL['coral']),(1,'#FFB35C')])
M_CLAW = simple('Claw', hexc(COL['ivory']), .25, .15, .4).mat
M_TOOTH = simple('Tooth', hexc('#FFFDF6'), .22, .1, .3, Emission_Color=hexc('#FFF6E6'), Emission_Strength=.16).mat
M_BROW = simple('Brow', hexc(COL['brow']), .5, .05, .05).mat
M_TONGUE = simple('Tongue', hexc(COL['tongue']), .28, .3, .4).mat
def wing_material():
    n = Nodes('Wing_Membrane'); r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e.new(.5)
    for el, (p, c) in zip(e, [(0.,'#E8472F'),(.55,COL['coral']),(1.,'#FFB65E')]): el.position = p; el.color = hexc(c)
    n.link(n.attr('edge'), r.inputs[0])
    n.set(Base_Color=r.outputs[0], Roughness=.45, Subsurface_Weight=.0, Coat_Weight=.1, Coat_Roughness=.3)
    tr = n.new('ShaderNodeBsdfTranslucent'); n.link(r.outputs[0], tr.inputs[0]); ms = n.new('ShaderNodeMixShader'); ms.inputs[0].default_value = .35
    o = n.t.nodes['Material Output']; n.link(n.bsdf.outputs[0], ms.inputs[1]); n.link(tr.outputs[0], ms.inputs[2]); n.link(ms.outputs[0], o.inputs[0])
    n.mat.diffuse_color = hexc(COL['coral']); return n.mat
M_WING = wing_material()

# ------------------------------------------------------------------ skin
D = np.load(skin_file); V, Q, N, A = D['V'], D['Q'], D['N'], D['A']
back = np.clip(N@norm([0,.8,.6]), 0, 1)
skin = mesh_obj('Dragon_Body', V, Q, M_SKIN, dict(belly=A[:,0], mouth=A[:,1], ear=A[:,2], lid=A[:,3], blush=A[:,4], spot=A[:,5], back=back))
bvh = BVHTree.FromPolygons(V.tolist(), Q.tolist())
def hit(o, d, dist=3.):
    """outermost skin point seen from outside, looking back along -d towards o"""
    d = norm(d); o = np.asarray(o, float); p, n, *_ = bvh.ray_cast(Vector(o+d*dist), Vector(-d), dist)
    return (np.array(p), norm(n)) if p else (None, None)

# ------------------------------------------------------------------ head parts
def head_obj(name, V, F, mat, attrs=None, subsurf=0): return mesh_obj(name, head_to_world(np.asarray(V)), F, mat, attrs, subsurf)
def mirror(V): V = np.array(V); V[:,0] *= -1; return V
def flip(F): return [tuple(reversed(q)) for q in F]

for tag, sx in (('L',1),('R',-1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=P.EYE_R)
    e = bpy.context.object; e.name = f'Eye_{tag}'; e.data.name = e.name; e.data.shade_smooth(); e.data.materials.append(M_EYE)
    for c in list(e.users_collection): c.objects.unlink(e)
    C_D.objects.link(e); e.parent = root
    F_ = P.EYE_F*[sx,1,1]; U_ = P.EYE_U*[sx,1,1]; X_ = np.cross(-F_, U_)
    B = P.HEAD_R @ np.c_[X_, -F_, U_]
    e.matrix_world = Matrix.Translation(head_to_world(P.EYE_C*[sx,1,1])) @ Matrix(B.tolist()).to_4x4()

    # horns with soft rings
    H = catmull([[.195,.05,.36,.090],[.232,.045,.51,.082],[.300,.085,.66,.064],[.360,.175,.785,.041],[.375,.300,.865,.010]], 90)
    s = np.linspace(0,1,90); ring = 1-.115*np.exp(-((np.mod(s*7.0,1)-.5)/.11)**2)*np.clip((.80-s)/.25,0,1)
    r = H[:,3]*ring; r[-3:] *= [.93,.72,.10]
    v, F, a = sweep(H[:,:3]*[sx,1,1], r, r, up=(0,-1,0), m=28); head_obj(f'Horn_{tag}', v, F, M_HORN, dict(s=a), 1)

    # eyebrows laid on the skin
    s = np.linspace(0,1,26); C = []
    for q in s:
        p, _ = hit(head_to_world([sx*(.100+.195*q), 0, .376+.045*math.sin(math.pi*(.15+.70*q))-.058*q*q]), P.HEAD_R@np.array([0,-1.,0]), 1.5); C.append(p)
    C = np.array(C); r = .027*np.sin(np.pi*(.07+.86*s))**.55*(1-.25*s); r[[0,-1]] *= .25
    v, F, a = sweep(C, r, r, up=(0,0,1), m=18); mesh_obj(f'Brow_{tag}', v, F, M_BROW, None, 1)

    # little fangs
    t, pr = cone_profile(10, .6); th = .137/P.MOUTH_RAD; d = np.array([sx*math.sin(th),-math.cos(th),0]); lip, _ = hit(head_to_world([0,-P.MOUTH_AXIS,-.128]), P.HEAD_R@d, .8)
    lip = P.HEAD_R.T@(lip-P.HEAD_C); C = lip-d*.034+np.outer(t,[0,0,-.090])+np.outer(t**2,-d*.010); v, F, a = sweep(C, .027*pr, .024*pr, up=(0,1,0), m=16)
    head_obj(f'Fang_{tag}', v, F, M_TOOTH, None, 1)

def blob(fn, lo, hi, h):
    ax = [np.arange(l, u+h, h) for l, u in zip(lo, hi)]; X = np.meshgrid(*ax, indexing='ij'); g = fn(*X)
    v, F = surface_nets(g, np.array(lo), h)
    def snap(v, e=1e-3):
        d = fn(*v.T); G = np.c_[[(fn(*(v+o).T)-fn(*(v-o).T))/(2*e) for o in np.eye(3)*e]].T
        q = np.clip(d/((G*G).sum(1)+1e-9), -h, h); return v-q[:,None]*G, G/(np.linalg.norm(G,axis=1)[:,None]+1e-9)
    v, N = snap(v); v, N = snap(v)
    for _ in range(10):                   # relax along the surface
        s = np.zeros_like(v); c = np.zeros(len(v))
        for a, b in ((0,1),(1,2),(2,3),(3,0)):
            np.add.at(s, F[:,a], v[F[:,b]]); np.add.at(s, F[:,b], v[F[:,a]]); np.add.at(c, F[:,a], 1); np.add.at(c, F[:,b], 1)
        m = s/c[:,None]-v; m -= (m*N).sum(1)[:,None]*N; v, N = snap(v+.5*m)
    return v, np.array(outward(v-v.mean(0), F.tolist()), np.int32)
def npell(x,y,z,c,r): 
    k0 = np.sqrt(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2); k1 = np.sqrt(((x-c[0])/r[0]**2)**2+((y-c[1])/r[1]**2)**2+((z-c[2])/r[2]**2)**2)+1e-9
    return k0*(k0-1)/k1
def tongue(x,y,z):
    z = z - .9*np.maximum(-(y+.40),0)**2*2
    return npell(x,y,z,(0,-.42,-.318),(.118,.150,.055)) + .012*np.exp(-(x/.016)**2)*(z>-.31)
v, F = blob(tongue, (-.16,-.60,-.42), (.16,-.20,-.20), .008); head_obj('Tongue', v, F, M_TONGUE, None, 1)

# ------------------------------------------------------------------ spikes down the spine
def spike(p, n, along, h, l, t):
    """rounded shark-fin: h tall, l half length along the spine, t half thickness; tip leans back"""
    n = norm(n); a = norm(np.asarray(along)-np.dot(along,n)*n); u, r = cone_profile(14, .60)
    C = p - n*h*.22 + np.outer(u*1.22*h, n) + np.outer(u**1.8*h*.50, a)
    T = np.cross(n, a)
    m = 20; an = np.linspace(0,2*np.pi,m,endpoint=False)
    v = (C[:,None] + a*(np.cos(an)[None,:,None]*(l*r)[:,None,None]) + T*(np.sin(an)[None,:,None]*(t*r)[:,None,None])).reshape(-1,3)
    F = [(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(13) for j in range(m)]
    v = np.vstack([v, C[0], C[-1]]); b, e = 14*m, 14*m+1
    F += [(b,j,(j+1)%m) for j in range(m)]+[(e,13*m+(j+1)%m,13*m+j) for j in range(m)]
    return v, outward(v-v.mean(0), F), np.r_[np.repeat(u, m), 0, 1]
parts = []
for ph, h in ((66,.095),(90,.125),(114,.145),(138,.150),(162,.140)):
    a = math.radians(ph); d = P.HEAD_R@np.array([0,-math.cos(a),math.sin(a)]); p, n = hit(head_to_world([0,.04,.06]), d)
    parts.append(spike(p, n, P.HEAD_R@np.array([0,math.sin(a),math.cos(a)]), h, h*.62, h*.30))
for z, h in ((1.10,.125),(.955,.145),(.80,.155),(.635,.150)):
    p, n = hit([0,0,z-.05], [0,1,.25]); parts.append(spike(p, n, [0,.1,-1], h, h*.60, h*.30))
TC = P.TAIL[:,:3]; TT, TU, TS = frames(TC, (0,0,1)); m_ = len(TC)-1
for t, h in ((.155,.140),(.235,.130),(.315,.120),(.395,.110),(.475,.100),(.555,.090),(.635,.080),(.71,.070),(.78,.048),(.85,.040)):
    i = int(round(t*m_)); p, n = hit(TC[i], TU[i], .45)
    parts.append(spike(p, TU[i], TT[i], h, h*.62, h*.30))
v, F, a = join(parts); mesh_obj('Spikes', v, F, M_SPIKE, dict(s=a), 1)

# tail tip: puffy spade, lofted from base to point so the outline is perfectly smooth
ti = norm(TC[-1]-TC[-6]); wd = norm(np.cross(ti, [0,-1,0])); nn = np.cross(ti, wd); ns_, m = 34, 48
an = np.linspace(0, 2*np.pi, m, endpoint=False); st = (1-np.cos(np.pi*np.linspace(0,1,ns_)))/2; v = []; s_ = []
for q in st:
    w = .150*max(1-q**1.5, 0)**.82; t = .062*(q**.40*(1-q)**.50)/.563; u = np.cos(an)
    v.append(TC[-1]+np.outer(.305*q-.095*(1-q)**1.4*u**2-.036, ti)+np.outer(w*u, wd)+np.outer(t*np.sin(an), nn)); s_.append(np.full(m, q))
F = [(i*m+j, i*m+(j+1)%m, (i+1)*m+(j+1)%m, (i+1)*m+j) for i in range(1, ns_-2) for j in range(m)]
v = np.vstack(v); s_ = np.concatenate(s_)
# base edge: zip front to back along the thin rim; point: single tip vertex
rim = lambda j: j if j <= m//2 else m-j
F += [tuple(dict.fromkeys((rim(j), rim((j+1)%m), m+(j+1)%m, m+j))) for j in range(m)]
F += [((ns_-1)*m, (ns_-2)*m+j, (ns_-2)*m+(j+1)%m) for j in range(m)]
use = sorted({i for q in F for i in q}); re_ = {k: i for i, k in enumerate(use)}
v = v[use]; s_ = s_[use]; F = [tuple(re_[i] for i in q) for q in F]
import bmesh as _bm
def consistent(V, F):
    b = _bm.new(); vs = [b.verts.new(p) for p in V]; [b.faces.new([vs[i] for i in q]) for q in F]
    _bm.ops.recalc_face_normals(b, faces=b.faces); b.verts.index_update(); out = [tuple(x.index for x in f.verts) for f in b.faces]; b.free(); return out
mesh_obj('Tail_Spade', v, outward(v-v.mean(0), consistent(v, F)), M_SPIKE, dict(s=s_), 1)

# ------------------------------------------------------------------ claws
parts = []
def claw(p, d, dn, ln, r):
    t, pr = cone_profile(12, .62); C = p + np.outer(t*ln, d) + np.outer(t**2*ln*.35, dn); return sweep(C, r*pr, r*pr, up=(0,0,1) if abs(d[2])<.8 else (0,1,0), m=16)
for i, g in enumerate(P.FINGERS):
    d = g[8:11]; parts.append(claw(g[4:7]+d*.014, d, np.array([0,-1,0]) if i < 4 else np.array([0,0,-1]), .078, .027))
for x, y, z, r in P.TOES:
    d = norm([x-np.sign(x)*P.FOOT_X, -.32, -.02]); d = norm([d[0]*.6, -1, .03]); parts.append(claw(np.array([x,y,z+.004])+d*(r-.026), d, np.array([0,0,-1]), .098, .036))
v, F, a = join(parts); mesh_obj('Claws', v, F, M_CLAW, None, 1)

# ------------------------------------------------------------------ wings
def resample(Pn, n):
    Pn = np.asarray(Pn, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pn,axis=0),axis=1))]; L /= L[-1]; t = np.linspace(0,1,n)
    return np.c_[[np.interp(t, L, Pn[:,k]) for k in range(Pn.shape[1])]].T
def quad(a, b, c, n): t = np.linspace(0,1,n)[:,None]; return resample((1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c), n)
ns, nt = 26, 18; W2 = np.array([.43,.56])
fing = [quad(W2,(.84,.86),(1.17,.80),ns), quad(W2,(.86,.56),(1.15,.26),ns), quad(W2,(.68,.30),(.84,-.12),ns), resample(catmull([W2,(.16,.32),(.0,.0),(.08,-.26)],60), ns)]
for tag, sx in (('L',1),('R',-1)):
    th = math.radians(24); O = np.array([.12*sx,.20,.93]); ue = np.array([sx*math.cos(th), math.sin(th), 0]); ve = norm([0,.14,1]); we = np.array([-sx*math.sin(th), math.cos(th), 0])
    def to3(uv, depth=0.):
        uv = np.asarray(uv); r = np.linalg.norm(uv-W2, axis=-1); d = depth-.16*np.clip(r-.1,0,None)**2
        return O+uv[...,:1]*ue+uv[...,1:2]*ve+np.asarray(d)[...,None]*we
    piv = bpy.data.objects.new(f'Wing_Pivot_{tag}', None); piv.empty_display_size = .15; C_D.objects.link(piv); piv.parent = root; piv.location = O
    parts = []; off = 0; Vs, Fs, Es = [], [], []
    s = np.linspace(0,1,ns)[:,None]; t = np.linspace(0,1,nt)
    for i in range(3):
        G = np.empty((ns,nt,2)); 
        for j, tt in enumerate(t):
            k = 1-(.20 if i<2 else .16)*math.sin(math.pi*tt)**.85; q = s[:,0]*k
            a = np.c_[np.interp(q,s[:,0],fing[i][:,0]),np.interp(q,s[:,0],fing[i][:,1])]; b = np.c_[np.interp(q,s[:,0],fing[i+1][:,0]),np.interp(q,s[:,0],fing[i+1][:,1])]
            G[:,j] = a*(1-tt)+b*tt
        bil = .075*np.sin(np.pi*t)[None,:]*np.sin(np.pi*np.clip(s*.80+.06,0,1))
        Vs.append(to3(G, bil).reshape(-1,3)); Es.append(np.repeat(s[:,0], nt))
        for a in range(ns-1):
            for b in range(nt-1):
                q = (off+a*nt+b, off+a*nt+b+1, off+(a+1)*nt+b+1, off+(a+1)*nt+b); Fs.append(q if sx>0 else q[::-1])
        off += ns*nt
    ob = mesh_obj(f'Wing_{tag}', np.vstack(Vs)-O, Fs, M_WING, dict(edge=np.concatenate(Es)), 0, piv)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(ob.data); bm.free(); ob.data.shade_smooth()
    so = ob.modifiers.new('Thickness','SOLIDIFY'); so.thickness = .016; so.offset = 0; sb = ob.modifiers.new('Smooth','SUBSURF'); sb.levels = 1; sb.render_levels = 1
    arm = fing[3][::-1][int(.26*ns):]
    bones = [sweep(to3(arm), np.linspace(.052,.040,len(arm)), np.linspace(.052,.040,len(arm)), up=we, m=18)]
    for i, (r0, r1) in enumerate(((.040,.013),(.034,.012),(.032,.012))):
        rr = np.linspace(r0,r1,ns); rr[-2:] *= [.85,.35]; bones.append(sweep(to3(fing[i]), rr, rr, up=we, m=16))
    a = np.linspace(-1,1,14); w3 = to3(W2[None])[0]; bones.append(sweep(w3+np.outer(a*.050, ve), .050*np.sqrt(np.clip(1-a*a,.0009,1)), .050*np.sqrt(np.clip(1-a*a,.0009,1)), up=we, m=18))
    v, F, a = join(bones); mesh_obj(f'Wing_Bones_{tag}', v-O, F, M_BONE, dict(s=a*.8), 1, piv)
    v, F, a = claw(w3+ve*.035, norm(ve+.15*ue), -ue*.6, .095, .028); mesh_obj(f'Wing_Claw_{tag}', v-O, F, M_CLAW, None, 1, piv)

# ------------------------------------------------------------------ studio
def backdrop():
    prof = [(-14,0),(3.2,0)]+[(3.2+2.4*math.sin(a),2.4-2.4*math.cos(a)) for a in np.linspace(0,math.pi/2,20)[1:]]+[(5.6,14)]
    v = [(x,y,z) for y,z in prof for x in (-16,16)]; F = [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]
    me = bpy.data.meshes.new('Backdrop'); me.from_pydata(v,[],F); me.shade_smooth(); ob = bpy.data.objects.new('Backdrop', me); C_S.objects.link(ob)
    n = Nodes('Backdrop'); n.set(Base_Color=hexc(COL['bg']), Roughness=.8); me.materials.append(n.mat)
backdrop()
def area(name, loc, aim, size, power, color, glossy=True):
    l = bpy.data.lights.new(name,'AREA'); l.shape = 'DISK'; l.size = size; l.energy = power; l.color = color
    o = bpy.data.objects.new(name, l); C_S.objects.link(o); o.visible_glossy = glossy; o.location = loc; o.rotation_euler = (Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('Key',(-2.8,-4.0,4.4),(0,0,1.1),2.4,400,(1,.94,.86)); area('Fill',(4.0,-3.4,2.2),(0,0,1.0),3.6,130,(.82,.90,1),False)
area('Rim_R',(2.8,2.6,3.6),(0,0,1.2),1.6,210,(1,.86,.76)); area('Rim_L',(-3.0,2.4,3.0),(0,0,1.2),1.6,220,(.80,.90,1))
area('Backdrop_Glow',(0,2.0,3.2),(0,5.6,1.9),1.5,130,(1,.93,.98),False)
w = bpy.data.worlds.new('World'); scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = hexc('#DCE6FF'); w.node_tree.nodes['Background'].inputs[1].default_value = .45

def cam(name, loc, aim, lens):
    c = bpy.data.cameras.new(name); c.lens = lens; o = bpy.data.objects.new(name, c); C_S.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
scene.camera = cam('Cam_Hero',(1.35,-7.6,1.75),(.06,0,1.16),90)
def orbit(name, az, el, dist, aim, lens): a, e = math.radians(az), math.radians(el); return cam(name, (aim[0]+dist*math.sin(a)*math.cos(e), aim[1]-dist*math.cos(a)*math.cos(e), aim[2]+dist*math.sin(e)), aim, lens)
orbit('Cam_Front', 0, 6, 7.8, (.05,0,1.17), 80)
orbit('Cam_Spin', 0, 7, 8.4, (0,0,1.17), 80)
orbit('Cam_Face', 0, 3, 5.0, (0,0,1.66), 110)

r = scene.render; r.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 128; scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True; scene.cycles.adaptive_threshold = .02; scene.cycles.max_bounces = 5; scene.cycles.use_light_tree = False; scene.cycles.caustics_reflective = False; scene.cycles.caustics_refractive = False
r.resolution_x, r.resolution_y = 1080, 1350; scene.view_settings.view_transform = 'Khronos PBR Neutral'
r.image_settings.file_format = 'PNG'; r.filepath = '//renders/'
# looping spin with gentle wing flaps
N = 80; scene.frame_start, scene.frame_end = 1, N; r.fps = 24; ed = bpy.context.preferences.edit
ed.keyframe_new_interpolation_type = 'LINEAR'
for f, a in ((1, 0), (N+1, 2*math.pi)): root.rotation_euler.z = a; root.keyframe_insert('rotation_euler', index=2, frame=f)
ed.keyframe_new_interpolation_type = 'BEZIER'
for tag, sx in (('L',1),('R',-1)):
    p = bpy.data.objects[f'Wing_Pivot_{tag}']
    for i in range(5): p.rotation_euler.z = sx*math.radians(0 if i % 2 == 0 else 17); p.keyframe_insert('rotation_euler', index=2, frame=1+i*N/4)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
print('objects', len(C_D.objects), 'saved', out_blend)
