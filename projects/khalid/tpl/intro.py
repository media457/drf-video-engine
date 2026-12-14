"""5s D.R.F intro (motion logic studied from a reference ident, D.R.F identity):
heart centred on navy with rotating light rings -> heart glides up -> lines slide out from behind each other ->
a light ball is born from the heart, orbits it clockwise accelerating, cuts through it (heart wipes off behind its path)
-> the title assembles from stencil blocks (right to left) -> settle + spotlight.  Usage: intro.py out.mp4 [scale]"""
import sys,os,math,random,subprocess
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
OUT=sys.argv[1]; SC=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
W,H=int(1080*SC),int(1920*SC); FPS=30; DUR=5.0; N=int(DUR*FPS)
WK=os.environ.get('KH_WORK','/home/user/khalid')
FB='/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf'; FK='/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Black.otf'
TITLE=os.environ.get('INTRO_TITLE','شتاء دافئ')
LINES=[('كسوة الشتاء..',66,FB,(248,242,231)),('لأيتام مدرسة',56,FB,(214,214,222)),('خالد بن الوليد',56,FB,(214,214,222))]
CTA=('مؤسسة دعوة الإغاثية',34,FB,(150,160,185))
def cl(x): return min(max(x,0.0),1.0)
def ss(x): x=cl(x); return x*x*(3-2*x)
def sms(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
def eo(x,p=3): x=cl(x); return 1-(1-x)**p
def blur(a,s): return cv2.GaussianBlur(a,(0,0),s*SC) if s>0.2 else a
# ---------- heart ----------
hp=Image.open(WK+'/mo/N_orig.png').convert('RGBA'); HW=int(300*SC); HH=int(hp.height*HW/hp.width)
HEART=np.array(hp.resize((HW,HH),Image.LANCZOS)).astype(np.float32)/255
CX=W/2; Y0=H*0.5; Y1=H*0.5-0.23*H
def heart_cy(t): return Y0+(Y1-Y0)*sms((t-0.42)/0.68)
# ---------- text rasters ----------
dd=ImageDraw.Draw(Image.new('L',(1,1)))
def raster(text,size,font):
    f=ImageFont.truetype(font,int(size*SC),layout_engine=ImageFont.Layout.RAQM)
    w=int(dd.textlength(text,font=f,direction='rtl'))+int(20*SC); h=int(size*SC*1.9)
    im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text((10*SC,int(size*SC*1.35)),text,font=f,fill=255,anchor='ls',direction='rtl')
    a=np.array(im,np.float32)/255; ys=np.nonzero(a.max(1)>0.02)[0]
    return a[ys.min():ys.max()+1]
LR=[(raster(t,s,f),c) for t,s,f,c in LINES]; CR=(raster(*CTA[:3]),CTA[3])
GAP=int(22*SC); top=int(Y1+HH*0.5+70*SC); LY=[]
for m,_ in LR: LY.append(top); top+=m.shape[0]+GAP
CY_=top+int(34*SC)
T_IN=[0.92,1.18,1.44]; T_CTA=2.05
# title: stencil blocks
TM=raster(TITLE,150,FK); TH_,TW_=TM.shape; TX=int(CX-TW_/2); TYc=int(Y1)
BW,BH=int(15*SC),int(24*SC); random.seed(7); BLOCKS=[]
for by in range(0,TH_,BH):
    for bx in range(0,TW_,BW):
        blk=TM[by:by+BH,bx:bx+BW]
        if blk.max()<0.3: continue
        rank=1-(bx+BW/2)/TW_            # right first (Arabic reading order)
        tb=3.47+0.30*rank+random.uniform(-0.06,0.09)
        BLOCKS.append((by,bx,tb,random.uniform(-1,1),random.uniform(-1,1),random.random()<0.55))
# ---------- ball path ----------
RX,RY=235*SC,255*SC
def ball(t):
    """position, radius scale, alpha"""
    if t<1.70 or t>3.66: return None
    cy=Y1
    if t<3.12:
        u=(t-1.70)/1.42; ue=u**1.65
        th=math.pi+0.10-ue*(math.pi+0.55)            # clockwise on screen: left -> top -> right
        r=0.45+0.55*ss(u/0.25)
        x=CX+RX*r*math.cos(th); y=cy-RY*r*math.sin(th)
        return x,y,ss((t-1.70)/0.18),1.0
    x0=CX+RX*math.cos(-0.45); y0=cy-RY*math.sin(-0.45)
    u=(t-3.12)/0.50; ue=u**1.35
    x=x0+(CX-1.75*RX-x0)*ue; y=y0+(cy+1.85*RY-y0)*ue
    return x,y,1.0,1-ss((t-3.52)/0.14)
def sweep_dir():
    x0=CX+RX*math.cos(-0.45); y0=cy0=Y1-RY*math.sin(-0.45)
    d=np.array([CX-1.75*RX-x0,Y1+1.85*RY-y0]); return np.array([x0,y0]),d/np.linalg.norm(d)
SP,SD=sweep_dir()
# ---------- background ----------
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
NAVY=np.array([18,30,62],np.float32); DEEP=np.array([4,8,20],np.float32); STEEL=np.array([92,116,170],np.float32)
def background(t):
    hc=heart_cy(t); rcy=Y0+(hc-Y0)*0.45
    d=np.sqrt((xx-CX)**2+((yy-rcy)*0.92)**2)
    g=np.clip(d/(0.78*H),0,1)[...,None]; bg=NAVY*(1-g)**1.2+DEEP*(1-(1-g)**1.2)
    ka=(0.55+0.45*ss(t/0.5))*(1-ss((t-0.6)/1.25))          # rings: glow up, then fade away
    if ka>0.01:
        ang=np.arctan2(yy-rcy,xx-CX); rings=np.zeros((H,W),np.float32)
        for R0,wd,sp,ph,amp in ((370,34,0.55,0.0,1.0),(500,48,-0.4,1.7,0.8),(660,64,0.3,3.1,0.6)):
            R=R0*SC*(1+0.03*t); band=np.exp(-((d-R)/(wd*SC))**2)
            lit=0.35+0.65*np.clip(np.cos(ang-(2.4+sp*t+ph)),0,1)**2
            inner=np.clip((R-d)/(wd*SC*0.5),0,1)*0.25     # soft dark disc edge
            rings+=amp*(band*lit)-inner*0.0
        bg=bg+STEEL*(rings*0.42*ka)[...,None]
    sp=ss((t-2.4)/1.8)
    if sp>0:
        spot=np.exp(-(((xx-CX)/(420*SC))**2+((yy-Y1)/(300*SC))**2))
        bg=bg+np.array([40,58,110],np.float32)*(spot*0.55*sp)[...,None]
    return bg
# ---------- compositing helpers ----------
def over(fr,mask,col,x,y,alpha=1.0):
    h,w=mask.shape; x=int(round(x)); y=int(round(y))
    x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    m=mask[y0-y:y1-y,x0-x:x1-x][...,None]*alpha
    fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-m)+np.array(col,np.float32)*m
