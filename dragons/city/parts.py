"""everything that stands in the city"""
import math, numpy as np
from kit import Kit, lin
K=Kit(); R=np.random.default_rng(7); STUD=False
def pick(*a): return a[int(R.integers(len(a)))]
def shade(c,f): c=lin(c); return tuple(min(1.,x*f) for x in c)
SKIN=['#F2C79B','#E0A374','#A86B43','#7A4A2E','#F6D7B4','#FFD23F']
# ---------------------------------------------------------------- people
def person(x,y,yaw,shirt,pants,skin=None,hair='#3A2417',style='short',pose='walk',shoe='#2A2D34',item=None,z=.8,ph=1.,mood=1,sc=1.12):
    skin=skin or pick(*SKIN); s=28*ph if pose=='walk' else 0
    with K.push(x,y,z,yaw,sc):
        for sx,g in ((-.52,s),(.52,-s)):                                                     # legs swing from the hip
            if pose=='sit':
                K.box(sx,-.9,1.55,.96,2.2,.96,pants); K.box(sx,-1.75,0,.96,1.0,1.65,pants); K.box(sx,-1.9,-.02,.98,1.25,.42,shoe); continue
            with K.push(sx,0,2.05,pitch=-g): K.box(0,0,-2.05+.42,.96,.98,1.65,pants); K.box(0,-.12,-2.07,.99,1.22,.46,shoe)
        K.box(0,0,2.05,2.02,1.04,2.05,shirt,b=.14)
        if style!='bald' and R.random()<.55: K.box(0,-.53,2.75,.9,.06,.7,shade(shirt,1.8) if sum(lin(shirt))<1.2 else shade(shirt,.35))
        A={'walk':(-s,s),'wave':(0,168),'stand':(0,0),'sit':(38,38),'up':(172,172),'hold':(80,0),'point':(0,88)}[pose]
        for sx,g in ((-1.54,A[0]),(1.54,A[1])):
            with K.push(sx,0,3.95,pitch=-g,roll=(-9 if sx>0 else 9) if g>120 else 0): K.box(0,0,-1.9,.96,.98,2.02,shirt,b=.14); K.box(0,0,-2.08,.92,.94,.62,skin,b=.16)
        with K.push(0,0,4.14):
            K.box(0,0,0,1.42,1.42,1.36,skin,b=.30)                                           # head: a soft cube, own design
            for e in (-.30,.30): K.box(e,-.71,.68,.19,.06,.34,'#17181C',b=.02); K.box(e+.035,-.745,.82,.06,.03,.08,'#FFFFFF',b=.01)
            K.box(0,-.71,.20,.50,.06,.10,'#4A1713',b=.02); [K.box(q,-.712,.24,.12,.06,.17,'#4A1713',b=.02) for q in (-.29,.29)]
            if style=='short': K.box(0,.10,.98,1.56,1.50,.56,hair,b=.18); K.box(0,.62,.42,1.54,.44,.8,hair,b=.14); K.box(0,-.62,1.12,1.3,.36,.34,hair,b=.1)
            elif style=='spiky':
                K.box(0,.1,1.0,1.52,1.46,.42,hair,b=.12)
                for a in range(3):
                    for c in range(3): K.box((a-1)*.5,(c-1)*.5,1.22,.42,.42,.62,hair,b=.12,pitch=(c-1)*16,roll=(a-1)*18)
            elif style=='long': K.box(0,.10,.98,1.58,1.54,.56,hair,b=.18); K.box(0,.64,-1.0,1.6,.46,2.2,hair,b=.18); [K.box(q,.1,-.35,.28,1.0,1.5,hair,b=.12) for q in (-.80,.80)]
            elif style=='tail': K.box(0,.10,.98,1.56,1.50,.56,hair,b=.18); K.box(0,.62,.5,1.5,.42,.7,hair,b=.14); K.box(0,1.12,-.35,.5,.5,1.5,hair,b=.18,pitch=14)
            elif style=='cap': K.box(0,.02,.98,1.60,1.58,.52,hair,b=.2); K.box(0,-1.0,.98,1.36,.78,.16,shade(hair,.6),b=.07); K.cyl(0,.02,1.5,.13,.1,hair)
            elif style=='police': K.box(0,.02,1.02,1.66,1.64,.30,'#12305F',b=.1); K.box(0,.02,1.30,1.92,1.92,.34,'#12305F',b=.14); K.box(0,-1.0,1.0,1.3,.6,.12,'#0C1A30'); K.cyl(0,-.90,1.42,.22,.12,'#FFD23F',axis='y')
            elif style=='crown': K.box(0,0,1.32,1.5,1.5,.34,'#FFC91F'); [K.box(q*.55,p*.55,1.6,.34,.34,.44,'#FFC91F') for q in (-1,1) for p in (-1,1)]
            elif style=='hard': K.ball(0,0,1.02,.92,hair,half=True,sq=(1,1,.8)); K.cyl(0,0,.98,1.06,.12,hair)
            elif style=='band': K.box(0,.10,.98,1.56,1.50,.56,hair,b=.18); K.box(0,0,.92,1.50,1.50,.24,'#FF3B5C')
        if item=='pack': K.box(0,.86,2.25,1.6,.72,1.7,'#FF7A1A',b=.2); K.box(0,1.26,2.4,1.1,.22,.8,'#D95B08',b=.08)
        if item=='bag': K.box(-2.05,-.1,.8,.3,1.3,1.4,'#FF5DA2'); K.ring(-2.05,-.1,2.25,.3,.05,'#FFFFFF')
        if item=='balloon':
            for i,c in enumerate(('#FF3B4E','#FFC91F','#2FA8FF','#46D160','#B45CFF','#FF7AC0','#FF8A1F')): a=i*.9; q=(1.9+.9*math.cos(a),-.2+.9*math.sin(a),8.1+.45*(i%3)); K.ball(*q,.74,c,sq=(1,1,1.16)); K.cyl(1.75+(q[0]-1.75)*.5,q[1]*.5,3.4,.02,q[2]-3.9,'#EEEEEE',n=5,b=0)
        if item=='phone': K.box(-1.54,-2.05,3.75,.5,.12,.95,'#15171C'); K.box(-1.54,-1.98,3.83,.40,.03,.78,'#66E0FF',m='n')
        if item=='ice': K.cyl(-1.54,-2.0,3.75,.08,.75,'#D9963A',r2=.30,n=10,b=.02); K.ball(-1.54,-2.0,4.65,.36,'#FF9CC8')
