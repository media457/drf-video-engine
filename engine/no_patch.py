import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
import json, overlays as ov
WORDS=json.load(open(os.path.join(PROJECT,'lang','no-words.json')))
GT=[
 (["Når stormen slår ned","over Gaza..."],"Gaza"),
 (["blir teltene et ly","mot vind og vann..."],"vann"),
 (["og kulden legger seg,","tung, over små kropper."],"små kropper"),
 (["Her...","er det ingen tid å miste."],"ingen tid"),
 (["Forsendelsen kom...","og hendene løp,"],"løp"),
 (["før kulden rakk det."],"kulden"),
 (["Inne på lageret","ble hvert plagg sortert,"],"lageret"),
 (["ett etter ett..."],None),
 (["med omsorgen til dem","som vet at hver størrelse"],"omsorgen"),
 (["har et barn","som venter på den."],"barn"),
 (["Et tredelt antrekk...","sokker...","og sko."],"antrekk"),
 (["Ikke bare klær...","men løftet om","en varmere natt."],"varmere natt"),
 (["Seks hundre sett...","til seks hundre barn...","i fire leirer."],None),
 (["En innsats som ikke","kjenner tretthet..."],"tretthet"),
 (["fordi kulden","ikke kjenner nåde."],"nåde"),
 (["Fase én av","Varm Vinter 2...","settene er klare...","til å nå dem."],"Varm Vinter 2"),
]
wi=0; G2=[]
for lines,key in GT:
    G=[]
    for text in lines:
        pos=0; ext=[]; tim=[]
        for dw in text.split():
            assert WORDS[wi][0]==dw,(WORDS[wi],dw)
            st=text.index(dw,pos); en=st+len(dw); pos=en
            ext.append((ov.tl(text[:st]),ov.tl(text[:en]))); tim.append((WORDS[wi][1],WORDS[wi][2])); wi+=1
        G.append(dict(text=text,ext=ext,tim=tim))
    G2.append(dict(lines=G,key=key,skip=lines[0].startswith('Seks hundre')))
ov.GROUPS[:]=G2
print('NO groups',len(G2),'max w',int(max(ov.tl(L['text']) for g in G2 for L in g['lines'])))
