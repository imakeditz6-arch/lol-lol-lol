"""creature engine: a body is a list of soft shapes, each tied to a bone -> mesh, skin weights, baked textures.   z up, nose looks to -y"""
import math, numpy as np
from numba import njit, prange
# prim row: 0 type(0 cone,1 ellipsoid) 1 sign 2 blend 3 tag 4-6 bound centre 7 bound radius 8.. data | 24 bone 25-27 fibre direction
NP=30
@njit(inline='always')
def ss(a,b,x): t=min(max((x-a)/(b-a),0.),1.); return t*t*(3-2*t)
@njit(inline='always')
def h3(i,j,k,s):
    n=(i*374761393+j*668265263+k*2147483647+s*974634777)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; n=((n^(n>>15))*2246822519)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
@njit
def vn(x,y,z,s):
    i=math.floor(x); j=math.floor(y); k=math.floor(z); a=x-i; b=y-j; c=z-k; a=a*a*a*(a*(a*6-15)+10); b=b*b*b*(b*(b*6-15)+10); c=c*c*c*(c*(c*6-15)+10); i=int(i); j=int(j); k=int(k)
    r=0.
    for p in (0,1):
        for q in (0,1):
            for w in (0,1): r+=(a if p else 1-a)*(b if q else 1-b)*(c if w else 1-c)*h3(i+p,j+q,k+w,s)
    return r*2-1
@njit
def fbm(x,y,z,s,o):
    r=0.; a=.5
    for i in range(o): r+=a*vn(x,y,z,s+i); x=x*2.03+1.7; y=y*2.03-3.1; z=z*2.03+5.3; a*=.5
    return r
@njit
def ridge(x,y,z,s,o):
    r=0.; a=.5
    for i in range(o): v=1-abs(vn(x,y,z,s+i)); r+=a*v*v; x=x*2.1+3.7; y=y*2.1+1.3; z=z*2.1-2.9; a*=.5
    return r
@njit
def cell(x,y,z,s):
    """distance to nearest and second nearest random point, plus an id"""
    i0=int(math.floor(x)); j0=int(math.floor(y)); k0=int(math.floor(z)); a=9.; b=9.; q=0.
    for i in range(i0-1,i0+2):
        for j in range(j0-1,j0+2):
            for k in range(k0-1,k0+2):
                d=(i+h3(i,j,k,s)-x)**2+(j+h3(i,j,k,s+7)-y)**2+(k+h3(i,j,k,s+13)-z)**2
                if d<a: b=a; a=d; q=h3(i,j,k,s+29)
                elif d<b: b=d
    return math.sqrt(a),math.sqrt(b),q
@njit(inline='always')
def pdist(r,x,y,z):
    if r[0]==0:
        ax=r[8]; ay=r[9]; az=r[10]; r1=r[11]; ux=r[12]-ax; uy=r[13]-ay; uz=r[14]-az; r2=r[15]; l2=ux*ux+uy*uy+uz*uz; px=x-ax; py=y-ay; pz=z-az
        if l2<1e-12: return math.sqrt(px*px+py*py+pz*pz)-r1
        rr=r1-r2; a2=l2-rr*rr; il2=1/l2; h=px*ux+py*uy+pz*uz; g=h-l2; qx=px*l2-ux*h; qy=py*l2-uy*h; qz=pz*l2-uz*h; x2=qx*qx+qy*qy+qz*qz; y2=h*h*l2; z2=g*g*l2; k=np.sign(rr)*rr*rr*x2
        if np.sign(g)*a2*z2>k: return math.sqrt(x2+z2)*il2-r2
        if np.sign(h)*a2*y2<k: return math.sqrt(x2+y2)*il2-r1
        return (math.sqrt(x2*a2*il2)+h*rr)*il2-r1
    px=x-r[8]; py=y-r[9]; pz=z-r[10]; a=px*r[11]+py*r[12]+pz*r[13]; b=px*r[14]+py*r[15]+pz*r[16]; c=px*r[17]+py*r[18]+pz*r[19]
    a/=r[20]; b/=r[21]; c/=r[22]; k0=math.sqrt(a*a+b*b+c*c); a/=r[20]; b/=r[21]; c/=r[22]; k1=math.sqrt(a*a+b*b+c*c)
    return k0*(k0-1)/k1 if k1>1e-9 else -min(r[20],r[21],r[22])
