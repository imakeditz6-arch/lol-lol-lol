"""Rig the dragon and act out the fire breath (72 frames, 24 fps).
usage: fire_rig.py <base.blend> <skin.npz> <out.blend> <out_motion.npz>"""
import sys, math, warnings, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0])
import bpy, bmesh
from mathutils import Matrix, Vector, Quaternion
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import scipy.sparse as ss
from numba import njit, prange
import params as P, sculpt as S
warnings.filterwarnings('ignore', category=DeprecationWarning)
base, skinf, out, motion = sys.argv[-4:]
bpy.ops.wm.open_mainfile(filepath=base); scene = bpy.context.scene; D = bpy.data; root = D.objects['Dragon_Root']
N = 72; scene.frame_start, scene.frame_end = 1, N; scene.render.fps = 24
root.animation_data_clear(); root.rotation_euler = (0,0,0)
for t in 'LR': D.objects[f'Wing_Pivot_{t}'].animation_data_clear(); D.objects[f'Wing_Pivot_{t}'].rotation_euler = (0,0,0)
scene.frame_set(1); bpy.context.view_layer.update()

# ------------------------------------------------------------------ skeleton
h2w = P.head_to_world
T = P.TAIL[:,:3]; ti = [0,26,52,78,104,129]
A_, B_ = P.ARMS['wave'], P.ARMS['rest']
BONES = [('Root',(0,.03,.02),(0,.03,.30),None),('Body',(0,.03,.30),(0,.02,.72),'Root'),('Chest',(0,.02,.72),(0,-.01,1.16),'Body'),
         ('Head',(0,-.01,1.20),(0,-.05,1.80),'Chest'),('Jaw',h2w([0,-.13,-.16]),h2w([0,-.52,-.32]),'Head'),
         ('UpArm_R',A_[0,:3],A_[1,:3],'Chest'),('Fore_R',A_[1,:3],A_[3,:3],'UpArm_R'),('UpArm_L',B_[0,:3],B_[1,:3],'Chest'),('Fore_L',B_[1,:3],B_[3,:3],'UpArm_L')]
BONES += [(f'Tail{i+1}',T[ti[i]],T[ti[i+1]],'Root' if i == 0 else f'Tail{i}') for i in range(5)]
arm = D.objects.new('Dragon_Rig', D.armatures.new('Dragon_Rig')); D.collections['Dragon'].objects.link(arm); arm.parent = root; arm.show_in_front = True
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, a, b, p in BONES:
    e = arm.data.edit_bones.new(n); e.head, e.tail = a, b
    if p: e.parent = arm.data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); BN = [b[0] for b in BONES]; ix = {n: i for i, n in enumerate(BN)}

# ------------------------------------------------------------------ skin weights from the sculpt's own body parts
Z = np.load(skinf); V, Q, Nn = Z['V'].astype(float), Z['Q'], Z['N'].astype(float)
@njit(parallel=True)
def parts(V):
    o = np.empty((len(V),6))
    for i in prange(len(V)):
        x,y,z = V[i]; qx=x-S.HC[0]; qy=y-S.HC[1]; qz=z-S.HC[2]; R=S.HRT
        o[i,0]=S.torso(x,y,z); o[i,1]=S.head(R[0,0]*qx+R[0,1]*qy+R[0,2]*qz,R[1,0]*qx+R[1,1]*qy+R[1,2]*qz,R[2,0]*qx+R[2,1]*qy+R[2,2]*qz)[0]
        o[i,2]=S.legs(x,y,z); o[i,3]=S.tail(x,y,z)[0]; o[i,4]=S.limb(x,y,z,S.AW,S.CW,0,4)[0]; o[i,5]=S.limb(x,y,z,S.AR,S.CR,4,8)[0]
    return o
