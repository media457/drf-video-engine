import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
import numpy as np, subprocess, json, wave
SR=48000
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',WORK+'no/vo-no-raw.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
# (src_start, src_end, video_start, text)
P=[(0.00,2.18,1.45,"Når stormen slår ned over Gaza..."),
(2.47,4.55,3.91,"blir teltene et ly mot vind og vann..."),
(5.42,6.65,7.28,"og kulden legger seg,"),
(7.10,7.59,8.93,"tung,"),
(7.82,8.97,9.79,"over små kropper."),
(9.42,11.44,12.10,"Her... er det ingen tid å miste."),
(11.79,12.91,14.70,"Forsendelsen kom..."),
(13.57,14.61,16.32,"og hendene løp,"),
(15.13,16.31,17.92,"før kulden rakk det."),
(16.86,19.30,19.60,"Inne på lageret ble hvert plagg sortert,"),
(19.55,20.30,23.15,"ett etter ett..."),
(21.00,25.50,24.69,"med omsorgen til dem som vet at hver størrelse har et barn som venter på den."),
(26.34,27.67,29.70,"Et tredelt antrekk..."),
(28.34,28.88,31.39,"sokker..."),
(29.56,30.11,32.46,"og sko."),
(30.81,31.77,33.71,"Ikke bare klær..."),
(32.75,34.62,35.17,"men løftet om en varmere natt."),
(34.86,36.00,37.47,"Seks hundre sett..."),
(36.61,37.93,39.71,"til seks hundre barn..."),
(38.65,39.74,41.39,"i fire leirer."),
(40.96,43.61,43.21,"En innsats som ikke kjenner tretthet..."),
(44.63,46.76,46.11,"fordi kulden ikke kjenner nåde."),
(47.41,49.56,48.38,"Fase én av Varm Vinter 2..."),
(50.12,51.42,50.61,"settene er klare..."),
(52.07,52.87,52.09,"til å nå dem."),
(53.30,58.40,63.00,"Dawah Relief Foundation... varme som når frem dit kulden er hardest.")]
PAD=0.06
A=np.zeros(int(SR*69)); E=np.zeros(int(SR*69)); words=[]
prev_end=0
for s,e,v,txt in P:
    seg=raw[int((s-PAD)*SR) if s>PAD else 0:int((e+PAD)*SR)].copy()
    n=len(seg); f=np.ones(n); k=int(0.02*SR); f[:k]=np.linspace(0,1,k); f[-k:]=np.linspace(1,0,k); seg*=f
    vs=v-(PAD if s>PAD else 0); i=int(vs*SR)
    assert v>=prev_end-0.01,(txt,v,prev_end); prev_end=v+(e-s)
    (E if v>60 else A)[i:i+n]+=seg
    # word timings by weighted char length
    ws=txt.split(); wt=[sum(2 if c.lower() in 'aeiouyæøåéè' else 1 for c in w.strip('.,')) +1.5 for w in ws]
    tot=sum(wt); t=v; d=(e-s)
    for w,x in zip(ws,wt):
        dd=d*x/tot; words.append((w,round(t,3),round(t+dd*0.92,3))); t+=dd
for name,arr in (('A',A),('E',E)):
    w=wave.open(BUILD+'no/'+f'vo_no_{name}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(arr,-1,1)*32767).astype(np.int16).tobytes()); w.close()
json.dump(words,open(os.path.join(PROJECT,'lang','no-words.json'),'w'),ensure_ascii=False)
for w in words: 
    if w[0].lower().strip('.,') in ('seks','sett...','barn...','fire','leirer.','nåde.','sko.','sokker...','dawah','gaza...'): print(w)
