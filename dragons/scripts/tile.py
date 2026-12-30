import sys; from PIL import Image
o, c = sys.argv[1], int(sys.argv[2]); I=[Image.open(f).convert('RGB') for f in sys.argv[3:]]; w,h=I[0].size; r=(len(I)+c-1)//c; S=Image.new('RGB',(w*c,h*r)); [S.paste(im.resize((w,h)),((i%c)*w,(i//c)*h)) for i,im in enumerate(I)]; S.save(o)
