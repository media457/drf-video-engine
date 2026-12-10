import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
"""Arabic captions (Thmanyah Serif Display Bold) + D.R.F template corner for Al-Naseem."""
import sys,os,math
sys.path.insert(0,_HERE+'/../../../engine')
os.environ.setdefault('DRF_PROJECT',_HERE+'/../../warm-winter-2')
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import overlays as ov
W,H=720,1280
FS=int(os.environ.get('CAP_FS','58'))
CF=ImageFont.truetype(_FONT,FS,layout_engine=ImageFont.Layout.RAQM)
dd=ImageDraw.Draw(Image.new('L',(1,1)))
def tl(s): return dd.textlength(s,font=CF,direction='rtl') if s else 0
HH=int(FS*1.9); BL=int(FS*1.3); LH=int(FS*1.42); Y0=int(os.environ.get('CAP_Y','840'))
def line_mask(text,key):
    w=int(tl(text))+12
    m=Image.new('L',(w,HH),0); ImageDraw.Draw(m).text((6,BL),text,font=CF,fill=255,anchor='ls',direction='rtl')
    ma=np.array(m,np.float32)/255; km=np.zeros_like(ma)
    if key and key in text:
        st=text.index(key); pre=text[:st]
        x1=w-6-(tl(pre.rstrip())+tl(' ') if pre.strip() else 0); x0=x1-tl(key)
        a,b=max(int(x0)-3,0),min(int(x1)+3,w); km[:,a:b]=ma[:,a:b]
    return ma,km
grad=np.linspace(1.0,0.80,HH)[:,None]
# VO phrases (vo seconds) and offsets -> video time
PH=[(0,1.54),(2.14,3.42),(3.92,6.28),(7.22,8.94),(9.76,11.39),(12.27,14.98),(15.83,16.95),(17.50,18.96),
(19.37,20.97),(21.78,23.88),(24.26,25.20),(25.51,27.93),(28.80,29.86),(30.35,32.46),(32.75,34.35),(34.91,35.61),
(36.24,38.42),(38.94,40.31),(40.65,42.30),(42.56,43.90),(44.62,45.34),(45.74,48.04),(48.77,50.76),(51.35,53.9)]
def off(v): return v+0.8 if v<15.4 else (v+2.6 if v<38.6 else v+10.2)
# groups: (lines, key, phrase indices)
GT=[(["في مخيم النسيم"],"النسيم",[0]),
(["خيمة واحدة","تختصر حكاية شتاء طويل"],"شتاء طويل",[1,2]),
(["لا جدران تصد الريح","ولا سقف يمنع البرد"],"البرد",[3,4]),
(["هنا ينتظر الصغار","ما يدفئ ليلهم"],"الصغار",[5]),
(["وصلت الكسوة","فأضاءت الوجوه"],"الكسوة",[6,7]),
(["قبل أن تُفتح الأكياس"],None,[8]),
(["لكل طفل طقمه الكامل","بمقاسه"],"طقمه الكامل",[9,10]),
(["كما أُعدّ له","قطعة قطعة"],"قطعة قطعة",[11]),
(["ترتيب دقيق","ومتابعة لكل طفل"],"لكل طفل",[12,13]),
(["حتى يكتمل دفؤه"],"دفؤه",[14]),
(["ومعها","ابتسامة عادت إلى مكانها"],"ابتسامة",[15,16]),
(["دفء صغير","يصنع فرقًا كبيرًا"],"فرقًا كبيرًا",[17,18]),
(["في ليلة باردة"],None,[19]),
(["واليوم","كان للنسيم نصيب من الدفء"],"الدفء",[20,21]),
(["مؤسسة دعوة الإغاثية"],"دعوة",[22]),
(["دفء يصل","حيث يشتد البرد"],"دفء يصل",[23])]
def build():
    G2=[]
    for lines,key,pis in GT:
        words=[(li,w) for li,t in enumerate(lines) for w in t.split()]
        # split words across phrases proportionally to char count
        chars=[len(w)+1.5 for _,w in words]; tot=sum(chars)
        spans=[(off(PH[i][0]),off(PH[i][1])) for i in pis]; dur=sum(e-s for s,e in spans)
        # map cumulative char fraction -> time across concatenated spans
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
                xr=Wd-(tl(pre.strip())+(tl(' ') if pre.strip() else 0)); xl=xr-tl(w)
                ext.append((xr,xl)); tim.append(tims[k])
            G.append(dict(text=text,ext=ext,tim=tim))
        G2.append(dict(lines=G,key=key))
    return G2
