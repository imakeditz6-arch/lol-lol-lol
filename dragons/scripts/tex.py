"""Tileable reptile skin maps (R height, G per-scale random, B edge/crack mask).  usage: tex.py scales|pebble|noise"""
import sys, numpy as np, OpenEXR
from numba import njit, prange
from scipy.ndimage import gaussian_filter
N = 2048
def save(p, *ch):
    a = np.stack([c.astype(np.float32) for c in ch], -1); OpenEXR.File({'compression': OpenEXR.ZIP_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGB': a.astype(np.float16)}).write(p); print(p, a.shape, a.min((0,1)).round(2), a.max((0,1)).round(2))
@njit(parallel=True)
def scales(N, nu, nv, J):
    """overlapping keeled scales: +v is towards the tail, each row lies on top of the next"""
    H = np.zeros((N,N)); I = np.zeros((N,N)); E = np.zeros((N,N))
    for py in prange(N):
        for px in range(N):
            u = px/N*nu; v = py/N*nv; best = -1e9; bi = 0.; be = 0.
            r0 = int(np.floor(v))
            for dr in range(-3, 3):
                r = r0+dr; off = .5*(r % 2); c0 = int(np.floor(u-off))
                for dc in range(-1, 3):
                    c = c0+dc; a, b, k, q = J[r % nv, c % nu]
                    x = u-(c+off+.5+.10*(a-.5)); y = v-(r+.12*(b-.5)); s = 1.+.16*(k-.5)
                    # shield outline: wide at the root, pointed at the free end
                    yy = (y+.35)/1.85; w = .60*s*(max(1-max(yy,0.)**2.3,0.))**.62 if yy > 0 else .60*s
                    if yy < -.55 or yy > 1: continue
                    e = w-abs(x)
                    if e <= 0: continue
                    edge = min(e/.17, (1-yy)/.16, 1.); rnd = edge*(2-edge)
                    h = -r*.0+(yy*.62+.12)*(.90+.22*(q-.5))+.17*rnd+.16*np.exp(-(x/.085)**2)*min(1.,max(0.,(1-yy)*3))*(.6+.8*k)-.30
                    h += -dr*0.
                    z = h-(r-r0)*.55          # nearer the head = on top
                    if z > best: best = z; H[py,px] = h; I[py,px] = q; E[py,px] = 1-edge
    return H, I, E
@njit(parallel=True)
def pebble(N, n, J):
    H = np.zeros((N,N)); I = np.zeros((N,N)); E = np.zeros((N,N))
    for py in prange(N):
        for px in range(N):
            u = px/N*n; v = py/N*n; cu = int(u); cv = int(v); d1 = 9.; d2 = 9.; b = 0.
            for i in range(-2,3):
                for j in range(-2,3):
                    a = J[(cv+j) % n, (cu+i) % n]; dx = cu+i+.5+.80*(a[0]-.5)-u; dy = cv+j+.5+.80*(a[1]-.5)-v; d = np.sqrt(dx*dx+dy*dy)-.22*a[2]
                    if d < d1: d2 = d1; d1 = d; b = a[3]
                    elif d < d2: d2 = d
            g = min((d2-d1)/.34, 1.); H[py,px] = g*(2-g)*(.75+.35*b); I[py,px] = b; E[py,px] = 1-min((d2-d1)/.16, 1.)
    return H, I, E
def fbm(N, seed, f0=4, oc=7, ridge=False):
    r = np.random.default_rng(seed); fy, fx = np.meshgrid(np.fft.fftfreq(N)*N, np.fft.rfftfreq(N)*N, indexing='ij'); k = np.hypot(fx, fy); out = np.zeros((N,N))
    for o in range(oc):
        f = f0*2**o; w = np.exp(-((k-f)/(f*.5))**2); x = np.fft.irfft2(np.fft.rfft2(r.normal(size=(N,N)))*w, s=(N,N)); x /= x.std(); out += (1-np.abs(x)*.9 if ridge else x)*.55**o
    return (out-out.mean())/out.std()
if __name__ == '__main__':
    rng = np.random.default_rng(11); k = sys.argv[1]
    if k == 'scales':
        H, I, E = scales(N, 16, 20, rng.random((20,16,4))); H = H+.018*fbm(N, 3, 24, 5); H = gaussian_filter(H, .8, mode='wrap'); save('tex/scales.exr', (H-H.min())/np.ptp(H), I, E)
    if k == 'pebble':
        H, I, E = pebble(N, 26, rng.random((26,26,4))); H2, _, E2 = pebble(N, 78, rng.random((78,78,4))); H = H+.16*H2+.03*fbm(N, 5, 30, 5); H = gaussian_filter(H, .8, mode='wrap'); save('tex/pebble.exr', (H-H.min())/np.ptp(H), I, np.maximum(E, .4*E2))
    if k == 'noise':
        s = lambda x: np.clip(x*.18+.5, 0, 1); save('tex/noise.exr', s(fbm(N,7,3,8)), s(fbm(N,8,6,7,True)), s(fbm(N,9,16,6)))
