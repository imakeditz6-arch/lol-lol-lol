"""Linear render + depth -> haze, embers or snow, glow, film grade."""
import math, numpy as np, OpenEXR
from scipy.ndimage import gaussian_filter
from PIL import Image
def load(p):
    with OpenEXR.File(p) as f:
        ch={k:v for q in f.parts for k,v in q.channels.items()}; a=next(v for k,v in ch.items() if 'Combined' in k).pixels; z=next(v for k,v in ch.items() if 'Depth' in k).pixels; return a[...,:3].astype(np.float32),(z if z.ndim==2 else z[...,0]).astype(np.float32)
class Cam:
    def __init__(s,M,lens,W,H,sensor=36.): s.M=np.asarray(M,float); s.I=np.linalg.inv(s.M); s.W,s.H=W,H; s.f=W*lens/sensor if W>=H else H*lens/sensor
    def proj(s,P): q=(s.I[:3,:3]@np.asarray(P,float).T).T+s.I[:3,3]; d=np.maximum(-q[:,2],1e-3); return s.W/2+q[:,0]/d*s.f,s.H/2-q[:,1]/d*s.f,-q[:,2]
    def rays(s,st=1): x,y=np.meshgrid((np.arange(0,s.W,st)+.5*st-s.W/2)/s.f,-(np.arange(0,s.H,st)+.5*st-s.H/2)/s.f); d=np.stack([x,y,-np.ones_like(x)],-1)@s.M[:3,:3].T; return d
W_=lambda cam: cam.W/1280
HAZE={1:dict(col=(.105,.040,.022),glow=(.80,.21,.035),d=85.,h=16.),2:dict(col=(.150,.190,.245),glow=(.36,.44,.54),d=62.,h=26.),3:dict(col=(.034,.034,.044),glow=(.50,.155,.034),d=88.,h=15.)}
def haze(c,z,cam,k,gaz,gel,amt=1.,soft=.8,start=9.):
    H=HAZE[k]; d=cam.rays(); n=np.linalg.norm(d,axis=-1); g=np.array([math.sin(gaz)*math.cos(gel),-math.cos(gaz)*math.cos(gel),math.sin(gel)]); u=(d@g)/n; t=np.clip(z*n-start,0,400.); o=cam.M[2,3]; s=d[...,2]/n; q=np.where(np.abs(s)>1e-4,(np.exp(-max(o,0)/H['h'])*(1-np.exp(-np.clip(s*t/H['h'],-6,30))))/np.where(np.abs(s)>1e-4,s/H['h'],1),t*math.exp(-max(o,0)/H['h'])); a=1-np.exp(-np.maximum(q,0)/H['d']*amt)
    a=gaussian_filter(a,soft*W_(cam)); f=np.array(H['col'])+np.array(H['glow'])*np.exp((u-1)*4.5)[...,None]; return (c*(1-a[...,None])+f*a[...,None]).astype(np.float32)
def specks(c,z,cam,seed,n,box,col,size,I,wind,sh=1/60,life=None,near=.6,t=0.,far=1.,twinkle=0.):
    """glowing embers or snow: points in a box around the view, streaked by their speed"""
    r=np.random.default_rng(seed); lo,hi=np.array(box[0],float),np.array(box[1],float); P=lo+(hi-lo)*r.random((n,3)); v=np.array(wind)*(.5+r.random((n,1)))+r.normal(size=(n,3))*.35*np.linalg.norm(wind); P=lo+np.mod(P+v*t-lo,hi-lo); x,y,d=cam.proj(P); x0,y0,_=cam.proj(P-v*sh); sz=size*(.4+1.2*r.random(n)**2); br=I*(.3+1.4*r.random(n)**2)*(1-twinkle+twinkle*np.sin(t*20*(.5+r.random(n))+6.28*r.random(n))); W,H=cam.W,cam.H
    for i in np.argsort(-d):
        if d[i]<near or not(-60<x[i]<W+60 and -60<y[i]<H+60): continue
        xi,yi=min(max(int(x[i]),0),W-1),min(max(int(y[i]),0),H-1)
        if z[yi,xi]<d[i]: continue
        rp=sz[i]*cam.f/d[i]; co=abs(1/d[i]-1/9.)*cam.f*.010; ra=max(math.hypot(rp,co),.55); L=min(math.hypot(x[i]-x0[i],y[i]-y0[i]),W*.06); m=max(1,int(L/ra*1.2)); a=br[i]*min(1.,(rp/ra)**2*1.0+.02)*math.exp(-d[i]/60*far)
        for u in np.linspace(0,1,m+1) if m>1 else (1.,):
            X,Y=x0[i]+(x[i]-x0[i])*u,y0[i]+(y[i]-y0[i])*u; q=int(2.6*ra)+1; X0,X1,Y0,Y1=max(0,int(X)-q),min(W,int(X)+q+1),max(0,int(Y)-q),min(H,int(Y)+q+1)
            if X0>=X1 or Y0>=Y1: continue
            yy,xx=np.ogrid[Y0:Y1,X0:X1]; c[Y0:Y1,X0:X1]+=(np.exp(-(((xx+.5-X)**2+(yy+.5-Y)**2)/(ra*ra))**1.5)*a/(1+.35*m))[...,None]*np.array(col,np.float32)
    return c
def glow(c,amt=1.,thr=.9):
    H,W=c.shape[:2]; k=4; s=c[:H//k*k,:W//k*k].reshape(H//k,k,W//k,k,3).mean((1,3)); b=np.maximum(s-thr,0); b=np.minimum(b,12.); u=W/1280; o=sum(w*gaussian_filter(b,(g*u/k,g*u/k,0)) for w,g in ((.20,5),(.16,18),(.13,60),(.06,170)))+.018*gaussian_filter(np.minimum(s,2.),(40*u/k,40*u/k,0)); im=[np.asarray(Image.fromarray(o[...,i].astype(np.float32)).resize((W,H),Image.BICUBIC)) for i in range(3)]; return c+amt*np.stack(im,-1)
def grade(c,seed=0,ex=1.,vig=.38,tint=((.96,1.,1.06),(1.05,1.,.94)),sat=1.04,grain=.012,out16=False):
    H,W=c.shape[:2]; y,x=np.ogrid[-1:1:H*1j,-1:1:W*1j]; c=c*ex*(1-vig*np.clip((x*x*.9+y*y*.75),0,1.6)**1.4)[...,None].astype(np.float32); l=c@np.array([.2126,.7152,.0722],np.float32); w=(l/(l+.18))[...,None]; c=c*(np.array(tint[0],np.float32)*(1-w)+np.array(tint[1],np.float32)*w); m=c.max(-1,keepdims=True); c=c+(m-c)*np.clip((m-1.2)*.05,0,.45)      # very hot light burns towards white
    a=np.array([[.59719,.35458,.04823],[.07600,.90834,.01566],[.02840,.13383,.83777]],np.float32); b=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]],np.float32); v=(np.maximum(c,0)*1.05)@a.T; v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081); c=np.clip(v@b.T,0,1); l=(c@np.array([.2126,.7152,.0722],np.float32))[...,None]; c=np.clip(l+(c-l)*sat,0,1); c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055); r=np.random.default_rng(seed); c=c+r.normal(size=(H,W,1)).astype(np.float32)*grain*(1-.6*l); return (np.clip(c,0,1)*255+r.random((H,W,1))-.5).round().clip(0,255).astype(np.uint8)
