"""the same city seen from the sky: fills the blocks that street level never shows"""
import sys,time,math; sys.path.insert(0,'.'); import numpy as np, parts as P; P.STUD=True; import city, stage; from city import *; R=P.R
_z=[0]
def up_(): _z[0]=(_z[0]+1)%24; return _z[0]*.006                                          # crossing lines never share a surface
def lawn(x,y,w,d,skip=None,c='#5CC95B'): K.box(x,y,.5,w,d,.7,c,b=.2); K.studs(x-w/2+.6,y-d/2+.6,x+w/2-.6,y+d/2-.6,1.2,c,step=3.,r=.9,h=.42,skip=skip)
def house(x,y,yaw,wall,rf,w=24,d=18):
    with K.push(x,y,1.1,yaw):
        h=11.; K.box(0,d/2,0,w,d,h,wall,b=.2); K.box(0,d/2,0,w+.7,d+.7,1.,shade(wall,.55)); s=math.degrees(math.atan2(8.,d/2+1.5)); L=math.hypot(8.,d/2+1.5)+.8
        for i in range(8): K.box(0,d/2,h+i*.95,w-.6,(d-.4)*(1-i/8.6),.98,wall,b=.04)
        for q in (-1,1): K.box(0,d/2+q*(d/4+.55),h+3.55,w+2.4,L,.9,rf,b=.15,pitch=-q*s)
        for q in (-1,1):
            for k in range(5): t=(k+.5)/5; K.box(0,d/2+q*(d/2+1.5)*t,h+8.05-8.0*t+.15,w+2.5,.5,.55,shade(rf,.72),b=.08,pitch=-q*s)
        K.box(0,d/2,h+7.7,w+2.6,1.5,.9,shade(rf,.6)); K.box(w*.28,d*.70,h+2,2.6,2.6,9,'#B5533C'); K.box(w*.28,d*.70,h+10.8,3.2,3.2,.8,'#E9ECF2')
        K.box(0,-.2,0,4.4,.6,7.6,'#FFFFFF'); K.box(0,-.45,0,3.5,.5,7.0,shade(rf,.9)); K.box(0,-1.8,-.1,6,3.2,.7,'#D9CDB6'); K.box(0,-9,-.12,4.4,12,.42,'#E8D3A8')
        for q in (-1,1): glass(q*w*.31,-.05,3.2,4.6,.4,4.6); K.box(q*w*.31,-.25,2.7,5.6,.8,.5,'#FFFFFF'); K.box(q*w*.31,-.15,7.8,5.6,.6,.5,'#FFFFFF')
def pool(x,y,w,d): K.box(x,y,.6,w+4,d+4,.9,'#F3EBDD',b=.2); K.box(x,y,1.35,w,d,.25,'#2FB4F0',m='w',b=.05); [K.box(x-w/2+3+i*4.4,y-d/2-4.2,1.2,2.4,5.4,.9,c) for i,c in enumerate(('#FF7AC0','#FFC91F','#46D160')[:max(1,int(w/6))])]; K.ring(x+w*.2,y+d*.1,1.75,1.5,.5,'#FF3B4E',axis='z',n=24,k=10)
def homes(cx,cy,k):
    W=['#FFF3DC','#FFFFFF','#FFE27A','#B7E3FF','#FFC0DC','#CDB8FF','#A6E8C0','#FFD9A0']; F=['#E8302A','#2F6BFF','#FF7A1A','#7C3CFF','#1F9E8F','#B5533C','#22314A','#D9307A']
    hs=[(-37,-24,0),(0,-24,0),(37,-24,0),(-37,24,180),(0,24,180),(37,24,180)]
    lawn(cx,cy,108,108,skip=lambda X,Y:(np.abs(Y-cy)>23)&(np.abs(Y-cy)<44)&(np.abs((X-cx+55.5)%37-18.5)<14))
    for n,(a,b,yw) in enumerate(hs):
        house(cx+a,cy+b+(0 if yw else -0)*1.,yw if yw else 0,W[(n+k)%8],F[(n*3+k)%8]) if yw==0 and False else house(cx+a,cy+b+(18 if yw else -18),yw,W[(n+k)%8],F[(n*3+k)%8])
        if n%3!=1: tree(cx+a+16.5,cy+b*2.0,.75,z=1.2)
    for a,b in ((-18,-6),(19,7),(-46,6),(47,-7)): tree(cx+a,cy+b,.95,z=1.2)
    pool(cx-34 if k%2 else cx+32,cy+0,15,8) if k%3!=2 else None; flowers(cx+(2 if k%2 else -2),cy+2,12,4,z=1.2,n=24); [K.box(cx+q*18.5,cy+p*46,1.1,.7,17,2.6,'#FFFFFF') for q in (-1,1) for p in (-1,1)]
