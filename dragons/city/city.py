"""lays out the whole city"""
import math, numpy as np
import parts as P; from parts import *
R=P.R; Hf=65; PR=170                                                                          # half block, block spacing (roads are 40 wide)
def bc(i): return (i-.5)*PR if i>0 else (i+.5)*PR                                              # i=..-2,-1,1,2..
def slabs(cx,cy,w=10,near=True):
    K.box(cx,cy,-.2,2*Hf,2*Hf,.95,'#EEF1F5',b=.1); K.box(cx,cy,-.2,2*Hf-1.6,2*Hf-1.6,1.0,'#AEB5BF',b=.05)
    if near:
        t=5.
        for a in range(26):
            for r in range(2):
                p=-Hf+.8+t*.5+a*(2*Hf-1.6)/26; q=-Hf+.8+t*.5+r*t
                for X,Y in ((p,q),(p,-q),(q,p),(-q,p)):
                    if (X,Y)==(q,p) and abs(p)>Hf-w: continue
                    if (X,Y)==(-q,p) and abs(p)>Hf-w: continue
                    K.box(cx+X,cy+Y,.72,4.72,4.72,.14,shade('#C7CDD6',R.uniform(.93,1.07)),b=.05)
def roads():
    K.box(0,900,-1.2,4200,4200,1.2,'#5B626E',m='a',b=0)
    for i in range(-2,4):
        for j in range(-1,5):
            X,Y=i*PR,j*PR; near=abs(i)<2 and j<2
            for s in (-1,1):
                for k in range(9 if near else 5): st=40/(9 if near else 5); q=-20+st*(k+.5); K.box(X+q,Y+s*26,-.02,st*.5,8,.07,'#F7F8FA',b=0); K.box(X+s*26,Y+q,-.02,8,st*.5,.07,'#F7F8FA',b=0)
                K.box(X-s*10,Y+s*32.5,-.02,19,1.4,.07,'#F7F8FA',b=0); K.box(X+s*32.5,Y+s*10,-.02,1.4,19,.07,'#F7F8FA',b=0)
                for k in range(8): K.box(X+s*10,Y+40+k*13,-.02,.55,6.5,.07,'#F7F8FA',b=0); K.box(X+40+k*13,Y+s*10,-.02,6.5,.55,.07,'#F7F8FA',b=0)
            for d in (-.6,.6): K.box(X+d,Y+85,-.02,.5,102,.07,'#FFC21F',b=0); K.box(X+85,Y+d,-.02,102,.5,.07,'#FFC21F',b=0)
            if near: K.cyl(X+5,Y+48,-.01,1.6,.08,'#3E444E',n=24,b=.02); K.cyl(X-9,Y-5,-.01,1.6,.08,'#3E444E',n=24,b=.02)
    for s,X,Y,yw in ((1,14,-42,0),(1,6,-42,0)): K.box(X,Y,-.02,.8,6,.08,'#F7F8FA',b=0); [K.box(X+q*.85,Y+2.6,-.02,.8,3.2,.08,'#F7F8FA',b=0,yaw=q*40) for q in (-1,1)]
def burger(x,y,z,s=1.):
    with K.push(x,y,z,0,s): K.box(0,0,-1,1.2,1.2,2,'#5A626D'); K.cyl(0,0,1,4.6,1.7,'#E9A24A',n=32,b=.6); K.cyl(0,0,2.6,4.9,.7,'#4CC24A',n=14,b=.2); K.cyl(0,0,3.2,4.7,1.5,'#6B3A20',n=32,b=.5); K.box(0,0,4.6,7.6,7.6,.35,'#FFC91F',yaw=45); K.cyl(0,0,4.95,4.6,.7,'#F0412F',n=28,b=.25); K.ball(0,0,5.6,4.8,'#EDA84E',half=True,sq=(1,1,.72),n=36); [K.ball(3.3*math.cos(a)*r,3.3*math.sin(a)*r,5.6+3.46*math.sqrt(max(0,1-(3.3*r/4.8)**2)),.24,'#FFF3D0',sq=(1.5,1,.7),n=8) for a,r in zip(np.arange(26)*2.4,np.sqrt(np.linspace(.04,1,26)))]
