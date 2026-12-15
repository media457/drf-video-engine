"""Khalid (from Bisan) template @1080x1920: caption v3 'from cold to warmth' (approved Al-Naseem style, natively re-built at 1.5x),
heart watermark + Vipps badge (heartbeat synced, 7.2s), progress-line frame closing at end-card start."""
import os,sys,math
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../eng')
from timeline import END,BLACK
import json
PLACE=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../audio/vo_place.json'))
W,H=1080,1920; K=1.5
FONT=os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
BRAND=os.environ.get('DRF_BRAND','/tmp/drf-video-engine/brand/')
LANG=os.environ.get('VLANG','ar')
FS=int((58 if LANG=='ar' else 44)*K)
CF=ImageFont.truetype(FONT,FS,layout_engine=ImageFont.Layout.RAQM)
dd=ImageDraw.Draw(Image.new('L',(1,1)))
DIR='rtl' if LANG=='ar' else 'ltr'
def tl(s): return dd.textlength(s,font=CF,direction=DIR) if s else 0
HH=int(FS*1.9); BL=int(FS*1.3); LH=int(FS*(1.42 if LANG=='ar' else 1.36)); Y0=int(840*K)
PADL=int(6*K)
def line_mask(text,key):
    w=int(tl(text))+2*PADL
    m=Image.new('L',(w,HH),0); ImageDraw.Draw(m).text((PADL,BL),text,font=CF,fill=255,anchor='ls',direction=DIR)
    ma=np.array(m,np.float32)/255; km=np.zeros_like(ma)
    if key and key in text:
        st=text.index(key); pre=text[:st]
        if DIR=='rtl':
            x1=w-PADL-(tl(pre.rstrip())+tl(' ') if pre.strip() else 0); x0=x1-tl(key)
        else:
            x0=PADL+tl(pre); x1=x0+tl(key)
        a,b=max(int(x0)-3,0),min(int(x1)+3,w); km[:,a:b]=ma[:,a:b]
    return ma,km
# 22 VO phrases, placed on the picture (vo_place.json): (start,end) in video seconds
PH=[(p['at']+0.04,p['at']+p['b']-p['a']-0.06) for p in PLACE]
off=lambda v:v
GT=[(["من يلبس اليتيم","معطفه؟"],"اليتيم",[0]),
(["في مدرسة","خالد بن الوليد"],"خالد بن الوليد",[1]),
(["بين الركام والخيام"],"الركام",[2]),
(["أطفال غاب عنهم","من كان يدفئهم"],"غاب",[3,4]),
(["فجئناهم"],"فجئناهم",[5]),
(["نعرفهم اسمًا","اسمًا"],None,[6,7]),
(["جلسنا عند أقدامهم"],"أقدامهم",[8]),
(["نلبسهم بأيدينا"],"بأيدينا",[9]),
(["كما كانت ستفعل","يد أب غائب"],"يد أب غائب",[10]),
(["جورب دافئ","حذاء جديد"],None,[11,12]),
(["ومعطف يغلق","حتى آخره"],"ومعطف",[13]),
(["وتركوا البرد خلفهم","على الأرض"],"البرد",[14,15]),
(["فوقفوا أمامنا"],None,[16]),
(["كأنهم يرون أنفسهم","لأول مرة"],"لأول مرة",[17]),
(["الشتاء لن يتغير"],None,[18]),
(["لكنهم لن يواجهوه","وحدهم بعد اليوم"],"وحدهم",[19]),
(["مؤسسة دعوة الإغاثية"],"دعوة",[20]),
(["دفء يصل","إلى من فقد الدفء"],"دفء يصل",[21])]
def build(GT,PH,off,tl):
    G2=[]
    for lines,key,pis in GT:
        words=[(li,w) for li,t in enumerate(lines) for w in t.split()]
        chars=[len(w)+1.5 for _,w in words]; tot=sum(chars)
        spans=[(off(PH[i][0]),off(PH[i][1])) for i in pis]; dur=sum(e-s for s,e in spans)
        def at(fr):
            x=fr*dur
            for s,e in spans:
                if x<=e-s+1e-6: return s+x
                x-=e-s
            return spans[-1][1]
        tims=[]; c=0
        if len(pis)==len(lines) and len(lines)>1:
            for li,(s0,e0) in enumerate(spans):
                ws=[len(w)+1.5 for l2,w in words if l2==li]; tt=sum(ws); cc=0
                for ch in ws:
                    a=s0+(e0-s0)*cc/tt; cc+=ch; tims.append((a,s0+(e0-s0)*cc/tt-0.04))
        else:
            for ch in chars:
                a=at(c/tot); c+=ch; b=at(c/tot); tims.append((a,b-0.04))
        G=[]
        for li,text in enumerate(lines):
            Wd=tl(text); ext=[]; tim=[]; pos=0
            for k,(l2,w) in enumerate(words):
                if l2!=li: continue
                st=text.index(w,pos); pre=text[:st]; pos=st+len(w)
                if DIR=='rtl':
                    xr=Wd-(tl(pre.strip())+(tl(' ') if pre.strip() else 0)); xl=xr-tl(w)
                else:
                    xl=tl(pre); xr=xl+tl(w)
                ext.append((xr,xl)); tim.append(tims[k])
            G.append(dict(text=text,ext=ext,tim=tim))
        G2.append(dict(lines=G,key=key))
    return G2
