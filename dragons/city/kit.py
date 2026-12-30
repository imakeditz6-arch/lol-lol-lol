"""toy-block modelling kit: rounded boxes, cylinders, balls, rings, text -> a few big meshes, one per material"""
import math, numpy as np
def lin(h):
    if not isinstance(h,str): return tuple(h)
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def rot(yaw=0,pitch=0,roll=0):
    a,b,c=(math.radians(v) for v in (yaw,pitch,roll)); Z=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); X=np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]]); Y=np.array([[math.cos(c),0,math.sin(c)],[0,1,0],[-math.sin(c),0,math.cos(c)]]); return Z@X@Y
# rounded box template: 24 corners, each belongs to one flat side, so its normal is that side's normal
_S,_T,_N,_id=[],[],[],{}
for ax in range(3):
    for sg in (-1,1):
        for u in (-1,1):
            for v in (-1,1):
                s=np.zeros(3); s[ax]=sg; o=[k for k in range(3) if k!=ax]; s[o[0]]=u; s[o[1]]=v; t=np.ones(3); t[ax]=0; n=np.zeros(3); n[ax]=sg; _id[(ax,sg,tuple(s.astype(int)))]=len(_S); _S.append(s); _T.append(t); _N.append(n)
_S,_T,_N=map(np.array,(_S,_T,_N)); _P=_S*1.-_S*_T*.1; _Q=[]
def _face(ids):
    p=_P[ids]; c=p.mean(0); n=np.cross(p[1]-p[0],p[2]-p[0]); return ids if n@c>0 else ids[::-1]
for ax in range(3):
    o=[k for k in range(3) if k!=ax]
    for sg in (-1,1):
        f=[]
        for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)): s=[0]*3; s[ax]=sg; s[o[0]]=u; s[o[1]]=v; f.append(_id[(ax,sg,tuple(s))])
        _Q.append(_face(f))
for a,b in ((0,1),(0,2),(1,2)):
    c=3-a-b
    for sa in (-1,1):
        for sb in (-1,1):
            f=[]
            for ax,w in ((a,-1),(a,1),(b,1),(b,-1)): s=[0]*3; s[a]=sa; s[b]=sb; s[c]=w; f.append(_id[(ax,sa if ax==a else sb,tuple(s))])
            _Q.append(_face(f))
_Q=np.array(_Q); _R=[]
for x in (-1,1):
    for y in (-1,1):
        for z in (-1,1): _R.append(_face([_id[(0,x,(x,y,z))],_id[(1,y,(x,y,z))],_id[(2,z,(x,y,z))]]))
