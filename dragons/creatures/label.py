import sys; from PIL import Image, ImageDraw, ImageFont, ImageFilter
I=Image.open(sys.argv[1]).convert('RGB'); W,H=I.size; k=W/3840; f=lambda s,w=600:(lambda t:(t.set_variation_by_axes([w]),t)[1])(ImageFont.truetype('fonts/gg.ttf',int(s*k)))
def put(x,y,t,s,c=(238,226,203),w=600,a='ms'):
    g=Image.new('L',I.size,0); ImageDraw.Draw(g).text((x*W,y*H),t,font=f(s,w),fill=255,anchor=a); I.paste((0,0,0),mask=g.filter(ImageFilter.GaussianBlur(16*k)).point(lambda v:min(255,int(v*1.6)))); I.paste(c,mask=g)
for x,t in ((.186,'The Gaunt'),(.325,'Ripjaw'),(.497,'Gorgeworm'),(.693,'Bonewidow'),(.868,'The Drowner')): put(x,.972,t,104)
I.save(sys.argv[2])
