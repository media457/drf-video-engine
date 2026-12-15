import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
"""Caption v3 'from cold to warmth': per-word RTL light-wipe reveal + rise + focus pull; each word is born cool
(moonlight blue-white) and warms to ivory; the keyword ignites amber->brand red with bloom, anamorphic streak and a
light-trail underline with a bright travelling head; soft warm backlight breathes behind the line."""
import sys; sys.path.insert(0,_HERE+'/../tpl')
import numpy as np, capar
from PIL import Image,ImageFilter
from capar import GROUPS,line_mask,tl,W,H,HH,BL,LH,Y0,eo,SCRIM
import overlays as ov
import os
DIR='rtl'
if os.environ.get('VLANG')=='en':
    from capen import GROUPS,line_mask,tl,HH,BL,LH
    DIR='ltr'
elif os.environ.get('VLANG')=='no':
    from capno import GROUPS,line_mask,tl,HH,BL,LH
    DIR='ltr'
COOL=np.array([196,214,240],np.float32); IVORY=np.array([248,242,231],np.float32)
AMBER=np.array([255,176,92],np.float32); RED=np.array([228,38,46],np.float32); WARM=np.array([255,150,80],np.float32)
def blur(a,r):
    if r<0.3: return a
    return np.array(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255
def ss(x): x=min(max(x,0),1); return x*x*(3-2*x)
MS={}; TOP=np.linspace(1.04,0.86,HH,dtype=np.float32)[:,None]   # top-light on letters
def captions(fr,t):
    A=np.zeros((H,W),np.float32); WC=np.zeros((H,W),np.float32)   # WC: warmth 0..1
    KA=A.copy(); KH=A.copy(); UL=A.copy(); ST=A.copy(); BK=A.copy(); LT=np.ones((H,W),np.float32); any_=False
    for gi,g in enumerate(GROUPS):
        gs=g['lines'][0]['tim'][0][0]-0.15; ge=g['lines'][-1]['tim'][-1][1]+0.7
        if gi+1<len(GROUPS): ge=min(ge,GROUPS[gi+1]['lines'][0]['tim'][0][0]-0.4)
        ge=min(ge,PROG_END-0.75)
        if not (gs<=t<=ge+0.45): continue
        u=ss((t-ge)/0.45) if t>ge else 0
        n=len(g['lines'])
        for li,L in enumerate(g['lines']):
            key=g['key'] if (g['key'] and g['key'] in L['text']) else None
            m,km=MS.setdefault((L['text'],key),line_mask(L['text'],key)); h,w=m.shape
            drift=(t-gs)*3.0                                   # slow continuous float upward
            x0=int((W-w)/2); y0=int(Y0+li*LH-BL-(n-1)*LH//2-drift-u*16)
            if y0<0 or y0+h>H: continue
            for wi,((s,e),(xr,xl)) in enumerate(zip(L['tim'],L['ext'])):
                ts=s-0.1; p=(t-ts)/0.5
                if p<=0: continue
                # exit staggered from last word to first (reverse RTL)
                ue=ss((t-ge-0.04*(len(L['tim'])-wi))/0.4) if t>ge else 0
                a,b=max(int(xl)+1,0),min(int(xr)+12,w); ww=b-a
                pe=eo(p)
                # RTL soft wipe across the word
                xs=np.arange(ww,dtype=np.float32)
                if DIR=='rtl':
                    edge=ww*(1-ss(p*1.25)); wipe=np.clip((xs-edge)/14+0.5,0,1)[None,:]
                else:
                    edge=ww*ss(p*1.25); wipe=np.clip((edge-xs)/14+0.5,0,1)[None,:]
                wm=m[:,a:b]*wipe; wk=km[:,a:b]*wipe
                r=(1-pe)*4.5+ue*5; dy=int((1-pe)*16)
                al=(1-ue); wm=blur(wm,r)*al; wk=blur(wk,r)*al
                ys=y0+dy; sl=(slice(ys,ys+h),slice(x0+a,x0+b))
                A[sl]=np.maximum(A[sl],wm); KA[sl]=np.maximum(KA[sl],wk)
                WC[sl]=np.maximum(WC[sl],(wm>0.01)*ss((t-ts)/0.9))
                LT[sl]=np.where(wm>0.01,TOP,LT[sl])
                # wipe edge glint (light writing the word)
                if 0<p<0.85:
                    gl=np.exp(-((xs-edge)/7)**2)[None,:]*m[:,a:b]*(1-p)
                    KH[sl]=np.maximum(KH[sl],gl*al)
                any_=True
            if key:
                st=L['text'].index(key); pre=L['text'][:st]
                kr=w-6-(tl(pre.rstrip())+tl(' ') if pre.strip() else 0); kl=kr-tl(key)
                if DIR=='ltr': kl=6+tl(pre); kr=kl+tl(key)
                P=6
                kt=[(s,e) for (s,e),(xr,xl) in zip(L['tim'],L['ext']) if xl+P>=kl-8 and xr+P<=kr+14]
                if kt:
                    k0=kt[0][0]; k1=kt[-1][1]
                    ign=ss((t-k0)/0.7)*(1-u)
                    ys=y0; sl=(slice(ys,ys+h),slice(x0,x0+w))
                    BK[sl]=np.maximum(BK[sl],km*ign)
                    # light-trail underline with travelling head
                    q=eo((t-k0)/max(k1-k0+0.35,0.5))
                    if q>0 and u<1:
                        uy=y0+BL+18
                        xx=np.arange(W,dtype=np.float32)-x0
                        if DIR=='rtl':
                            xh=kr-(kr-kl)*q; body=((xx>=xh)&(xx<=kr)).astype(np.float32)*(1-u)
                        else:
                            xh=kl+(kr-kl)*q; body=((xx>=kl)&(xx<=xh)).astype(np.float32)*(1-u)
                        UL[uy:uy+3,:]=np.maximum(UL[uy:uy+3,:],body[None,:])
                        head=np.exp(-((xx-xh)/10)**2)*(q<1)*(1-u)
                        ST[uy-1:uy+4,:]=np.maximum(ST[uy-1:uy+4,:],head[None,:])
                    # anamorphic streak at ignition
                    sp=(t-k0-0.15)/0.9
                    if 0<sp<1:
                        cy=y0+int(BL*0.62); cx=x0+(kl+kr)/2
                        xx=np.arange(W,dtype=np.float32)
                        streak=np.exp(-((xx-cx)/(90+260*sp))**2)*np.sin(np.pi*sp)*0.9
                        ST[cy-1:cy+2,:]=np.maximum(ST[cy-1:cy+2,:],streak[None,:])
    if not any_: return fr
    allA=np.maximum(A,UL)
    # warm backlight (breathing) behind the text block
    bkl=blur(allA,38)*(0.16+0.04*np.sin(t*2.2))
    fr=fr*(1-np.clip(blur(allA,10)*0.72+blur(allA,2.5)*0.5,0,0.9)[...,None]*1.0)
    fr=fr+WARM*bkl[...,None]*0.9
    # keyword bloom: amber core + red halo
    fr=fr+AMBER*(blur(BK,5)*0.35)[...,None]+RED*(blur(BK,16)*0.55+blur(BK,34)*0.25)[...,None]
    fr=fr+np.array([255,215,170],np.float32)*(blur(ST,3)*0.9+blur(ST,10)*0.5)[...,None]+255*(blur(KH,2)*0.8)[...,None]
    w_=WC[...,None]
    base=COOL*(1-w_)+IVORY*w_
    ign=np.clip(blur(BK,1),0,1)[...,None]
    kcol=IVORY*(1-ign)+ (AMBER*(1-ign)+RED*ign)*ign      # ivory -> amber -> red
    col=np.where(KA[...,None]>0.02,kcol,base)*LT[...,None]
    col=np.where(UL[...,None]>0,RED*1.05,col)
    a=allA[...,None]
    return np.clip(fr*(1-a)+col*a,0,255)
def frame(fr,t,end=None):
    fr=captions(fr.astype(np.float32)*SCRIM,t)
    img=Image.fromarray(fr.astype(np.uint8)).convert('RGBA')
    fade=1.0 if end is None else 1-eo((t-(end-1.4))/1.0)
    # heartbeat synced to the Vipps badge: beat lands as the orange badge finishes opening (cycle 7.2s)
    return np.array(ov.corner(img,t,vipps_start=2.4,beat0=2.4+0.5,period=7.2,fade=max(fade,0)).convert('RGB'))
# ---------- timeline progress line (left edge, top -> bottom, completes at end-card start) ----------
PROG_END=64.6; PX=9
_ys=np.arange(H,dtype=np.float32)
# gradient along the line: deep navy-blue at top -> azure -> pale ice near the head (cold), head = warm ivory spark
NAVYB=np.array([16,27,64],np.float32); AZ=np.array([28,72,190],np.float32); ICE=np.array([60,130,240],np.float32)
def progress(fr,t,fade=1.0):
    p=min(max(t/PROG_END,0),1); yh=p*H
    if fade<=0: return fr
    u=np.clip(_ys/max(yh,1),0,1)
    col=np.where(u[:,None]<0.7,NAVYB+(AZ-NAVYB)*(u[:,None]/0.7),AZ+(ICE-AZ)*((u[:,None]-0.7)/0.3))
    on=(_ys<=yh).astype(np.float32)
    a_line=on*(0.85+0.15*u)*fade                        # thin core, brighter towards head
    m=np.zeros((H,W),np.float32); m[:,PX:PX+4]=a_line[:,None]
    XSH=np.ones((1,W,1),np.float32); XSH[0,PX:PX+4,0]=[0.78,1.0,1.12,0.9]   # cross-width shading (rounded tube)
    trk=np.zeros((H,W),np.float32); trk[:,PX:PX+4]=0.06*fade   # faint full-length track
    glow=blur(m,5)*0.40+blur(m,14)*0.22
    hd=np.exp(-((_ys-yh)/9)**2)*(p<1)*fade              # soft head
    head=np.zeros((H,W),np.float32); head[:,PX:PX+4]=hd[:,None]; hg=blur(head,7)
    C=np.broadcast_to(col[:,None,:],(H,W,3))
    shd=blur(np.roll(m,2,1),3)*0.5; fr=fr*(1-shd[...,None])
    fr=fr*(1-trk[...,None])+255*trk[...,None]
    fr=fr+C*glow[...,None]
    fr=fr*(1-m[...,None])+np.clip(C*XSH,0,255)*m[...,None]
    fr=fr+np.array([255,236,214],np.float32)*(head*0.7+hg*0.6)[...,None]
    return np.clip(fr,0,255)
_frame_old=frame
def frame(fr,t,end=None):
    fr=captions(fr.astype(np.float32)*SCRIM,t)
    fade=1.0 if end is None else 1-eo((t-(end-1.4))/1.0)
    fr=progress(fr,t,fade=1.0 if t<PROG_END else 0)
    img=Image.fromarray(fr.astype(np.uint8)).convert('RGBA')
    fade=max(fade,0)
    if fade<=0: return np.array(img.convert('RGB'))
    lay=ov.corner(Image.new('RGBA',(W,H),(0,0,0,0)),t,vipps_start=2.4,beat0=2.9,period=7.2,fade=1.0)
    if fade<1:
        la=np.array(lay).astype(np.float32); la[...,3]*=fade; lay=Image.fromarray(la.astype(np.uint8),'RGBA')
    img.alpha_composite(lay)
    return np.array(img.convert('RGB'))
# ---------- v3: progress line runs around the whole frame and closes as a rectangle at end-card start ----------
IN=9; TH=4
RM=np.zeros((H,W),bool); RD=np.zeros((H,W),np.float32); RA=np.zeros((H,W),np.int32)
Lh=H-2*IN; Lw=W-2*IN; PL=2*Lh+2*Lw
yy_,xx_=np.mgrid[0:H,0:W]
def _set(sel,d,a):
    sel=sel&~RM; RD[sel]=d[sel]; RA[sel]=a[sel]; RM[sel]=True
_set((xx_>=IN)&(xx_<IN+TH)&(yy_>=IN)&(yy_<H-IN), (yy_-IN).astype(np.float32), xx_-IN)                     # left, down
_set((yy_>=H-IN-TH)&(yy_<H-IN)&(xx_>=IN)&(xx_<W-IN), (Lh+xx_-IN).astype(np.float32), (H-IN-1)-yy_)        # bottom, right
_set((xx_>=W-IN-TH)&(xx_<W-IN)&(yy_>=IN)&(yy_<H-IN), (Lh+Lw+(H-IN-yy_)).astype(np.float32), (W-IN-1)-xx_) # right, up
_set((yy_>=IN)&(yy_<IN+TH)&(xx_>=IN)&(xx_<W-IN), (2*Lh+Lw+(W-IN-xx_)).astype(np.float32), yy_-IN)         # top, back left
SH4=np.array([0.78,1.0,1.12,0.9],np.float32); XS=np.where(RM,SH4[np.clip(RA,0,3)],1.0).astype(np.float32)
def progress(fr,t,fade=1.0):
    if fade<=0: return fr
    p=min(max(t/PROG_END,0),1); dh=p*PL
    u=np.clip(RD/max(dh,1),0,1)
    on=(RM&(RD<=dh)).astype(np.float32)
    lo=u<0.7
    col=np.where(lo[...,None],NAVYB+(AZ-NAVYB)*(u/0.7)[...,None],AZ+(ICE-AZ)*((u-0.7)/0.3)[...,None])
    m=on*(0.85+0.15*u)*fade
    trk=RM*0.06*fade
    fr=fr*(1-trk[...,None])+255*trk[...,None]
    shd=blur(np.roll(np.roll(m,1,0),1,1),3)*0.5; fr=fr*(1-shd[...,None])
    fr=fr+col*(blur(m,5)*0.40+blur(m,14)*0.22)[...,None]
    fr=fr*(1-m[...,None])+np.clip(col*XS[...,None],0,255)*m[...,None]
    if p<1:
        head=RM*np.exp(-((RD-dh)/9)**2)*fade; hg=blur(head,7)
        fr=fr+np.array([255,236,214],np.float32)*(head*0.7+hg*0.6)[...,None]
    else:   # closing flash: a soft pulse around the whole rectangle when it closes
        k=(t-PROG_END)/0.8
        if 0<=k<1: fr=fr+np.array([120,170,255],np.float32)*(blur(RM.astype(np.float32),8)*0.6*math.sin(math.pi*k))[...,None]
    return np.clip(fr,0,255)
import math