GT_EN=[(["Who Helps The Orphan","Into His Coat?"],"Orphan",[0]),
(["At Khalid Bin","Al-Waleed School"],"Khalid Bin",[1]),
(["Among The Rubble","And The Tents"],"Rubble",[2]),
(["Children Who Have Lost","Those Who Kept Them Warm"],"Lost",[3,4]),
(["So We Came To Them"],"Came",[5]),(["We Know Them,","Name By Name"],None,[6,7]),
(["We Sat Down","At Their Feet"],"Their Feet",[8]),(["Dressing Them With","Our Own Hands"],"Own Hands",[9]),
(["As An Absent Father's Hand","Would Have Done"],"Absent Father's Hand",[10]),(["Warm Socks,","New Shoes"],None,[11,12]),
(["And A Coat Zipped","All The Way Up"],"Coat",[13]),(["They Left The Cold","Behind Them, On The Ground"],"Cold",[14,15]),
(["Then They Stood","Before Us"],None,[16]),(["As If Seeing Themselves","For The First Time"],"First Time",[17]),
(["Winter Will Not Change"],None,[18]),(["But From Today, They Will","Not Face It Alone"],"Alone",[19]),
(["Dawah Relief Foundation"],"Dawah Relief",[20]),(["Warmth That Reaches Those","Who Lost Their Warmth"],"Warmth",[21])]
GT_NO=[(["Hvem Hjelper Det Farløse","Barnet I Jakken?"],"Farløse",[0]),
(["På Khalid Bin","Al-Waleed-Skolen"],"Khalid Bin",[1]),
(["Mellom Ruiner","Og Telt"],"Ruiner",[2]),
(["Barn Som Har Mistet","Dem Som Holdt Dem Varme"],"Mistet",[3,4]),
(["Så Kom Vi Til Dem"],"Kom",[5]),(["Vi Kjenner Dem,","Navn For Navn"],None,[6,7]),
(["Vi Satte Oss","Ved Føttene Deres"],"Føttene",[8]),(["Og Kledde På Dem","Med Egne Hender"],"Egne Hender",[9]),
(["Slik En Fraværende Fars","Hånd Ville Ha Gjort"],"Fraværende Fars",[10]),(["Varme Sokker,","Nye Sko"],None,[11,12]),
(["Og En Jakke,","Glidelåsen Helt Opp"],"Jakke",[13]),(["Kulden La De Bak Seg,","På Bakken"],"Kulden",[14,15]),
(["Så Sto De","Foran Oss"],None,[16]),(["Som Om De Så Seg Selv","For Første Gang"],"Første Gang",[17]),
(["Vinteren Vil Ikke","Forandre Seg"],None,[18]),(["Men Fra I Dag Skal De","Ikke Møte Den Alene"],"Alene",[19]),
(["Dawah Relief Foundation"],"Dawah Relief",[20]),(["Varme Som Når Dem","Som Mistet Varmen"],"Varme",[21])]
if LANG!='ar':
    PL=json.load(open(os.path.dirname(os.path.abspath(__file__))+f'/../audio/vo_place_{LANG}.json'))
    PH=[(p['at']+0.04,p['at']+p['b']-p['a']-0.06) for p in PL]
    GT=GT_EN if LANG=='en' else GT_NO
