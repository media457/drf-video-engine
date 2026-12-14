# temp mix for the lite cut: clip ambience (1:1 shots only) + procedural SFX (no library, no VO yet)
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from timeline import S,END,BLACK
from prep import FILES
SR=48000; N=int(END*SR); mix=np.zeros((N,2),np.float32)
def load(clip,a,b):
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-to',str(b),'-i',FILES[clip],'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True)
    return np.frombuffer(p.stdout,np.float32).reshape(-1,2).copy()
def put(x,t,g=1.0):
    i=int(t*SR); x=x[:max(0,N-i)]; mix[i:i+len(x)]+=x*g
def fade(x,fi=0.03,fo=0.06):
    n=len(x); a=np.ones(n,np.float32); k=int(fi*SR); a[:k]=np.linspace(0,1,k); k=int(fo*SR); a[n-k:]=np.minimum(a[n-k:],np.linspace(1,0,k)); return x*a[:,None]
db=lambda d:10**(d/20)
LIVE={'IMG_0581':-14,'IMG_0601':-12,'IMG_0607':-12,'IMG_0536':-16,'IMG_0606':-18}
for d in S:
    if d.get('tl') or d.get('ramp'): continue
    if abs((d['b']-d['a'])/d['dur']-1)>0.02: continue
    x=load(d['clip'],d['a'],d['b']); g=LIVE.get(d['clip'],-22 if d['start']<13.6 else -24)
    put(fade(x),d['start'],db(g))
t=np.arange(int(SR*3))/SR; rng=np.random.default_rng(3)
def noise(sec): return rng.normal(0,1,int(sec*SR)).astype(np.float32)
def lp(x,a):
    y=np.empty_like(x); s=0.0
    for i in range(0,len(x),1): pass
    return x
# wind bed 0-13.6 : filtered noise via ffmpeg
def ff(expr_sec,flt):
    p=subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',f'anoisesrc=d={expr_sec}:c=brown:a=0.5:r={SR}','-af',flt,'-ac','2','-f','f32le','-'],capture_output=True)
    return np.frombuffer(p.stdout,np.float32).reshape(-1,2).copy()
wind=ff(13.6,'lowpass=f=700,highpass=f=80,volume=0.9,tremolo=f=0.15:d=0.6')
put(fade(wind,0.8,0.05),0.0,db(-14))
def hit(dur=2.2,f0=55,g=1.0):
    tt=np.arange(int(dur*SR))/SR; f=f0*(1+1.5*np.exp(-tt*18))
    x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.2)+0.35*rng.normal(0,1,len(tt))*np.exp(-tt*25)
    return np.repeat((x*g).astype(np.float32)[:,None],2,1)
put(hit(2.5,48),4.40,db(-4))        # «اليتيم»
put(hit(2.0,60),14.60,db(-6))       # arrival
put(hit(2.6,44),34.30,db(-3))       # «البرد»
put(hit(3.0,50),59.00,db(-6))       # end
for tt_ in (28.9,30.4,33.0): put(hit(0.8,90,0.6),tt_,db(-12))
# reverse riser 11.0 -> 13.6
r=ff(2.6,'highpass=f=300,lowpass=f=6000'); env=np.linspace(0,1,len(r))**3; put(r*env[:,None],11.0,db(-12))
# heartbeat 18.6 -> 28.4, 60 -> 90 bpm, stop at «غائب» ~26.4-27.0
tb=18.6
while tb<28.4:
    if not(26.4<tb<27.1):
        put(hit(0.35,52,1.0),tb,db(-14)); put(hit(0.3,48,0.7),tb+0.22,db(-17))
    bpm=60+30*(tb-18.6)/9.8; tb+=60/bpm
# hard silence
i0,i1=int(BLACK[0]*SR),int(BLACK[1]*SR); mix[i0:i1]=0
pk=np.abs(mix).max(); mix*=0.89/pk if pk>0.89 else 1
out=sys.argv[1]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-16:TP=-1.5','-ar','48000',out],input=mix.tobytes(),check=True)
print('ok',out)
