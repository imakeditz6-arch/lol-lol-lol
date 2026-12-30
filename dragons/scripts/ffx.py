"""Fire, smoke, dust, sparks, lightning and film finish for the fight.  ffx.py <exr dir> <png dir> <out width> <frames: a,b | start:step>"""
import sys, os, math, numpy as np; sys.path.insert(0,'/home/user/blender-on-claude-computer/dragons/scripts')
from numba import njit, prange; from scipy.ndimage import gaussian_filter, median_filter; from PIL import Image
import fight, dcomp as C, dnoise as Z; FPS=30.; SUB=7
@njit(inline='always')
def h3(i,j,k): n=(i*374761393+j*668265263+k*2147483647)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
@njit
def vn(x,y,z):
    i=math.floor(x); j=math.floor(y); k=math.floor(z); x-=i; y-=j; z-=k; i=int(i); j=int(j); k=int(k); u=x*x*(3-2*x); v=y*y*(3-2*y); w=z*z*(3-2*z)
    a=h3(i,j,k)*(1-u)+h3(i+1,j,k)*u; b=h3(i,j+1,k)*(1-u)+h3(i+1,j+1,k)*u; c=h3(i,j,k+1)*(1-u)+h3(i+1,j,k+1)*u; d=h3(i,j+1,k+1)*(1-u)+h3(i+1,j+1,k+1)*u
    return (a*(1-v)+b*v)*(1-w)+(c*(1-v)+d*v)*w
@njit
def turb(x,y,z,o):
    """billowy noise with sharp creases, 0..1"""
    s=0.; a=.5; t=0.
    for _ in range(o): s+=a*abs(vn(x,y,z)*2-1); t+=a; a*=.55; x,y,z=y*2.07+3.1,z*2.07+7.7,x*2.07+1.3
    return s/t
@njit(parallel=True)
def splat(lo,h,n,P,R,A,U,Vv,Wt):
    """occupancy, age, hue, velocity on a grid"""
    g=np.zeros((n[0],n[1],n[2],6),np.float32); order=np.argsort(P[:,0]); rm=R.max()*1.42
    for i in prange(n[0]):
        x=lo[0]+i*h; m0=np.zeros((n[1],n[2])); w0=np.zeros((n[1],n[2]))
        for qi in range(len(order)):
            q=order[qi]
            if P[q,0]<x-rm: continue
            if P[q,0]>x+rm: break
            r2=R[q]*R[q]*2.; dx=(P[q,0]-x)**2
            if dx>=r2: continue
            s=math.sqrt(r2-dx); j0=max(0,int((P[q,1]-s-lo[1])/h)); j1=min(n[1]-1,int((P[q,1]+s-lo[1])/h)+1); k0=max(0,int((P[q,2]-s-lo[2])/h)); k1=min(n[2]-1,int((P[q,2]+s-lo[2])/h)+1)
            for j in range(j0,j1+1):
                dy=dx+(P[q,1]-lo[1]-j*h)**2
                for k in range(k0,k1+1):
                    d=dy+(P[q,2]-lo[2]-k*h)**2
                    if d<r2:
                        f=(1-d/r2)*Wt[q]; w=f*f*f; m0[j,k]=max(m0[j,k],f)+.10*w*(1-m0[j,k]); w*=(1.03-A[q])**2; w0[j,k]+=w; g[i,j,k,1]+=w*A[q]; g[i,j,k,2]+=w*U[q]
                        for e in range(3): g[i,j,k,3+e]+=w*Vv[q,e]
        for j in range(n[1]):
            for k in range(n[2]):
                if w0[j,k]>0:
                    g[i,j,k,0]=m0[j,k]
                    for e in range(1,6): g[i,j,k,e]/=w0[j,k]
    return g
@njit
def fire(h,hue):
    """radiance of a flame: h 0 dull .. 1 hottest, hue 0 orange .. 1 blue"""
    h=min(max(h,0.),1.); i=.03+1.7*h+10.*h**2.5
    r=1.; g=.10+.52*h**1.25; b=.008+.24*h**2.6; r2=.035+.52*h**1.9; g2=.16+.62*h**1.15; b2=1.
    q=min(max((hue-.5)*3+.5,0.),1.); mid=1-abs(2*q-1); return i*(r*(1-q)+r2*q+.45*mid*h),i*(g*(1-q)+g2*q+.25*mid*h),i*(b*(1-q)+b2*q)
