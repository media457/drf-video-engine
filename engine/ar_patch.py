import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
import overlays as ov
CF=ImageFont.truetype(FONT_CAIRO+'Cairo-Bold.ttf',46,layout_engine=ImageFont.Layout.RAQM)
dd=ImageDraw.Draw(Image.new('L',(1,1)))
def tl(s): return dd.textlength(s,font=CF,direction='rtl')
HH,BL=86,58
def line_mask(text,key):
    w=int(tl(text))+12
    m=Image.new('L',(w,HH),0); ImageDraw.Draw(m).text((6,BL),text,font=CF,fill=255,anchor='ls',direction='rtl')
    ma=np.array(m,np.float32)/255; km=np.zeros_like(ma)
    if key and key in text:
        st=text.index(key); pre=text[:st]; x1=w-6-tl(pre) if pre else w-6; x0=x1-tl(key)
        x1=w-6-tl(pre+key[:0]) if pre else w-6
        km[:,max(int(x0)-2,0):int(x1)+2]=ma[:,max(int(x0)-2,0):int(x1)+2]
    return ma,km
ov.tl=tl; ov.line_mask=line_mask; ov.grad=np.linspace(1.0,0.82,HH)[:,None]
WORDS=json.load(open(os.path.join(PROJECT,'lang','ar-words.json')))
GT=[(["حين يشتد المنخفض على غزة"],"غزة"),
(["تتحول الخيام إلى ملاجئ","من ريح وماء"],"ريح وماء"),
(["ويغدو البرد ضيفًا ثقيلًا","على أجساد صغيرة"],"أجساد صغيرة"),
(["هنا","لا مكان للتأجيل"],"لا مكان"),
(["وصلت الشحنة","فتسابقت الأيادي"],"فتسابقت"),
(["قبل أن يسبقها البرد"],"البرد"),
(["وهنا","في قلب العمل"],"قلب العمل"),
(["فرزت الملابس","قطعة قطعة"],None),
(["بعناية من يدرك","أن لكل مقاس","طفلًا ينتظره"],"طفلًا"),
(["طقم من ثلاث قطع","وجوارب","وحذاء"],"طقم"),
(["ليست مجرد كسوة","بل وعد بليلة أدفأ"],"ليلة أدفأ"),
(["ستمائة كسوة","لستمائة طفل","في أربعة مخيمات"],None),
(["جهد لا يعرف التعب"],"التعب"),
(["لأن البرد","لا يعرف الرحمة"],"الرحمة"),
(["المرحلة الأولى","من مشروع شتاء دافئ","والتوزيع يبدأ الآن"],"شتاء دافئ")]
wi=0; G2=[]
for lines,key in GT:
    G=[]
    for text in lines:
        W_=tl(text); ext=[]; tim=[]; pos=0
        for dw in text.split():
            assert WORDS[wi][0]==dw,(WORDS[wi],dw)
            st=text.index(dw,pos); pre=text[:st]; pos=st+len(dw)
            xr=W_-(tl(pre.strip()) + (tl(' ') if pre else 0)); xl=xr-tl(dw)
            ext.append((xr,xl)); tim.append((WORDS[wi][1],WORDS[wi][2])); wi+=1
        G.append(dict(text=text,ext=ext,tim=tim))
    G2.append(dict(lines=G,key=key,skip=lines[0].startswith('ستمائة')))
ov.GROUPS[:]=G2
print('AR groups',len(G2),'max w',int(max(tl(L['text']) for g in G2 for L in g['lines'])),'words used',wi,len(WORDS))
ov.LH=72
