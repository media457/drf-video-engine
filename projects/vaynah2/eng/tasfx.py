# tasfx.py: Tasneem's speech. Big condensed words appear BEHIND her (person matte from Robust Video Matting),
# letter by letter: each letter rises out of a mask line with a soft overshoot, a light green underline sweeps in,
# then the word lifts away letter by letter. Applied on the prepared frame before the camera move and the grade,
# so the type moves and is graded together with the picture.
import numpy as np, cv2, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont
MATTE=os.environ.get('TAS_MATTE','/home/user/vay3/tas/matte.mkv'); M0=0.40; MF=60
FONT='/home/user/vaynah/fonts/Anton.ttf'
# (source start, source end, word)  times in Tasneem's original clip
WORDS=[(0.75,3.05,'WARMTH'),(3.30,6.85,'HUMAN RIGHT'),(7.20,9.45,'HELPING HAND'),(9.95,14.0,'24 DECEMBER'),
       (14.5,18.3,'DISPLACED'),(18.7,22.2,'WINTER'),(27.2,29.7,'NORTH GAZA'),(30.0,33.0,'RELIEF'),(33.0,36.2,'SMILES'),
       (40.4,42.95,'VAYNAH NORWAY'),(43.2,45.55,'BE A PARTNER')]
def cl(x,a=0.,b=1.): return min(max(x,a),b)
def eout(x,p=3): x=cl(x); return 1-(1-x)**p
def back(x,k=1.6): x=cl(x)-1; return x*x*((k+1)*x+k)+1
class _M:
    def __init__(s,W,H): s.W,s.H=W,H; s.p=None; s.pos=-1; s.last=None
    def get(s,i):
        if s.p is None or i<s.pos or i>s.pos+90:
            if s.p: s.p.kill()
            s.p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',f'{i/MF:.4f}','-i',MATTE,'-vf',f'scale={s.W}:{s.H}','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
            s.pos=i-1
        while s.pos<i:
            b=s.p.stdout.read(s.W*s.H)
            if len(b)<s.W*s.H: return s.last
            s.pos+=1; s.last=np.frombuffer(b,np.uint8).reshape(s.H,s.W)
        return s.last
_m=None; _spr={}
# Layout: one huge condensed word across the top of the frame, BEHIND her head (sky and tent top), so her head
# and shoulders cut into it; the banner name below stays clear. Ivory letters with a deep green keyline read on
# the sky, the white tent and the dark banner top alike.
IVORY=np.array([252,250,242],np.float32); GREEN=np.array([18,84,52],np.float32); LGREEN=np.array([92,214,140],np.float32)
BASE=0.212
def layout(word,W,H):
    if word in _spr: return _spr[word]
    maxw=0.92*W; size=int(W*0.30)
    while True:
        f=ImageFont.truetype(FONT,size); tr=0.035*size
        tw=sum(f.getlength(c) for c in word)+tr*(len(word)-1)
        if tw<=maxw or size<40: break
        size-=3
    sw=max(2,int(size*0.045)); asc,desc=f.getmetrics(); x=W*0.5-tw/2; out=[]; base=BASE*H
    for i,ch in enumerate(word):
        w=f.getlength(ch)
        if ch!=' ':
            pad=sw+4; im=Image.new('L',(int(w)+2*pad,asc+desc+2*pad),0); st=im.copy()
            ImageDraw.Draw(st).text((pad,pad),ch,font=f,fill=255,stroke_width=sw,stroke_fill=255)
            ImageDraw.Draw(im).text((pad,pad),ch,font=f,fill=255)
            out.append(dict(x=x-pad,y0=base-asc-pad,fill=np.array(im).astype(np.float32)/255,st=np.array(st).astype(np.float32)/255,i=i))
        x+=w+tr
    _spr[word]=dict(L=out,size=size,base=base,x0=W*0.5-tw/2,x1=W*0.5+tw/2); return _spr[word]
def apply(img,src_t):
    """img: prepared RGB uint8 frame (DW x DH) of Tasneem's clip; src_t: time in her original clip"""
    global _m
    H,W=img.shape[:2]
    act=[w for w in WORDS if w[0]-0.05<=src_t<=w[1]+0.45]
    if not act: return img
    if _m is None: _m=_M(W,H)
    mi=int(round((src_t-M0)*MF)); m=_m.get(max(mi,0))
    if m is None: return img
    a=cv2.GaussianBlur(m,(0,0),0.8).astype(np.float32)[...,None]/255
    fl=np.zeros((H,W),np.float32); stl=np.zeros((H,W),np.float32); col=np.zeros((H,W),np.float32)
    for t0,t1,word in act:
        Ly=layout(word,W,H); size=Ly['size']; base=Ly['base']; lt=src_t-t0; ot=src_t-t1
        clipb=int(base+size*0.07)
        for c in Ly['L']:
            j=c['i']; u=(lt-0.028*j)/0.45; v=(ot-0.02*j)/0.30 if ot>0 else -1
            if u<=0 or v>=1: continue
            rise=(1-back(u))*size*0.95; lift=eout(v,2)*size*0.6 if v>0 else 0
            op=cl(u*3)*(1-cl(v)); y=int(c['y0']+rise-lift); x=int(c['x'])
            h,w=c['fill'].shape; ye_lim=clipb if u<1 else H
            ys,ye=max(y,0),min(y+h,H,ye_lim); xs,xe=max(x,0),min(x+w,W)
            if ye<=ys or xe<=xs: continue
            sl=(slice(ys,ye),slice(xs,xe)); cs=(slice(ys-y,ye-y),slice(xs-x,xe-x))
            fl[sl]=np.maximum(fl[sl],c['fill'][cs]*op); stl[sl]=np.maximum(stl[sl],c['st'][cs]*op)
        su=eout(lt/0.6); se=eout(ot/0.35) if ot>0 else 0      # light-green line sweeps in under the word
        if su>0 and se<1:
            x0,x1=Ly['x0'],Ly['x1']; xa=int(x0+(x1-x0)*se); xb=int(x0+(x1-x0)*su); yy=int(base+size*0.09)
            if xb>xa: col[yy:yy+max(3,int(size*0.035)),xa:xb]=1.0
    if stl.max()<0.003 and col.max()<0.003: return img
    f=img.astype(np.float32)
    sh=cv2.resize(cv2.GaussianBlur(cv2.resize(stl,(W//4,H//4)),(0,0),3),(W,H))[...,None]*0.30
    f=f*(1-sh)                                                   # soft shadow on the tent behind the letters
    S_=stl[...,None]; f=f*(1-S_)+GREEN*S_
    F_=fl[...,None]; f=f*(1-F_)+IVORY*F_
    C=col[...,None]; f=f*(1-C)+LGREEN*C
    out=f*(1-a)+img.astype(np.float32)*a                         # Tasneem stays in front
    return np.clip(out,0,255).astype(np.uint8)