@njit(parallel=True)
def march(W,H,M,f,Zb,g,lo,h,T,step,kind,amb,sc,zs,em0,hs):
    out=np.zeros((H,W,4),np.float32); hi=lo+(np.array(g.shape[:3])-1.001)*h; per=.20; ph=(T/per)%1.; k1=math.floor(T/per); w1=1-abs(2*ph-1); ph2=(ph+.5)%1.; k2=math.floor(T/per+.5); w2=1-w1
    for py in prange(H):
        o=np.zeros(6)
        for px in range(W):
            cx=(px+.5-W/2)/f; cy=-(py+.5-H/2)/f; dx=M[0,0]*cx+M[0,1]*cy-M[0,2]; dy=M[1,0]*cx+M[1,1]*cy-M[1,2]; dz=M[2,0]*cx+M[2,1]*cy-M[2,2]; t0=.25; t1=Zb[py,px]; ln=math.sqrt(dx*dx+dy*dy+dz*dz)
            for ro,rd,a,b in ((M[0,3],dx,lo[0],hi[0]),(M[1,3],dy,lo[1],hi[1]),(M[2,3],dz,lo[2],hi[2])):
                if abs(rd)<1e-9: rd=1e-9
                q0=(a-ro)/rd; q1=(b-ro)/rd; t0=max(t0,min(q0,q1)); t1=min(t1,max(q0,q1))
            if t1<=t0: continue
            Tr=1.; r=gg=b_=0.; st=step/ln; t=t0+st*h3(px,py,int(T*30))
            while t<t1 and Tr>.012:
                x=M[0,3]+dx*t; y=M[1,3]+dy*t; z=M[2,3]+dz*t; gx=(x-lo[0])/h; gy=(y-lo[1])/h; gz=(z-lo[2])/h; i=int(gx); j=int(gy); k=int(gz); u=gx-i; v=gy-j; w=gz-k; occ=0.; sw=1e-9
                for e in range(6): o[e]=0.
                for a in (0,1):
                    for b in (0,1):
                        for c in (0,1):
                            q=(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w); m=g[i+a,j+b,k+c,0]; occ+=q*m
                            if m>0:
                                sw+=q
                                for e in range(1,6): o[e]+=q*g[i+a,j+b,k+c,e]
                if occ<=.02: t+=st*1.6; continue
                for e in range(1,6): o[e]/=sw
                age=o[1]; s=sc*(1.25-.45*age)
                if kind==0:
                    a1=ph*per; a2=ph2*per; n=w1*turb((x-o[3]*a1)*s+k1*3.7,(y-o[4]*a1)*s,(z-o[5]*a1)*s*zs-T*.9,4)+w2*turb((x-o[3]*a2)*s+k2*5.3+9,(y-o[4]*a2)*s,(z-o[5]*a2)*s*zs-T*.9,4); n=min(max((n-.16)/.50,0.),1.2)
                    d=occ-(.20+.95*age)*n-max(0.,age-.62)*.9
                    if d>0:
                        heat=min(1.,d*1.75)*(1.18-.92*age)*(1.22-.62*n)*hs; soot=max(0.,age-.38)*1.9; ab=min(1.,d*4.5)*(1.7+4.*soot); al=1-math.exp(-ab*step); c0,c1,c2=fire(heat,o[2]); em=al*(1-min(soot,.85))*em0; sm=al*min(soot,1.)*.5; r+=Tr*(em*c0+sm*amb[0]); gg+=Tr*(em*c1+sm*amb[1]); b_+=Tr*(em*c2+sm*amb[2]); Tr*=1-al*.92
                else:
                    n=turb((x-o[3]*.12)*s,(y-o[4]*.12)*s,(z-o[5]*.12)*s+7,4); d=occ-1.55*n-.42*age
                    if d>0:
                        l=.45+.55*min(1.,max(0.,(z-lo[2])/(hi[2]-lo[2])+.6*(1-n))); al=1-math.exp(-min(1.,d*2.6)*.62*(1-age)**1.4*step*2.0); r+=Tr*al*l*amb[0]; gg+=Tr*al*l*amb[1]; b_+=Tr*al*l*amb[2]; Tr*=1-al
                t+=st
            out[py,px,0]=r; out[py,px,1]=gg; out[py,px,2]=b_; out[py,px,3]=1-Tr
    return out
