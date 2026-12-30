import sys; sys.path.insert(0,'.'); import city, stage, bpy
K=city.main(); sc=stage.build(K); stage.camera(sc,(-37,-143,25),(-8.5,60,25),75.5); r=sc.render; r.use_border=True; r.use_crop_to_border=True
for n,(x0,x1,y0,y1) in enumerate(((.03,.27,.02,.30),(.78,1.,.30,.72),(.02,.42,.36,.60))): r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,y0,y1; stage.render(sc,stage.HERE+f'k{n}.png',3840,2160,14)
