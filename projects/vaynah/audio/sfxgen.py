# sfxgen.py (Vaynah): original, procedurally designed SFX (no library samples). 48 kHz stereo wavs.
# Every call takes a seed so each placement in the film gets its own variant (no audible repeats).
import numpy as np, os, sys
from scipy.signal import stft, istft, fftconvolve, butter, sosfilt
SR=48000
OUT=os.environ.get('SFX2','/home/user/vaynah/sfx2')
def _env(n,a,r,curve=2.0):
    t=np.linspace(0,1,n); e=np.where(t<a,(t/a)**curve if a>0 else 1,((1-t)/(1-a))**curve); return e
def _bandsweep(x,centers,width_oct=0.9):
    f,t,Z=stft(x,SR,nperseg=2048,noverlap=1536)
    c=np.interp(np.linspace(0,1,Z.shape[1]),np.linspace(0,1,len(centers)),centers)
    lf=np.log2(np.maximum(f,20))[:,None]; m=np.exp(-((lf-np.log2(c)[None,:])/width_oct)**2)
    _,y=istft(Z*m,SR,nperseg=2048,noverlap=1536); return y[:len(x)]
def _ir(sec=2.6,seed=0,damp=4500):
    r=np.random.RandomState(seed); n=int(sec*SR); t=np.arange(n)/SR
    ir=r.randn(2,n)*np.exp(-t/ (sec/5.5)); sos=butter(2,damp,'low',fs=SR,output='sos'); ir=sosfilt(sos,ir)
    ir[:, :int(0.012*SR)]*=np.linspace(0,1,int(0.012*SR)); return ir/np.abs(ir).sum(1,keepdims=True)*6
def _verb(st,wet=0.3,sec=2.6,seed=0):
    ir=_ir(sec,seed); y=np.stack([fftconvolve(st[i],ir[i])[:st.shape[1]+len(ir[i])] for i in range(2)])
    out=np.zeros_like(y); out[:, :st.shape[1]]=st*(1-wet); return out+y*wet
def _pan(m,p0,p1):
    p=np.linspace(p0,p1,len(m)); return np.stack([m*np.cos((p+1)*np.pi/4),m*np.sin((p+1)*np.pi/4)])
def _norm(x,peak=0.8): return x/max(np.abs(x).max(),1e-9)*peak
def _save(name,x):
    import soundfile as sf
    os.makedirs(OUT,exist_ok=True); p=f'{OUT}/{name}.wav'; sf.write(p,_norm(x).T.astype(np.float32),SR); return p
def whoosh(seed,dur=1.1):
    r=np.random.RandomState(seed); n=int(dur*SR); x=r.randn(n)
    lo=r.uniform(250,500); hi=r.uniform(2200,4200)
    y=_bandsweep(x,[lo,lo*1.6,hi,hi*0.7,lo*1.3],r.uniform(0.6,1.0))*_env(n,r.uniform(0.55,0.72),1,2.2)
    d=r.choice([-1,1]); return _save(f'whoosh_{seed}',_verb(_pan(y,-0.7*d,0.7*d),0.25,1.6,seed))
def riser(seed,dur=1.8):
    r=np.random.RandomState(seed); n=int(dur*SR); t=np.arange(n)/SR
    x=_bandsweep(r.randn(n),[300,900,2600,6000],0.8)*(t/dur)**2.4
    base=r.choice([146.8,164.8,196.0,220.0])
    tone=sum(np.sin(2*np.pi*base*k*(1+0.12*(t/dur)**2)*t+r.uniform(0,6))*w for k,w in ((1,0.5),(1.5,0.25),(2,0.2),(3,0.08)))*(t/dur)**3
    m=x*0.8+tone*0.35; st=_pan(m,-0.2,0.2); return _save(f'riser_{seed}',_verb(st,0.35,2.2,seed)[:, :n+int(0.05*SR)])
def sub_hit(seed,dur=2.2):
    r=np.random.RandomState(seed); n=int(dur*SR); t=np.arange(n)/SR
    f=r.uniform(30,38)+r.uniform(22,30)*np.exp(-t/0.09); ph=2*np.pi*np.cumsum(f)/SR
    body=np.sin(ph)*np.exp(-t/r.uniform(0.45,0.7))
    th=_bandsweep(r.randn(n),[900,300,120],0.8)*np.exp(-t/0.06)*0.5
    m=body+th; return _save(f'subhit_{seed}',_verb(np.stack([m,m]),0.22,2.5,seed))
