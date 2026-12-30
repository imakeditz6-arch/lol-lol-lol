import numpy as np, math; from engine import Creature
A=np.array
def make():
    c=Creature('drowner',5,[(.026,.036,.044),(.005,.006,.010),(.115,.140,.145),(.10,.030,.045),(.20,.020,.040),(.035,.004,.012),(.42,.45,.38),(.075,.080,.065),(.05,.85,1.)])
    B=c.bone; M=dict(mirror=True); B('root',None,(0,0,0)); B('body','root',(0,.10,1.45)); B('head','body',(0,-.10,1.55)); B('jaw','head',(0,-.08,1.36)); TL=[(0,.42,1.50),(0,.70,1.54),(0,.98,1.52),(0,1.26,1.46),(0,1.54,1.44),(0,1.82,1.52),(0,2.10,1.66)]
    for i in range(6): B(f'tail{i+1}','body' if i==0 else f'tail{i}',TL[i])
    LU=[(0,-.20,1.87),(0,-.19,2.12),(0,-.38,2.33),(0,-.70,2.36),(0,-.95,2.18),(0,-1.02,1.98)]
    for i in range(4): B(f'lure{i+1}','head' if i==0 else f'lure{i}',LU[i])
    B('armL','body',(.26,.12,1.30),1); B('foreL','armL',(.50,.06,1.02),1); B('handL','foreL',(.52,-.26,.82),1); B('finL','body',(.28,.28,1.52),1)
    F=[((.45,-.33,.77),(.42,-.47,.70),(.41,-.58,.60)),((.51,-.355,.765),(.51,-.52,.70),(.515,-.65,.585)),((.565,-.345,.775),(.60,-.50,.72),(.625,-.62,.61)),((.60,-.31,.80),(.67,-.43,.77),(.71,-.53,.67))]
    for i,f in enumerate(F): B(f'f{i+1}aL','handL',f[0],1); B(f'f{i+1}bL',f'f{i+1}aL',f[1],1)
    # body and eel tail
    c.ell('body',(0,.10,1.50),(.300,.36,.330),axis=(0,1,.05),k=.06); c.ell('head',(0,-.12,1.64),(.275,.30,.235),axis=(0,1,-.12),k=.06)
    R=[.235,.180,.140,.105,.075,.045,.012]; 
    c.cone('body',(0,.2,1.5),TL[0],.27,R[0],k=.05)
    for i in range(6): c.cone(f'tail{i+1}',TL[i],TL[i+1],R[i],R[i+1],k=.03)
    for i in range(22): t=i/21; q=.0+5.6*t; k=min(int(q),5); p=A(TL[k])*(1-(q-k))+A(TL[k+1])*(q-k); r=np.interp(q,range(7),R); c.ell(f'tail{k+1}',p,(r*1.07,.018,r*1.10),k=.022)
    # torn fins with bone rays
    for i in range(17):
        t=i/16; y=.10+1.90*t; q=np.interp(y,[-9]+[p[1] for p in TL],[0,0,1,2,3,4,5,6]); k=min(int(q),5); b='body' if y<.36 else f'tail{k+1}'; ce=A([0,y,np.interp(y,[.1]+[p[1] for p in TL],[1.50]+[p[2] for p in TL])]); r=np.interp(y,[.1]+[p[1] for p in TL],[.32]+R); h=(.20+.20*math.sin(math.pi*min(1,t*1.25)))*(1 if i%3 else .72)*(1-.35*t)
        p=ce+A([0,0,r*.85]); e=p+A([0,h*.65,h]); c.spike(b,p,e,.0115,(0,-.02,.01),'bone',6,6,sink=.05)
        if i<16: c.ell(b,(p+e)/2+A([0,.045,-.03]),(.0145,.085,h*.40),axis=(0,1,.0),up=(0,.55,1),k=.012)
        if t>.30: p=ce-A([0,0,r*.85]); e=p+A([0,h*.55,-h*.62]); c.spike(b,p,e,.0095,(0,-.02,0),'bone',6,5,sink=.05); c.ell(b,(p+e)/2+A([0,.045,.02]),(.0145,.08,h*.26),axis=(0,1,0),up=(0,-.55,1),k=.012)
    # face: huge underbite
    c.ell('jaw',(0,-.26,1.235),(.285,.33,.115),axis=(0,1,-.02),k=.05); c.cone('jaw',(.24,-.08,1.33),(.235,-.36,1.27),.075,.060,k=.05,**M); c.cone('jaw',(.235,-.36,1.27),(.085,-.575,1.275),.058,.050,k=.05,**M); c.cone('jaw',(.085,-.575,1.275),(-.085,-.575,1.275),.050,.050,k=.04); c.cone('head',(.255,-.05,1.52),(.24,-.13,1.36),.065,.070,k=.05,**M); 
    c.ell('jaw',(0,-.27,1.330),(.200,.265,.085),k=.03,neg=True,tag='mouth'); c.ell('head',(0,-.26,1.440),(.215,.255,.105),k=.03,neg=True,tag='mouth'); c.ell('head',(0,-.02,1.40),(.13,.12,.10),k=.03,neg=True,tag='mouth')
    c.cone('head',(.205,-.26,1.560),(.085,-.420,1.560),.048,.042,k=.035,**M); c.cone('head',(.085,-.42,1.560),(-.085,-.42,1.560),.042,.042,k=.035)
    c.cone('head',(.060,-.355,1.745),(.225,-.215,1.755),.042,.045,k=.045,**M); c.ell('head',(.160,-.330,1.668),(.050,.075,.036),axis=(.45,-1,0),up=(-.35,-.1,1),k=.022,neg=True,tag='dark',**M); c.eye('head',(.151,-.303,1.665),.0335,(.45,-1,.0),mirror=True,mat='dead')
    c.cone('head',(.075,-.385,1.705),(.215,-.260,1.700),.020,.022,k=.022,**M); c.cone('head',(.085,-.385,1.632),(.215,-.255,1.632),.014,.016,k=.022,**M); c.ell('head',(.262,-.17,1.60),(.030,.09,.055),k=.045,neg=True,**M)
    for i in range(7): t=i/6; c.cone('head',(.02+.05*t,-.40+.20*t,1.735+.10*math.sin(2.6*t)),(.10+.13*t,-.335+.21*t,1.735+.105*math.sin(2.6*t)-.05*t),.017,.015,k=.018,**M)
    for x,y,z,r in ((.265,-.16,1.66,.045),(.235,.02,1.80,.060),(.12,.10,1.86,.05),(.28,.16,1.68,.055),(-.21,-.05,1.80,.05),(-.10,-.28,1.80,.035),(-.29,.06,1.62,.06),(.29,-.10,1.27,.040),(-.27,-.28,1.20,.05)): c.ell('head' if y<.1 else 'body',(x,y,z),(r,r,r*.8),k=.045); c.cone('head',(.030,-.45,1.615),(.024,-.475,1.605),.013,.011,k=.01,neg=True,tag='dark',**M)
    rng=np.random.default_rng(12)
    for i in range(13):                                                                     # long glass teeth
        t=i/12; a=.08+1.62*t; x=.225*math.sin(a); y=-.27-.315*math.cos(a)*(1 if a<1.57 else .8); L=(.13+.24*rng.random())*(1-.45*t)*(1.45 if i in(1,4,7) else 1); p=A([x,y,1.240]); c.spike('jaw',p,p+A([x*.20+rng.uniform(-.035,.035),-.050+.05*t+rng.uniform(-.03,.02),L]),.0145,(x*.10,-.030,0),'glass',7,6,mirror=True,sink=.12)
        if i%1==0 and i<11: x=.190*math.sin(a); y=-.235-.200*math.cos(a); L=(.08+.19*rng.random())*(1-.35*t)*(1.5 if i in(2,5) else 1); p=A([x,y,1.535]); c.spike('head',p,p+A([x*.12,-.022,-L]),.0125,(x*.08,-.022,0),'glass',7,6,mirror=True,sink=.12)
    c.ell('jaw',(0,-.22,1.275),(.095,.20,.035),k=.03,tag='mouth')
    for a,b in (((.235,-.16,1.52),(.235,-.17,1.31)),((.232,-.235,1.52),(.232,-.26,1.30))): m=(A(a)+b)/2+A([-.022,.02,0]); c.chain(['head','jaw'],[a,m,b],[.018,.007,.018],k=.02,tag='mouth',**M)
    # lure
    X=np.linspace(0,5,21); sp=lambda t:.5*(2*(P1:=A(LU[min(int(t),4)]))+(A(LU[min(int(t),4)+1])-(P0:=A(LU[max(min(int(t),4)-1,0)])))*(u:=t-min(int(t),4))+(2*P0-5*P1+4*(P2:=A(LU[min(int(t),4)+1]))-(P3:=A(LU[min(min(int(t),4)+2,5)])))*u*u+(-P0+3*P1-3*P2+P3)*u**3)
    for i in range(20): c.cone(f'lure{min(int(X[i]),3)+1}',sp(X[i]),sp(X[i+1]),*np.interp(X[i:i+2],range(6),[.046,.030,.021,.016,.013,.016]),k=.02); c.ell(f'lure{min(int(X[i]),3)+1}',sp(X[i]),(np.interp(X[i],range(6),[.05,.034,.025,.020,.017,.02]),)*3,k=.014); c.ell('lure4',(0,-1.03,1.900),(.060,.060,.082),k=.02,tag='glow')
    for a in np.linspace(0,2*math.pi,7)[:-1]: u=A([math.cos(a),math.sin(a),0]); p=A([0,-1.03,1.90])+u*.045; c.chain(['lure4'],[p,p+u*.045+A([0,0,-.07]),p+u*.030+A([0,0,-.16])],[.009,.0065,.0045],k=.008,tag='glow')
    # starved arms, webbed hands
    c.ell('body',(.245,.11,1.33),(.075,.09,.085),k=.05,**M); c.chain(['armL'],[(.25,.12,1.31),(.38,.115,1.15),(.50,.06,1.02)],[.058,.046,.036],k=.035,**M); c.ell('foreL',(.505,.065,1.01),(.042,.045,.045),k=.02,**M); c.spike('foreL',(.51,.095,1.01),(.56,.24,1.06),.017,(0,0,-.02),mirror=True); c.chain(['foreL'],[(.50,.05,1.01),(.525,-.10,.92),(.52,-.25,.825)],[.040,.034,.024],k=.03,**M); c.ell('handL',(.525,-.295,.795),(.060,.065,.026),axis=(.05,-1,-.35),k=.022,**M)
    for i,f in enumerate(F):
        a,b,e=map(A,f); c.cone('handL',(.522,-.26,.815),a,.018,.0155,k=.014,**M); c.cone(f'f{i+1}aL',a,b,.0155,.0130,k=.01,**M); c.ell(f'f{i+1}bL',b,(.0165,)*3,k=.008,**M); c.cone(f'f{i+1}bL',b,e,.0125,.0105,k=.01,**M); d=(e-b)/np.linalg.norm(e-b); c.spike(f'f{i+1}bL',e,e+d*.135+A([0,.02,-.02]),.0125,(0,-.022,.01),'claw',7,5,mirror=True,sink=.12)
        if i<3: a2,b2,_=map(A,F[i+1]); c.ell('handL',(a+b+a2+b2)/4+A([0,.018,.004]),(.036,.062,.0125),axis=(b-a+b2-a2),k=.012,**M)
    # ribs showing, side fins
    for i in range(5): y=.02+.085*i; c.chain(['body'],[(.302*math.sin(a)*(1-.055*i),y+.05*math.cos(a),1.50+.325*math.cos(a)*(1-.05*i)) for a in np.linspace(.75,2.45,7)],[.017]*7,k=.022,**M)
    for i in range(5): p=A([.27,.24+.030*i,1.56-.030*i]); e=p+A([.30-.03*i,.20+.055*i,.13-.10*i]); c.spike('finL',p,e,.012,(0,0,.03),mirror=True,sink=.1); c.ell('finL',(p*.55+e*.45),(.045,.155,.0135),axis=e-p,up=(-.4,0,1),k=.015,**M)
    # trailing feelers underneath
    for i,(x,y,l) in enumerate(((.09,-.16,.98),(.17,.02,1.08),(.10,.22,1.10),(.04,.40,1.06))):
        P=[A([x,y,1.20-.02*(i==3)])]; 
        for k in range(1,6): t=k/5; P.append(A([x*(1+.9*t)+.035*math.sin(t*5+i),y+(.10+.18*i)*t*t+.11*math.sin(t*4.4+i*1.3)*t,1.20-l*t*(1-.08*t)]))
        for k in range(3): B(f'feel{i+1}{"abc"[k]}L','body' if k==0 else f'feel{i+1}{"abc"[k-1]}L',P[[0,2,4][k]] if k<2 else P[3],1)
        c.chain([f'feel{i+1}{q}L' for q in 'aabcc'],P,[.036,.030,.024,.018,.013,.006],k=.016,**M)
        for k in range(2,6): c.ell(f'feel{i+1}{"aabccc"[k]}L',P[k]+A([0,-.004,0]),(.0125,.0125,.0165),k=.006,tag='glow',**M)
    return c
VIEWS=((38,6),(-70,8)); HEAD=((0,-.32,1.50),.50)
