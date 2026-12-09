import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
import pocketsphinx as ps, re, json, os
TXT="When the storm descends on Gaza tents become shelters against wind and water and the cold settles heavy on small bodies Here there is no time to wait The shipment arrived and hands raced before the cold could Inside the warehouse every piece was sorted one by one with the care of those who know that every size has a child waiting for it A three piece outfit socks and shoes Not just clothing but the promise of a warmer night Six hundred kits for six hundred children across four camps An effort that knows no fatigue because the cold knows no mercy Phase one of Warm Winter Two the kits are ready to reach them Dawah Relief Foundation warmth that reaches where the cold is harshest"
words=TXT.lower().split()
dic=ps.get_model_path()+'/en-us/cmudict-en-us.dict'
known=set(l.split()[0] for l in open(dic))
print('OOV',[w for w in set(words) if w not in known])
d=ps.Decoder(samprate=16000,bestpath=False)
d.add_word('dawah','D AA W AH',False)
d.set_align_text(" ".join(words))
raw=open(BUILD+'vo16.raw','rb').read()
d.start_utt(); d.process_raw(raw,full_utt=True); d.end_utt()
d.set_alignment(); d.start_utt(); d.process_raw(raw,full_utt=True); d.end_utt()
out=[]
for w in d.get_alignment():
    if w.name in ('<s>','</s>','<sil>'): continue
    out.append((w.name, round(w.start/100,2), round((w.start+w.duration)/100,2)))
json.dump(out,open(BUILD+'vo_words.json','w'))
for o in out: print(*o)
