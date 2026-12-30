"""Original sound for the build video, all timed from the build itself.  usage: build_sound.py <fire.wav> <out.wav> <window frames>"""
import sys, re, numpy as np
from scipy import signal
from scipy.io import wavfile
SR = 48000; NW = int(sys.argv[3]); T0 = NW/24; DUR = T0+3; n = int(round(SR*DUR)); L, R = np.zeros(n), np.zeros(n); rng = np.random.default_rng(5)
src = open('/home/user/blender-on-claude-computer/dragon/scripts/grow.py').read(); TIMES = eval(re.search(r'TIMES = (dict\(.*?\)\n)', src, re.S).group(1))
db = lambda x: 10**(x/20); note = lambda k: 261.63*2**(([0,2,4,7,9][k % 5]+12*(k//5))/12)          # C major pentatonic, so everything fits together
def put(x, t, g=0., pan=0.):
    i = int(round((t-1/24)*SR)); i = max(i, 0); x = x[:max(n-i,0)]; a = (pan+1)*np.pi/4; L[i:i+len(x)] += x*db(g)*np.cos(a)*1.414; R[i:i+len(x)] += x*db(g)*np.sin(a)*1.414
def T(d): return np.arange(int(d*SR))/SR
def fade(x, a=.004, b=.02): k = np.arange(len(x))/SR; return x*np.minimum(1, np.minimum(k/a, (len(x)/SR-k)/b))
def band(d, lo, hi, seed=0): x = np.random.default_rng(seed).normal(size=int(d*SR)); return signal.sosfilt(signal.butter(2,[lo,hi],'band',fs=SR,output='sos'), x)
def bloop(f0, f1, d):
    t = T(d); u = t/d; f = f0*(f1/f0)**(u**.8); f = f*(1+.02*np.sin(2*np.pi*11*t)); ph = 2*np.pi*np.cumsum(f)/SR; e = np.sin(np.pi*np.minimum(u*1.02,1))**.7
    sq = band(d, 250, 1400, int(f0)); sq = sq/np.abs(sq).max()*(.5+.5*np.sin(2*np.pi*17*t))**2
    return fade((np.sin(ph)+.25*np.sin(2*ph)+.10*np.sin(3*ph)+.22*sq)*e)*.30
def popn(f, d=.09): t = T(d); return fade(np.sin(2*np.pi*(f*t+f*.030*(1-np.exp(-t/.012))))*np.exp(-t/.022), .001, .01)*.5
def pluck(f, d=.5, bright=1.): t = T(d); return fade((np.sin(2*np.pi*f*t)*np.exp(-t/.17)+.35*bright*np.sin(2*np.pi*3.93*f*t)*np.exp(-t/.045)+.12*bright*np.sin(2*np.pi*9.2*f*t)*np.exp(-t/.015)), .001, .05)*.35
def whoosh(d, c0, c1, seed, peak=.55):
    t = T(d); u = t/d; x = np.random.default_rng(seed).normal(size=len(t)); f, tt, X = signal.stft(x, SR, nperseg=1024); c = c0*(c1/c0)**np.clip(tt/d,0,1); X *= np.exp(-(np.log2(np.maximum(f,1)[:,None]/c[None])/.6)**2)
    _, y = signal.istft(X, SR, nperseg=1024); y = y[:len(t)]; y = np.pad(y,(0,len(t)-len(y))); e = np.where(u < peak, (u/peak)**2, ((1-u)/(1-peak))**1.5); return y/np.abs(y).max()*e*.5
def click(seed): t = T(.12); return fade((np.sin(2*np.pi*170*t)*np.exp(-t/.020)+.5*band(.12,1800,7000,seed)/3*np.exp(-t/.004)), .0005, .02)*.6
# the clay body, each part a little higher than the last
for i, (k, (a, d)) in enumerate(TIMES.items()): f = note(i)*.5; put(bloop(f*.62, f*1.25, d+.06), a+1/24, -3 if i else 0, .35*np.sin(i*1.7))
for i in range(14): put(pluck(note(15+i%5)*1.0, .10, .3), 7.05+i*.040, -17, -.6+i*.09)                 # grid sweep
for t, p, k in ((7.65,.25,4),(7.80,-.25,6)): put(popn(note(k)*1.4,.11), t, 4, p)                       # eyes
for t, p in ((8.05,.2),(8.15,-.2)): put(whoosh(.16, 900, 2600, int(t*100)), t, -7, p)                  # brows
put(bloop(330, 210, .22), 8.35, -4); [put(pluck(note(17+i),.45), t, -7, p) for i, (t, p) in enumerate(((8.60,.2),(8.70,-.2)))]
for t, p, f in ((8.85,.3,392),(9.0,-.3,440)): put(bloop(f, f*2.2, .36), t, -6, p)                      # horns
for i in range(14): put(popn(1500+90*(i % 5),.04), 9.40+i*.030, -7, -.5 if i < 4 else .5 if i < 8 else 0)     # claws
for i in range(19): put(pluck(note(5+i*2//3),.42), 10.05+i*.045, -5, .5*np.sin(i*.33))                 # spikes: notes run up the back
put(popn(420,.12), 10.92, 3, .4)
put(whoosh(.75, 260, 1300, 7), 11.12, 5, .1); put(whoosh(.30, 900, 300, 8, .25), 11.62, 3, -.1); thud = T(.25); put(fade(np.sin(2*np.pi*(70*thud+1.2*(1-np.exp(-thud/.03))))*np.exp(-thud/.06))*.5, 11.66, 0)
t = T(1.75); sh = sum(np.sin(2*np.pi*note(k)*t+k)*np.clip(t/1.3-j*.13,0,1)*g for j, (k, g) in enumerate(((5,.5),(7,.45),(9,.4),(10,.35),(12,.3)))); put(fade(sh*np.minimum(1,(1.75-t)/.5)*.13, .1, .3), 12.50, 1)   # colour rising
for i in range(30): put(pluck(note(15+int(rng.integers(0,6))+i//6),.30,.4), 12.55+i*.047+rng.random()*.02, -15, rng.uniform(-.8,.8))
for i, a in enumerate((14.20,14.45,14.70,14.85,15.05)): put(click(20+i), a, 3, (-.5,.5,-.6,.6,0)[i]); put(pluck(note(5+[0,2,3,5,7][i])*.5,.7,.5), a, -4)
put(whoosh(.62, 300, 3800, 31, .86), T0-.50, 6)                                                        # zoom into the picture
# light kalimba bed under the build, 120 bpm, fades out at the zoom
for i in range(int((T0-.3)/.25)):
    a = .30+i*.25; ch = ((0,2,3,5),(4,5,7,9),(3,5,7,8),(1,3,5,7))[(i//8) % 4]
    if i % 8 in (0,2,3,5,6): put(pluck(note(ch[(i*3) % 4]),.55,.35), a, -15-2*(i % 2), .3*np.sin(i))
    if i % 8 in (0,4): put(pluck(note(ch[0])*.5,.8,.1), a, -10)
fs, fw = wavfile.read(sys.argv[1]); fw = fw/32768.
def room(x, seed): q = T(.35); h = np.random.default_rng(seed).normal(size=len(q))*np.exp(-q/.08); h = signal.sosfilt(signal.butter(1,[300,6000],'band',fs=SR,output='sos'),h); return signal.fftconvolve(x,h/np.sqrt((h*h).sum()))[:n]
S = np.stack([L+.16*room(L,1), R+.16*room(R,2)],1); S = signal.sosfiltfilt(signal.butter(2,35,'high',fs=SR,output='sos'), S, axis=0); i0 = int(round(T0*SR))
S *= .62/np.percentile(np.abs(S[:i0]), 99.7); S = np.tanh(S*1.05)*.86
S[i0:] *= np.linspace(1,0,n-i0)[:,None]**3; m = min(len(fw), n-i0); S[i0:i0+m] += fw[:m]; S = np.clip(S, -.93, .93)
k = np.arange(n)/SR; S *= np.minimum(1, np.minimum(k/.006, (DUR-k)/.03))[:,None]; wavfile.write(sys.argv[2], SR, (S*32767).astype(np.int16))
lv = lambda a, b: 20*np.log10(np.sqrt((S[int((a-1/24)*SR):int((b-1/24)*SR)]**2).mean())+1e-9)
for nme, a, b in (('ball',.04,.45),('body',1,3),('arms/tail',3.4,5),('face',5.5,6.6),('grid',7.05,7.6),('eyes',7.65,7.95),('horns',8.85,9.35),('claws',9.4,9.85),('spikes',10.05,10.95),('wings',11.2,11.9),('colours',12.6,14),('lights',14.2,15.2),('zoom',15.2,15.6),('fire',T0+1.2,T0+2)): print(f'{nme:10s}{lv(a,b):7.1f} dB')
print('peak', round(float(np.abs(S).max()),3), 'length', round(n/SR,3))