GROUPS=build(GT,PH,off,tl)
def eo(x): x=min(max(x,0),1); return 1-(1-x)**3
def ss(x): x=min(max(x,0),1); return x*x*(3-2*x)
def blur(a,r):
    if r<0.3: return a
    return cv2.GaussianBlur(a,(0,0),r*0.85)
COOL=np.array([196,214,240],np.float32); IVORY=np.array([248,242,231],np.float32)
AMBER=np.array([255,176,92],np.float32); RED=np.array([228,38,46],np.float32); WARM=np.array([255,150,80],np.float32)
MS={}; TOP=np.linspace(1.04,0.86,HH,dtype=np.float32)[:,None]
PROG_END=END
def captions(fr,t):
    A=np.zeros((H,W),np.float32); WC=np.zeros((H,W),np.float32)
    KA=A.copy(); KH=A.copy(); UL=A.copy(); ST=A.copy(); BK=A.copy(); LT=np.ones((H,W),np.float32); any_=False
    for gi,g in enumerate(GROUPS):
        gs=g['lines'][0]['tim'][0][0]-0.15; ge=g['lines'][-1]['tim'][-1][1]+0.7
        if gi+1<len(GROUPS): ge=min(ge,GROUPS[gi+1]['lines'][0]['tim'][0][0]-0.4)
        ge=min(ge,PROG_END-0.75)
        if gs<BLACK[0]: ge=min(ge,BLACK[0]-0.5)
        if not (gs<=t<=ge+0.45): continue
        u=ss((t-ge)/0.45) if t>ge else 0
        n=len(g['lines'])
        for li,L in enumerate(g['lines']):
            key=g['key'] if (g['key'] and g['key'] in L['text']) else None
            m,km=MS.setdefault((L['text'],key),line_mask(L['text'],key)); h,w=m.shape
            drift=(t-gs)*3.0*K
            x0=int((W-w)/2); y0=int(Y0+li*LH-BL-(n-1)*LH//2-drift-u*16*K)
            if y0<0 or y0+h>H: continue
            for wi,((s,e),(xr,xl)) in enumerate(zip(L['tim'],L['ext'])):
                ts=s-0.1; p=(t-ts)/0.5
                if p<=0: continue
                ue=ss((t-ge-0.04*(len(L['tim'])-wi))/0.4) if t>ge else 0
                a,b=max(int(xl)+1,0),min(int(xr)+int(12*K),w); ww=b-a
                if ww<=0: continue
                pe=eo(p); xs=np.arange(ww,dtype=np.float32)
                if DIR=='rtl':
                    edge=ww*(1-ss(p*1.25)); wipe=np.clip((xs-edge)/(14*K)+0.5,0,1)[None,:]
                else:
                    edge=ww*ss(p*1.25); wipe=np.clip((edge-xs)/(14*K)+0.5,0,1)[None,:]
                wm=m[:,a:b]*wipe; wk=km[:,a:b]*wipe
                r=((1-pe)*4.5+ue*5)*K; dy=int((1-pe)*16*K)
                al=(1-ue); wm=blur(wm,r)*al; wk=blur(wk,r)*al
                ys=y0+dy; sl=(slice(ys,ys+h),slice(x0+a,x0+b))
                A[sl]=np.maximum(A[sl],wm); KA[sl]=np.maximum(KA[sl],wk)
                WC[sl]=np.maximum(WC[sl],(wm>0.01)*ss((t-ts)/0.9))
                LT[sl]=np.where(wm>0.01,TOP,LT[sl])
                if 0<p<0.85:
                    gl=np.exp(-((xs-edge)/(7*K))**2)[None,:]*m[:,a:b]*(1-p)
                    KH[sl]=np.maximum(KH[sl],gl*al)
                any_=True
            if key:
                st=L['text'].index(key); pre=L['text'][:st]
                kr=w-PADL-(tl(pre.rstrip())+tl(' ') if pre.strip() else 0); kl=kr-tl(key)
                if DIR=='ltr': kl=PADL+tl(pre); kr=kl+tl(key)
                P=PADL
                kt=[(s,e) for (s,e),(xr,xl) in zip(L['tim'],L['ext']) if xl+P>=kl-8*K and xr+P<=kr+14*K]
                if kt:
                    k0=kt[0][0]; k1=kt[-1][1]
                    ign=ss((t-k0)/0.7)*(1-u)
                    sl=(slice(y0,y0+h),slice(x0,x0+w))
                    BK[sl]=np.maximum(BK[sl],km*ign)
                    q=eo((t-k0)/max(k1-k0+0.35,0.5))
                    if q>0 and u<1:
                        uy=int(y0+BL+18*K)
                        xx=np.arange(W,dtype=np.float32)-x0
                        if DIR=='rtl':
                            xh=kr-(kr-kl)*q; body=((xx>=xh)&(xx<=kr)).astype(np.float32)*(1-u)
                        else:
                            xh=kl+(kr-kl)*q; body=((xx>=kl)&(xx<=xh)).astype(np.float32)*(1-u)
                        UL[uy:uy+4,:]=np.maximum(UL[uy:uy+4,:],body[None,:])
                        head=np.exp(-((xx-xh)/(10*K))**2)*(q<1)*(1-u)
                        ST[uy-2:uy+6,:]=np.maximum(ST[uy-2:uy+6,:],head[None,:])
                    sp=(t-k0-0.15)/0.9
                    if 0<sp<1:
                        cy=y0+int(BL*0.62); cx=x0+(kl+kr)/2
                        xx=np.arange(W,dtype=np.float32)
                        streak=np.exp(-((xx-cx)/((90+260*sp)*K))**2)*np.sin(np.pi*sp)*0.9
                        ST[cy-2:cy+2,:]=np.maximum(ST[cy-2:cy+2,:],streak[None,:])
    if not any_: return fr
    allA=np.maximum(A,UL)
    bkl=blur(allA,38*K)*(0.16+0.04*np.sin(t*2.2))
    fr=fr*(1-np.clip(blur(allA,10*K)*0.72+blur(allA,2.5*K)*0.5,0,0.9)[...,None])
    fr=fr+WARM*bkl[...,None]*0.9
    fr=fr+AMBER*(blur(BK,5*K)*0.35)[...,None]+RED*(blur(BK,16*K)*0.55+blur(BK,34*K)*0.25)[...,None]
    fr=fr+np.array([255,215,170],np.float32)*(blur(ST,3*K)*0.9+blur(ST,10*K)*0.5)[...,None]+255*(blur(KH,2*K)*0.8)[...,None]
    w_=WC[...,None]
    base=COOL*(1-w_)+IVORY*w_
    ign=np.clip(blur(BK,1*K),0,1)[...,None]
    kcol=IVORY*(1-ign)+(AMBER*(1-ign)+RED*ign)*ign
    col=np.where(KA[...,None]>0.02,kcol,base)*LT[...,None]
    col=np.where(UL[...,None]>0,RED*1.05,col)
    a=allA[...,None]
    return np.clip(fr*(1-a)+col*a,0,255)
yy=np.arange(H,dtype=np.float32)
SCRIM=(1-0.42*np.clip((yy-640*K)/(460*K),0,1)**1.4)[:,None,None].astype(np.float32)
# ---------- corner: heart watermark + Vipps badge ----------
ic=Image.open(BRAND+'watermark-icon.png').convert('RGBA')
ic=ic.crop(ic.split()[3].point(lambda v:255 if v>10 else 0).getbbox())
W0=int(78*K); ICB=ic.resize((W0*3,int(ic.height*W0*3/ic.width)),Image.LANCZOS); LHh=ICB.height/3
CX,CY=40*K+W0/2,48*K+LHh/2
def make_vipps():
    S=4; h=int(46*K)
    fb=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',int(28*K*S))
    fk=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf',int(29*K*S))
    wv=dd.textlength('vipps',font=fb); wn=dd.textlength('443443',font=fk)
    p=14*K*S; g=12*K*S; bw=2.5*K*S
    w=int((p+wv+g+bw+g+wn+p)/S)+1
    im=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w*S-1,h*S-1),radius=int(7*K*S),fill=(255,91,36,235))
    cy=h*S/2+int(1*K*S)
    d.text((p,cy),'vipps',font=fb,fill=(255,255,255,255),anchor='lm')
    x=p+wv+g; d.rectangle((x,int(10*K*S),x+bw,int(36*K*S)),fill=(214,214,214,255))
    d.text((x+bw+g,cy),'443443',font=fk,fill=(20,20,20,255),anchor='lm')
    return im.resize((w,h),Image.LANCZOS)
