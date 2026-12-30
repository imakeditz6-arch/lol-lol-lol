"""Sculpt the dragon skin as a smooth implicit surface -> clean all-quad mesh.
usage: sculpt.py <voxel size> <out.npz>"""
import sys, time, math, numpy as np
from numba import njit, prange
sys.path.insert(0, __file__.rsplit('/',1)[0])
import params as P

F = np.float64
HC, HRT = P.HEAD_C.astype(F), P.HEAD_R.T.copy().astype(F)
EC, EF, EU, ES = P.EYE_C.astype(F), P.EYE_F.astype(F), P.EYE_U.astype(F), P.EYE_S.astype(F)
LID_R, AA, AB, AV = P.LID_R, P.AP_A, P.AP_B, P.AP_V
MO = P.MOUTH.astype(F); MAX_Y, MR = P.MOUTH_AXIS, P.MOUTH_RAD
EB, EA, EN, EK, EL = P.EAR_B.astype(F), P.EAR_A.astype(F), P.EAR_N.astype(F), P.EAR_C.astype(F), P.EAR_L
TL = P.TAIL.astype(F); AW, AR = P.ARMS['wave'].astype(F), P.ARMS['rest'].astype(F)
CW, CR = P.ARM_CURVE['wave'].astype(F), P.ARM_CURVE['rest'].astype(F)
FG = P.FINGERS.astype(F); TO = P.TOES.astype(F); SP = P.SPOTS.astype(F)
FX, FY = P.FOOT_X, P.FOOT_Y
TB0, TB1 = TL[:,:3].min(0)-.3, TL[:,:3].max(0)+.3

@njit(inline='always')
def smin(a,b,k):
    k*=1.5; h = max(k-abs(a-b),0.0)/k
    return min(a,b)-h*h*h*k/6
@njit(inline='always')
def smax(a,b,k): return -smin(-a,-b,k)
@njit(inline='always')
def sstep(a,b,x):
    t = min(max((x-a)/(b-a),0.0),1.0); return t*t*(3-2*t)
@njit(inline='always')
def ell(x,y,z,cx,cy,cz,rx,ry,rz):
    x-=cx; y-=cy; z-=cz
    a=x/rx; b=y/ry; c=z/rz; k0=math.sqrt(a*a+b*b+c*c)
    a/=rx; b/=ry; c/=rz; k1=math.sqrt(a*a+b*b+c*c)
    if k1<1e-9: return -min(rx,ry,rz)
    return k0*(k0-1)/k1
@njit(inline='always')
def ball(x,y,z,cx,cy,cz,r): return math.sqrt((x-cx)**2+(y-cy)**2+(z-cz)**2)-r
@njit
def rcone(x,y,z,ax,ay,az,r1,bx,by,bz,r2):
    ux=bx-ax; uy=by-ay; uz=bz-az
    l2=ux*ux+uy*uy+uz*uz; rr=r1-r2; a2=l2-rr*rr; il2=1/l2
    px=x-ax; py=y-ay; pz=z-az
    h=px*ux+py*uy+pz*uz; g=h-l2
    qx=px*l2-ux*h; qy=py*l2-uy*h; qz=pz*l2-uz*h
    x2=qx*qx+qy*qy+qz*qz; y2=h*h*l2; z2=g*g*l2
    k=np.sign(rr)*rr*rr*x2
    if np.sign(g)*a2*z2>k: return math.sqrt(x2+z2)*il2-r2
    if np.sign(h)*a2*y2<k: return math.sqrt(x2+y2)*il2-r1
    return (math.sqrt(x2*a2*il2)+h*rr)*il2-r1
@njit
def poly2(x,z):
    n=len(MO); d=(x-MO[0,0])**2+(z-MO[0,1])**2; s=1.0; j=n-1
    for i in range(n):
        ex=MO[j,0]-MO[i,0]; ez=MO[j,1]-MO[i,1]; wx=x-MO[i,0]; wz=z-MO[i,1]
        t=min(max((wx*ex+wz*ez)/(ex*ex+ez*ez),0.0),1.0)
        bx=wx-ex*t; bz=wz-ez*t; d=min(d,bx*bx+bz*bz)
        c1=z>=MO[i,1]; c2=z<MO[j,1]; c3=ex*wz>ez*wx
        if (c1 and c2 and c3) or ((not c1) and (not c2) and (not c3)): s=-s
        j=i
    return s*math.sqrt(d)