def dog(x,y,yaw,c='#C98A4B',z=.8):
    with K.push(x,y,z,yaw,.95):
        K.box(0,0,.9,1.0,2.2,1.0,c); K.box(0,-1.35,1.5,1.05,1.05,1.0,c,b=.2); K.box(0,-2.0,1.55,.6,.5,.46,shade(c,1.5)); K.box(0,-2.26,1.82,.22,.1,.18,'#17181C'); [K.box(q,-1.88,2.0,.14,.05,.2,'#17181C') for q in (-.28,.28)]; [K.box(q,-1.2,2.35,.3,.3,.5,shade(c,.5)) for q in (-.4,.4)]
        [K.box(q,p,0,.36,.40,1.0,c) for q in (-.32,.32) for p in (-.8,.8)]; K.box(0,1.25,1.6,.3,.3,1.0,shade(c,.5),pitch=-30); K.box(0,-.92,1.65,1.1,.24,.9,'#FF3B4E')
# ---------------------------------------------------------------- vehicles (nose looks to -y)
def wheel(x,y,r=1.7,w=1.35): K.cyl(x,y,r,r,w,'#1B1C20',axis='x',n=24,b=.16); K.cyl(x+(.12 if x>0 else -.12),y,r,r*.58,w,'#D7DBE0',axis='x',n=16,b=.08); K.cyl(x+(.2 if x>0 else -.2),y,r,r*.2,w,'#7D838C',axis='x',n=8,b=.03)
def car(x,y,yaw,c,kind='sedan',z=0.):
    with K.push(x,y,z,yaw):
        W,L=8.,18.6; d=shade(c,.55)
        for sx in (-1,1): wheel(sx*3.55,-5.5); wheel(sx*3.55,5.5)
        K.box(0,0,1.15,W,L,1.5,c,b=.35); K.box(0,0,2.45,W-.12,L-.5,1.55,c,b=.42); K.box(0,0,.85,W-.5,L-.4,.5,'#2A2D34')
        for p in (-5.5,5.5): [K.box(sx*3.86,p,1.55,.5,4.4,2.15,d,b=.2) for sx in (-1,1)]; [K.cyl(sx*3.9,p,1.75,1.98,.46,'#101114',axis='x',n=24,b=.04) for sx in (-1,1)]
        y0=.9 if kind!='sport' else 1.5; cl=9.4 if kind!='sport' else 7.2; hh=2.75 if kind!='sport' else 2.0
        K.box(0,y0,3.9,W-1.0,cl,hh-.3,'#1E3346',m='g',b=.3); K.box(0,y0,3.9+hh-.42,W-.8,cl-.9,.55,c,b=.24)
        for sx in (-1,1):
            for p in (y0-cl/2+.35,y0+.3,y0+cl/2-.35): K.box(sx*(W/2-.50),p,3.9,.34,.42,hh-.2,c,b=.08)
            K.box(sx*(W/2+.25),y0-cl/2+.6,4.0,.8,.45,.6,c,b=.14); K.box(sx*(W/2-.02),y0-1.2,3.1,.14,.9,.2,'#E8EBEF',m='m'); K.box(sx*(W/2-.02),y0+2.8,3.1,.14,.9,.2,'#E8EBEF',m='m'); K.box(sx*(W/2-.03),y0+.3,1.6,.09,.09,2.2,d,b=0)
            K.box(sx*2.75,-L/2+.18,2.65,1.7,.35,.85,'#FFF4CC',m='n',a=1.); K.box(sx*2.75,L/2-.18,2.75,1.7,.35,.7,'#FF2A2A',m='n',a=.55); K.box(sx*3.4,-L/2+.16,2.05,.5,.35,.4,'#FF9A1F',m='n',a=.3)
        K.box(0,-L/2+.14,2.55,2.9,.35,.95,'#23262C'); [K.box(0,-L/2+.0,2.7+.26*i,2.7,.2,.1,'#C9CED6',m='m') for i in range(3)]; K.box(0,-L/2+.0,1.3,W-.3,.7,.8,'#D3D8DF',b=.2); K.box(0,L/2,1.3,W-.3,.7,.8,'#D3D8DF',b=.2); [K.box(0,p,1.75,1.9,.1,.6,'#FFFFFF') for p in (-L/2-.36,L/2+.36)]
        if kind=='taxi':
            K.box(0,y0,6.65,3.2,1.3,1.0,'#FFFFFF',b=.2); K.text('TAXI',0,y0-.68,7.13,.95,'#17181C',d=.05); K.text('TAXI',.0,y0+.68,7.13,.95,'#17181C',d=.05,yaw=180)
            for sx in (-1,1):
                for i in range(14): K.box(sx*(W/2-.02),-5.9+i*.9,2.62+.42*(i%2),.12,.9,.42,'#17181C',b=0)
        if kind=='police':
            K.box(0,y0,6.6,5.6,1.1,.35,'#23262C'); K.box(-1.7,y0,6.8,2.0,1.0,.75,'#FF1F2E',m='n',a=1.); K.box(1.7,y0,6.8,2.0,1.0,.75,'#1F5BFF',m='n',a=1.); K.box(0,-6.6,4.0,W-1.4,4.6,.06,'#FFFFFF',b=.02)
            for sx in (-1,1): K.box(sx*(W/2-.0),y0-.2,2.35,.1,8.2,1.5,'#FFFFFF',b=.02); K.text('POLICE',sx*(W/2+.06),y0-.2,3.1,1.45,'#1746A2',d=.04,yaw=90*sx)
        if kind=='sport': K.box(0,L/2-1.2,5.0,W-.4,1.5,.3,d); [K.box(q,L/2-1.2,3.9,.3,.8,1.2,d) for q in (-2.6,2.6)]; [K.box(q,-1.0,3.99,1.0,L-2.6,.05,'#FFFFFF',b=0) for q in (-.9,.9)] if False else [K.box(q,-6.3,3.97,.9,5.2,.08,'#FFFFFF',b=.02) for q in (-.8,.8)]