VB=make_vipps()
BX=int(40*K+W0+14*K); BY=int(CY-VB.height/2)
def vis(t,start):
    if t<start: return 0
    k=(t-start)%7.2
    if k<0.6: return eo(k/0.6)
    if k<5.6: return 1
    if k<6.2: return 1-eo((k-5.6)/0.6)
    return 0
def beat(x):
    p=lambda u,a,w=0.11: a*math.exp(-(u/w)**2) if u>-0.3 else 0
    return p(x,1)+p(x-0.28,0.65)
HRED=np.array([227,30,36],np.float32)
def corner(img,t,wm_in=1.6,vipps_start=2.4,beat0=2.9,period=7.2,fade=1.0):
    a=eo((t-wm_in)/0.5)*fade
    if a<=0: return img
    e=vis(t,vipps_start)*fade
    if e>0.005:
        w=int(VB.width*e); img.alpha_composite(VB.crop((0,0,max(w,1),VB.height)),(BX,BY))
    bt=beat(((t-beat0)%period) if t>=beat0 else -9)
    s=1+0.10*bt; w=int(W0*s); ico=ICB.resize((w,int(LHh*s)),Image.LANCZOS)
    arr=np.array(ico).astype(np.float32); m=0.75*bt
    arr[...,:3]=arr[...,:3]*(1-m)+HRED*m; arr[...,3]*=0.7*a
    ico=Image.fromarray(arr.clip(0,255).astype(np.uint8),'RGBA')
    img.alpha_composite(ico,(int(CX-ico.width/2),int(CY-ico.height/2)))
    return img
