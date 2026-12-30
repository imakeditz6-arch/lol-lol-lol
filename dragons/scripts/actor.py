"""Turns a few keyed controls into a living dragon: delayed follow-through, stepping feet, wing beats, tail whips."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator
import dnoise as Z, drig
FEET=('fL','fR','hL','hR')
DEF=dict(p=(0,0),z=0.,h=0.,bp=0.,br=0.,cp=0.,cy=0.,H=(0,3.2,4.7),L=(0,30,3),jaw=-8.,hr=0.,w=5.,wp=0.,wy=0.,wd=0.,ws=.92,aL=0.,aR=0.,rL=(.95,2.9,2.7),rR=(-.95,2.9,2.7),ap=-35.,air=0.,tl=0.,ty=0.,tw=5.,heat=0.,fire=0.,bite=0.)
wn=lambda s,t: float(Z.gn(t*1.0+s*7.31,s*3.17,int(s*13)%97))
class Act:
    def __init__(s,D,keys,T,kind=3,seed=0):
        """keys: {control: [(t,value),...]} with H as (side, forward, up) around the dragon and L as a world point (or ('opp',...))"""
        s.D=D; s.T=T; s.seed=seed; s.kind=kind; s.c={}
        for k,d in DEF.items():
            v=keys.get(k,d); v=v if isinstance(v,list) else [(0.,v)]; v=[v[0]]+[(b[0],b[1]) for b in v[1:]]
            t=np.array([a for a,_ in v],float); y=np.array([np.atleast_1d(np.asarray(q,float)) for _,q in v])
            s.c[k]=(lambda y: (lambda t_: y[0]))(y) if len(t)==1 else (lambda f,a,b: (lambda t_: f(min(max(t_,a),b))))(PchipInterpolator(t,y,axis=0),t[0],t[-1])
        s.sim()
    def g(s,k,t): v=s.c[k](t); return float(v[0]) if len(v)==1 else v
    def base(s,t): p=s.g('p',t); h=math.radians(s.g('h',t)); M=np.eye(4); M[:3,:3]=drig.rz(h); M[:3,3]=(p[0],p[1],Z.ground(p[0],p[1],s.kind)*.6); return M
    def sim(s,dt=1/60):
        """plan the footsteps: a paw stays put until the body has moved away, then swings to where it will be needed"""
        J=s.D.J; I=s.D.I; hm={k:J[I[k+'t']].copy() for k in FEET}; wide=1.18 if s.D.hv else 1.15
        for k in FEET: hm[k][0]*=wide
        home=lambda k,t: (s.base(t)@np.r_[hm[k],1])[:3]; yaw=lambda t: s.g('h',t); r=np.random.default_rng(s.seed); n=int(s.T/dt)+2; s.dt=dt; s.F={k:np.zeros((n,5)) for k in FEET}; s.steps=[]; st={}
        for k in FEET: a=home(k,0)+np.r_[r.normal(size=2)*.16,0]; st[k]=dict(p=a[:2],y=yaw(0)+r.normal()*7,mv=None)
        for i in range(n):
            t=i*dt; air=s.g('air',t)
            for k in FEET:
                q=st[k]
                if q['mv']:
                    a,b,ya,yb,t0,du=q['mv']; u=min((t-t0)/du,1.); e=u*u*(3-2*u); pt=a+(b-a)*e; lf=.55*math.sin(math.pi*u)**.8*min(1,np.linalg.norm(b-a)/.8+.25); y=ya+(yb-ya)*e; pi=38*math.sin(math.pi*u)*(1-u)*1.6
                    if u>=1: q.update(p=b,y=yb,mv=None); s.steps.append((t,k,b)); 
                    s.F[k][i]=(*pt,lf,pi,y)
                else:
                    s.F[k][i]=(*q['p'],0,0,q['y']); hh=home(k,min(t+.10,s.T))[:2]; d=np.linalg.norm(hh-q['p']); dg={'fL':'hR','fR':'hL','hL':'fR','hR':'fL'}[k]; busy=sum(1 for o in FEET if o!=k and o!=dg and st[o]['mv'])
                    if air<.35 and (d>.62 or abs(yaw(t)-q['y'])>28) and (busy==0 or d>1.5): du=.24 if d<1.6 else .19; b=home(k,min(t+du+.16,s.T))[:2]+r.normal(size=2)*.07; q['mv']=(q['p'],b,q['y'],yaw(min(t+du,s.T))+r.normal()*5,t,du)
                if air>=.35: h_=home(k,min(t+.12,s.T))[:2]; q['p']=(s.F[k][i][:2] if q['mv'] else q['p']); q.update(p=q['p']+(h_-q['p'])*min(1.,dt*13),y=q['y']+(yaw(t)-q['y'])*min(1.,dt*13),mv=None)
    def solve(s,t,opp=None):
        D=s.D; g=s.g; sd=s.seed; P={}; bp,cp,cy=g('bp',t),g('cp',t),g('cy',t); br=g('br',t); breath=math.sin(2*math.pi*(t*.9+sd*.3)); 
        P['pelvis']=(bp,0,br); P['sp1']=(cp*.30,cy*.3,0); P['sp2']=(cp*.35+breath*.5,cy*.35,0); P['chest']=(cp*.35+breath*.6,cy*.35,0)
        for i in range(1,14):
            tt=t-.028*i; b2=g('bp',tt); P[f't{i}']=(-b2*(.42,.26,.16,.10,.06,.03,0,0,0,0,0,0,0)[i-1]+g('tl',tt)/13*(1.6-.09*i)+g('tw',tt)*.55*math.sin(2*math.pi*(tt*.75+sd*.37))*.5, g('ty',tt)/13*(.55+.075*i)+g('tw',tt)*math.sin(2*math.pi*(tt*.62+sd*.21))*(.4+.09*i),0)
        jt=lambda k: wn(sd+k,t*2.6)
        for q,sx in (('L',1),('R',-1)):
            w0,w1,w2=(g('w',t-.0),g('w',t-.055),g('w',t-.11)); df=g('wd',t)*sx; P[f'w{q}u']=(g('wp',t)+jt(3+sx)*3,sx*g('wy',t),sx*(w0*.80+df+jt(5+sx)*3)); P[f'w{q}l']=(0,sx*3,sx*(w1*.34)); P[f'w{q}h']=(0,sx*6,sx*(w2*.22+jt(8+sx)*4))
        B=s.base(t); hvz=D.J[D.I['pelvis']]; wv=(g('w',t+.03)-g('w',t-.03))/.06                       # deg/s, + = downstroke
        root=(0,0,g('z',t)-.045); H=g('H',t).copy(); H=np.array([H[0]+.05*jt(11),-H[1]+.05*jt(12),H[2]+.05*jt(13)+g('z',t)*.0]); iB=np.linalg.inv(B); L=(iB@np.r_[g('L',t),1])[:3]; bw=g('bite',t)
        if bw>0 and opp is not None: tgt=(iB@np.r_[opp,1])[:3]; L=L*(1-bw)+tgt*bw; H=H*(1-bw)+(tgt-(tgt-H)/np.linalg.norm(tgt-H)*1.15*D_HS(D))*bw
        tr=g('jaw',t); jaw=tr+(1.1*math.sin(t*61+sd)+.8*math.sin(t*87))*min(max((tr-6)/12,0),1); feet={}; i=min(max(t/s.dt,0),len(s.F['fL'])-1.001); i0=int(i); u=i-i0; air=g('air',t)
        # chest and pelvis frames for paws that are off the ground
        M=D.fk(P,root=root); C=D.M[D.I['chest']].copy(); PV=D.M[D.I['pelvis']].copy()
        for k in FEET:
            f=s.F[k][i0]*(1-u)+s.F[k][i0+1]*u; w=np.array([f[0],f[1],Z.ground(f[0],f[1],s.kind)*.92+f[2]+D.J[D.I[k+'t']][2]-.035]); a=(iB@np.r_[w,1])[:3]; yw=f[4]-g('h',t); sx=1 if k[1]=='L' else -1; ph=f[3]
            if k[0]=='f':
                r=g('r'+k[1],t); q=g('a'+k[1],t); q=max(q,air*.999); b=(C@np.array([r[0],-r[1],r[2],1]))[:3]; b=b+.06*np.array([jt(21+sx),jt(24+sx),jt(27+sx)]); pt=g('ap',t)+bp
            else: q=air; h0=D.J[D.I[k+'t']]; b=(PV@np.array([h0[0]*1.15,h0[1]+.75,h0[2]+.62,1]))[:3]; pt=48+bp
            a=a*(1-q)+b*q; yw*=(1-q); feet[k]=(*a,ph*(1-q)+pt*q,yw+sx*(8 if k[0]=='h' else 4))
        D.fk(P,root=root,feet=feet,head=(H,L,jaw,g('hr',t)),place=B); cl=float(np.clip(-wv*.0011,-.55,.55)); 
        return dict(spread=(g('ws',t),)*2,billow=(float(np.clip(.10+wv*.00035,-.10,.26)),)*2,curl=(cl,cl))
    def mouth(s): D=s.D; m=D.d['mouth']; a=D.at('head',m[0]); b=D.at('head',m[1])*.5+D.at('jaw',m[1])*.5; d=b-a; d/=np.linalg.norm(d); return b-d*.35,d
def D_HS(D): return 1.36 if D.hv else 1.17
