"""Everything that grows on the hide (horns, spikes, teeth, claws, eyes, tongue) + bones and weights.  usage: DRAGON=n dbuild.py <skin.npz> <out.npz>"""
import sys, math, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, __file__.rsplit('/',1)[0]); import dp as P
from dp import norm, catmull, h2w
H = P.H; rng = np.random.default_rng(3+P.VAR); ss = lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ---------------------------------------------------------------- bones: spine pieces in order head -> tail
S = P.SPINE; s_of_y = lambda y: float(np.interp(y, S[:,0], np.arange(len(S)))); s_of_arc = lambda a: float(np.interp(a, S[:,5], np.arange(len(S)))); arc = lambda s: float(np.interp(s, np.arange(len(S)), S[:,5])); pos = lambda s: np.array([0, np.interp(s, np.arange(len(S)), S[:,0]), np.interp(s, np.arange(len(S)), S[:,1])])
NN, NT = 7, 13
cut = [s_of_y(P.HEAD_O[1])]; a0, a1 = arc(cut[0]), arc(s_of_y(-1.55)); cut += [s_of_arc(a0+(a1-a0)*i/NN) for i in range(1, NN+1)]; cut += [s_of_y(y) for y in (-.60,.10,.80,1.70)]
a0, a1 = arc(cut[-1]), arc(len(S)-1); cut += [s_of_arc(a0+(a1-a0)*(1-(1-i/NT)**1.12)) for i in range(1, NT)]
SPB = ['head']+[f'n{NN-i}' for i in range(NN)]+['chest','sp2','sp1','pelvis']+[f't{i+1}' for i in range(NT)]
J = {'pelvis': pos(s_of_y(1.25))}; PAR = {'pelvis': None}; fw = SPB[:SPB.index('pelvis')][::-1]; prev = 'pelvis'
for b in fw: J[b] = pos(cut[SPB.index(b)]); PAR[b] = prev; prev = b
prev = 'pelvis'
for i in range(NT): b = f't{i+1}'; J[b] = pos(cut[SPB.index(b)-1]); PAR[b] = prev; prev = b
J['jaw'] = h2w([0, P.JH[0], P.JH[1]]); PAR['jaw'] = 'head'
for sd, sx in (('L',1),('R',-1)):
    m = np.array([sx,1,1.])
    for nm, C, root in (('f',P.FORE,'chest'),('h',P.HIND,'pelvis')):
        pv = root
        for k, q in enumerate(('u','l','m','t')): b = f'{nm}{sd}{q}'; J[b] = C[k,:3]*m; PAR[b] = pv; pv = b
    pv = 'chest'
    for k, q in enumerate(('u','l','h')): b = f'w{sd}{q}'; J[b] = P.WING[k,:3]*m; PAR[b] = pv; pv = b
BN = []                                         # parents first
def put(b):
    if b in BN: return
    if PAR[b]: put(PAR[b])
    BN.append(b)
for b in J: put(b)
IX = {b: i for i, b in enumerate(BN)}
# ---------------------------------------------------------------- hide weights
D = np.load(sys.argv[1]); V, N, A = D['V'].astype(float), D['N'], D['A']; n = len(V); W = np.zeros((n, len(BN)), np.float32); s = A[:,0]; cu = np.array(cut)
ends = np.r_[0, cu, len(S)-1]; hw = np.array([min(ends[i+1]-ends[i], ends[i+2]-ends[i+1])*.48 for i in range(len(cu))])
g = np.stack([ss(c-w, c+w, s) for c, w in zip(cu, hw)], 1); g = np.c_[np.ones(n), g, np.zeros(n)]
for i, b in enumerate(SPB): W[:,IX[b]] = g[:,i]-g[:,i+1]
hb = A[:,6][:,None]; W *= 1-hb; W[:,IX['head']] += hb[:,0]
jw = ss(-.030,.030,A[:,10])*hb[:,0]*(A[:,10] > -8); W[:,IX['jaw']] = jw; W[:,IX['head']] *= 1-jw
for nm, col, idx, reach in (('f',11,14,.17),('h',12,15,.17),('w',13,16,.12)):
    w = ss(-.05, reach, A[:,9]-A[:,col]); t = A[:,idx]
    if nm != 'w': low = V[:,2] < 1.35; w = np.where(low & (A[:,col] < .06), 1., w)
    if nm == 'f': w = np.where(A[:,12] < A[:,11], 0, w)
    if nm == 'h': w = np.where(A[:,11] < A[:,12], 0, w)
    qs = ('u','l','m','t') if nm != 'w' else ('u','l'); e = [ss(k-.20, k+.20, t) for k in range(1, len(qs))]
    if nm != 'w': e[2] = np.maximum(ss(2.72, 2.98, t), A[:,17]*ss(2.4,2.8,t))
    e = [np.ones(n)]+e+[np.zeros(n)]
    for sd, sx in (('L',1),('R',-1)):
        ws = np.where(V[:,0]*sx > 0, w, 0); W *= (1-ws)[:,None]
        for k, q in enumerate(qs): W[:,IX[f'{nm}{sd}{q}']] += ws*np.clip(e[k]-e[k+1],0,1)
