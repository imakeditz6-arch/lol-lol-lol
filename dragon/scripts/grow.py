"""Body growing out of a ball of clay, one mesh per frame.  usage: grow.py <voxel> <out dir> <start:step>"""
import sys, math, os, numpy as np
from numba import njit, prange
sys.path.insert(0, __file__.rsplit('/',1)[0])
import params as P
from sculpt import (smin, smax, sstep, ell, ball, rcone, poly2, eye_ap, ear, belly2, repair, surface_nets,
                    HC, HRT, EC, EB, LID_R, MAX_Y, MR, TL, AW, AR, CW, CR, FG, TO, FX, FY)
FPS = 24
# part: (start s, length s)   -- the real build order
TIMES = dict(ball=(0,.45), torso=(.55,.70), neck=(.95,.60), skull=(1.45,.70), snout=(2.05,.60), legs=(2.60,.55), toes=(3.00,.40), armw=(3.30,.60), armr=(3.50,.60),
             fingers=(4.00,.45), tail=(4.35,.80), ears=(5.00,.55), sockets=(5.50,.55), mouth=(6.00,.55), belly=(6.45,.60))
KEYS = list(TIMES); END = 7.1
def ease(u, over=.0):
    u = np.clip(u, 0, 1); s = u*u*(3-2*u); return s+over*np.sin(np.pi*u)*u*(1-u)*4
def growth(t):
    G = np.array([ease((t-a)/l) for a, l in TIMES.values()], float); return G
@njit
def partial(x,y,z,C,g):
    n=len(C)-1; L=g*n; d=1e3
    for i in range(n):
        if i>=L: break
        u=min(L-i,1.0); sh=1.0-.25*(1-g)
        r2=(C[i,3]+(C[i+1,3]-C[i,3])*u)*sh
        d=min(d,rcone(x,y,z,C[i,0],C[i,1],C[i,2],C[i,3]*sh,C[i,0]+(C[i+1,0]-C[i,0])*u+1e-6,C[i,1]+(C[i+1,1]-C[i,1])*u,C[i,2]+(C[i+1,2]-C[i,2])*u,r2))
    return d
@njit
def headG(x,y,z,G):
    s=G[3]; ax=abs(x)
    if s<.02: return 1e3
    zb=-.40; q=1/s; A=ell(x*q,y*q,(z-zb)*q+zb,0,.04,.06,.50,.46,.43)*s
    gs=G[12]; ap,r=eye_ap(ax,y,z)
    if gs>0:
        r2=math.sqrt((x+EC[0])**2+(y-EC[1])**2+(z-EC[2])**2) if x>0 else math.sqrt((x-EC[0])**2+(y-EC[1])**2+(z-EC[2])**2)
        A=smin(A,smin(r-LID_R,r2-LID_R,.04)+(1-gs)*.12,.095); A=smax(A,-(ap+(1-gs)*.16),.020)
    d=A; gn=G[4]
    if gn>0:
        yy=y-(1-gn)*.22
        B=smin(ell(x,yy,z,.25,-.16,-.13,.25,.25,.21),ell(x,yy,z,-.25,-.16,-.13,.25,.25,.21),.10)
        B=smin(B,ell(x,yy,z,0,-.41,-.120,.290,.275,.165),.11)
        B=smin(B,ell(x,yy,z,0,-.32,-.285,.235,.25,.145),.07)
        B=smin(B,smin(ball(x,yy,z,.090,-.600,-.022,.064),ball(x,yy,z,-.090,-.600,-.022,.064),.05),.075)+(1-gn)*.10
        k=.045+.130*sstep(.0,.15,ap); k=.175+(k-.175)*gs
        d=smin(A,B,k)
    ge=G[11]
    if ax>.25 and ge>.03:
        q=1/ge; o,i=ear(EB[0]+(ax-EB[0])*q,EB[1]+(y-EB[1])*q,EB[2]+(z-EB[2])*q)
        d=smin(d,o*ge,.085*ge); d=smax(d,-i*ge,.018*ge)
    gm=G[13]
    if gm>0:
        d=smax(d,-(ell(ax,y,z,.098,-.660,-.002,.021,.030,.015)+(1-gm)*.03),.018)
        if y<-.08 and ax<.42 and -.65<z<.15:
            ry=-(y+MAX_Y); rho=math.sqrt(x*x+ry*ry); mo=1.0
            if ry>.02:
                m2=(poly2(MR*math.atan2(x,ry),z)-.011)*max(rho/MR,.5)
                d-=gm*.010*math.exp(-(m2/.030)**2)*sstep(.18,.30,rho)
                mo=max(m2+(1-gm)*.075,.13+(1-gm)*.25-rho)
            d=smax(d,-mo,.026)
    return d