@njit
def eye_ap(ax,y,z):
    """signed size of the eyelid opening (neg = inside opening)"""
    qx=ax-EC[0]; qy=y-EC[1]; qz=z-EC[2]
    r=math.sqrt(qx*qx+qy*qy+qz*qz)+1e-9
    f=qx*EF[0]+qy*EF[1]+qz*EF[2]; u=qx*ES[0]+qy*ES[1]+qz*ES[2]; v=qx*EU[0]+qy*EU[1]+qz*EU[2]
    e=(math.sqrt((u/(r*AA))**2+((v/r-AV)/AB)**2)-1)*r*min(AA,AB)
    return max(e,0.04-f,(r-LID_R-.070)*.8), r

@njit
def leaf(a,b,n,q):
    """smooth pointed leaf; q shrinks it"""
    t=min(max(a/EL,0.0),1.0)
    w=.147*max(math.sin(math.pi*(.17+.83*t)),0.0)**.68
    return math.sqrt(b*b+n*n+(a-t*EL)**2)-max(w-q,.004)
@njit
def ear(ax,y,z):
    qx=ax-EB[0]; qy=y-EB[1]; qz=z-EB[2]
    a=qx*EA[0]+qy*EA[1]+qz*EA[2]; b=qx*EK[0]+qy*EK[1]+qz*EK[2]; n=qx*EN[0]+qy*EN[1]+qz*EN[2]
    t=a/EL
    b+=0.10*(t*t-t)                      # gentle curve
    n+=0.9*b*b-0.10*t*t                  # cupped, tip leans
    s=2.7-1.2*min(max(t,0.0),1.0)**2
    o=leaf(a,b,n*s,0.0)
    m=n-.050
    i=leaf(a,b,m*s,.036)
    return o/1.7, i/1.7

@njit
def head(x,y,z):
    """head-space distance, plus mouth-cut and inner-ear distances"""
    ax=abs(x)
    # skull with eyelids; the eye opening is cut into these only
    ap,r=eye_ap(ax,y,z)
    r2=math.sqrt((x+EC[0])**2+(y-EC[1])**2+(z-EC[2])**2) if x>0 else math.sqrt((x-EC[0])**2+(y-EC[1])**2+(z-EC[2])**2)
    A=smin(ell(x,y,z,0,.04,.06,.50,.46,.43),smin(r-LID_R,r2-LID_R,.04),.095)
    A=smax(A,-ap,.020)
    # cheeks, snout and jaw are laid over it, so they push up softly under the eyes
    B=smin(ell(x,y,z,.25,-.16,-.13,.25,.25,.21),ell(x,y,z,-.25,-.16,-.13,.25,.25,.21),.10)
    B=smin(B,ell(x,y,z,0,-.41,-.120,.290,.275,.165),.11)
    B=smin(B,ell(x,y,z,0,-.32,-.285,.235,.25,.145),.07)
    B=smin(B,smin(ball(x,y,z,.090,-.600,-.022,.064),ball(x,y,z,-.090,-.600,-.022,.064),.05),.075)
    d=smin(A,B,.045+.130*sstep(.0,.15,ap))
    ap=max(ap,A-B)                       # eyeliner belongs to the lids, not to the cheeks
    e_out,e_in=1.0,1.0
    if ax>.25:
        e_out,e_in=ear(ax,y,z)
        d=smin(d,e_out,.085)
        d=smax(d,-e_in,.018)
    # nostrils
    d=smax(d,-ell(ax,y,z,.098,-.660,-.002,.021,.030,.015),.018)
    # mouth
    mo=1.0
    if y<-.08 and ax<.42 and -.65<z<.15:
        ry=-(y+MAX_Y); rho=math.sqrt(x*x+ry*ry)
        if ry>.02:
            m2=(poly2(MR*math.atan2(x,ry),z)-.011)*max(rho/MR,.5)   # rounded corners
            d-=.010*math.exp(-(m2/.030)**2)*sstep(.18,.30,rho)
            mo=max(m2,.13-rho)
        d=smax(d,-mo,.026)
    return d,mo,e_in,ap

