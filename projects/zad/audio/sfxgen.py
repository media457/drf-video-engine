# procedural cinematic SFX layers (stereo 48k): sub booms, designed whooshes, risers, reverse swells, shimmer, pops, heartbeat, wind
import numpy as np,scipy.signal as sg,soundfile as sf,os
SR=48000; O='/home/user/zad/sfx2/'; rng=np.random.default_rng(11)
def env(n,a,d,curve=3): t=np.linspace(0,1,n); e=np.minimum(t/max(a,1e-4),1)*np.exp(-t*curve/max(d,1e-3)); return e
def bp(x,lo,hi,o=2): b,a=sg.butter(o,[lo/(SR/2),hi/(SR/2)],'band'); return sg.lfilter(b,a,x)
def lp(x,f,o=2): b,a=sg.butter(o,f/(SR/2)); return sg.lfilter(b,a,x)
def hp(x,f,o=2): b,a=sg.butter(o,f/(SR/2),'high'); return sg.lfilter(b,a,x)
def verb(x,size=1.8,mix=0.35):
    n=int(SR*size); ir=rng.normal(0,1,n)*np.exp(-np.linspace(0,7,n)); ir=lp(ir,6000); ir/=np.abs(ir).sum()**0.5*8
    w=sg.fftconvolve(x,ir); d=np.concatenate([x,np.zeros(len(w)-len(x))]); return d*(1-mix)+w*mix*3
def st(x,pan=0.0,width=0.0):
    l=x*(1-pan)**0.5; r=x*(1+pan)**0.5
    if width>0: k=int(SR*0.011); r=np.concatenate([np.zeros(k),r[:-k]])*1.0; l=l*(1-width*0.2)
    return np.stack([l,r],1)
def save(n,x,peak=0.9):
    x=x if x.ndim==2 else st(x); x=x/np.abs(x).max()*peak; sf.write(O+n,x.astype(np.float32),SR)
def sweep_noise(n,f0,f1,q=0.35):
    x=rng.normal(0,1,n); out=np.zeros(n); blk=1024
    for i in range(0,n,blk):
        u=i/n; f=f0*(f1/f0)**u; lo=max(30,f*(1-q)); hi=min(SR/2-100,f*(1+q)); out[i:i+blk]=bp(x[i:i+blk+0],lo,hi)[:len(out[i:i+blk])]
    return lp(out,12000)
# 1 sub boom (big impact): pitch-dropping sine + click + noise burst + long tail
def boom(dur=3.5,f0=70,f1=28,click=1.0):
    n=int(SR*dur); t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t*6); ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)*np.exp(-t*1.4)*1.0+np.sin(2*ph)*np.exp(-t*4)*0.25
    nb=lp(rng.normal(0,1,n),900)*np.exp(-t*9)*0.6*click; cl=hp(rng.normal(0,1,n),2500)*np.exp(-t*90)*0.35*click
    return verb(np.tanh((s+nb+cl)*1.6),2.6,0.30)
save('boom_big.wav',boom()); save('boom_mid.wav',boom(2.2,85,38,0.7)); save('boom_soft.wav',boom(2.0,60,32,0.3))
# 2 designed whoosh: swept band noise, fast-in slow-out envelope, doppler pan + sub thump at peak
def whoosh(dur=0.9,f0=250,f1=3200,peak=0.55,sub=0.5,pan=True):
    n=int(SR*dur); t=np.linspace(0,1,n)
    e=np.where(t<peak,(t/peak)**2.2,np.exp(-(t-peak)/(1-peak)*4)); x=sweep_noise(n,f0,f1)*e
    x2=sweep_noise(n,f0*0.5,f1*0.4,0.5)*e*0.6
    tt=np.arange(n)/SR; s=np.sin(2*np.pi*(55-20*t)*tt)*np.exp(-np.maximum(t-peak,0)*14)*(t>peak*0.9)*sub
    m=x+x2+s
    if pan:
        p=np.clip((t-0.5)*1.6,-0.9,0.9); return np.stack([m*np.sqrt((1-p)/2)*1.4,m*np.sqrt((1+p)/2)*1.4],1)
    return st(m)
for k,(d,f0,f1,pk) in enumerate([(0.7,300,4200,0.6),(0.9,200,2800,0.55),(1.1,160,2200,0.6),(0.6,400,5000,0.65)]):
    w=whoosh(d,f0,f1,pk); save(f'whoosh{k}.wav',np.stack([verb(w[:,0],1.0,0.25),verb(w[:,1],1.0,0.25)],1))