# ---------- progress line around the frame, closes at END ----------
IN=int(9*K); TH=6
NAVYB=np.array([16,27,64],np.float32); AZ=np.array([28,72,190],np.float32); ICE=np.array([60,130,240],np.float32)
RM=np.zeros((H,W),bool); RD=np.zeros((H,W),np.float32); RA=np.zeros((H,W),np.int32)
Lh=H-2*IN; Lw=W-2*IN; PL=2*Lh+2*Lw
yy_,xx_=np.mgrid[0:H,0:W]
def _set(sel,d,a):
    sel=sel&~RM; RD[sel]=d[sel]; RA[sel]=a[sel]; RM[sel]=True
_set((xx_>=IN)&(xx_<IN+TH)&(yy_>=IN)&(yy_<H-IN),(yy_-IN).astype(np.float32),xx_-IN)
_set((yy_>=H-IN-TH)&(yy_<H-IN)&(xx_>=IN)&(xx_<W-IN),(Lh+xx_-IN).astype(np.float32),(H-IN-1)-yy_)
_set((xx_>=W-IN-TH)&(xx_<W-IN)&(yy_>=IN)&(yy_<H-IN),(Lh+Lw+(H-IN-yy_)).astype(np.float32),(W-IN-1)-xx_)
_set((yy_>=IN)&(yy_<IN+TH)&(xx_>=IN)&(xx_<W-IN),(2*Lh+Lw+(W-IN-xx_)).astype(np.float32),yy_-IN)
SH6=np.array([0.74,0.92,1.06,1.12,1.0,0.86],np.float32); XS=np.where(RM,SH6[np.clip(RA,0,5)],1.0).astype(np.float32)
RMf=RM.astype(np.float32)
def progress(fr,t,fade=1.0):
    if fade<=0: return fr
    p=min(max(t/PROG_END,0),1); dh=p*PL
    u=np.clip(RD/max(dh,1),0,1)
    on=(RM&(RD<=dh)).astype(np.float32)
    col=np.where((u<0.7)[...,None],NAVYB+(AZ-NAVYB)*(u/0.7)[...,None],AZ+(ICE-AZ)*((u-0.7)/0.3)[...,None])
    m=on*(0.85+0.15*u)*fade
    trk=RMf*0.06*fade
    fr=fr*(1-trk[...,None])+255*trk[...,None]
    shd=blur(np.roll(np.roll(m,2,0),2,1),4.5)*0.5; fr=fr*(1-shd[...,None])
    fr=fr+col*(blur(m,7.5)*0.40+blur(m,21)*0.22)[...,None]
    fr=fr*(1-m[...,None])+np.clip(col*XS[...,None],0,255)*m[...,None]
    if p<1:
        head=RMf*np.exp(-((RD-dh)/13.5)**2)*fade; hg=blur(head,10.5)
        fr=fr+np.array([255,236,214],np.float32)*(head*0.7+hg*0.6)[...,None]
    else:
        k=(t-PROG_END)/0.8
        if 0<=k<1: fr=fr+np.array([120,170,255],np.float32)*(blur(RMf,12)*0.6*math.sin(math.pi*k))[...,None]
    return np.clip(fr,0,255)
