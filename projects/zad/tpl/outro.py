"""D.R.F 5s OUTRO on the film's last (frozen) frame (1080x1920, 30fps).  Usage: outro.py out.mp4 [scale]
bg   : last frame of the edit, slow continuous camera push onto the child's face, black side shadow, navy veil
0.00 : navy glow rings burst out (darken blend, blue-leaning) like the intro
0.00-1.15 the heart (WITHOUT hands) is born as a glowing dot, grows while rising on a speed ramp with light echoes,
          lands in the CENTRE of the frame (shock ring + flash)
1.28-1.85 the two hands slide in, rotate and meet (as in the end card) -> crossfade to the original logo, heartbeat
1.95-2.70 DAWAH RELIEF D.R.F (Cairo Bold) per-letter rise, red divider, HOPE. HELP. HUMANITY (Cairo SemiBold) + red dots
3.30      glint sweeps the name; 4.45-5.00 fade to black."""
import sys,os,math,random,subprocess
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
OUT=sys.argv[1]; SC=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
W,H=int(1080*SC),int(1920*SC); FPS=30; DUR=5.0; N=int(DUR*FPS)
WK=os.environ.get('ZAD_WORK','/home/user/zad')
CAIRO='/home/user/fonts_cairo/Cairo.ttf'
BGF=os.environ.get('OUTRO_BG',WK+'/outro_last.png')
FACE=(float(os.environ.get('FACE_X','510')),float(os.environ.get('FACE_Y','450')))
def cl(x): return min(max(x,0.0),1.0)
def ss(x): x=cl(x); return x*x*(3-2*x)
def eo(x,p=3): x=cl(x); return 1-(1-x)**p
def eback(x,c=1.7): x=cl(x); return 1+(c+1)*(x-1)**3+c*(x-1)**2
def bez(x1,y1,x2,y2):
    def f(x):
        x=cl(x); lo,hi=0.0,1.0
        for _ in range(28):
            m=(lo+hi)/2; bx=3*(1-m)**2*m*x1+3*(1-m)*m*m*x2+m**3
            lo,hi=(m,hi) if bx<x else (lo,m)
        m=(lo+hi)/2; return 3*(1-m)**2*m*y1+3*(1-m)*m*m*y2+m**3
    return f
RAMP=bez(0.30,0.0,0.0,1.0)
HANDS=bez(0.20,0.0,0.05,1.0)
def blur(a,s): return cv2.GaussianBlur(a,(0,0),s*SC) if s>0.2 else a
def font(path,size,var=None):
    f=ImageFont.truetype(path,int(size*SC),layout_engine=ImageFont.Layout.RAQM)
    if var: f.set_variation_by_name(var)
    return f
dd=ImageDraw.Draw(Image.new('L',(1,1)))
def glyph(ch,f,direction=None):
    w=int(dd.textlength(ch,font=f,direction=direction))+int(40*SC); h=int(f.size*2.0)
    im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text((20*SC,int(f.size*1.45)),ch,font=f,fill=255,anchor='ls',direction=direction)
    return np.array(im,np.float32)/255, int(20*SC), int(f.size*1.45)
# ---------------- logo layers ----------------
HW=int(340*SC)
def lay(n):
    im=Image.open(WK+'/mo/'+n+'.png').convert('RGBA'); hh=int(im.height*HW/im.width)
    return np.array(im.resize((HW,hh),Image.LANCZOS)).astype(np.float32)/255
L_OUT,L_FILL,L_HL,L_HR,L_ORIG=[lay(n) for n in ('N_outline','N_fill','N_handL','N_handR','N_orig')]
HH=L_ORIG.shape[0]
def comp(dst,src,dx=0,dy=0):                      # premultiplied 'over' on an RGBA float canvas (same size), integer offset
    s=np.zeros_like(dst); h,w=src.shape[:2]; dx=int(round(dx)); dy=int(round(dy))
    x0,y0=max(dx,0),max(dy,0); x1,y1=min(w+dx,w),min(h+dy,h)
    if x1>x0 and y1>y0: s[y0:y1,x0:x1]=src[y0-dy:y1-dy,x0-dx:x1-dx]
    a=s[...,3:4]; out=dst.copy(); out[...,:3]=s[...,:3]*a+dst[...,:3]*dst[...,3:4]*(1-a)
    out[...,3:4]=a+dst[...,3:4]*(1-a); out[...,:3]/=np.maximum(out[...,3:4],1e-4); return out
