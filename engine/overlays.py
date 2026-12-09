import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math, json
W,H=720,1280
OFF=1.0
WORDS=json.load(open(os.path.join(PROJECT,'lang','en-words.json')))
def cl(x,a=0,b=1): return min(max(x,a),b)
def eo(x): x=cl(x); return 1-(1-x)**3
f=ImageFont.truetype(FONT_INTER+'InterDisplay-Bold.otf',46)
SP=2.5; Y0=830; LH=64
dd=ImageDraw.Draw(Image.new('L',(1,1)))
def tl(s): return sum(dd.textlength(c,font=f) for c in s)+SP*max(len(s)-1,0)
# groups: list of lines; each line: display text; keyword in group
GROUPS_TXT=[
 (["When the storm","descends on Gaza..."],"Gaza"),
 (["tents become shelters","against wind and water..."],"water"),
 (["and the cold settles,","heavy, on small bodies."],"small bodies"),
 (["Here...","there is no time to wait."],"no time"),
 (["The shipment arrived...","and hands raced,"],"raced"),
 (["before the cold could."],"cold"),
 (["Inside the warehouse,","every piece was sorted,"],"warehouse"),
 (["one by one..."],None),
 (["with the care","of those who know","that every size"],"care"),
 (["has a child waiting for it."],"child"),
 (["A three-piece outfit...","socks... and shoes."],"outfit"),
 (["Not just clothing...","but the promise","of a warmer night."],"warmer night"),
 (["Six hundred kits...","for six hundred children...","across four camps."],None),
 (["An effort","that knows no fatigue..."],"fatigue"),
 (["because the cold","knows no mercy."],"mercy"),
 (["Phase one of","Warm Winter Two...","the kits are ready...","to reach them."],"Warm Winter Two"),
]
# assign word times sequentially
wi=0; GROUPS=[]
for lines,key in GROUPS_TXT:
    G=[]
    for text in lines:
        toks=text.replace('three-piece','three piece').split(); ws=[]
        x=0; disp=text.split(); 
        # compute per-display-word x extents
        pos=0; ext=[]
        for dw in disp:
            st=text.index(dw,pos); en=st+len(dw); pos=en
            ext.append((tl(text[:st]) , tl(text[:en])))
        tim=[]
        for dw in disp:
            n=2 if dw=='three-piece' else 1
            s=WORDS[wi][1]; e=WORDS[wi+n-1][2]; wi+=n; tim.append((s+OFF,e+OFF))
        G.append(dict(text=text,ext=ext,tim=tim))
    GROUPS.append(dict(lines=G,key=key,skip=(lines[0].startswith('Six hundred'))))
def line_mask(text,key):
    w=int(tl(text))+8
    m=Image.new('L',(w,70),0); k=Image.new('L',(w,70),0); d=ImageDraw.Draw(m); dk=ImageDraw.Draw(k); x=4
    ks=text.find(key) if key else -1
    for i,c in enumerate(text):
        d.text((x,52),c,font=f,fill=255,anchor='ls')
        if ks>=0 and ks<=i<ks+len(key): dk.text((x,52),c,font=f,fill=255,anchor='ls')
        x+=d.textlength(c,font=f)+SP
    return np.array(m,np.float32)/255, np.array(k,np.float32)/255
MS={}
grad=np.linspace(1.0,0.82,70)[:,None]
def band_center(L,t):
    tim=L['tim']; ext=L['ext']
    if t<tim[0][0]: return None
    for (s,e),(x0,x1) in zip(tim,ext):
        if t<s: return x0+4   # waiting at gap before word
        if t<=e: return 4+x0+(x1-x0)*(t-s)/max(e-s,0.05)
    return None
