import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
"""Norwegian captions (Thmanyah Serif Display Bold, Title Case, LTR) for Al-Naseem EN."""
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
SEG=[(0.03,1.38,0.8),(2.09,4.51,2.94),(5.58,7.19,8.02),(7.91,10.02,10.56),(11.02,11.40,13.07),(12.04,14.83,13.75),
(15.69,16.63,18.43),(17.35,20.68,20.10),(21.79,24.32,24.38),(24.95,26.20,27.05),(26.61,28.13,28.45),
(29.02,30.33,31.40),(31.17,32.96,33.00),(33.47,34.87,35.35),(35.64,36.24,37.51),(36.86,37.55,38.84),(37.95,39.35,39.85),
(40.37,41.17,49.14),(41.71,43.65,50.85),(44.60,45.23,54.82),(45.86,47.88,55.94),(48.83,50.45,58.97),(51.10,53.59,61.20)]
def span(i): a,b,at=SEG[i]; return (at,at+(b-a))
GT=[(["I Al-Naseem-Leiren"],"Al-Naseem-Leiren",[0]),
(["Forteller Ett Telt","Historien Om En Lang Vinter"],"Lang Vinter",[1]),
(["Ingen Vegger Som","Stopper Vinden"],"Vinden",[2]),
(["Intet Tak Som Stenger","Kulden Ute"],"Kulden",[3]),
(["Her, Venter De Små","På Noe Som Kan Varme","Nettene Deres"],"De Små",[4,5]),
(["Klærne Har Kommet"],"Klærne",[6]),
(["Og Ansiktene Lyste Opp","Før En Eneste Pose","Var Åpnet"],"Ansiktene Lyste Opp",[7]),
(["Hvert Barn Har Sitt Eget","Komplette Antrekk"],"Komplette Antrekk",[8]),
(["I Sin Egen Størrelse,","Klargjort Plagg For Plagg"],"Plagg For Plagg",[9,10]),
(["Nøye Forberedelser","Og Tett Oppfølging","Av Hvert Barn"],"Hvert Barn",[11,12]),
(["Helt Til Varmen","Er Komplett"],"Varmen",[13]),
(["Og Med Den Et Smil,","Tilbake Der Det","Hører Hjemme"],"Et Smil",[14,15,16]),
(["Litt Varme","Gjør En Stor Forskjell","En Kald Natt"],"Stor Forskjell",[17,18]),
(["Og I Dag","Fant Varmen Veien","Til Al-Naseem"],"Al-Naseem",[19,20]),
(["Dawah Relief Foundation"],"Dawah Relief",[21]),
(["Varme Som Når Fram","Dit Kulden Er Hardest"],"Varme",[22])]
def build():
    G2=[]
    for lines,key,pis in GT:
        words=[(li,w) for li,t in enumerate(lines) for w in t.split()]
        spans=[span(i) for i in pis]
        tims=[]
        if len(pis)>1:
            WC={(2,3):[5,6],(4,5):[1,10],(9,10):[4,4],(11,12):[2,6],(14,15,16):[3,2,5],(17,18):[2,7],(19,20):[3,5]}[tuple(pis)]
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
