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
stage.camera(sc,*C['D']); r=sc.render; r.use_border=True; r.use_crop_to_border=True
for n,(x0,x1,y0,y1) in enumerate(((0,860,1600,2160),(2820,3700,1640,2160),(1160,1980,1290,1860))): r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/3840,x1/3840,1-y1/2160,1-y0/2160; stage.render(sc,stage.HERE+f'fix{n}.png',3840,2160,24)
from PIL import Image, ImageFilter
I=Image.open('final_sky_D.png').convert('RGB')
for n,(x0,y0) in enumerate(((0,1600),(2820,1640),(1160,1290))):
    f=Image.open(f'fix{n}.png').convert('RGB'); M=np.zeros((f.height,f.width),np.float32); g=24; yy,xx=np.mgrid[0:f.height,0:f.width]; e=lambda v,edge:np.ones_like(v,float) if edge else np.clip(v/g,0,1)
    M=np.minimum.reduce([e(xx,x0==0),e(f.width-1-xx,x0+f.width>=3840),e(yy,y0==0),e(f.height-1-yy,y0+f.height>=2160)]); d=np.abs(np.asarray(f,float)-np.asarray(I.crop((x0,y0,x0+f.width,y0+f.height)),float)).mean(2); print(n,f.size,'mean change',d.mean().round(2),'near edge',d[(M<1)].mean().round(2),flush=True); I.paste(f,(x0,y0),Image.fromarray((M*255).astype(np.uint8)))
I.save('sky_done.png',compress_level=6); print('saved')
