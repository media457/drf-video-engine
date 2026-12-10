import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
"""English captions (Thmanyah Serif Display Bold, Title Case, LTR) for Al-Naseem EN."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
FS=44
CF=ImageFont.truetype(_FONT,FS)
dd=ImageDraw.Draw(Image.new('L',(1,1)))
def tl(s): return dd.textlength(s,font=CF) if s else 0
HH=int(FS*1.9); BL=int(FS*1.3); LH=int(FS*1.36)
def line_mask(text,key):
    w=int(tl(text))+12
    m=Image.new('L',(w,HH),0); ImageDraw.Draw(m).text((6,BL),text,font=CF,fill=255,anchor='ls')
    ma=np.array(m,np.float32)/255; km=np.zeros_like(ma)
    if key and key in text:
        st=text.index(key); x0=6+tl(text[:st]); x1=x0+tl(key)
        a,b=max(int(x0)-3,0),min(int(x1)+3,w); km[:,a:b]=ma[:,a:b]
    return ma,km
# EN VO segments (seconds in vo-en.mp3) and where each is placed in the video
SEG=[(0.06,1.20,0.8),(1.60,4.15,2.94),(4.91,6.60,8.02),(7.14,8.91,10.56),(9.65,10.04,13.07),(10.43,12.90,13.75),
(13.79,15.11,18.43),(15.72,18.60,20.10),(19.45,21.80,24.38),(22.47,23.42,26.86),(23.95,25.42,28.11),
(26.21,27.24,31.40),(27.89,29.65,32.95),(30.21,31.79,35.35),(32.73,33.22,37.51),(33.88,34.52,38.84),(35.16,36.29,39.75),
(37.10,37.91,49.14),(38.67,40.58,50.85),(41.35,42.02,54.82),(42.73,44.92,55.94),(45.70,47.08,58.97),(47.79,50.60,61.20)]
def span(i): a,b,at=SEG[i]; return (at,at+(b-a))
GT=[(["In Al-Naseem Camp"],"Al-Naseem",[0]),
(["One Tent Tells","The Story Of A Long Winter"],"Long Winter",[1]),
(["No Walls To Stop The Wind","No Roof To Keep","Out The Cold"],"The Cold",[2,3]),
(["Here, The Little Ones Wait","For Something","To Warm Their Nights"],"Little Ones",[4,5]),
(["The Clothes Have Arrived"],"Clothes",[6]),
(["And Faces Lit Up","Before A Single Bag","Was Opened"],"Faces Lit Up",[7]),
(["Every Child Has Their Own","Complete Outfit"],"Complete Outfit",[8]),
(["Their Own Size,","Prepared Piece By Piece"],"Piece By Piece",[9,10]),
(["Careful Arrangements","And Close Care","For Every Child"],"Every Child",[11,12]),
(["Until Their Warmth","Is Complete"],"Warmth",[13]),
(["And With It","A Smile,","Back Where It Belongs"],"A Smile",[14,15,16]),
(["A Little Warmth","Makes A Big Difference","On A Cold Night"],"Big Difference",[17,18]),
(["And Today","Warmth Found Its Way","To Al-Naseem"],"Al-Naseem",[19,20]),
(["Dawah Relief Foundation"],"Dawah Relief",[21]),
(["Warmth That Reaches","Where The Cold Is Harshest"],"Warmth",[22])]
def build():
    G2=[]
    for lines,key,pis in GT:
        words=[(li,w) for li,t in enumerate(lines) for w in t.split()]
        spans=[span(i) for i in pis]
        tims=[]
        if len(pis)>1:
            WC={(2,3):[6,7],(4,5):[1,10],(9,10):[3,4],(11,12):[2,6],(14,15,16):[3,2,4],(17,18):[3,8],(19,20):[2,6]}[tuple(pis)]
            assert sum(WC)==len(words),(lines,WC,len(words))
            k=0
            for (s0,e0),n_ in zip(spans,WC):
                ws=[len(w)+1.5 for _,w in words[k:k+n_]]; k+=n_; tt=sum(ws); cc=0
                for ch in ws:
                    a=s0+(e0-s0)*cc/tt; cc+=ch; tims.append((a,s0+(e0-s0)*cc/tt-0.04))
        else:
            chars=[len(w)+1.5 for _,w in words]; tot=sum(chars); dur=sum(e-s for s,e in spans); c=0
            def at(fr):
                x=fr*dur
                for s,e in spans:
                    if x<=e-s+1e-6: return s+x
                    x-=e-s
                return spans[-1][1]
            for ch in chars:
                a=at(c/tot); c+=ch; tims.append((a,at(c/tot)-0.04))
        G=[]; k=0
        for li,text in enumerate(lines):
            ext=[]; tim=[]; pos=0
            for l2,w in words:
                pass
            for w in text.split():
                st=text.index(w,pos); pos=st+len(w)
                xl=tl(text[:st]); xr=xl+tl(w); ext.append((xr,xl)); tim.append(tims[k]); k+=1
            G.append(dict(text=text,ext=ext,tim=tim))
        G2.append(dict(lines=G,key=key))
    return G2
GROUPS=build()
if __name__=='__main__':
    mx=max(tl(L['text']) for g in GROUPS for L in g['lines']); print('max width',mx)
    for g in GROUPS: print(g['key'],[(L['text'],f"{L['tim'][0][0]:.2f}-{L['tim'][-1][1]:.2f}") for L in g['lines']])
