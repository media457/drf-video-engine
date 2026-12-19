"""D.R.F 5s campaign intro (1080x1920, 30fps), AR/EN/NO.  Usage: INTRO_LANG=ar|en|no [INTRO_BG=photo.jpg] intro.py out.mp4 [scale]
Approved look (Khalid, 2026-12-15): photo bg with slow push to the face, navy glow rings (darken blend), title + "2" badge, keyline.
0.00-1.15 heart rises in from below the frame on a speed-ramp curve (true motion blur), lands at the 2/3 line
          (shock ring + bloom); 1.15-2.05 DAWAH RELIEF D.R.F (Cairo Bold, per-letter mask rise, tracking settles),
          red divider, HOPE. HELP. HUMANITY (Cairo SemiBold, red dots pop)
1.95-3.25 a light ball slips out from behind the heart and orbits it on a tilted 3D ring (behind/in front, depth scale),
          accelerating smoothly; 3.25-3.75 it swings in and cuts the heart: the heart burns away behind the cut front
          while «شتاء دافئ» (Thmanyah) is revealed by the same front - both finish on the same frame.
          Meanwhile the name+slogan drop out and «كسوة أيتام مدرسة خالد بن الوليد» (Cairo) rises in their place.
3.75-5.00 settle push, red bloom, glint sweep, drifting dust, slow camera push-in."""
import sys,os,math,random,subprocess
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
OUT=sys.argv[1]; SC=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
W,H=int(1080*SC),int(1920*SC); FPS=30; DUR=5.0; N=int(DUR*FPS)
WK=os.environ.get('ZAD_WORK','/home/user/zad')
CAIRO='/home/user/fonts_cairo/Cairo.ttf'; THM='/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf'
LANG=os.environ.get('INTRO_LANG','ar'); AR=LANG=='ar'
# per-project text: override with INTRO_TITLE / INTRO_SUB ('|' = line break); the org name block is always English
TITLE=os.environ.get('INTRO_TITLE') or {'ar':'شتاء دافئ','en':'Warm Winter','no':'Varm Vinter'}[LANG]
SUB=os.environ.get('INTRO_SUB') or 'Home Provisions' or {'ar':'كسوة أيتام مدرسة خالد بن الوليد','en':'Winter Clothing for Orphans|Khalid bin Al-Waleed School','no':'Vinterklær til farløse barn|Khalid bin Al-Waleed-skolen'}[LANG]
TDIR='rtl' if AR else None
def cl(x): return min(max(x,0.0),1.0)
def ss(x): x=cl(x); return x*x*(3-2*x)
def eo(x,p=3): x=cl(x); return 1-(1-x)**p
def eback(x,c=1.7): x=cl(x); return 1+(c+1)*(x-1)**3+c*(x-1)**2
def bez(x1,y1,x2,y2):
    """cubic-bezier easing like an AE/CSS graph editor curve"""
    def f(x):
        x=cl(x); lo,hi=0.0,1.0
        for _ in range(28):
            m=(lo+hi)/2; bx=3*(1-m)**2*m*x1+3*(1-m)*m*m*x2+m**3
            lo,hi=(m,hi) if bx<x else (lo,m)
        m=(lo+hi)/2; return 3*(1-m)**2*m*y1+3*(1-m)*m*m*y2+m**3
    return f
RAMP=bez(0.30,0.0,0.0,1.0)          # speed ramp: soft start, very fast middle, long silky landing
def blur(a,s): return cv2.GaussianBlur(a,(0,0),s*SC) if s>0.2 else a
def font(path,size,var=None):
    f=ImageFont.truetype(path,int(size*SC),layout_engine=ImageFont.Layout.RAQM)
    if var: f.set_variation_by_name(var)
    return f
dd=ImageDraw.Draw(Image.new('L',(1,1)))
def glyph(ch,f,direction=None):
    w=int(dd.textlength(ch,font=f,direction=direction))+int(40*SC); h=int(f.size*2.0)
    im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text((20*SC,int(f.size*1.45)),ch,font=f,fill=255,anchor='ls',direction=direction)
    return np.array(im,np.float32)/255, int(20*SC), int(f.size*1.45)        # mask, x-origin, baseline row