def sst(a, b, x): t = np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
d = parts(V); p = np.exp(-(d-d.min(1)[:,None])/.022); p /= p.sum(1)[:,None]
W = np.zeros((len(V), len(BN))); z = V[:,2]
lo = 1-sst(.12,.50,z); ch = sst(.50,1.0,z); nk = sst(1.06,1.30,z)
W[:,ix['Root']] = p[:,2]+p[:,0]*lo; W[:,ix['Body']] = p[:,0]*(1-lo)*(1-ch); W[:,ix['Chest']] = p[:,0]*(1-lo)*ch*(1-nk); W[:,ix['Head']] = p[:,1]+p[:,0]*(1-lo)*ch*nk
def along(C): _, i = cKDTree(C).query(V); return i/(len(C)-1)
for k, c, u, f in ((4,'wave','UpArm_R','Fore_R'),(5,'rest','UpArm_L','Fore_L')):
    t = along(P.ARM_CURVE[c][:,:3]); s = sst(.22,.46,t); r = sst(.02,.16,t)
    W[:,ix['Chest']] += p[:,k]*(1-r); W[:,ix[u]] += p[:,k]*r*(1-s); W[:,ix[f]] += p[:,k]*r*s
t = along(T)*5; 
for i in range(5):
    w = np.clip(1-np.abs(np.clip(t,.5,4.5)-(i+.5)),0,1); r = sst(.25,.9,t); W[:,ix[f'Tail{i+1}']] += p[:,3]*w*r
W[:,ix['Root']] += p[:,3]*(1-sst(.25,.9,t))
e = np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); e = np.vstack([e,e[:,::-1]]); M = ss.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2); M.data[:] = 1; M = ss.diags(1/np.asarray(M.sum(1)).ravel())@M
for _ in range(26): W = .4*W+.6*(M@W)
# lower jaw: everything below the smile line, fading at the lip corners and back to the hinge
H = (V-P.HEAD_C)@P.HEAD_R; ry = -(H[:,1]+P.MOUTH_AXIS); s_ = P.MOUTH_RAD*np.arctan2(H[:,0], np.maximum(ry,1e-3)); u = np.minimum(np.abs(s_)/P.MW,1.0)
mid = .5*((-.196+.085*u**2)+(-.314+.203*u**2.4)); soft = .012+.075*sst(.75,1.35,np.abs(s_)/P.MW)
j = sst(soft, -soft, H[:,2]-mid)*sst(-.10,-.34,H[:,1])*(d[:,1] < .03)
for _ in range(6): j = .5*j+.5*(M@j)
W[:,ix['Jaw']] = W[:,ix['Head']]*j; W[:,ix['Head']] *= 1-j; W[W < .004] = 0; W /= W.sum(1)[:,None]

body = D.objects['Dragon_Body']; assert len(body.data.vertices) == len(V)
def bind(ob, W):
    for n in BN:
        w = W[:,ix[n]]; g = ob.vertex_groups.new(name=n); q = np.round(w*200).astype(int)
        for lv in np.unique(q[q > 0]): g.add(np.nonzero(q == lv)[0].tolist(), lv/200, 'REPLACE')
    m = ob.modifiers.new('Rig','ARMATURE'); m.object = arm; ob.modifiers.move(len(ob.modifiers)-1, 0)
bind(body, W); tree = cKDTree(V)
def co(ob): a = np.empty(len(ob.data.vertices)*3, np.float32); ob.data.vertices.foreach_get('co', a); return a.reshape(-1,3).astype(float)
from scipy.sparse.csgraph import connected_components
for n in ('Spikes','Claws'):      # every spike and claw stays rigid
    ob = D.objects[n]; v = co(ob); ed = np.array([x.vertices[:] for x in ob.data.edges]); _, lab = connected_components(ss.csr_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),shape=(len(v),)*2))
    w = np.zeros((len(v),len(BN)))
    for c in range(lab.max()+1):
        q = np.nonzero(lab == c)[0]; dist, i = tree.query(v[q]); k = i[np.argsort(dist)[:12]]; w[q] = W[k].mean(0)
    bind(ob, w)

def to_bone(ob, bone):
    m = ob.matrix_world.copy(); ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = bone; bpy.context.view_layer.update(); ob.matrix_world = m
for t in 'LR':
    for n in ('Eye','Horn','Fang','Brow'): to_bone(D.objects[f'{n}_{t}'], 'Head')
    to_bone(D.objects[f'Wing_Pivot_{t}'], 'Chest')
to_bone(D.objects['Tongue'], 'Jaw'); to_bone(D.objects['Tail_Spade'], 'Tail5')