# smooth weights a little over the surface
import scipy.sparse as sp
Q = D['Q']; e = np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); e = np.vstack([e,e[:,::-1]]); M = sp.csr_matrix((np.ones(len(e),np.float32),(e[:,0],e[:,1])),shape=(n,n)); M.data[:] = 1; M = sp.diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1)).astype(np.float32)@M; keep = (hb[:,0] < .5)[:,None]
for _ in range(14): W = np.where(keep, .4*W+.6*(M@W), W)
W /= W.sum(1, keepdims=True); K = 5; ix = np.argpartition(-W, K, 1)[:,:K]; wt = np.take_along_axis(W, ix, 1); wt /= wt.sum(1, keepdims=True); tree = cKDTree(V)
OUT = dict(skin_V=V.astype(np.float32), skin_F=Q, skin_A=A, skin_N=N, skin_ix=ix.astype(np.int32), skin_w=wt.astype(np.float32), bones=np.array(BN), parent=np.array([IX[PAR[b]] if PAR[b] else -1 for b in BN]), J=np.array([J[b] for b in BN]))
# ---------------------------------------------------------------- parts
class Bag:
    def __init__(s): s.V, s.F, s.s, s.ix, s.w, s.n = [], [], [], [], [], 0
    def add(s, V, F, a, bone=None, at=None):
        V = np.asarray(V, float); s.V.append(V); s.F.append(np.asarray(F)+s.n); s.s.append(np.asarray(a, float)); s.n += len(V)
        if bone: i = np.full((1,K), IX[bone]); w = np.r_[1., np.zeros(K-1)][None]
        else: _, k = tree.query(at); i, w = ix[k][None], wt[k][None]
        s.ix.append(np.repeat(i, len(V), 0)); s.w.append(np.repeat(w, len(V), 0))
    def out(s, nm): OUT.update({f'{nm}_V': np.vstack(s.V).astype(np.float32), f'{nm}_F': np.vstack(s.F).astype(np.int32), f'{nm}_s': np.concatenate(s.s).astype(np.float32), f'{nm}_ix': np.vstack(s.ix).astype(np.int32), f'{nm}_w': np.vstack(s.w).astype(np.float32)})
def tube(C, ra, rb=None, up=(0,0,1), m=14):
    C = np.asarray(C, float); rb = ra if rb is None else rb; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:,None]; u = norm(np.asarray(up,float)-np.dot(up,T[0])*T[0]); an = np.linspace(0,2*np.pi,m,endpoint=False); V = []
    for i in range(len(C)): u = norm(u-np.dot(u,T[i])*T[i]); w = np.cross(T[i],u); V.append(C[i]+np.outer(np.cos(an)*ra[i],w)+np.outer(np.sin(an)*rb[i],u))
    k = len(C); F = [(i*m+j, i*m+(j+1)%m, (i+1)*m+(j+1)%m, (i+1)*m+j) for i in range(k-1) for j in range(m)]; return np.vstack(V), np.array(F), np.repeat(np.linspace(0,1,k), m)
horn, tooth, claw = Bag(), Bag(), Bag(); MIR = np.array([-1,1,1.])
def both(bag, V, F, a, bone=None, at=None):
    bag.add(V, F, a, bone, at); bag.add(V*MIR, F[:,::-1], a, bone.replace('L','R',1) if bone and bone[0] in 'fhw' else bone, None if at is None else at*MIR)