# ---------------- layout ----------------
hp=Image.open(WK+'/mo/N_orig.png').convert('RGBA'); HW=int(300*SC); HH=int(hp.height*HW/hp.width)
HEART=np.array(hp.resize((HW,HH),Image.LANCZOS)).astype(np.float32)/255
CX=W/2; YL=H*2/3; Y_START=H+HH*0.75
T_LAND=1.15
Y_START=H+40*SC
def heart_cy(t): return Y_START+(YL-Y_START)*RAMP(t/T_LAND)
GROW=bez(0.55,0.0,0.15,1.0)
def hscale(t): return 0.07+0.93*GROW(cl((t-0.12)/(T_LAND-0.12)))
def dotness(t): return 1-ss((hscale(t)-0.07)/0.22)
BASE_NAME=int(YL+HH/2+118*SC); BASE_SLO=BASE_NAME+int(78*SC); DIV_Y=BASE_NAME+int(26*SC)
# name: per-letter, Latin, tracking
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
# Arabic sub line: per word (RTL)
FA=font(CAIRO,56 if AR else 50,'Bold'); sp=dd.textlength(' ',font=FA)
SUBL=[]
for ln in SUB.split('|'):
    WM=[glyph(w,FA,TDIR)+(dd.textlength(w,font=FA,direction=TDIR),) for w in ln.split()]
    SUBL.append((WM,sum(m[3] for m in WM)+sp*(len(WM)-1)))
SUB_LH=int(66*SC)
# title
LG=Image.open(WK+'/mo/zad_logo_dark.png').convert('RGBA'); LW=int(520*SC); LG=LG.resize((LW,int(LG.height*LW/LG.width)),Image.LANCZOS)
LGA=np.array(LG).astype(np.float32); TM=LGA[...,3]/255; TCOL=LGA[...,:3]; TH_,TW_=TM.shape
# ---------------- ball path (C1-continuous: tilted 3D orbit -> hermite swing through the heart) ----------------
T_B0,T_B1,T_W1=1.95,3.25,3.75
RA,RB,TILT=250*SC,92*SC,math.radians(-18)
ORB=bez(0.10,0.50,0.60,0.45)
PHI0=-math.pi/2; PHI1=PHI0+2*math.pi*1.06
def orbit(u):
    ph=PHI0+(PHI1-PHI0)*ORB(u)
    r=eo(u/0.22,2)
    ex,ey=RA*r*math.cos(ph),RB*r*math.sin(ph)
    x=CX+ex*math.cos(TILT)-ey*math.sin(TILT); y=YL+ex*math.sin(TILT)+ey*math.cos(TILT)
    return np.array([x,y]),math.sin(ph)            # depth: >0 in front, <0 behind
P_END,_=orbit(1.0); V_END=(orbit(1.0)[0]-orbit(0.999)[0])/0.001     # d/du
P_EXIT=np.array([CX-2.1*RA,YL+1.9*RA])
V_EXIT=(P_EXIT-P_END)*1.9
def hermite(u,p0,v0,p1,v1):
    h00=2*u**3-3*u**2+1; h10=u**3-2*u**2+u; h01=-2*u**3+3*u**2; h11=u**3-u**2
    return h00*p0+h10*v0+h01*p1+h11*v1
DUR_O,DUR_S=T_B1-T_B0,T_W1+0.12-T_B1
def ball(t):
    if t<T_B0 or t>T_W1+0.12: return None
    if t<=T_B1:
        p,z=orbit((t-T_B0)/DUR_O); return p,z,ss((t-T_B0)/0.25),1.0
    u=(t-T_B1)/DUR_S
    p=hermite(u,P_END,V_END*DUR_S/DUR_O,P_EXIT,V_EXIT)
    return p,0.35,1.0,1-ss((t-T_W1+0.02)/0.14)
