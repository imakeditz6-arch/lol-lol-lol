import sys,time; sys.path.insert(0,'.'); import city, stage, numpy as np
a=dict(q.split('=') for q in sys.argv[1:]); w=int(a.get('w',960)); t=time.time(); K=city.main(); print('built',round(time.time()-t,1),flush=True); night=a.get('night')=='1'
C={'A':((-62,-138,38),(10,60,24),70),'B':((-60,-150,52),(8,40,14),62),'C':((-34,-150,30),(-8,60,28),74),'E':((-37,-143,25),(-8.5,60,25),75.5),'F':((-44,-143,21),(-12,60,29),70),'D':((-58,-119,17),(-10,40,26),72)}
sc=stage.build(K,night=night); print('scene',round(time.time()-t,1),flush=True)
for c in a.get('cam','A'):
    o=stage.camera(sc,*C[c]); stage.render(sc,stage.HERE+a.get('out','p')+c+'.png',w,w*9//16,int(a.get('spp',10)),exposure=float(a.get('ex',0))); print(c,round(time.time()-t,1),flush=True)
