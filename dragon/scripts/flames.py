"""Volumetric cartoon fire, smoke and sparks, composited in linear light over the dragon render.
usage: flames.py <motion.npz> <exr prefix> <out prefix> <out width> <frame,frame | start:step>"""
import sys, math, numpy as np, OpenEXR, os
from numba import njit, prange
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
from skimage import io, transform
sys.path.insert(0, __file__.rsplit('/',1)[0]); import params as P
FPS = 24.; V0, DRAG, RISE, LIFE = 5.7, 2.8, 1.3, .46          # units/s, 1/s, units/s^2, s

@njit(inline='always')
def h3(i,j,k):
    n = (i*374761393+j*668265263+k*2147483647) & 0xffffffff; n = ((n^(n>>13))*1274126177) & 0xffffffff; return ((n^(n>>16)) & 0xffff)/65535.
@njit
def noise(x,y,z):
    i=math.floor(x); j=math.floor(y); k=math.floor(z); x-=i; y-=j; z-=k; i=int(i); j=int(j); k=int(k)
    u=x*x*x*(x*(6*x-15)+10); v=y*y*y*(y*(6*y-15)+10); w=z*z*z*(z*(6*z-15)+10); r=0.
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): r+=(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)*h3(i+a,j+b,k+c)
    return r
@njit
def fbm(x,y,z,o):
    s=0.; a=.5; t=0.
    for _ in range(o): s+=a*noise(x,y,z); t+=a; a*=.5; x=x*2.03+17.1; y=y*2.03+3.7; z=z*2.03+9.2
    return s/t
@njit(parallel=True)
def splat(lo,h,n,C,R,A,E):
    """grid of soft union (g0), age (g1) and emission time (g2)"""
    g=np.zeros((n[0],n[1],n[2],3),np.float32)
    for i in prange(n[0]):
        x=lo[0]+i*h
        for j in range(n[1]):
            y=lo[1]+j*h
            for k in range(n[2]):
                z=lo[2]+k*h; m=0.; w=0.; a=0.; e=0.
                for q in range(len(C)):
                    d=(x-C[q,0])**2+(y-C[q,1])**2+(z-C[q,2])**2; r2=R[q]*R[q]
                    if d<r2*1.9:
                        f=1-d/(r2*1.9); f2=f*f; m=max(m,f); ww=f2*f2; w+=ww; a+=ww*A[q]; e+=ww*E[q]
                if w>1e-9: g[i,j,k,0]=m; g[i,j,k,1]=a/w; g[i,j,k,2]=e/w
    return g
@njit(inline='always')
def tri(g,x,y,z,o):
    i=int(x); j=int(y); k=int(z)
    if x<0 or y<0 or z<0 or i>=g.shape[0]-1 or j>=g.shape[1]-1 or k>=g.shape[2]-1: o[0]=0.; return
    u=x-i; v=y-j; w=z-k; s0=0.; s1=0.; s2=0.; sw=1e-9
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                q=(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w); f=g[i+a,j+b,k+c,0]; s0+=q*f
                if f>0: s1+=q*g[i+a,j+b,k+c,1]; s2+=q*g[i+a,j+b,k+c,2]; sw+=q
    o[0]=s0; o[1]=s1/sw; o[2]=s2/sw
RAMP=np.array([[0,.42,.008,.0],[.16,.86,.040,.002],[.34,1.0,.150,.004],[.54,1.0,.400,.014],[.76,1.0,.720,.090],[1.0,1.0,.960,.560]])   # display colours
@njit
def ramp(h):
    h=min(max(h,0.),1.)
    for i in range(len(RAMP)-1):
        if h<=RAMP[i+1,0]:
            t=(h-RAMP[i,0])/(RAMP[i+1,0]-RAMP[i,0]); t=t*t*(3-2*t); return RAMP[i,1]+(RAMP[i+1,1]-RAMP[i,1])*t, RAMP[i,2]+(RAMP[i+1,2]-RAMP[i,2])*t, RAMP[i,3]+(RAMP[i+1,3]-RAMP[i,3])*t
    return RAMP[-1,1],RAMP[-1,2],RAMP[-1,3]