def hornpath(P_, m=20, k=64, rings=26, amp=.055):
    C = catmull(P_, k); q = np.linspace(0,1,k); r = C[:,3]*(1+amp*np.sin(q*rings*2*np.pi)*np.clip((.8-q)*3,0,1)+.03*np.sin(q*rings*.37*2*np.pi)); return tube(h2w(C[:,:3]), r*P.HS, r*P.HS*.88, m=m)
if H:
    for P_ in ([[.150,.10,.215,.092],[.205,-.10,.330,.086],[.300,-.40,.440,.070],[.385,-.74,.450,.050],[.415,-1.02,.375,.028],[.395,-1.22,.270,.003]],
               [[.215,.05,.090,.064],[.320,-.13,.130,.058],[.445,-.36,.110,.042],[.505,-.60,.030,.022],[.500,-.76,-.050,.003]],
               [[.225,.03,-.070,.050],[.330,-.10,-.110,.042],[.435,-.26,-.180,.024],[.480,-.38,-.240,.003]]): both(horn, *hornpath(P_), 'head')
    for f, x, u, l in ((.28,.198,.285,.16),(.42,.182,.265,.14),(.56,.166,.225,.11),(.14,.215,.270,.17)): both(horn, *hornpath([[x-.01,f+.02,u-.03,.034],[x+.02,f-.04,u+l*.45,.024],[x+.035,f-.13,u+l*.85,.002]], 10, 14, 3, .02), 'head')
    for f, u, l in ((1.12,.175,.10),(.98,.165,.09),(.84,.180,.08),(.70,.205,.07)): horn.add(*hornpath([[0,f+.02,u-.03,.036],[0,f-.03,u+l*.5,.024],[0,f-.10,u+l,.002]], 10, 12, 3, .02), 'head')
else:
    for P_ in ([[.108,.10,.170,.060],[.145,-.12,.310,.056],[.200,-.48,.480,.047],[.215,-.92,.580,.036],[.180,-1.36,.560,.022],[.130,-1.70,.460,.003]],
               [[.160,.03,.070,.044],[.245,-.17,.090,.038],[.330,-.46,.050,.026],[.365,-.74,-.030,.014],[.355,-.90,-.090,.002]]): both(horn, *hornpath(P_), 'head')
    for i, (a, l) in enumerate(((35,.34),(8,.40),(-18,.40),(-42,.33))): a = math.radians(a); d = np.array([.62,-.78*math.cos(a),.78*math.sin(a)]); b = np.array([.185,.02-.015*i,.06-.05*i]); both(horn, *hornpath([[*b,.030],[*(b+d*l*.5+[0,0,.015]),.019],[*(b+d*l),.002]], 10, 16, 3, .02), 'head')
    horn.add(*hornpath([[0,1.26,.085,.044],[0,1.21,.20,.030],[0,1.10,.34,.002]], 14, 24, 7, .03), 'head')
    for f, x, u, l in ((.26,.155,.225,.13),(.40,.140,.205,.11),(.54,.120,.170,.09)): both(horn, *hornpath([[x-.01,f+.02,u-.025,.024],[x+.02,f-.05,u+l*.4,.016],[x+.03,f-.15,u+l*.75,.002]], 10, 14, 3, .02), 'head')
# jaw frame helper and jaw spikes
cj, sj = math.cos(P.JA), math.sin(P.JA)
def j2w(p): p = np.asarray(p,float); return h2w(np.stack([p[...,0], P.JH[0]+p[...,1]*cj+p[...,2]*sj, P.JH[1]-p[...,1]*sj+p[...,2]*cj], -1))
prf = lambda T, f, c: np.interp(f, T[:,0], T[:,c])
for f, l in (((.10,.17),(.30,.15),(.50,.13),(.72,.11),(1.10,.12)) if H else ((.08,.16),(.28,.14),(.50,.10),(1.20,.13))):
    x = prf(P.JAW,f,1)*.72; u = prf(P.JAW,f,3)+.02; C = catmull([[x,f,u,.030 if H else .020],[x*1.12,f-.05,u-l*.5,.020 if H else .013],[x*1.2,f-.13,u-l,.002]], 14); both(horn, *tube(j2w(C[:,:3]), C[:,3]*P.HS, m=10), 'jaw')
