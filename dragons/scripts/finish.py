"""finish.py <in.exr> <kind> <dragon> <out.png>"""
import sys, math, numpy as np; sys.path.insert(0,'/home/user/blender-on-claude-computer/dragons/scripts'); import dcomp as C; from shots import HERO; from PIL import Image
p,k,n,o=sys.argv[1:5]; k=int(k); S=HERO[int(n)]; c,z=C.load(p); H,W=z.shape; q=np.load(p.replace('.exr','_cam.npz')); cam=C.Cam(q['M'],float(q['lens']),W,H); g=[math.radians(a) for a in S['glow']]; c=C.haze(c,z,cam,k,*g,1.)
if k==2: c=C.specks(c,z,cam,5,4600,((-14,-14,-.2),(14,16,11)),(.80,.90,1),.012,.95,(-5.2,1.2,-2.0),1/70)
else: c=C.specks(c,z,cam,5,1100,((-14,-14,0),(14,16,10)),(1,.26,.035),.0085,22.,(1.6,.4,2.0),1/45)
c=C.glow(c); Image.fromarray(C.grade(c,1,ex=1.25 if k==1 else 1.0)).save(o)