HEART0=comp(L_FILL,L_OUT)                         # heart without hands
CX=W/2; YL=H/2
T_LAND=1.15; Y_START=H+40*SC
def heart_cy(t): return Y_START+(YL-Y_START)*RAMP(t/T_LAND)
GROW=bez(0.55,0.0,0.15,1.0)
def hscale(t): return 0.07+0.93*GROW(cl((t-0.12)/(T_LAND-0.12)))
def dotness(t): return 1-ss((hscale(t)-0.07)/0.22)
TH1,TH2=1.28,1.36                                 # hands start
def beat(u):
    p=lambda v,a,w=0.085: a*math.exp(-(v/w)**2)
    return p(u,1)+p(u-0.25,0.6)
TB=1.86
def logo_rgba(t):
    """heart (+hands sliding in, then original logo) as RGBA float [0..1] at full layer size"""
    L=HEART0.copy()
    for src,dx,dy,rot,st in ((L_HL,-0.20*HW,0.11*HW,-16,TH1),(L_HR,0.20*HW,-0.11*HW,16,TH2)):
        e=HANDS((t-st)/0.50)
        if e<=0: continue
        hh=src
        if abs(rot*(1-e))>0.2:
            M=cv2.getRotationMatrix2D((HW/2,HH/2),rot*(1-e),1.0); hh=cv2.warpAffine(src,M,(HW,HH),flags=cv2.INTER_LINEAR)
        if e<0.9: hh=cv2.GaussianBlur(hh,(0,0),max(0.3,3.5*SC*(1-e)))
        hh=hh.copy(); hh[...,3]*=cl(e*1.6); L=comp(L,hh,dx*(1-e),dy*(1-e))
    xf=ss((t-1.88)/0.30)
    if xf>0:
        o=L_ORIG.copy(); o[...,3]*=xf; L=comp(L,o)
    return L
BASE_NAME=int(YL+HH/2+112*SC); BASE_SLO=BASE_NAME+int(78*SC); DIV_Y=BASE_NAME+int(26*SC)
FN=font(CAIRO,62,'Bold'); FS=font(CAIRO,31,'SemiBold')
def letters(text,f,track):
    out=[]; x=0
    for ch in text:
        cw=dd.textlength(ch,font=f)
        if ch!=' ': out.append([ch,x,cw]+list(glyph(ch,f)))
        x+=cw+track*SC
    return out,x-track*SC
NAME,NW=letters('DAWAH RELIEF D.R.F',FN,7)
SLOG,SW=letters('HOPE. HELP. HUMANITY',FS,11)
T_NAME,T_DIV,T_SLO=1.96,2.30,2.40
# ---------------- background ----------------
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
D0=np.sqrt((xx-CX)**2+((yy-YL)*0.9)**2); ANG=np.arctan2(yy-YL,xx-CX)
random.seed(4); DUST=[(random.uniform(0,W),random.uniform(0,H),random.uniform(1.2,3.4)*SC,random.uniform(-4,4)*SC,random.uniform(-26,-8)*SC,random.uniform(0.10,0.42),random.uniform(0,6.28)) for _ in range(70)]
def _load(p):
    cap=cv2.VideoCapture(p); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        fr.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2RGB),(W,H),interpolation=cv2.INTER_AREA))
    return fr
PLATES=_load(os.environ.get('OUTRO_PLATE',WK+'/outro/plate_lite.mp4'))
def look(PH):
    lum=PH.mean(2,keepdims=True); PH=lum+(PH-lum)*0.86
    PH=np.clip((PH/255)**1.06*255*1.02,0,255); return PH*np.array([0.97,1.0,1.05],np.float32)
