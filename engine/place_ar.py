import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
import numpy as np, subprocess, json, wave
SR=48000
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',WORK+'ar/vo-ar-raw.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
P=[(0.00,2.48,1.45,"حين يشتد المنخفض على غزة"),
(2.98,6.38,3.95,"تتحول الخيام إلى ملاجئ من ريح وماء"),
(7.00,10.60,7.40,"ويغدو البرد ضيفًا ثقيلًا على أجساد صغيرة"),
(11.23,11.66,12.10,"هنا"),
(12.16,13.81,12.75,"لا مكان للتأجيل"),
(14.44,15.48,14.55,"وصلت الشحنة"),
(15.85,17.38,16.00,"فتسابقت الأيادي"),
(17.71,19.32,17.75,"قبل أن يسبقها البرد"),
(19.93,20.48,19.60,"وهنا"),
(20.82,21.91,20.25,"في قلب العمل"),
(22.25,24.72,21.45,"فرزت الملابس قطعة قطعة"),
(25.08,29.15,24.69,"بعناية من يدرك أن لكل مقاس طفلًا ينتظره"),
(29.71,31.30,29.30,"طقم من ثلاث قطع"),
(31.64,32.49,31.30,"وجوارب"),
(32.72,33.42,32.55,"وحذاء"),
(33.86,35.26,33.40,"ليست مجرد كسوة"),
(35.61,37.58,35.17,"بل وعد بليلة أدفأ"),
(38.03,39.37,37.47,"ستمائة كسوة"),
(39.75,41.16,39.71,"لستمائة طفل"),
(41.43,43.12,41.25,"في أربعة مخيمات"),
(43.54,45.34,43.21,"جهد لا يعرف التعب"),
(45.63,47.69,45.67,"لأن البرد لا يعرف الرحمة"),
(48.35,51.26,48.20,"المرحلة الأولى من مشروع شتاء دافئ"),
(51.64,53.33,51.20,"والتوزيع يبدأ الآن"),
(53.87,55.85,63.00,"مؤسسة دعوة الإغاثية"),
(56.26,59.01,65.30,"دفء يصل حيث يشتد البرد")]
PAD=0.06
A=np.zeros(int(SR*70)); E=np.zeros(int(SR*70)); words=[]; prev=0
for s,e,v,txt in P:
    a=int(max(s-PAD,0)*SR); seg=raw[a:int((e+PAD)*SR)].copy(); n=len(seg)
    k=int(0.02*SR); f=np.ones(n); f[:k]=np.linspace(0,1,k); f[-k:]=np.linspace(1,0,k); seg*=f
    vs=v-(s-a/SR); i=int(vs*SR); assert v>=prev-0.01,(txt,v,prev); prev=v+(e-s)
    (E if v>60 else A)[i:i+n]+=seg
    ws=txt.split(); wt=[len(w)+1.2 for w in ws]; tot=sum(wt); t=v
    for w,x in zip(ws,wt):
        dd=(e-s)*x/tot; words.append((w,round(t,3),round(t+dd*0.92,3))); t+=dd
for nm,arr in (('A',A),('E',E)):
    w=wave.open(BUILD+'ar/'+f'vo_ar_{nm}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(arr,-1,1)*32767).astype(np.int16).tobytes()); w.close()
json.dump(words,open(os.path.join(PROJECT,'lang','ar-words.json'),'w'),ensure_ascii=False)
for w in words:
    if w[0] in ('غزة','ستمائة','كسوة','لستمائة','طفل','أربعة','مخيمات','الرحمة','وجوارب','وحذاء'): print(w)
