import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
# Winter Warm 2 render engine: shots -> remap -> camera -> grade -> overlays
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, subprocess, math, json, os
import camera
W,H=720,1280; FPS=30
DW,DH=792,1408   # decode size (1.1x headroom)
ROOT=FOOTAGE+''
import yaml
PROJ=yaml.safe_load(open(os.environ.get('DRF_PROJECT_FILE') or os.path.join(PROJECT,'project.yaml')))
INFO={str(k).zfill(2):v for k,v in PROJ['clips'].items()}
def P(cid): return ROOT+INFO[cid]
def cl(x,a=0,b=1): return min(max(x,a),b)
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return 0.5-0.5*math.cos(math.pi*x)
def pchip(xs,ys):
    xs=np.array(xs,float); ys=np.array(ys,float); h=np.diff(xs); d=np.diff(ys)/h; n=len(xs)
    m=np.zeros(n)
    if n==2: m[:]=d[0]
    else:
        m[0]=d[0]; m[-1]=d[-1]
        for k in range(1,n-1):
            if d[k-1]*d[k]<=0: m[k]=0
            else:
                w1=2*h[k]+h[k-1]; w2=h[k]+2*h[k-1]; m[k]=(w1+w2)/(w1/d[k-1]+w2/d[k])
    def f(x):
        k=int(np.clip(np.searchsorted(xs,x)-1,0,n-2)); t=(x-xs[k])/h[k]
        h00=2*t**3-3*t**2+1; h10=t**3-2*t**2+t; h01=-2*t**3+3*t**2; h11=t**3-t**2
        return h00*ys[k]+h10*h[k]*m[k]+h01*ys[k+1]+h11*h[k]*m[k+1]
    return f
def decode(path,a,b,fps,interp=False,xoff=0.5):
    # returns frames array covering src [a,b] at fps, cover-cropped to DWxDH
    vf=f"scale={DW}:{DH}:force_original_aspect_ratio=increase,crop={DW}:{DH}:(iw-{DW})*{xoff}:(ih-{DH})/2"
    if interp: vf+=f",minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    else: vf+=f",fps={fps}"
    raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{max(a,0):.3f}','-t',f'{b-a:.3f}','-i',path,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    n=len(raw)//(DW*DH*3); return np.frombuffer(raw[:n*DW*DH*3],np.uint8).reshape(n,DH,DW,3)