_tr={}
def track(i):
    """mouth position, direction and breath power of both dragons through a shot"""
    if i not in _tr:
        n=fight.CUT[i][1]; o=[[],[]]
        for k in range(n+1):
            q=fight.cast(i); [a.solve(k/FPS) for a in q]
            for a,b in zip(q,o): p,d=fight.aimed(a,k/FPS); b.append((*p,*d,a.g('fire',k/FPS)))
        _tr[i]=[np.array(b) for b in o]
    return _tr[i]
def rnd(i,n,s): r=np.random.default_rng(i*7919+s); return r.normal(size=n),r.random(n)
def puffs(f,part=-1):
    """all burning gas at this frame: position, radius, age 0..1, hue, velocity, weight"""
    i,t=fight.shot_of(f); O=[]; T=f/FPS; jets=part<0
    def add(p,r,a,u,v,w=1.): O.append((*p,r,a,u,*v,w))
    if i in(1,5) and jets:
        for who,tr in enumerate(track(i)):
            if i==5 and who: continue
            hv=who==0; V0=21. if hv else 23.; k=1.05
            for e in range(int(max(0,(t-.80)*FPS*SUB)),int(t*FPS*SUB)+1):
                te=e/(FPS*SUB); q=tr[min(int(te*FPS),len(tr)-1)]*(1-(te*FPS)%1)+tr[min(int(te*FPS)+1,len(tr)-1)]*((te*FPS)%1); pw=q[6] if i!=5 else max([w_[6] for w_ in tr[:min(int(te*FPS)+2,len(tr))]])          # the last breath never lets go
                if pw<.05: continue
                g,u=rnd(e+i*9000+who*50000,8,1); lf=(.52+.26*u[0]); tau=t-te; a=tau/lf
                if a>=1 or tau<0: continue
                pul=.82+.30*math.sin(te*37)*math.sin(te*23+who); d=q[3:6]+g[:3]*.050; d/=np.linalg.norm(d); v0=V0*(.80+.35*u[1])*pul; s=v0*(1-math.exp(-k*tau))/k; vv=v0*math.exp(-k*tau); p=q[:3]+d*s; v=d*vv; r=(.21+.105*s+.25*a*a)*(.75+.5*u[2])*(.55+.45*pw)
                if i==1:                                                        # the two jets crash into each other
                    xc=fight.clash(t)+(-.25 if hv else .25)+g[3]*.22; sg=1 if hv else -1
                    if (p[0]-xc)*sg>0:
                        sh=(xc-q[0])/(d[0]+1e-9); th=-math.log(max(1-sh*k/v0,1e-3))/k; tl=max(tau-th,0.); an=u[3]*2*math.pi; rd=np.array([sg*(-.22+.30*g[4]),math.cos(an),math.sin(an)*.95+.25]); sp=(4.2+4.6*u[4]); s2=sp*(1-math.exp(-2.6*tl))/2.6; p=q[:3]+d*sh+rd*s2+np.array([0,0,1.6*tl*tl]); v=rd*sp*math.exp(-2.6*tl); r=(.21+.105*sh)*(.75+.5*u[2])+.80*tl**.8*(.7+.6*u[5]); a=min(1.,a*.25+tl*1.50)
                        if a>=1: continue
                if p[2]<.15: v[2]=abs(v[2])*.2; p[2]=.15+.25*abs(p[2])
                add(p,r,a,float(who),v,.55+.45*min(1.,pw*1.2))
    if jets and ((i==1 and T>fight.BLAST-.02) or i==2):                                     # the explosion, and what still burns after it
        tb=T-fight.BLAST; c=np.array([fight.clash(fight.BLAST-54/FPS),0,3.7]) if i==1 else np.array([2.7,.0,2.3])
        for e in range(420):
            g,u=rnd(e+300,8,2); st=.30*u[5]**2 if i==1 else .50*u[5]; tau=tb-st*(.6 if i==1 else 1.); lf=(.55+.75*u[0]) if i==1 else (.24+.34*u[0])
            if tau<=0 or tau>lf: continue
            d=g[:3]/np.linalg.norm(g[:3])*np.array([1.,.9,.75]); d[2]=d[2]*.8+.18; sp=(7+17*u[1]); k=3.2; s=sp*(1-math.exp(-k*tau))/k; p=c+d*s*(.60 if i==2 else 1)+np.array([0,0,2.4*tau*tau]); v=d*sp*math.exp(-k*tau)+np.array([0,0,4.8*tau]); p[2]=max(p[2],.15); a=tau/lf; add(p,(.35+(1.15 if i==1 else .80)*a**.6)*(.6+.7*u[2]),a,1. if (e%5<(2 if i==1 else 1) and d[0]>-.2) else 0.,v)
    return np.array(O,float) if O else np.zeros((0,10))