@njit(parallel=True)
def march(W,H,cam,ty,Z,g,lo,h,m,d,e1,e2,step,kind,amb):
    out=np.zeros((H,W,4),np.float32); hi=lo+(np.array(g.shape[:3])-1)*h; tx=ty*W/H
    for py in prange(H):
        o=np.zeros(3); oa=np.zeros(3)
        for px in range(W):
            cx=((px+.5)/W*2-1)*tx; cy=(1-(py+.5)/H*2)*ty
            dx=cam[0,0]*cx+cam[0,1]*cy-cam[0,2]; dy=cam[1,0]*cx+cam[1,1]*cy-cam[1,2]; dz=cam[2,0]*cx+cam[2,1]*cy-cam[2,2]   # unit planar depth
            t0=0.; t1=Z[py,px]
            for a,(ro,rd) in enumerate(((cam[0,3],dx),(cam[1,3],dy),(cam[2,3],dz))):
                q0=(lo[a]-ro)/rd; q1=(hi[a]-ro)/rd; t0=max(t0,min(q0,q1)); t1=min(t1,max(q0,q1))
            if t1<=t0: continue
            T=1.; r=0.; gg=0.; b=0.; hm=-1.; fm=0.; t=t0+step*h3(px,py,7)
            while t<t1 and (T>.01 or kind==0):
                x=cam[0,3]+dx*t; y=cam[1,3]+dy*t; z=cam[2,3]+dz*t
                tri(g,(x-lo[0])/h,(y-lo[1])/h,(z-lo[2])/h,o)
                if o[0]>0:
                    qx=x-m[0]; qy=y-m[1]; qz=z-m[2]; al=qx*d[0]+qy*d[1]+qz*d[2]
                    if kind==0:
                        sc=1/(.085+.25*o[1]); u=(qx*e1[0]+qy*e1[1]+qz*e1[2])*sc; v=(qx*e2[0]+qy*e2[1]+qz*e2[2])*sc; w=-o[2]*6.2
                        wx=fbm(u*.7+5,v*.7,w*.9,2)-.5; n=fbm(u*1.05+wx*1.9,v*1.05-wx*1.6,w+wx*.5,3)
                        age=o[1]; n=min(max((n-.28)/.44+.55*age*(fbm(u*2.9+9,v*2.9,w*2.1,2)-.5),0.),1.15)        # streaks along the flow, 0..1
                        f=o[0]-(.12+1.02*age)*n-max(0.,age-.45)*.62-max(0.,age-.68)*3.0
                        if f>0:
                            heat=min(1.,f*1.75)*(1.24-.96*age)-.10; dens=min(1.,f*5.)*(1.6+30.*max(heat,0.)**1.7)
                            hm=max(hm,heat); fm=max(fm,f)
                            a=1-math.exp(-dens*step); c0,c1,c2=ramp(heat); r+=T*a*c0; gg+=T*a*c1; b+=T*a*c2; T*=1-a
                    else:
                        n=fbm(x*7.5,y*7.5,z*7.5-o[2]*2,3); f=o[0]-.55*n-.50*o[1]
                        if f>0:
                            tri(g,(x-lo[0]-.05)/h,(y-lo[1]-.07)/h,(z-lo[2]+.10)/h,oa); lit=min(max(.55+1.5*(o[0]-oa[0]),0.),1.)
                            a=1-math.exp(-min(1.,f*5)*9.*(1-o[1])**1.3*step); r+=T*a*(.30+.62*lit)*amb; gg+=T*a*(.29+.60*lit)*amb; b+=T*a*(.42+.52*lit)*amb; T*=1-a
                t+=step
            if kind==0 and fm>0:         # cartoon layers: hottest tongue along the ray, softened with a little true volume
                A=min(max(fm/.13,0.),1.); A=A*A*(3-2*A); c0,c1,c2=ramp(hm*1.04-.03); q=1-T+1e-6; k=.74
                r=A*(k*c0+(1-k)*r/q); gg=A*(k*c1+(1-k)*gg/q); b=A*(k*c2+(1-k)*b/q); T=1-A
            out[py,px,0]=r; out[py,px,1]=gg; out[py,px,2]=b; out[py,px,3]=1-T
    return out

def neutral(c):
    """Khronos PBR Neutral, same look as the Blender scene"""
    c = np.maximum(c, 0); x = c.min(-1, keepdims=True); c = c-np.where(x < .08, x-6.25*x*x, .04); pk = c.max(-1, keepdims=True); s = .8-.04; d = 1-s
    np_ = np.where(pk < s, pk, 1-d*d/(np.maximum(pk,s)+d-s)); c2 = c*np_/np.maximum(pk,1e-6); g = 1-1/(.15*(pk-np_)+1); return np.where(pk < s, c, c2*(1-g)+np_*g)
