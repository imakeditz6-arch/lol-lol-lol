"""Original sound design for the fire clip, timed from the animation curves.  usage: fire_sound.py <motion.npz> <out.wav>"""
import sys, numpy as np
from scipy import signal
from scipy.io import wavfile
SR, DUR = 48000, 3.0; n = int(SR*DUR); t = np.arange(n)/SR; rng = np.random.default_rng(3)
T = lambda f: (f-1)/24.                                   # animation frame -> seconds
fire = np.interp(t, T(np.arange(1,73)), np.load(sys.argv[1])['fire'])
db = lambda x: 10**(x/20)
def env(*k): k = np.array(k, float); return np.interp(t, k[:,0], k[:,1])
def bump(f, c, w): return np.exp(-(np.log2(np.maximum(f,1)/c)/w)**2)        # c Hz, w octaves
def shaped(gain, seed):
    """noise whose spectrum follows gain(freqs[:,None], times[None,:])"""
    N = 1024; x = np.random.default_rng(seed).normal(size=n+2*N); f, tt, X = signal.stft(x, SR, nperseg=N, noverlap=N*3//4)
    _, y = signal.istft(X*gain(f[:,None], (tt-N/SR)[None,:]), SR, nperseg=N, noverlap=N*3//4); y = y[N:N+n]; return y
def slow(rate, seed, lo=0., hi=1.):
    k = np.random.default_rng(seed).random(int(DUR*rate)+4); v = signal.resample_poly(np.repeat(k, 1), 1, 1); s = np.interp(t*rate, np.arange(len(k)), v); return lo+(hi-lo)*s
def norm(x): return x/(np.sqrt((x[np.abs(x) > 1e-5]**2).mean())+1e-9)*.1 if np.any(np.abs(x) > 1e-5) else x
at = lambda a, tt: np.interp(tt, t, a)

# 1. inhale: airy, rising, stops dead just before the blast
ie = env((0,0),(T(8),0),(T(14),.45),(T(20),1),(T(21.5),.9),(T(22.4),0),(3,0))**1.5; ic = env((0,650),(T(8),650),(T(21),1900),(3,1900))
inhale = shaped(lambda f, tt: (bump(f, at(ic,tt), .55)+.35*bump(f, 2.4*at(ic,tt), .45)+.05*(f > 300))*at(ie,tt), 1)*(.8+.2*slow(38,2))
# 2. ignition: chest-thump plus a burst of air
ti = T(24.0); u = np.maximum(t-ti,0); on = (t >= ti)
thump = on*np.sin(2*np.pi*(46*u+62*.05*(1-np.exp(-u/.05))))*np.exp(-u/.16)*(1-np.exp(-u/.003))
burst = shaped(lambda f, tt: bump(f, 420, 1.5)*np.where(tt >= ti, np.exp(-(tt-ti)/.13), 0), 4)
# 3. the flame: rumble, roaring body and hiss, all driven by the real fire curve, with turbulence
power = signal.lfilter([1-np.exp(-1/(SR*.035))],[1,-np.exp(-1/(SR*.035))], fire); tail = signal.lfilter([1-np.exp(-1/(SR*.11))],[1,-np.exp(-1/(SR*.11))], fire); fe = np.maximum(power, tail)
tur = slow(17,5,.55,1.25)*slow(7,6,.75,1.2); flut = slow(31,7,.7,1.2)
rumble = shaped(lambda f, tt: bump(f, 85, .9)*at(fe,tt), 8)*slow(11,9,.6,1.3)
body = shaped(lambda f, tt: (bump(f, 330+260*at(fe*tur,tt), 1.0)+.40*bump(f, 1150, .8))*at(fe,tt)**1.2, 10)*tur*flut
hiss = shaped(lambda f, tt: bump(f, 4200, .9)*at(fe,tt)**2, 11)*flut
crack = np.zeros(n)
for s in np.sort(rng.random(150)*1.65+T(24)):
    i = int(s*SR); 
    if i >= n-3000 or rng.random() > .25+.75*fe[i]: continue
    L = int(SR*(.0015+.006*rng.random()**2)*6); q = np.arange(L)/SR; crack[i:i+L] += rng.normal(size=L)*np.exp(-q/(L/SR/6))*rng.random()**2.5*(.35+.65*fe[i])
crack = signal.sosfilt(signal.butter(2,[1100,7500],'band',fs=SR,output='sos'), crack)
# 4. voices: a small creature, so high formants; the roar sits inside the flame
def voice(f0, amp, forms, rough=0., seed=0, breath=.03):
    j = 1+.012*(slow(55,seed+20)-.5)*2+.05*rough*(slow(90,seed+21)-.5); ph = np.cumsum(f0*j)/SR; src = sum(np.sin(2*np.pi*k*ph)/k**1.15 for k in range(1,22) if f0.max()*k < 15000)
    if rough: src = src*(1-.45*rough*(.5+.5*np.sin(np.pi*ph*1.0)))+rough*.25*np.random.default_rng(seed).normal(size=n)
    src = src+breath*np.random.default_rng(seed+1).normal(size=n); y = np.zeros(n)
    for c, bw, g in forms: b, a = signal.iirpeak(c, c/bw, fs=SR); y += g*signal.lfilter(b, a, src)
    return y*amp
rf = env((0,170),(ti,165),(ti+.12,255),(ti+.45,232),(ti+.9,205),(T(53),140),(3,130)); ra = env((0,0),(ti-.01,0),(ti+.05,1),(ti+.5,.85),(ti+.95,.7),(T(52),.25),(T(55),0),(3,0))
roar = np.tanh(2.2*voice(rf, ra, ((880,190,1),(1420,240,.75),(2900,420,.35),(300,140,.5)), .9, 30))
def coo(a, b, p, g): return voice(env(*[(a+(b-a)*x, y) for x, y in p]), g*env((0,0),(a,0),(a+.035,1),(a+(b-a)*.6,.8),(b,0),(3.01,0))**1.3, ((750,220,1),(1550,300,.45),(3100,500,.15)), 0, 40, .015)
hello = coo(.045,.27,((0,470),(.45,690),(1,560)),1.)
happy = coo(2.66,2.785,((0,560),(1,720)),.8)+coo(2.80,2.955,((0,700),(.5,930),(1,860)),1.)
# 5. smoke puff and blink
pt = T(56); puff = shaped(lambda f, tt: bump(f, 900-500*np.clip((tt-pt)/.3,0,1), 1.1)*np.where(tt >= pt, np.clip((tt-pt)/.02,0,1)*np.exp(-np.maximum(tt-pt,0)/.10), 0), 12)
bl = sum(g*(t >= s)*np.sin(2*np.pi*f*np.maximum(t-s,0))*np.exp(-np.maximum(t-s,0)/.012) for s, f, g in ((T(62.8),1250,1),(T(65.6),1650,.8)))

mono = {k: norm(v) for k, v in dict(inhale=inhale, thump=thump, burst=burst, rumble=rumble, body=body, hiss=hiss, crack=crack, roar=roar, hello=hello, happy=happy, puff=puff, blink=bl).items()}
#            level dB, pan (-1 left .. 1 right): the flame shoots to the left of the picture
mix = dict(inhale=(1,.15), thump=(2,0), burst=(1,-.15), rumble=(1,-.1), body=(4,-.3), hiss=(-9,-.45), crack=(-3,-.5), roar=(-2,.12), hello=(2,.1), happy=(2,.1), puff=(-4,-.15), blink=(-15,.1))
L = np.zeros(n); R = np.zeros(n)
for k, (g, p) in mix.items(): a = (p+1)*np.pi/4; L += mono[k]*db(g)*np.cos(a)*1.414; R += mono[k]*db(g)*np.sin(a)*1.414
# a little room, different left and right
def room(x, seed): q = np.arange(int(.30*SR))/SR; h = np.random.default_rng(seed).normal(size=len(q))*np.exp(-q/.065); h = signal.sosfilt(signal.butter(1,[250,5500],'band',fs=SR,output='sos'),h); return signal.fftconvolve(x,h/np.sqrt((h*h).sum()))[:n]
S = np.stack([L+.13*room(L,50), R+.13*room(R,51)],1)
S = signal.sosfiltfilt(signal.butter(2,32,'high',fs=SR,output='sos'), S, axis=0)
S *= .80/np.percentile(np.abs(S[(t>1)&(t<2)]),99.5); S = np.tanh(S*1.15)*.84                          # gentle glue and ceiling
S *= np.minimum(1, np.minimum(t/.012, (DUR-t)/.035))[:,None]                                          # silent edges so the loop never clicks
wavfile.write(sys.argv[2], SR, (S*32767).astype(np.int16))
if __name__ == '__main__':
    seg = lambda a, b: 20*np.log10(np.sqrt((S[int(a*SR):int(b*SR)]**2).mean())+1e-9)
    for k, a, b in (('hello',.05,.25),('inhale',.5,.84),('gap before blast',T(22.7),T(23.7)),('blast',ti,ti+.12),('fire',1.2,2.0),('smoke puff',T(56),T(59)),('happy',2.68,2.94),('last 10 ms',2.99,3.)): print(f'{k:18s}{seg(a,b):7.1f} dB')
    print('peak', round(float(np.abs(S).max()),3))