@njit
def field(P,x,y,z,o):
    """soft union of all shapes.  o: 0-5 tag shares, 6-8 fibre direction"""
    d=1e3
    for i in range(9): o[i]=0.
    o[0]=1.
    for n in range(len(P)):
        r=P[n]; k=r[2]; lb=math.sqrt((x-r[4])**2+(y-r[5])**2+(z-r[6])**2)-r[7]
        if r[1]>0:
            if lb>d+k*1.5: continue
            p=pdist(r,x,y,z); h=max(k*1.5-abs(d-p),0.)/(k*1.5); q=min(d,p)-h*h*h*k*.25; t=min(max(.5+.5*(d-p)/(k*1.1+1e-9),0.),1.)
        else:
            if -lb<d-k*1.5: continue
            p=-pdist(r,x,y,z); h=max(k*1.5-abs(d-p),0.)/(k*1.5); q=max(d,p)+h*h*h*k*.25; t=min(max(.5-.5*(d-p)/(k*1.1+1e-9),0.),1.)
        d=q; t=t*t*(3-2*t); w=int(r[3])
        for i in range(6): o[i]*=1-t
        o[w]+=t
        if r[1]>0:
            sg=1. if o[6]*r[25]+o[7]*r[26]+o[8]*r[27]>=0 else -1.
            for i in range(3): o[6+i]=o[6+i]*(1-t)+sg*t*r[25+i]
    return d
@njit
def detail(S,x,y,z,o,lod):
    """skin relief, added to the distance.  S: 0 kind, 1 size.   lod 0: only big forms"""
    K=int(S[0]); q=S[1]; ux,uy,uz=o[6],o[7],o[8]; l=math.sqrt(ux*ux+uy*uy+uz*uz)+1e-9; ux/=l; uy/=l; uz/=l; a=(x*ux+y*uy+z*uz)
    def_=0.; f=1-1/7.; fx=x-ux*a*f; fy=y-uy*a*f; fz=z-uz*a*f                                      # squeezed along the limb: long fibres
    mouth=o[1]; bone=o[2]; body=max(0.,1-mouth-bone-o[3])
    if K==1:                                                                                     # thin dead skin over bone
        def_=body*(-.010*ridge(fx*9,fy*9,fz*9,3,2)+.006*fbm(x*7,y*7,z*7,5,2))
        if lod: w=abs(vn(x*3+fbm(x*5,y*5,z*5,9,2)*1.3,y*3,z*3+fbm(x*5+4,y*5,z*5,19,2)*1.3,21)); def_+=body*(-.0042*math.exp(-(w/.055)**2)-.0028*ridge(x*36,y*36,z*36,31,2)-.0030*ridge(fx*38,fy*38,fz*38,41,2)+.0014*fbm(x*120,y*120,z*120,51,2))
    elif K==2:                                                                                   # chitin plates, pits
        def_=body*(-.012*ridge(x*5,y*5,z*5,4,2))
        if lod: a_,b_,c_=cell(x*30,y*30,z*30,3); def_+=body*(-.0062*max(0.,1-a_*1.5)+.0045*math.exp(-((b_-a_)/.10)**2)-.0040*ridge(fx*30,fy*30,fz*30,14,3)+.0016*fbm(x*130,y*130,z*130,15,2))
    elif K==3:                                                                                   # wet worm hide
        def_=body*(-.012*ridge(x*6,y*6,z*6,6,2))
        if lod: g=x*1.+0.; def_+=body*(-.0072*ridge(fx*16+a*9,fy*16+a*9,fz*16+a*9,16,3)-.0042*ridge(x*44,y*44,z*44,26,2)+.0012*fbm(x*130,y*130,z*130,27,2))
    elif K==4:                                                                                   # raw muscle and sinew
        def_=body*(-.018*ridge(fx*11,fy*11,fz*11,8,2))
        if lod: def_+=body*(-.0080*ridge(fx*34,fy*34,fz*34,18,3)-.0030*ridge(fx*92,fy*92,fz*92,28,2)+.0014*fbm(x*110,y*110,z*110,29,2))
    else:                                                                                        # deep sea slime
        def_=body*(-.012*ridge(x*4.5,y*4.5,z*4.5,10,2))
        if lod: a_,b_,c_=cell(x*17,y*17,z*17,8); def_+=body*(-.0062*max(0.,1-a_*1.9)*(c_>.45)-.0056*ridge(x*17,y*17,z*17,20,3)-.0030*ridge(fx*48,fy*48,fz*48,22,2)+.0012*fbm(x*120,y*120,z*120,23,2))
    if lod:
        if mouth>.02: def_+=mouth*(-.0075*ridge(x*15,y*15,z*15,60,3)+.0015*fbm(x*90,y*90,z*90,61,2))
        if bone>.02: def_+=bone*(.0055*ss(.02,.30,fbm(x*12,y*12,z*12,76,4))+.0050*ridge(x*13,y*13,z*13,70,2)-.0032*ridge(fx*50,fy*50,fz*50,71,2)+.0014*fbm(x*100,y*100,z*100,72,2)+.004*math.exp(-(abs(vn(x*8,y*8,z*8,75))/.03)**2))
        if o[3]>.02: def_+=o[3]*(-.004*ridge(x*20,y*20,z*20,80,2))
    return def_*q