def bus(x,y,yaw,c='#E8302A',name='CITY BUS',z=0.):
    with K.push(x,y,z,yaw):
        W,L=9.,31.
        for p in (-10,9.5): [wheel(sx*3.95,p,1.95,1.4) for sx in (-1,1)]
        K.box(0,0,1.3,W,L,7.4,c,b=.55); K.box(0,0,8.6,W,L,6.4,c,b=.55); K.box(0,0,1.0,W-.5,L-.4,.7,'#2A2D34'); K.box(0,0,8.35,W+.14,L+.14,.5,'#FFFFFF',b=.12)
        for sx in (-1,1):
            for zz in (4.9,10.2): K.box(sx*(W/2-.02),0,zz,.16,L-2.4,2.8,'#1E3346',m='g',b=.05); [K.box(sx*(W/2+.03),-L/2+1.2+(L-2.4)*i/7,zz-.05,.14,.34,2.9,c,b=.03) for i in range(8)]
            K.text(name,sx*(W/2+.02),0,8.6-4.9,1.6,'#FFFFFF',d=.06,yaw=90*sx)
        for p,s in ((-1,-1),(1,1)): K.box(0,p*(L/2-.02),4.6,W-1.2,.2,3.3,'#1E3346',m='g',b=.05); K.box(0,p*(L/2-.02),10.2,W-1.2,.2,3.0,'#1E3346',m='g',b=.05); K.box(0,p*(L/2),13.4,W-2.2,.3,1.2,'#17181C')
        K.text('42 DOWNTOWN',0,-L/2-.16,14.0,.95,'#FFC91F',m='n',d=.03); [K.box(q,-L/2-.02,2.3,1.5,.3,1.0,'#FFF4CC',m='n',a=1.) for q in (-3.1,3.1)]; K.box(0,-L/2-.1,1.3,W-.3,.5,.8,'#D3D8DF')
