"""ready-made moves.  every bone's own axes = world axes: x side, y back, z up.  rot x>0 nods the nose down... (nose is -y)"""
import math, numpy as np
A=np.array; pi=math.pi; sin,cos=math.sin,math.cos; D=pi/180
def rx(a): c,s=cos(a*D),sin(a*D); return A([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=cos(a*D),sin(a*D); return A([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=cos(a*D),sin(a*D); return A([[c,-s,0],[s,c,0],[0,0,1]])
def R(nod=0,roll=0,turn=0): return rz(turn)@ry(roll)@rx(nod)
def K(t,*k):
    """smooth keys"""
    k=sorted(k)
    if t<=k[0][0]: return k[0][1]
    for (a,u),(b,v) in zip(k,k[1:]):
        if t<=b: x=(t-a)/(b-a); x=x*x*(3-2*x); return u+(v-u)*x
    return k[-1][1]
def noise(t,s,f=1):                                                                          # smooth loop-safe wobble, t in 0..1
    r=np.random.default_rng(s); return sum(r.uniform(-1,1)*sin(2*pi*(n*t*f)+r.uniform(0,6.28))/n**.6 for n in (1,2,3,5))/1.9
def rot2q(m):
    t=np.trace(m)
    if t>0: s=math.sqrt(t+1)*2; q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
    elif m[0,0]>m[1,1] and m[0,0]>m[2,2]: s=math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; q=[s/4,(m[0,1]+m[1,0])/s,(m[0,2]+m[2,0])/s,(m[2,1]-m[1,2])/s]
    elif m[1,1]>m[2,2]: s=math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; q=[(m[0,1]+m[1,0])/s,s/4,(m[1,2]+m[2,1])/s,(m[0,2]-m[2,0])/s]
    else: s=math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; q=[(m[0,2]+m[2,0])/s,(m[1,2]+m[2,1])/s,s/4,(m[1,0]-m[0,1])/s]
    q=A(q); return q/np.linalg.norm(q)
def basis(e,n): e=e/np.linalg.norm(e); n=n-e*(n@e); n=n/np.linalg.norm(n); return A([e,n,np.cross(e,n)]).T
class Pose:
    def __init__(s,c):
        s.n=[b[0] for b in c.B]; s.par=[b[1] for b in c.B]; s.rest=A([b[2] for b in c.B]); s.i={n:k for k,n in enumerate(s.n)}; s.off=A([s.rest[k]-(s.rest[p] if p>=0 else 0) for k,p in enumerate(s.par)]); s.kids=[[j for j,p in enumerate(s.par) if p==k] for k in range(len(s.n))]; s.reset()
    def reset(s): s.L=[np.eye(3) for _ in s.n]; s.T=np.zeros((len(s.n),3))
    def set(s,b,nod=0,roll=0,turn=0,move=None):
        k=s.i[b]; s.L[k]=R(nod,roll,turn)
        if move is not None: s.T[k]=move
    def add(s,b,nod=0,roll=0,turn=0): k=s.i[b]; s.L[k]=s.L[k]@R(nod,roll,turn)
    def both(s,b,nod=0,roll=0,turn=0): s.add(b+'L',nod,roll,turn); s.add(b+'R',nod,-roll,-turn)
    def glob(s,k):
        ch=[]; 
        while k>=0: ch.append(k); k=s.par[k]
        G=np.eye(3); p=np.zeros(3)
        for k in ch[::-1]: p=p+G@(s.off[k]+s.T[k]); G=G@s.L[k]
        return G,p
    def orient(s,b,G): k=s.i[b]; P=s.glob(s.par[k])[0]; s.L[k]=P.T@G
    def ik(s,a,b,e,tar,pole=None):
        """bend bones a,b so that joint e lands on tar"""
        a,b,e=s.i[a],s.i[b],s.i[e]; A0,B0,C0=s.rest[a],s.rest[b],s.rest[e]; GP,_=s.glob(s.par[a]); p=s.glob(a)[1]; la=np.linalg.norm(B0-A0); lb=np.linalg.norm(C0-B0); u=tar-p; d=np.linalg.norm(u); u=u/d; d=min(max(d,abs(la-lb)*1.02+1e-4),(la+lb)*.9992)
        m0=(B0-A0)-(C0-A0)*((B0-A0)@(C0-A0))/((C0-A0)@(C0-A0)); m0/=np.linalg.norm(m0); v=GP@m0 if pole is None else A(pole,float); v=v-u*(v@u); v/=np.linalg.norm(v); x=(la*la-lb*lb+d*d)/(2*d); h=math.sqrt(max(la*la-x*x,0)); B=p+u*x+v*h; C=p+u*d; w0=np.cross(C0-A0,m0); w=np.cross(u,v)
        Ga=basis(B-p,w)@basis(B0-A0,w0).T; Gb=basis(C-B,w)@basis(C0-B0,w0).T; s.L[a]=GP.T@Ga; s.L[b]=Ga.T@Gb
    def quats(s): return A([rot2q(m) for m in s.L]),s.off+s.T
def leg3(p,n,tip,tar,G):
    """three-part leg: last part keeps the direction G, its end on tar"""
    a,b,c=n; k=p.i[c]; p.ik(a,b,c,tar-G@(tip-p.rest[k])); p.orient(c,G)
# --------------------------------------------------------------------------- the stalker
def gaunt_feet(p,L=(0,0,0),Ri=(0,0,0),pl=0,pr=0,tl=0,tr=0):
    for s_,o,pi_,tw in (('L',L,pl,tl),('R',Ri,pr,tr)):
        f=p.i['foot'+s_]; tip=p.rest[p.i['toe'+s_]]; G=R(pi_,0,tw); tar=p.rest[f]+A(o)+(np.eye(3)-G)@(tip-p.rest[f]) ; p.ik('leg'+s_,'shin'+s_,'foot'+s_,tar); p.orient('foot'+s_,G); p.orient('toe'+s_,R(min(pi_,0)*0,0,tw))
def fingers(p,s_,curl,spread=0,t=0,seed=0):
    for i in range(4): w=noise(t,seed+i,2)*5; p.add(f'f{i+1}a{s_}',-curl*.6+w,(i-1.5)*spread*(1 if s_=='L' else -1)*-1); p.add(f'f{i+1}b{s_}',-curl*.9+w)
    p.add('ta'+s_,-curl*.4,(8+curl*.2)*(1 if s_=='L' else -1)*-1*0); p.add('tb'+s_,-curl*.6)
def gaunt(p,c,t):
    w=2*pi*t
    if c=='idle':
        b=sin(w); p.set('hips',4,1.5*sin(w),0,move=(0.012*sin(w),0,-.055+.010*b)); p.add('spine1',3+b); p.add('spine2',3+1.5*b); p.add('chest',2+2*b,noise(t,1)*2); tw=K(t,(0,0),(.52,0),(.55,1),(.58,-.4),(.61,.8),(.66,0),(1,0)); p.add('neck1',4,noise(t,2)*6,noise(t,3)*8); p.add('neck2',2,noise(t,4)*5+tw*10); p.add('head',2-2*b,noise(t,5)*7+tw*24,noise(t,6)*9); p.add('jaw',-10+6*b+tw*8); p.both('clav',0,-2*b)
        for s_,g in (('L',1),('R',-1)): p.add('arm'+s_,4+2*sin(w+g),-3*g+1.5*g*b); p.add('fore'+s_,-6+3*sin(w+g*.7)); p.add('hand'+s_,-6,0,0); fingers(p,s_,12+8*sin(w*2+g),3,t,10+5*g)
        gaunt_feet(p)
    elif c=='walk':
        s=sin(w); p.set('hips',9,3*s,5*s,move=(.035*s,0,-.15+.030*cos(2*w))); p.add('spine1',5,-2*s,-3*s); p.add('spine2',6,-2*s,-4*s); p.add('chest',6,-2*s,-6*s); p.add('neck1',-7,0,3*s); p.add('neck2',-8,3*s,3*s); p.add('head',-8+3*cos(2*w),-6*s,2*s); p.add('jaw',-6+6*sin(2*w))
        def foot(q): q%=1; return ((0,.34-.68*q/.62*1.,0),0) if False else (((0,-.36+.72*q/.62,0),K(q,(.38,0),(.62,26))) if q<.62 else ((0,.36-.72*K(q,(.62,0),(1,1)),.20*sin(pi*(q-.62)/.38)),K(q,(.62,26),(.80,18),(1,-8))))
        L,a=foot(t); r,b=foot(t+.5); gaunt_feet(p,L,r,a,b)
        for s_,g,q in (('L',1,s),('R',-1,-s)): p.add('arm'+s_,-4+24*cos(w)*g*1.,-6*g); p.add('fore'+s_,-16-10*cos(w)*g); p.add('hand'+s_,8*cos(w+.6)*g); fingers(p,s_,16+8*q,5,t,3)
    elif c=='attack':
        W=K(t,(0,0),(.30,1),(.42,1),(.50,-1),(.62,-.95),(1,0)); up=K(t,(0,0),(.30,1),(.42,1.05),(.54,0),(1,0)); go=K(t,(0,0),(.40,-.10),(.52,1),(.66,.95),(1,0)); p.set('hips',4+20*go-10*up,0,18*W*1.,move=(0,.10*up-.34*go,-.07-.16*go)); p.add('spine1',-6*up+10*go,0,6*W); p.add('spine2',-8*up+12*go,0,8*W); p.add('chest',-10*up+14*go,0,10*W); p.add('neck1',8*up-14*go); p.add('neck2',6*up-14*go); p.add('head',-6*up-8*go,8*W); p.add('jaw',-4*up+20*go-6)
        p.add('clavR',0,22*up); p.add('armR',-152*up-62*go*(1-up),26*up,-14*up+30*go); p.add('foreR',-52*up-14*go); p.add('handR',34*up-22*go); fingers(p,'R',-8*up+26*go,9*up+4); p.add('clavL',0,-6*up); p.add('armL',22*up-64*K(t,(0,0),(.50,0),(.60,1),(.70,1),(1,0)),-16*up-10); p.add('foreL',-28*up-20); fingers(p,'L',10,8*up+3); gaunt_feet(p,(.02,-.36*K(t,(0,0),(.34,0),(.50,1),(.75,1),(1,0)),.12*sin(pi*min(max((t-.34)/.16,0),1))+.08*sin(pi*min(max((t-.75)/.25,0),1))),(0,.06*0,0),0,18*max(go,0))
    elif c=='scream':
        u=K(t,(0,0),(.22,-.45),(.36,1),(.80,1),(1,0)); sh=u*(t>.30)*(t<.86)*sin(t*150); p.set('hips',4-10*u,0,0,move=(0,.04*u,-.07-.10*max(-u,0)+.04*u)); p.add('spine1',3-9*u); p.add('spine2',3-11*u); p.add('chest',2-13*u+.6*sh,0,.8*sh); p.add('neck1',4+4*u); p.add('neck2',2-10*u); p.add('head',2-20*u+1.2*sh,1.6*sh,noise(t,3)*6*u); p.add('jaw',-10+44*max(u,0)+2.0*sh)
        for s_,g in (('L',1),('R',-1)): p.add('clav'+s_,0,-14*g*u); p.add('arm'+s_,-8*u-3,-44*g*u-3*g,0); p.add('fore'+s_,-46*max(u,0)-14*max(-u,0)); p.add('hand'+s_,-34*u); fingers(p,s_,24*max(u,0)+10+3*sh,11*max(u,0))
        gaunt_feet(p,(.05*max(u,0),0,0),(-.05*max(u,0),0,0),0,0,8*u,-8*u)
    elif c=='crawl':
        s=sin(w); p.set('hips',52,4*s,6*s,move=(.03*s,.32,-.74+.02*cos(2*w))); p.add('spine1',8,0,-4*s); p.add('spine2',4,0,-5*s); p.add('chest',-4,-3*s,-7*s); p.add('neck1',-32,0,4*s); p.add('neck2',-26,5*s,0); p.add('head',-24+4*cos(2*w),-14*s+8*noise(t,3),0); p.add('jaw',4+8*sin(2*w))
        def st(q,l): q%=1; return A([0,-l+2*l*q/.6,0]) if q<.6 else A([0,l-2*l*K(q,(.6,0),(1,1)),.17*sin(pi*(q-.6)/.4)])
        for s_,g,q in (('L',1,t+.5),('R',-1,t)): p.ik('arm'+s_,'fore'+s_,'hand'+s_,A([.50*g,-.92,.20])+st(q,.26),pole=(.75*g,.35,.8)); p.orient('hand'+s_,R(-58,0,8*g)); fingers(p,s_,-20,10)
        for s_,g,q in (('L',1,t),('R',-1,t+.5)): f=p.i['foot'+s_]; p.ik('leg'+s_,'shin'+s_,'foot'+s_,A([.36*g,.38,.17])+st(q,.24),pole=(.9*g,-.55,.7)); p.orient('foot'+s_,R(0,0,20*g))
    elif c=='death':
        f=K(t,(0,0),(.16,-.3),(.34,.45),(.58,1),(1,1)); h=K(t,(0,0),(.12,-1),(.30,.4),(1,0)); b=K(t,(0,0),(.56,0),(.66,1),(.76,0),(1,0)); p.set('hips',4+72*max(f,0)+12*min(f,0),6*f,10*f,move=(.04*f,.02-.10*f,-.06-1.05*max(f,0)**1.25+.03*b)); p.add('spine1',8*f+4*h); p.add('spine2',10*f+6*h,0,4*f); p.add('chest',6*f+8*h,6*f); p.add('neck1',-6*f-8*h,0,14*f); p.add('neck2',-2*f-8*h,10*f); p.add('head',4*f-16*h,16*f,20*f); p.add('jaw',-6+26*abs(h)+10*max(f,0))
        q=max(f,0)
        for s_,g in (('L',1),('R',-1)):
            p.add('clav'+s_,0,-6*g*q); tar=A([.56*g+.10*q*(g>0),-.92-.18*(g>0),.055]); a0=p.glob(p.i['hand'+s_])[1]; e_=K(t,(.18,0),(.60,1)); p.ik('arm'+s_,'fore'+s_,'hand'+s_,a0*(1-e_)+tar*e_+A([0,0,.10*sin(pi*e_)]),pole=(.8*g,.2,.8)); p.orient('hand'+s_,R(-80*e_,0,20*g*e_)); fingers(p,s_,14*(1-e_)+6,6)
        for s_,g in (('L',1),('R',-1)): f0=p.rest[p.i['foot'+s_]]; e_=K(t,(.30,0),(.62,1)); p.ik('leg'+s_,'shin'+s_,'foot'+s_,f0+A([.05*g*e_,.30*e_+.12*(g<0)*e_,-.07*e_]),pole=(.7*g*e_+.05*g,-1,.25*e_)); p.orient('foot'+s_,R(66*e_,0,14*g*e_))
# --------------------------------------------------------------------------- the skinless hound
def paws(p,F,H,pf=(0,0),ph=(0,0)):
    """offsets for front (L,R) and hind (L,R) paws"""
    for k,s_ in enumerate('LR'):
        w=p.i['paw'+s_]; G=R(pf[k]); p.ik('arm'+s_,'fore'+s_,'paw'+s_,p.rest[w]+A(F[k])+A([0,0,max(0,pf[k])*.0015])); p.orient('paw'+s_,G); w=p.i['hpaw'+s_]; G=R(ph[k]*.6); leg3(p,('leg'+s_,'shin'+s_,'hock'+s_),p.rest[w],p.rest[w]+A(H[k]),G); p.orient('hpaw'+s_,R(ph[k]*.4))
def tail(p,n,t,amp,lift=0,sp=1,pre='tail',cnt=5,side=1.): 
    for i in range(cnt): p.add(f'{pre}{i+1}',lift+amp*.35*sin(2*pi*t*sp*2-i*.8),0,side*amp*sin(2*pi*t*sp-i*.75))
Z=(0,0,0)
def ripjaw(p,c,t):
    w=2*pi*t; J=lambda a,s_=14: (p.add('jawL',a,-s_*0,s_),p.add('jawR',a,0,-s_))                # open: nod down and spread
    if c=='idle':
        b=sin(w); p.set('hips',0,1.2*sin(w),0,move=(.012*sin(w),0,-.030+.006*b)); p.add('spine2',.8*b); p.add('chest',1.5*b,-1.*sin(w)); p.add('neck1',6+2*b,0,noise(t,1)*9); p.add('neck2',4,0,noise(t,1)*9); p.add('head',-4-2*b,noise(t,3)*10,noise(t,2)*10); J(-10+4*b+K(t,(0,0),(.6,0),(.64,10),(.68,0),(.72,8),(.78,0),(1,0)),-8+2*b); p.add('tongue1',4*b,0,8*sin(w*2)); p.add('tongue2',6*b,0,14*sin(w*2-1)); tail(p,5,t,13,2); paws(p,(Z,Z),(Z,Z)); p.both('shoulder',b)
    elif c=='run':
        a=sin(w); b=cos(w); p.set('hips',-9*a,0,0,move=(0,0,.03+.10*sin(w+.9))); p.add('spine1',12*a); p.add('spine2',11*a); p.add('chest',8*a-4); p.add('neck1',-13*a+3); p.add('neck2',-8*a-4); p.add('head',-4*a-6); J(2+8*sin(w+1),-2+3*a); p.add('tongue1',10*b); p.add('tongue2',16*sin(w-1)); tail(p,5,t,5,-3+4*a,1,side=.6)
        def g(q,l,h,f): q%=1; return (0,-l+2*l*q/.42+f,0) if q<.42 else (0,l-2*l*K(q,(.42,0),(1,1))+f,h*sin(pi*(q-.42)/.58)**.8)
        paws(p,(g(t+.02,.36,.34,-.05),g(t+.14,.36,.34,-.05)),(g(t+.52,.40,.28,-.10),g(t+.62,.40,.28,-.10)),[K((t+o)%1,(0,-10),(.25,0),(.44,45),(.7,80),(1,-10)) for o in (.02,.14)],[K((t+o)%1,(0,-10),(.25,10),(.44,55),(.7,60),(1,-10)) for o in (.52,.62)])
    elif c=='attack':
        cr=K(t,(0,0),(.26,1),(.36,1),(.46,0),(1,0)); go=K(t,(0,0),(.34,-.15),(.48,1),(.60,1),(1,0)); sh=K(t,(0,0),(.52,0),(.57,1),(.62,-1),(.67,1),(.72,-.8),(.80,0),(1,0)); p.set('hips',4*cr-7*go,0,0,move=(0,.13*cr-.40*go,-.12*cr-.02*abs(go))); p.add('spine2',5*cr-3*go); p.add('chest',5*cr+4*go,4*sh); p.add('neck1',-16*cr+20*go,0,10*sh); p.add('neck2',-10*cr+10*go,0,12*sh); p.add('head',10*cr-18*go,14*sh,10*sh); op=K(t,(0,0),(.26,.5),(.44,1),(.52,-.15),(.80,-.10),(1,0)); J(-12+38*op,-6+20*op); p.add('tongue1',-10*op); tail(p,5,t,14*cr+5,8*cr); paws(p,((0,-.30*max(go,0),.08*sin(pi*min(max((t-.36)/.12,0),1))),(0,-.10*max(go,0),0)),(Z,Z)); p.both('shoulder',-8*cr+6*go)
    elif c=='roar':
        u=K(t,(0,0),(.20,-.5),(.36,1),(.80,1),(1,0)); s=max(u,0)*sin(t*140); p.set('hips',2*u,0,0,move=(0,.05*u,-.03-.05*max(-u,0)-.05*max(u,0))); p.add('chest',-7*u+.5*s); p.add('neck1',-16*u); p.add('neck2',-10*u); p.add('head',8*u+s,1.4*s,8*sin(w*2)*max(u,0)); J(-12+42*max(u,0)+1.5*s,-8+24*max(u,0)); p.add('tongue1',18*max(u,0)+5*s*.5); p.add('tongue2',10*u,0,14*sin(w*5)*max(u,0)); tail(p,5,t,16,-9*u,2); paws(p,((.06*max(u,0),0,0),(-.06*max(u,0),0,0)),(Z,Z)); p.both('shoulder',4*u)
    elif c=='pounce':
        cr=K(t,(0,0),(.22,1),(.34,1.1),(.42,0),(.78,0),(.86,.75),(1,0)); a=min(max((t-.38)/.40,0),1); air=sin(pi*a); y=K(t,(0,0),(.36,.12),(.80,-.55),(1,-.55)) ; y=y if t<.8 else -.55*(1-K(t,(.86,0),(1,1))*1); pit=K(t,(0,0),(.36,6),(.46,-24),(.66,8),(.80,16),(.90,0),(1,0)); p.set('hips',pit*.7,0,0,move=(0,y,-.24*cr+.62*air)); p.add('spine1',5*cr+4*air); p.add('spine2',4*cr); p.add('chest',pit*.2); p.add('neck1',-14*cr-6*air); p.add('neck2',-8*cr); p.add('head',10*cr-4*air); J(-10+34*air,-6+20*air); tail(p,5,t,8,-6*air+7*cr)
        r=K(t,(.36,0),(.46,1),(.70,1),(.80,0)); fy=-.55 if t>.8 else 0.; back=K(t,(.86,0),(1,1)); fo=(0,y*1. -.30*r*1. if t<.8 else -.55*(1-back),.62*air+.22*r+.10*sin(pi*back)); ho=(0,(y+.34*r) if .38<t<.8 else (0 if t<=.38 else -.55*(1-back)),(.62*air+.06*r) if t>.38 else 0); ho=(0,ho[1],ho[2]+.09*sin(pi*back)); fo=(0,0 if t<=.36 else fo[1],max(fo[2],0)); paws(p,(fo,fo),(ho,ho),(50*r*(t<.6)-20*r*(t>=.6),)*2,(55*r,)*2)
    elif c=='death':
        f=K(t,(0,0),(.14,-.2),(.52,1),(1,1)); h=K(t,(0,0),(.12,1),(.36,.3),(1,0)); q=max(f,0); b=K(t,(.50,0),(.58,1),(.68,0)); p.set('hips',-4*h,82*q,8*q,move=(.40*q,0,-.80*q**1.6+.03*b)); p.add('spine2',4*h,3*q); p.add('neck1',-14*h+5*q,-6*q,-8*q); p.add('neck2',-10*h,0,-8*q); p.add('head',12*h,-4*q+0,-6*q); J(-10+34*h+14*q,2); p.add('tongue2',20*q); tail(p,5,t,8*(1-q),3*q)
        e=K(t,(.10,0),(.52,1)); 
        if e<1e-3: paws(p,(Z,Z),(Z,Z))
        else:
            for s_,g in (('L',1),('R',-1)): p.add('shoulder'+s_,-10*e); p.add('arm'+s_,26*e+6*h*g,0); p.add('fore'+s_,-34*e+g*8*e); p.add('paw'+s_,38*e); p.add('leg'+s_,-20*e+8*g*e); p.add('shin'+s_,24*e); p.add('hock'+s_,-12*e); p.add('hpaw'+s_,24*e)
# --------------------------------------------------------------------------- the spider
def wlegs(p,F,tilt=0,front=None):
    from widow import LEG
    for i in range(4):
        for k,s_ in enumerate('LR'):
            g=1 if k==0 else -1; tip=A(LEG[i][3])*[g,1,1]; o=A(F(i,k),float); n=[f'leg{i+1}{q}{s_}' for q in 'abc']
            if i==0 and front is not None: G,tar=front(g,tip); leg3(p,n,tip,tar,G)
            else: leg3(p,n,tip,tip+o,R(0,-g*tilt,0))
def widow(p,c,t):
    w=2*pi*t; fr0=lambda g,tip: (R(5*sin(w+g),0,4*sin(w*2+g)),tip+A([.02*g*sin(w),.03*sin(w+g*.8),.03*cos(w+g*.8)]))
    if c=='idle':
        b=sin(w); tw=K(t,(0,0),(.40,0),(.43,1),(.46,.2),(.49,1),(.55,1),(.62,0),(1,0)); p.set('body',1.5*b,1.5*sin(w),0,move=(0.01*sin(w),0,.014*b)); p.add('abdomen',-4*b+2,0,3*sin(w)); p.add('sting1',8*b); p.add('neck',3*b); p.add('head',-2*b+3,30*tw+noise(t,2)*5,noise(t,4)*12); p.add('jaw',-10+7*b+tw*10); p.both('mand',0,0,7*sin(w*2)); p.both('arm',8*sin(w*2),0,0); p.both('hand',14*sin(w*3)); wlegs(p,lambda i,k:(0,0,0),0,fr0)
    elif c=='crawl':
        p.set('body',2*sin(2*w),2.5*sin(w),2*sin(w),move=(0,0,-.03+.025*sin(2*w))); p.add('abdomen',4*sin(2*w-1),0,-4*sin(w)); p.add('sting1',10*sin(2*w)); p.add('head',-4+3*sin(2*w),6*sin(w),0); p.add('jaw',4+8*sin(2*w)); p.both('mand',0,0,9*sin(2*w)); p.both('arm',14*sin(2*w)); p.both('hand',20*sin(2*w+1))
        def F(i,k): q=(t+(i+k)%2*.5+i*.06)%1; l=.27; return (0,-l+2*l*q/.55,0) if q<.55 else (0,l-2*l*K(q,(.55,0),(1,1)),.30*sin(pi*(q-.55)/.45))
        def fr(g,tip): q=(t+(0 if g>0 else .5))%1; return R(16*sin(2*pi*q),0,0),tip+A([0,.16*cos(2*pi*q),.06+.14*max(0,sin(2*pi*q))-.10])
        wlegs(p,F,0,fr)
    elif c=='attack':
        up=K(t,(0,0),(.26,1),(.38,1.08),(.47,-.35),(.62,-.35),(1,0)); go=K(t,(0,0),(.36,-.3),(.48,1),(.64,1),(1,0)); p.set('body',-24*max(up,0)+12*max(-up,0),0,0,move=(0,.10*max(up,0)-.34*go,.12*up)); p.add('abdomen',14*up,0,0); p.add('head',14*max(up,0)-6*go,0,0); op=K(t,(0,0),(.26,1),(.46,1.2),(.53,-.3),(.60,.8),(.67,-.3),(.78,0),(1,0)); p.add('jaw',-8+26*op); p.both('mand',-14*op,0,24*op); p.both('arm',-40*max(up,0)); p.both('hand',-20*max(up,0)); p.add('sting1',-20*up)
        wlegs(p,lambda i,k:(0,0,0),0,lambda g,tip:(R(-62*max(up,0)+34*max(-up,0)*2-6*go,0,-10*g*max(up,0)),tip+A([.16*g*max(up,0)-.10*g*max(go,0),-.32*max(go,0)-.05*up,1.15*max(up,0)-.42*max(-up,0)*1.])))
    elif c=='scream':
        u=K(t,(0,0),(.16,-.4),(.34,1),(.80,1),(1,0)); s=max(u,0)*sin(t*150); q=max(u,0); p.set('body',-20*u,0,.6*s,move=(0,.06*u,.08*u)); p.add('abdomen',22*u+s,0,0); p.add('sting1',-18*u); p.add('neck',2*u); p.add('head',4*q+1.2*s,1.8*s,10*sin(w*2)*q); p.add('jaw',-10+38*q+2*s); p.both('mand',-12*q,0,34*q+2*s); p.both('arm',-46*q,0,14*q); p.both('hand',-30*q+4*s); wlegs(p,lambda i,k:(0,0,0),0,lambda g,tip:(R(-54*q+3*s,0,-26*g*q),tip+A([.42*g*q,.06*q,1.22*q-.04*max(-u,0)])))
    elif c=='sting':
        u=K(t,(0,0),(.30,1),(.42,1.05),(.50,1.3),(.62,1.3),(1,0)); st=K(t,(0,0),(.30,-.4),(.42,-.5),(.50,1),(.62,1),(1,0)); p.set('body',16*u,0,0,move=(0,-.05*u,.10*u)); p.add('abdomen',-52*u-22*max(st,0)*1.,0,5*sin(w*2)*(1-max(st,0))); p.add('sting1',-34*max(st,0)+26*max(-st,0)); p.add('head',-18*u,0,6*sin(w*2)); p.add('jaw',-8+22*u); p.both('mand',0,0,20*u); wlegs(p,lambda i,k:(0,0,0),0,lambda g,tip:(R(6*u,0,12*g*u),tip+A([.22*g*u,.06*u,-.10*u])))
    elif c=='death':
        f=K(t,(0,0),(.12,-.25),(.50,1),(1,1)); q=max(f,0); h=K(t,(0,0),(.12,1),(.4,.2),(1,0)); b=K(t,(.48,0),(.56,1),(.66,0)); p.set('body',-5*h,8*q,0,move=(0,0,-.58*q**1.4+.03*b)); p.add('abdomen',7*q+8*h,6*q,0); p.add('sting1',14*q); p.add('neck',10*q); p.add('head',10*q-14*h,18*q,10*q); p.add('jaw',-10+24*h+6*q); p.both('mand',0,0,-14*q+20*h); p.both('arm',-30*q); e=K(t,(.16,0),(.62,1)); tr=lambda k,i: 5*sin(t*60+i+k)*sin(pi*min(max((t-.45)/.35,0),1))
        def F(i,k): g=1 if k==0 else -1; from_=(-.42*g*e,-.05*(i-1.5)*e*2,.30*e+.0015*tr(k,i)*5); return from_
        wlegs(p,F,30*e,lambda g,tip:(R(38*e,0,-10*g*e),tip+A([-.06*g*e,.24*e,-.44*e+.16*e])))
# --------------------------------------------------------------------------- the worm
JW=(('jawU',90),('jawL',18),('jawBL',-54),('jawBR',-126),('jawR',162))
def petals(p,a,sp=0):
    """a>0 opens every jaw outward"""
    for n,g in JW: q=g*D; u=A([cos(q),0,sin(q)]); ax=np.cross(A([0,-1.,0]),u); a_=(a+(sp*sin(q*3)))*D; k=p.i[n]; X=A([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); p.L[k]=p.L[k]@(np.eye(3)+sin(a_)*X+(1-cos(a_))*X@X)
def hooks(p,t,a,f=2): 
    for i in range(9): q=a*sin(2*pi*t*f-i*.7); p.add(f'leg{i+1}L',q*.6,q,0); p.add(f'leg{i+1}R',q*.6,-q,0)
def tongues(p,t,a,out=0):
    for i in range(3): p.add(f'tongue{i+1}a',a*sin(2*pi*t*2+i*2),0,a*cos(2*pi*t*3+i*2)); p.add(f'tongue{i+1}b',a*1.6*sin(2*pi*t*2+i*2-1),0,a*1.6*cos(2*pi*t*3+i*2-1)); p.T[p.i[f'tongue{i+1}a']]=(0,-out,0)
def gorgeworm(p,c,t):
    w=2*pi*t; N=[f'neck{i}' for i in range(1,6)]
    def bend(*n): [p.add(b,*(v if isinstance(v,tuple) else (v,))) for b,v in zip(N,n)]
    if c=='idle':
        for i,b in enumerate(N): p.add(b,2.2*sin(w-i*.7),2.*sin(w-i*.6),4*sin(w-i*.8))
        p.add('head',-3+4*sin(w-3),5*sin(w-3),noise(t,2)*8); tail(p,3,t,7,0,1,cnt=3); p.L[p.i['tail1']]=R(0,0,7*sin(w)); p.L[p.i['tail2']]=R(0,0,9*sin(w-.8)); p.L[p.i['tail3']]=R(0,0,10*sin(w-1.6)); petals(p,-12+6*sin(w)+K(t,(0,0),(.5,0),(.56,14),(.64,0),(1,0)),3*sin(w)); hooks(p,t,14); tongues(p,t,8)
    elif c=='slither':
        p.set('coil',4,0,8*sin(w),move=(0,.05*sin(2*w),-.04)); [p.add(b,8-2*i+4*sin(2*w-i*.7),0,-9*sin(w-i*.55)*(1 if i<3 else .5)) for i,b in enumerate(N)]; p.add('head',-22+5*sin(2*w-3),4*sin(w),8*sin(w-2)); 
        for i in range(3): p.L[p.i[f'tail{i+1}']]=R(-2*(i==0),0,-(16+7*i)*sin(w-1-i*.9))
        petals(p,-8+8*sin(2*w),0); hooks(p,t,26,3); tongues(p,t,10)
    elif c=='attack':
        b=K(t,(0,0),(.28,1),(.38,1.1),(.47,-1),(.60,-.95),(1,0)); u,d=max(b,0),max(-b,0); op=K(t,(0,0),(.28,.8),(.44,1.25),(.51,-.5),(.60,-.5),(.72,.2),(1,0)); p.set('coil',-3*u+4*d); bend(-9*u+13*d,-13*u+17*d,-13*u+18*d,-9*u+12*d,2*u+3*d); p.add('head',28*u-32*d,0,0); petals(p,-10+34*op,0); hooks(p,t,20*u+6,4); tongues(p,t,7,.10*op); [p.L.__setitem__(p.i[f'tail{i+1}'],R((-5 if i==0 else -4)*u,0,6*sin(w-i))) for i in range(3)]
    elif c=='scream':
        u=K(t,(0,0),(.18,-.5),(.36,1),(.80,1),(1,0)); q=max(u,0); s=q*sin(t*150); p.set('coil',-2*u); bend(-3*u,-5*u,(-6*u,0,5*sin(w*2)*q),(-7*u,0,6*sin(w*2-1)*q),(-6*u+.6*s,0,6*sin(w*2-2)*q)); p.add('head',4*u+1.2*s,1.5*s,7*sin(w*2-2.5)*q); petals(p,-14+50*q+2*s,3*s); hooks(p,t,10+24*q,5); tongues(p,t,8+12*q,.14*q); [p.L.__setitem__(p.i[f'tail{i+1}'],R(-5*q*(i>0),0,(6+9*q)*sin(w*2-i))) for i in range(3)]
    elif c=='burst':
        z=K(t,(0,-2.75),(.10,-2.75),(.34,.22),(.44,0),(1,0)); sh=K(t,(.0,1),(.30,1),(.42,0),(1,0)); u=K(t,(.10,0),(.36,1),(.72,1),(1,0)); st=K(t,(0,1),(.18,1),(.42,0),(1,0)); s=sin(t*150)*K(t,(.36,0),(.44,1),(.70,1),(.80,0)); p.set('root',move=(0,0,z)); [p.add(b,-v*st) for b,v in zip(N,(4,12,10,2,-2))]; p.add('head',-62*st*1.+4*u+s,1.4*s,0); [p.add(b,-4*u) for b in N[1:]]; petals(p,-22*st-12*(1-u)*(1-st)+44*u*(1-st)-14*(1-st)+2*s,0); hooks(p,t,24*u+6,5); tongues(p,t,12*u,.10*u); [p.L.__setitem__(p.i[f'tail{i+1}'],R(0,0,14*sh*sin(w*3-i))) for i in range(3)]
    elif c=='death':
        f=K(t,(0,0),(.14,-.35),(.56,1),(1,1)); q=max(f,0); m=max(-f,0)/.35; bo=K(t,(.54,0),(.62,1),(.72,0)); ea=q**1.5; p.set('coil',14*ea-3*m,5*q,0,move=(0,-.06*q,-.02*q)); [p.add(b,v*ea-6*m+1.5*bo*(-1),r_*q,y*q) for b,v,r_,y in zip(N,(27,28,9,-4,-10),(3,4,3,2,0),(4,6,8,8,4))]; p.add('head',-14*ea-10*m,8*q,6*q); petals(p,-10+44*m+20*q*(1-K(t,(.6,0),(.9,.55))),3*q); hooks(p,t,18*(1-q)+3*sin(pi*t),4); tongues(p,t,6*(1-q)+1,.06*q); [p.L.__setitem__(p.i[f'tail{i+1}'],R(0,0,12*sin(w*2-i)*(1-q)+8*q)) for i in range(3)]
# --------------------------------------------------------------------------- the deep-sea thing
def feelers(p,t,a,lean=0,f=1):
    for i in range(4):
        for s_,g in (('L',1),('R',-1)):
            for j,k in enumerate('abc'): p.add(f'feel{i+1}{k}{s_}',lean*(.5 if j else 1)+a*sin(2*pi*t*f-j*1.0+i*.9+(g<0)*.6),g*a*.5*cos(2*pi*t*f-j+i),0)
def lure(p,t,a,nod=0,f=1): [p.add(f'lure{i+1}',nod+a*sin(2*pi*t*f-i*.6),a*.5*cos(2*pi*t*f-i*.6),a*.8*sin(2*pi*t*f*2-i*.6)) for i in range(4)]
def grab(p,s_,curl,spread=0,t=0): 
    for i in range(4): p.add(f'f{i+1}a{s_}',-curl*.6+4*sin(2*pi*t*2+i),0,(1.5-i)*spread*(1 if s_=='L' else -1)*-1); p.add(f'f{i+1}b{s_}',-curl+4*sin(2*pi*t*2+i))
def swim(p,t,a,f=1,lag=.75): [p.add(f'tail{i+1}',1.2*sin(2*pi*t*f*1-i*.6),0,a*(.45+.16*i)*sin(2*pi*t*f-i*lag)) for i in range(6)]
def drowner(p,c,t):
    w=2*pi*t; b=sin(w)
    if c=='idle':
        p.set('body',2*sin(w-.8),2*cos(w),3*sin(w),move=(0,0,.06*b)); p.add('head',2*b,0,noise(t,2)*5); p.add('jaw',2+5*sin(w-1)+K(t,(0,0),(.7,0),(.76,9),(.86,0),(1,0))); swim(p,t,9); lure(p,t,5,1); feelers(p,t,8); p.both('fin',0,12*sin(w*2),6*b)
        for s_,g in (('L',1),('R',-1)): p.add('arm'+s_,5*sin(w+g),4*g*b,0); p.add('fore'+s_,6*sin(w+g-.7)); p.add('hand'+s_,8*sin(w+g-1.2)); grab(p,s_,8+8*sin(w-1),3,t)
    elif c=='swim':
        p.set('body',4+2*sin(2*w),4*cos(w),9*sin(w+.6),move=(.03*sin(w),0,.05*sin(2*w))); p.add('head',-4,0,-7*sin(w+.4)); p.add('jaw',-2+4*sin(2*w)); swim(p,t,22); lure(p,t,5,-7,1); feelers(p,t,11,-30,2); p.both('fin',0,20*sin(2*w),-14)
        for s_,g in (('L',1),('R',-1)): p.add('arm'+s_,-46+16*sin(w+(g<0)*pi),-10*g,0); p.add('fore'+s_,-32+16*sin(w+(g<0)*pi-.8)); p.add('hand'+s_,-26); grab(p,s_,16,1,t)
    elif c=='attack':
        k=K(t,(0,0),(.30,1),(.40,1.1),(.50,-.2),(1,0)); go=K(t,(0,0),(.36,-.22),(.49,1),(.62,.95),(1,0)); op=K(t,(0,0),(.30,.5),(.45,1.2),(.52,-.35),(.62,-.35),(.74,.15),(1,0)); u=max(k,0); G=max(go,0); p.set('body',-9*u+6*G,0,0,move=(0,.25*u-.85*G,.05*u-.10*G)); p.add('head',-15*op); p.add('jaw',26*op); swim(p,t,16*(1+u),2); lure(p,t,5,-9*u+10*G); feelers(p,t,10,-34*G+12*u); p.both('fin',0,22*u,-16*G)
        for s_,g in (('L',1),('R',-1)): p.add('arm'+s_,-20*u-62*G,(-26*u+10*G)*g,(14*u-20*G)*g); p.add('fore'+s_,-24*u-10*G); p.add('hand'+s_,-20*u+22*G); grab(p,s_,-14*u+38*K(t,(.46,0),(.54,1),(.70,1),(1,0)),8*u+2,t)
    elif c=='scream':
        u=K(t,(0,0),(.18,-.4),(.36,1),(.80,1),(1,0)); q=max(u,0); s=q*sin(t*150); p.set('body',-15*u,0,.8*s,move=(0,.08*u,.12*u)); p.add('head',-20*q+1.2*s,1.4*s); p.add('jaw',3+30*q+2*s); swim(p,t,8+14*q,2); lure(p,t,5+7*q,-6*q,2); feelers(p,t,10+13*q,6*q,2); p.both('fin',0,26*q+2*s,10*q)
        for s_,g in (('L',1),('R',-1)): p.add('arm'+s_,-28*q,-40*g*q,16*g*q); p.add('fore'+s_,-26*q); p.add('hand'+s_,-22*q); grab(p,s_,-18*q+4+3*s,10*q,t)
    elif c=='lure':
        n=K(t,(0,0),(.20,1),(.80,1),(1,0)); p.set('body',5*n+2*b,3*b,0,move=(0,.03*n,-.05*n+.03*b)); p.add('head',4*n); op=K(t,(0,0),(.35,0),(.72,1),(.80,1),(.86,-.25),(.92,.1),(1,0)); p.add('jaw',2+22*op); p.add('head',-9*op); lure(p,t,11,5*n,2); [p.add(f'lure{i+1}',0,9*sin(w*2-i*.7)*n,0) for i in range(4)]; swim(p,t,8); feelers(p,t,7,8*n)
        p.add('armL',-34*n,-6*n,0); p.add('foreL',-40*n); p.add('handL',-10*n+10*sin(w*3)*n); grab(p,'L',22*n+22*sin(w*3)*n,4,t); p.add('armR',4*b); p.add('foreR',6*sin(w-1)); grab(p,'R',10,3,t); p.both('fin',0,12*sin(w*2))
    elif c=='death':
        f=K(t,(0,0),(.12,-.2),(.70,1),(1,1)); q=max(f,0); h=K(t,(0,0),(.12,1),(.42,.2),(1,0)); p.set('body',-10*h,150*K(t,(.10,0),(.66,1),(1,1)),8*q,move=(0,0,-.95*K(t,(.18,0),(.78,1),(1,1))**1.2)); p.add('head',-12*h-4*q); p.add('jaw',26*h+14*q); [p.add(f'tail{i+1}',3*q,0,(18*sin(w*3-i*.8))*(1-q)*h+5*q) for i in range(6)]; lure(p,t,8*(1-q)+.5,22*q); feelers(p,t,14*(1-q)+.6,26*q); p.both('fin',0,-20*q)
        for s_,g in (('L',1),('R',-1)): p.add('arm'+s_,-10*h+12*q,-34*g*q,0); p.add('fore'+s_,-14*q); p.add('hand'+s_,-26*q); grab(p,s_,30*q,3)
CLIPS=dict(gaunt=dict(idle=5.,walk=1.7,attack=1.7,scream=3.0,crawl=1.25,death=2.8),ripjaw=dict(idle=4.,run=.72,attack=1.6,roar=2.8,pounce=1.8,death=2.4),widow=dict(idle=4.,crawl=.95,attack=1.6,scream=2.6,sting=1.9,death=2.6),gorgeworm=dict(idle=4.5,slither=1.8,attack=1.7,scream=2.8,burst=3.0,death=3.0),drowner=dict(idle=5.,swim=1.8,attack=1.8,scream=2.8,lure=4.0,death=3.6))
LOOP={'idle','walk','run','crawl','slither','swim','lure'}
def sample(c,clip,fps=30):
    p=Pose(c); T=CLIPS[c.name][clip]; n=int(round(T*fps)); ts=np.arange(n+1)/n; Q=[];M=[]; fn=globals()[c.name]
    for t in ts:
        p.reset(); fn(p,clip,t if clip not in LOOP or t<1 else 0.); q,m=p.quats(); Q.append(q); M.append(m)
    Q=A(Q); 
    for i in range(1,len(Q)): s=np.sign((Q[i]*Q[i-1]).sum(1)); s[s==0]=1; Q[i]*=s[:,None]
    return ts*T,Q,A(M)
if __name__=='__main__':
    import importlib
    for n in CLIPS:
        c=importlib.import_module(n).make()
        for k in CLIPS[n]:
            T,Q,M_=sample(c,k); assert np.isfinite(Q).all(); d=np.degrees(2*np.arccos(np.clip(np.abs((Q[1:]*Q[:-1]).sum(2)),0,1))); j=np.unravel_index(d.argmax(),d.shape); print(n,k,'%.1fs'%T[-1],'fastest turn %.0f deg/frame %s @%.2f'%(d.max(),c.B[j[1]][0],T[j[0]]/T[-1]))