GF=((12.5,9.,1.8),(2.4,9.5,1.6),(-9.5,8.5,1.6),(-3.6,7.4,1.0),(6.8,7.2,1.1),(-9.4,-3.2,.42),(10.8,4.2,.70))          # burning ground, far to near
@njit(parallel=True)
def flame_grid(n,h,lo,x0,y0,z0,s,T):
    """a patch of burning ground: wide at the foot, licking upwards, always moving"""
    g=np.zeros((n[0],n[1],n[2],6),np.float32); top=2.5*s**.8
    for i in prange(n[0]):
        x=(lo[0]+i*h-x0)/(1.25*s)
        for j in range(n[1]):
            y=(lo[1]+j*h-y0)/(.62*s); w=.36+1.05*vn(x*2.6+T*1.3,y*2.+x0,T*2.2)
            for k in range(n[2]):
                z=(lo[2]+k*h-z0)/(top*w)
                if z<-.05 or z>1: continue
                zz=max(z,0.); sw=.10*math.sin(zz*5-T*7+x*3); r2=(x+sw*zz)**2*(1+1.6*zz)+y*y*(1+1.2*zz); o=(1-r2*(1.+.9*(vn(x*4+x0,y*4,T*3)-.4)))*(1-zz**1.5)*min(1.,max(0.,(z+.05)*7.))
                if o>0: g[i,j,k,0]=min(1.,o*1.25); g[i,j,k,1]=.16+.62*zz; g[i,j,k,3]=.4; g[i,j,k,5]=3.6*s**.4
    return g
def ground_fire(j,cam,Zb,T):
    x,y,s=GF[j]; z=Z.ground(x,y,3)-.05; h=max(.05,.055*s); lo=np.array([x-1.6*s,y-.8*s,z-.05]); n=np.ceil(np.array([3.2*s,1.6*s,3.2*s**.8])/h).astype(int)+2; g=flame_grid(n,h,lo,x,y,z,s,T+j*3.7); return march(cam.W,cam.H,cam.M,cam.f,Zb,g,lo,h,T+j*.7,.05,0,np.array((.05,.04,.035)),1.9/s**.5,.40,.42,1.)
def dust(f):
    O=[]; T=f/FPS; i,_=fight.shot_of(f)
    for n,(t0,x,y,z,s) in enumerate(fight.HIT):
        if z>=1 or fight.shot_of(min(int(t0*FPS),299))[0]!=i: continue
        for e in range(int(44*s)):
            g,u=rnd(e+n*400+60000,6,5); tau=T-t0-.05*u[3]; lf=.9+1.2*u[0]
            if tau<=0 or tau>lf: continue
            an=u[1]*6.283; sp=(3+8*u[2])*s**.6; k=2.6; q=sp*(1-math.exp(-k*tau))/k; a=tau/lf; r=(.35+1.25*a**.55)*(.6+.7*u[4])*s**.35; O.append((x+math.cos(an)*q,y+(math.sin(an) if s<1.2 else .25+abs(math.sin(an)))*q*.8,max(.1,.15+r*.35+(.6+2.6*u[5])*s*(1-math.exp(-2*tau))*.6),r,a,0.,math.cos(an)*sp*math.exp(-k*tau),math.sin(an)*sp*math.exp(-k*tau),.8,1.))
    return np.array(O,float) if O else np.zeros((0,10))