def srgb(c): c = np.clip(c,0,1); return np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)
def load(p):
    with OpenEXR.File(p) as f:
        ch = {k: v for p_ in f.parts for k, v in p_.channels.items()}; a = next(v for k, v in ch.items() if 'Combined' in k).pixels; zz = next(v for k, v in ch.items() if 'Depth' in k).pixels
        return a[...,:3].astype(np.float32), (zz if zz.ndim == 2 else zz[...,0]).astype(np.float64)

class Motion:
    def __init__(s, p):
        m = np.load(p); s.head, s.cam, s.fire, s.dim, s.N = m['head'], m['cam'], m['fire'], m['dim'], int(m['N']); s.ty = 18/float(m['lens'])
    def lerp(s, A, f): f = min(max(f,1),s.N)-1; i = min(int(f), s.N-2); u = f-i; return A[i]*(1-u)+A[i+1]*u
    def pt(s, p, f): return s.lerp(s.head, f)@np.r_[P.head_to_world(p),1]
    def mouth(s, f):
        a = s.pt([0,-.40,-.262], f)[:3]; b = s.pt([0,-1.40,-.315], f)[:3]; return a, (b-a)/np.linalg.norm(b-a)
SUB = 10
def fire_puffs(M, f):
    rng = np.random.default_rng(11); C, R_, A, E = [], [], [], []
    for i in range(int(22*SUB), int(56*SUB)):
        fe = i/SUB; j = rng.normal(size=6); u = rng.random(); pw = float(M.lerp(M.fire, fe)); tau = (f-fe)/FPS; life = LIFE*(.72+.5*u)*(.22+.78*pw)
        if pw < .04 or tau < 0 or tau > life: continue
        m, d = M.mouth(fe); a = tau/life; dist = V0*(.55+.45*pw)*(.88+.24*rng.random())*(1-math.exp(-DRAG*tau))/DRAG if False else V0*(.55+.45*pw)*(.90+.20*(math.sin(i*12.9898)*43758.5453 % 1))*(1-math.exp(-DRAG*tau))/DRAG
        dd = d+j[:3]*.062; dd /= np.linalg.norm(dd)
        C.append(m+dd*dist+np.array([0,0,RISE*tau*tau*1.6])+j[3:]*.030*a); R_.append((.054+.390*a**1.32)*(.80+.35*abs(j[0])**.5)*(.40+.60*pw)); A.append(a); E.append(fe/FPS)
    return map(np.array, (C, R_, A, E))
def smoke_puffs(M, f):
    rng = np.random.default_rng(5); C, R_, A, E = [], [], [], []
    for i, fe in enumerate(np.arange(54.5, 60, .4)):
        j = rng.normal(size=3); tau = (f-fe)/FPS; life = .34+.10*rng.random()
        if tau < 0 or tau > life: continue
        m, d = M.mouth(fe); m = m+d*.33; a = tau/life; C.append(m+d*(.95*(1-math.exp(-4*tau)))+np.array([-.45*tau,0,.60*tau+.4*tau*tau])+j*.022*(1+2*a)); R_.append(.055+.135*a**.7); A.append(a); E.append(fe/FPS)
    return map(np.array, (C, R_, A, E))
def volume(M, f, W, H, Z, puffs, kind, h, step):
    C, R_, A, E = puffs
    if len(C) == 0: return np.zeros((H,W,4),np.float32)
    lo = (C-R_[:,None]*1.45).min(0); hi = (C+R_[:,None]*1.45).max(0); n = np.ceil((hi-lo)/h).astype(int)+2; g = splat(lo,h,n,C,R_,A,E)
    m, d = M.mouth(f); e1 = np.cross(d,[0,0,1.]); e1 /= np.linalg.norm(e1); return march(W,H,M.lerp(M.cam,f),M.ty,Z,g,lo,h,m,d,e1,np.cross(d,e1),step,kind,float(.55+.45*M.lerp(M.dim,f)))
