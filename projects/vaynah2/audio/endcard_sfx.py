# endcard_sfx.py (Vaynah): original sound design for the 7 s 3D logo outro (endcard2.py). No library samples.
# Cues follow the picture: disc swings in (0.35-2.25), hands slide L/R (1.05/1.15), crescent turns (1.45),
# star ignites (2.35), lock + shockwave + god rays (2.55), light sweep (3.5-4.6), star glint (5.0), fade (5.9-7.0).
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(__file__))
from sfxgen import SR,_env,_bandsweep,_verb,_pan,_norm
import soundfile as sf
OUT=sys.argv[1] if len(sys.argv)>1 else '/home/user/vaynah/endcard2.wav'
HUMS='/mnt/project-files/winter-warm-2/audio/hums.mp3'
DUR=7.0; N=int(DUR*SR); mix=np.zeros((2,N+SR*3))
r=np.random.RandomState(42)
def put(st,at,g):
    i=int(at*SR); st=st[:, :mix.shape[1]-i]; mix[:, i:i+st.shape[1]]+=st*g
def T(d): return np.arange(int(d*SR))/SR
# 1) bed: a low, warm drone (D) that swells under everything, plus air
t=T(DUR); env=np.clip(t/2.2,0,1)**1.5*np.clip((DUR-t)/1.3,0,1)
dr=sum(np.sin(2*np.pi*f*t+r.uniform(0,6))*w for f,w in ((73.4,0.5),(110,0.25),(146.8,0.18),(220,0.06)))*(1+0.15*np.sin(2*np.pi*0.3*t))
air=_bandsweep(r.randn(len(t)),[1800,2600,2200],1.2)*0.35
put(_pan(dr*env*0.55,-0.1,0.1)+np.stack([air*env,np.roll(air,900)*env]),0,0.5)
# 2) disc swing: long airy pass, right to centre, pitched with the turn
d=1.9; n=int(d*SR); x=_bandsweep(r.randn(n),[300,700,2400,1200,500],0.8)*_env(n,0.55,1,2)
put(_verb(_pan(x,0.8,0.0),0.3,1.8,1),0.30,0.35)
# 3) hands: two soft cloth-air passes from each side, slightly offset
for at,p,sd in ((1.02,-0.9,2),(1.12,0.9,3)):
    n=int(1.2*SR); x=_bandsweep(np.random.RandomState(sd).randn(n),[600,1500,3200,1800],0.7)*_env(n,0.6,1,2.2)
    put(_verb(_pan(x,p,p*0.15),0.25,1.2,sd),at,0.22)
# 4) crescent turns: a rising glassy tone
d=1.1; tt=T(d); f=520*(1+0.5*(tt/d)**2); ph=2*np.pi*np.cumsum(f)/SR
g=np.sin(ph)*0.5+np.sin(2*ph)*0.18; g*=(tt/d)**1.5*np.exp(-np.maximum(tt-d*0.9,0)/0.05)
put(_verb(_pan(g,-0.2,0.2),0.5,2.2,4),1.45,0.12)
# 5) riser into the lock (noise + harmonic tone), ends exactly at 2.55
d=1.6; tt=T(d); x=_bandsweep(r.randn(len(tt)),[400,1200,3500,7000],0.8)*(tt/d)**2.6
tone=sum(np.sin(2*np.pi*146.8*k*(1+0.08*(tt/d)**2)*tt)*w for k,w in ((1,0.4),(1.5,0.2),(2,0.15)))*(tt/d)**3
put(_pan(x*0.7+tone*0.3,-0.3,0.3),2.55-d,0.30)
# 6) star ignites: a crystal bell (inharmonic partials) with a long tail
tt=T(3.0); bell=sum(np.sin(2*np.pi*1318.5*k*tt)*np.exp(-tt/(1.4/k))*w for k,w in ((1,0.5),(2.76,0.22),(5.4,0.1),(8.9,0.05)))
bell*=1-np.exp(-tt/0.002); put(_verb(_pan(bell,0.35,0.25),0.55,3.0,6),2.33,0.16)
# 7) LOCK: deep sub impact + body thump + bright transient + reverse-air shockwave
tt=T(2.6); fq=32+34*np.exp(-tt/0.08); sub=np.sin(2*np.pi*np.cumsum(fq)/SR)*np.exp(-tt/0.75)
thump=_bandsweep(r.randn(len(tt)),[900,250,90],0.8)*np.exp(-tt/0.07)*0.6
crack=_bandsweep(r.randn(len(tt)),[6000,4000],0.6)*np.exp(-tt/0.015)*0.25
m=sub+thump+crack; put(_verb(np.stack([m,m]),0.25,3.0,7),2.55,0.75)
d=1.4; n=int(d*SR); wave=_bandsweep(r.randn(n),[3500,1500,500],0.9)*_env(n,0.04,1,1.6)
put(_verb(np.stack([wave,np.roll(wave,1200)]),0.4,2.4,8),2.57,0.30)
# 8) warm choral "aah" (hums) blooms after the lock, very low
try:
    import subprocess
    raw=subprocess.run(['ffmpeg','-v','error','-ss','4','-t','5','-i',HUMS,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    h=np.frombuffer(raw,np.float32).reshape(-1,2).T.copy(); n=h.shape[1]; e=np.clip(np.arange(n)/SR/0.8,0,1)*np.clip((n/SR-np.arange(n)/SR)/1.8,0,1)
    put(h*e/max(np.abs(h).max(),1e-6),2.45,0.22)
except Exception as ex: print('hums skipped',ex)
# 9) light sweep across the seal: airy shimmer moving left to right
d=1.3; n=int(d*SR); x=_bandsweep(r.randn(n),[5000,8000,6000],0.5)*np.sin(np.pi*np.arange(n)/n)**2
tt=T(d); sh=sum(np.sin(2*np.pi*f*tt)*np.exp(-tt/0.9)*0.1 for f in (1760,2217,2637))*(tt>0.25)
put(_verb(_pan(x*0.6+sh,-0.7,0.7),0.5,2.4,9),3.45,0.14)
# 10) second star glint: small high chime
tt=T(2.0); c=np.sin(2*np.pi*2637*tt)*np.exp(-tt/0.6)*(1-np.exp(-tt/0.002))+np.sin(2*np.pi*3951*tt)*np.exp(-tt/0.3)*0.3
put(_verb(_pan(c,0.3,0.3),0.6,2.4,10),4.98,0.07)
out=mix[:, :N]; fo=int(0.6*SR); out[:, -fo:]*=np.linspace(1,0,fo)
out=_norm(out,0.89); sf.write(OUT,out.T.astype(np.float32),SR); print(OUT)