PH=None
# look: cooler, a touch of contrast, slight desaturation (matches the retouched intro photo)
# black side shadow (like the intro photo) + soft top/bottom
nx=np.abs(xx-W/2)/(W/2); ny=np.abs(yy-H*0.45)/(H*0.55)
def ssa(x): x=np.clip(x,0,1); return x*x*(3-2*x)
SHADE=(1-0.88*ssa((nx-0.30)/0.70)**1.25)*(1-0.35*ssa((ny-0.55)/0.45))
BNAVY=np.array([16,27,56],np.float32); GNAVY=np.array([14,36,104],np.float32)
RING_IN=bez(0.16,1.0,0.30,1.0)
RINGS=((330,26,0.6,0.0,1.0,0.10),(450,34,-0.45,1.9,0.85,0.22),(600,44,0.32,3.3,0.70,0.34),(780,58,-0.25,0.8,0.55,0.46))
VEIL=np.clip(np.exp(-(((xx-CX)/(600*SC))**2+((yy-(YL+150*SC))/(420*SC))**2))*0.72+np.clip((yy-H*0.48)/(H*0.52),0,1)**1.1*0.45,0,0.86)
FACEPROT=(1-0.92*np.exp(-(((xx-FACE[0]*SC)/(150*SC))**2+((yy-FACE[1]*SC)/(190*SC))**2))).astype(np.float32)
def background(t):
    zs=1+0.16*(0.25*(t/DUR)+0.75*ss(t/DUR))
    FX,FY=FACE[0]*SC,FACE[1]*SC
    PH=look(PLATES[min(int(round(t*FPS)),len(PLATES)-1)].astype(np.float32))
    bg=cv2.warpAffine(PH,np.float32([[zs,0,FX*(1-zs)],[0,zs,FY*(1-zs)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    bg=bg*SHADE[...,None]
    land=t-T_LAND; pulse=math.exp(-((land-0.12)/0.18)**2) if land>-0.2 else 0
    bpulse=beat(t-TB)*0.7
    v=VEIL*ss(t/0.6)
    bg=bg*(1-v[...,None])+BNAVY*v[...,None]
    core=np.zeros((H,W),np.float32); halo=np.zeros((H,W),np.float32)
    for R0,wd,spd,ph,amp,t0 in RINGS:
        u=(t-t0)/0.95
        if u<=0: continue
        e=RING_IN(u); op=ss(u/0.35)
        R=R0*SC*(0.42+0.58*e)*(1+0.015*t+0.05*pulse+0.04*bpulse)
        lit=0.35+0.65*np.clip(np.cos(ANG-(2.3+spd*t+ph+(1-e)*1.2)),0,1)**2
        band=np.exp(-((D0-R)/(wd*SC*0.55))**2)
        core+=amp*band*lit*op; halo+=amp*np.exp(-((D0-R)/(wd*SC*2.4))**2)*lit*op
    a=np.clip(core*0.80+halo*0.42,0,0.88)*(1+0.35*pulse+0.25*bpulse)
    a=a*FACEPROT
    dk=np.minimum(bg,GNAVY); bg=bg*(1-a[...,None])+dk*a[...,None]
    bg=bg+np.array([70,100,170],np.float32)*(np.clip(core,0,1)*0.05)[...,None]
    Ld=np.zeros((H,W),np.float32)
    for x0,y0,r,vx,vy,al0,ph in DUST:
        x=(x0+vx*t)%W; y=(y0+vy*t)%H; al=al0*(0.6+0.4*math.sin(t*1.7+ph))*ss(t/0.6)
        cv2.circle(Ld,(int(x),int(y)),max(1,int(r)),float(al),-1,cv2.LINE_AA)
    bg+=np.array([200,215,255],np.float32)*blur(Ld,1.2)[...,None]*0.8
    return bg
def over(fr,mask,col,x,y,alpha=1.0):
    h,w=mask.shape; x=int(round(x)); y=int(round(y))
    x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    m=mask[y0-y:y1-y,x0-x:x1-x][...,None]*alpha
    fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-m)+np.asarray(col,np.float32)*m
def draw_letters(fr,t,L,total_w,base,col,t0,stag,dur,center_out=True,track_from=0.0,glint=None):
    n=len(L); xs=CX-total_w/2
    for i,(ch,x,cw,m,ox,bl) in enumerate(L):
        c=(x+cw/2-total_w/2)
        order=abs(c)/(total_w/2) if center_out else i/max(n-1,1)
        e=eo((t-(t0+order*stag*n*0.5))/dur,4)
        if e<=0: continue
        spread=track_from*(1-e)*(c/(total_w/2))*SC
        dy=(1-e)*m.shape[0]*0.55
        mm=blur(m,(1-e)*3.5).copy(); y=base-bl+dy; X=xs+x-ox+spread
        cut=int(base+8*SC-y)
        if 0<cut<mm.shape[0]: mm[cut:]=0
        elif cut<=0: continue
        cc=np.asarray(col,np.float32)
        if glint is not None:                                  # bright sweep passing over the letters (L->R)
            gx=xs+x+cw/2; k=math.exp(-((gx-glint)/(60*SC))**2); cc=cc+(255-cc)*k
        over(fr,mm,cc,X,y,alpha=min(1,e*1.3))
# ---------------- frame ----------------
def frame(t):
    fr=background(t); land=t-T_LAND
    acc=np.zeros((H,W),np.float32); rgbacc=np.zeros((H,W,3),np.float32)
    subs=[t-k/FPS/6 for k in range(6)] if t<T_LAND+0.05 else [t]
    bt=beat(t-TB)+0.5*beat(t-3.9)
    LG=logo_rgba(t)
    for tt in subs:
        cy=heart_cy(max(tt,0)); sc=hscale(max(tt,0))*(1+0.055*bt)
        hw,hh=max(2,int(HW*sc)),max(2,int(HH*sc)); hm=cv2.resize(LG,(hw,hh),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC)
        x=int(CX-hw/2); y=int(cy-hh/2); x0,y0=max(x,0),max(y,0); x1,y1=min(x+hw,W),min(y+hh,H)
        if y1>y0 and x1>x0:
            a=hm[y0-y:y1-y,x0-x:x1-x,3]*(1-dotness(max(tt,0))); acc[y0:y1,x0:x1]+=a/len(subs); rgbacc[y0:y1,x0:x1]+=hm[y0-y:y1-y,x0-x:x1-x,:3]*255*a[...,None]/len(subs)
    if t<T_LAND+0.6:                                             # echo trail behind the rising heart
        E=np.zeros((H,W),np.float32)
        for k in range(1,8):
            te=t-k*0.075
            if te<0: break
            cy=heart_cy(te); sc=hscale(te); hw,hh=max(2,int(HW*sc)),max(2,int(HH*sc))
            hm=cv2.resize(HEART0[...,3],(hw,hh),interpolation=cv2.INTER_AREA)*(1-dotness(te))
            x=int(CX-hw/2); y=int(cy-hh/2); x0,y0=max(x,0),max(y,0); x1,y1=min(x+hw,W),min(y+hh,H)
            if y1>y0 and x1>x0:
                E[y0:y1,x0:x1]=np.maximum(E[y0:y1,x0:x1],hm[y0-y:y1-y,x0-x:x1-x]*0.55*(1-k/8)**1.2)
        fade=1-ss((t-T_LAND)/0.5)
        fr=fr+np.array([235,70,80],np.float32)*(blur(E,2.0)*0.75*fade)[...,None]+np.array([255,225,225],np.float32)*(blur(E,14)*0.25*fade)[...,None]
    dn=dotness(t)
    if dn>0.01:
        cy=heart_cy(t); Lb=np.zeros((H,W),np.float32)
        cv2.circle(Lb,(int(CX*4),int(cy*4)),int(4*11*SC),1.0,-1,cv2.LINE_AA,2)
        for k in range(1,36):
            tp=max(t-k*0.004,0); cv2.circle(Lb,(int(CX*4),int(heart_cy(tp)*4)),max(1,int(4*11*SC*(1-k*0.024))),float((1-k/36)**1.6),-1,cv2.LINE_AA,2)
        Lb*=dn*ss(t/0.12)
        fr=fr+np.array([255,238,222],np.float32)*(blur(Lb,8)*0.95)[...,None]+np.array([232,64,58],np.float32)*(blur(Lb,28)*0.6)[...,None]
        fr=fr*(1-Lb[...,None])+255*Lb[...,None]
    rgb=rgbacc/np.maximum(acc,1e-4)[...,None]; A=acc
    flash=math.exp(-max(land,0)/0.16)*(land>-0.02)
    rgb=rgb+(255-rgb)*0.55*flash
    if land>-0.05:
        fr=fr+np.array([210,30,45],np.float32)*(blur(A,26)*(0.30+0.55*flash+0.45*bt))[...,None]
    meet=math.exp(-((t-1.84)/0.10)**2)                           # hands meet: warm flash on the logo
    rgb=rgb+(np.array([255,235,220])-rgb)*0.35*meet
    fr=fr*(1-A[...,None])+rgb*A[...,None]
    for t0,k0 in ((T_LAND,0.75),(TB,0.55)):                     # shock rings: landing + hands meet
        u=(t-t0)/0.7
        if 0<u<1:
            R=(170+430*eo(u,3))*SC; ring=np.exp(-((D0-R)/(5*SC*(1+3*u)))**2)*(1-u)**1.6
            fr=fr+np.array([190,210,255],np.float32)*(ring*k0+blur(ring,10)*0.6*k0/0.75)[...,None]
    # name / divider / slogan
    g=(t-3.30)/0.75; gx=(CX-NW/2-120*SC)+g*(NW+240*SC) if 0<g<1 else None
    draw_letters(fr,t,NAME,NW,BASE_NAME,(248,244,236),T_NAME,0.020,0.50,track_from=34,glint=gx)
    dv=eo((t-T_DIV)/0.5,4)
    if dv>0:
        dw=int(110*SC*dv); cv2.rectangle(fr,(int(CX-dw),DIV_Y-int(2*SC)),(int(CX+dw),DIV_Y+int(2*SC)),(214,30,42),-1)
        if dv<0.97:
            tip=np.exp(-(((xx-CX-dw)/(9*SC))**2+((yy-DIV_Y)/(6*SC))**2))+np.exp(-(((xx-CX+dw)/(9*SC))**2+((yy-DIV_Y)/(6*SC))**2))
            fr=fr+np.array([255,170,150],np.float32)*(blur(tip,3)*1.2)[...,None]
    draw_letters(fr,t,SLOG,SW,BASE_SLO,(196,206,228),T_SLO,0.022,0.45,center_out=False,track_from=16)
    for i,(ch,x,cw,m,ox,bl) in enumerate(SLOG):
        if ch=='.':
            pa=eback((t-(T_SLO+i*0.022+0.35))/0.35)
            if pa>0:
                cx=int(CX-SW/2+x+cw*0.5); cy=int(BASE_SLO-4*SC); cv2.circle(fr,(cx,cy),max(1,int(4.2*SC*pa)),(228,38,46),-1,cv2.LINE_AA)
    # global push + grain + fade to black
    s=1+0.03*ss(t/5.0)
    M=np.array([[s,0,CX*(1-s)],[0,s,YL*(1-s)]],np.float32)
    fr=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    fr=fr+np.random.normal(0,1.4,(H,W,1)).astype(np.float32)
    fr=fr*(1-ss((t-4.45)/0.55))
    return np.clip(fr,0,255).astype(np.uint8)
if __name__=='__main__':
    from multiprocessing import Pool
    only=os.environ.get('ONLY')
    idx=[int(float(x)*FPS) for x in only.split(',')] if only else list(range(N))
    if only:
        for i in idx: cv2.imwrite(OUT.replace('.mp4',f'_{i}.jpg'),cv2.cvtColor(frame(i/FPS),cv2.COLOR_RGB2BGR))
        sys.exit()
    enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for fr in p.imap(frame,[i/FPS for i in idx],chunksize=4): enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); print('ok',OUT,N)