GROUPS=build()
MS={}
def band_center(L,t):
    tim=L['tim']; ext=L['ext']
    if t<tim[0][0]: return None
    for (s,e),(x0,x1) in zip(tim,ext):
        if t<s: return x0+6
        if t<=e: return 6+x0+(x1-x0)*(t-s)/max(e-s,0.05)
    return None
eo=ov.eo
def bl(x,r): return np.array(Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255
def captions(fr,t):
    A=np.zeros((H,W),np.float32); Cv=A.copy(); Lt=A.copy(); K=A.copy(); KL=A.copy(); any_=False
    for gi,g in enumerate(GROUPS):
        gs=g['lines'][0]['tim'][0][0]-0.25; ge=g['lines'][-1]['tim'][-1][1]+0.45
        if gi+1<len(GROUPS): ge=min(ge,GROUPS[gi+1]['lines'][0]['tim'][0][0]-0.3)
        if not (gs<=t<=ge+0.3): continue
        gout=1-eo((t-ge)/0.3); n=len(g['lines'])
        for li,L in enumerate(g['lines']):
            s=L['tim'][0][0]
            if t<s-0.25: continue
            key=g['key'] if (g['key'] and g['key'] in L['text']) else None
            m,km=MS.setdefault((L['text'],key),line_mask(L['text'],key)); h,w=m.shape
            x0=int((W-w)/2); fin=eo((t-(s-0.25))/0.3)
            y0=Y0+li*LH-BL-(n-1)*LH//2+int((1-fin)*10)
            base=0.74*fin*gout
            # words already spoken stay brighter
            done=np.zeros(w,np.float32)
            for (s1,e1),(xa,xb) in zip(L['tim'],L['ext']):
                if t>e1: done[int(min(xa,xb)):int(max(xa,xb))+8]=1
            done=done[None,:]
            c=band_center(L,t); xs=np.arange(w)
            band=np.exp(-((xs-c)/50)**2) if c is not None else np.zeros(w)
            lit=(band[None,:]*gout).astype(np.float32)
            a=m*np.clip(base+lit*(1-base),0,1)
            sl=(slice(y0,y0+h),slice(x0,x0+w))
            A[sl]=np.maximum(A[sl],a); Cv[sl]=np.maximum(Cv[sl],m*grad*(200+30*done*fin*gout+55*lit))
            Lt[sl]=np.maximum(Lt[sl],(m-km)*lit); K[sl]=np.maximum(K[sl],km)
            KL[sl]=np.maximum(KL[sl],km*np.clip(lit+0.35*gout*fin,0,1)); any_=True
    if not any_: return fr
    sh=np.clip(bl(A,10)*0.9+bl(A,3)*0.5,0,0.92)
    fr=fr*(1-np.roll(sh,3,0))[...,None]
    fr=fr+np.array([255,240,222],np.float32)*(bl(Lt,14)*0.45+bl(Lt,4)*0.28)[...,None]
    fr=fr+np.array([235,30,40.],np.float32)*(bl(KL,14)*0.5+bl(KL,4)*0.2)[...,None]
    col=np.dstack([Cv,Cv,Cv*0.985]); kv=Cv/255
    red=np.dstack([255*kv,45*kv+60*KL*kv,55*kv+60*KL*kv]); kk=K[...,None]
    col=col*(1-kk)+red*kk
    A=np.maximum(A,K*np.clip(0.6+0.4*KL,0,1)*(A>0.01))
    return np.clip(fr*(1-A[...,None])+col*A[...,None],0,255)
yy=np.arange(H,dtype=np.float32)
SCRIM=(1-0.42*np.clip((yy-640)/460,0,1)**1.4)[:,None,None]
def frame(fr,t,end=None):
    fr=captions(fr.astype(np.float32)*SCRIM,t)
    fade=1.0 if end is None else 1-eo((t-(end-1.0))/0.8)
    img=Image.fromarray(fr.astype(np.uint8)).convert('RGBA')
    img=ov.corner(img,t,fade=fade)
    return np.array(img.convert('RGB'))
if __name__=='__main__':
    for g in GROUPS:
        print(g['key'],[(L['text'],[f"{a:.2f}" for a,b in L['tim']]) for L in g['lines']])
