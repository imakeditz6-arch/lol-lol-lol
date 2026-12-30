"""Dragon hide as one smooth implicit surface -> clean quad mesh with skin maps' coordinates and bone weights.  usage: DRAGON=n dsdf.py <voxel> <out.npz>"""
import sys, math, time, numpy as np
from numba import njit, prange
sys.path.insert(0, __file__.rsplit('/',1)[0]); sys.path.insert(0, '/home/user/blender-on-claude-computer/dragon/scripts')
import dp as P
SPN = P.SPINE.astype(float); NS = len(SPN); SK, JW = P.SKULL, P.JAW; HO, HF, HU, HS = P.HEAD_O, P.HF, P.HU, P.HS; CJ, SJ = math.cos(P.JA), math.sin(P.JA); JF, JU = P.JH
FO, HI, MU, TO, WG = P.FORE, P.HIND, P.MUS, P.TOES, P.WING; HV = P.H
@njit(inline='always')
def smin(a,b,k): h = max(k*1.5-abs(a-b),0.)/(k*1.5); return min(a,b)-h*h*h*k*.25
@njit(inline='always')
def smax(a,b,k): return -smin(-a,-b,k)
@njit(inline='always')
def ss(a,b,x): t = min(max((x-a)/(b-a),0.),1.); return t*t*(3-2*t)
@njit(inline='always')
def ball(x,y,z,a,b,c,r): return math.sqrt((x-a)**2+(y-b)**2+(z-c)**2)-r
@njit(inline='always')
def ell2(a,b,ra,rb):
    k0 = math.sqrt((a/ra)**2+(b/rb)**2); k1 = math.sqrt((a/(ra*ra))**2+(b/(rb*rb))**2)
    return k0*(k0-1)/k1 if k1 > 1e-9 else -min(ra,rb)
@njit
def rcone(x,y,z,ax,ay,az,r1,bx,by,bz,r2):
    ux=bx-ax; uy=by-ay; uz=bz-az; l2=ux*ux+uy*uy+uz*uz; rr=r1-r2; a2=l2-rr*rr; il2=1/l2
    px=x-ax; py=y-ay; pz=z-az; h=px*ux+py*uy+pz*uz; g=h-l2
    qx=px*l2-ux*h; qy=py*l2-uy*h; qz=pz*l2-uz*h; x2=qx*qx+qy*qy+qz*qz; y2=h*h*l2; z2=g*g*l2; k=np.sign(rr)*rr*rr*x2
    if np.sign(g)*a2*z2>k: return math.sqrt(x2+z2)*il2-r2
    if np.sign(h)*a2*y2<k: return math.sqrt(x2+y2)*il2-r1
    return (math.sqrt(x2*a2*il2)+h*rr)*il2-r1
@njit
def muscle(x,y,z,m):
    ax,ay,az,bx,by,bz,r,f = m; cx=(ax+bx)/2; cy=(ay+by)/2; cz=(az+bz)/2; ux=bx-ax; uy=by-ay; uz=bz-az; l=math.sqrt(ux*ux+uy*uy+uz*uz)
    px=x-cx; py=y-cy; pz=z-cz; t=(px*ux+py*uy+pz*uz)/l; q=math.sqrt(max(px*px+py*py+pz*pz-t*t,0.)); return ell2(q,t,r,l*f)
@njit
def spine(x,y,z):
    """distance, position along the spine (index), signed height above it, along-axis overshoot"""
    best=1e18; bi=0; bt=0.
    for i in range(0,NS-1,3):
        d=(y-SPN[i,0])**2+(z-SPN[i,1])**2
        if d<best: best=d; bi=i
    best=1e18; b0=bi
    for i in range(max(b0-4,0),min(b0+4,NS-1)):
        ey=SPN[i+1,0]-SPN[i,0]; ez=SPN[i+1,1]-SPN[i,1]; t=((y-SPN[i,0])*ey+(z-SPN[i,1])*ez)/(ey*ey+ez*ez); t=min(max(t,0.),1.)
        d=(y-SPN[i,0]-t*ey)**2+(z-SPN[i,1]-t*ez)**2
        if d<best: best=d; bi=i; bt=t
    i=bi; ey=SPN[i+1,0]-SPN[i,0]; ez=SPN[i+1,1]-SPN[i,1]; l=math.sqrt(ey*ey+ez*ez); ey/=l; ez/=l
    cy=SPN[i,0]+bt*ey*l; cz=SPN[i,1]+bt*ez*l; n=-(y-cy)*ez+(z-cz)*ey; ov=(y-cy)*ey+(z-cz)*ez
    rx=SPN[i,2]+bt*(SPN[i+1,2]-SPN[i,2]); rt=SPN[i,3]+bt*(SPN[i+1,3]-SPN[i,3]); rb=SPN[i,4]+bt*(SPN[i+1,4]-SPN[i,4])
    d=ell2(x,n,rx,rt if n>0 else rb)
    if (i==0 and bt<=0) or (i==NS-2 and bt>=1): d=math.sqrt(max(d,0.)**2+ov*ov) if d>0 else max(d,abs(ov)-.0)
    return d,i+bt,n,rx,(rt if n>0 else rb)
