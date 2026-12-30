import numpy as np, math; from engine import Creature
A=np.array
S_=[(.95,1.62,.10),(.78,1.18,.17),(.42,.86,.23),(.02,.76,.31),(-.20,.62,.46),(-.17,.45,.74),(0,.34,1.06),(.05,.22,1.38),(.02,.02,1.68),(0,-.24,1.86),(0,-.50,1.88)]
R_=[.045,.115,.185,.240,.275,.285,.285,.275,.262,.255,.250]
def curve(t):
    """smooth path through the points, t 0..10"""
    k=min(max(int(t),0),9); u=t-k; P=[A(S_[min(max(k+i,0),10)]) for i in (-1,0,1,2)]; return .5*((2*P[1])+(-P[0]+P[2])*u+(2*P[0]-5*P[1]+4*P[2]-P[3])*u*u+(-P[0]+3*P[1]-3*P[2]+P[3])*u**3)
def make():
    c=Creature('gorgeworm',3,[(.105,.058,.052),(.016,.007,.009),(.30,.185,.150),(.115,.010,.022),(.24,.016,.022),(.045,.003,.006),(.55,.44,.30),(.12,.055,.030),(1.,.45,.05)],1.15)
    B=c.bone; M=dict(mirror=True); B('root',None,(0,0,0)); B('coil','root',(-.10,.70,.32))
    for i,k in enumerate((3,2,1)): B(f'tail{i+1}','coil' if i==0 else f'tail{i}',S_[k])
    for i,k in enumerate((4,5,6,7,8)): B(f'neck{i+1}','coil' if i==0 else f'neck{i}',S_[k])
    B('head','neck5',S_[9]); hd=A([0,-1,.02]); Hc=A([0,-.52,1.885])
    # segmented body
    seg=48
    def bone_at(t): return 'tail3' if t<1.4 else 'tail2' if t<2.3 else 'tail1' if t<3.2 else 'coil' if t<4 else 'head' if t>=8.9 else f'neck{int(t)-3}'
    for i in range(seg+1):
        t=10*i/seg; p=curve(t); T=curve(min(t+.05,10))-curve(max(t-.05,0)); T/=np.linalg.norm(T); r=np.interp(t,range(11),R_); b=bone_at(t); c.ell(b,p,(r*1.02,max(.040,r*.30),r*1.0),axis=T,k=.018); 
        if i<seg: c.cone(b,p,curve(10*(i+1)/seg),r*.90,np.interp(10*(i+1)/seg,range(11),R_)*.90,k=.02)
    def fr(t): p=curve(t); T=curve(min(t+.05,10))-curve(max(t-.05,0)); T/=np.linalg.norm(T); up=A([0,.75,.65]) if t>3.6 else A([0,.1,1]); up=up-T*(up@T); up/=np.linalg.norm(up); return p,T,up,np.cross(T,up),np.interp(t,range(11),R_)
    for i in range(30):                                                                    # back plates
        t=.7+8.9*i/29; p,T,up,sd,r=fr(t); b=bone_at(t); l=.08+.14*math.sin(math.pi*min(1,i/29))**.8; q=p+up*r*.93; c.cone(b,q-up*.04,q+up*.035,.040*r/.25,.020,k=.028,tag='bone'); c.spike(b,q+up*.01,q+up*l-T*l*.75,.026*r/.25+.004,(up+T)*.012,n=8,m=6,flat=.75)
        if i%2:
            for g in (1,-1): q=p+(up*.62+sd*.78*g)*r*.97; d=up*.62+sd*.78*g; c.spike(b,q,q+d*l*.55-T*l*.5,.016,T*.01,sink=.1)
    # rows of hooked legs down the belly
    for i in range(9):
        t=4.55+.50*i; p,T,up,sd,r=fr(t)
        for g,s in ((1,'L'),(-1,'R')):
            nb=f'leg{i+1}{s}'; a=p+sd*g*r*.80-up*r*.45; c.ix.setdefault(nb,len(c.B)); 
            if c.ix[nb]==len(c.B): c.B.append((nb,c.ix[bone_at(t)],a))
            l=.20+.10*math.sin(math.pi*i/8); k_=a+sd*g*l*.75-up*l*.05+T*.02; e=k_-up*l*.85+sd*g*l*.10+T*l*.25; c.cone(bone_at(t),a-sd*g*.03,a+sd*g*.02,.050,.036,k=.03); c.chain([nb],[a,k_,k_*.4+e*.6],[.034,.024,.014],k=.02); c.spike(nb,k_*.55+e*.45,e+T*.04,.016,T*-.03,'claw',7,5)
    # the mouth: a round throat with five jaws around it
    c.ell('head',(0,-.42,1.875),(.275,.20,.275),k=.05); c.cone('head',(0,-.10,1.86),(0,-.80,1.89),.125,.225,k=.03,neg=True,tag='mouth')
    for i in range(3): R=[.150,.178,.205][i]; y=-.36-.10*i; [c.ell('head',(R*math.cos(a)*1.0,y,1.878+R*math.sin(a)),(.026,)*3,k=.016,tag='mouth') for a in np.linspace(0,2*math.pi,15)[:-1]]
    rng=np.random.default_rng(9)
    for i in range(4):
        n=(15,18,21,24)[i]; R=(.140,.165,.190,.222)[i]; y=(-.33,-.43,-.525,-.60)[i]
        for j in range(n): a=2*math.pi*(j+.5*(i%2))/n; u=A([math.cos(a),0,math.sin(a)]); p=A([0,y,1.882])+u*(R+.012); l=(.060+.030*rng.random())*(1+.18*i); c.spike('head',p,p-u*l*.86+A([0,-l*(.05+.24*i),0]),.0125,A([0,-.018,0]),'tooth',6,5,sink=.15)
    J=[('jawU',90,1.25),('jawL',18,1.),('jawBL',-54,1.08),('jawBR',-126,1.08),('jawR',162,1.)]
    for n,ang,L in J:
        a=math.radians(ang); u=A([math.cos(a),0,math.sin(a)]); s=A([-math.sin(a),0,math.cos(a)]); o=A([0,-.50,1.882]); base=o+u*.235; B(n,'head',base); f=A([0,-1.,0]); P=[base+f*0,base+f*.16*L+u*.075,base+f*.33*L+u*.105,base+f*.49*L+u*.070,base+f*.60*L+u*-.005]; W=[.135,.125,.096,.058,.020]
        for g in (1,-1): c.chain([n],[P[k]+s*W[k]*g*.80 for k in range(5)],[.034,.032,.028,.022,.013],k=.028)
        c.chain([n],[P[k]+u*.012 for k in range(5)],[.050,.045,.038,.028,.016],k=.035)
        for k in range(3): m0=(P[k]+P[k+1])/2; T=(P[k+1]-P[k]); T/=np.linalg.norm(T); q=np.cross(T,s); q*=np.sign(q@u); c.ell(n,m0-q*.006,((W[k]+W[k+1])*.44,.125*L,.030),axis=T,up=q,k=.03); c.ell(n,m0-q*.030,((W[k]+W[k+1])*.36,.115*L,.018),axis=T,up=q,k=.012,tag='mouth')
        for g in (1,-1):
            for k in range(9): t=.25+3.55*k/8; q_=min(int(t),3); w=t-q_; p=P[q_]*(1-w)+P[q_+1]*w+s*(W[q_]*(1-w)+W[q_+1]*w)*g*.86; l=(.075+.045*rng.random())*(1.45 if k in(4,7) else 1); d=-u*.92+f*.28+s*g*.10; c.spike(n,p,p+d*l,.0130,f*.012,'tooth',7,5,sink=.15)
        c.spike(n,P[4]-f*.02,P[4]+f*.15-u*.115,.020,f*.035+u*.02,'claw',9,7,sink=.1); 
        for k in range(1,4): p=P[k]+u*.045; c.spike(n,p,p+u*.085-f*.07,.017,n=7,m=5,sink=.2)
    # whipping tongues
    for i,(x,z,b) in enumerate(((.04,1.93,(.10,.12)),(-.055,1.87,(-.16,.02)),(.03,1.82,(.05,-.17)))):
        P=[A([x*.6,-.22,z]),A([x,-.50,z]),A([x+b[0]*.35,-.74,z+b[1]*.35]),A([x+b[0]*.9,-.93,z+b[1]*.7]),A([x+b[0]*1.2,-1.10,z+b[1]*.3])]; B(f'tongue{i+1}a','head',P[0]); B(f'tongue{i+1}b',f'tongue{i+1}a',P[2]); c.chain([f'tongue{i+1}a',f'tongue{i+1}a',f'tongue{i+1}b',f'tongue{i+1}b'],P,[.036,.030,.024,.018,.010],k=.015,tag='mouth'); c.spike(f'tongue{i+1}b',P[4],P[4]+(P[4]-P[3])*.35,.011,mat='claw',sink=.1)
    # eyes: small, too many
    for i,(a_,y,r) in enumerate(((58,-.44,.020),(74,-.36,.015),(44,-.36,.016),(62,-.29,.012),(30,-.43,.013))): a=math.radians(a_); u=A([math.cos(a),0,math.sin(a)]); p=A([0,y,1.88])+u*.262; c.ell('head',p,(r*1.7,)*3,k=.02,tag='bruise',**M); p=p+u*r*1.05; c.ell('head',p+u*r*.2,(r*1.15,)*3,k=.006,neg=True,tag='dark',**M); c.eye('head',p+u*r*.35,r*1.05,(u[0],-.75,u[2]),mirror=True)
    return c
VIEWS=((28,6),(-118,14)); HEAD=((0,-.62,1.88),.52)