# teeth
def teeth(T, col, sgn, conv, bone, spec):
    for f, l in spec:
        x = prf(T,f,1)-(.026 if H else .019); u = prf(T,f,col)+sgn*(-.022); r = .17*l+.004; lean = rng.normal(0,.012); C = catmull([[x,f,u,r],[x+.006,f-.012+lean,u+sgn*l*.55,r*.72],[x-.004,f-.046+lean,u+sgn*l,.0012]], 12); C[:,3] = r*(1-np.linspace(0,1,12)**1.7)**.8+.0006
        both(tooth, *tube(conv(C[:,:3]), C[:,3]*P.HS, C[:,3]*P.HS*1.25, up=(0,1,0), m=10), bone)
fs = np.linspace(.40,1.33,15) if H else np.linspace(.38,1.46,18); base = .095 if H else .072
def ln(f, big): return base*(.62+.5*rng.random())+sum(a*math.exp(-((f-c)/.035)**2) for c, a in big)
teeth(P.SKULL, 3, -1, h2w, 'head', [(f, ln(f, ((1.20,.125),(1.06,.07),(.74,.055)) if H else ((1.33,.10),(1.18,.06),(.80,.045)))) for f in fs])
fj = np.linspace(.36,1.22,14) if H else np.linspace(.34,1.36,17)
teeth(P.JAW, 2, 1, j2w, 'jaw', [(f, ln(f, ((1.12,.12),(.92,.05)) if H else ((1.26,.09),(1.05,.045)))) for f in fj])
# tongue
C = catmull([[0,.05,-.05,.080],[0,.35,-.035,.092],[0,.65,-.015,.078],[0,.90,.020,.052],[0,1.04,.012,.022]] if H else [[0,.05,-.04,.052],[0,.40,-.030,.060],[0,.75,-.010,.050],[0,1.02,.030,.034],[0,1.18,.020,.012]], 40); tg = Bag(); v, F, a = tube(j2w(C[:,:3]), C[:,3]*P.HS, C[:,3]*P.HS*.42, up=P.HU, m=18); tg.add(v, F, a, 'jaw'); tg.out('tongue')
# claws on every toe, thumb claw on the wrist comes with the wing
for w, nm in ((0,'fLt'),(1,'hLt')):
    for i in range(5*w, 5*w+5):
        q = P.TOES[i]; d = norm(q[8:11]-q[4:7]); d = norm([d[0],d[1],0]); r = q[11]*.82; l = (.50 if H else .44)*(1 if i%5 < 4 else .74); b = q[8:11]-d*r*.4+np.array([0,0,r*.25]); C = np.array([b, b+d*l*.42+[0,0,.095], b+d*l*.80+[0,0,.035], b+d*l*.98+[0,0,-(b[2]-.012)]]); C = catmull(np.c_[C, [r,r*.80,r*.42,.002]], 22); both(claw, *tube(C[:,:3], C[:,3]*.80, C[:,3], m=12), nm)
# ridge along the back
def ridge(sv, h, l, t, lean, dx=0., tw=0.):
    i = sv; p = pos(i); q = lambda c: float(np.interp(i, np.arange(len(S)), S[:,c])); a = pos(min(i+1,len(S)-1))-pos(max(i-1,0)); a = norm(a); nn = np.array([0,-a[2],a[1]]); nn = nn if nn[2] > 0 or abs(a[2]) > .8 else -nn
    if np.dot(nn, [0,-.0,1.]) < 0: nn = -nn
    th = dx; base = p+nn*q(3)*math.cos(th)+np.array([1.,0,0])*q(2)*math.sin(th); out = norm(nn*math.cos(th)/q(3)+np.array([1.,0,0])*math.sin(th)/q(2)); k = 12; u = np.linspace(0,1,k); C = base-out*h*.20+np.outer(u*h*1.18,out)+np.outer(u**1.7*h*lean,a); r = (1-u**1.35)**.85+.01; v, F, z = tube(C, t*r, l*r, up=a, m=12); return v, F, z, base