@njit
def loft(x,f,u,T,rc):
    """rounded box whose size follows a profile table"""
    n=len(T); q=(f-T[0,0])/(T[n-1,0]-T[0,0])*(n-1); g=min(max(q,0.),n-1.001); i=int(g); t=g-i
    w=T[i,1]+t*(T[i+1,1]-T[i,1]); a=T[i,2]+t*(T[i+1,2]-T[i,2]); b=T[i,3]+t*(T[i+1,3]-T[i,3]); hh=(a-b)/2; r=min(rc,min(w,hh)*.96)
    dx=abs(x)-(w-r); du=abs(u-(a+b)/2)-(hh-r); d=math.sqrt(max(dx,0.)**2+max(du,0.)**2)+min(max(dx,du),0.)-r
    o=max(T[0,0]-f,f-T[n-1,0]); return math.sqrt(max(d,0.)**2+o*o) if o>0 else d
@njit
def head(ax,f,u):
    """returns (skull+jaw distance, skull only, jaw only, inside-mouth distance)"""
    s=loft(ax,f,u,SK,.135)
    # hard ridges: brow, cheekbone, snout sides, nose
    if HV:
        s=smin(s,rcone(ax,f,u,.205,.16,.255,.060,.150,.70,.175,.030),.045); s=smin(s,rcone(ax,f,u,.215,.62,.010,.040,.262,.12,.030,.062),.055); s=smin(s,rcone(ax,f,u,.150,.74,.120,.030,.085,1.22,.135,.040),.050)
        s=smin(s,ball(ax,f,u,.215,.02,-.060,.125),.09); s=smin(s,rcone(ax,f,u,.020,.55,.225,.045,.020,1.10,.158,.030),.05); s=smin(s,ball(ax,f,u,.082,1.235,.125,.058),.05)
        s=smax(s,-ball(ax,f,u,.212,.455,.112,.078),.030); s=smin(s,max(ball(ax,f,u,.170,.452,.112,.092),-(u-.112+.52*(f-.452)-.020)),.010); s=smin(s,max(ball(ax,f,u,.170,.452,.112,.088),(u-.112-.10*(f-.452)+.050)),.010); s=smin(s,rcone(ax,f,u,.214,.32,.205,.034,.196,.56,.118,.024),.022); s=smin(s,rcone(ax,f,u,.232,.36,.176,.026,.176,.60,.128,.020),.022)
        nf,nu=1.285,.112; er=.085
    else:
        s=smin(s,rcone(ax,f,u,.160,.14,.205,.045,.112,.72,.135,.022),.040); s=smin(s,rcone(ax,f,u,.168,.62,.000,.030,.205,.10,.020,.050),.045); s=smin(s,rcone(ax,f,u,.105,.78,.090,.022,.060,1.36,.104,.030),.040)
        s=smin(s,ball(ax,f,u,.165,.02,-.050,.100),.08); s=smin(s,rcone(ax,f,u,.012,.50,.180,.034,.012,1.22,.112,.022),.04); s=smin(s,ball(ax,f,u,.056,1.375,.092,.042),.04)
        s=smax(s,-ball(ax,f,u,.168,.455,.090,.066),.026); s=smin(s,max(ball(ax,f,u,.134,.452,.090,.077),-(u-.090+.52*(f-.452)-.017)),.009); s=smin(s,max(ball(ax,f,u,.134,.452,.090,.073),(u-.090-.10*(f-.452)+.042)),.009); s=smin(s,rcone(ax,f,u,.172,.33,.166,.027,.156,.55,.094,.018),.018); s=smin(s,rcone(ax,f,u,.186,.36,.146,.020,.140,.60,.104,.016),.018)
        nf,nu=1.420,.080; er=.07
    s=smax(s,-(ball(ax,(f-nf)*.55+nf,(u-nu)*1.25+nu,.110 if HV else .078,nf,nu,.030 if HV else .024)),.022)                      # nostril slits
    # lower edge of the upper lip dips over the big teeth; hollow palate
    sc=.010*math.sin(f*31.); mouth=loft(ax,f,u+sc,SK,.05)
    pal=ell2(ax,u+(.115 if HV else .098),(.125 if HV else .082),.062); s=smax(s,-max(pal,.16-f,f-(1.27 if HV else 1.40)),.020)
    # jaw in its own hinged frame
    a=f-JF; b=u-JU; jf=a*CJ-b*SJ; ju=a*SJ+b*CJ; j=loft(ax,jf,ju,JW,.075)
    tr=ell2(ax,ju-.012,(.115 if HV else .075),.055); j=smax(j,-max(tr,.12-jf,jf-(1.18 if HV else 1.31)),.018); j=smin(j,rcone(ax,jf,ju,(.215 if HV else .165),.02,-.095,.050,(.140 if HV else .095),.95,-.085,.026),.045)
    e=(1.10 if HV else 1.22); j=smin(j,ball(ax,jf,ju,.050,e,-.135 if HV else -.105,.036 if HV else .026),.05)
    k=.004+.085*ss(.34,.02,f); d=smin(s,j,k); return d,s,j