def van(x,y,yaw,c='#FFFFFF',c2='#FF7AC0',kind='ice',z=0.):
    with K.push(x,y,z,yaw):
        W,L=8.6,20.
        for p in (-6,6): [wheel(sx*3.8,p) for sx in (-1,1)]
        K.box(0,2.6,1.3,W,14.6,8.2,c,b=.45); K.box(0,-6.9,1.3,W-.2,5.8,3.4,c2,b=.45); K.box(0,-5.6,4.4,W-.8,3.6,3.4,'#1E3346',m='g',b=.3); K.box(0,-5.2,7.5,W-.5,3.8,.5,c2,b=.2); K.box(0,0,1.0,W-.5,L-.6,.6,'#2A2D34'); K.box(0,2.6,2.0,W+.12,14.7,1.4,c2,b=.1)
        [K.box(q,-L/2+.16,2.8,1.5,.35,.9,'#FFF4CC',m='n',a=1.) for q in (-3,3)]; K.box(0,-L/2-.02,1.4,W-.4,.5,.8,'#D3D8DF')
        for sx in (-1,1):
            if kind=='ice':
                K.box(sx*(W/2),2.4,4.6,.2,7.6,3.0,'#3A2A3A'); [K.box(sx*(W/2+1.0),-1.0+i*1.15,7.75,2.3,1.15,.2,('#FF7AC0','#FFFFFF')[i%2],roll=sx*22) for i in range(7)]; K.text('ICE CREAM',sx*(W/2+.08),2.6,2.75,1.35,'#FFFFFF',d=.05,yaw=90*sx)
            else: K.text('DELIVERY',sx*(W/2+.02),2.6,6.2,2.0,c2,d=.05,yaw=90*sx)
        if kind=='ice': K.cyl(0,3,9.4,.3,3.4,'#E0A04A',r2=1.75,b=.05); K.ball(0,3,13.6,1.95,'#FF9CC8'); K.ball(0,3,15.3,1.45,'#FFF3DC'); K.ball(0,3,16.8,.55,'#FF2A3C')
def firetruck(x,y,yaw):
    with K.push(x,y,0,yaw):
        W=8.8; c='#E3241F'
        for p in (-9,4.5,8.6): [wheel(sx*3.9,p,1.9,1.4) for sx in (-1,1)]
        K.box(0,-9,1.3,W,8.2,6.4,c,b=.45); K.box(0,-9.4,4.6,W+.1,5.2,2.6,'#1E3346',m='g',b=.2); K.box(0,4.4,1.3,W,18,5.4,c,b=.4); K.box(0,4.4,3.2,W+.12,18.05,.7,'#FFFFFF',b=.05); K.box(0,-9,7.6,5.4,1.3,.8,'#1F5BFF',m='n',a=1.); K.box(0,0,1.0,W-.4,26,.6,'#2A2D34')
        with K.push(0,12,7.2,pitch=-7): [K.box(q,-10,0,.4,25,.5,'#D7DBE0',m='m') for q in (-1.3,1.3)]; [K.box(0,-22+i*1.7,.05,2.6,.3,.35,'#D7DBE0',m='m') for i in range(15)]
        for sx in (-1,1): [K.box(sx*(W/2),-2+i*4.2,1.9,.16,3.6,4.2,'#C9CED6',m='m') for i in (0,3)]; K.text('FIRE RESCUE',sx*(W/2+.06),4.4,5.3,1.5,'#FFD23F',d=.05,yaw=90*sx)
        [K.box(q,-13.05,2.4,1.5,.35,1.0,'#FFF4CC',m='n',a=1.) for q in (-3.1,3.1)]
