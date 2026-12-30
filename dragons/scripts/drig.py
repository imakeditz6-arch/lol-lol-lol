"""Pose a dragon: bones -> hide, horns, teeth, claws and fully procedural wings."""
import math, numpy as np
from numba import njit, prange
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rot(p=0,y=0,r=0): return rz(math.radians(y))@rx(math.radians(p))@ry(math.radians(r))      # pitch (+ = nose down), yaw (+ = to its left), roll
def about(ax,a): ax=np.asarray(ax,float)/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
@njit(parallel=True, cache=True)
def skin(V,ix,w,M):
    out=np.empty_like(V)
    for i in prange(len(V)):
        x,y,z=V[i]; a=b=c=0.
        for k in range(ix.shape[1]):
            q=w[i,k]
            if q>1e-4: m=M[ix[i,k]]; a+=q*(m[0,0]*x+m[0,1]*y+m[0,2]*z+m[0,3]); b+=q*(m[1,0]*x+m[1,1]*y+m[1,2]*z+m[1,3]); c+=q*(m[2,0]*x+m[2,1]*y+m[2,2]*z+m[2,3])
        out[i,0]=a; out[i,1]=b; out[i,2]=c
    return out
def cat(P,n):
    P=np.asarray(P,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); m=len(P)-3; t=np.linspace(0,m,n); i=np.minimum(t.astype(int),m-1); u=(t-i)[:,None]; a,b,c,d=P[i],P[i+1],P[i+2],P[i+3]
    return .5*(2*b+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
def even(P,n): L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L/=L[-1]; t=np.linspace(0,1,n); return np.stack([np.interp(t,L,P[:,k]) for k in range(3)],1)
def sweep(C,r,up,m=12):
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; u=up-np.dot(up,T[0])*T[0]; u/=np.linalg.norm(u); U=np.empty_like(C)
    for i in range(len(C)): u=u-np.dot(u,T[i])*T[i]; u/=np.linalg.norm(u); U[i]=u
    W=np.cross(T,U); a=np.linspace(0,2*np.pi,m,endpoint=False); return (C[:,None]+W[:,None]*(np.cos(a)[None,:,None]*r[:,None,None])+U[:,None]*(np.sin(a)[None,:,None]*r[:,None,None])).reshape(-1,3)
grid=lambda a,b,o,wrap: np.array([(o+i*b+j,o+i*b+(j+1)%b,o+(i+1)*b+(j+1)%b,o+(i+1)*b+j) for i in range(a-1) for j in range(b if wrap else b-1)])
NS,NTT,NB,MB=44,26,40,12
class Dragon:
    def __init__(s,path):
        s.d=dict(np.load(path)); s.B=[str(b) for b in s.d['bones']]; s.I={b:i for i,b in enumerate(s.B)}; s.par=s.d['parent']; s.J=s.d['J']; s.var=int(s.d['var']); s.hv=s.var==1; r=np.random.default_rng(40+s.var)
        # ragged trailing edges: a smooth scallop plus tears
        t=np.linspace(0,1,NTT); s.cutk=[]
        for side in range(2):
            for p in range(4):
                n=np.interp(t,np.linspace(0,1,14),r.random(14)); tear=sum(np.exp(-((t-c)/w)**2)*a for c,w,a in zip(r.uniform(.12,.88,3),r.uniform(.018,.04,3),r.uniform(.02,.17,3)*(.7 if s.hv else 1.15))); s.cutk.append(1-(.17,.25,.27,.20)[p]*np.sin(np.pi*t)**.75-.018*n*np.sin(np.pi*t)**.4-tear*np.sin(np.pi*t)**.5)
        s.mF=[]; s.mUV=[]; o=0; q,tt=np.meshgrid(np.linspace(0,1,NS),t,indexing='ij')
        for side in range(2):
            for p in range(5): F=grid(NS,NTT,o,False); s.mF.append(F if side==0 else F[:,::-1]); s.mUV.append(np.stack([tt.ravel()+p,q.ravel(),np.full(q.size,float(p==4))],1)); o+=NS*NTT
        s.mF=np.vstack(s.mF); s.mUV=np.vstack(s.mUV); s.bF=np.vstack([grid(NB,MB,k*NB*MB,True) for k in range(8)]); s.bS=np.tile(np.repeat(np.linspace(0,1,NB),MB),8)
    def fk(s,pose,root=(0,0,0),feet=None,head=None,place=None,scale=1.,turn=0.,at0=(0,0,0)):
        """pose: bone -> (pitch,yaw,roll) or 3x3; names without a side go to both, mirrored.  root: pelvis shift.  feet: fL/fR/hL/hR -> (x,y,z,pitch,yaw) of the paw joint in the dragon's own frame, None = where it stands at rest.  turn/scale/at0: placing it in the world"""
        n=len(s.B); G=np.zeros((n,4,4)); R={}
        for k,v in pose.items():
            if k in s.I: R[k]=v if isinstance(v,np.ndarray) else rot(*v)
            elif k[0] in 'fhw' and k[0]+'L'+k[1:] in s.I:
                if not isinstance(v,np.ndarray): v=tuple(v)+(0,)*(3-len(v)); R.setdefault(k[0]+'L'+k[1:],rot(*v)); R.setdefault(k[0]+'R'+k[1:],rot(v[0],-v[1],-v[2]))
        for i,b in enumerate(s.B):
            L=np.eye(4); L[:3,:3]=R.get(b,np.eye(3)); p=s.par[i]
            if p<0: L[:3,3]=s.J[i]+np.asarray(root,float); G[i]=L
            else: L[:3,3]=s.J[i]-s.J[p]; G[i]=G[p]@L
        if head: s.aim(G,*head)
        for k,t in (feet or {}).items(): s.plant(G,k,t)
        if place is None: place=np.eye(4); place[:3,:3]=rz(math.radians(turn))*scale; place[:3,3]=at0
        s.place=place; s.scale=np.linalg.norm(place[:3,0]); G=np.array([place@g for g in G]); s.G=G; M=G.copy(); M[:,:3,3]=G[:,:3,3]-np.einsum('nij,nj->ni',G[:,:3,:3],s.J); s.M=M; return M
    def aim(s,G,T,look,jaw=0.,roll=0.,stiff=1.):
        """bend the neck so that the head reaches T and faces the point `look` (both in the dragon's own frame)"""
        n=[b for b in s.B if b[0]=='n']; n=sorted(n,key=lambda b:int(b[1:])); ix=[s.I[b] for b in n]; hd=s.I['head']; P=np.array([G[i][:3,3] for i in ix]+[G[hd][:3,3]]); R=[G[i][:3,:3].copy() for i in ix]; m=len(ix); T=np.asarray(T,float); c=T-P[0]; L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum()*.985; q=np.linalg.norm(c); T=P[0]+c*min(1,L/q)
        for it in range(14):
            for i in list(range(m-1,-1,-1)):
                a=P[-1]-P[i]; b=T-P[i]; v=np.cross(a,b); sn=np.linalg.norm(v); an=math.atan2(sn,np.dot(a,b))
                if sn<1e-9: continue
                an=min(an*(.30+.06*i),.16); Q=about(v,an); P[i+1:]=P[i]+(P[i+1:]-P[i])@Q.T
                for j in range(i,m): R[j]=Q@R[j]
        f=np.asarray(look,float)-P[-1]; f/=np.linalg.norm(f); nd=P[-1]-P[-2]; nd/=np.linalg.norm(nd); an=math.acos(np.clip(np.dot(nd,f),-1,1)); mx=math.radians(100)
        if an>mx: f=about(np.cross(nd,f),mx)@nd
        up=.55*np.array([0,0,1.])+.45*(R[-1]@np.array([0,0,1.])); up=about(f,math.radians(roll))@up; up-=np.dot(up,f)*f; up/=np.linalg.norm(up); W=np.stack([np.cross(f,up),f,up],1); HP=s.J[s.I['n7']]; pit=math.radians(-13 if s.hv else -11); F0=np.array([0,-math.cos(pit),math.sin(pit)]); U0=np.array([0,math.sin(pit),math.cos(pit)]); W0=np.stack([np.cross(F0,U0),F0,U0],1); Rh=W@W0.T
        from scipy.spatial.transform import Rotation as Ro
        for j,k in ((m-1,.42),(m-2,.16)): d=Ro.from_matrix(Rh@R[j].T).as_rotvec(); R[j]=Ro.from_rotvec(d*k).as_matrix()@R[j]
        for j,i in enumerate(ix): G[i][:3,:3]=R[j]; G[i][:3,3]=P[j]
        lj=np.eye(4); lj[:3,:3]=rot(jaw); lj[:3,3]=s.J[s.I['jaw']]-s.J[hd]; G[hd][:3,:3]=Rh; G[hd][:3,3]=P[-1]; G[s.I['jaw']]=G[hd]@lj
    def plant(s,G,k,t):
        """bend a leg so that its paw stands exactly at t"""
        u,l,m,f=(s.I[k+q] for q in 'ulmt'); J=s.J; t=(tuple(J[f])+(0,0) if t is None else tuple(t)+(0,)*(5-len(t))); F=np.array(t[:3]); Rf=rz(math.radians(t[4]))@rx(math.radians(t[3])); lift=max(t[2]-J[f,2],0.); S=G[u][:3,3].copy(); Rm=rz(math.radians(t[4]))@rx(math.radians(t[3]*.6))
        A=F-Rm@(J[f]-J[m]); a=np.linalg.norm(J[l]-J[u]); b=np.linalg.norm(J[m]-J[l]); v=A-S; d0=np.linalg.norm(v); d=min(max(d0,abs(a-b)+.05),(a+b)*.995); e=v/d0; A=S+e*d; Pr=G[s.par[u]][:3,:3]; po=Pr@(J[l]-J[u])-0; r1=J[l]-J[u]; r2=J[m]-J[l]; w=J[m]-J[u]; w=w/np.linalg.norm(w); pole=Pr@(r1-np.dot(r1,w)*w); pole=pole-np.dot(pole,e)*e; pole/=np.linalg.norm(pole); x=(a*a-b*b+d*d)/(2*d); y=math.sqrt(max(a*a-x*x,0)); K=S+e*x+pole*y
        def fr(p,q): p=p/np.linalg.norm(p); n=np.cross(p,q); n/=np.linalg.norm(n); return np.stack([p,n,np.cross(p,n)],1)
        Ru=fr(K-S,A-K)@fr(r1,r2).T; Rl=fr(A-K,-(K-S)+2*np.dot(K-S,(A-K)/b)*(A-K)/b if False else np.cross(np.cross(K-S,A-K),A-K))@fr(r2,np.cross(np.cross(r1,r2),r2)).T
        q=F-A; q0=J[f]-J[m]; v1=np.cross(q0,q); sn=np.linalg.norm(v1); Rm=about(v1,math.atan2(sn,np.dot(q0,q))) if sn>1e-6 else np.eye(3)
        for i,R_,p in ((u,Ru,S),(l,Rl,K),(m,Rm,A),(f,Rf,A+Rm@q0*min(1,np.linalg.norm(q)/np.linalg.norm(q0)))): G[i]=np.eye(4); G[i][:3,:3]=R_; G[i][:3,3]=p
    def at(s,b,p): g=s.M[s.I[b]]; return g[:3,:3]@np.asarray(p,float)+g[:3,3]
    def wings(s,spread=(1,1),billow=(.10,.10),curl=(0,0)):
        mem=[]; bon=[]
        for side,sx in enumerate((1,-1)):
            c='LR'[side]; m=np.array([sx,1,1.]); W0=s.J[s.I[f'w{c}h']]; g=s.M[s.I[f'w{c}h']]; H=lambda p: (g[:3,:3]@np.asarray(p,float).T).T+g[:3,3]; W=s.G[s.I[f'w{c}h'],:3,3]; E=s.G[s.I[f'w{c}l'],:3,3]; Sh=s.G[s.I[f'w{c}u'],:3,3]
            nrm=np.array([-.32*sx,.28,.90]); sp=spread[side]; FC=[]
            for i in range(4):
                o=s.d['fing'][i]*m; ang=(1-sp)*np.radians((-128,-84,-46,-14)[i])*sx; Rf=about(nrm,ang)
                pts=[np.zeros(3)]
                for k in range(3): v=o[k]-(o[k-1] if k else 0); v=about(np.array([0,1.,0])*sx+np.array([.3,0,0]),(k+1)*curl[side]*.35)@v; pts.append(pts[-1]+v)
                FC.append(even(cat(H(W0+(Rf@np.array(pts).T).T),60),NS))
            fl=[s.at(b,p*m) for b,p in zip(('chest','sp1','pelvis'),s.d['wing_root'])]; body=even(cat([W,W+(E-W)*.55,E,E+(fl[0]-E)*.55,fl[0]*.75+fl[1]*.25,fl[1],fl[2]],90),NS); t=np.linspace(0,1,NTT); q=np.linspace(0,1,NS)
            for p in range(5):
                if p<4: a=FC[p]; b=FC[p+1] if p<3 else body; k=s.cutk[side*4+p]
                else: a=even(cat([W,W+(E-W)*.5,E,E+(Sh-E)*.5,Sh],60),NS); f=s.at('chest',np.array([.20*sx,-1.35,3.05])); b=even(cat([W,W*.62+f*.38+(E-W)*.10,W*.30+f*.70+(E-W)*.14,f],60),NS); k=np.ones(NTT)
                X=np.empty((NS,NTT,3))
                for j in range(NTT):
                    qq=q*k[j]; pa=np.stack([np.interp(qq,q,a[:,e]) for e in range(3)],1); pb=np.stack([np.interp(qq,q,b[:,e]) for e in range(3)],1); X[:,j]=pa*(1-t[j])+pb*t[j]
                n=np.cross(np.gradient(X,axis=0),np.gradient(X,axis=1)); n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9; w=np.linalg.norm(b-a,axis=1)[:,None]; X+=n*(billow[side]*sx*w*np.sin(np.pi*t)[None]*np.sin(np.pi*np.clip(q*.85+.05,0,1))[:,None]*(1 if p<4 else .4))[...,None]; mem.append(X.reshape(-1,3))
            z=np.linspace(0,1,NB); kf=(1.25 if s.hv else 1.)*s.scale
            for i in range(4): r=np.interp(z,(0,.04,.12,.33,.36,.40,.66,.69,.73,.93,1),(.070,.122,.090,.070,.090,.068,.050,.064,.046,.030,.002))*kf*(1-.10*i); bon.append(sweep(even(FC[i],NB),r,np.array([0,0,1.]),MB))
        return np.vstack(mem).astype(np.float32),np.vstack(bon).astype(np.float32)
    def mesh(s,**kw):
        o={k:skin(s.d[f'{k}_V'].astype(np.float64),s.d[f'{k}_ix'],s.d[f'{k}_w'].astype(np.float64),s.M).astype(np.float32) for k in ('skin','horn','tooth','claw','tongue')}; o['mem'],o['bone']=s.wings(**kw); return o