@njit(parallel=True)
def grid(P,S,o,h,nx,ny,nz):
    g=np.full((nx,ny,nz),9.,np.float32); B=8
    for a in prange((nx+B-1)//B):
        t=np.zeros(9)
        for b in range((ny+B-1)//B):
            for c in range((nz+B-1)//B):
                m=field(P,o[0]+(a*B+3.5)*h,o[1]+(b*B+3.5)*h,o[2]+(c*B+3.5)*h,t)
                i1=min(nx,a*B+B); j1=min(ny,b*B+B); k1=min(nz,c*B+B)
                if abs(m)>h*8.5+.05: g[a*B:i1,b*B:j1,c*B:k1]=m; continue
                for i in range(a*B,i1):
                    for j in range(b*B,j1):
                        for k in range(c*B,k1): x=o[0]+i*h; y=o[1]+j*h; z=o[2]+k*h; d=field(P,x,y,z,t); g[i,j,k]=d+(detail(S,x,y,z,t,0) if abs(d)<.12 else 0.)
    return g
@njit
def full(P,S,x,y,z,t,lod): d=field(P,x,y,z,t); return d+detail(S,x,y,z,t,lod)
@njit(parallel=True)
def snap(P,S,V,steps,lod):
    e=.004
    for n in prange(len(V)):
        t=np.zeros(9)
        for _ in range(steps):
            x,y,z=V[n]; d=full(P,S,x,y,z,t,lod); gx=(full(P,S,x+e,y,z,t,lod)-full(P,S,x-e,y,z,t,lod))/(2*e); gy=(full(P,S,x,y+e,z,t,lod)-full(P,S,x,y-e,z,t,lod))/(2*e); gz=(full(P,S,x,y,z+e,t,lod)-full(P,S,x,y,z-e,t,lod))/(2*e); l=gx*gx+gy*gy+gz*gz+1e-6; q=min(max(d/l,-.05),.05); V[n,0]-=gx*q; V[n,1]-=gy*q; V[n,2]-=gz*q
    return V
@njit(parallel=True)
def normals(P,S,V,e,lod):
    N=np.zeros_like(V)
    for n in prange(len(V)):
        t=np.zeros(9); x,y,z=V[n]; gx=full(P,S,x+e,y,z,t,lod)-full(P,S,x-e,y,z,t,lod); gy=full(P,S,x,y+e,z,t,lod)-full(P,S,x,y-e,z,t,lod); gz=full(P,S,x,y,z+e,t,lod)-full(P,S,x,y,z-e,t,lod); l=math.sqrt(gx*gx+gy*gy+gz*gz)+1e-12; N[n,0]=gx/l; N[n,1]=gy/l; N[n,2]=gz/l
    return N
@njit(parallel=True)
def bonedist(P,V,nb):
    D=np.full((len(V),nb),9.)
    for n in prange(len(V)):
        for i in range(len(P)):
            if P[i,1]>0: b=int(P[i,24]); D[n,b]=min(D[n,b],pdist(P[i],V[n,0],V[n,1],V[n,2]))
    return D
@njit
def mix3(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t)
@njit
def paint(S,pal,x,y,z,o,ao,cv,nz):
    """-> colour (linear), roughness, glow.   pal rows: 0 base 1 dark 2 light 3 vein 4 mouth 5 mouth dark 6 bone 7 bone dark 8 glow"""
    K=int(S[0]); m1=ss(-.35,.35,fbm(x*2.6,y*2.6,z*2.6,101,4)); m2=ss(-.3,.3,fbm(x*13,y*13,z*13,111,3)); ux,uy,uz=o[6],o[7],o[8]; l=math.sqrt(ux*ux+uy*uy+uz*uz)+1e-9; a=(x*ux+y*uy+z*uz)/l; f=(1-1/7.)/l; fx=x-ux*a*f; fy=y-uy*a*f; fz=z-uz*a*f
    c=(pal[0,0],pal[0,1],pal[0,2]); D=(pal[1,0],pal[1,1],pal[1,2]); L=(pal[2,0],pal[2,1],pal[2,2]); Vn=(pal[3,0],pal[3,1],pal[3,2]); ro=.55; gl=0.
    c=mix3(c,D,.55*m1); c=mix3(c,L,.35*m2*(1-m1)); c=mix3(c,D,.25*ss(.25,-.9,nz)); 
    if K==1: w=abs(vn(x*3+fbm(x*5,y*5,z*5,9,2)*1.3,y*3,z*3+fbm(x*5+4,y*5,z*5,19,2)*1.3,21)); c=mix3(c,Vn,.62*math.exp(-(w/.050)**2)); w=abs(vn(x*8+3,y*8,z*8,23)); c=mix3(c,Vn,.25*math.exp(-(w/.06)**2)); ro=.50+.12*m2
    elif K==2: a_,b_,c_=cell(x*30,y*30,z*30,3); c=mix3(c,L,.5*math.exp(-((b_-a_)/.09)**2)); c=mix3(c,Vn,.45*ss(.55,.8,m1)*m2); ro=.30+.22*m2
    elif K==3: c=mix3(c,Vn,.55*ss(.45,.80,ridge(fx*9,fy*9,fz*9,16,3))); ro=.22+.22*m2
    elif K==4: q=ridge(fx*34,fy*34,fz*34,18,3); c=mix3(c,L,.62*ss(.52,.80,q)); c=mix3(c,D,.70*ss(.42,.18,q)); w=ss(.62,.78,ridge(fx*6,fy*6,fz*6,88,2)); c=mix3(c,Vn,.55*w); ro=.26+.22*m2
    else: a_,b_,c_=cell(x*17,y*17,z*17,8); c=mix3(c,L,.45*max(0.,1-a_*1.7)*(c_>.45)); ro=.20+.24*m2; q1,q2,q3=cell(x*6.5,y*6.5,z*6.5,33); gl=ss(.17,.09,q1)*(q3>.40)*ss(.4,-.2,nz)
    c=mix3(c,(pal[4,0]+(pal[5,0]-pal[4,0])*m2,pal[4,1]+(pal[5,1]-pal[4,1])*m2,pal[4,2]+(pal[5,2]-pal[4,2])*m2),o[1]); ro=ro+(.18-ro)*o[1]
    cr=math.exp(-(abs(vn(x*8,y*8,z*8,75))/.05)**2); b=mix3((pal[6,0],pal[6,1],pal[6,2]),(pal[7,0],pal[7,1],pal[7,2]),min(1.,.50*m1+.55*cr+.25*m2+.70*ss(-.05,.40,fbm(x*8.5,y*8.5,z*8.5,131,4))+.45*ss(.55,.80,ridge(fx*42,fy*42,fz*42,71,2)))); b=mix3(b,(pal[4,0]*.55,pal[4,1]*.5,pal[4,2]*.5),.55*ss(.12,.42,fbm(x*6+9,y*6,z*6,141,4))); c=mix3(c,b,o[2]); ro=ro+(.62-ro)*o[2]
    g=o[3]; c=mix3(c,(pal[8,0],pal[8,1],pal[8,2]),g*.8); gl=max(gl,g*(.35+.65*m2)); ro=ro+(.25-ro)*g
    dk=o[4]; c=mix3(c,(pal[1,0]*.35,pal[1,1]*.35,pal[1,2]*.35),dk)                               # tag 4: burnt dark tips
    c=mix3(c,(pal[3,0],pal[3,1],pal[3,2]),o[5]*.75)                                              # tag 5: bruised
    s=.30+.70*ao; e=1+.55*cv; s*=min(max(e,.45),1.55)
    return c[0]*s,c[1]*s*(.92+.08*ao),c[2]*s*(.92+.08*ao),min(max(ro+.10*(1-ao),.08),.95),gl
@njit(parallel=True)
def bake(P,S,pal,pos,nrm,tan,sgn,mask):
    """for every texel: slide onto the real surface, read its true normal, shade, colour"""
    H,W=mask.shape; col=np.zeros((H,W,3),np.float32); nm=np.zeros((H,W,3),np.float32); orm=np.zeros((H,W,3),np.float32); em=np.zeros((H,W),np.float32)
    for j in prange(H):
        t=np.zeros(9)
        for i in range(W):
            if not mask[j,i]: continue
            x,y,z=pos[j,i]; nx,ny,nz=nrm[j,i]; e=.0022
            for _ in range(3):
                d=full(P,S,x,y,z,t,1); d=min(max(d,-.02),.02); x-=nx*d*.9; y-=ny*d*.9; z-=nz*d*.9
            gx=full(P,S,x+e,y,z,t,1)-full(P,S,x-e,y,z,t,1); gy=full(P,S,x,y+e,z,t,1)-full(P,S,x,y-e,z,t,1); gz=full(P,S,x,y,z+e,t,1)-full(P,S,x,y,z-e,t,1); l=math.sqrt(gx*gx+gy*gy+gz*gz)+1e-12; gx/=l; gy/=l; gz/=l
            if gx*nx+gy*ny+gz*nz<.15: gx=nx; gy=ny; gz=nz
            ao=0.; w=1.; tot=0.
            for q in (.012,.03,.07,.15,.30): dd=full(P,S,x+gx*q,y+gy*q,z+gz*q,t,1 if q<.05 else 0); ao+=w*min(max(dd/q,0.),1.); tot+=w; w*=.8
            ao/=tot; q=.012; cv=(full(P,S,x+nx*q,y+ny*q,z+nz*q,t,1)-q)+(full(P,S,x-nx*q,y-ny*q,z-nz*q,t,1)+q)
            lp=0.; q=.007
            bx=ny*0-nz*1.; tx,ty,tz=tan[j,i]; bx=(ny*tz-nz*ty); by=(nz*tx-nx*tz); bz=(nx*ty-ny*tx)
            for a,b in ((q,0.),(-q,0.),(0.,q),(0.,-q)): lp+=full(P,S,x+tx*a+bx*b,y+ty*a+by*b,z+tz*a+bz*b,t,1)
            cv=min(max(lp/4/q*2.2,-.8),.8); d=full(P,S,x,y,z,t,1)
            r,g,b,ro,gl=paint(S,pal,x,y,z,t,ao,cv,gz); col[j,i,0]=r; col[j,i,1]=g; col[j,i,2]=b; orm[j,i,0]=ao; orm[j,i,1]=ro; em[j,i]=gl
            u=gx*tx+gy*ty+gz*tz; v=(gx*bx+gy*by+gz*bz)*sgn[j,i]; w=gx*nx+gy*ny+gz*nz; l=math.sqrt(u*u+v*v+w*w)+1e-9; nm[j,i,0]=u/l; nm[j,i,1]=v/l; nm[j,i,2]=w/l
    return col,nm,orm,em
@njit
def raster(T,uv,pos,nrm,tan,sgn,W,H):
    """write position, normal and tangent of each triangle into its patch of the texture"""
    A=np.zeros((H,W,3)); B=np.zeros((H,W,3)); C=np.zeros((H,W,3)); G=np.ones((H,W)); M=np.zeros((H,W),np.uint8)
    for t in range(len(T)):
        x0=uv[t*3,0]*W; y0=(1-uv[t*3,1])*H; x1=uv[t*3+1,0]*W; y1=(1-uv[t*3+1,1])*H; x2=uv[t*3+2,0]*W; y2=(1-uv[t*3+2,1])*H; ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(ar)<1e-9: continue
        for j in range(max(0,int(min(y0,y1,y2)-1)),min(H,int(max(y0,y1,y2)+2))):
            for i in range(max(0,int(min(x0,x1,x2)-1)),min(W,int(max(x0,x1,x2)+2))):
                px=i+.5; py=j+.5; b=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/ar; c=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/ar; a=1-b-c; m=min(a,b,c)
                if m<-.02 and not (M[j,i]==0 and m>-.6 and max(a,b,c)<1.7): continue
                if M[j,i]==2 and m<0: continue
                M[j,i]=2 if m>=0 else 1
                for q in range(3): A[j,i,q]=a*pos[t*3,q]+b*pos[t*3+1,q]+c*pos[t*3+2,q]; B[j,i,q]=a*nrm[t*3,q]+b*nrm[t*3+1,q]+c*nrm[t*3+2,q]; C[j,i,q]=a*tan[t*3,q]+b*tan[t*3+1,q]+c*tan[t*3+2,q]
                n=math.sqrt(B[j,i,0]**2+B[j,i,1]**2+B[j,i,2]**2)+1e-12; B[j,i]/=n; d=C[j,i,0]*B[j,i,0]+C[j,i,1]*B[j,i,1]+C[j,i,2]*B[j,i,2]; C[j,i]-=d*B[j,i]; n=math.sqrt(C[j,i,0]**2+C[j,i,1]**2+C[j,i,2]**2)+1e-12; C[j,i]/=n; G[j,i]=sgn[t*3]
    return A,B,C,G,M
def frame(axis,up=(0,0,1)):
    """rows: side, axis, up"""
    f=np.array(axis,float); f/=np.linalg.norm(f); u=np.array(up,float)
    if abs(f@u)/np.linalg.norm(u)>.98: u=np.array([0,1.,0]) if abs(f[1])<.9 else np.array([1.,0,0])
    s=np.cross(f,u); s/=np.linalg.norm(s); return np.array([s,f,np.cross(s,f)])
class Creature:
    TAG=dict(skin=0,mouth=1,bone=2,glow=3,dark=4,bruise=5)
    def __init__(s,name,kind,pal,relief=1.): s.name=name; s.B=[]; s.ix={}; s.P=[]; s.hard=[]; s.S=np.array([kind,relief],float); s.pal=np.array(pal,float); s.eyes=[]
    def bone(s,n,par,p,mirror=False):
        for q,m in ((n,1),(n[:-1]+'R',-1)) if mirror else ((n,1),):
            pr=(par[:-1]+'R' if m<0 and par and par[-1]=='L' and par in s.ix and par[:-1]+'R' in s.ix else par); s.ix[q]=len(s.B); s.B.append((q,s.ix[pr] if pr else -1,np.array([p[0]*m,p[1],p[2]],float)))
    def at(s,n): return s.B[s.ix[n]][2].copy()
    def _add(s,b,row,k,neg,tag,c,r,u):
        v=np.zeros(NP); q=np.r_[row[0],-1 if neg else 1,k,s.TAG[tag],c,r,row[1:]]; v[:len(q)]=q; v[24]=s.ix[b]; v[25:28]=u; s.P.append(v)
    def cone(s,b,p,q,r1,r2=None,k=.05,neg=False,tag='skin',mirror=False):
        r2=r1 if r2 is None else r2
        for m in (1,-1) if mirror else (1,):
            a,c=np.array(p,float)*[m,1,1],np.array(q,float)*[m,1,1]; bb=b[:-1]+'R' if m<0 and b[-1]=='L' else b; u=c-a; l=np.linalg.norm(u); row=np.r_[0,a,r1,c,r2]; s._add(bb,row,k,neg,tag,(a+c)/2,l/2+max(r1,r2),u/(l+1e-9))
    def ell(s,b,c,r,axis=(0,1,0),up=(0,0,1),k=.05,neg=False,tag='skin',mirror=False):
        """radii: side, along axis, up"""
        for m in (1,-1) if mirror else (1,):
            f=frame(np.array(axis,float)*[m,1,1],np.array(up,float)*[m,1,1]); cc=np.array(c,float)*[m,1,1]; bb=b[:-1]+'R' if m<0 and b[-1]=='L' else b; s._add(bb,np.r_[1,cc,f.ravel(),r],k,neg,tag,cc,max(r),f[1] if r[1]>=r[2] else f[2])
    def chain(s,bones,pts,rad,k=.05,tag='skin',mirror=False):
        for i in range(len(pts)-1): s.cone(bones[min(i,len(bones)-1)],pts[i],pts[i+1],rad[i],rad[i+1],k=k,tag=tag,mirror=mirror)
    def spike(s,b,p,q,r,bend=(0,0,0),mat='bone',n=7,m=5,mirror=False,flat=1.,sink=0.):
        """hard curved cone: tooth, claw, horn"""
        for g in (1,-1) if mirror else (1,):
            f=np.array([g,1,1.]); a,c,e=np.array(p,float)*f,np.array(q,float)*f,np.array(bend,float)*f; a=a-(c-a)*sink; bb=b[:-1]+'R' if g<0 and b[-1]=='L' else b; t=np.linspace(0,1,m+1)[:,None]; C=a+(c-a)*t+e*(4*t*(1-t)); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; side=np.cross(T[0],e if np.linalg.norm(e)>1e-6 else (.3,.5,.8)); side/=np.linalg.norm(side)+1e-9; V=[];N=[];UV=[]
            for i in range(m):
                w=np.cross(side,T[i]); w/=np.linalg.norm(w); sd=np.cross(T[i],w); rr=r*(1-t[i,0]**1.35)
                for j in range(n+1): q_=2*math.pi*j/n; d=sd*math.cos(q_)*flat+w*math.sin(q_); V.append(C[i]+d*rr); nn=sd*math.cos(q_)/flat+w*math.sin(q_)+T[i]*r/np.linalg.norm(c-a); N.append(nn/np.linalg.norm(nn)); UV.append((j/n,t[i,0]))
            V.append(C[-1]); N.append(T[-1]); UV.append((.5,1.)); F=[]
            for i in range(m-1):
                for j in range(n): q0=i*(n+1)+j; F+= [(q0,q0+1,q0+n+2),(q0,q0+n+2,q0+n+1)]
            for j in range(n): F.append(((m-1)*(n+1)+j,(m-1)*(n+1)+j+1,m*(n+1)))
            V,N=np.array(V),np.array(N); F=np.array(F); tr=V[F]; fl=(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0])*N[F].sum(1)).sum()<0; s.hard.append((mat,s.ix[bb],V,N,np.array(UV),F[:,::-1] if fl else F))
    def eye(s,b,c,r,look=(0,-1,0),mirror=False,sq=1.,mat='eye'):
        for g in (1,-1) if mirror else (1,):
            f=np.array([g,1,1.]); c_=np.array(c,float)*f; R=frame(np.array(look,float)*f); n,k=14,9; V=[];N=[];UV=[];F=[]
            for i in range(k+1):
                a=math.pi*i/k
                for j in range(n+1): q=2*math.pi*j/n; d=R[0]*math.sin(a)*math.cos(q)+R[2]*math.sin(a)*math.sin(q)*sq+R[1]*math.cos(a); V.append(c_+d*r); N.append(d/np.linalg.norm(d)); UV.append((j/n,1-i/k))
            for i in range(k):
                for j in range(n): q0=i*(n+1)+j; F+=[(q0,q0+1,q0+n+2),(q0,q0+n+2,q0+n+1)]
            V,N,F=np.array(V),np.array(N),np.array(F); tr=V[F]; w=(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0])*N[F].sum(1)).sum()<0; bb=b[:-1]+'R' if g<0 and b[-1]=='L' else b; s.hard.append((mat,s.ix[bb],V,N,np.array(UV),F[:,::-1] if w else F))
    def prims(s): return np.array(s.P)
    def surf(s,p,it=6): return snap(s.prims(),s.S,np.array(np.atleast_2d(p),float).copy(),it,0)
    def nor(s,p): return normals(s.prims(),s.S,np.array(np.atleast_2d(p),float),.01,0)