# ---------- grade ----------
yy,xx=np.mgrid[0:H,0:W]
VIG=1-0.42*np.clip((np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-H*0.47)/(H*0.6))**2)-0.45)/0.75,0,1)**1.6
rng=np.random.default_rng(7); GR=[(rng.normal(0,1,(H//2,W//2))) for _ in range(6)]
GR=[np.array(Image.fromarray(((g*40+128).clip(0,255)).astype(np.uint8)).resize((W,H),Image.BILINEAR),float)-128 for g in GR]
GRAIN=0.12
PRE={ # sat, contrast, shadow tint, highlight tint, black lift, gain
 'cold': (0.55,1.10,np.array([-6,4,14.]),np.array([-8,0,8.]),6,0.92),
 'work': (0.92,1.12,np.array([-4,2,6.]),np.array([6,3,-4.]),3,1.0),
 'warm': (1.02,1.08,np.array([2,0,-4.]),np.array([14,6,-8.]),3,1.03),
 'dark': (0.8,1.1,np.array([-4,2,10.]),np.array([4,2,-2.]),2,0.95),
 'dir': (0.95,1.05,np.array([-3,1,5.]),np.array([6,3,-3.]),3,1.02)}
def grade(fr,pre,i):
    s,c,st,ht,lift,g=PRE[pre]
    f=fr.astype(np.float32)
    L=(0.299*f[...,0]+0.587*f[...,1]+0.114*f[...,2])[...,None]
    f=L+(f-L)*s
    f=(f-128)*c+128
    w=np.clip(L/255,0,1)
    f=f+st*(1-w)**2+ht*w**2
    f=f*g; f=lift+f*(1-lift/255)
    f=f*VIG[...,None]+GR[i%6][...,None]*GRAIN
    return f
# ---------- shot rendering ----------
class Shot:
    def __init__(s,cid,t0,t1,remap,z=(1.0,1.05),dx=(0,0),dy=(0,0),pre='work',interp=False,fps=60,xoff=0.5,impacts=(),shake=(),whip_in=0,bumps=(),handheld=0,follow=0,mblur=0,parallax=0,seed=0):
        s.__dict__.update(locals()); s.F=None
    def load(s):
        a=min(v for _,v in s.remap)-0.05; b=max(v for _,v in s.remap)+0.1
        s.a=a; s.F=decode(P(s.cid),a,b,s.fps,s.interp is True,s.xoff); s.f=pchip([k for k,_ in s.remap],[v for _,v in s.remap])
        cm=PROJ.get('color_match',{}).get(s.cid) if (PROJ.get('color_match_on') or os.environ.get('DRF_COLOR_MATCH')=='1') else None
        if cm: s.F=camera.lab_transfer(s.F,cm)
        s.path=camera.track_path(s.F,s.fps) if s.follow else None
        if s.parallax: s.D=camera.depth(s.F[len(s.F)//2],key=(s.cid,a))
    def src(s,t):
        for ti,hold in s.impacts:     # freeze frames at impact
            if ti<=t<ti+hold: return s.f(ti)
            if t>=ti+hold: t=t-hold
        return s.f(t)
    def frame(s,t,i):
        st=s.src(t); fi=(st-s.a)*s.fps; k=int(np.floor(fi)); w=fi-k
        k=int(np.clip(k,0,len(s.F)-1)); k2=min(k+1,len(s.F)-1)
        if s.interp=='flow' and 0.04<w<0.96: img=camera.flow_mix(s.F,k,k2,w,key=(s.cid,s.a))
        else: img=s.F[k].astype(np.float32)*(1-w)+s.F[k2].astype(np.float32)*w if w>0.02 else s.F[k].astype(np.float32)
        if s.mblur:                      # shutter blur proportional to source speed
            sp=abs(s.f(t+1/60)-s.f(t-1/60))*30
            span=s.mblur*sp*s.fps/30
            if span>1.2:
                ks=np.clip(np.round(fi-np.linspace(0,span,int(min(span,8))+2)).astype(int),0,len(s.F)-1)
                img=np.mean([s.F[q].astype(np.float32) for q in ks],axis=0)*0.85+img*0.15
        if s.parallax:
            u0=(t-s.t0)/(s.t1-s.t0); img=camera.parallax(img,s.D,s.parallax*(u0-0.5)*2,s.parallax*0.25*(u0-0.5)*2)
        u=(t-s.t0)/(s.t1-s.t0); e=eio(u)
        z=s.z[0]+(s.z[1]-s.z[0])*e; ox=s.dx[0]+(s.dx[1]-s.dx[0])*e; oy=s.dy[0]+(s.dy[1]-s.dy[0])*e
        sx=sy=0
        for ti,hold in s.impacts:
            d=t-ti
            if 0<=d<0.45: z*=1+0.045*math.exp(-d*7); sx+=14*math.exp(-d*9)*math.sin(d*90); sy+=10*math.exp(-d*9)*math.cos(d*77)
        for tb in s.bumps:
            d=t-tb
            if 0<=d<0.4: z*=1+0.03*math.exp(-d*9)
        for ti,amp in s.shake:
            d=t-ti
            if 0<=d<0.5: sx+=amp*math.exp(-d*8)*math.sin(d*70); sy+=amp*0.7*math.exp(-d*8)*math.cos(d*63)
        if s.handheld:
            hx,hy,hz=camera.handheld(t,s.handheld,s.seed or hash(s.cid)%97); sx+=hx; sy+=hy; z*=hz
        if s.path:
            j=int(np.clip(round(fi),0,len(s.path)-1)); _,px,py=s.path[j]
            sx+=-px*s.follow*W/DW; sy+=-py*s.follow*H/DH
        return img,z,ox+sx,oy+sy
def place(img,z,ox,oy):
    zz=z*W/DW*1.1/1.1  # z=1 => full decoded frame mapped to output scaled cover
    cw=DW/ z; ch=DH/ z
    cx=DW/2-ox*DW/W; cy=DH/2-oy*DH/H
    x0=cl(cx-cw/2,0,DW-cw); y0=cl(cy-ch/2,0,DH-ch)
    im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).resize((W,H),Image.BILINEAR,box=(x0,y0,x0+cw,y0+ch))
    return np.array(im,np.float32)
def hblur(f,amt):
    if amt<1: return f
    n=6; acc=np.zeros_like(f)
    for k in range(n): acc+=np.roll(f,int((k/(n-1)-0.5)*amt),axis=1)
    return acc/n