def heli(x,y,z,yaw,c='#1746A2'):
    with K.push(x,y,z,yaw,1.25,pitch=6):
        K.box(0,0,0,5,9,4.6,c,b=.8); K.box(0,-3.4,1.4,4.7,3.6,2.8,'#1E3346',m='g',b=.6); K.box(0,9.5,2.4,1.5,11,1.5,c,b=.4); K.box(0,14.6,2.6,.5,2.0,4.0,c,b=.2); K.cyl(0,.3,4.5,.35,1.2,'#2A2D34'); [K.box(0,.3,5.6,1.0,27,.16,'#2A2D34',yaw=q) for q in (28,118)]; [K.box(q,0,-1.6,.4,9.5,.4,'#2A2D34') for q in (-2.2,2.2)]; [K.box(q,p,-1.4,.3,.3,1.8,'#2A2D34') for q in (-2.2,2.2) for p in (-2.4,2.4)]
        [K.text('POLICE',sx*2.53,1.4,1.7,1.7,'#FFFFFF',d=.05,yaw=90*sx) for sx in (-1,1)]; [K.box(.6,14.8,5.4,.12,.4,3.6,'#D7DBE0',pitch=q) for q in (20,110)]
# ---------------------------------------------------------------- street furniture and plants
LEAF=['#3FB24A','#57C75A','#2F9E44','#74D25E']
def tree(x,y,s=1.,near=True,z=.8,kind=None,c=None):
    c=c or pick(*LEAF); kind=kind or pick('cube','cube','round','pine')
    with K.push(x,y,z,float(R.choice([0,90])),s):
        if kind=='pine':
            K.box(0,0,0,1.3,1.3,4,'#7A4E2D')
            for i,w in enumerate((8.4,6.8,5.0,3.2)): K.box(0,0,3+i*2.9,w,w,2.6,shade(c,.62+.08*i),b=.22); near and K.studs(-w/2,-w/2,w/2,w/2,5.6+i*2.9,shade(c,.62+.08*i),step=1.6,r=.45,h=.26,skip=(lambda X,Y,q=(5.0,3.2,1.6,0)[i]/2+.7:(abs(X)<q)&(abs(Y)<q)))
            return
        K.box(0,0,0,1.6,1.6,6.6,'#8A5A34',b=.2); K.box(1.3,0,4.6,2.0,.8,.8,'#8A5A34',roll=-30)
        B=[(0,0,6,8.4,8.4,5.6,1.),(0,0,11.2,5.8,5.8,3.2,1.12),(3.4,1.6,7.2,4.4,4.8,3.6,.9),(-3.2,-2.5,6.9,4.6,4.4,3.8,1.06)] if kind=='cube' else [(0,0,6,9,6.4,5.4,1.),(0,0,6,6.4,9,5.4,1.),(0,0,10.8,6.4,6.4,2.4,1.1),(0,0,5,6,6,1.4,.8)]
        for a,b,h,w,d,t,f in B:
            K.box(a,b,h,w,d,t,shade(c,f),b=.3)
            if near and h+t>9.8: top=h+t; K.studs(a-w/2+.1,b-d/2+.1,a+w/2-.1,b+d/2-.1,top,shade(c,f),step=1.65,r=.46,h=.26,skip=(lambda X,Y:(abs(X)<3.4)&(abs(Y)<3.4)) if top<12 else None)
def lamp(x,y,yaw,z=.8):
    with K.push(x,y,z,yaw): K.cyl(0,0,0,.75,1.2,'#2B3440'); K.cyl(0,0,0,.30,15.5,'#2B3440',n=10); K.box(0,-2.3,15.1,.45,5.2,.45,'#2B3440'); K.box(0,-4.4,14.55,1.3,2.6,.6,'#2B3440'); K.box(0,-4.4,14.36,1.0,2.2,.24,'#FFE9B0',m='n',a=1.); K.light('lamp',0,-4.4,13.9,1.,'#FFD08A',.7)
def signal(x,y,yaw,go=False,z=.8):
    with K.push(x,y,z,yaw):
        K.cyl(0,0,0,.42,15.5,'#2B3440',n=12); K.box(6,0,14.6,12.4,.5,.5,'#2B3440'); K.box(0,0,0,1.5,1.5,1.4,'#2B3440')
        for px in (6.2,11.4,0):
            zz=12.0 if px else 8.6; yy=-.5 if px else -.95
            K.box(px,yy,zz,1.9,1.1,5.0,'#1C2128' if px else '#1C2128',b=.2)
            for i,(q,on) in enumerate((('#29E36B',go),('#FFC21F',False),('#FF2B2B',not go))): K.cyl(px,yy-.58,zz+.95+i*1.5,.58,.2,q if on else shade(q,.16),m='n' if on else 'p',axis='y',n=18,a=1. if on else 0.); K.box(px,yy-.85,zz+1.5+i*1.5,1.4,.7,.12,'#1C2128')
