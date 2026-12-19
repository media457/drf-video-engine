import numpy as np,sys,wave
sys.path.insert(0,'/home/user/zad/tpl')
SR=48000; T=77.0; out=np.zeros(int(SR*T),np.float32)
def bez(x1,y1,x2,y2):
    def f(x):
        x=min(max(x,0),1); lo,hi=0.0,1.0
        for _ in range(28):
            m=(lo+hi)/2; bx=3*(1-m)**2*m*x1+3*(1-m)*m*m*x2+m**3
            lo,hi=(m,hi) if bx<x else (lo,m)
        m=(lo+hi)/2; return 3*(1-m)**2*m*y1+3*(1-m)*m*m*y2+m**3
    return f
CNT=bez(0.45,0.0,0.12,1.0); rng=np.random.default_rng(3)
def click(t,g,f=2600):
    n=int(0.012*SR); tt=np.arange(n)/SR
    c=(np.sin(2*np.pi*f*tt)*0.6+rng.normal(0,0.4,n))*np.exp(-tt/0.0025)
    i=int(t*SR); out[i:i+n]+=c*g
def ding(t,g):
    n=int(0.9*SR); tt=np.arange(n)/SR
    c=sum(np.sin(2*np.pi*f*tt)*a for f,a in ((1760,1),(2640,0.5),(3520,0.25)))*np.exp(-tt/0.25)
    i=int(t*SR); out[i:i+n]+=c*g
def counter(t0,dur,g=0.10):
    last=-1
    for k in range(int(dur*200)+1):
        t=t0+k/200; v=int(round(100*CNT(k/200/dur)))//5
        if v!=last: click(t,g*(0.6+0.4*rng.random()),2400+rng.integers(-200,200)); last=v
    ding(t0+dur,g*0.35)
import cap
for g in cap.GROUPS:
    for L in g['lines']:
        w=L['text'].split()
        if '100' in w: s0=L['tim'][w.index('100')][0]; counter(s0-0.1,0.85)
counter(3.60,0.70,0.08); counter(3.70,0.70,0.08)
pk=np.abs(out).max(); out=out/max(pk,1)*0.5
with wave.open(sys.argv[1],'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
print('ok')
