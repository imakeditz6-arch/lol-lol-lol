import sys,importlib,mesh; n=sys.argv[1]; m=importlib.import_module(n); c=m.make(); a=sys.argv[2] if len(sys.argv)>2 else 'full'
if a=='head': mesh.preview(c,f'build/{n}_h',((30,4),(-70,6)),h=.009 if n!='x' else .01,w=700,H=700,spp=20,head=m.HEAD)
else: mesh.preview(c,f'build/{n}_f',m.VIEWS,h=.014,w=720 if n!='gaunt' else 560,H=720 if n!='gaunt' else 940,spp=16)