def donut(x,y,z,yaw,s=1.):
    with K.push(x,y,z,yaw,s):
        K.box(0,0,-1.5,1.4,1.4,2.5,'#5A626D'); K.ring(0,0,6.4,4.0,2.1,'#E0A050',n=48,k=20); K.ring(0,-.42,6.4,4.0,2.02,'#FF7AC0',n=48,k=20); r=np.random.default_rng(3)
        for i in range(46): a=r.uniform(0,2*math.pi); q=r.uniform(2.8,5.2); K.box(q*math.cos(a),-.42-math.sqrt(max(.1,2.02**2-(q-4)**2))-.02,6.4+q*math.sin(a),.85,.24,.24,['#FFFFFF','#FFD23F','#33C1FF','#46D160','#8E4DFF'][i%5],roll=r.uniform(0,180),b=.08)
def bank(w=36,d=34):
    c,t='#F3EBDD','#D9CDB6'
    K.box(0,d/2+3,0,w,d-3,27,c,b=.2); [K.box(0,2.6+i*.55-1.2,0+i*.75,w-2-i*1.2,8-i*1.1,.76,t) for i in range(4)]; K.box(0,2.8,22.5,w+.6,7,4.4,c,b=.2); K.box(0,2.8,26.8,w+1.8,8.2,1.1,t,b=.15)
    for i in range(7): s=1-i/7; K.box(0,3.0,27.8+i*1.05,(w-1)*s,5.6,1.08,c,b=.08)
    for x in (-14.6,-8.4,8.4,14.6): K.cyl(x,.9,3.0,1.45,19,c,n=22,b=.1); K.box(x,.9,21.4,3.8,3.6,1.2,t); K.box(x,.9,3.0,3.8,3.6,.9,t)
    K.box(0,4.2,3,9.6,.8,13,'#7B5B3A'); [glass(q,3.75,3.4,3.9,.3,11.4,lit=.9) for q in (-2.2,2.2)]; [K.box(q,3.4,8,.25,.5,3,'#FFC91F') for q in (-.5,.5)]; [glass(q,4.3,6.5,4,.5,10,lit=.9) for q in (-11.5,11.5)]
    K.text('BANK',0,-.85,24.7,4.8,'#1746A2',d=.4); K.cyl(0,.05,30.6,2.2,.6,'#FFC91F',axis='y',n=30); K.text('$',0,-.40,30.6,3.6,'#8A5200',d=.2,font='Fredoka-Bold')
    roof(w,d+3,27,c,t,n=2)
def police(w=38,d=34):
    H=shop(w,d,1,'#F4F7FB','#2F6BFF','POLICE',aw=None,sb='#1746A2',box=0,ssize=4.7,nw=2); K.box(0,-3.4,8.6,14,7,.8,'#2F6BFF'); [K.box(q,-6.2,0,.9,.9,8.8,'#F4F7FB') for q in (-6,6)]
    for q,c in ((-1.8,'#FF1F2E'),(1.8,'#1F5BFF')): K.cyl(q,4,H+1.8,1.2,2.4,c,m='n',a=1.,n=20)
    K.box(0,4,H+1.0,8,3.6,1,'#22314A'); K.cyl(0,-.45,18.6,3.0,.5,'#FFC91F',axis='y',n=6); K.cyl(0,-.75,18.6,2.0,.4,'#1746A2',axis='y',n=24)
def hotel(w=36,d=36):
    H=shop(w,d,7,'#FF8FA8','#FFF6EC','GRAND HOTEL',aw=('#8E2B52','#FFD23F'),sb='#8E2B52',sc='#FFE27A',box=.5,gh=14,ssize=3.6)
    with K.push(-w/2-4.6,3,0):
        K.box(0,0,27,8.4,2.6,51,'#8E2B52',b=.3); [K.box(0,0,z,9.2,3.3,.9,'#FFD23F') for z in (26.4,77.8)]; [K.box(q*4.3,0,27.2,.5,3.0,50.6,'#FFE9A0',m='n',a=.2) for q in (-1,1)]
        for i,c in enumerate('HOTEL'): K.text(c,0,-1.45,72.3-i*9.8,8.6,'#FFE27A',m='n',d=.4)