# skin pattern sticks to the skin while it moves
at = body.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector', V.astype(np.float32).ravel())
nt = D.materials['Dragon_Skin'].node_tree; an = nt.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'rest'
for l in list(nt.links):
    if l.from_node.type == 'TEX_COORD': nt.links.new(an.outputs['Vector'], l.to_socket)

# ------------------------------------------------------------------ shape keys
body.shape_key_add(name='Basis'); Vf = V.astype(np.float32)
def shape(ob, name, X): k = ob.shape_key_add(name=name); k.data.foreach_set('co', np.asarray(X, np.float32).ravel()); k.slider_max = 1.5; return k
tw = p[:,0].copy(); front = .25+.75*sst(.15,-.15,V[:,1])
for _ in range(20): tw = .5*tw+.5*(M@tw)
shape(body, 'Inhale', V+Nn*(.085*np.exp(-((z-.88)/.27)**2)*tw*front)[:,None])
ck = sum(np.exp(-(((H-[sx*.33,-.30,-.13])/[.15,.19,.13])**2).sum(1)) for sx in (1,-1)); shape(body, 'Puff', V+Nn*(.060*ck*(d[:,1]<.03))[:,None])
for t, sx in (('L',1),('R',-1)):
    ob = D.objects[f'Brow_{t}']; ob.shape_key_add(name='Basis'); v = co(ob); h = (v-P.HEAD_C)@P.HEAD_R; q = np.clip((np.abs(h[:,0])-.10)/.195,0,1)
    h2 = h.copy(); h2[:,2] += -.052*(1-q)+.012*q; h2[:,1] += -.030*(1-q); h2[:,0] += -sx*.012*(1-q); shape(ob, 'Fierce', P.head_to_world(h2))
    h3 = h.copy(); h3[:,2] += .030; h3[:,1] += .028; shape(ob, 'Raise', P.head_to_world(h3))

# ------------------------------------------------------------------ real eyelids: shells that rotate down over the eyeball
src = D.materials['Wing_Bone'].copy(); src.name = 'Eyelid'
LIDS = {}
for t, sx in (('L',1),('R',-1)):
    r = P.EYE_R*1.018; nu, nv = 48, 20; v = [(0,0,r)]; F = []; rim = [0.]
    for i in range(1, nv+1):
        a = math.pi/2*i/nv
        for k in range(nu): b = 2*math.pi*k/nu; v.append((r*math.sin(a)*math.cos(b), r*math.sin(a)*math.sin(b), r*math.cos(a))); rim.append(max(0,(i/nv-.93)/.07))
    F += [(0,1+k,1+(k+1)%nu) for k in range(nu)]+[(1+(i-1)*nu+k,1+i*nu+k,1+i*nu+(k+1)%nu,1+(i-1)*nu+(k+1)%nu) for i in range(1,nv) for k in range(nu)]
    me = D.meshes.new(f'Lid_{t}'); me.from_pydata(v,[],F); me.shade_smooth(); me.materials.append(src); a = me.attributes.new('s','FLOAT','POINT'); a.data.foreach_set('value', rim)
    ob = D.objects.new(f'Lid_{t}', me); D.collections['Dragon'].objects.link(ob); e = D.objects[f'Eye_{t}']; ob.parent = e; ob.rotation_mode = 'XYZ'; LIDS[t] = ob
D.materials['Eyelid'].node_tree.nodes['Color Ramp'].color_ramp.elements[1].color = (.004,.07,.105,1)

