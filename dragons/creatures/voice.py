"""monster voices made from maths"""
import numpy as np, subprocess, sys, os
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR=44100; rng=np.random.default_rng(3); T=lambda d:np.arange(int(d*SR))/SR
def smooth(n,f): x=rng.normal(size=int(n/SR*f)+4); return np.interp(np.arange(n)/SR*f,np.arange(len(x)),x)
def env(n,*k): t=np.arange(n)/n; return np.interp(t,[a for a,_ in k],[b for _,b in k])
def band(x,a,b): return sosfilt(butter(2,[a,min(b,SR*.48)],'band',fs=SR,output='sos'),x)
def low(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def throat(f0,jit=.05,sub=.6,n=None):
    """rough vocal cords: pulses whose size and timing wobble"""
    n=len(f0); f=f0*(1+jit*smooth(n,60)+jit*.8*smooth(n,17)); ph=np.cumsum(f)/SR; k=ph%1; g=np.where(k<.62,np.sin(np.pi*k/.62)**2*(1-k),0)-.18; s=np.floor(ph).astype(int); a=1-sub*(s%2)*.55-sub*.4*rng.random(s.max()+2)[s]; x=g*a; return np.diff(x,prepend=0)*6+x*.5
def mouth(x,F):
    o=0
    for f,bw,g in F: r=np.exp(-np.pi*bw/SR); w=2*np.pi*f/SR; o=o+g*lfilter([1-r],[1,-2*r*np.cos(w),r*r],x)*6
    return o
def morph(x,F,G,m): return mouth(x,F)*(1-m)+mouth(x,G)*m
def drive(x,g): x=x/(np.abs(x).max()+1e-9); return np.tanh(x*g)/np.tanh(g)
def hall(x,d,wet,lo=3500): n=int(d*SR); h=rng.normal(size=n)*np.exp(-np.arange(n)/SR*6.9/d); h=low(h,lo); h/=np.sqrt((h**2).sum()); return np.r_[x,np.zeros(n)]+wet*np.pad(fftconvolve(x,h),(0,1))[:len(x)+n]
def out(c,n,x,rv=(1.1,.30)):
    x=hall(x,*rv); x=x-low(x,28); x=np.tanh(x/np.percentile(np.abs(x),99.6)*.95); x/=np.abs(x).max(); x*=.86; f=int(.012*SR); x[:f]*=np.linspace(0,1,f); g=int(.25*SR); x[-g:]*=np.linspace(1,0,g)**2; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','80k',f'page/snd/{c}_{n}.mp3'],stdin=subprocess.PIPE); p.communicate(x.astype(np.float32).tobytes()); print(c,n,'%.1fs'%(len(x)/SR),'loud %.1f dB'%(20*np.log10(np.sqrt((x[:int(len(x)*.6)]**2).mean()))))
AH=[(620,110,1),(1150,140,.7),(2500,240,.45),(3600,400,.25)]; OO=[(330,90,1),(760,120,.45),(2200,300,.12)]; EE=[(420,120,.7),(1900,200,.9),(2900,260,.8),(4200,500,.5)]
big=lambda F,k:[(f*k,b*k**.5,g) for f,b,g in F]
def noise(n): return rng.normal(size=n)
def rough(n,f,d): return 1-d*(.5+.5*np.sin(2*np.pi*np.cumsum(f*(1+.25*smooth(n,9)))/SR))
def clicks(n,rate,lo,hi,dur=.004):
    x=np.zeros(n); t=0
    while t<n-1: k=int(dur*SR*rng.uniform(.6,1.6)); e=min(n,t+k); x[t:e]+=noise(e-t)*np.exp(-np.arange(e-t)/(k*.3))*rng.uniform(.4,1); t+=int(SR/max(1.,rate[t]*rng.uniform(.6,1.5)))
    return band(x,lo,hi)
def gaunt():
    def shriek(d,f,E,gut=.5): n=int(d*SR); t=T(d); f0=f*(1+.05*np.sin(2*np.pi*7.5*t)); a=drive(morph(throat(f0,.035,.7),big(AH,1.25),big(EE,1.1),env(n,(0,.1),(.3,.8),(1,.3))),3.2); b=drive(mouth(throat(f0*.127,.10,1.),big(AH,.62)),4); h=band(noise(n),1800,7500)*rough(n,31,.7); return (a*.75+gut*b+.30*h/np.abs(h).max())*E
    n=int(1.9*SR); out('gaunt','scream',shriek(1.9,env(n,(0,330),(.12,760),(.45,880),(.8,700),(1,300)),env(n,(0,0),(.06,1),(.75,.9),(1,0))),(2.0,.5)); n=int(.75*SR); out('gaunt','attack',shriek(.75,env(n,(0,260),(.3,620),(1,240)),env(n,(0,0),(.10,1),(.5,.8),(1,0)),.8)); n=int(2.0*SR); out('gaunt','death',shriek(2.0,env(n,(0,640),(.25,480),(.6,210),(1,85)),env(n,(0,.2),(.06,1),(.5,.6),(1,0)),.7),(2.0,.5))
    n=int(2.6*SR); w=mouth(noise(n),big(OO,1.5))*env(n,(0,0),(.22,1),(.42,.1),(.5,0),(.66,.8),(1,0)); r=mouth(throat(np.full(n,38.),.18,1.),big(AH,.8))*env(n,(0,0),(.5,0),(.62,1),(.95,.2),(1,0)); out('gaunt','breath',w/np.abs(w).max()*.6+r/np.abs(r).max()*.7,(1.5,.35)); n=int(.5*SR); out('gaunt','step',low(noise(n),420)*np.exp(-T(.5)*16)+.4*clicks(n,np.full(n,26.),900,4000)*np.exp(-T(.5)*9))
def ripjaw():
    def snarl(d,f,E,m0=.2): n=int(d*SR); a=drive(morph(throat(f,.09,1.),big(OO,1.05),big(AH,.92),env(n,(0,m0),(.35,1),(1,.2)))*rough(n,27,.65),4.5); b=low(drive(throat(f*.5,.12,1.),3),260); h=band(noise(n),900,5200)*rough(n,34,.8); return (a+.55*b+.22*h/np.abs(h).max())*E
    n=int(1.8*SR); out('ripjaw','scream',snarl(1.8,env(n,(0,70),(.25,128),(.6,112),(1,58)),env(n,(0,0),(.10,1),(.7,.95),(1,0))),(1.6,.40)); n=int(.62*SR); s=snarl(.62,env(n,(0,85),(.35,160),(1,75)),env(n,(0,0),(.12,1),(.5,.9),(1,0))); k=int(.33*SR); c=np.zeros(n); c[k:]=band(noise(n-k),1200,6500)*np.exp(-T((n-k)/SR)[:n-k]*85); out('ripjaw','attack',s+.9*c/np.abs(c).max()); n=int(1.7*SR); out('ripjaw','death',snarl(1.7,env(n,(0,190),(.15,260),(.45,120),(1,46)),env(n,(0,.3),(.07,1),(.5,.55),(1,0)),.8),(1.6,.4))
    n=int(2.4*SR); out('ripjaw','breath',snarl(2.4,env(n,(0,44),(.5,56),(1,40)),env(n,(0,0),(.2,.8),(.55,1),(.8,.4),(1,0)),0.)*.8); n=int(.35*SR); out('ripjaw','step',low(noise(n),300)*np.exp(-T(.35)*22))
def widow():
    def screech(d,f,E,rt): n=int(d*SR); a=drive(morph(throat(f,.06,.9),big(EE,1.15),big(EE,1.5),env(n,(0,0),(.4,1),(1,.2)))*rough(n,43,.8),3.5); c=clicks(n,rt,1500,7500); g=drive(mouth(throat(f*.11,.12,1.),big(AH,.7)),3); return (a*.7+.8*c/np.abs(c).max()+.45*g)*E
    n=int(1.7*SR); out('widow','scream',screech(1.7,env(n,(0,420),(.15,980),(.6,1150),(1,380)),env(n,(0,.2),(.08,1),(.75,.9),(1,0)),env(n,(0,22),(.3,60),(1,30))),(1.7,.42)); n=int(.6*SR); out('widow','attack',screech(.6,env(n,(0,500),(.4,1050),(1,350)),env(n,(0,.2),(.12,1),(.5,.8),(1,0)),env(n,(0,70),(1,34)))); n=int(1.9*SR); out('widow','death',screech(1.9,env(n,(0,1100),(.25,820),(.6,300),(1,110)),env(n,(0,.4),(.06,1),(.5,.5),(1,0)),env(n,(0,60),(.5,24),(1,5))),(1.7,.42))
    n=int(2.6*SR); c=clicks(n,env(n,(0,9),(.2,26),(.45,38),(.5,4),(.7,30),(1,8)),1100,5200)*env(n,(0,0),(.1,1),(.46,.9),(.52,.15),(.7,.9),(1,0)); out('widow','breath',c/np.abs(c).max()+.25*band(noise(n),500,2200)*env(n,(0,0),(.5,.5),(1,0)),(1.4,.35)); n=int(.85*SR); out('widow','step',clicks(n,np.full(n,17.),900,5000,.010))
def gorgeworm():
    def roar(d,f,E): n=int(d*SR); a=drive(morph(throat(f,.12,1.),big(OO,.62),big(AH,.60),env(n,(0,.1),(.4,1),(1,.1)))*rough(n,19,.6),5); b=low(drive(throat(f*.5,.10,1.),4),160); w=band(noise(n),300,2600)*rough(n,13,.95); return (a+.9*b+.35*w/np.abs(w).max())*E
    n=int(2.0*SR); out('gorgeworm','scream',roar(2.0,env(n,(0,40),(.25,74),(.65,64),(1,32)),env(n,(0,0),(.12,1),(.75,.95),(1,0))),(2.2,.5)); n=int(.8*SR); s=roar(.8,env(n,(0,52),(.35,92),(1,44)),env(n,(0,0),(.12,1),(.5,.9),(1,0))); k=int(.36*SR); c=np.zeros(n); c[k:]=low(noise(n-k),1500)*np.exp(-T((n-k)/SR)[:n-k]*26); out('gorgeworm','attack',s+c/np.abs(c).max()); n=int(2.3*SR); out('gorgeworm','death',roar(2.3,env(n,(0,96),(.2,80),(.6,42),(1,20)),env(n,(0,.3),(.06,1),(.5,.6),(1,0))),(2.2,.5))
    n=int(2.4*SR); w=clicks(n,np.full(n,30.),180,1500,.03)*env(n,(0,0),(.3,1),(.7,.8),(1,0)); out('gorgeworm','breath',w/np.abs(w).max()*.7+roar(2.4,np.full(n,27.),env(n,(0,0),(.4,.5),(1,0)))*.6); n=int(1.5*SR); out('gorgeworm','step',low(noise(n),110)*env(n,(0,0),(.3,1),(.6,.9),(1,0))*3+clicks(n,np.full(n,34.),200,2400,.014)*env(n,(0,.1),(.5,1),(1,0)),(1.6,.3))
def drowner():
    def moan(d,f,E,o=.5): n=int(d*SR); t=T(d); f0=f*(1+.03*np.sin(2*np.pi*4.3*t)); a=drive(morph(throat(f0,.03,.5),big(OO,.9),big(AH,.8),env(n,(0,0),(.45,o),(1,0))),2.6); s=np.sin(2*np.pi*np.cumsum(f0*2.02)/SR)*.35; g=low(drive(throat(f0*.25,.08,1.),3),220); return low((a+s+.6*g)*E,3800)
    def bubbles(n,rate): 
        x=np.zeros(n); t=0
        while t<n-4000: k=int(rng.uniform(.03,.09)*SR); q=np.arange(k)/SR; f=rng.uniform(220,800); e=min(n,t+k); x[t:e]+=(np.sin(2*np.pi*(f*q+f*3.5*q*q))*np.exp(-q*38))[:e-t]*rng.uniform(.3,1); t+=int(SR/rate*rng.uniform(.3,1.8))
        return x
    n=int(2.3*SR); out('drowner','scream',moan(2.3,env(n,(0,120),(.2,330),(.55,410),(1,130)),env(n,(0,0),(.12,1),(.75,.9),(1,0)),1.)+.3*bubbles(n,20),(3.2,.8)); n=int(.9*SR); out('drowner','attack',moan(.9,env(n,(0,150),(.35,300),(1,90)),env(n,(0,0),(.12,1),(.5,.9),(1,0)),1.)*rough(n,24,.6)+.4*bubbles(n,30),(2.2,.55)); n=int(2.8*SR); out('drowner','death',moan(2.8,env(n,(0,380),(.3,250),(.7,120),(1,60)),env(n,(0,.2),(.08,1),(.5,.7),(1,0)),.7)+.45*bubbles(n,14),(3.4,.9))
    n=int(2.6*SR); out('drowner','breath',moan(2.6,env(n,(0,88),(.5,132),(1,76)),env(n,(0,0),(.4,.7),(1,0)),.1)+.5*bubbles(n,7),(3.0,.8)); n=int(.8*SR); out('drowner','step',low(noise(n),500)*env(n,(0,0),(.4,1),(1,0)))
globals()[sys.argv[1]]()