def volume(O,cam,Zb,T,kind,h,step,amb=(.07,.055,.05),sc=1.5,zs=1.,em=1.,hs=1.):
    W,H=cam.W,cam.H
    if len(O)==0: return np.zeros((H,W,4),np.float32)
    P,R=O[:,:3],O[:,3]; lo=(P-R[:,None]*1.45).min(0); hi=(P+R[:,None]*1.45).max(0); lo[2]=max(lo[2],-.4); n=np.ceil((hi-lo)/h).astype(int)+2; g=splat(lo,h,n,P,R,O[:,4],O[:,5],O[:,6:9],O[:,9]); return march(W,H,cam.M,cam.f,Zb,g,lo,h,T,step,kind,np.array(amb,float),sc,zs,em,hs)
def streaks(c,z,cam,X0,X1,col,sz,I):
    """bright flying sparks drawn as short lines"""
    x0,y0,d0=cam.proj(X0); x,y,d=cam.proj(X1); W,H=cam.W,cam.H
    for i in range(len(x)):
        if d[i]<.5 or d0[i]<.5 or not(-40<x[i]<W+40 and -40<y[i]<H+40): continue
        if z[min(max(int(y[i]),0),H-1),min(max(int(x[i]),0),W-1)]<d[i]: continue
        rp=sz[i]*cam.f/d[i]; ra=max(rp,.75); L=math.hypot(x[i]-x0[i],y[i]-y0[i]); L=min(L,W*.12); m=max(1,int(L/ra*1.1)); a=I[i]*min(1.,(rp/ra)**1.3)
        for u in np.linspace(0,1,m+1):
            X,Y=x0[i]+(x[i]-x0[i])*u,y0[i]+(y[i]-y0[i])*u; q=int(2.5*ra)+1; a0,a1,b0,b1=max(0,int(X)-q),min(W,int(X)+q+1),max(0,int(Y)-q),min(H,int(Y)+q+1)
            if a0>=a1 or b0>=b1: continue
            yy,xx=np.ogrid[b0:b1,a0:a1]; c[b0:b1,a0:a1]+=(np.exp(-((xx+.5-X)**2+(yy+.5-Y)**2)/(ra*ra))*a*(.2+.8*u)/(1+.22*m))[...,None]*np.array(col[i],np.float32)
def sparks(f,c,z,cam):
    i,t=fight.shot_of(f); T=f/FPS; A,B,C_,S,I=[],[],[],[],[]
    def fly(p,v,tau,lf,col,sz,br,k=.9,gr=7.):
        pos=lambda q: p+v*(1-math.exp(-k*q))/k-np.array([0,0,.5*gr*q*q]); a,b=pos(max(tau-1/55,0)),pos(tau)
        if b[2]<.03: return
        A.append(a); B.append(b); C_.append(col); S.append(sz); I.append(br*(1-tau/lf)**.7)
    for n,(t0,x,y,zz,s) in enumerate(fight.HIT):
        if fight.shot_of(min(int(t0*FPS),299))[0]!=i or T<t0: continue
        for e in range(int((110 if zz>1 else 60)*s)):
            g,u=rnd(e+n*300+90000,4,6); lf=.35+.75*u[0]; tau=T-t0-.03*u[2]
            if 0<tau<lf: fly(np.array([x,y,zz]),g[:3]*(4.6*s**.4)+np.array([0,-1.2,2.8]),tau,lf,(1,.46,.13),.013+.012*u[1],26.)
    if i in(1,2):
        c0=np.array([0,0,3.9]); base=54/FPS
        for e in range(700 if i==1 else 260):
            g,u=rnd(e+120000,4,7); t0=base+.62+1.15*u[3] if e<380 else fight.BLAST; tau=T-t0; lf=.4+.9*u[0]
            if 0<tau<lf: fly(c0+np.array([fight.clash(t0-base),0,0]),g[:3]*(4.2 if e<380 else 9.)+np.array([0,0,1.6]),tau,lf,(1,.44,.12) if e%3 else (.35,.62,1.),.011+.012*u[1],30.)
    if A: streaks(c,z,cam,np.array(A),np.array(B),C_,S,I)