def arcade(w=32,d=32):
    H=shop(w,d,1,'#7C3CFF','#FFFFFF','ARCADE',aw=('#22E0FF','#7C3CFF'),sb='#1B1038',sc='#22E0FF',box=0,ssize=4.8,rn=0)
    for z,c in ((14.2,'#FF3BD4'),(23.2,'#22E0FF')): K.box(0,-.5,z,w+.8,.4,.4,c,m='n',a=.4)
    with K.push(0,3.5,H+1.6):                                                                # a giant game pad on the roof
        K.box(0,0,0,1.2,1.2,3,'#5A626D'); K.box(0,0,2.6,16,3.4,8,'#F4F6FA',b=1.3); [K.box(q*6.6,.05,1.0,5,3.2,6.4,'#F4F6FA',b=1.2,roll=q*-14) for q in (-1,1)]; K.box(-4.6,-1.75,6.0,4.4,.6,1.4,'#23262C'); K.box(-4.6,-1.80,4.5,1.4,.6,4.4,'#23262C')
        for a,b,c in ((0,1,'#FFC91F'),(1,0,'#FF3B4E'),(0,-1,'#46D160'),(-1,0,'#33C1FF')): K.cyl(4.6+a*1.65,-1.85,6.7+b*1.65,.82,.7,c,axis='y',n=18,m='n')
def cinema(w=38,d=36):
    H=shop(w,d,1,'#D9302A','#FFE9B8','',aw=None,sb='#D9302A',box=0); K.box(0,-3.6,9.4,w-3,8,4.6,'#FFF6E0',b=.3); K.box(0,-3.6,9.1,w-2.4,8.6,.5,'#FFC91F'); K.box(0,-3.6,13.9,w-2.4,8.6,.5,'#FFC91F'); K.text('NOW SHOWING',0,-7.75,12.6,1.7,'#D9302A',d=.1); K.text('BLOCK WARS 3',0,-7.75,10.7,2.2,'#17181C',d=.1)
    for i in range(18): K.ball(-w/2+2+i*(w-4)/17,-7.95,14.15,.36,'#FFE9A0',m='n',a=.8,n=10); K.ball(-w/2+2+i*(w-4)/17,-7.95,9.35,.36,'#FFE9A0',m='n',a=.8,n=10)
    K.box(0,-1.2,15.6,26,2,10,'#8C1512',b=.4); K.text('CINEMA',0,-2.35,20.8,6.6,'#FFE27A',m='n',d=.4,w=23); [K.box(q*15,-1.4,12+i*3.2,1.4,2,2.4,('#FFC91F','#FF7A1A')[i%2]) for q in (-1,1) for i in range(5)]
def billboard(x,y,z,yaw,w,h,t1,t2,c1,c2,c3):
    with K.push(x,y,z,yaw): [K.box(q,1.5,0,.8,.8,6,'#4A525C') for q in (-w*.36,0,w*.36)]; K.box(0,0,5,w+1.4,1.6,h+1.4,'#2B3440',b=.2); K.box(0,-.85,5.7,w,.3,h,c1); K.text(t1,0,-1.1,5.7+h*.66,h*.40,c2,w=w*.9,d=.2,m='n'); K.text(t2,0,-1.1,5.7+h*.25,h*.24,c3,w=w*.9,d=.2)
def fountain(x,y):
    K.cyl(x,y,.8,12,2.2,'#E6E9EE',n=40,b=.3); K.cyl(x,y,2.4,10.9,.68,'#39B9F2',m='w',n=40,b=.02); K.cyl(x,y,.8,2.0,6.5,'#E6E9EE',n=20); K.cyl(x,y,6.6,5.2,1.3,'#E6E9EE',n=32,b=.3); K.cyl(x,y,7.6,4.6,.4,'#39B9F2',m='w',n=32,b=.02); K.cyl(x,y,7,1.0,4,'#E6E9EE',n=16); K.ball(x,y,12.1,1.7,'#FFC91F')
    for i in range(14):
        a=i*2*math.pi/14
        for k in range(7): t=k/6; rr=1.6+7.2*t; K.box(x+rr*math.cos(a),y+rr*math.sin(a),11.4+3.4*t-12*t*t,.52,.52,.62,'#BFEBFF',m='w',b=.12,yaw=math.degrees(a),pitch=t*40)