def captions(fr,t,stop=None):
    A=np.zeros((H,W),np.float32); Cv=A.copy(); Lt=A.copy(); K=A.copy(); KL=A.copy()
    any_=False
    for gi,g in enumerate(GROUPS):
        gs=g['lines'][0]['tim'][0][0]-0.2; ge=g['lines'][-1]['tim'][-1][1]+0.35
        if gi+1<len(GROUPS): ge=min(ge,GROUPS[gi+1]['lines'][0]['tim'][0][0]-0.25)
        if gs<11.03<ge: ge=min(ge,10.75)
        if stop and gs>stop: continue
        if g.get('skip'): continue
        if not (gs<=t<=ge+0.25): continue
        gout=1-eo((t-ge)/0.25)
        for li,L in enumerate(g['lines']):
            s=L['tim'][0][0]
            if t<s-0.2: continue
            key=g['key'] if (g['key'] and g['key'] in L['text']) else None
            m,km=MS.setdefault((L['text'],key),line_mask(L['text'],key)); h,w=m.shape
            x0=int((W-w)/2); y0=Y0+li*LH-52-max(len(g['lines'])-2,0)*LH
            fin=eo((t-(s-0.2))/0.25); base=0.52*fin*gout
            c=band_center(L,t); xs=np.arange(w)
            band=np.exp(-((xs-c)/(46))**2) if c is not None else np.zeros(w)
            lit=(band[None,:]*gout).astype(np.float32)
            a=m*np.clip(base+lit*(1-base),0,1)
            sl=(slice(y0,y0+h),slice(x0,x0+w))
            A[sl]=np.maximum(A[sl],a); Cv[sl]=np.maximum(Cv[sl],m*grad*(205+50*lit))
            Lt[sl]=np.maximum(Lt[sl],(m-km)*lit); K[sl]=np.maximum(K[sl],km)
            # keyword lights when its words are spoken and stays red
            KL[sl]=np.maximum(KL[sl],km*np.clip(lit+0.35*gout*fin,0,1)); any_=True
    if not any_: return fr
    aI=Image.fromarray((A*255).astype(np.uint8))
    sh=np.array(aI.filter(ImageFilter.GaussianBlur(7)),np.float32)/255*0.65
    fr=fr*(1-np.roll(sh,3,0))[...,None]
    def bl(x,r): return np.array(Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255
    warm=np.array([255,240,222],np.float32)
    fr=fr+warm*(bl(Lt,14)*0.5+bl(Lt,4)*0.3)[...,None]
    fr=fr+np.array([235,30,40.],np.float32)*(bl(KL,14)*0.55+bl(KL,4)*0.22)[...,None]
    col=np.dstack([Cv,Cv,Cv*0.985]); kv=Cv/255
    red=np.dstack([255*kv,45*kv+60*KL*kv,55*kv+60*KL*kv]); kk=K[...,None]
    col=col*(1-kk)+red*kk
    A=np.maximum(A,K*np.clip(0.6+0.4*KL,0,1)*(A>0.01))
    return fr*(1-A[...,None])+col*A[...,None]
# ---------- watermark + vipps ----------
FC=FONT_CAIRO+''
ic=Image.open(BRAND+'watermark-icon.png').convert('RGBA')
ic=ic.crop(ic.split()[3].point(lambda v:255 if v>10 else 0).getbbox())
W0=78; ICB=ic.resize((W0*3,int(ic.height*W0*3/ic.width)),Image.LANCZOS); LHh=ICB.height/3
CX,CY=40+W0/2,48+LHh/2
VB=Image.open(BRAND+'vipps-badge-h.png').convert('RGBA')
BX=int(40+W0+14); BY=int(CY-VB.height/2)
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
RED=np.array([227,30,36],np.float32)
def corner(img,t,wm_in=1.6,vipps_start=2.4,beat0=4.0,period=8.0,fade=1.0):
    a=eo((t-wm_in)/0.5)*fade
    if a<=0: return img
    e=vis(t,vipps_start)*fade
    if e>0.005:
        w=int(VB.width*e); img.alpha_composite(VB.crop((0,0,max(w,1),VB.height)),(BX,BY))
    bt=beat(((t-beat0)%period) if t>=beat0 else -9)
    s=1+0.10*bt; w=int(W0*s); ico=ICB.resize((w,int(LHh*s)),Image.LANCZOS)
    arr=np.array(ico).astype(np.float32); m=0.75*bt
    arr[...,:3]=arr[...,:3]*(1-m)+RED*m; arr[...,3]*=0.7*a
    ico=Image.fromarray(arr.clip(0,255).astype(np.uint8),'RGBA')
    img.alpha_composite(ico,(int(CX-ico.width/2),int(CY-ico.height/2)))
    return img

# director subtitles (even word distribution inside measured phrases)
def add_manual(lines,key,s,e):
    G=[]; allw=[(li,dw) for li,text in enumerate(lines) for dw in text.split()]
    tot=sum(len(dw)+2 for _,dw in allw); t=s; per=(e-s)/tot
    for li,text in enumerate(lines):
        pos=0; ext=[]; tim=[]
        for dw in text.split():
            st=text.index(dw,pos); en=st+len(dw); pos=en
            ext.append((tl(text[:st]),tl(text[:en]))); d=(len(dw)+2)*per; tim.append((t,t+d-per*1.2)); t+=d
        G.append(dict(text=text,ext=ext,tim=tim))
    GROUPS.append(dict(lines=G,key=key,skip=False))