_R=np.array(_R)
class Kit:
    def __init__(s): s.B={}; s.G={}; s.texts=[]; s.lights=[]; s.st=[(np.eye(3),np.zeros(3),1.)]
    def push(s,x=0,y=0,z=0,yaw=0,sc=1.,pitch=0,roll=0): R,t,k=s.st[-1]; s.st.append((R@rot(yaw,pitch,roll),t+R@(np.array([x,y,z],float)*k),k*sc)); return s
    def pop(s): s.st.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def box(s,x,y,z,sx,sy,sz,col,m='p',b=None,yaw=0,pitch=0,roll=0,a=0.):
        """x,y middle, z underside"""
        R,t,k=s.st[-1]; h=np.array([sx,sy,sz])/2; b=min(.16,.22*min(sx,sy,sz)) if b is None else min(b,.49*min(sx,sy,sz)); L=R@rot(yaw,pitch,roll) if (yaw or pitch or roll) else R
        s.B.setdefault(m,[]).append((t+R@(np.array([x,y,z+sz/2])*k),L,h*k,b*k,(*lin(col),a)))
    def raw(s,V,N,F,col,m='p',a=0.):
        R,t,k=s.st[-1]; s.G.setdefault(m,[]).append((V@R.T*k+t,N@R.T,F,(*lin(col),a)))
    def cyl(s,x,y,z,r,h,col,m='p',axis='z',n=18,b=None,r2=None,a=0.):
        """axis z: z is the underside; axis x or y: x,y,z is the middle"""
        b=min(.14,.25*min(r,h)) if b is None else b; r2=r if r2 is None else r2; w=np.arange(n)*2*np.pi/n; C=np.stack([np.cos(w),np.sin(w),0*w],1); up=np.array([0,0,1.])
        V=np.concatenate([C*(r-b),C*r+up*b,C*r2+up*(h-b),C*(r2-b)+up*h]); N=np.concatenate([C*0-up,C,C,C*0+up]); i=np.arange(n); j=(i+1)%n
        F=[np.stack([q*n+i,q*n+j,q*n+n+j,q*n+n+i],1) for q in range(3)]+[(3*n+i)[None],(i[::-1])[None]]
        if axis=='x': Q=rot(0,0,90); V=(V-up*h/2)@Q.T; N=N@Q.T
        elif axis=='y': Q=rot(0,90,0); V=(V-up*h/2)@Q.T; N=N@Q.T
        s.raw(V+np.array([x,y,z]),N,F,col,m,a)
    def ball(s,x,y,z,r,col,m='p',sq=(1,1,1),n=20,half=False,a=0.):
        k=n//2; p=np.linspace(0,np.pi/(2 if half else 1),k+1); w=np.arange(n)*2*np.pi/n; N=np.stack([np.outer(np.sin(p),np.cos(w)),np.outer(np.sin(p),np.sin(w)),np.outer(np.cos(p),0*w+1)],-1).reshape(-1,3); q=np.array(sq,float); V=N*q*r; N=N/q; N/=np.linalg.norm(N,axis=1)[:,None]
        i,j=np.meshgrid(np.arange(k),np.arange(n),indexing='ij'); i,j=i.ravel(),j.ravel(); F=[np.stack([i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n],1)]; s.raw(V+np.array([x,y,z]),N,F,col,m,a)
    def ring(s,x,y,z,r,q,col,m='p',axis='y',n=36,k=16,a=0.):
        u=np.arange(n)*2*np.pi/n; v=np.arange(k)*2*np.pi/k; U,W=np.meshgrid(u,v,indexing='ij'); N=np.stack([np.cos(U)*np.cos(W),np.sin(U)*np.cos(W),np.sin(W)],-1).reshape(-1,3); V=np.stack([np.cos(U)*r,np.sin(U)*r,0*U],-1).reshape(-1,3)+N*q
        i,j=np.meshgrid(np.arange(n),np.arange(k),indexing='ij'); i,j=i.ravel(),j.ravel(); F=[np.stack([i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k],1)]
        if axis=='y': Q=rot(0,90,0); V,N=V@Q.T,N@Q.T
        s.raw(V+np.array([x,y,z]),N,F,col,m,a)
    def studs(s,x0,y0,x1,y1,z,col,step=2.,r=.55,h=.32,n=10,skip=None,jit=.0,seed=0):
        """a field of studs as one piece"""
        X=np.arange(x0+step/2,x1,step); Y=np.arange(y0+step/2,y1,step); X,Y=np.meshgrid(X,Y); P=np.stack([X.ravel(),Y.ravel()],1)
        if skip is not None: P=P[~skip(P[:,0],P[:,1])]
        if len(P)==0: return
        w=np.arange(n)*2*np.pi/n; C=np.stack([np.cos(w),np.sin(w),0*w],1); up=np.array([0,0,1.]); b=.07
        V0=np.concatenate([C*r,C*r+up*(h-b),C*(r-b)+up*h]); N0=np.concatenate([C,C,C*0+up]); i=np.arange(n); j=(i+1)%n; q=np.concatenate([np.stack([k*n+i,k*n+j,k*n+n+j,k*n+n+i],1) for k in range(2)]); m=len(P); o=(np.arange(m)*3*n)[:,None,None]
        V=(V0[None]+np.concatenate([P,np.full((m,1),z)],1)[:,None]).reshape(-1,3); N=np.tile(N0,(m,1)); s.raw(V,N,[(q[None]+o).reshape(-1,4),(2*n+i)[None]+o[:,0]],col)
    def text(s,t,x,y,z,size,col,m='p',font='LuckiestGuy',w=None,d=.35,yaw=0,flat=False):
        R,o,k=s.st[-1]; s.texts.append((t,o+R@(np.array([x,y,z])*k),R@rot(yaw)@(np.eye(3) if flat else rot(0,90,0)),size*k,lin(col),m,font,w*k if w else None,d*k))
    def light(s,kind,x,y,z,power,col,r=.5): R,o,k=s.st[-1]; s.lights.append((kind,o+R@(np.array([x,y,z])*k),power,lin(col),r))
    def meshes(s):
        """-> {material:(verts,normals,colours,loops,starts)}"""
        out={}
        for m in set(s.B)|set(s.G):
            V,N,C,L,S=[],[],[],[],[]; nv=nl=0
            if s.B.get(m):
                c,R,h,b,col=(np.array([q[i] for q in s.B[m]]) for i in range(5)); n=len(c); P=_S[None]*h[:,None]-_S[None]*_T[None]*b[:,None,None]
                V.append((np.einsum('nij,nkj->nki',R,P)+c[:,None]).reshape(-1,3)); N.append(np.einsum('nij,kj->nki',R,_N).reshape(-1,3)); C.append(np.repeat(col,24,0)); o=(np.arange(n)*24)[:,None,None]
                q=(_Q[None]+o).reshape(-1); r=(_R[None]+o).reshape(-1); L+=[q,r]; S+=[np.arange(len(q)//4)*4,len(q)+np.arange(len(r)//3)*3]; nv=n*24; nl=len(q)+len(r)
            for v,nn,F,col in s.G.get(m,[]):
                V.append(v); N.append(nn); C.append(np.tile(col,(len(v),1)))
                for f in F: f=np.asarray(f); L.append((f+nv).ravel()); S.append(nl+np.arange(f.shape[0])*f.shape[1]); nl+=f.size
                nv+=len(v)
            out[m]=tuple(np.concatenate(q) for q in (V,N,C,L,S))
        return out