def bolts(f,cam,H,W,zi):
    """forked lightning far behind the mountains"""
    o=np.zeros((H,W),np.float32); fl=0
    for n,(b,a) in enumerate(fight.BOLT):
        if not 0<=f-b<5 or fight.shot_of(b)[0]==4: continue                      # shot 5 only gets the flash
        r=np.random.default_rng(500+n); i=fight.shot_of(b)[0]; M,le=fight.camera(i,fight.shot_of(b)[1]); fw=-M[:3,2]; az=math.atan2(fw[1],fw[0])+r.uniform(-.42,.42); base=np.array([math.cos(az),math.sin(az),0])*420; amp=a*math.exp(-(f-b)/1.5)
        def fork(p,q,w,dep):
            pts=[p,q]
            for k in range(7): pts=[x for s,e in zip(pts[:-1],pts[1:]) for x in (s,(s+e)/2+r.normal(size=3)*np.linalg.norm(e-s)*.11*np.array([1,1,.5]))]+[pts[-1]]
            x,y,d=cam.proj(np.array(pts)); u=np.linspace(0,1,14)[:,None]; X=(x[:-1]*(1-u)+x[1:]*u).T.ravel(); Y=(y[:-1]*(1-u)+y[1:]*u).T.ravel(); k=(X>1)&(X<W-2)&(Y>1)&(Y<H-2)&(np.tile(d[1:],(14,1)).T.ravel()>1); np.add.at(o,(Y[k].astype(int),X[k].astype(int)),w*amp)
            if dep<2:
                for _ in range(4 if dep==0 else 1): j=r.integers(20,100); fork(pts[j],pts[j]+np.array([r.normal()*45,r.normal()*45,-r.uniform(25,75)]),w*.38,dep+1)
        fork(base+np.array([r.normal()*40,0,400]),base+np.array([r.normal()*30,r.normal()*30,8]),1.,0); fl=1
    if not fl: return None
    o=np.minimum(o,2.5)*(zi>300); s=W/1920; ob=np.minimum(o,.8); return gaussian_filter(o,.9*s)*22+gaussian_filter(ob,5*s)*8+gaussian_filter(ob,40*s)*9