@njit
def limbs(ax,y,z):
    """leg distance, which leg part (0..7), and the nearest bone's axis coordinates"""
    d=1e9
    for i in range(3): d=smin(d,rcone(ax,y,z,FO[i,0],FO[i,1],FO[i,2],FO[i,3],FO[i+1,0],FO[i+1,1],FO[i+1,2],FO[i+1,3]),.05)
    e=1e9
    for i in range(3): e=smin(e,rcone(ax,y,z,HI[i,0],HI[i,1],HI[i,2],HI[i,3],HI[i+1,0],HI[i+1,1],HI[i+1,2],HI[i+1,3]),.05)
    for i in (0,1): d=smin(d,muscle(ax,y,z,MU[i]),.05)
    for i in (2,3): e=smin(e,muscle(ax,y,z,MU[i]),.05)
    d=smin(d,ball(ax,y,z,FO[1,0]+.01,FO[1,1]+.10,FO[1,2]+.02,.110),.06); e=smin(e,ball(ax,y,z,HI[2,0],HI[2,1]+.05,HI[2,2]+.02,.085),.06); e=smin(e,ball(ax,y,z,HI[1,0]+.02,HI[1,1]-.10,HI[1,2],.145),.06)
    if z<.55:
        for w in range(2):
            t=1e9
            for i in range(5*w,5*w+5):
                q=TO[i]; t=min(t,smin(rcone(ax,y,z,q[0],q[1],q[2],q[3],q[4],q[5],q[6],q[7]),rcone(ax,y,z,q[4],q[5],q[6],q[7],q[8],q[9],q[10],q[11]),.012))
            if w==0: d=smin(d,t,.040)
            else: e=smin(e,t,.040)
    return d,e
@njit
def wingarm(ax,y,z):
    d=1e9
    for i in range(2): d=smin(d,rcone(ax,y,z,WG[i,0],WG[i,1],WG[i,2],WG[i,3],WG[i+1,0],WG[i+1,1],WG[i+1,2],WG[i+1,3]),.05)
    m=WG[0]*.62+WG[1]*.38; d=smin(d,ball(ax,y,z,m[0],m[1],m[2]-.03,WG[0,3]*1.02),.12); m=WG[1]*.70+WG[2]*.30; return smin(d,ball(ax,y,z,m[0],m[1],m[2],WG[1,3]*1.10),.10)
