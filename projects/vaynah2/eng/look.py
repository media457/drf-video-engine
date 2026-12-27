# look.py (Bisan, 1080x1920): clean natural grade. Per-shot WB/exposure are computed ONCE per shot (no flicker).
import numpy as np, cv2, os
W,H=(360,640) if os.environ.get("PREVIEW") else (720,1280)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-0.14*np.clip((np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-H*0.46)/(H*0.6))**2)-0.55)/0.7,0,1)**2)[...,None].astype(np.float32)
_rng=np.random.default_rng(7)
GRAIN=[_rng.normal(0,1,(H,W,1)).astype(np.float32) for _ in range(6)]
# sat, wb multiplier, soft-S strength, shadow tint, highlight tint
LOOK={
 'cold':dict(lift=0.01,sat=0.82,wb=np.array([0.965,1.0,1.04]),con=0.22,sh=np.array([-0.010,0.000,0.012]),hi=np.array([0,0,0.0])),
 'bomb':dict(lift=0.0,sat=0.62,wb=np.array([0.98,1.0,1.02]),con=0.28,sh=np.array([-0.006,-0.002,0.006]),hi=np.array([0,0,0.0])),
 'mid': dict(lift=0.022,sat=0.94,wb=np.array([1.0,1.0,1.0]),con=0.20,sh=np.array([-0.004,0,0.004]),hi=np.array([0.004,0.002,-0.004])),
 'warm':dict(lift=0.03,sat=0.98,wb=np.array([1.035,1.0,0.955]),con=0.18,sh=np.array([0,0,0.0]),hi=np.array([0.012,0.006,-0.010])),
}
def lerp_look(a,b,u):
    A,B=LOOK[a],LOOK[b]; return {k:A[k]*(1-u)+B[k]*u for k in A}
def shot_stats(frames):
    """frames: list of rgb8 -> (wb_corr[3], exposure gain) for the shot"""
    cs=[];ps=[]
    for f in frames:
        lin=(f.astype(np.float32)/255)**2.2; L=lin.mean(2); m=(L>0.04)&(L<0.7)
        if m.sum()<1000: m=L<2
        avg=lin[m].mean(0); cs.append((avg.mean()/np.maximum(avg,1e-4))**0.45)
        ps.append(np.percentile(L,60))
    corr=np.clip(np.mean(cs,0),0.85,1.18); p=float(np.median(ps))
    g=float(np.clip(0.22/max(p,1e-4),0.96,1.28))
    return corr.astype(np.float32),g
def grade(rgb8,look,corr,gain,i=0,bloom=0.0,extra_gain=1.0):
    lk=LOOK[look] if isinstance(look,str) else look
    lk={k:np.asarray(v,np.float32) for k,v in lk.items()}
    f=rgb8.astype(np.float32)*(1/255)
    lin=f*f*np.sqrt(f)                                  # ~gamma 2.5->fast approx of 2.2 domain
    lin=lin*(corr*lk['wb']*np.float32(gain*extra_gain)).astype(np.float32)
    Ll=lin.mean(2,keepdims=True)
    over=np.maximum(Ll-0.72,0); sh=Ll-over+over/(1+over*1.6)   # highlight roll-off only
    lin=lin*(sh/np.maximum(Ll,1e-5))
    f=np.power(np.clip(lin,0,1),0.4)
    s=f*f*(3-2*f); f=(f+(s-f)*lk['con']).astype(np.float32)
    f=(f+lk['lift']*4*f*(1-f)**2).astype(np.float32)
    w=f.mean(2,keepdims=True); f=(f+lk['sh']*(1-w)**2+lk['hi']*w**2).astype(np.float32)
    hsv=cv2.cvtColor(np.clip(f,0,1),cv2.COLOR_RGB2HSV); h=hsv[...,0]; S=hsv[...,1]
    skin=np.clip(1-np.abs(((h-25+180)%360)-180)/25,0,1)*np.clip(S*3,0,1)
    mul=lk['sat']+(1-S)*0.10
    mul=(mul*(1-skin*0.5)+skin*0.5*max(float(lk['sat']),0.95)).astype(np.float32)
    # v2 (fdel: fix the colours): tame the electric-blue tarp and the cyan sky so the faces lead the frame
    blue=np.clip(1-np.abs(h-218)/28,0,1)*np.clip((S-0.35)*2.5,0,1)
    mul=(mul*(1-0.32*blue)).astype(np.float32)
    hsv[...,2]=hsv[...,2]*(1-0.06*blue)
    hsv[...,1]=np.clip(S*mul,0,1); f=cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB)
    if bloom>0:
        hl=np.clip(f-0.7,0,1); b=cv2.GaussianBlur(hl,(0,0),28)
        f=f+b*bloom*np.array([1.0,0.82,0.62],np.float32)
    # gentle sharpening (compensates the light camera upscale)
    bl=cv2.GaussianBlur(f,(0,0),1.3); f=f+(f-bl)*0.45
    f=f*VIG
    Y=f.mean(2,keepdims=True); f=f+GRAIN[i%6]*(0.0065*np.clip(4*Y*(1-Y),0,1))
    return np.clip(f*255,0,255)