def bench(x,y,yaw,z=.8):
    with K.push(x,y,z,yaw): [K.box(0,-1.0+i*.75,1.55,6.4,.62,.24,'#C07A3E') for i in range(3)]; [K.box(0,.85,2.2+i*.8,6.4,.24,.62,'#C07A3E',pitch=-10) for i in range(2)]; [K.box(q,0,0,.4,2.4,1.6,'#2B3440') for q in (-2.5,2.5)]; [K.box(q,.95,1.5,.4,.3,2.2,'#2B3440',pitch=-10) for q in (-2.5,2.5)]
def hydrant(x,y,z=.8): K.cyl(x,y,z,.62,1.7,'#F03A2E',n=14); K.ball(x,y,z+1.7,.62,'#F03A2E',half=True); K.cyl(x,y,z,.8,.25,'#C92A20'); K.cyl(x,y,z+1.2,.28,1.9,'#FFD23F',axis='x',n=10); K.cyl(x,y,z+2.2,.2,.3,'#FFD23F',n=8)
def bin_(x,y,z=.8,c='#2E9E5B'): K.box(x,y,z,1.7,1.7,2.6,c); K.box(x,y,z+2.6,1.95,1.95,.45,shade(c,.6)); K.box(x,y-.9,z+1.9,1.1,.1,.45,'#15181C')
def table(x,y,c,z=.8):
    K.cyl(x,y,z,.9,.2,'#2B3440'); K.cyl(x,y,z,.16,8.0,'#F3F4F6',n=8); K.cyl(x,y,z+2.3,1.7,.22,'#FFFFFF',n=24)
    for i in range(8): a=i*45+22.5; K.box(x+1.45*math.cos(math.radians(a)),y+1.45*math.sin(math.radians(a)),z+7.0,2.9,2.35,.2,(c,'#FFFFFF')[i%2],yaw=a,roll=17,b=.05)
    for a in (20,200): q=math.radians(a); K.cyl(x+2.9*math.cos(q),y+2.9*math.sin(q),z,.62,1.45,c,n=14)
def flowers(x,y,w,d,z=.8,n=18):
    K.box(x,y,z,w,d,.9,'#8A5A34'); K.box(x,y,z+.55,w-.6,d-.6,.5,'#3A8F3E')
    for _ in range(n): a,b=x+R.uniform(-.44,.44)*w,y+R.uniform(-.40,.40)*d; h=R.uniform(.7,1.3); K.cyl(a,b,z+.9,.07,h,'#2F9E44',n=5,b=0); K.box(a,b,z+.9+h,.62,.62,.34,pick('#FF3B5C','#FFD23F','#FF7AC0','#FFFFFF','#B45CFF','#FF8A1F'),b=.1,yaw=R.uniform(0,90)); K.box(a,b,z+1.2+h,.26,.26,.1,'#FFE27A')
def cloud(x,y,z,s,seed):
    r=np.random.default_rng(seed)
    for i in range(int(r.integers(6,10))): q=1-abs(i-4)/6.; K.box(x+(i-4)*9*s+r.uniform(-3,3)*s,y+r.uniform(-9,9)*s,z+r.uniform(-1.5,1.5)*s,r.uniform(13,20)*s,r.uniform(12,20)*s,(5+13*q*r.uniform(.6,1.))*s,'#FFFFFF',m='c',b=1.3*s)
# ---------------------------------------------------------------- buildings.  local frame: front wall at y=0 looks to -y
GL='#5FA8D8'
def glass(x,y,z,sx,sy,sz,f=1.,lit=None): c=shade(GL,R.uniform(.62,1.12)*f); K.box(x,y,z,sx,sy,sz,c,m='g',b=.03,a=float(R.uniform(.35,1.)*(R.random()<.62)) if lit is None else lit)
def sides(w,d): return ((0,0,0,w),(-w/2,d/2,-90,d),(w/2,d/2,90,d))
def windows(L,z,n,ww,wh,fr,sill=True,box=None,near=True,gap=None):
    g=L/n
    for i in range(n):
        x=-L/2+g*(i+.5); glass(x,-.02,z,ww,.25,wh)
        if near:
            for q in (-1,1): K.box(x+q*(ww/2+.12),-.12,z-.3,.4,.62,wh+.6,fr,b=.05)
            K.box(x,-.15,z+wh,ww+.8,.70,.45,fr,b=.05); K.box(x,-.2,z-.45,ww+1.1,1.0,.45,fr,b=.06); K.box(x,-.1,z,.2,.3,wh,fr,b=.03); K.box(x,-.1,z+wh*.55,ww,.3,.2,fr,b=.03)
            if box and R.random()<box:
                K.box(x,-.95,z-.85,ww+.2,1.0,.8,'#8A5A34'); [K.box(x+q*ww*.2,-.95,z-.1,.6,.6,.5,pick('#FF3B5C','#FFD23F','#FF7AC0','#FFFFFF'),b=.1) for q in (-2,-1,0,1,2)]
        else: K.box(x,-.10,z-.35,ww+.5,.5,.35,fr,b=.04)
