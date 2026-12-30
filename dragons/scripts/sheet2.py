"""sheet2.py <dir> <dragon> <out.png>"""
import sys; from PIL import Image, ImageDraw, ImageFont, ImageFilter
d,n,o=sys.argv[1:4]; I={k:Image.open(f'{d}/p{n}_{k}.png').convert('RGB') for k in('hero','front','side','back','head','eye','claws')}; W=I['hero'].width; k=W/2560; g=round(10*k); f=lambda s,b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',round(s*k)); ac=(255,122,40) if n=='1' else (130,205,255)
row=lambda ks: sum((I[q].width for q in ks))+g*(len(ks)-1)
r1,r2=['front','side','back'],['head','eye','claws']; H=I['hero'].height+I['front'].height+I['head'].height+2*g; S=Image.new('RGB',(W,H),(8,8,10)); S.paste(I['hero'],(0,0)); y=I['hero'].height+g
def label(x,y,t,s):
    D=ImageDraw.Draw(S); w=D.textlength(t,font=f(s)); D.rectangle((x,y,x+w+28*k,y+s*k*1.32),fill=(8,8,10)); D.rectangle((x,y,x+6*k,y+s*k*1.32),fill=ac); D.text((x+17*k,y+s*k*.10),t,font=f(s),fill=(240,240,240))
for ks in(r1,r2):
    x=0; h=I[ks[0]].height
    for i,q in enumerate(ks):
        w=I[q].width if i<len(ks)-1 else W-x; im=I[q].crop((g//2*(i>0),0,I[q].width,h)); S.paste(im,(x+g//2*(i>0),0+y)); label(x+g//2*(i>0)+18*k,y+h-62*k,q.upper(),34); x+=I[q].width
    y+=h+g
t='BLACK DRAGON' if n=='1' else 'WHITE DRAGON'; m=Image.new('L',S.size,0); ImageDraw.Draw(m).text((64*k,52*k),t,font=f(132),fill=230); sh=m.filter(ImageFilter.GaussianBlur(16*k)); S.paste((0,0,0),(0,0),sh); S.paste((246,244,240),(0,0),m); D=ImageDraw.Draw(S); D.rectangle((68*k,206*k,(68+300)*k,214*k),fill=ac); D.text((68*k,230*k),'HEAVY  /  SPIKED  /  ORANGE FIRE' if n=='1' else 'FAST  /  SCARRED  /  BLUE FIRE',font=f(42),fill=(225,225,225)); S.save(o)
