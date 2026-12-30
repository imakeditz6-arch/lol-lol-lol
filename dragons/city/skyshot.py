import sys,time; sys.path.insert(0,'.'); import sky, stage; a=dict(q.split('=') for q in sys.argv[1:]); w=int(a.get('w',960)); sky.build(); K=sky.K
C={'D':((-262,-480,430),(12,-22,0),47),'E':((-215,-440,400),(12,-25,0),50),'A':((-190,-400,330),(10,20,0),50),'B':((-120,-250,420),(0,10,0),56),'C':((-40,-330,250),(0,60,10),60)}
import numpy as np, math
from parts import cloud, heli
def at(cam,u,v,D):
    e,t,f=C[cam]; e,t=np.array(e,float),np.array(t,float); w_=t-e; w_/=np.linalg.norm(w_); r=np.cross(w_,[0,0,1]); r/=np.linalg.norm(r); up=np.cross(r,w_); k=math.tan(math.radians(f/2)); return e+(w_+r*u*k+up*v*k*9/16)*D
c0=a.get('cam','A')[0]
if c0 in 'DE':
    for n,(u,v,D,s_) in enumerate(((-.86,.74,330,.60),(.90,.86,420,.62))): cloud(*at(c0,u,v,D),s_,n+31)
    x,y,z=at(c0,.24,-.50,360); K.push(0,0,0); heli(x,y,z,-128); K.pop()
sc=stage.build(K,haze=((.55,.76,1.),650.,3000.),sun=(-42,52))
import bpy
bpy.data.objects['c'].visible_shadow=False; bpy.data.materials['c'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.05; bpy.data.materials['c'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6
for c in a.get('cam','A'): stage.camera(sc,*C[c]); stage.render(sc,stage.HERE+a.get('out','s')+c+'.png',w,w*9//16,int(a.get('spp',8))); print(c,'ok',flush=True)