@njit
def torso(x,y,z):
    d=ell(x,y,z,0,.03,.56,.445,.40,.42)
    d=smin(d,ell(x,y,z,0,.0,.90,.31,.28,.32),.22)
    return smin(d,rcone(x,y,z,0,.02,1.0,.235,0,-.03,1.42,.25),.14)

@njit
def belly2(x,z):
    a=x/.300; b=(z-.55)/.43; k=math.sqrt(a*a+b*b); d=(k-1)*.31
    a=x/.185; b=(z-1.02)/.40; k=math.sqrt(a*a+b*b); d2=(k-1)*.20
    return smin(d,d2,.10)

@njit
def legs(x,y,z):
    ax=abs(x); s=1.0 if x>0 else -1.0
    d=ell(ax,y,z,.280,-.02,.31,.19,.225,.245)
    d=smin(d,ell(ax,y,z,FX,FY,.09,.150,.235,.112),.08)
    t=1e3
    for i in range(3): t=smin(t,ball(ax,y,z,TO[i,0],TO[i,1],TO[i,2],TO[i,3]),.012)
    return smin(d,t,.030)

@njit
def limb(x,y,z,A,C,i0,i1):
    d=1e3
    for i in range(len(C)-1): d=min(d,rcone(x,y,z,C[i,0],C[i,1],C[i,2],C[i,3],C[i+1,0],C[i+1,1],C[i+1,2],C[i+1,3]))
    if ball(x,y,z,A[3,0],A[3,1],A[3,2],.42)<0:
        t=1e3
        for i in range(i0,i1): t=smin(t,rcone(x,y,z,FG[i,0],FG[i,1],FG[i,2],FG[i,3],FG[i,4],FG[i,5],FG[i,6],FG[i,7]),.010)
        d=smin(d,t,.032)
    k=.075+(.006-.075)*sstep(.10,.30,ball(x,y,z,A[0,0],A[0,1],A[0,2],0.0))
    return d,k

@njit
def tail(x,y,z):
    e=max(TB0[0]-x,x-TB1[0],TB0[1]-y,y-TB1[1],TB0[2]-z,z-TB1[2])
    if e>0: return e+.2,.01
    d=1e3
    for i in range(len(TL)-1):
        d=min(d,rcone(x,y,z,TL[i,0],TL[i,1],TL[i,2],TL[i,3],TL[i+1,0],TL[i+1,1],TL[i+1,2],TL[i+1,3]))
    k=.13+(.008-.13)*sstep(.25,.60,ball(x,y,z,TL[0,0],TL[0,1],TL[0,2],0.0))
    return d,k

@njit
def field(x,y,z):
    t=torso(x,y,z); lg=legs(x,y,z)
    qx=x-HC[0]; qy=y-HC[1]; qz=z-HC[2]
    hx=HRT[0,0]*qx+HRT[0,1]*qy+HRT[0,2]*qz
    hy=HRT[1,0]*qx+HRT[1,1]*qy+HRT[1,2]*qz
    hz=HRT[2,0]*qx+HRT[2,1]*qy+HRT[2,2]*qz
    h,mo,ei,ap=head(hx,hy,hz)
    # belly plates: soft pillows with a groove between each
    if y<.05 and abs(x)<.45:
        b=belly2(x,z)
        if b<.03:
            m=sstep(.012,-.022,b)*sstep(.05,-.08,y)
            f=(z+.30*x*x)/.108; f=f-math.floor(f)
            t-=m*(.002+.021*smax(1-abs(2*f-1)**3.4,.16,.22))
    d=smin(t,h,.09)
    tl,k=tail(x,y,z); d=smin(d,tl,k)
    d=smin(d,lg,.060)
    a,k=limb(x,y,z,AW,CW,0,4); d=smin(d,a,k)
    a,k=limb(x,y,z,AR,CR,4,8); d=smin(d,a,k)
    return smax(d,.004-z,.030)