# wipe direction & normalised fronts so heart and title finish together
WD=(P_EXIT-P_END)/np.linalg.norm(P_EXIT-P_END)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
SPROJ=(xx-P_END[0])*WD[0]+(yy-P_END[1])*WD[1]
hy_f=int(YL-HH/2); hx_f=int(CX-HW/2)
hs=SPROJ[hy_f:hy_f+HH,hx_f:hx_f+HW][HEART[...,3]>0.05]; S_H0,S_H1=hs.min(),hs.max()
BD=int(120*SC); BGAP=int(30*SC); OFFX=0
BCX=CX-(TW_+BGAP+BD)/2+BD/2 if AR else CX+(TW_+BGAP+BD)/2-BD/2; BCY=YL+TH_*(0.06 if AR else 0.0)
ty0=int(YL-TH_/2); tx0_=int(CX+OFFX-TW_/2)
def make_badge():
    S=4; d=BD*S; im=Image.new('RGBA',(d,d),(0,0,0,0)); dr=ImageDraw.Draw(im)
    dr.ellipse((0,0,d-1,d-1),fill=(214,30,42,255))
    hl=Image.new('L',(d,d),0); ImageDraw.Draw(hl).ellipse((int(d*0.12),int(d*0.06),int(d*0.88),int(d*0.62)),fill=60)
    hl=hl.filter(__import__('PIL.ImageFilter',fromlist=['x']).GaussianBlur(d*0.08))
    a=np.array(im).astype(np.float32); a[...,:3]+=np.array(hl,np.float32)[...,None]*0.5; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA'); dr=ImageDraw.Draw(im)
    def ink(fs):                                                    # measure the digit's real rendered ink box
        f=ImageFont.truetype(THM.replace('Bold','Black'),fs); g=Image.new('L',(fs*2,fs*2),0); ImageDraw.Draw(g).text((fs//2,fs//2),'2',font=f,fill=255)
        bb=g.getbbox(); return f,(bb[0]-fs//2,bb[1]-fs//2,bb[2]-fs//2,bb[3]-fs//2)
    f,bb=ink(400); fs=int(400*d*0.70/(bb[3]-bb[1])); f,bb=ink(fs)
    dr.text((d/2-(bb[0]+bb[2])/2,d/2-(bb[1]+bb[3])/2),'2',font=f,fill=(255,255,255,255))
    return np.array(im.resize((BD,BD),Image.LANCZOS)).astype(np.float32)/255
BADGE=make_badge()
ts_=SPROJ[ty0:ty0+TH_,tx0_:tx0_+TW_][TM>0.05]; S_T0,S_T1=ts_.min(),ts_.max()
def wipe_frac(t):
    if t<=T_B1: return 0.0
    if t>=T_W1: return 1.0
    b=ball(t); s=(b[0][0]-P_END[0])*WD[0]+(b[0][1]-P_END[1])*WD[1]
    return cl((s-S_H0+40*SC)/(S_H1-S_H0+60*SC))*0.7+0.3*ss((t-T_B1)/(T_W1-T_B1))   # follows the ball, guaranteed done at T_W1
# ---------------- background + dust ----------------
NAVY=np.array([17,29,64],np.float32); DEEP=np.array([3,7,19],np.float32); STEEL=np.array([105,130,190],np.float32)
D0=np.sqrt((xx-CX)**2+((yy-YL)*0.9)**2); G=np.clip(D0/(0.85*H),0,1)[...,None]
BG=NAVY*(1-G)**1.3+DEEP*(1-(1-G)**1.3); ANG=np.arctan2(yy-YL,xx-CX)
random.seed(4); DUST=[(random.uniform(0,W),random.uniform(0,H),random.uniform(1.2,3.4)*SC,random.uniform(-4,4)*SC,random.uniform(-26,-8)*SC,random.uniform(0.10,0.42),random.uniform(0,6.28)) for _ in range(70)]
def _load(p):
    cap=cv2.VideoCapture(p); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        fr.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2RGB),(W,H),interpolation=cv2.INTER_AREA))
    return fr
PLATES=_load(os.environ.get('INTRO_PLATE',WK+'/intro/plate_lite.mp4'))
SHIFT=float(os.environ.get('PLATE_SHIFT','0.22'))
PS=float(os.environ.get('PLATE_SCALE','1.0')); PTOP=float(os.environ.get('PLATE_TOP','-0.14'))
_pw,_ph=int(W*PS),int(H*PS); _px=(W-_pw)//2; _py=int(PTOP*H)
_fx=np.ones((_ph,_pw),np.float32); _k=int(120*SC)
_fx[:, :_k]*=np.linspace(0,1,_k)[None,:]; _fx[:,-_k:]*=np.linspace(1,0,_k)[None,:]
_yy=np.arange(_ph)/_ph; _fx*=np.clip((0.97-_yy)/0.22,0,1)[:,None]**1.4   # plate dissolves into the navy title zone
def plate(t):
    if PS>=0.999: return PLATES[min(int(round(t*FPS)),len(PLATES)-1)].astype(np.float32)
    f=PLATES[min(int(round(t*FPS)),len(PLATES)-1)].astype(np.float32)
    back=cv2.GaussianBlur(cv2.resize(f,(int(W*1.25),int(H*1.25)))[int(H*0.05):int(H*0.05)+H,int(W*0.125):int(W*0.125)+W],(0,0),30*SC)*0.62+np.array([16,27,56],np.float32)*0.18
    fr_=cv2.resize(f,(_pw,_ph),interpolation=cv2.INTER_AREA)
    out=back.copy(); y0=max(_py,0); sy=y0-_py
    m=_fx[sy:sy+H-y0][...,None]; reg=out[y0:y0+_ph-sy,_px:_px+_pw]
    out[y0:y0+_ph-sy,_px:_px+_pw]=reg*(1-m)+fr_[sy:sy+H-y0]*m
    return out