# ------------------------------------------------------------------ the performance
F_ = np.arange(1, N+1)
def curve(*k): k = np.array(k, float); return PchipInterpolator(k[:,0], k[:,1])(np.clip(F_, k[0,0], k[-1,0]))
fire = curve((1,0),(23,0),(25,1),(49,1),(53,0),(72,0))
rng = np.random.default_rng(4); wob = lambda s: np.interp(F_, np.arange(0,80,2.), rng.normal(size=40))*s
yaw    = curve((1,21),(6,21),(13,0),(20,-6),(24,-8),(52,-8),(58,-1),(66,21),(72,21))
pitch  = curve((1,0),(6,1),(12,8),(19,17),(21,16),(24,-9),(28,-3),(40,5),(50,9),(54,5),(60,2),(66,0),(72,0))+wob(.9)*fire      # + looks up
lean   = curve((1,0),(6,0),(18,7),(21,7),(24,-8),(30,-6),(50,-5),(58,1),(64,0),(72,0))+wob(.35)*fire                            # + leans back
jaw    = curve((1,0),(8,-1),(16,-9),(20.5,-10),(24,17),(30,15),(50,16),(56,4),(62,0),(72,0))+wob(1.0)*fire
inhale = curve((1,0),(7,0),(18,1.1),(21,1.15),(25,.15),(40,-.15),(52,-.3),(62,.08),(72,0))
puff   = curve((1,0),(10,0),(18,1.0),(21,1.15),(24,.0),(72,0))
fierce = curve((1,0),(14,0),(20,.35),(24,1),(52,1),(60,0),(72,0)); raise_ = curve((1,0),(7,0),(13,.9),(18,.5),(22,0),(57,0),(63,.6),(68,.3),(72,0))
lid    = curve((1,0),(12,0),(16,.10),(20,.42),(22,.55),(25,.26),(50,.30),(56,.10),(61,.0),(63.2,1),(64.4,1),(67,.0),(72,0))
wing   = curve((1,0),(6,0),(19,-30),(21,-30),(25,24),(29,14),(50,16),(60,-8),(67,2),(72,0))+np.sin(F_*1.3)*2.5*fire
wlift  = curve((1,0),(6,0),(19,16),(25,-10),(30,2),(50,4),(62,3),(72,0))
armR   = curve((1,0),(6,0),(18,26),(25,58),(52,56),(63,26),(71,0),(72,0)); armL = curve((1,0),(6,0),(18,-12),(25,-30),(50,-28),(62,-4),(72,0))
tail   = curve((1,0),(8,0),(20,9),(26,-7),(34,5),(44,-4),(54,5),(64,-2),(72,0))
wave   = np.sin((F_-1)*2*math.pi/11)*11*curve((1,1),(5,1),(9,0),(66,0),(70,1),(72,1))
dim    = curve((1,1),(8,1),(21,.40),(24,.34),(50,.34),(64,1),(72,1))
YAW = -34.
root.rotation_euler.z = math.radians(YAW); root.scale = (1,1,1)
rest = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}; pb = arm.pose.bones
for b in pb: b.rotation_mode = 'QUATERNION'
def R(axis, deg): return Matrix.Rotation(math.radians(deg), 3, axis)
prev = {}
def pose(n, m, f):
    q = (rest[n].inverted()@m@rest[n]).to_quaternion()
    if n in prev and q.dot(prev[n]) < 0: q.negate()
    prev[n] = q.copy(); pb[n].rotation_quaternion = q; pb[n].keyframe_insert('rotation_quaternion', frame=f)
LG = {n: D.objects[n].data for n in ('Key','Fill','Rim_R','Rim_L','Backdrop_Glow')}; E0 = {n: l.energy for n, l in LG.items()}
bg = scene.world.node_tree.nodes['Background'].inputs[1]; bg0 = bg.default_value
fl = []
for i, (en, sz) in enumerate(((16,.10),(46,.22),(66,.32),(46,.35))):
    l = D.lights.new(f'Fire_{i}','POINT'); l.color = (1,.43,.15) if i else (1,.50,.18); l.shadow_soft_size = sz; o = D.objects.new(l.name, l); D.collections['Studio'].objects.link(o); o.visible_glossy = i > 0; fl.append((o, en))