def pitch(cx,cy):
    K.box(cx,cy,.5,112,112,.7,'#C7CDD6')
    for i in range(10): K.box(cx-45+i*10,cy,.9,10.02,66,.5,('#46B54A','#5CC95B')[i%2],b=0)
    L=lambda x,y,w,d:K.box(cx+x,cy+y,1.36,w,d,.12+up_(),'#FFFFFF',b=0)
    for q in (-1,1): L(0,q*30,92,.8); L(q*46,0,.8,60.8); L(q*34,0,.8,30); [L(q*40,p*15,12.8,.8) for p in (-1,1)]
    L(0,0,.8,60); K.ring(cx,cy,1.42,9,.38,'#FFFFFF',axis='z',n=48,k=6)
    for q in (-1,1):
        for p in (-1,1): K.box(cx+q*46.4,cy+p*6,1.3,.7,.7,6,'#FFFFFF')
        K.box(cx+q*46.4,cy,7.2,.7,12.7,.7,'#FFFFFF'); K.box(cx+q*48.6,cy,1.3,.2,12,5.6,'#E6EEF6')
        for r in range(5):
            K.box(cx,cy+q*(37+r*3.2),1.2,96,3.2,1.6+r*1.7,('#2F6BFF','#E8302A')[q>0],b=.1)
            for n in range(30):
                if R.random()<.8: X=cx-45+n*3.1; Y=cy+q*(37+r*3.2); h=2.8+r*1.7; K.box(X,Y,h,1.9,1.2,2.2,pick('#FF3B4E','#33C1FF','#FFC91F','#FFFFFF','#46D160','#8E4DFF','#FF8A1F'),b=.12); K.box(X,Y,h+2.2,1.3,1.3,1.3,pick(*SKIN),b=.25)
    for n in range(14): person(cx+R.uniform(-40,40),cy+R.uniform(-25,25),R.uniform(0,360),('#E8302A','#2F6BFF')[n%2],'#FFFFFF',style='short',z=1.35,sc=1.5)
    K.ball(cx+4,cy-3,2.2,.9,'#FFFFFF')
def court(cx,cy):
    lawn(cx,cy,108,108,skip=lambda X,Y:((np.abs(X-cx+24)<27)&(np.abs(Y-cy)<46))|((np.abs(X-cx-32)<20)&(np.abs(Y-cy+18)<24)))
    K.box(cx-24,cy,.6,52,88,.8,'#E8772E'); K.box(cx-24,cy,.9,40,76,.56,'#2F6BFF')
    L=lambda x,y,w,d:K.box(cx-24+x,cy+y,1.42,w,d,.1+up_(),'#FFFFFF',b=0)
    for q in (-1,1): L(0,q*37.6,40,.8); L(q*19.6,0,.8,76); L(0,q*22,14,.8); [L(p*7,q*30,.8,16) for p in (-1,1)]; K.box(cx-24,cy+q*41,1.3,1.2,1.2,13,'#2B3440'); K.box(cx-24,cy+q*39.6,10.5,11,.7,7,'#FFFFFF'); K.ring(cx-24,cy+q*37.4,11.6,1.7,.24,'#FF5A1F',axis='z',n=24,k=8)
    L(0,0,40,.8); K.ring(cx-24,cy,1.48,6.4,.38,'#FFFFFF',axis='z',n=40,k=6); K.ball(cx-20,cy+9,7,1.2,'#FF8A1F')
    for n in range(8): person(cx-24+R.uniform(-16,16),cy+R.uniform(-30,30),R.uniform(0,360),('#FFC91F','#8E4DFF')[n%2],'#23262C',style='band',z=1.42,sc=1.5,pose=('up' if n%3==0 else 'walk'))
    K.box(cx+32,cy-18,.7,38,44,.7,'#F2DFA8')                                                 # playground
    with K.push(cx+30,cy-16,1.3): [K.box(a*4,b*4,0,.8,.8,11,'#E8302A') for a in (-1,1) for b in (-1,1)]; K.box(0,0,6,9,9,.8,'#FFC91F'); K.box(0,0,11,11,11,1,'#2F6BFF'); K.box(0,0,12,7,7,1.4,'#2F6BFF'); K.box(0,-10.4,2.9,4.6,14,.6,'#46D160',pitch=27); [K.box(q*2.4,-10.4,3.2,.5,14,1.2,'#2E9E5B',pitch=27) for q in (-1,1)]
    with K.push(cx+38,cy+2,1.3): [K.box(q*7,0,0,.8,.8,10,'#8E4DFF') for q in (-1,1)]; K.box(0,0,9.6,15,.8,.8,'#8E4DFF'); [(K.box(q*3.4,0,2.4,3,1.6,.4,'#FF8A1F'),K.box(q*3.4,0,2.6,.12,.12,7.2,'#EEEEEE')) for q in (-1,1)]
    for a,b in ((18,30),(34,36),(46,22),(20,46),(46,46),(12,-48),(46,-48),(30,-49)): tree(cx+a,cy+b,.95,z=1.2)