@njit
def field(x,y,z):
    ax=math.sqrt(x*x+1e-8); d,s,n,rx,rn=spine(ax,y,z)
    if d<.6 and y<4:
        # ribs, belly plates and sinew
        r=ss(-1.05,-.6,y)*ss(.75,.25,y)*ss(-.95,-.35,n/rn)*ss(.55,.0,n/rn)*ss(.25,.6,ax/rx); d-=.016*r*math.sin((y+.35*z)*19.)
    for i in (4,5,6): d=smin(d,muscle(ax,y,z,MU[i]),.14)
    if y<1.2 and y>-2.2 and z>1.8: d=smin(d,wingarm(ax,y,z),.13)
    if z<3.1 and abs(y)<2.4:
        f,h=limbs(ax,y,z); d=smin(d,f,.10); d=smin(d,h,.11)
    if z>3.4 and y<-2.3:
        py=y-HO[1]; pz=z-HO[2]; h,_,_=head(ax/HS,(py*HF[1]+pz*HF[2])/HS,(py*HU[1]+pz*HU[2])/HS); d=smin(d,h*HS,.085)
    # broad plates under throat, chest and belly
    if d<.12 and n<0 and y<5.5 and y>-3.35:
        i=int(s); v=SPN[i,6]+(s-i)*(SPN[min(i+1,NS-1),6]-SPN[i,6]); m=ss(-.62,-.80,n/rn)*ss(.80,.62,ax/rx)
        if m>0 and not (z<1.0): q=v*2.9; q-=math.floor(q); d-=m*rx*.085*(q*.9-.35)*min(1.,(1-q)*8)
    return d
@njit(parallel=True)
def sample(o,h,nx,ny,nz,B):
    g=np.empty((nx*B+1,ny*B+1,nz*B+1),np.float32); half=B*h*.5; diag=half*1.7320508
    for bi in prange(nx+1):
        for bj in range(ny+1):
            for bk in range(nz+1):
                i1=min(bi*B+B,nx*B+1); j1=min(bj*B+B,ny*B+1); k1=min(bk*B+B,nz*B+1); c=field(o[0]+bi*B*h+half,o[1]+bj*B*h+half,o[2]+bk*B*h+half); far=abs(c)>diag*2.2+.07
                for i in range(bi*B,i1):
                    for j in range(bj*B,j1):
                        for k in range(bk*B,k1): g[i,j,k]=c if far else field(o[0]+i*h,o[1]+j*h,o[2]+k*h)
    return g
@njit(parallel=True)
def project(V,steps):
    N=np.empty_like(V); e=8e-4
    for i in prange(len(V)):
        x,y,z=V[i]; l=1.; gx=gy=gz=0.
        for s in range(steps):
            d=field(x,y,z); gx=(field(x+e,y,z)-field(x-e,y,z))/(2*e); gy=(field(x,y+e,z)-field(x,y-e,z))/(2*e); gz=(field(x,y,z+e)-field(x,y,z-e))/(2*e)
            g2=gx*gx+gy*gy+gz*gz+1e-6; q=min(max(d/g2,-.006),.006); x-=q*gx; y-=q*gy; z-=q*gz; l=math.sqrt(g2)
        N[i,0]=gx/l; N[i,1]=gy/l; N[i,2]=gz/l; V[i,0]=x; V[i,1]=y; V[i,2]=z
    return N
@njit
def axis(x,y,z,C):
    """nearest bone of a chain: distance beyond skin, index+t, angle round it"""
    b=1e9; bi=0.; ba=0.; v=0.; bv=0.
    for i in range(len(C)-1):
        ux=C[i+1,0]-C[i,0]; uy=C[i+1,1]-C[i,1]; uz=C[i+1,2]-C[i,2]; l2=ux*ux+uy*uy+uz*uz; l=math.sqrt(l2); px=x-C[i,0]; py=y-C[i,1]; pz=z-C[i,2]; t=(px*ux+py*uy+pz*uz)/l2; tc=min(max(t,0.),1.); r=C[i,3]+tc*(C[i+1,3]-C[i,3])
        qx=px-tc*ux; qy=py-tc*uy; qz=pz-tc*uz; d=math.sqrt(qx*qx+qy*qy+qz*qz)-r
        if d<b:
            b=d; bi=i+tc; rm=(C[i,3]+C[i+1,3])/2; bv=v+tc*l/rm; sx=1.-ux*ux/l2; sy=-ux*uy/l2; sz=-ux*uz/l2; sl=math.sqrt(sx*sx+sy*sy+sz*sz); a=(qx*sx+qy*sy+qz*sz)/sl; cx=uy*sz-uz*sy; cy=uz*sx-ux*sz; cz=ux*sy-uy*sx; c=(qx*cx+qy*cy+qz*cz)/(sl*l); ba=math.atan2(c,a)
        v+=l/((C[i,3]+C[i+1,3])/2)
    return b,bi,ba,bv
