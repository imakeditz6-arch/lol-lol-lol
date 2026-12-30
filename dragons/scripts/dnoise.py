import math, numpy as np
from numba import njit, prange
@njit(inline='always')
def h2(i,j,s): n=(i*374761393+j*668265263+s*974634777)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
@njit
def gn(x,y,s):
    i=math.floor(x); j=math.floor(y); u=x-i; v=y-j; i=int(i); j=int(j); r=0.; a=u*u*u*(u*(u*6-15)+10); b=v*v*v*(v*(v*6-15)+10)
    for p in (0,1):
        for q in (0,1): t=h2(i+p,j+q,s)*6.2831853; r+=(a if p else 1-a)*(b if q else 1-b)*(math.cos(t)*(u-p)+math.sin(t)*(v-q))
    return r*1.5
@njit
def fbm(x,y,s,o,g=.5):
    r=0.; a=1.; t=0.
    for k in range(o): r+=a*gn(x,y,s+k); t+=a; a*=g; x,y=1.62*x+1.18*y+3.1,-1.18*x+1.62*y+7.7
    return r/t
@njit
def rid(x,y,s,o,g=.52):
    r=0.; a=1.; t=0.; w=1.
    for k in range(o): n=1-abs(gn(x,y,s+k))*1.9; n=max(n,0.); n*=n; r+=a*n*w; t+=a; w=min(max(n*1.6,0.),1.); a*=g; x,y=1.62*x+1.18*y+3.1,-1.18*x+1.62*y+7.7
    return r/t
@njit(inline='always')
def ss(a,b,x): t=min(max((x-a)/(b-a),0.),1.); return t*t*(3-2*t)
@njit
def ground(x,y,k):
    """terrain height; flat fighting ground in the middle, jagged mountains around"""
    r=math.sqrt(x*x+y*y); q=(.30+.70*ss(5.,17.,r)) if k!=3 else (.22+.78*ss(13.,28.,r)); h=q*(.34*fbm(x*.33,y*.33,3,4)+.20*(rid(x*.42,y*.42,9,5)-.45)+.05*fbm(x*2.1,y*2.1,21,3)); h+=ss(13. if k!=3 else 20.,55.,r)*(4.6*rid(x*.055,y*.055,31,6)-1.2); m=ss(45.,210.,r); wx=fbm(x*.006,y*.006,51,3)*30; wy=fbm(x*.006+9,y*.006,57,3)*30
    if m>0: h+=m*(118. if k==2 else 96.)*rid((x+wx)*.0085,(y+wy)*.0085,41+7*k,9)**1.55
    return h-.02
@njit(parallel=True)
def heights(X,Y,k):
    o=np.empty(X.size)
    for i in prange(X.size): o[i]=ground(X.ravel()[i],Y.ravel()[i],k)
    return o
@njit(parallel=True)
def sky(W,H,k,gaz,gel):
    """equirect storm sky. k: 1 volcano, 2 ice, 3 battle"""
    o=np.zeros((H,W,3),np.float32); g=np.array([math.sin(gaz)*math.cos(gel),-math.cos(gaz)*math.cos(gel),math.sin(gel)])
    for j in prange(H):
        el=(.5-(j+.5)/H)*math.pi
        for i in range(W):
            az=(.5-(i+.5)/W)*2*math.pi; dx=math.cos(az)*math.cos(el); dy=math.sin(az)*math.cos(el); dz=math.sin(el); c=dx*g[0]+dy*g[1]+dz*g[2]; near=math.exp((c-1)*3.2); hot=math.exp((c-1)*16.); hz=math.exp(-max(dz,0.)*4.2)
            if k==1: r,gg,b=.020+.62*hz*near+.11*hz,.017+.150*hz*near+.030*hz,.020+.020*hz*near+.016*hz; r+=1.5*hot*hz; gg+=.42*hot*hz; b+=.06*hot*hz
            elif k==2: r,gg,b=.045+.17*hz+.26*hz*near,.070+.22*hz+.33*hz*near,.115+.29*hz+.42*hz*near; r+=.60*hot; gg+=.74*hot; b+=.92*hot
            else: r,gg,b=.030+.13*hz+.70*hz*near,.042+.105*hz+.225*hz*near,.070+.11*hz+.06*hz*near; r+=1.7*hot*hz; gg+=.62*hot*hz; b+=.14*hot*hz
            if dz>-.02:
                z=max(dz,0.)+.10; x=dx/z*.62; y=dy/z*.62; wx=fbm(x*.5+3,y*.5,71,4); wy=fbm(x*.5-7,y*.5+2,77,4); f=fbm(x*.9+1.3*wx,y*.9+1.3*wy,81,9,.56); l=fbm((x+.10*g[0])*.9+1.3*wx,(y+.10*g[1])*.9+1.3*wy,81,6,.56); d=ss(-.16,.22,f+(.07 if k!=2 else .02)); e=min(max((f-l)*3.2+.5,0.),1.); big=.55+.45*ss(-.3,.3,fbm(x*.35,y*.35,91,3))
                if k==1: cr,cg,cb=(.014+.060*e)*big+.46*near*hz*(e*.9+.1)+.06*hz*e,(.012+.050*e)*big+.105*near*hz*(e*.9+.1)+.014*hz*e,(.014+.052*e)*big+.018*near*hz*e
                elif k==2: cr,cg,cb=(.030+.135*e)*big+.24*near*e,(.042+.170*e)*big+.30*near*e,(.064+.225*e)*big+.37*near*e
                else: cr,cg,cb=(.018+.080*e)*big+.52*near*hz*(e*.9+.1)+.10*near*e,(.022+.092*e)*big+.150*near*hz*(e*.9+.1)+.05*near*e,(.032+.120*e)*big+.035*near*hz*e
                r+=(cr-r)*d*.93; gg+=(cg-gg)*d*.93; b+=(cb-b)*d*.93
            else: q=max(1+dz*3,.12); r*=q; gg*=q; b*=q
            o[j,i,0]=r; o[j,i,1]=gg; o[j,i,2]=b
    return o