def park(cx,cy):
    slabs(cx,cy); g='#5CC95B'; K.box(cx,cy,.5,108,108,.7,g,b=.2)
    pth=lambda X,Y:(np.abs(X-cx)<7.4)|(np.abs(Y-cy)<7.4)|((np.abs(X-cx)<24)&(np.abs(Y-cy)<24))|(np.hypot(X-cx-36,Y-cy+37)<0)
    K.studs(cx-54,cy-54,cx+54,cy+54,1.2,g,step=2.,r=.6,h=.34,n=12,skip=pth)
    for X,Y,w,d,q in ((0,0,46,46,.80),(0,0,13,110,.77),(0,0,110,13,.74)): K.box(cx+X,cy+Y,.5,w+1.2,d+1.2,q,'#F2E6CC',b=.08)
    for i in range(-9,9):
        for j in range(-9,9):
            X,Y=(i+.5)*6.1,(j+.5)*6.1
            if (abs(X)<22 and abs(Y)<22) or abs(X)<6 or abs(Y)<6: K.box(cx+X,cy+Y,.9,5.8,5.8,.5,shade('#E8D3A8',R.uniform(.9,1.08)),b=.08)
    fountain(cx,cy)
    for a,b,y in ((-18,-14,90),(-18,14,90),(18,14,-90),(-14,18,0),(14,18,0)): bench(cx+a,cy+b,y,z=1.35)
    for a,b in ((-20,20),(20,20),(-20,-20)): flowers(cx+a,cy+b,6,6,z=1.35,n=26)
