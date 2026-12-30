import sys; sys.path.insert(0,'.'); import parts as P, stage; K=P.K
K.box(0,0,-1,400,400,1,'#8D939C',m='a'); K.box(0,60,0,400,90,.8,'#C9CDD4')
x=-66
for a in (('PIZZA',34,2,'#FF9F5A','#FFF3DC','#D9302A'),('TOYS',30,3,'#5CC8FF','#FFFFFF','#7C3CFF'),('BURGERS',34,1,'#FFD23F','#E8302A','#B51F1A')): P.shop(a[1],30,a[2],a[3],a[4],a[0],sb=a[5]) if 0 else None; K.push(x,28,.8); P.shop(a[1],30,a[2],a[3],a[4],a[0],sb=a[5]); K.pop(); x+=38
K.push(62,30,.8); P.tower(44,40,104,'#F2F4F8','#2F6BFF',0,near=True); K.pop()
P.car(-52,-4,60,'#FFC91F','taxi'); P.car(-28,-6,-60,'#F4F6FA','police'); P.car(-4,-8,50,'#FF3B4E','sport'); P.bus(30,0,65); P.van(56,-10,-50)
for i,(st,po,it) in enumerate((('short','walk','pack'),('long','wave',None),('spiky','up',None),('cap','stand','ice'),('police','point',None),('tail','walk','bag'),('crown','hold','balloon'),('hard','stand',None),('band','walk',None))): P.person(-34+i*6.2,-34,(-1)**i*18,('#FF3B4E','#33C1FF','#46D160','#FFC91F','#2B5FD9','#FF7AC0','#8E4DFF','#FF8A1F','#FFFFFF')[i],('#2B3A67','#FFFFFF','#23262C','#3B6FD4','#12305F','#5B3FA8','#2B3A67','#3B6FD4','#1F9E8F')[i],hair=('#3A2417','#E8B23A','#17181C','#E8302A','#000000','#8A3B1C','#000000','#FFC91F','#17181C')[i],style=st,pose=po,item=it,z=0)
P.dog(24,-32,20,z=0); P.tree(-58,16,1.); P.signal(18,14,0); P.lamp(-20,14,0); P.bench(4,16,0); P.hydrant(10,16); P.table(-40,16,'#E8302A'); P.flowers(26,18,8,3)
sc=stage.build(K); stage.camera(sc,(-8,-78,17),(0,10,13),58); stage.render(sc,stage.HERE+'t1.png',1600,900,24)