@njit(parallel=True)
def paint(V):
    """0 spine s, 1 angle belly->back 0..pi, 2 conformal v, 3 limb blend, 4 limb angle, 5 limb v, 6 head blend, 7 belly plates, 8 inside mouth, 9..: distances for bone weights (spine, jaw, fore, hind, wing), 14 fore idx, 15 hind idx, 16 wing idx, 17 toe"""
    A=np.zeros((len(V),18),np.float32)
    for q in prange(len(V)):
        x,y,z=V[q]; ax=abs(x); d,s,n,rx,rn=spine(ax,y,z); i=int(s); A[q,0]=s; A[q,1]=math.atan2(ax/rx,-n/rn); A[q,2]=SPN[i,6]+(s-i)*(SPN[min(i+1,NS-1),6]-SPN[i,6])
        for k in (4,5,6): d=min(d,muscle(ax,y,z,MU[k]))
        fo,fi,fa,fv=axis(ax,y,z,FO); hi,hx,ha,hv=axis(ax,y,z,HI); wi,wx,wa,wv=axis(ax,y,z,WG); f2,h2=limbs(ax,y,z); w2=wingarm(ax,y,z)
        m=min(f2,h2,w2); A[q,3]=ss(-.06,.09,d-m)
        if w2<=m: A[q,4]=wa; A[q,5]=wv
        elif f2<=h2: A[q,4]=fa; A[q,5]=fv
        else: A[q,4]=ha; A[q,5]=hv
        A[q,9]=d; A[q,11]=f2; A[q,12]=h2; A[q,13]=w2; A[q,14]=fi; A[q,15]=hx; A[q,16]=wx
        h=9.; hj=9.; hs=9.; mo=0.
        if z>3.3 and y<-2.2:
            py=y-HO[1]; pz=z-HO[2]; hf=(py*HF[1]+pz*HF[2])/HS; hu=(py*HU[1]+pz*HU[2])/HS; h,hs,hj=head(ax/HS,hf,hu); A[q,6]=ss(-.12,.14,hf)
            a=hf-JF; b=hu-JU; jf=a*CJ-b*SJ; ju=a*SJ+b*CJ; w=(.140 if HV else .098)
            # inner mouth: under the palate and on top of the jaw
            mo=max(ss(.020,.0,hs)*ss(-.045 if HV else -.04,-.075 if HV else -.066,hu)*ss(w+.02,w-.012,ax/HS)*ss(.02,.12,hf), ss(.02,.0,hj)*ss(-.040,-.018,ju)*ss(w+.012,w-.014,ax/HS)*ss(.02,.12,jf))
            if hf<.10 and hs>.004 and hj>.004: mo=max(mo,0.)
        A[q,8]=mo; A[q,10]=(hs-hj) if h<1 else -9.; A[q,17]=ss(.42,.24,z)*(1. if min(f2,h2)<.05 else 0.)
        A[q,7]=ss(-.60,-.80,n/rn)*ss(.82,.64,ax/rx)*(1-A[q,3])*(1-A[q,6])
    return A
if __name__=='__main__':
    from sculpt import repair, surface_nets
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    h=float(sys.argv[1]); t0=time.time(); lo=np.array([-2.85,-5.70 if HV else -5.95,-.03]); hi=np.array([2.85,8.10 if HV else 9.05,5.60 if HV else 6.05]); B=8; n=np.ceil((hi-lo)/(h*B)).astype(int)
    g=sample(lo,h,n[0],n[1],n[2],B).astype(np.float32); print('grid',g.shape,round(time.time()-t0,1)); g=g.astype(np.float64); print('repair',repair(g,14)); V,Q=surface_nets(g,lo,h); del g; print('verts',len(V),round(time.time()-t0,1))
    e=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); e=np.vstack([e,e[:,::-1]]); M=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2); M.data[:]=1; nc,lab=connected_components(M); print('pieces',nc,np.sort(np.bincount(lab))[::-1][:6])
    if nc>1: keep=lab==np.bincount(lab).argmax(); re=np.cumsum(keep)-1; Q=re[Q[keep[Q[:,0]]]]; V=V[keep]; M=M[keep][:,keep]
    deg=np.asarray(M.sum(1)).ravel(); N=project(V,2)
    for it in range(6): d=(M@V)/deg[:,None]-V; d-=(d*N).sum(1)[:,None]*N; V=V+.5*d; N=project(V,1)
    N=project(V,2); A=paint(V); np.savez(sys.argv[2],V=V.astype(np.float32),Q=Q.astype(np.int32),N=N.astype(np.float32),A=A); print('done',round(time.time()-t0,1),V.min(0).round(2),V.max(0).round(2))