@njit(parallel=True)
def sample(o,h,nx,ny,nz,B):
    g=np.empty((nx*B+1,ny*B+1,nz*B+1),np.float32)
    half=B*h*.5; diag=half*1.7320508
    for bi in prange(nx+1):
        for bj in range(ny+1):
            for bk in range(nz+1):
                i1=min(bi*B+B,nx*B+1); j1=min(bj*B+B,ny*B+1); k1=min(bk*B+B,nz*B+1)
                c=field(o[0]+bi*B*h+half,o[1]+bj*B*h+half,o[2]+bk*B*h+half)
                far=abs(c)>diag*1.7+.03
                for i in range(bi*B,i1):
                    for j in range(bj*B,j1):
                        for k in range(bk*B,k1):
                            g[i,j,k]=c if far else field(o[0]+i*h,o[1]+j*h,o[2]+k*h)
    return g

def repair(g, ITER=60):
    """remove checkerboard cell faces, the only source of non-manifold edges"""
    for it in range(ITER):
        n=0
        for ax in range(3):
            u,v=[a for a in range(3) if a!=ax]; S=[]
            for p,q in ((0,0),(1,0),(1,1),(0,1)):
                s=[slice(None)]*3; s[u]=slice(p,g.shape[u]-1+p); s[v]=slice(q,g.shape[v]-1+q); S.append((g[tuple(s)]<0,p,q))
            bad=np.argwhere((S[0][0]==S[2][0])&(S[1][0]==S[3][0])&(S[0][0]!=S[1][0])); n+=len(bad)
            for b in bad:
                C=[]
                for p,q in ((0,0),(1,0),(1,1),(0,1)): c=b.copy(); c[u]+=p; c[v]+=q; C.append(tuple(c))
                k=min(C,key=lambda c:abs(g[c])); g[k]=-1e-5 if g[k]>=0 else 1e-5
        # cells where only two opposite corners share a side (would pinch the skin to a point)
        K=[(a,b,c) for a in (0,1) for b in (0,1) for c in (0,1)]
        at=lambda k: g[k[0]:g.shape[0]-1+k[0],k[1]:g.shape[1]-1+k[1],k[2]:g.shape[2]-1+k[2]]<0
        cnt=sum(at(k).astype(np.uint8) for k in K)
        for k in K[:4]:
            o=tuple(1-i for i in k); A,Z=at(k),at(o)
            bad=np.argwhere(((cnt==2)&A&Z)|((cnt==6)&~A&~Z)); n+=len(bad)
            for b in bad:
                c=min((tuple(b+np.array(q)) for q in (k,o)),key=lambda c:abs(g[c])); g[c]=-1e-5 if g[c]>=0 else 1e-5
        if n==0: return it
    return -1

def surface_nets(g,o,h):
    s=g<0
    act=np.zeros(tuple(n-1 for n in g.shape),np.uint8)
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): act+=s[a:g.shape[0]-1+a,b:g.shape[1]-1+b,c:g.shape[2]-1+c]
    I=np.argwhere((act>0)&(act<8)); idx=np.full(act.shape,-1,np.int64); idx[tuple(I.T)]=np.arange(len(I))
    acc=np.zeros((len(I),3)); cnt=np.zeros(len(I))
    for ax in range(3):
        u,v=[a for a in range(3) if a!=ax]
        for p in (0,1):
            for q in (0,1):
                A=I.copy(); A[:,u]+=p; A[:,v]+=q; Bq=A.copy(); Bq[:,ax]+=1
                ga=g[tuple(A.T)]; gb=g[tuple(Bq.T)]; m=(ga<0)!=(gb<0)
                t=ga[m]/(ga[m]-gb[m]); pos=A[m].astype(float); pos[:,ax]+=t
                acc[m]+=pos; cnt[m]+=1
    V=acc/cnt[:,None]*h+o; faces=[]
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3
        lo=[slice(None)]*3; hi=[slice(None)]*3; lo[ax]=slice(0,-1); hi[ax]=slice(1,None)
        a,b=s[tuple(lo)],s[tuple(hi)]; E=np.argwhere(a!=b)
        E=E[(E[:,u]>0)&(E[:,v]>0)&(E[:,u]<g.shape[u]-1)&(E[:,v]<g.shape[v]-1)]
        flip=a[tuple(E.T)]; c=[]
        for du,dv in ((-1,-1),(0,-1),(0,0),(-1,0)):
            C=E.copy(); C[:,u]+=du; C[:,v]+=dv; c.append(idx[tuple(C.T)])
        f=np.stack(c,1); f[~flip]=f[~flip][:,::-1]; faces.append(f)
    return V,np.vstack(faces)

