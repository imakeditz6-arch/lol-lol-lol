import numpy as np, math; from engine import Creature
A=np.array
LEG=[((.20,-.30,.86),(.42,-.62,1.42),(.66,-1.18,1.30),(.46,-1.62,.62)),((.27,-.12,.84),(.78,-.36,1.46),(1.16,-.62,.74),(1.42,-.80,.0)),((.28,.08,.84),(.86,.16,1.50),(1.30,.26,.76),(1.60,.34,.0)),((.24,.26,.86),(.70,.70,1.50),(1.04,1.12,.78),(1.26,1.42,.0))]
def make():
    c=Creature('widow',2,[(.030,.020,.024),(.006,.004,.006),(.105,.060,.055),(.19,.018,.020),(.17,.012,.016),(.030,.002,.004),(.50,.42,.31),(.10,.055,.035),(1.,.03,.02)])
    B=c.bone; M=dict(mirror=True); B('root',None,(0,0,0)); B('body','root',(0,.05,.90)); B('neck','body',(0,-.30,.95)); B('head','neck',(0,-.44,1.02)); B('jaw','head',(0,-.46,.965)); B('mandL','head',(.095,-.50,.955),1); B('abdomen','body',(0,.36,.98)); B('sting1','abdomen',(0,1.30,1.30)); B('armL','body',(.13,-.34,.80),1); B('handL','armL',(.20,-.60,.70),1)
    for i,l in enumerate(LEG):
        for k in range(3): B(f'leg{i+1}{"abc"[k]}L','body' if k==0 else f'leg{i+1}{"abc"[k-1]}L',l[k],1)
    # body armour
    c.ell('body',(0,-.02,.90),(.27,.36,.175),k=.05); c.ell('body',(0,-.02,1.00),(.17,.27,.13),k=.05); c.ell('body',(0,0,.77),(.16,.28,.09),k=.05); c.cone('body',(0,.25,.94),(0,.45,1.0),.085,.075,k=.05)
    for i in range(5): y=-.24+.12*i; c.cone('body',(.03,y,1.115-.10*abs(i-2)**1.6*.12),(.205,y+.045,.985),.024,.016,k=.022,**M)
    # swollen abdomen with plates and spikes
    c.ell('abdomen',(0,.92,1.18),(.385,.52,.365),axis=(0,1,.22),k=.05); c.ell('abdomen',(0,1.28,1.27),(.20,.24,.19),axis=(0,1,.3),k=.09)
    for i in range(6):
        y=.52+.145*i; R=[.265,.345,.383,.372,.315,.215][i]; zc=1.09+.033*i; pts=[(R*1.0*math.sin(a),y+.05*math.cos(a),zc+R*.95*math.cos(a)) for a in np.linspace(0,1.9,8)]; c.chain(['abdomen'],pts,np.linspace(.034,.018,8),k=.030,**M)
        for a,l in ((.25,.17),(.85,.20),(1.35,.13)): d=A([math.sin(a),.35,math.cos(a)]); p=A([R*math.sin(a),y+.05*math.cos(a)+.01,zc+R*.95*math.cos(a)]); c.cone('abdomen',p-d*.02,p+d*.045,.032,.017,k=.025,**M); c.spike('abdomen',p+d*.02,p+d*(.03+l*(.75+.5*(i in(2,3)))),.020,(0,-.018,.0),mirror=True,m=6)
    for a,b in (((.05,.62,.80),(.05,1.18,.92)),): c.ell('abdomen',(.12,.88,.862),(.055,.15,.025),k=.02,tag='glow',**M); c.ell('abdomen',(.055,1.10,.93),(.032,.08,.022),k=.02,tag='glow',**M)
    c.chain(['sting1'],[(0,1.42,1.32),(0,1.60,1.40),(0,1.73,1.55)],[.085,.055,.030],k=.04); c.spike('sting1',(0,1.72,1.53),(0,1.66,1.83),.030,(0,.075,.02),'claw',9,7)
    # neck and human-like skull, stretched
    n0,h0=len(c.P),len(c.hard)
    c.cone('neck',(0,-.26,.93),(0,-.44,1.02),.115,.082,k=.05); 
    H='head'; T=dict(tag='bone'); Hc=A([0,-.52,1.10])
    c.ell(H,(0,-.50,1.155),(.128,.165,.130),axis=(0,1,-.12),k=.03,**T); c.ell(H,(0,-.60,1.075),(.088,.085,.080),k=.05,**T); c.cone(H,(.030,-.655,1.150),(.110,-.590,1.158),.021,.019,k=.022,**T,**M); c.cone(H,(.112,-.575,1.075),(.060,-.655,1.045),.020,.018,k=.024,**T,**M); c.cone(H,(.112,-.575,1.075),(.118,-.47,1.075),.018,.015,k=.024,**T,**M)
    c.cone(H,(0,-.655,1.02),(.055,-.625,1.02),.030,.026,k=.03,**T,**M)
    c.ell(H,(.055,-.635,1.112),(.036,.055,.033),axis=(.25,1,0),up=(-.25,0,1),k=.012,neg=True,tag='dark',**M); c.ell(H,(.125,-.52,1.115),(.024,.05,.035),k=.02,neg=True,tag='bone',**M); c.cone(H,(.004,-.70,1.085),(.013,-.685,1.050),.010,.012,k=.007,neg=True,tag='dark',**M); c.cone(H,(0,-.48,.99),(0,-.70,.975),.055,.045,k=.012,neg=True,tag='mouth')
    for i,(x,y,z,r) in enumerate(((.026,-.640,1.205,.013),(.070,-.620,1.215,.0165),(.105,-.565,1.225,.0125),(.036,-.590,1.262,.0115))): c.ell(H,(x,y+.006,z),(r*1.35,)*3,k=.008,tag='dark',**M); c.eye(H,(x,y-.002,z),r,(x*3,-1,.3+.4*(i==3)),mirror=True)
    c.eye(H,(.053,-.628,1.110),.0205,(.10,-1,-.05),mirror=True)
    J=[(.098,-.50,1.01),(.088,-.530,.870),(.056,-.600,.800),(0,-.632,.790)]; c.chain(['jaw'],J,[.022,.023,.021,.021],k=.02,**T,**M); c.ell('jaw',(0,-.545,.822),(.055,.085,.018),axis=(0,1,-.25),k=.02,tag='mouth'); c.cone('jaw',(0,-.42,.94),(0,-.545,.835),.05,.028,k=.03,tag='mouth')
    for a,b in (((.098,-.525,1.045),(.092,-.525,.900)),((.088,-.575,1.035),(.074,-.570,.835))): m=(A(a)+b)/2+A([-.012,.01,0]); c.chain([H,'jaw'],[a,m,b],[.011,.0055,.011],k=.012,tag='mouth',**M)
    rng=np.random.default_rng(4)
    for i in range(8): a=.10+1.05*i/7; x=.070*math.sin(a); y=-.618-.072*math.cos(a); l=.018+.034*rng.random()+.034*(i in(1,4)); c.spike(H,(x+rng.uniform(-.003,.003),y+.012,1.020),(x*1.08+rng.uniform(-.006,.006),y-.006,.996-l),.0072+.0035*rng.random(),(0,-.005,0),'tooth',7,4,mirror=True,sink=.2)
    for i in range(8): a=.10+1.0*i/7; x=.066*math.sin(a); y=-.555-.080*math.cos(a); l=.018+.040*rng.random()+.034*(i in(2,5)); c.spike('jaw',(x,y,.808+.03*(1-math.cos(a))),(x*1.05,y-.010,.822+l+.03*(1-math.cos(a))),.0092,(0,-.005,0),'tooth',7,4,mirror=True,sink=.2)
    # side fangs
    c.chain(['mandL'],[(.090,-.49,.955),(.165,-.57,.93),(.185,-.68,.90)],[.036,.034,.024],k=.02,**M); c.spike('mandL',(.184,-.67,.90),(.060,-.835,.800),.026,(.060,-.030,.02),'claw',9,8,mirror=True,sink=.1); c.spike('mandL',(.180,-.625,.90),(.135,-.70,.845),.012,(.01,0,0),'claw',mirror=True)
    # tangled hair-like bristles behind the skull
    for i in range(26): a=rng.uniform(-1.5,1.5); b_=rng.uniform(.1,1.); p=A([.115*math.sin(a),-.42+.05*rng.random(),1.17+.095*math.cos(a)]); d=A([math.sin(a)*.6,.8,.55*math.cos(a)-.25]); c.spike(H,p,p+d*(.16+.16*rng.random()),.0065,(0,.0,.035),'claw',5,5,sink=.1)
    O=A([0,-.40,1.02]); Q=A([1.18,1.18,1.36]); import engine                                      # bigger, longer skull
    for v in c.P[n0+1:]:
        if v[0]==0: v[8:11]=O+(v[8:11]-O)*Q; v[12:15]=O+(v[12:15]-O)*Q; v[[11,15]]*=1.2; v[4:7]=(v[8:11]+v[12:15])/2; v[7]=np.linalg.norm(v[8:11]-v[12:15])/2+max(v[11],v[15])
        else: v[8:11]=O+(v[8:11]-O)*Q; v[4:7]=v[8:11]; R=v[11:20].reshape(3,3); v[20:23]*=np.array([np.linalg.norm(r*Q) for r in R]); v[7]=max(v[20:23])
        v[2]*=1.1
    for h in c.hard[h0:]:
        if h[0]=='eye': m=h[2].mean(0); big=np.ptp(h[2][:,0])>.036; h[2][:]=O+(m-O)*Q+(A([0,0,0]) if big else A([m[0]*.09,-.013,.006]))+(h[2]-m)*(.72 if big else 1.42)
        else: h[2][:]=O+(h[2]-O)*Q
    for k,b in enumerate(c.B):
        if b[0] in ('jaw','mandL','mandR'): b[2][:]=O+(b[2]-O)*Q
    # small grabbing arms
    c.chain(['armL'],[(.12,-.32,.80),(.235,-.44,.67),(.20,-.60,.70)],[.036,.026,.021],k=.02,**M); c.ell('handL',(.195,-.635,.695),(.028,.040,.018),k=.02,**M)
    for x,z in ((.165,.70),(.188,.715),(.212,.712),(.232,.692)): e=A([x*1.0,-.735,z-.02]); m=A([(x+.197)/2,-.685,z+.014]); c.chain(['handL'],[(.197,-.645,.697),m,e],[.010,.0095,.0075],k=.008,**M); c.spike('handL',e,e+A([(x-.2)*.3,-.045,-.062]),.0085,(0,-.012,.006),'claw',6,4,mirror=True,sink=.15)
    # eight legs; the front pair are scythes
    for i,l in enumerate(LEG):
        a,b,d,e=map(A,l); n=[f'leg{i+1}{q}L' for q in 'abc']; up=A([0,0,1.])
        c.ell('body',a*[.95,1,1],(.075,.075,.07),k=.035,**M); c.chain([n[0]],[a,(a+b)/2+up*.045,b],[.052,.062,.038],k=.022,**M); c.ell(n[1],b,(.052,)*3,k=.016,**M); c.chain([n[1]],[b,(b+d)/2+(b-a)*.06,d],[.040,.044,.028],k=.018,**M); c.ell(n[2],d,(.037,)*3,k=.014,**M)
        if i==0:
            c.cone(n[2],d,d+(e-d)*.35,.030,.032,k=.016,**M); c.spike(n[2],d+(e-d)*.18,e+A([-.02,.14,-.17]),.046,(.0,-.165,-.02),'claw',10,12,mirror=True,flat=.42,sink=.02)
            for t in (.12,.32): p=d+(e-d)*t; c.spike(n[2],p,p+A([.02,.10,.06]),.013,mirror=True)
        else: c.chain([n[2]],[d,d*.45+e*.55+(d-b)*.05,e*.9+d*.1],[.029,.026,.012],k=.014,**M); c.spike(n[2],e*.84+d*.16,e,.0145,mat='claw',mirror=True)
        for s_,(p0,p1) in enumerate(((a,b),(b,d),(d,e))):
            for t in np.linspace(.28,.90,4 if s_<2 else (0 if i==0 else 4)): p=p0+(p1-p0)*t+(up*.045*4*t*(1-t) if s_==0 else 0); w=p1-p0; o=np.cross(np.cross(w,up),w); o/=np.linalg.norm(o); o*=1 if s_<2 else -.6; L_=.070+.05*rng.random(); c.spike(n[s_],p+o*.022,p+o*(.03+L_)+w*.05,.0115,(0,0,0),'bone' if s_<2 else 'claw',mirror=True)
    return c
VIEWS=((30,14),(-140,20)); HEAD=((0,-.62,1.05),.42)