def main():
    roads()
    for i in range(-4,6):
        for j in (-2,-1,1,2,3,4,5):
            if i==0: continue
            if (i,j)==(-1,-1): continue
            slabs(bc(i),bc(j),near=abs(i)<3 and j in(-1,1))
    park(-85,-85)
    # ---- main row, facing the park and the crossing
    for x,f in ((-125,bank),(-51,police),(50,hotel),(121,cinema)):
        with K.push(x,33,.8): f()
    with K.push(-88.5,33,.8): H=shop(31,32,1,'#FFC0DC','#FFFFFF','DONUTS',aw=('#FF5DA2','#FFFFFF'),sb='#7A3B1E',sc='#FFD9EC',ssize=4.6,rn=0); donut(0,5,H+1.6,0,1.15)
    with K.push(85.5,33,.8): arcade()
    # ---- shops down the avenue on the right
    for y,w,fl,a,b,t,sb,aw in ((-87,34,2,'#FF9F5A','#FFF3DC','PIZZA','#D9302A',('#2E9E5B','#FFFFFF')),(-51,35,1,'#FFD23F','#E8302A','BURGERS','#B51F1A',('#E8302A','#FFD23F')),(-122,33,3,'#5CC8FF','#FFFFFF','TOYS','#7C3CFF',('#FF5DA2','#FFFFFF')),(-158,34,2,'#8BE0A4','#FFFFFF','BOOKS','#1F6B4A',('#1F6B4A','#FFFFFF'))):
        with K.push(33,y,.8,-90):
            H=shop(w,32,fl,a,b,t,sb=sb,aw=aw,rn=0 if t in('BURGERS','TOYS') else None)
            if t=='BURGERS': burger(-3,6.3,H+1.6,1.5)
            if t=='TOYS': [K.box(q*7,7,H+1.4+(3 if q==0 else 0),6.4,6.4,6.4,c,b=.5,yaw=q*14) for q,c in ((-1,'#FF3B4E'),(1,'#FFC91F'))]; K.box(0,7,H+7.8,6.4,6.4,6.4,'#46D160',b=.5,yaw=20); [K.text(c,q*7,3.4,H+zz,5,'#FFFFFF',d=.3,yaw=q*14) for c,q,zz in (('A',-1,4.6),('B',1,4.6))]
    # ---- mid-rise homes and offices behind the shops
    pal=[('#F2F4F8','#2F6BFF'),('#FFD9A0','#FFFFFF'),('#FF9E7A','#FFF3DC'),('#B7E3FF','#FFFFFF'),('#CDB8FF','#FFFFFF'),('#A6E8C0','#FFFFFF'),('#FFE27A','#FFFFFF'),('#F7A8C4','#FFFFFF'),('#2F6BFF','#FFFFFF'),('#22314A','#33C1FF'),('#E9ECF2','#FF7A1A'),('#8E9BB0','#F4F6FA')]
    k=0
    for x,y,w,d,H,s in ((-126,92,40,44,64,1),(-82,96,38,44,92,0),(-42,94,34,46,70,1),(52,98,38,44,118,0),(98,96,40,44,84,2),(136,94,28,40,66,1),(95,-60,40,40,74,1),(96,-112,42,44,92,0),(128,-60,22,40,52,1)):
        with K.push(x,y,.8): tower(w,d,H,*pal[(k*5+3)%12],style=s,near=y<95 or x>0 and y<100); k+=1
    for i in (-3,-2,2,3,4):
        for a in (-1,0,1):
            c=pal[(k*7)%12]; k+=1
            with K.push(bc(i)+a*41,33,.8): shop(39,34,int(R.integers(1,5)),c[0],c[1],pick('MARKET','CAFE','GYM','BAKERY','PETS','MUSIC','FLOWERS','BIKES'),aw=(c[1] if c[1]!='#FFFFFF' else '#E8302A','#FFFFFF'),sb=pick('#22314A','#8E2B52','#1746A2','#1F6B4A'),box=.2)
            with K.push(bc(i)+a*41,94,.8): tower(38,44,float(R.uniform(50,100)),*pal[(k*5)%12],style=int(R.integers(0,2)))
    for j in (2,3,4,5):
        for i in range(-4,6):
            if i==0: continue
            for a in (-1,1):
                for b in (-1,1):
                    if (abs(i)==1 and ((j==2 and b==-1) or (j==3 and b==-1))): continue
                    x,y=bc(i)+a*31,bc(j)+b*31-26; q=math.exp(-((x-70)/250)**2-((y-470)/260)**2); H=R.uniform(48,86)+q*R.uniform(50,150); k+=1
                    with K.push(x,y,.8): tower(R.uniform(42,52),R.uniform(42,52),float(H),*pal[(k*7+int(R.integers(3)))%12],style=int(R.choice([0,0,1,2])))
    # ---- landmark towers downtown
    for x,y,w,d,H,q,st in ((-52,232,50,50,152,('#FFF3DC','#FFC91F'),2),(-126,246,50,48,128,('#2F6BFF','#FFFFFF'),0),(56,236,44,46,164,('#22314A','#33C1FF'),0),(124,250,50,50,132,('#FF8A6A','#FFF3DC'),1),(-104,420,54,54,214,('#8E4DFF','#FFFFFF'),0),(118,410,52,52,188,('#F2F4F8','#1FC7B0'),2)):
        with K.push(x,y,.8): tower(w,d,H,*q,style=st)
    # ---- hills far away
    r=np.random.default_rng(5)
    for n in range(70):
        x=-2000+n*62+r.uniform(-20,20); y=r.uniform(1250,1750); h=r.uniform(70,230)
        for q in range(4): K.box(x,y,h*q/4-2,r.uniform(190,260)*(1-q*.22),180*(1-q*.2),h/4+2,shade('#5CB85C',.8+.1*q) if h<185 or q<3 else '#FFFFFF',b=3)
    billboard(-126,96,65.5,0,34,15,'BLOCK CITY','BUILD IT. LIVE IT.','#1746A2','#FFE27A','#FFFFFF'); billboard(98,-38,75.5,-90,30,14,'SUPER SODA','NOW 200% FIZZIER','#E8302A','#FFFFFF','#FFE27A')
    # ---- street furniture
    for y in (-134,-92,-50,46,100): lamp(23,y,-90)
    for y in (46,100): lamp(-23,y,90)
    for x in (-140,-98,-56,56,98,140,190,-190): lamp(x,23.5,0); lamp(x,-23.5,180)
    signal(-22.5,-22.5,0,go=False) if 0 else None
    signal(22.5,22.5,180); signal(-22.5,-22.5,0); signal(-22.5,22.5,-90,go=True)
    for x,y in ((-104,24.5),(-68,24.5),(66,24.5),(104,24.5),(24.5,-68),(24.5,-104),(-150,24.5),(150,24.5)): K.box(x,y,.7,4.4,4.4,.3,'#7A4E2D'); tree(x,y,.72,kind='cube')
    for x,y,s,kd in ((-137,-40,1.15,'cube'),(-122,-64,1.0,'pine'),(-139,-98,1.2,'round'),(-116,-116,1.1,'pine'),(-107,-37,.9,'pine'),(-77,-36,.8,'cube'),(-134,-134,1.2,'cube')): tree(x,y,s,kind=kd,z=1.2)
    for x,y in ((-27,29),(27,-28.5),(70,28)): hydrant(x,y)
    for x,y in ((-29,-28),(-71,28.5),(29,30),(28.5,-70)): bin_(x,y)
    for x,y,c in ((-99,24.6,'#FF5DA2'),(-78,24.6,'#FF5DA2'),(25.6,-80,'#E8302A'),(25.6,-94,'#E8302A'),(25.6,-44,'#2E9E5B'),(25.6,-58,'#2E9E5B')): table(x,y,c)
    # hot dog cart in the park
    with K.push(-37,-47,1.2,6): K.box(0,0,1.6,7,3.8,3.4,'#E8302A',b=.3); K.box(0,0,4.9,7.6,4.4,.4,'#FFFFFF'); [K.cyl(q,-2.0,1.5,1.5,.5,'#2B3440',axis='y',n=20) for q in (-2.2,2.2)]; K.cyl(0,.6,5,.18,6.2,'#F3F4F6',n=8); [K.box(2.4*math.cos(math.radians(a)),.6+2.4*math.sin(math.radians(a)),10.1,4.6,3.8,.25,('#FFC91F','#E8302A')[i%2],yaw=a,roll=17) for i,a in enumerate(range(0,360,45))]; K.text('HOT DOGS',0,-1.95,3.4,1.35,'#FFE27A',d=.08); K.box(-1.6,-.4,5.3,3.0,.9,.7,'#EDA84E',b=.3); K.box(-1.6,-.4,5.7,3.5,.5,.5,'#C7402B',b=.22)
    # ---- traffic: the cross street is moving, the avenue waits
    car(-6,38.5,0,'#33C1FF'); car(-15,38.5,0,'#FFC91F','taxi'); car(-6,62,0,'#FF8A1F'); bus(-15,72,0,'#E8302A'); car(-6,88,0,'#F4F6FA'); car(-6,112,0,'#46D160','sport'); car(-15,108,0,'#8E4DFF')
    car(6,-40,180,'#FF3B4E','sport'); car(15,-41,180,'#F4F6FA','police'); van(6,-66,180); car(15,-68,180,'#46D160'); car(6,-92,180,'#FFC91F','taxi'); car(15,-98,180,'#2F6BFF')
    car(-4,-6,90,'#FFC91F','taxi'); car(-46,-15.2,90,'#8E4DFF'); bus(-150,-6,90,'#2F6BFF','AIRPORT EXPRESS'); car(-88,-6,90,'#FFFFFF'); car(58,-6,90,'#FF7AC0'); car(96,-15,90,'#F4F6FA'); car(14,6,-90,'#46D160'); firetruck(68,15,-90); car(108,6,-90,'#33C1FF','sport'); car(-52,15,-90,'#FF3B4E'); van(-112,6,-90,'#FFFFFF','#2F6BFF','box'); car(-150,15,-90,'#FFC91F','taxi'); car(-112,-15,90,'#46D160','sport')
    for n in range(46): i=int(R.integers(-3,5)); v=R.random()<.5; q=R.uniform(180,760); car(*((i*PR+pick(6,15),q,180) if v else (i*PR-pick(6,15),q,0)),pick('#FF3B4E','#33C1FF','#FFC91F','#F4F6FA','#46D160','#8E4DFF','#FF8A1F'))
    # ---- people
    c=['#FF3B4E','#33C1FF','#46D160','#FFC91F','#2B5FD9','#FF7AC0','#8E4DFF','#FF8A1F','#FFFFFF','#22314A','#1FC7B0']; pn=['#2B3A67','#3B6FD4','#23262C','#5B3FA8','#7A4E2D','#1F6B4A','#E9ECF2','#12305F']; hs=['#3A2417','#17181C','#E8B23A','#8A3B1C','#D9562B','#6B6F78']
    def crowd(x,y,yaw,**k): person(x,y,yaw,k.pop('s',pick(*c)),k.pop('p',pick(*pn)),hair=k.pop('hair',pick(*hs)),style=k.pop('style',pick('short','long','spiky','cap','tail','band','short')),ph=R.uniform(.6,1.2),**k)
    G=1.4
    # friends posing in front
    F=(('#FF3B4E','#2B3A67','spiky','#3A2417','up',None,'#F2C79B'),('#33C1FF','#FFFFFF','tail','#E8B23A','wave',None,'#F6D7B4'),('#8E4DFF','#23262C','crown','#000000','hold','balloon','#FFD23F'),('#46D160','#7A4E2D','cap','#E8302A','stand','ice','#A86B43'),('#FF7AC0','#5B3FA8','long','#17181C','wave',None,'#E0A374'))
    for (sh,pa,st,ha,po,it,sk),(x,y,yw) in zip(F,((-60.5,-76,22),(-53.5,-78.5,10),(-67.5,-80,26),(-46.5,-77,2),(-40,-73.5,-8))): person(x,y,yw,sh,pa,sk,hair=ha,style=st,pose=po,item=it,z=1.2)
    dog(-50,-82,24,z=1.2)
    crowd(-43.5,-40.5,184,s='#FFFFFF',p='#22314A',style='cap',hair='#E8302A',pose='stand',z=1.2) if 0 else crowd(-39,-42,0,s='#FFFFFF',p='#22314A',style='cap',hair='#E8302A',pose='stand',z=1.2); crowd(-31.5,-52,150,pose='point',z=1.2); crowd(-43,-54,-165,pose='stand',item='pack',z=1.2)
    crowd(-78,-70,30,s='#FF8A1F',p='#22314A',style='band',z=G); crowd(-83,-58,15,z=G); crowd(-88,-48,-10,z=G); crowd(-103,-73,90,pose='sit',item='phone',z=G); crowd(-99,-67,0,pose='sit',z=G); crowd(-112,-85,80,z=G); crowd(-84,-34,20,z=G,item='bag')
    with K.push(-60,-37,1.2): K.box(0,0,0,20,2.2,1.4,'#AEB5BF'); K.box(0,0,1.2,18.6,1.5,5.0,'#1F6B4A',b=.3); K.text('CITY PARK',0,-.78,3.85,3.3,'#FFFFFF',d=.2,w=16.5)
    flowers(-60,-40.6,18,3.6,z=1.2,n=44); flowers(-33.4,-36.5,4,10,z=1.2,n=26)
    for x,y,yw in ((-26,-5,180),(-24.5,3,175),(-28,9,0),(-26.5,-13,5),(26,-9,0),(27.5,2,180),(24.5,12,170)): crowd(x,y,yw,z=.0)
    crowd(-24,-27,45,pose='stand'); crowd(-28,-24,100,item='phone',pose='hold'); crowd(27,-25,200); crowd(-27,26,20,pose='wave'); crowd(-30,27.5,80); crowd(30,26.5,-30,item='bag'); person(-46,27,15,'#2B5FD9','#12305F',style='police',pose='stand'); person(-54,26.5,-30,'#2B5FD9','#12305F',style='police',pose='point')
    person(-27,-66,6,'#1FC7B0','#E9ECF2',style='long',hair='#8A3B1C',item='bag',skin='#E0A374'); person(-25,-80,-10,'#FFC91F','#3B6FD4',style='short',hair='#17181C',item='phone',pose='hold',skin='#7A4A2E')
    for x in (-132,-120,-112,-93,-84,-62,-40,44,52,62,76,84,92,112,122,130): crowd(x+R.uniform(-2,2),R.uniform(22.5,30),pick(60,-60,40,-30,0,20,-15,150))
    for y in (-126,-116,-108,-98,-88,-74,-64,-52,-38): crowd(R.uniform(22,30),y+R.uniform(-2,2),pick(0,0,10,-12,8,170,-40))
    for y in (-50,-36): crowd(R.uniform(-29,-22),y,pick(0,10,-8,175))
    # ---- sky
    heli(20,120,104,-62)
    for n,(x,y,z,s) in enumerate(((-420,900,330,2.3),(-150,1000,372,2.2),(330,900,372,2.4),(30,1200,420,1.7),(700,1000,300,2.4),(-760,1000,290,2.5),(130,1300,300,2.0),(-250,700,255,1.3),(520,760,250,1.3))): cloud(x,y,z,s,n+11)
    return K
