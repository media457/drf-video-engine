# endcard.py (Vaynah): textless logo end card, 1080x1920 30 fps, 6.5 s.
# Deep green field with drifting light; the seal's ring draws itself (clockwise sweep), the centre rises in with a
# soft scale settle, a warm light sweep crosses the seal, a slow glow breathes, then a gentle fade.
import numpy as np, cv2, math, subprocess, sys
from PIL import Image
W,H,FPS,DUR=1080,1920,30,6.5
OUT=sys.argv[1] if len(sys.argv)>1 else '/home/user/vaynah/endcard.mp4'
LOGO='/mnt/project-files/vaina/brand/logo-original.png'
def cl(x,a=0.,b=1.): return min(max(x,a),b)
def eio(x): x=cl(x); return 0.5-0.5*math.cos(math.pi*x)
def eout(x): x=cl(x); return 1-(1-x)**3
lg=np.array(Image.open(LOGO).convert('RGBA')).astype(np.float32)/255.
S=640; lg=cv2.resize(lg,(S,S),interpolation=cv2.INTER_AREA)
rgb=lg[...,:3]; al=lg[...,3:]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
cx,cy=W/2,H*0.47
r=np.hypot(xx-cx,yy-cy)
bg0=np.stack([np.full((H,W),c,np.float32) for c in (6,24,15)],-1)
bg1=np.stack([np.full((H,W),c,np.float32) for c in (18,66,40)],-1)
vign=np.clip(1-(r/(0.95*H))**1.6,0,1)[...,None]
ly,lx=np.mgrid[0:S,0:S].astype(np.float32)
ang=(np.degrees(np.arctan2(lx-S/2,-(ly-S/2)))+360)%360          # 0 at top, clockwise
lr=np.hypot(lx-S/2,ly-S/2)/(S/2)
ring=(lr>0.80).astype(np.float32)[...,None]                       # outer ring band of the seal
rng=np.random.RandomState(3)
motes=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(1.2,3.2),rng.uniform(-6,6),rng.uniform(-22,-8),rng.uniform(0,6.3)) for _ in range(70)]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
                    '-c:v','libx264','-preset','medium','-crf','12','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
N=int(DUR*FPS)
for n in range(N):
    t=n/FPS
    # background: breathing green with a slow light drift
    lx_=cx+160*math.sin(t*0.5); ly_=cy-120+80*math.cos(t*0.4)
    glow=np.exp(-((xx-lx_)**2+(yy-ly_)**2)/(2*(520**2)))[...,None]
    f=bg0+(bg1-bg0)*(0.55*vign+0.45*glow)
    # light motes rising
    for (x0,y0,s,vx,vy,ph) in motes:
        x=(x0+vx*t)%W; y=(y0+vy*t)%H; a=0.35+0.35*math.sin(ph+t*1.3)
        cv2.circle(f,(int(x),int(y)),int(s),(200*a,235*a,200*a),-1,cv2.LINE_AA)
    # seal: ring draws 0.2..1.4s, centre rises 0.8..2.0s
    q_ring=eout((t-0.2)/1.2); q_in=eout((t-0.8)/1.2)
    sweep=(ang<=q_ring*360).astype(np.float32)[...,None]
    m_ring=ring*sweep
    m_in=(1-ring)*q_in
    m=al*np.clip(m_ring+m_in,0,1)
    sc=0.90+0.10*eout((t-0.6)/1.8)
    T=int(S*sc)
    L=cv2.resize(rgb*255,(T,T)); Mm=cv2.resize(m,(T,T))
    if Mm.ndim==2: Mm=Mm[...,None]
    x0=int(cx-T/2); y0=int(cy-T/2)
    # soft glow behind the seal
    halo=np.exp(-(np.maximum(r-T*0.48,0)**2)/(2*60**2))[...,None]*(0.35+0.15*math.sin(t*2.2))*q_in
    f=f+np.array([120,230,160],np.float32)*halo*0.55
    roi=f[y0:y0+T,x0:x0+T]
    roi[:]=roi*(1-Mm)+L*Mm
    # warm light sweep across the seal 2.0..3.0s
    qs=(t-2.0)/1.0
    if 0<qs<1:
        pos=-0.3+1.6*eio(qs); d=((lx_:=np.mgrid[0:T,0:T][1].astype(np.float32))/T*0.6+(np.mgrid[0:T,0:T][0].astype(np.float32))/T*0.4)-pos
        band=np.exp(-(d/0.07)**2)[...,None]*math.sin(math.pi*qs)
        roi[:]=roi+np.array([255,236,200],np.float32)*band*0.7*Mm
    # fade in 0..0.5, fade out last 0.9
    k=eio(t/0.5)*eio((DUR-t)/0.9)
    p.stdin.write(np.clip(f*k,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(OUT)