def frame(t):
    fr=background(t)
    hc=heart_cy(t)
    # heart (dims as the ball approaches, wiped behind the ball's cut)
    hx=int(CX-HW/2); hy=int(hc-HH/2)
    if t<3.75:
        a=HEART[...,3].copy(); rgb=HEART[...,:3]*255
        dim=1-0.38*ss((t-2.6)/0.55)
        if t>3.12:
            b=ball(t); py,px=np.mgrid[0:HH,0:HW].astype(np.float32); px+=hx; py+=hy
            s=(px-SP[0])*SD[0]+(py-SP[1])*SD[1]
            sb=((b[0]-SP[0])*SD[0]+(b[1]-SP[1])*SD[1]) if b else 1e9
            gone=np.clip((sb-s)/(55*SC)+0.5,0,1)
            a=a*(1-gone); dim*=1-0.25*ss((t-3.12)/0.2)
        sub=fr[hy:hy+HH,hx:hx+HW]; m=a[...,None]
        fr[hy:hy+HH,hx:hx+HW]=sub*(1-m)+rgb*dim*m
    # lines: first fades/rises in, each next slides down out from behind the one above
    for i,((m,col),ly) in enumerate(zip(LR,LY)):
        e=eo((t-T_IN[i])/0.42,3)
        if e<=0: continue
        mm=blur(m,(1-e)*5)
        x=CX-m.shape[1]/2
        if i==0:
            over(fr,mm,col,x,ly+18*SC*(1-e),alpha=e)
        else:
            dy=(LY[i-1]-ly)*(1-e); y=ly+dy; clip=LY[i-1]+LR[i-1][0].shape[0]*0.55
            mm=mm.copy(); cut=int(clip-y)
            if cut>0: mm[:min(cut,mm.shape[0])]=0
            over(fr,mm,col,x,y,alpha=min(1,e*1.4))
    e=eo((t-T_CTA)/0.5,3)
    if e>0:
        m,col=CR; prev=LY[-1]+LR[-1][0].shape[0]
        y=CY_+(prev-CY_)*(1-e); mm=blur(m,(1-e)*4).copy(); cut=int(prev+4*SC-y)
        if cut>0: mm[:min(cut,mm.shape[0])]=0
        over(fr,mm,col,CX-m.shape[1]/2,y,alpha=e)
    # title assembled from stencil blocks, then a small settle push
    if t>3.38:
        sc_=1+0.05*eo((t-3.86)/0.32,2)+0.012*cl((t-4.18)/0.82)
        acc=np.zeros((TH_,TW_),np.float32)
        for by,bx,tb,jx,jy,pre in BLOCKS:
            k=(t-tb)/0.10
            if k<0:
                if pre and -1.0<k<0:   # solid chip flickers in just before its letter piece
                    h_=min(BH,TH_-by); w_=min(BW,TW_-bx); c=int(h_*0.28),int(w_*0.22)
                    acc[by+c[0]:by+h_-c[0],bx+c[1]:bx+w_-c[1]]=np.maximum(acc[by+c[0]:by+h_-c[0],bx+c[1]:bx+w_-c[1]],0.85)
                continue
            blk=TM[by:by+BH,bx:bx+BW]; acc[by:by+BH,bx:bx+BW]=np.maximum(acc[by:by+BH,bx:bx+BW],blk*cl(k*1.5))
        if sc_!=1:
            acc=cv2.resize(acc,(int(TW_*sc_),int(TH_*sc_)),interpolation=cv2.INTER_CUBIC)
        h,w=acc.shape
        bl=blur(acc,16)*0.35*ss((t-3.8)/0.4)
        over(fr,np.clip(bl,0,1),(228,38,46),CX-w/2,TYc-h/2)      # brand-red bloom under the word
        over(fr,np.clip(acc,0,1),(250,245,236),CX-w/2,TYc-h/2)
    # the ball: core + warm glow + motion trail
    b=ball(t)
    if b:
        L=np.zeros((H,W),np.float32); x,y,rs,al=b
        for j in range(7):
            pb=ball(t-j*0.011)
            if not pb: continue
            cv2.circle(L,(int(pb[0]),int(pb[1])),max(1,int(11*SC*rs*(1-j*0.09))),float(al*(1-j*0.13)),-1,cv2.LINE_AA)
        g1=blur(L,9); g2=blur(L,30)
        fr=fr+np.array([255,236,220],np.float32)*(g1*0.9)[...,None]+np.array([235,70,60],np.float32)*(g2*0.55)[...,None]
        fr=fr*(1-L[...,None])+255*L[...,None]
    # fine grain
    fr=fr+np.random.normal(0,1.6,(H,W,1)).astype(np.float32)
    return np.clip(fr,0,255).astype(np.uint8)
if __name__=='__main__':
    enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
    for i in range(N): enc.stdin.write(frame(i/FPS).tobytes())
    enc.stdin.close(); enc.wait(); print('ok',OUT,N)