def bk(t):
    a,b=BLACK
    return 1-ss((t-(a-0.2))/0.2) if t<(a+b)/2 else ss((t-b)/0.35)
def frame(fr,t,end=None):
    kb=bk(t)
    fr=captions(fr.astype(np.float32)*SCRIM,t)
    fade=1.0 if end is None else 1-eo((t-(end-1.4))/1.0)
    fr=progress(fr,t,fade=(1.0 if t<PROG_END else 0)*kb)
    img=Image.fromarray(fr.astype(np.uint8)).convert('RGBA')
    fade=max(fade,0)*kb
    if fade<=0: return np.array(img.convert('RGB'))
    lay=corner(Image.new('RGBA',(W,H),(0,0,0,0)),t,fade=1.0)
    if fade<1:
        la=np.array(lay).astype(np.float32); la[...,3]*=fade; lay=Image.fromarray(la.astype(np.uint8),'RGBA')
    img.alpha_composite(lay)
    return np.array(img.convert('RGB'))
if __name__=='__main__':
    for g in GROUPS: print(g['key'],[(L['text'],f"{L['tim'][0][0]:.2f}-{L['tim'][-1][1]:.2f}") for L in g['lines']])
    print('max line width',max(tl(L['text']) for g in GROUPS for L in g['lines']))