BNAVY=np.array([16,27,56],np.float32)                       # brand navy #101B38
GNAVY=np.array([14,36,104],np.float32)                      # glow navy, leaning blue (darken blend)
RING_IN=bez(0.16,1.0,0.30,1.0)                               # expo-out: rings burst out fast, then glide into place
RINGS=((330,26,0.6,0.0,1.0,0.10),(450,34,-0.45,1.9,0.85,0.22),(600,44,0.32,3.3,0.70,0.34),(780,58,-0.25,0.8,0.55,0.46))
def background(t):
    zs=1+0.0*ss(t/DUR)                                       # gentle push (the plate already moves)
    FX,FY=540*SC,0.18*H
    bg=cv2.warpAffine(plate(t),np.float32([[zs,0,FX*(1-zs)],[0,zs,FY*(1-zs)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    land=t-T_LAND
    pulse=math.exp(-((land-0.12)/0.18)**2) if land>-0.2 else 0
    # navy legibility veil around the logo/title area (keeps white type readable on the photo)
    veil=np.clip(np.exp(-(((xx-CX)/(600*SC))**2+((yy-YL)/(420*SC))**2))*0.55+np.clip((yy-H*0.46)/(H*0.54),0,1)**1.1*0.62,0,0.88)
    bg=bg*(1-veil[...,None])+BNAVY*veil[...,None]
    core=np.zeros((H,W),np.float32); halo=np.zeros((H,W),np.float32)
    for R0,wd,spd,ph,amp,t0 in RINGS:
        u=(t-t0)/0.95
        if u<=0: continue
        e=RING_IN(u); op=ss(u/0.35)
        R=R0*SC*(0.42+0.58*e)*(1+0.015*t+0.05*pulse)
        lit=0.35+0.65*np.clip(np.cos(ANG-(2.3+spd*t+ph+(1-e)*1.2)),0,1)**2
        band=np.exp(-((D0-R)/(wd*SC*0.55))**2)
        core+=amp*band*lit*op; halo+=amp*np.exp(-((D0-R)/(wd*SC*2.4))**2)*lit*op
    a=np.clip(core*0.80+halo*0.42,0,0.88)*(1+0.35*pulse)
    # DARKEN blend (per-channel min) with a blue-leaning navy, then mixed by the ring opacity
    dk=np.minimum(bg,GNAVY)
    bg=bg*(1-a[...,None])+dk*a[...,None]
    edge=np.clip(core,0,1)*0.05                               # faint cool sheen on the ring cores so they read as glow, not paint
    bg=bg+np.array([70,100,170],np.float32)*edge[...,None]
    # dust (soft bokeh, slow upward drift)
    L=np.zeros((H,W),np.float32)
    for x0,y0,r,vx,vy,a,ph in DUST:
        x=(x0+vx*t)%W; y=(y0+vy*t)%H; al=a*(0.6+0.4*math.sin(t*1.7+ph))*ss(t/0.6)
        cv2.circle(L,(int(x),int(y)),max(1,int(r)),float(al),-1,cv2.LINE_AA)
    bg+=np.array([200,215,255],np.float32)*blur(L,1.2)[...,None]*0.8
    return bg
def over(fr,mask,col,x,y,alpha=1.0):
    h,w=mask.shape; x=int(round(x)); y=int(round(y))
    x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    m=mask[y0-y:y1-y,x0-x:x1-x][...,None]*alpha
    fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-m)+np.asarray(col,np.float32)*m
def add_glow(fr,mask,col,x,y,s,k):
    big=np.zeros((H,W),np.float32); h,w=mask.shape; x=int(x); y=int(y)
    x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return fr
    big[y0:y1,x0:x1]=mask[y0-y:y1-y,x0-x:x1-x]
    return fr+np.asarray(col,np.float32)*(blur(big,s)*k)[...,None]
# ---------------- text animators ----------------
def draw_letters(fr,t,L,total_w,base,col,t0,stag,dur,exit_t=None,center_out=True,track_from=0.0):
    n=len(L); xs=CX-total_w/2
    for i,(ch,x,cw,m,ox,bl) in enumerate(L):
        c=(x+cw/2-total_w/2)
        order=abs(c)/(total_w/2) if center_out else i/max(n-1,1)
        e=eo((t-(t0+order*stag*n*0.5))/dur,4)
        if e<=0: continue
        out=0.0
        if exit_t is not None: out=ss((t-(exit_t+i*0.008))/0.24)
        if out>=1: continue
        spread=track_from*(1-e)*(c/(total_w/2))*SC
        dy=(1-e)*m.shape[0]*0.55+out*m.shape[0]*0.6
        mm=blur(m,(1-e)*3.5+out*4); y=base-bl+dy; X=xs+x-ox+spread
        cut=int(base+8*SC-y)                      # mask: glyph only visible above its own baseline line
        mm=mm.copy()
        if 0<cut<mm.shape[0]: mm[cut:]=0
        elif cut<=0: continue
        over(fr,mm,col,X,y,alpha=min(1,e*1.3)*(1-out))
def draw_words_ar(fr,t,base,t0,exit_t=None):
    k=0
    for li,(WM,AW) in enumerate(SUBL):
        b=base+li*SUB_LH; x=CX+AW/2 if AR else CX-AW/2
        for i,(m,ox,bl,ww) in enumerate(WM):
            if AR: x-=ww
            e=eo((t-(t0+k*0.07))/0.42,4); k+=1
            if e>0:
                dy=(1-e)*m.shape[0]*0.5; mm=blur(m,(1-e)*3.5).copy(); y=b-bl+dy; cut=int(b+18*SC-y)
                if 0<cut<mm.shape[0]: mm[cut:]=0
                if cut>0: over(fr,mm,(250,245,236),x-ox,y,alpha=min(1,e*1.3))
            x+=(-sp if AR else ww+sp)
# ---------------- counter line: 100 Food Parcels  •  100 Families ----------------
FCN=font(CAIRO,56,'Black'); FCT=font(CAIRO,38,'SemiBold')
CNT=bez(0.45,0.0,0.12,1.0)                                   # counter speed ramp: eases in, races, long soft landing
SLOTW=dd.textlength('100',font=FCN); GAP=14*SC
TOK=[('n',0.05),('t','Food Parcels'),('d','•'),('n',0.15),('t','Families')]
def _tw(k):
    return SLOTW if k[0]=='n' else dd.textlength(k[1],font=FCT)
CW=sum(_tw(k) for k in TOK)+GAP*(len(TOK)-1)
GC={}
def gl(txt,f):
    key=(txt,id(f))
    if key not in GC: GC[key]=glyph(txt,f)
    return GC[key]
def draw_count(fr,t,base,t0):
    x=CX-CW/2
    for i,k in enumerate(TOK):
        w=_tw(k); e=eo((t-(t0+i*0.06))/0.42,4)
        if e>0:
            dy=(1-e)*28*SC; al=min(1,e*1.3)
            if k[0]=='n':
                u=cl((t-(t0+k[1]))/0.70); v=int(round(100*CNT(u)))
                m,ox,bl=gl(str(v),FCN); mw=dd.textlength(str(v),font=FCN)
                X=x+(w-mw)/2-ox; Y=base-bl+dy
                land=math.exp(-((t-(t0+k[1]+0.70))/0.14)**2)
                if u<1: m=blur(m,0.6+1.2*math.sin(math.pi*u))
                globals()['fr_']=None
                over(fr,m*al,(238,52,60),X,Y)
                g=add_glow(np.zeros_like(fr),m,(230,40,50),X,Y,10,0.55+0.9*land)
                fr+=g
                over(fr,m*al*0.35*land,(255,235,225),X,Y)
            else:
                f=FCT; col=(206,214,232) if k[0]=='t' else (228,38,46)
                m,ox,bl=gl(k[1],f); over(fr,blur(m,(1-e)*3)*al,col,x-ox,base-bl+dy)
        x+=w+GAP
# ---------------- frame ----------------
def frame(t):
    fr=background(t)
    land=t-T_LAND
    # --- heart: speed-ramp entry with sub-frame motion blur ---
    wf=wipe_frac(t)
    if wf<1:
        acc=np.zeros((H,W),np.float32); rgbacc=np.zeros((H,W,3),np.float32)
        subs=[t-k/FPS/6 for k in range(6)] if t<T_LAND+0.05 else [t]
        for tt in subs:
            cy=heart_cy(max(tt,0)); sc=hscale(max(tt,0))
            hw,hh=max(2,int(HW*sc)),max(2,int(HH*sc)); hm=cv2.resize(HEART,(hw,hh),interpolation=cv2.INTER_AREA)
            x=int(CX-hw/2); y=int(cy-hh/2); x0,y0=max(x,0),max(y,0); x1,y1=min(x+hw,W),min(y+hh,H)
            if y1>y0 and x1>x0:
                a=hm[y0-y:y1-y,x0-x:x1-x,3]*(1-dotness(max(tt,0))); acc[y0:y1,x0:x1]+=a/len(subs); rgbacc[y0:y1,x0:x1]+=hm[y0-y:y1-y,x0-x:x1-x,:3]*255*a[...,None]/len(subs)
        if t<T_LAND+0.6:                                              # echo trail: soft repeating ghosts behind the rising heart
            E=np.zeros((H,W),np.float32)
            for k in range(1,8):
                te=t-k*0.075
                if te<0: break
                cy=heart_cy(te); sc=hscale(te); hw,hh=max(2,int(HW*sc)),max(2,int(HH*sc))
                hm=cv2.resize(HEART[...,3],(hw,hh),interpolation=cv2.INTER_AREA)*(1-dotness(te))
                x=int(CX-hw/2); y=int(cy-hh/2); x0,y0=max(x,0),max(y,0); x1,y1=min(x+hw,W),min(y+hh,H)
                if y1>y0 and x1>x0:
                    E[y0:y1,x0:x1]=np.maximum(E[y0:y1,x0:x1],hm[y0-y:y1-y,x0-x:x1-x]*0.55*(1-k/8)**1.2)
            fade=1-ss((t-T_LAND)/0.5)
            fr=fr+np.array([235,70,80],np.float32)*(blur(E,2.0)*0.75*fade)[...,None]+np.array([255,225,225],np.float32)*(blur(E,14)*0.25*fade)[...,None]
        dn=dotness(t)
        if dn>0.01:                                                  # the glowing dot it is born from
            cy=heart_cy(t); Lb=np.zeros((H,W),np.float32)
            cv2.circle(Lb,(int(CX*4),int(cy*4)),int(4*11*SC),1.0,-1,cv2.LINE_AA,2)
            for k in range(1,36):                                     # comet tail below the dot
                tp=max(t-k*0.004,0); cv2.circle(Lb,(int(CX*4),int(heart_cy(tp)*4)),max(1,int(4*11*SC*(1-k*0.024))),float((1-k/36)**1.6),-1,cv2.LINE_AA,2)
            Lb*=dn*ss(t/0.12)
            fr=fr+np.array([255,238,222],np.float32)*(blur(Lb,8)*0.95)[...,None]+np.array([232,64,58],np.float32)*(blur(Lb,28)*0.6)[...,None]
            fr=fr*(1-Lb[...,None])+255*Lb[...,None]
        rgb=rgbacc/np.maximum(acc,1e-4)[...,None]; A=acc.copy()
        flash=math.exp(-max(land,0)/0.16)*(land>-0.02)
        rgb=rgb+(255-rgb)*0.55*flash
        if t>T_B1:                                                   # burn away behind the cut front
            sb=S_H0-40*SC+wf*(S_H1-S_H0+80*SC)
            gone=np.clip((sb-SPROJ)/(26*SC)+0.5,0,1); edge=np.exp(-((SPROJ-sb)/(10*SC))**2)*A
            A=A*(1-gone); rgb=rgb*(1-0.45*ss((t-T_B1)/0.15)); rgb=rgb+(np.array([255,220,190])-rgb)*np.clip(edge*1.4,0,1)[...,None]
            fr=fr+np.array([255,150,90],np.float32)*(blur(edge,6)*0.9)[...,None]
        if land>-0.05:
            fr=fr+np.array([210,30,45],np.float32)*(blur(A,26)*(0.30+0.55*flash))[...,None]
        fr=fr*(1-A[...,None])+rgb*A[...,None]
        HA=A
    else: HA=np.zeros((H,W),np.float32)
    # --- shock ring on landing ---
    if 0<land<0.7:
        u=land/0.7; R=(170+430*eo(u,3))*SC
        ring=np.exp(-((D0-R)/(5*SC*(1+3*u)))**2)*(1-u)**1.6
        fr=fr+np.array([190,210,255],np.float32)*(ring*0.75+blur(ring,10)*0.6)[...,None]
    # --- title revealed by the same front ---
    if t>T_B1:
        st=S_T0-30*SC+wf*(S_T1-S_T0+60*SC)
        reg=SPROJ[ty0:ty0+TH_,tx0_:tx0_+TW_]
        rv=np.clip((st-reg)/(20*SC)+0.5,0,1); hot=np.exp(-((reg-st)/(9*SC))**2)*(wf<1)
        settle=eo((t-T_W1)/0.45,3); s_=1+0.035*settle+0.012*cl((t-T_W1-0.45)/0.8)
        m=TM*rv; hotm=TM*hot
        if s_!=1:
            m=cv2.resize(m,(int(TW_*s_),int(TH_*s_)),interpolation=cv2.INTER_CUBIC); hotm=cv2.resize(hotm,m.shape[::-1])
        h,w=m.shape; X=CX+OFFX*s_-w/2; Y=YL-h/2
        pulse=math.exp(-((t-T_W1-0.05)/0.22)**2)
        fr=add_glow(fr,m,(220,34,46),X,Y,22,0.18+0.35*pulse)
        fr=add_glow(fr,m,(255,200,160),X,Y,6,0.25*pulse)
        g=(t-4.0)/0.62                                          # glint sweep (right to left, reading direction); red fills in behind it
        xa=np.arange(w,dtype=np.float32)[None,:]; pos=((w-xa) if AR else xa)+np.arange(h,dtype=np.float32)[:,None]*0.35; L_=w+h*0.35
        red=np.zeros((h,w),np.float32)
        IV=np.array([250,245,236],np.float32); RD=np.array([226,36,48],np.float32)
        col=cv2.resize(TCOL,(w,h),interpolation=cv2.INTER_CUBIC) if (w,h)!=(TW_,TH_) else TCOL
        if red.max()>0: fr=add_glow(fr,m*red,(200,20,35),X,Y,30,0.55)
        if red.max()>0:                                       # thin white keyline appears with the red, separating the word from the photo
            k=max(3,int(round(5*SC))|1); mo=np.clip(m,0,1)
            ring_=np.clip(cv2.dilate(mo,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))-mo,0,1)
            ring_=cv2.GaussianBlur(ring_,(0,0),0.6)*cv2.dilate(red,np.ones((k,k),np.uint8))
            over(fr,ring_*0.95,(255,255,255),X,Y); fr=add_glow(fr,ring_,(255,255,255),X,Y,3,0.25)
        Xi,Yi=int(round(X)),int(round(Y)); x0,y0=max(Xi,0),max(Yi,0); x1,y1=min(Xi+w,W),min(Yi+h,H)
        mm=np.clip(m,0,1)[y0-Yi:y1-Yi,x0-Xi:x1-Xi][...,None]
        fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-mm)+col[y0-Yi:y1-Yi,x0-Xi:x1-Xi]*mm
        fr=add_glow(fr,hotm,(255,190,120),X,Y,5,1.4); over(fr,np.clip(hotm,0,1)*0.9,(255,236,210),X,Y)
        if 0<g<1:
            band=np.exp(-((pos-g*L_)/(22*SC))**2)
            gm=m*band; over(fr,np.clip(gm,0,1)*0.9,(255,250,240),X,Y); fr=add_glow(fr,gm,(255,230,200),X,Y,9,0.9)
        bp=-1
        if bp>0:
            e=eback(bp,2.0); d=max(2,int(BD*e*s_)); bx=CX+(BCX-CX)*s_; by=BCY
            bm=cv2.resize(BADGE,(d,d),interpolation=cv2.INTER_AREA if e<1 else cv2.INTER_CUBIC)
            fr=add_glow(fr,bm[...,3],(220,30,45),bx-d/2,by-d/2,20,0.55+0.5*math.exp(-((bp-0.25)/0.3)**2))
            rot=(1-cl(bp))*-25
            if abs(rot)>0.5:
                Mr=cv2.getRotationMatrix2D((d/2,d/2),rot,1.0); bm=cv2.warpAffine(bm,Mr,(d,d))
            Xb,Yb=int(round(bx-d/2)),int(round(by-d/2)); a=bm[...,3:4]
            fr[Yb:Yb+d,Xb:Xb+d]=fr[Yb:Yb+d,Xb:Xb+d]*(1-a)+bm[...,:3]*255*a
            if bp<1:
                rr=(BD*0.5+BD*0.9*eo(bp))*s_; dist=np.sqrt((xx-bx)**2+(yy-by)**2)
                ring=np.exp(-((dist-rr)/(3*SC))**2)*(1-bp)**1.5
                fr=fr+np.array([255,190,180],np.float32)*(ring*0.8+blur(ring,6)*0.5)[...,None]
    # --- name / divider / slogan, then hand-over to the project line ---
    EX=3.20
    draw_letters(fr,t,NAME,NW,BASE_NAME,(248,244,236),T_LAND+0.02,0.020,0.50,exit_t=EX,track_from=34)
    dv=eo((t-1.42)/0.5,4)*(1-ss((t-EX-0.1)/0.35))
    if dv>0:
        dw=int(110*SC*dv); cv2.rectangle(fr,(int(CX-dw),DIV_Y-int(2*SC)),(int(CX+dw),DIV_Y+int(2*SC)),(214,30,42),-1)
        if dv<0.97:
            tip=np.exp(-(((xx-CX-dw)/(9*SC))**2+((yy-DIV_Y)/(6*SC))**2))+np.exp(-(((xx-CX+dw)/(9*SC))**2+((yy-DIV_Y)/(6*SC))**2))
            fr=fr+np.array([255,170,150],np.float32)*(blur(tip,3)*1.2)[...,None]
    draw_letters(fr,t,SLOG,SW,BASE_SLO,(196,206,228),1.55,0.022,0.45,exit_t=EX+0.05,center_out=False,track_from=16)
    for i,(ch,x,cw,m,ox,bl) in enumerate(SLOG):              # red dots pop
        if ch=='.':
            pa=eback((t-(1.55+i*0.022*len(SLOG)*0.5/len(SLOG)*2+0.35))/0.35)*(1-ss((t-EX-0.05)/0.3))
            if pa>0:
                cx=int(CX-SW/2+x+cw*0.5); cy=int(BASE_SLO-4*SC); cv2.circle(fr,(cx,cy),max(1,int(4.2*SC*pa)),(228,38,46),-1,cv2.LINE_AA)
    LB=int(YL+TH_/2+84*SC)
    draw_words_ar(fr,t,LB+int(40*SC)-int(40*SC*RAMP((t-3.40)/0.60)),3.35)   # project name rises under the logo
    draw_count(fr,t,LB+int(66*SC)+int(30*SC)-int(30*SC*RAMP((t-3.55)/0.60)),3.55)
    # --- ball (comet trail, depth scale, occluded by the heart when behind) ---
    b=ball(t)
    if b:
        L=np.zeros((H,W),np.float32)
        for j in range(14):
            pb=ball(t-j*0.008)
            if not pb: continue
            (x,y),z,rs,al=pb; dep=0.78+0.32*(z+1)/2
            cv2.circle(L,(int(x*4),int(y*4)),max(1,int(4*10.5*SC*rs*dep*(1-j*0.055))),float(al*(1-j/14)**1.6),-1,cv2.LINE_AA,2)
        z=b[1]
        if z<0: L=L*(1-np.clip(HA*1.2,0,1))*(1-0.25*(-z))
        g1=blur(L,8); g2=blur(L,28)
        fr=fr+np.array([255,238,222],np.float32)*(g1*0.95)[...,None]+np.array([232,64,58],np.float32)*(g2*0.6)[...,None]
        fr=fr*(1-L[...,None])+255*L[...,None]
    # --- camera push-in + grain ---
    s=1+0.035*ss(t/5.0)
    M=np.array([[s,0,CX*(1-s)],[0,s,YL*(1-s)]],np.float32)
    fr=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    fr=fr+np.random.normal(0,1.4,(H,W,1)).astype(np.float32)
    return np.clip(fr,0,255).astype(np.uint8)
if __name__=='__main__':
    from multiprocessing import Pool
    idx=list(range(N))
    enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for fr in p.imap(frame,[i/FPS for i in idx],chunksize=4): enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); print('ok',OUT,N)