def roof(w,d,H,wall,trim,near=True,n=None,studs=False):
    for a,b,c,e in ((0,.4,w+.8,1.0),(0,d-.4,w+.8,1.0)): K.box(a,b,H-.3,c,e,2.2,trim,b=.14)
    for q in (-1,1): K.box(q*(w/2-.14),d/2,H-.26,1.0,d-.8,2.1,trim,b=.14)
    K.box(0,d/2,H-.05,w-1.2,d-1.2,.25,shade(wall,.55))
    if studs or STUD: K.box(0,d/2,H-.02,w-1.3,d-1.3,.26,shade(wall,.72)); K.studs(-w/2+1.4,1.4,w/2-1.4,d-1.4,H+.2,shade(wall,.72),step=3.,r=.9,h=.5)
    for _ in range(n if n is not None else 1+int(w*d/420)):
        x,y=R.uniform(-w/2+5,w/2-5),R.uniform(5,max(5.1,d-5)); t=R.random()
        if t<.5: K.box(x,y,H+.2,5,4,3,'#C6CCD4'); K.cyl(x,y,H+3.2,1.3,.3,'#4A525C',n=16); [K.box(x,y-2.03,H+.7+.5*i,4,.1,.2,'#7D858F') for i in range(4)]
        elif t<.72: [K.box(x+a*1.6,y+b*1.6,H,.35,.35,4.4,'#5B3A22') for a in (-1,1) for b in (-1,1)]; K.cyl(x,y,H+4.2,2.7,5,'#A8683A',n=20); K.cyl(x,y,H+9.2,2.95,1.9,'#5B3A22',r2=.3,n=20); [K.cyl(x,y,H+q,2.76,.25,'#3A2A1E',n=20) for q in (5.2,7.8)]
        else: K.cyl(x,y,H,.75,3.0,'#AEB6C0',n=12); K.box(x,y-.5,H+2.6,1.5,2.2,1.5,'#AEB6C0')
def shop(w,d,fl,wall,trim,name,aw=('#E8302A','#FFFFFF'),sb='#22314A',sc='#FFFFFF',gh=13.,fh=10.5,box=.35,top=None,side=True,ssize=4.7,nw=None,neon=True,rn=None):
    H=gh+fl*fh; K.box(0,d/2,0,w,d,H,wall,b=.2); K.box(0,d/2,0,w+.7,d+.7,1.5,shade(trim,.45),b=.12)
    for q in (-1,1): K.box(q*(w/2-.7),-.05,0,1.9,.9,H,trim,b=.14)
    n=max(3,int(round((w-5)/6))|1); g=(w-5)/n                                              # shop window, door in the middle
    for i in range(n):
        x=-(w-5)/2+g*(i+.5)
        if i==n//2:
            K.box(x,-.15,0,g+.2,.8,9.0,shade(trim,.7)); glass(x-g*.21,-.42,.7,g*.36,.4,7.4,lit=.9); glass(x+g*.21,-.42,.7,g*.36,.4,7.4,lit=.9); [K.box(x+q*.35,-.8,3.2,.16,.3,1.8,'#FFD23F',m='m') for q in (-1,1)]; K.box(x,-1.3,0,g,2.4,.22,'#7D3B34')
        else: glass(x,-.12,1.7,g-.5,.4,6.9,lit=.95); K.box(x-g/2,-.2,1.2,.5,.7,7.6,trim); K.box(x+g/2,-.2,1.2,.5,.7,7.6,trim); K.box(x,-.3,1.2,g,1.0,.6,trim); K.box(x+R.uniform(-.8,.8),-.36,1.75,g*.5,.12,R.uniform(1.6,3.4),pick('#FF7A1A','#FFD23F','#46D160','#FF5DA2','#7C5CFF','#33C1FF'),b=.02)
    if aw:
        m=int(round((w-2)/2.1)); s=(w-2)/m
        for i in range(m): x=-(w-2)/2+s*(i+.5); K.box(x,-2.5,7.9,s+.01,5.4,.3,aw[i%2],b=.04,pitch=22); K.box(x,-5.0,6.25,s+.01,.22,1.05,aw[i%2],b=.06)
    K.box(0,-.75,9.6,w-2.2,1.2,3.6,sb,b=.2); K.text(name,0,-1.4,11.35,ssize,sc,m='n' if neon else 'p',w=w-5,d=.3)
    if side:
        for sx,yy in ((-1,-90),(1,90)):
            with K.push(sx*w/2,d/2,0,yy): windows(d-4,2.4,max(2,int(d/9)),4.2,5.6,trim)
    for f in range(fl):
        z=gh+f*fh; K.box(0,d/2,z-.35,w+.9,d+.9,.8,trim,b=.12)
        for x,y,yy,L in sides(w,d):
            with K.push(x,y,0,yy): windows(L-5,z+2.6,nw or max(2,int((L-4)/7.5)),3.9,5.6,trim,box=box)
    roof(w,d,H,wall,trim,n=rn); return H