@njit
def field(x,y,z,G):
    g0=G[0]; gt=G[1]
    d=ball(x,y,z,0,.03,.43*g0+.002,.42*g0)
    if gt>0:
        t=ell(x,y,z,0,.03,.56,.445,.40,.42); d=d+(t-d)*gt
    gn=G[2]
    if gn>0:
        lo=(1-gn)*.45
        d=smin(d,ell(x,y,z+lo,0,.0,.90,.31,.28,.32),.22); d=smin(d,rcone(x,y,z+lo,0,.02,1.0,.235,0,-.03,1.42,.25),.14)
    if G[14]>0 and y<.05 and abs(x)<.45:
        b=belly2(x,z)
        if b<.03:
            m=sstep(.012,-.022,b)*sstep(.05,-.08,y)*sstep(0,.35,G[14]*1.35-(1.45-z)/1.45)
            f=(z+.30*x*x)/.108; f=f-math.floor(f); d-=m*(.002+.021*smax(1-abs(2*f-1)**3.4,.16,.22))
    qx=x-HC[0]; qy=y-HC[1]; qz=z-HC[2]
    if G[3]>=.02:
        h=headG(HRT[0,0]*qx+HRT[0,1]*qy+HRT[0,2]*qz,HRT[1,0]*qx+HRT[1,1]*qy+HRT[1,2]*qz,HRT[2,0]*qx+HRT[2,1]*qy+HRT[2,2]*qz,G); d=smin(d,h,.09)
    if G[10]>0:
        k=.13+(.008-.13)*sstep(.25,.60,ball(x,y,z,TL[0,0],TL[0,1],TL[0,2],0.0)); d=smin(d,partial(x,y,z,TL,G[10]),k)
    ax=abs(x)
    if G[5]>0:
        g=G[5]; s=1.0 if x>0 else -1.0; l=ell(ax,y,z,.280,-.02,.31,.19,.225,.245)+(1-g)*.20
        gf=min(max((g-.35)/.65,0.0),1.0); l=smin(l,ell(ax,y-(1-gf)*.16,z-(1-gf)*.10,FX-(1-gf)*.05,FY,.09,.150,.235,.112)+(1-gf)*.12,.08); t=1e3
        if G[6]>0:
            for i in range(3): t=smin(t,ball(ax,y,z,TO[i,0],TO[i,1],TO[i,2],TO[i,3])+(1-G[6])*.07,.012)
        d=smin(d,smin(l,t,.030),.060)
    for w in range(2):
        g=G[7+w]
        if g<=0: continue
        A=AW if w==0 else AR; C=CW if w==0 else CR; l=partial(x,y,z,C,g)
        if G[9]>0 and ball(x,y,z,A[3,0],A[3,1],A[3,2],.42)<0:
            t=1e3; u=.25+.75*G[9]
            for i in range(4*w,4*w+4):
                t=smin(t,rcone(x,y,z,FG[i,0],FG[i,1],FG[i,2],FG[i,3]*u,FG[i,0]+(FG[i,4]-FG[i,0])*G[9]+1e-6,FG[i,1]+(FG[i,5]-FG[i,1])*G[9],FG[i,2]+(FG[i,6]-FG[i,2])*G[9],FG[i,7]*u),.010)
            l=smin(l,t,.032)
        k=.075+(.006-.075)*sstep(.10,.30,ball(x,y,z,A[0,0],A[0,1],A[0,2],0.0)); d=smin(d,l,k)
    return smax(d,.004-z,.030)
@njit(parallel=True)
def sample(o,h,nx,ny,nz,B,G):
    g=np.empty((nx*B+1,ny*B+1,nz*B+1),np.float32); half=B*h*.5; diag=half*1.7320508
    for bi in prange(nx+1):
        for bj in range(ny+1):
            for bk in range(nz+1):
                i1=min(bi*B+B,nx*B+1); j1=min(bj*B+B,ny*B+1); k1=min(bk*B+B,nz*B+1)
                c=field(o[0]+bi*B*h+half,o[1]+bj*B*h+half,o[2]+bk*B*h+half,G); far=abs(c)>diag*1.9+.06
                for i in range(bi*B,i1):
                    for j in range(bj*B,j1):
                        for k in range(bk*B,k1): g[i,j,k]=c if far else field(o[0]+i*h,o[1]+j*h,o[2]+k*h,G)
    return g
@njit(parallel=True)
def project(V,steps,G):
    N=np.empty_like(V); e=6e-4
    for i in prange(len(V)):
        x,y,z=V[i]
        for s in range(steps):
            d=field(x,y,z,G)
            gx=(field(x+e,y,z,G)-field(x-e,y,z,G))/(2*e); gy=(field(x,y+e,z,G)-field(x,y-e,z,G))/(2*e); gz=(field(x,y,z+e,G)-field(x,y,z-e,G))/(2*e)
            g2=gx*gx+gy*gy+gz*gz+1e-9; q=min(max(d/g2,-.006),.006); x-=q*gx; y-=q*gy; z-=q*gz
        l=math.sqrt(g2); N[i,0]=gx/l; N[i,1]=gy/l; N[i,2]=gz/l; V[i,0]=x; V[i,1]=y; V[i,2]=z
    return N
def build(t,h):
    import scipy.sparse as ss
    G=growth(t); lo=np.array([-1.08,-0.90,-0.04]); hi=np.array([1.15,1.02,2.30]); B=6; n=np.ceil((hi-lo)/(h*B)).astype(int)
    g=sample(lo,h,n[0],n[1],n[2],B,G).astype(np.float64); repair(g); V,Q=surface_nets(g,lo,h)
    e=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); e=np.vstack([e,e[:,::-1]]); M=ss.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2); M.data[:]=1; deg=np.asarray(M.sum(1)).ravel()
    N=project(V,2,G)
    for it in range(4): d=(M@V)/deg[:,None]-V; d-=(d*N).sum(1)[:,None]*N; V=V+.55*d; N=project(V,1,G)
    return V.astype(np.float32),Q.astype(np.int32),N.astype(np.float32)
if __name__=='__main__':
    h=float(sys.argv[1]); out=sys.argv[2]; a,s=map(int,sys.argv[3].split(':')); nf=int(round(END*FPS))+1
    for f in range(a,nf,s):
        V,Q,N=build(max(f,1)/FPS,h); np.savez(f'{out}/g{f:04d}.npz',V=V,Q=Q,N=N)
    print('done',a,flush=True)