sv = s_of_y(P.HEAD_O[1])+3; end = len(S)-6; c = 0
while sv < end:
    y = pos(sv)[1]; R = float(np.interp(sv, np.arange(len(S)), S[:,3])); f = ss(-3.2,-2.2,y)*(1-ss(3.,7.8,y))
    h = (.17+.30*f)*(1+.22*rng.normal()*.6)*(1. if c%2 == 0 else .72) if H else (.15+.23*f)*(1. if c%3 == 0 else .70)
    if y > 6.2: h *= .75
    v, F, z, b = ridge(sv, h, (.115+.06*f)*(1 if H else .52), (.036+.014*f)*(1 if H else .62), .55 if H else 1.05); horn.add(v, F, z, None, b)
    if H and -2.9 < y < 5.5:
        v, F, z, b = ridge(sv+.6, h*.46, .075, .030, .9, .42); both(horn, v, F, z, None, b)
        if -1.6 < y < 2.2: v, F, z, b = ridge(sv+.3, h*.36, .070, .030, 1.0, .85); both(horn, v, F, z, None, b)
    if not H and -3.3 < y < 1.5 and c%2: v, F, z, b = ridge(sv+.6, h*.5, .050, .018, 1.3, .55); both(horn, v, F, z, None, b)
    sv = s_of_arc(arc(sv)+((.19+.10*f) if H else (.15+.05*f))); c += 1
# weapon at the end of the tail
tip = pos(len(S)-3); ta = norm(pos(len(S)-1)-pos(len(S)-6)); tn = np.array([0,-ta[2],ta[1]])
if H:
    for i, (dx, dz, back, l) in enumerate(((1,.25,.0,.62),(1,-.35,-.18,.50),(.75,.9,-.30,.46),(.2,1.,-.05,.50),(.2,-1.,-.10,.42),(0,.05,.10,.66))):
        d = norm(np.array([dx,0,0])+tn*dz+ta*(1.0 if i < 5 else 9)); C = catmull(np.c_[[tip+ta*back, tip+ta*back+d*l*.5+ta*.03, tip+ta*back+d*l+ta*.16], [.075,.050,.002]], 18); v, F, z = tube(C[:,:3], C[:,3], m=12)
        (both if dx else horn.add)(*((horn,) if dx else ()), v, F, z, f't{NT}')
else:
    C = catmull(np.c_[[tip-ta*.25, tip+ta*.20, tip+ta*.55, tip+ta*1.05], [.03,.17,.12,.002]], 26); v, F, z = tube(C[:,:3], C[:,3]*.16, C[:,3], up=tn, m=16); horn.add(v, F, z*.6+.4, f't{NT}')
    for k in (1,-1): C = catmull(np.c_[[tip-ta*.1, tip+tn*k*.18+ta*.02, tip+tn*k*.34-ta*.22], [.035,.028,.002]], 14); horn.add(*tube(C[:,:3], C[:,3]*.5, C[:,3], m=10), f't{NT}')
# elbow and heel spurs
for bone, p, d, l in (('fLl', P.FORE[1,:3], [.25,1,.25], .34 if H else .24), ('hLm', P.HIND[2,:3], [.1,1,.35], .30 if H else .22), ('hLl', P.HIND[1,:3], [.45,-1,.35], .22 if H else .15), ('fLu', P.FORE[0,:3]+[.24*P.k,-.12,.05], [1,-.1,.65], .30 if H else .0)):
    if l: d = norm(d); C = catmull(np.c_[[p+d*.05, p+d*(.10+l*.6), p+d*(.12+l*1.15)+[0,0,.05]], [.07*P.k,.045*P.k,.002]], 16); both(horn, *tube(C[:,:3], C[:,3], m=10), bone)
horn.out('horn'); tooth.out('tooth'); claw.out('claw')
# eyes: centre, radius and facing
ec = np.array([.168,.452,.112]) if H else np.array([.133,.452,.090]); er = .080 if H else .066
OUT.update(eye_c=np.array([h2w(ec), h2w(ec*MIR)]), eye_r=er*P.HS, eye_f=np.array([norm(h2w(ec+[1,.38,.02])-h2w(ec)), norm(h2w((ec+[1,.38,.02])*MIR)-h2w(ec*MIR))]), eye_u=P.HU, wing=P.WING, fing=np.array(P.FING), mouth=h2w([[0,.10,-.12],[0,1.25,-.20]]), var=P.VAR, wing_root=np.array([[.30*P.k,-.35,2.85],[.42*P.k,.45,2.55],[.40*P.k,1.05,2.45]]))
np.savez(sys.argv[2], **OUT); print('bones', len(BN), 'horn', horn.n, 'teeth', tooth.n, 'claws', claw.n)