def tower(w,d,H,c1,c2,style=0,near=False,fh=8.):
    n=int(H/fh); H=n*fh
    if style==0:                                                                             # glass tower with coloured floor bands
        K.box(0,d/2,0,w-1.2,d-1.2,H,shade(GL,.35)); K.box(0,d/2,0,w+.8,d+.8,12,c1)
        for x,y,yy,L in sides(w,d):
            with K.push(x,y,0,yy):
                m=max(3,int(L/6.5)); g=L/m
                for i in range(m):
                    for f in range(1 if H<60 else 1,n): glass(-L/2+g*(i+.5),.2,f*fh+1.6,g-.7,.6,fh-1.9)
                    glass(-L/2+g*(i+.5),-.45,1.5,g-1.4,.3,8.,lit=.9)
                for i in range(m+1): K.box(-L/2+g*i,-.05,8,.75,.9,H-8,c2,b=.08)
        for f in range(1,n+1): K.box(0,d/2,f*fh-.4,w+.5,d+.5,1.7,c1,b=.1)
    elif style==1:                                                                           # solid walls, window grid
        K.box(0,d/2,0,w,d,H,c1,b=.25)
        for x,y,yy,L in sides(w,d):
            with K.push(x,y,0,yy):
                m=max(3,int(L/6.6))
                for f in range(1,n): windows(L-3,f*fh+2.2,m,3.5,4.2,c2,near=near)
                for i in range(m): glass(-L/2+L/m*(i+.5),-.2,1.2,L/m-1.4,.5,6.,lit=.9)
                K.box(0,-.2,7.6,L+.6,1.0,1.0,c2)
        for q in (-1,1): K.box(q*(w/2-.4),0,0,1.7,1.0,H,c2); K.box(q*(w/2),d-.4,0,1.,1.7,H,c2)
    else:                                                                                    # stepped tower
        z=0; ww,dd=w,d; o=0
        for q,h in enumerate((.48,.30,.22)):
            k=max(2,int(n*h)); hh=k*fh
            with K.push(0,o,z):
                K.box(0,dd/2,0,ww,dd,hh,c1,b=.25)
                for x,y,yy,L in sides(ww,dd):
                    with K.push(x,y,0,yy):
                        m=max(2,int(L/5.6)); g=(L-2)/m
                        for i in range(m): [glass(-L/2+1+g*(i+.5),-.0,f*fh+1.4,g-1.7,.3,fh-1.9) for f in range(k)]
                        for i in range(m+1): K.box(-L/2+1+g*i,-.3,0,1.0,1.0,hh+1,c2,b=.1)
                K.box(0,dd/2,hh-.4,ww+1.2,dd+1.2,1.5,c2)
            z+=hh; ww*=.74; o+=dd*.13; dd*=.74
        K.box(0,o+dd/2,z+.8,ww*.5,dd*.5,6,c2); K.cyl(0,o+dd/2,z+6,1.6,22,c2,r2=.15,n=10,b=.05); K.ball(0,o+dd/2,z+28,.9,'#FF2B2B',m='n',a=1.); return z
    roof(w,d,H,c1,c2,n=3)
    t=R.random()
    if t<.3: K.cyl(0,d/2,H,.5,24,'#E9ECF0',r2=.15,n=8,b=.02); [K.cyl(0,d/2,H+q,.62,2.6,'#E8302A',n=8) for q in (4,12,20)]; K.ball(0,d/2,H+24,.8,'#FF2B2B',m='n',a=1.)
    elif t<.5: K.cyl(0,d/2,H+.4,min(w,d)*.40,1.6,'#5A626D',n=36); K.ring(0,d/2,H+2.05,min(w,d)*.33,.25,'#FFD23F',axis='z'); K.text('H',0,d/2,H+2.02,11,'#FFFFFF',d=.05,flat=True)
    return H
