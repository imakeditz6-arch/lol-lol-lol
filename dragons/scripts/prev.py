"""Quick point-splat preview of the fight.  prev.py <out.png> <cols> <width> <frame,frame,...>"""
import sys, math, numpy as np; sys.path.insert(0,'/home/user/blender-on-claude-computer/dragons/scripts'); from numba import njit; from PIL import Image, ImageDraw
@njit
def splat(I,Zb,x,y,d,sh,col,r):
    H,W=Zb.shape
    for i in range(len(x)):
        if d[i]<.3: continue
        k=int(max(1,r[i])); X,Y=int(x[i]),int(y[i])
        for a in range(max(0,Y-k),min(H,Y+k+1)):
            for b in range(max(0,X-k),min(W,X+k+1)):
                if d[i]<Zb[a,b]: Zb[a,b]=d[i]; I[a,b,0]=col[0]*sh[i]; I[a,b,1]=col[1]*sh[i]; I[a,b,2]=col[2]*sh[i]
def quad(I,Zb,cam,V,F,col,st=1,sz=.03):
    F=F[::st]; A=V[F[:,0]]; Bq=V[F[:,2]]; C=(A+Bq)/2; n=np.cross(Bq-A,V[F[:,3]]-V[F[:,1]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; x,y,d=cam.proj(C); l=np.abs(n@np.array([-.35,-.65,.68]))*.75+.25*np.maximum(n[:,2],0)+.12; splat(I,Zb,x,y,d,l,np.array(col,float),np.minimum(sz*st**.5*cam.f/np.maximum(d,.3)*.5,9))
if __name__=='__main__':
    import dcomp as C, fight, dnoise as Z
    out,c,w,fr=sys.argv[1:5]; w=int(w); h=w*9//16; S=[]; c=int(c)
    gx,gy=np.meshgrid(np.linspace(-26,26,520),np.linspace(-16,40,560)); gz=Z.heights(gx,gy,3).reshape(gx.shape); GV=np.stack([gx,gy,gz],-1).reshape(-1,3); a=np.arange(559)[:,None]*520+np.arange(519)[None]; GF=np.stack([a,a+1,a+521,a+520],-1).reshape(-1,4)
    for f in [int(q) for q in fr.split(',')]:
        s=fight.at(f); cam=C.Cam(s['cam'][0],s['cam'][1],w,h); I=np.zeros((h,w,3)); I[:]=np.linspace(70,120,h)[:,None,None]*np.array([.7,.75,.9]); Zb=np.full((h,w),1e9); quad(I,Zb,cam,GV,GF,(95,85,80),1,.13)
        for A,o,cs in zip(s['actors'],s['wing'],(((92,84,96),(170,40,30),(190,180,160)),((225,220,210),(90,130,175),(250,240,215)))):
            m=A.D.mesh(**o); d=A.D.d; quad(I,Zb,cam,m['mem'],A.D.mF,cs[1],1,.10); quad(I,Zb,cam,m['bone'],A.D.bF,cs[0],1,.07); quad(I,Zb,cam,m['skin'],d['skin_F'],cs[0],3,.035); quad(I,Zb,cam,m['horn'],d['horn_F'],cs[2],2,.03); quad(I,Zb,cam,m['tooth'],d['tooth_F'],(255,250,220),1,.02); quad(I,Zb,cam,m['claw'],d['claw_F'],cs[2],1,.03)
        for A,(ps,dr,e) in zip(s['actors'],s['breath']):
            if e>.03: L=np.linspace(0,7*e,60)[:,None]*dr+ps; x,y,dd=cam.proj(L); splat(I,Zb,x,y,dd,np.ones(60),np.array((255,140,40) if A.D.hv else (90,170,255),float),np.linspace(.1,.9,60)*cam.f/np.maximum(dd,1)*.6)
        im=Image.fromarray(np.clip(I,0,255).astype(np.uint8)); ImageDraw.Draw(im).text((5,4),f'{f}  {f/30:.2f}s',fill=(255,255,0)); S.append(im)
    r=(len(S)+c-1)//c; O=Image.new('RGB',(w*c,h*r)); [O.paste(m,((i%c)*w,(i//c)*h)) for i,m in enumerate(S)]; O.save(out)
