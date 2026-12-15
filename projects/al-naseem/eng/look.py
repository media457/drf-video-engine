import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
import numpy as np, cv2
W,H=720,1280
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-0.32*np.clip((np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-H*0.46)/(H*0.6))**2)-0.5)/0.7,0,1)**1.7)[...,None]
_rng=np.random.default_rng(3)
GRAIN=[cv2.resize(_rng.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(8)]
# phase looks: (sat, shadow tint rgb, highlight tint rgb, contrast, warmth balance)
LOOK={
 'cold':dict(sat=0.60,sh=np.array([-0.03,0.01,0.05]),hi=np.array([-0.03,0.005,0.03]),con=1.16,wb=np.array([0.93,0.99,1.05])),
 'mid': dict(sat=0.80,sh=np.array([-0.015,0.008,0.025]),hi=np.array([0.02,0.01,-0.012]),con=1.13,wb=np.array([0.99,1.0,0.99])),
 'warm':dict(sat=0.92,sh=np.array([-0.004,0.004,0.01]),hi=np.array([0.05,0.024,-0.035]),con=1.10,wb=np.array([1.06,1.01,0.92])),
}
def shot_gain(rgb8):
    L=cv2.cvtColor(rgb8,cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    m=np.median(L); return float(np.clip(0.36/max(m,1e-3),0.72,1.12))
def lerp_look(a,b,u):
    A,B=LOOK[a],LOOK[b]; return {k:A[k]*(1-u)+B[k]*u for k in A}
def grade(rgb8,look,gain=1.0,i=0,grain=0.018):
    lk=LOOK[look] if isinstance(look,str) else look
    f=(rgb8.astype(np.float32)/255*gain*lk['wb']).astype(np.float32)
    # hue-selective: tame magenta/pink bags, protect skin
    hsv=cv2.cvtColor(np.clip(f,0,1).astype(np.float32),cv2.COLOR_RGB2HSV)  # H 0..360
    h=hsv[...,0]; s=hsv[...,1]
    mag=np.clip(1-np.abs(((h-330+180)%360)-180)/38,0,1)   # around 320deg
    skin=np.clip(1-np.abs(((h-25+180)%360)-180)/25,0,1)
    satmul=lk['sat']*(1-0.62*mag)+(1-lk['sat'])*0.6*skin
    hsv[...,1]=np.clip(s*satmul,0,1)
    hsv[...,0]=(h+mag*8)%360     # nudge pink toward warm rose
    f=cv2.cvtColor(hsv.astype(np.float32),cv2.COLOR_HSV2RGB)
    L=(0.2126*f[...,0]+0.7152*f[...,1]+0.0722*f[...,2])[...,None]
    # filmic shoulder for bright tent whites + gentle S
    def curve(x):
        x=np.clip(x,0,None); sh=x/(1+1.1*x)*2.05
        return sh
    Ln=curve(L); f=f*(Ln/np.maximum(L,1e-4))
    f=0.46+(f-0.46)*lk['con']*1.12
    w=np.clip(L,0,1); f=(f+lk['sh']*(1-w)**2+lk['hi']*w**2).astype(np.float32)
    f=0.008+f*(1-0.008-0.035)          # lift blacks, roll whites to ~0.97
    f=f*VIG+GRAIN[i%8]*grain
    return np.clip(f*255,0,255).astype(np.uint8)
