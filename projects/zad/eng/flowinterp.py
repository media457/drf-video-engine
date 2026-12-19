# Optical-flow frame interpolation (OpenCV DIS, bidirectional, Super-SloMo style intermediate flow + occlusion-aware blend).
# Replaces ffmpeg minterpolate for slow motion and ramp masters (much cleaner, no block artefacts).
import numpy as np,cv2,subprocess
import threading
_tl=threading.local()
def dis():
    if getattr(_tl,'d',None) is None:
        d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); d.setVariationalRefinementIterations(5); _tl.d=d
    return _tl.d
def flow(a,b):
    ga=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY); gb=cv2.cvtColor(b,cv2.COLOR_RGB2GRAY)
    return dis().calc(ga,gb,None)
def warp(img,f,gx,gy):
    return cv2.remap(img,(gx+f[...,0]).astype(np.float32),(gy+f[...,1]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def interp(I0,I1,F01,F10,t,gx,gy):
    if t<1e-3: return I0
    if t>1-1e-3: return I1
    Ft0=-(1-t)*t*F01+t*t*F10; Ft1=(1-t)*(1-t)*F01-t*(1-t)*F10
    w0=warp(I0,Ft0,gx,gy).astype(np.float32); w1=warp(I1,Ft1,gx,gy).astype(np.float32)
    # occlusion weights from forward-backward consistency
    c0=np.exp(-np.linalg.norm(warp(F01,Ft0,gx,gy)+warp(F10,Ft1,gx,gy),axis=2)/4.0)
    a0=(1-t)*(0.5+0.5*c0); a1=t*(0.5+0.5*c0)+(1-c0)*0.0
    s=a0+a1+1e-6
    return np.clip((w0*a0[...,None]+w1*a1[...,None])/s[...,None],0,255).astype(np.uint8)
def read_frames(cmd,W,H):
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE); out=[]
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        out.append(np.frombuffer(b,np.uint8).reshape(H,W,3))
    p.wait(); return out
def retime(frames,times,W,H,enc_cmd):
    """frames: source frames at 30 fps; times: list of source positions (in frames, float) for each output frame"""
    gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
    enc=subprocess.Popen(enc_cmd,stdin=subprocess.PIPE); cache={}
    n=len(frames)
    for pos in times:
        pos=min(max(pos,0),n-1); i=int(np.floor(pos)); t=pos-i
        if i>=n-1 or t<0.02: f=frames[min(i,n-1)] if t<0.5 or i>=n-1 else frames[i+1]
        elif t>0.98: f=frames[i+1]
        else:
            if i not in cache:
                cache={i:(flow(frames[i],frames[i+1]),flow(frames[i+1],frames[i]))}
            F01,F10=cache[i]; f=interp(frames[i],frames[i+1],F01,F10,t,gx,gy)
        enc.stdin.write(np.ascontiguousarray(f).tobytes())
    enc.stdin.close(); enc.wait()
