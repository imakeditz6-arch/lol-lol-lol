"""Named still poses: (bone rotations: pitch, yaw, roll), settings for fk and wings"""
def chain(pre,vals,n0=1): return {f'{pre}{i+n0}':v for i,v in enumerate(vals)}
STAND=dict(fL=None,fR=None,hL=None,hR=None)
def get(name,D):
    J=D.J; I=D.I; f=lambda k,dx=0,dy=0,dz=0,p=0,y=0: (*(J[I[k+'t']]+[dx,dy,dz]),p,y); h=D.hv
    if name=='rest': return {},{}
    if name=='stand':                                                      # neutral reference pose, wings half open
        P={**chain('t',[(-2,0),(0,2),(2,3),(3,4),(3,4),(3,4),(2,4),(2,3),(2,3),(1,3),(1,2),(1,2),(1,2)]),'jaw':(-9,0),'wu':(0,0,4),'head':(5,0)}; return P,dict(fk=dict(feet=dict(STAND),at0=(0,0,-.045)),spread=(.9,.9),billow=(.10,.10))
    if name=='side': P,kw=get('stand',D); P['wu']=(-4,6,-58); P['wl']=(0,0,-14); kw['spread']=(.8,.8); return P,kw                       # wings up, body in full view
    if name=='threat':                                                     # head low and forward, wings up, roaring
        P={'pelvis':(5,0),'sp1':(3,-2),'sp2':(2,-4),'chest':(3,-5),**chain('n',[(-2,-5),(4,-6),(8,-7),(8,-7),(4,-6),(0,-5),(-3,-3)]),'head':(0,1,6),'jaw':(18,0),
           **chain('t',[(2,-4),(4,-8),(6,-10),(6,-12),(5,-13),(4,-12),(1,-9),(-2,-3),(-4,5),(-5,12),(-5,16),(-4,16),(-3,14)]),'wLu':(24,10,-40),'wRu':(-8,-6,22),'wLl':(-6,4,-10),'wRl':(-6,-4,12),'wLh':(0,8,-6),'wRh':(0,-8,8)}
        return P,dict(fk=dict(at0=(0,0,-.045),root=(0,.10,-.10),feet=dict(fL=f('fL',.16,-.42,0,0,10),fR=f('fR',-.18,.16,0,0,-14),hL=f('hL',.20,-.16,0,0,16),hR=f('hR',-.20,.42,0,0,-16))),spread=(1,1),billow=(.13,.13),heat=1.)
    if name=='rear':                                                       # up on its hind legs, neck coiled, wings wide
        P={'pelvis':(-27,0),'sp1':(-9,0),'sp2':(-7,0),'chest':(-5,-4),**chain('n',[(-4,3),(6,4),(16,5),(20,5),(16,4),(10,4),(6,3)]),'head':(4,6,-5),'jaw':(20,0),
           **chain('t',[(14,3),(12,6),(7,8),(4,10),(2,11),(0,10),(-1,7),(-2,2),(-3,-4),(-3,-10),(-3,-14),(-3,-14),(-2,-12)]),'fLu':(-22,8,-14),'fRu':(-38,-6,12),'fLl':(-34,0),'fRl':(-22,0),'fLm':(30,0),'fRm':(16,0),'fLt':(28,0),'fRt':(34,0),'wLu':(16,-4,-22),'wRu':(16,4,24),'wLl':(0,4,-10),'wRl':(0,-4,10),'wLh':(0,6,-4),'wRh':(0,-6,6)}
        return P,dict(fk=dict(at0=(0,0,-.045),root=(0,-.05,-.12),feet=dict(hL=f('hL',.18,.30,0,0,14),hR=f('hR',-.18,-.22,0,0,-14))),spread=(1,1),billow=(.12,.12),heat=1.)
    if name=='prowl':                                                      # neck coiled high, wings thrown open, one claw raised
        P={'pelvis':(-6,0),'sp1':(-5,2),'sp2':(-5,4),'chest':(-5,5),**chain('n',[(-14,5),(-8,6),(4,7),(14,7),(19,6),(17,5),(11,4)]),'head':(4,-1,-8),'jaw':(17,0),
           **chain('t',[(7,3),(6,6),(5,9),(4,11),(2,11),(0,9),(-3,5),(-4,-2),(-5,-9),(-5,-14),(-4,-16),(-3,-14),(-2,-10)]),'fRu':(-60,-4,8),'fRl':(20,0),'fRm':(36,0),'fRt':(42,0),'wLu':(-4,2,-28),'wRu':(22,-12,46),'wLl':(-4,4,-12),'wRl':(-4,-4,14),'wLh':(0,8,-6),'wRh':(0,-8,8)}
        return P,dict(fk=dict(at0=(0,0,-.045),root=(0,.05,-.06),feet=dict(fL=f('fL',.10,-.34,0,0,8),hL=f('hL',.16,.36,0,0,14),hR=f('hR',-.16,-.24,0,0,-14))),spread=(1,1),billow=(.13,.13),heat=1.)
    raise KeyError(name)