side = R('Z', 0)
for i, f in enumerate(F_):
    f = int(f)
    pose('Body', R('X',-lean[i]*.45), f); pose('Chest', R('X',-lean[i]*.55), f)
    pose('Head', R('Z',yaw[i])@R('X',-pitch[i]), f); pose('Jaw', Matrix(P.HEAD_R.tolist())@R('X',jaw[i])@Matrix(P.HEAD_R.T.tolist()), f)
    pose('UpArm_R', R('Z',-armR[i]*.60)@R('Y',-armR[i]*.62), f); pose('Fore_R', R('Y',wave[i])@R('X',-armR[i]*.25), f)
    pose('UpArm_L', R('Z',armL[i]*.7)@R('Y',armL[i]*.35), f); pose('Fore_L', R('Z',armL[i]*.3), f)
    for k in range(1,6): pose(f'Tail{k}', R('Z',tail[i]*(.35 if k < 3 else 1.1)*math.cos(k*.5)), f)
    for t, sx in (('L',1),('R',-1)):
        w = D.objects[f'Wing_Pivot_{t}']
        if f == 1: w['b'] = [x for r_ in w.matrix_basis for x in r_]
        b = Matrix([w['b'][j:j+4] for j in range(0,16,4)]); w.rotation_mode = 'QUATERNION'
        # turn about the chest's own rest axes, so 'flap' stays a flap
        bm = (arm.data.bones['Chest'].matrix_local@Matrix.Translation((0,arm.data.bones['Chest'].length,0))@w.matrix_parent_inverse).to_3x3()
        q = (bm.inverted()@R('Z',sx*wing[i])@R('Y',-sx*wlift[i])@bm@b.to_3x3()).to_quaternion(); w.rotation_quaternion = q; w.keyframe_insert('rotation_quaternion', frame=f)
        # lid: 0 open (hidden in the head) .. 1 closed
        edge = lid[i]*106-54; LIDS[t].rotation_euler = (math.radians(edge), 0, 0); LIDS[t].keyframe_insert('rotation_euler', index=0, frame=f)
        kb = D.objects[f'Brow_{t}'].data.shape_keys.key_blocks
        for n_, c_ in (('Fierce',fierce),('Raise',raise_)): kb[n_].value = max(0,c_[i]); kb[n_].keyframe_insert('value', frame=f)
    kb = body.data.shape_keys.key_blocks; kb['Inhale'].slider_min = -1
    for n_, c_ in (('Inhale',inhale),('Puff',puff)): kb[n_].value = c_[i]; kb[n_].keyframe_insert('value', frame=f)
    for n_, l in LG.items(): l.energy = E0[n_]*(dim[i] if n_ != 'Rim_L' else .5+.5*dim[i]); l.keyframe_insert('energy', frame=f)
    bg.default_value = bg0*dim[i]; bg.keyframe_insert('default_value', frame=f)

# ------------------------------------------------------------------ camera: vertical, slightly low
c = D.cameras.new('Cam_Fire'); c.lens = 72; cam = D.objects.new('Cam_Fire', c); D.collections['Studio'].objects.link(cam); scene.camera = cam
loc = Vector((-.42,-9.6,1.05)); aim = Vector((-.39,0,1.36)); cam.rotation_euler = (aim-loc).to_track_quat('-Z','Y').to_euler(); cam.location = loc
sh = np.stack([wob(.006),wob(.006)],1)*fire[:,None]
for i, f in enumerate(F_): cam.location = loc+Vector((sh[i,0],0,sh[i,1])); cam.keyframe_insert('location', frame=int(f))
r = scene.render; r.resolution_x, r.resolution_y = 720, 1280

# ------------------------------------------------------------------ fire lights follow the mouth, and motion is exported for the flame renderer
HM = []; CM = []
fk = np.clip(fire,0,1)*(1+.16*np.sin(F_*2.1)+.10*np.sin(F_*3.7+1))
glow = curve((1,0),(17,0),(22,.55),(24,1),(50,1),(55,.25),(60,0),(72,0))
for i, f in enumerate(F_):
    scene.frame_set(int(f)); hm = root.matrix_world@arm.matrix_local@pb['Head'].matrix@arm.data.bones['Head'].matrix_local.inverted(); HM.append(np.array(hm)); CM.append(np.array(cam.matrix_world))
    for (o, en), dist, dz in zip(fl, (-.02,.50,1.0,1.55), (0,.02,.10,.25)):
        o.location = hm@Vector(P.head_to_world([0,-.50-dist,-.265-.05*dist]))+Vector((0,0,dz)); o.keyframe_insert('location', frame=int(f))
        o.data.energy = en*(glow[i] if dist < .1 else fk[i]); o.data.keyframe_insert('energy', frame=int(f))
np.savez(motion, head=np.array(HM), cam=np.array(CM), lens=c.lens, sensor=c.sensor_width, fire=fire, dim=dim, N=N)
scene.frame_set(1); vl = scene.view_layers[0]; vl.use_pass_z = True
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('rigged', len(BN), 'bones, saved', out)