def parking(cx,cy):
    K.box(cx,cy,.5,110,110,.6,'#5B626E',m='a'); k=0
    for r,yw in ((-40,0),(-8,180),(8,0),(40,180)):
        for i in range(11):
            X=cx-50+i*10; K.box(X-5,cy+r,1.06,.5,20,.08,'#F7F8FA',b=0)
            if R.random()<.8: car(X,cy+r,yw,pick('#FF3B4E','#33C1FF','#FFC91F','#F4F6FA','#46D160','#8E4DFF','#FF8A1F','#22314A','#FF7AC0'),pick('sedan','sedan','sport','sedan','taxi'),z=1.1)
def build():
    city.main(); near=lambda i,j:True
    for i in range(-4,6):
        if i==0: continue
        slabs(bc(i),bc(-3),near=False)
    for j in (-1,-2,-3):                                                                     # roads in front of the first street
        for i in range(-3,5):
            X,Y=i*PR,(j)*PR
            if j==-1: pass
            for s in (-1,1):
                for k in range(8): K.box(X+s*10,Y-85+(-45+k*13),-.02,.55,6.5,.07,'#F7F8FA',b=0); K.box(X+40+k*13,Y+s*10,-.02,6.5,.55,.07,'#F7F8FA',b=0) if j<-1 else None
            for d in (-.6,.6): K.box(X+d,Y-85,-.02,.5,102,.07,'#FFC21F',b=0); (K.box(X+85,Y+d,-.02,102,.5,.07,'#FFC21F',b=0) if j<-1 else None)
    homes(bc(-1),bc(-2),0); court(bc(1),bc(-2)); pitch(bc(-2),bc(-1)); homes(bc(-2),bc(-2),1); homes(bc(2),bc(-2),3); homes(bc(-3),bc(-1),4); homes(bc(-3),bc(-2),2); homes(bc(3),bc(-2),5)
    for i in (-4,-3,-2,-1,1,2,3): homes(bc(i),bc(-3),i+9)
    pal=[('#F2F4F8','#2F6BFF'),('#FFD9A0','#FFFFFF'),('#FF9E7A','#FFF3DC'),('#B7E3FF','#FFFFFF'),('#CDB8FF','#FFFFFF'),('#A6E8C0','#FFFFFF'),('#FFE27A','#FFFFFF'),('#F7A8C4','#FFFFFF')]
    parking(bc(2),bc(-1))
    for i in (3,4,5):
        for a in (-1,1):
            for b in (-1,1):
                with K.push(bc(i)+a*31,bc(-1)+b*31-24,.8): tower(46,46,float(R.uniform(36,90)),*pal[int(R.integers(8))],style=int(R.integers(0,2)))
    # back yards behind the shops: green instead of bare stone
    for i in (-3,-2,-1,1,2,3,4):
        K.box(bc(i),bc(1)-4,.6,106,26,.5,'#5CC95B') if i not in(-1,1) else (K.box(bc(i),bc(1)-4,.6,106,22,.5,'#5CC95B'))
        for a in (-44,-22,0,22,44): tree(bc(i)+a,bc(1)-5,.55,z=1.,kind='cube')
    K.box(122,-85,.6,46,104,.5,'#5CC95B')
    K.box(122,-55,.9,30,44,.5,'#1F9E8F'); [K.box(122+p,-55+q,1.36,w,d,.1+up_(),'#FFFFFF',b=0) for p,q,w,d in ((0,-18,20,.7),(0,18,20,.7),(-9.7,0,.7,36),(9.7,0,.7,36),(0,-9,20,.7),(0,9,20,.7),(0,0,.7,18))]; K.box(122,-55,1.4,24,.4,2.6,'#F4F6FA'); person(118,-68,170,'#FFFFFF','#FF3B4E',pose='point',z=1.4,sc=1.5); person(125,-42,0,'#FFC91F','#2F6BFF',pose='up',z=1.4,sc=1.5)
    pool(121,-108,26,22); [tree(x,y,.8,z=1.) for x,y in ((104,-88),(140,-86),(103,-130),(141,-132))]
    c=('#FF3B4E','#33C1FF','#FFC91F','#F4F6FA','#46D160','#8E4DFF','#FF8A1F','#FF7AC0')
    for i,j0 in [(i,j) for i in range(-2,4) for j in (-2,-1)]:                               # more traffic
        for q in range(2):
            if (i,j0,q)==(-1,-1,1) or (i,j0)==(0,-1) and q==0: continue
            y=j0*PR+(R.uniform(-130,-98) if q else R.uniform(-72,-42)); car(i*PR+pick(6,15),y,180,pick(*c)) if R.random()<.5 else car(i*PR-pick(6,15),y,0,pick(*c),pick('sedan','taxi','sport'))
            x=i*PR+(R.uniform(98,130) if q else R.uniform(42,72)); car(x,j0*PR-pick(6,15),90,pick(*c)) if R.random()<.5 else car(x,j0*PR+pick(6,15),-90,pick(*c),pick('sedan','taxi','sport'))
    bus(-48,-155,-90,'#FFC91F','SCHOOL BUS'); van(-9,-250,0); bus(-6-170,-60,0,'#46B54A','CITY BUS')
