"""Original sound for the fight, timed from the same numbers that drive the picture.  fsound.py <out.wav>"""
import sys, os, math, numpy as np; os.environ.setdefault('DRAGON','1'); sys.path.insert(0,'/home/user/blender-on-claude-computer/dragons/scripts')
from scipy import signal; from scipy.io import wavfile
import fight
SR,DUR=48000,10.; n=int(SR*DUR); t=np.arange(n)/SR; cut=[a/30 for a,_ in fight.CUT]
db=lambda x:10**(x/20); at=lambda a,tt: np.interp(tt,t,a)
def env(*k): k=np.array(k,float); return np.interp(t,k[:,0],k[:,1])
def bump(f,c,w): return np.exp(-(np.log2(np.maximum(f,1)/c)/w)**2)
def shaped(g,seed):
    N=1024; x=np.random.default_rng(seed).normal(size=n+2*N); f,tt,X=signal.stft(x,SR,nperseg=N,noverlap=N*3//4); _,y=signal.istft(X*g(f[:,None],(tt-N/SR)[None,:]),SR,nperseg=N,noverlap=N*3//4); return y[N:N+n]
def slow(rate,seed,lo=0.,hi=1.): k=np.random.default_rng(seed).random(int(DUR*rate)+4); return lo+(hi-lo)*np.interp(t*rate,np.arange(len(k)),k)
def norm(x): m=np.abs(x)>1e-4*np.abs(x).max(); return x/np.sqrt((x[m]**2).mean())*.1
L=np.zeros(n); R=np.zeros(n); WL=np.zeros(n); WR=np.zeros(n)                     # dry and what goes to the big space
def put(x,g,pan=0.,wet=.35,nrm=True):
    x=norm(x) if nrm else x; p=pan if isinstance(pan,np.ndarray) else np.full(n,float(pan)); a=(np.clip(p,-1,1)+1)*np.pi/4; l,r=x*db(g)*np.cos(a)*1.414,x*db(g)*np.sin(a)*1.414
    global L,R,WL,WR; L=L+l; R=R+r; WL=WL+l*wet; WR=WR+r*wet
def beast(t0,t1,f,amp,forms,rough,seed,drive=3.,breath=.5,sub=.6):
    """a huge throat: ragged pulses, a second voice an octave below, noise torn by the same pulses"""
    T=t1-t0; f0=np.interp((t-t0)/T,[a for a,_ in f],[b for _,b in f]); A=np.interp((t-t0)/T,[a for a,_ in amp],[b for _,b in amp],left=0,right=0); j=1+.10*rough*(slow(48,seed)-.5)+.07*rough*(slow(130,seed+1)-.5)+.05*(slow(9,seed+2)-.5); ph=np.cumsum(f0*j)/SR
    s=sum(np.sin(2*np.pi*k*ph+k*k*.7)/k**.85 for k in range(1,34) if f0.max()*k<14000); s2=sum(np.sin(np.pi*k*ph+k)/k**.8 for k in range(1,20)); fl=.5+.5*np.sin(2*np.pi*ph*.5); nz=np.random.default_rng(seed+3).normal(size=n); src=s*(1-.5*rough*fl)+sub*s2+breath*nz*(1.2+2.2*np.maximum(np.sin(2*np.pi*ph),0)**2)*rough; src=np.tanh(src*.6); y=.10*src; mv=1+.22*(slow(5,seed+5)-.5)
    for c,bw,g in forms: b,a=signal.iirpeak(c,c/bw,fs=SR); y=y+g*signal.lfilter(b,a,src*mv)
    y=np.tanh(drive*y/np.percentile(np.abs(y[A>.3]),97)*.6)*A*(.72+.28*slow(23,seed+6)); return y
BIG=((190,120,1.),(420,200,1.),(780,300,.7),(1500,500,.38),(2900,900,.20)); LEAN=((520,220,.8),(1150,380,1.),(2100,600,.75),(3600,900,.42),(5600,1500,.16))
def black(a,b,g,pan=-.35,hi=1.,seed=0): put(beast(a,b,((0,46*hi),(.14,86*hi),(.35,98*hi),(.7,74*hi),(1,44*hi)),((0,0),(.07,.8),(.2,1),(.65,.9),(1,0)),BIG,1.,100+seed,3.4,.8,.9),g,pan,.5)
def white(a,b,g,pan=.35,hi=1.,seed=0): put(beast(a,b,((0,150*hi),(.12,340*hi),(.35,455*hi),(.6,400*hi),(1,170*hi)),((0,0),(.05,.9),(.25,1),(.65,.8),(1,0)),LEAN,.75,200+seed,2.6,.55,.55),g,pan,.55)
def growl(a,b,g,pan,f,seed): put(beast(a,b,((0,f),(.4,f*1.25),(1,f*.9)),((0,0),(.15,1),(.8,.8),(1,0)),BIG,1.,300+seed,3.,.9,1.),g,pan,.3)
def hit(t0,g,pan=0.,f=48.,dec=.28,body=300.,seed=0,wet=.5):
    u=np.maximum(t-t0,0); on=t>=t0; b=on*np.sin(2*np.pi*(f*u+f*1.6*.045*(1-np.exp(-u/.045))))*np.exp(-u/dec)*(1-np.exp(-u/.002)); c=shaped(lambda q,tt: bump(q,body,1.3)*np.where(tt>=t0-.004,np.exp(-np.maximum(tt-t0,0)/(dec*.42)),0),400+seed); put(b,g,pan,wet); put(c,g-3,pan,wet)
def whoosh(t0,g,pan,w=.13,c=260,seed=0,c2=None): put(shaped(lambda q,tt: bump(q,c+((c2 or c*2.2)-c)*np.exp(-((tt-t0)/w)**2),.95)*np.exp(-((tt-t0)/w)**2),500+seed),g,pan,.2)
def thunder(t0,g,pan,seed):
    put(shaped(lambda q,tt: (bump(q,1500,1.7)*np.exp(-np.maximum(tt-t0,0)/.07)+.0)*(tt>=t0),600+seed),g-5,pan,.7); r=slow(13,610+seed,.2,1.3); put(shaped(lambda q,tt: bump(q,75,1.2)*np.where(tt>=t0,np.clip((tt-t0)/.05,0,1)*np.exp(-np.maximum(tt-t0,0)/.75),0),620+seed)*r,g,pan,.5)
def flame(a,b,g,pan,tone,seed,tail=.18):
    e=env((0,0),(a-.01,0),(a+.05,1.),(a+.25,.85),(b,1.),(b+.02,.8),(b+tail,0),(10.01,0)) if b+tail<10 else env((0,0),(a-.01,0),(a+.05,1.),(a+.25,.85),(10.01,1.)); tu=slow(15,seed,.5,1.3)*slow(6,seed+1,.75,1.2); fu=slow(34,seed+2,.65,1.2)
    put(shaped(lambda q,tt: bump(q,72*tone,.9)*at(e,tt),seed+3)*slow(11,seed+4,.55,1.3),g,pan*.5,.3); put(shaped(lambda q,tt: (bump(q,(300+280*at(e*tu,tt))*tone,1.05)+.45*bump(q,1250*tone,.85))*at(e,tt)**1.2,seed+5)*tu*fu,g+2,pan,.3); put(shaped(lambda q,tt: bump(q,4300,.9)*at(e,tt)**2,seed+6)*fu,g-11,pan,.2)
    r=np.random.default_rng(seed+7); c=np.zeros(n)
    for s in r.random(int(130*(b-a)))*(b-a)+a:
        i=int(s*SR); q=int(SR*.004*(1+7*r.random()**2)); 
        if i<n-q: c[i:i+q]+=r.normal(size=q)*np.exp(-np.arange(q)/(q/6))*r.random()**2.2
    put(signal.sosfilt(signal.butter(2,[900,7000],'band',fs=SR,output='sos'),c),g-6,pan,.25)
def gravel(a,b,g,pan,seed,rate=260):
    r=np.random.default_rng(seed); c=np.zeros(n)
    for s in a+(b-a)*r.random(int(rate*(b-a)))**1.7:
        i=int(s*SR); q=int(SR*(.004+.03*r.random()**3)); 
        if i<n-q: f=r.uniform(350,3200); c[i:i+q]+=(np.sin(2*np.pi*f*np.arange(q)/SR)*.6+r.normal(size=q)*.6)*np.exp(-np.arange(q)/(q/5))*r.random()**2*(1-(s-a)/(b-a))**.6
    put(signal.sosfilt(signal.butter(2,[180,5200],'band',fs=SR,output='sos'),c),g,pan,.35)
def snap(t0,g,pan,seed): put(shaped(lambda q,tt: (bump(q,1900,1.1)+.7*bump(q,520,.8))*np.where(tt>=t0-.003,np.exp(-np.maximum(tt-t0,0)/.022),0),700+seed),g,pan,.35)
def inhale(a,b,g,pan,c,seed): e=env((0,0),(a,0),(b-.05,1),(b,0),(10.01,0))**1.5; put(shaped(lambda q,tt: (bump(q,c*(1+1.3*np.clip((tt-a)/(b-a),0,1)),.6))*at(e,tt),800+seed)*slow(30,810+seed,.5,1.2),g,pan,.2)
# --------------------------------------------------------------------------------- bed: storm wind, far rumble, low war drums
put(shaped(lambda q,tt: bump(q,260,1.3)+.35*bump(q,900,.7),1)*slow(1.3,2,.35,1.2),-17,.3*np.sin(t*.9),.2); put(shaped(lambda q,tt: bump(q,52,.8),3)*slow(3,4,.5,1.2),-10,0,.1)
for k,(s,g) in enumerate([(0.,-1),(.45,-7),(.9,-3),(1.35,-7),(1.8,1),(2.24,-3)]+[(5.2+.25*j,-3-(j%2)*3) for j in range(8)]+[(7.2,0),(8.6,1),(8.9,-5),(9.2,-1)]):
    u=np.maximum(t-s,0); put((t>=s)*(np.sin(2*np.pi*(52*u+38*.03*(1-np.exp(-u/.03))))*np.exp(-u/.22)+.12*np.sin(2*np.pi*161*u)*np.exp(-u/.05)),g-8,0,.5)
# 1 face-off
growl(.02,.72,-7,-.55,38,1); growl(.35,1.05,-10,.6,70,2); thunder(.90,3,.1,1); black(.74,1.62,5,-.45,1.,1); white(1.10,1.88,2,.5,1.,1); whoosh(.80,-3,-.6,.20,150,1); whoosh(1.18,-4,.6,.17,210,2)
# 2 fire against fire
inhale(1.84,2.22,-3,-.5,420,1); inhale(1.92,2.34,-5,.5,800,2); a,b=cut[1]+.44,fight.BLAST+.03; hit(a,1,-.5,44,.2,380,1); flame(a,b,2,-.55,.92,900); hit(a+.12,-2,.5,60,.16,620,2); flame(a+.12,b,0,.55,1.45,950); growl(a,b,-6,-.4,60,3); e=env((0,0),(2.55,0),(3.5,1),(b,1),(b+.02,0),(10.01,0)); put(shaped(lambda q,tt: bump(q,1500+900*np.clip((tt-2.5),0,1.2),.5)*at(e,tt),20)*slow(42,21,.3,1.3),-6,0,.3)
hit(b,10,0,37,.62,210,3,.8); hit(b+.03,5,0,58,.30,700,4,.7); put(shaped(lambda q,tt: bump(q,170,1.5)*np.where(tt>=b,np.exp(-np.maximum(tt-b,0)/.55),0),22)*slow(16,23,.4,1.2),4,0,.6); gravel(b+.1,b+1.1,-9,0,24,160)
# 3 the leap
whoosh(4.17,2,.45,.15,170,3); hit(4.31,1,.4,50,.2,240,5); gravel(4.31,5.0,-9,.45,25,150); thunder(4.40,-2,.3,2); white(4.36,5.24,5,np.interp(t,[4.3,5.2],[.55,.0]),1.06,2); whoosh(4.62,1,.25,.17,230,4); whoosh(5.02,2,.05,.14,300,5); growl(4.35,5.2,-7,-.5,48,4)
# 4 grapple
hit(5.36,8,0,42,.36,260,6); hit(5.41,2,.25,55,.22,420,7); thunder(5.36,-3,-.2,3); black(5.42,6.05,2,-.3,.92,3); white(5.62,6.2,1,.3,.95,3); growl(5.9,7.2,-3,-.3,52,5); growl(6.0,7.2,-6,.3,92,6)
for k,(s,p) in enumerate(((172/30,.05),(185/30,.1),(197/30,-.1),(208/30,.1))): snap(s,2,p,k); hit(s,-3,p,70,.10,340,8+k); 
black(6.52,7.0,-1,-.25,1.08,4); white(6.88,7.42,3,.25,1.1,4)
for k,s in enumerate((5.42,5.60,5.86,6.08,6.32,6.50,6.80,7.02)): whoosh(s,-4,(-.55,.55)[k%2],.12,(150,210)[k%2],10+k)
gravel(5.4,7.2,-14,0,26,90)
# 5 the throw
black(7.30,7.95,4,-.25,1.12,5); whoosh(7.52,3,0,.12,190,20); hit(229.6/30,7,.1,46,.30,330,14); snap(229.6/30,0,.1,8); white(7.62,8.02,3,np.interp(t,[7.6,8.0],[.15,.6]),1.2,5); whoosh(7.80,-1,.4,.12,240,21); hit(238/30,10,.5,36,.5,190,15,.7); hit(238/30+.05,3,.55,62,.2,520,16); gravel(7.94,9.1,-3,.5,27,330); put(shaped(lambda q,tt: bump(q,520,1.2)*np.where((tt>7.95)&(tt<8.45),np.exp(-np.maximum(tt-7.95,0)/.2),0),28)*slow(60,29,.2,1.3),-3,.55,.3); hit(246/30,1,.6,52,.2,260,17); growl(8.05,8.62,-1,-.35,44,7); growl(8.2,8.6,-9,.55,80,8); thunder(7.70,-3,-.3,4)
# 6 the last breath
inhale(8.70,9.20,2,0,380,3); growl(8.62,9.2,-1,0,40,9); thunder(8.66,-5,.3,5); a=cut[5]+.66; hit(a,6,0,40,.35,300,18,.6); flame(a,10.,6,.0,.86,980); black(a-.05,10.4,3,0,1.05,6); put(shaped(lambda q,tt: bump(q,120+500*np.clip((tt-9.6)/.4,0,1),1.)*np.clip((tt-9.45)/.5,0,1)**2,30),2,0,.2)
for c in (0,):                                                                # footsteps, straight from the animation
    for i in range(6):
        for who,A in enumerate(fight.cast(i)):
            if i==5 and who: continue
            for (ts,k,_) in A.steps:
                if cut[i]+ts<min(10,cut[i]+fight.CUT[i][1]/30): hit(cut[i]+ts,-9 if who==0 else -13,(-.4,.4)[who],(50,64)[who],.11,(170,240)[who],int(ts*1000)%97)
# ---------------------------------------------------------------------------------- open valley echo, then glue and level
def space(x,seed): q=np.arange(int(1.5*SR))/SR; h=np.random.default_rng(seed).normal(size=len(q))*np.exp(-q/.30)*(1-np.exp(-q/.02)); h=signal.sosfilt(signal.butter(1,[160,3200],'band',fs=SR,output='sos'),h); return signal.fftconvolve(x,h/np.sqrt((h*h).sum()))[:n]
S=np.stack([L+.42*space(WL,50),R+.42*space(WR,51)],1); S=signal.sosfiltfilt(signal.butter(2,28,'high',fs=SR,output='sos'),S,axis=0)
m=np.abs(S).max(1); g=signal.sosfiltfilt(signal.butter(1,6,fs=SR,output='sos'),m); S*= (1/np.maximum(g/np.percentile(g,60),.55)**.38)[:,None]; S*=.62/np.percentile(np.abs(S),99.); S=np.tanh(S*1.25)*.86; S*=np.minimum(1,np.minimum(t/.01,(DUR-t)/.06))[:,None]; wavfile.write(sys.argv[1],SR,(S*32767).astype(np.int16))
lv=lambda a,b: 20*np.log10(np.sqrt((S[int(a*SR):int(b*SR)]**2).mean())+1e-9)
for k,a,b in (('black roar',.85,1.4),('white scream',1.3,1.75),('fires',2.6,3.4),('just before blast',3.4,3.55),('blast',3.6,3.8),('leap',4.4,5.0),('impact',5.36,5.6),('grapple',5.8,7.0),('slam',7.65,7.8),('ground crash',7.94,8.2),('inhale',8.8,9.15),('last fire',9.3,9.9)): print(f'{k:18s}{lv(a,b):7.1f} dB')
print('peak',round(float(np.abs(S).max()),3))