def shimmer(seed,dur=3.0):
    r=np.random.RandomState(seed); n=int(dur*SR); t=np.arange(n)/SR
    notes=[587.3,659.3,739.9,880.0,987.8,1174.7,1318.5,1480.0]   # D major pentatonic area, airy
    m=np.zeros(n)
    for j in range(9):
        f=r.choice(notes)*r.choice([1,2]); t0=r.uniform(0,dur*0.45); k=t>=t0; tt=t[k]-t0
        m[k]+=np.sin(2*np.pi*f*tt)*np.exp(-tt/r.uniform(0.5,1.2))*(1-np.exp(-tt/0.004))*r.uniform(0.15,0.35)*(1+0.3*np.sin(2*np.pi*5*tt))
    st=_pan(m,r.uniform(-0.5,0),r.uniform(0,0.5)); return _save(f'shimmer_{seed}',_verb(st,0.55,3.2,seed))
def swish(seed,dur=0.32):
    r=np.random.RandomState(seed); n=int(dur*SR); x=r.randn(n)
    y=_bandsweep(x,[r.uniform(1500,2500),r.uniform(4000,7000),r.uniform(2500,3500)],0.7)*_env(n,r.uniform(0.25,0.45),1,1.6)
    p=r.uniform(-0.6,0.6); return _save(f'swish_{seed}',_verb(_pan(y,p,-p),0.12,0.8,seed))
def slowdown(seed,dur=1.3):
    r=np.random.RandomState(seed); n=int(dur*SR); t=np.arange(n)/SR
    f=r.uniform(380,520)*np.exp(-t*1.6); ph=2*np.pi*np.cumsum(f)/SR
    tone=np.sin(ph)*0.35*np.exp(-t/0.7)
    no=_bandsweep(r.randn(n),[3000,1200,300],0.8)*_env(n,0.12,1,1.5)*0.7
    m=tone+no; return _save(f'slowdown_{seed}',_verb(_pan(m,0.3,-0.3),0.3,1.8,seed))
def suck(seed,dur=0.9):
    r=np.random.RandomState(seed); n=int(dur*SR); t=np.arange(n)/SR
    no=_bandsweep(r.randn(n),[400,1500,5000],0.7)*(t/dur)**3
    thud=np.zeros(n); k=int(0.85*n); tt=t[k:]-t[k]; thud[k:]=np.sin(2*np.pi*48*tt)*np.exp(-tt/0.08)
    m=no+thud*0.8; return _save(f'suck_{seed}',_verb(np.stack([m,m]),0.2,1.2,seed))
def wind_bed(seed,dur=30.0):
    r=np.random.RandomState(seed); n=int(dur*SR); t=np.arange(n)/SR
    g=0.55+0.45*np.sin(2*np.pi*t/r.uniform(5,8)+r.uniform(0,6))*np.sin(2*np.pi*t/r.uniform(11,17))
    L=_bandsweep(r.randn(n),list(500+350*np.sin(np.linspace(0,9,40))),1.1)*g
    R=_bandsweep(r.randn(n),list(520+330*np.sin(np.linspace(1,10,40))),1.1)*g
    return _save(f'wind_{seed}',np.stack([L,R]))
def heartbeat(seed,dur=12.0,bpm=58):
    r=np.random.RandomState(seed); n=int(dur*SR); t=np.arange(n)/SR; m=np.zeros(n)
    for b in np.arange(0.2,dur,60/bpm):
        for off,a in ((0,1.0),(0.24,0.6)):
            k=t>=b+off; tt=t[k]-(b+off); m[k]+=np.sin(2*np.pi*44*tt)*np.exp(-tt/0.09)*a
    sos=butter(2,120,'low',fs=SR,output='sos'); m=sosfilt(sos,m); return _save(f'heart_{seed}',np.stack([m,m]))
def air_bed(seed,dur=20.0):
    r=np.random.RandomState(seed); n=int(dur*SR); t=np.arange(n)/SR
    L=_bandsweep(r.randn(n),[2500,3200,2800,3500],1.4); R=_bandsweep(r.randn(n),[2700,3000,3300,2600],1.4)
    g=0.7+0.3*np.sin(2*np.pi*t/9.0); return _save(f'air_{seed}',np.stack([L*g,R*g]))
if __name__=='__main__':
    for s in range(1,9): whoosh(s,1.0+0.08*s)
    for s in range(1,7): riser(s,1.5+0.15*s)
    for s in range(1,7): sub_hit(s)
    for s in range(1,7): shimmer(s,2.6+0.2*s)
    for s in range(1,13): swish(s)
    for s in range(1,5): slowdown(s)
    for s in range(1,4): suck(s)
    wind_bed(1,40); wind_bed(2,15); heartbeat(1,30); air_bed(1,45)
    print(sorted(os.listdir(OUT)))