# 3 zoom-through: long rising sweep into a thump
w=whoosh(1.2,120,6000,0.78,0.9); save('zoomthru.wav',np.stack([verb(w[:,0],1.4,0.3),verb(w[:,1],1.4,0.3)],1))
# 4 spin: whoosh with tremolo (rotation)
n=int(SR*1.0); t=np.linspace(0,1,n); x=sweep_noise(n,300,2500)*np.sin(np.pi*t)**1.5*(0.6+0.4*np.sin(2*np.pi*(6+10*t)*t))
save('spin.wav',np.stack([x*(0.5+0.5*np.sin(2*np.pi*7*t)),x*(0.5-0.5*np.sin(2*np.pi*7*t))],1))
# 5 riser (into silence): noise + detuned saws rising, ends abruptly
def riser(dur=3.0):
    n=int(SR*dur); t=np.linspace(0,1,n); tt=np.arange(n)/SR
    f=110*2**(t*2.2); ph=2*np.pi*np.cumsum(f)/SR
    tone=sum(sg.sawtooth(ph*r) for r in (1,1.007,0.993,2.0))*0.15; tone=lp(tone,3000)
    no=sweep_noise(n,400,9000,0.6)
    return (tone+no*0.8)*t**2.4
save('riser3.wav',riser(3.0)); save('riser1.wav',riser(1.0))
# 6 reverse swell (reversed reverb of a hit) for reveals
h=np.zeros(int(SR*0.05)); h[0]=1; h=bp(rng.normal(0,1,len(h)),800,6000)*np.exp(-np.linspace(0,6,len(h)))
rv=verb(np.concatenate([h,np.zeros(SR)]),2.2,0.95)[::-1]; save('revswell.wav',rv)
# 7 shimmer (light): bell partials with slow attack and reverb
def shimmer(dur=2.2,base=880):
    n=int(SR*dur); tt=np.arange(n)/SR; x=sum(np.sin(2*np.pi*base*r*tt+rng.uniform(0,6))*a for r,a in ((1,1),(2.01,0.5),(3.03,0.3),(4.2,0.2),(5.4,0.12)))
    x*=env(n,0.18,0.8,3)*(1+0.3*np.sin(2*np.pi*5*tt)); return verb(x,2.5,0.5)
save('shimmer_hi.wav',shimmer(2.2,1320)); save('shimmer_lo.wav',shimmer(2.6,660))
# 8 stop-motion pop: soft body thump + tiny click
def pop(f=180):
    n=int(SR*0.35); tt=np.arange(n)/SR; x=np.sin(2*np.pi*f*tt*(1-tt*1.5))*np.exp(-tt*28)+hp(rng.normal(0,1,n),3000)*np.exp(-tt*300)*0.4
    return verb(x,0.6,0.2)
for k,f in enumerate([170,190,160,210,180,200,175,215,185,150]): save(f'pop{k}.wav',pop(f),0.8)
# 9 grid stage hits: tight punch + glassy tick, growing
def gridhit(sz):
    n=int(SR*1.4); tt=np.arange(n)/SR; p=np.sin(2*np.pi*(90-40*tt)*tt)*np.exp(-tt*(10-3*sz))*(0.6+0.3*sz)
    tick=sum(np.sin(2*np.pi*f*tt) for f in (2400,3610,5200))*np.exp(-tt*25)*0.25
    return verb(p+tick+hp(rng.normal(0,1,n),4000)*np.exp(-tt*80)*0.2,1.5,0.3)
for k in range(3): save(f'grid{k}.wav',gridhit(k))
# 10 heartbeat (lub-dub), 12 s accelerating 62->84 bpm
n=int(SR*12); hb=np.zeros(n); t0=0.0
while t0<11.5:
    bpm=62+22*t0/11.5; per=60/bpm
    for off,a in ((0,1),(0.28,0.7)):
        i=int((t0+off)*SR); m=int(SR*0.25)
        if i+m<n: tt=np.arange(m)/SR; hb[i:i+m]+=np.sin(2*np.pi*48*tt)*np.exp(-tt*22)*a
    t0+=per
save('heartbeat.wav',lp(hb,200))
# 11 wind bed + cloth flutter
n=int(SR*20); t=np.arange(n)/SR; x=rng.normal(0,1,n)
gust=0.55+0.45*np.sin(2*np.pi*0.11*t)*np.sin(2*np.pi*0.047*t+1)
w=lp(x,700)*gust+bp(x,900,2400)*gust**3*0.25
fl=bp(rng.normal(0,1,n),150,900)*np.clip(np.sin(2*np.pi*3.1*t+np.sin(2*np.pi*0.3*t)*3),0,1)**6*(gust>0.7)*0.6
save('wind_bed.wav',np.stack([w+fl*0.8,np.roll(w,4000)+fl],1),0.7)
# 12 warm pad for the arrival/outro (soft fifth drone with slow swell)
n=int(SR*14); tt=np.arange(n)/SR
pad=sum(np.sin(2*np.pi*f*tt+np.sin(2*np.pi*0.2*tt)*0.4)*a for f,a in ((110,1),(165,0.6),(220,0.4),(330,0.15)))
pad=lp(pad,1500)*np.minimum(tt/3,1)*np.minimum((14-tt)/3,1); save('pad_warm.wav',verb(pad,3,0.4),0.6)
print('ok',len(os.listdir(O)))
