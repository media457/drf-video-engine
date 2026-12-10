import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
# render.py: timeline -> graded, camera-moved, transitioned frames -> mp4 (video only)
import sys,os,json,math,subprocess,numpy as np,cv2
sys.path.insert(0,_HERE+'/../eng')
from look import grade,shot_gain,lerp_look,LOOK,W,H
from prep import prep,DW,DH
FPS=30
def cl(x,a=0,b=1): return min(max(x,a),b)
def eio(x): x=cl(x); return 0.5-0.5*math.cos(math.pi*x)
def interp_keys(keys,u):
    # keys: list of (u,val) ; smooth (cosine) between keys
    if u<=keys[0][0]: return keys[0][1]
    for (u0,v0),(u1,v1) in zip(keys,keys[1:]):
        if u<=u1: e=eio((u-u0)/max(u1-u0,1e-6)); return v0+(v1-v0)*e
    return keys[-1][1]
def load(path):
    raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',path,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    n=len(raw)//(DW*DH*3); return np.frombuffer(raw[:n*DW*DH*3],np.uint8).reshape(n,DH,DW,3)
class Shot:
    """d: dict with clip,a,b (src secs), dur (out secs), speed keys 'ramp' [(u,src_u)], tl factor,
       cam: z [(u,z)], x/y pan [(u,px)], yaw/pitch [(u,deg)], look, xoff, stab"""
    def __init__(s,d): s.d=d; s.F=None
    def load(s):
        d=s.d; key=d.get('key') or f"{d['clip']}_{d['a']}_{d['b']}_{d.get('tl',1)}"
        p=prep(key,d['clip'],d['a'],d['b'],tl=d.get('tl',1),stab=d.get('stab',False),xoff=d.get('xoff',0.5))
        s.F=load(p); s.gain=d.get('gain') or shot_gain(cv2.resize(s.F[len(s.F)//2],(W,H)))
    def frame(s,t,i):
        d=s.d; u=cl(t/d['dur'])
        ramp=d.get('ramp',[(0,0),(1,1)])
        su=interp_keys(ramp,u) if d.get('smooth_ramp',False) else np.interp(u,[k for k,_ in ramp],[v for _,v in ramp])
        if d.get('rev'): su=1-su
        fi=su*(len(s.F)-1); k=int(fi); w=fi-k; k2=min(k+1,len(s.F)-1)
        img=s.F[k] if w<0.05 else cv2.addWeighted(s.F[k],1-w,s.F[k2],w,0)
        z=interp_keys(d.get('z',[(0,1.0),(1,1.06)]),u); px=interp_keys(d.get('x',[(0,0)]),u); py=interp_keys(d.get('y',[(0,0)]),u)
        yaw=interp_keys(d.get('yaw',[(0,0)]),u); pitch=interp_keys(d.get('pitch',[(0,0)]),u); roll=interp_keys(d.get('roll',[(0,0)]),u)
        out=camera(img,z,px,py,yaw,pitch,roll)
        lk=d.get('look','mid')
        L=lerp_look(*lk,u) if isinstance(lk,(list,tuple)) else lk
        return grade(out,L,s.gain,i).astype(np.float32)
def camera(img,z,px,py,yaw,pitch,roll):
    # virtual 3D camera: rotate image plane (yaw/pitch/roll deg) + zoom + pan, output W x H
    f=1.1*DW; cx,cy=DW/2,DH/2
    K=np.array([[f,0,cx],[0,f,cy],[0,0,1.]])
    ry,rx,rz=np.radians([yaw,pitch,roll])
    Ry=np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]])
    Rx=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]])
    Rz=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]])
    Hm=K@(Rz@Ry@Rx)@np.linalg.inv(K)
    s=z*W/DW*1.1   # z=1 -> decoded frame (1.1 overscan) fills output with 10% margin
    S=np.array([[s,0,W/2-s*cx+px],[0,s,H/2-s*cy+py],[0,0,1.]])
    return cv2.warpPerspective(img,S@Hm,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def render(timeline,out,t0=0,t1=None):
    # timeline: list of shot dicts with 'start' (out sec) + 'dur'; transitions: 'tin' dict type/dur
    T=max(s['start']+s['dur'] for s in timeline) if t1 is None else t1
    for a_,b_ in zip(timeline,timeline[1:]): a_['tout']=b_.get('tin',{}).get('dur',0)
    shots=[Shot(d) for d in timeline]
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    n0=int(round(t0*FPS)); n1=int(round(T*FPS))
    for n in range(n0,n1):
        t=n/FPS; acc=None
        act=[sh for sh in shots if sh.d['start']-sh.d.get('tin',{}).get('dur',0)/2-1e-6<=t<sh.d['start']+sh.d['dur']+sh.d.get('tout',0)/2]
        for sh in shots:
            if sh not in act and sh.F is not None: sh.F=None
        layers=[]
        for sh in act:
            if sh.F is None: sh.load()
            lt=t-sh.d['start']
            tin=sh.d.get('tin',{}); td=tin.get('dur',0)
            a=1.0
            if td>0 and lt<td/2: a=cl((lt+td/2)/td)
            img=sh.frame(cl(lt,-td/2,sh.d['dur']+1)+0,n) if True else None
            layers.append((sh,img,a))
        if not layers: frame=np.zeros((H,W,3),np.float32)
        else:
            frame=layers[0][1]
            for sh,img,a in layers[1:]:
                typ=sh.d.get('tin',{}).get('type','cut')
                if typ=='dissolve': frame=frame*(1-a)+img*a
                elif typ=='dip':   # dip through black
                    k=1-abs(a*2-1); frame=(frame if a<0.5 else img)*(1-k)
                elif typ=='flash':
                    k=max(0,1-abs(a*2-1)*1.0); frame=(frame if a<0.5 else img)+255*0.55*k**2
                else: frame=img if a>=0.5 else frame
            # fades
        fade=[d for d in timeline if d.get('fade_in') and d['start']<=t<d['start']+d['fade_in']]
        for d in fade: frame=frame*cl((t-d['start'])/d['fade_in'])
        fo=[d for d in timeline if d.get('fade_out') and d['start']+d['dur']-d['fade_out']<=t<d['start']+d['dur']]
        for d in fo: frame=frame*cl((d['start']+d['dur']-t)/d['fade_out'])
        p.stdin.write(np.clip(frame,0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