def up(a,W,H,m=Image.BICUBIC): return np.stack([np.asarray(Image.fromarray(a[...,i].astype(np.float32)).resize((W,H),m)) for i in range(a.shape[2])],-1)
def compose(f,exr,W):
    c,z=C.load(exr); h0,w0=z.shape; H=W*9//16; i,t=fight.shot_of(f); T=f/FPS; M,lens=fight.camera(i,t); c=np.minimum(c,60)
    z=median_filter(np.minimum(z,1e5),3)
    if W!=w0: l=np.log1p(np.maximum(c,0)); l=up(l,W,H,Image.LANCZOS); l=l+.35*(l-gaussian_filter(l,(1.1,1.1,0))); c=np.expm1(np.maximum(l,0)).astype(np.float32)
    zi=np.asarray(Image.fromarray(z).resize((W,H),Image.NEAREST)); cam=C.Cam(M,lens,W,H); b=bolts(f,cam,H,W,zi)
    if b is not None: c=c+b[...,None]*np.array([.72,.82,1.],np.float32)
    w2,h2=(1280,720) if W>1300 else (W*2//3,H*2//3); zs=np.asarray(Image.fromarray(np.minimum(z,1e4)).resize((w2,h2),Image.NEAREST)).astype(float); cs=C.Cam(M,lens,w2,h2); fl=fight.flash(f); P=puffs(f); warm=.25 if i in(2,4,5) else .1
    d=volume(dust(f),cs,zs,T,1,.16,.11,(.10+.40*warm+.5*fl,.085+.20*warm+.52*fl,.080+.08*warm+.55*fl),.95); d=up(gaussian_filter(d,(.8,.8,0)),W,H); c=c*(1-d[...,3:])+d[...,:3]
    v=volume(P,cs,zs,T,0,.085,.060 if i!=5 else .045,sc=2.0 if i!=5 else 4.2,em=1. if i!=5 else .62,hs=1. if i!=5 else .60)
    if i>=2:                                                                     # ground fires, far ones first, then the big fire over them
        for a in (ground_fire(j,cs,zs,T) for j in ((6,5,4,3,2,1,0) if i<5 else (4,3,2,1,0))): v=np.dstack([v[...,:3]+a[...,:3]*(1-v[...,3:]),v[...,3:]+a[...,3:]*(1-v[...,3:])]) if False else (np.dstack([a[...,:3]*(1-v[...,3:])+v[...,:3],1-(1-a[...,3:])*(1-v[...,3:])]))
    e=.25/FPS; far=np.array([[M[0,3]-M[0,2]*13,M[1,3]-M[1,2]*13,M[2,3]-M[2,2]*13]]); a=[C.Cam(fight.camera(i,t+q_)[0],lens,w2,h2).proj(far) for q_ in (-e,e)]; dx,dy=float(a[1][0][0]-a[0][0][0]),float(a[1][1][0]-a[0][1][0]); m=min(int(math.hypot(dx,dy)/1.6),14)
    if m>=1: from scipy.ndimage import shift as sh_; v=sum(sh_(v,(dy*k_/m-dy/2,dx*k_/m-dx/2,0),order=1,mode='nearest') for k_ in range(m+1))/(m+1)        # camera motion blur
    v=up(gaussian_filter(v,(.45,.45,0)),W,H); c=c*(1-np.clip(v[...,3:],0,1))+np.maximum(v[...,:3],0)
    if i==1 and t>.70:                                                           # white-hot heart where the two fires meet, shining through the flames
        px_,py_,d_=cam.proj(np.array([[fight.clash(min(t,fight.BLAST-54/FPS)),0.,3.95]])); u_=cam.f/float(d_[0]); yy,xx=np.ogrid[:H,:W]; X_=(xx-float(px_[0]))/u_; Y_=(yy-float(py_[0]))/u_; tex=np.clip(v[...,:3].max(-1),0,2.5); tex=tex/(tex+.5)*np.clip(v[...,3],0,1)
        a_=min(1.,(t-.70)/.22)*(1. if T<fight.BLAST else max(0.,1-(T-fight.BLAST)/.16))*(.86+.14*math.sin(T*71)*math.sin(T*43+1)); k_=1+.55*max(0.,(t-1.2)/.6)
        g1=np.exp(-((X_/(.34*k_))**2+(Y_/(.72*k_))**2)); g2=np.exp(-((X_/(.95*k_))**2+(Y_/(1.35*k_))**2)); c=c+(a_*(g1*(.35+1.5*tex)*5.5))[...,None].astype(np.float32)*np.array([1.,.86,.74],np.float32)+(a_*g2*(.05+tex)*.95)[...,None].astype(np.float32)*np.array([1.,.62,.50],np.float32)
    sparks(f,c,zi,cam); c=C.specks(c.astype(np.float32),zi,cam,31+i,900,((-16,-13,0),(18,14,11)),(1,.27,.04),.0085,17.,(1.8,-.5,1.7),1/45,t=T,twinkle=.3,near=3.2)
    bl=max(0.,1-abs(T-fight.BLAST-.07)/.13)*(i==1); c=c*(1+1.5*bl)+np.array([1.1,.62,.38],np.float32)*(bl*1.2)
    c=C.glow(c,1.0)
    if f>=293: c=c*np.array([[.80,.74,.66],[.56,.46,.34],[.34,.24,.14],[.17,.10,.045],[.065,.030,.012],[.018,.007,.003],[0,0,0]][f-293],np.float32)      # burns out to black
    g=C.grade(c,f,ex=1.30,vig=.34,sat=1.05,grain=.011); fd=1.
    if f<5: fd=((f+1)/6)**1.2
    return (g*fd).astype(np.uint8) if fd<1 else g
if __name__=='__main__':
    ex,out,w,fr=sys.argv[1:5]; fr=list(range(int(fr.split(':')[0]),fight.N,int(fr.split(':')[1]))) if ':' in fr else [int(x) for x in fr.split(',')]; os.makedirs(out,exist_ok=True); import time
    for f in fr:
        p=f'{out}/{f:04d}.png'; e=f'{ex}/{f:04d}.exr'
        if os.path.exists(p): continue
        while not os.path.exists(e.replace('.exr','_fx.npz')): time.sleep(2)
        t0=time.time(); Image.fromarray(compose(f,e,int(w))).save(p,compress_level=2); print('fx',f,round(time.time()-t0,1),flush=True)