@njit(parallel=True)
def project(V,steps):
    N=np.empty_like(V); e=5e-4
    for i in prange(len(V)):
        x,y,z=V[i]
        for s in range(steps):
            d=field(x,y,z)
            gx=(field(x+e,y,z)-field(x-e,y,z))/(2*e); gy=(field(x,y+e,z)-field(x,y-e,z))/(2*e); gz=(field(x,y,z+e)-field(x,y,z-e))/(2*e)
            g2=gx*gx+gy*gy+gz*gz+1e-9
            q=min(max(d/g2,-.004),.004)
            x-=q*gx; y-=q*gy; z-=q*gz
        l=math.sqrt(g2); N[i,0]=gx/l; N[i,1]=gy/l; N[i,2]=gz/l
        V[i,0]=x; V[i,1]=y; V[i,2]=z
    return N

@njit(parallel=True)
def paint(V):
    """per-vertex signed distances used by the skin shader for crisp colour edges"""
    A=np.empty((len(V),6),np.float32)
    for i in prange(len(V)):
        x,y,z=V[i]
        qx=x-HC[0]; qy=y-HC[1]; qz=z-HC[2]
        hx=HRT[0,0]*qx+HRT[0,1]*qy+HRT[0,2]*qz; hy=HRT[1,0]*qx+HRT[1,1]*qy+HRT[1,2]*qz; hz=HRT[2,0]*qx+HRT[2,1]*qy+HRT[2,2]*qz
        h,mo,ei,ap=head(hx,hy,hz); t=torso(x,y,z)
        b=belly2(x,z)
        o=min(h+.07,legs(x,y,z),limb(x,y,z,AW,CW,0,4)[0],limb(x,y,z,AR,CR,4,8)[0])
        b=max(smax(b,(t-o)*.6,.05),y*.6)
        A[i,0]=min(max(b,-1),1); A[i,1]=min(mo,1); A[i,2]=min(ei,1)
        A[i,3]=min(ap,1) if hy<-.2 else 1
        A[i,4]=ball(abs(hx),hy,hz,.385,-.33,-.100,0.0)
        s=1.0
        for j in range(len(SP)): s=min(s,ball(x,y,z,SP[j,0],SP[j,1],SP[j,2],0.0)-SP[j,3])
        A[i,5]=s
    return A

if __name__=='__main__':
    h=float(sys.argv[1]); out=sys.argv[2]; t0=time.time()
    lo=np.array([-1.08,-0.90,-0.04]); hi=np.array([1.15,1.02,2.30]); B=8
    n=np.ceil((hi-lo)/(h*B)).astype(int)
    g=sample(lo,h,n[0],n[1],n[2],B); print('grid',g.shape,round(time.time()-t0,1),'s')
    g=g.astype(np.float64); print('repair passes',repair(g)); V,Q=surface_nets(g,lo,h); print('quads',len(Q),'verts',len(V),round(time.time()-t0,1),'s')
    import scipy.sparse as ss
    from scipy.sparse.csgraph import connected_components
    e=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); e=np.vstack([e,e[:,::-1]])
    M=ss.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2); M.data[:]=1
    nc,lab=connected_components(M); print('pieces',nc,np.bincount(lab)[:10])
    if nc>1:   # drop stray bits, keep the dragon
        keep=lab==np.bincount(lab).argmax(); re=np.cumsum(keep)-1
        Q=re[Q[keep[Q[:,0]]]]; V=V[keep]; M=M[keep][:,keep]
    deg=np.asarray(M.sum(1)).ravel()
    N=project(V,2)
    for it in range(8):
        d=(M@V)/deg[:,None]-V; d-=(d*N).sum(1)[:,None]*N
        V=V+.55*d; N=project(V,1)
    N=project(V,2)
    A=paint(V); print('relaxed',round(time.time()-t0,1),'s  residual',float(np.abs([field(*v) for v in V[::997]]).max()))
    np.savez(out,V=V.astype(np.float32),Q=Q.astype(np.int32),N=N.astype(np.float32),A=A)
    print('bbox',V.min(0).round(3),V.max(0).round(3))