def sparks(M, f, W, H, Z, img):
    rng = np.random.default_rng(21); cam = np.linalg.inv(M.lerp(M.cam, f)); s = H/2/M.ty
    def proj(p): q = cam@np.r_[p,1]; return W/2+q[0]/-q[2]*s, H/2-q[1]/-q[2]*s, -q[2]
    for i in range(150):
        fe = 23+rng.random()*30; r = rng.normal(size=3); r2 = rng.random(4); tau = (f-fe)/FPS; life = .35+.55*r2[0]
        if tau < 0 or tau > life: continue
        m, d = M.mouth(fe); dd = d+r*.17; sp = 3.2+3.4*r2[1]; k = 2.6
        pos = lambda t: m+dd*sp*(1-math.exp(-k*t))/k+np.array([.05*math.sin(9*t+i),0,.9*t*t+.06*math.sin(7*t+2*i)])
        x0, y0, z0 = proj(pos(max(0,tau-.022))); x1, y1, z1 = proj(pos(tau)); a = tau/life; rad = max(.8, W*(.0011+.0016*r2[2])*(1-.6*a)); L = max(1, int(math.hypot(x1-x0,y1-y0)/rad*1.5)); I = 2.6*(1-a)**.8*(.6+.4*math.sin(40*tau+i))
        xi, yi = int(x1), int(y1)
        if not (0 <= xi < W and 0 <= yi < H) or Z[min(Z.shape[0]-1,int(yi*Z.shape[0]/H)), min(Z.shape[1]-1,int(xi*Z.shape[1]/W))] < z1: continue
        for t in np.linspace(0,1,L+1):
            x, y = x0+(x1-x0)*t, y0+(y1-y0)*t; q = int(3*rad)+1; X0, X1, Y0, Y1 = max(0,int(x)-q), min(W,int(x)+q+1), max(0,int(y)-q), min(H,int(y)+q+1)
            if X0 >= X1 or Y0 >= Y1: continue
            yy, xx = np.mgrid[Y0:Y1,X0:X1]; w = np.exp(-((xx+.5-x)**2+(yy+.5-y)**2)/(rad*rad))*I*(.25+.75*t)/(1+.25*L); img[Y0:Y1,X0:X1] += w[...,None]*np.array([1.,.42,.08])

def compose(M, f, exr, W, q=2):
    base, z = load(exr); H = W*16//9; h0, w0 = z.shape
    if w0 != W: base = np.stack([transform.resize(base[...,c], (H,W), order=3, preserve_range=True) for c in range(3)], -1)
    w2, h2 = W//q, H//q; yi = ((np.arange(h2)+.5)*h0/h2).astype(int); xi = ((np.arange(w2)+.5)*w0/w2).astype(int); zs = z[np.ix_(yi,xi)]
    fi = volume(M, f, w2, h2, zs, fire_puffs(M,f), 0, .028, .020); sm = volume(M, f, w2, h2, zs, smoke_puffs(M,f), 1, .018, .012)
    up = lambda a: np.maximum(np.stack([transform.resize(a[...,c], (H,W), order=1, preserve_range=True) for c in range(a.shape[-1])], -1), 0).astype(np.float32)
    fi = up(gaussian_filter(fi,(.45,.45,0))); sm = up(gaussian_filter(sm,(.8,.8,0))); hot = fi[...,:3].copy(); sparks(M, f, W, H, z, hot); s = W/1080
    c = np.clip(neutral(base*(1-sm[...,3:])+sm[...,:3]),0,1)*(1-fi[...,3:])+np.minimum(hot,1.2)      # fire keeps its own display colours
    if hot.max() > 0:
        sml = hot[::4,::4]; bl = sum(k*gaussian_filter(sml,(sg*s/4,sg*s/4,0)) for k, sg in ((.16,8),(.15,30),(.16,110))); bl = np.stack([transform.resize(bl[...,k],(H,W),order=1,preserve_range=True) for k in range(3)],-1); c = 1-(1-np.clip(c,0,1))*(1-np.clip(bl,0,1))
    return (srgb(c)*255+np.random.default_rng(f).random((H,W,1))-.5).round().clip(0,255).astype(np.uint8)
if __name__ == '__main__':
    mo, ex, out, w, fr = sys.argv[-5:]; M = Motion(mo); fr = range(int(fr.split(':')[0]), M.N+1, int(fr.split(':')[1])) if ':' in fr else [int(x) for x in fr.split(',')]
    for f in fr: io.imsave(f'{out}{f:04d}.png', compose(M, f, f'{ex}{f:04d}.exr', int(w)), check_contrast=False); print('composited', f, flush=True)
