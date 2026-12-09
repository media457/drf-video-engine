import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
import sys, os; pass
NO=os.environ.get('VLANG')=='no'; AR=os.environ.get('VLANG')=='ar'
from engine import *; import overlays as ov
if NO: import no_patch
if AR: import ar_patch
from PIL import Image, ImageDraw, ImageFont, ImageFilter
M={'FONT_INTER':FONT_INTER,'FONT_CAIRO':FONT_CAIRO,'BRAND':BRAND,'WORK':WORK}; src=open(os.path.join(HERE,'motion.py')).read()
if AR: src=src.replace("('KITS'","('كسوة'").replace("('CHILDREN'","('طفل'").replace("('CAMPS'","('مخيمات'")
if NO: src=src.replace("('KITS'","('SETT'").replace("('CHILDREN'","('BARN'").replace("('CAMPS'","('LEIRER'")
exec(src[:src.index('def run(')]+'\n    return fr\n',M)
if AR:
    import re as _re
    _tl0=M['text_layer']
    def _tl_ar(s,f,sp,fill=(255,255,255)):
        if not _re.search('[\u0600-\u06FF]',s): return _tl0(s,f,sp,fill)
        cf=ImageFont.truetype(FONT_CAIRO+'Cairo-Bold.ttf',int(f.size*1.0),layout_engine=ImageFont.Layout.RAQM)
        d0=ImageDraw.Draw(Image.new('L',(1,1))); w=int(d0.textlength(s,font=cf,direction='rtl'))+20; a,dsc=cf.getmetrics(); h=a+dsc+20
        im=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(im).text((10,10+a),s,font=cf,fill=fill,anchor='ls',direction='rtl'); return im
    M['text_layer']=_tl_ar
START=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
END=float(sys.argv[2]) if len(sys.argv)>2 else 62.1
OUT=sys.argv[3] if len(sys.argv)>3 else BUILD+'full_v.mp4'
import ramps
S=[]
for d in PROJ['shots']:
    if 'ramp' in d:
        d,warn=ramps.expand(d)
        for w_ in warn: print('RAMP WARNING clip',d['clip'],w_,file=sys.stderr)
    d=dict(d); c=str(d.pop('clip')); cid=c if c=='GRID' else c.zfill(2); t0=d.pop('t0'); t1=d.pop('t1'); rm=[tuple(x) for x in d.pop('remap')]
    for k in ('z','dx','dy'):
        if k in d: d[k]=tuple(d[k])
    for k in ('impacts','shake'):
        if k in d: d[k]=[tuple(x) for x in d[k]]
    S.append(Shot(cid,t0,t1,rm,**d))
YY=np.arange(H)[:,None]*np.ones((1,W)); SCRIM=(1-0.38*np.exp(-((YY-880)/150.)**2)).astype(np.float32)
fT=ImageFont.truetype(FONT_INTER+'InterDisplay-Black.otf',62)
fTA=ImageFont.truetype(FONT_CAIRO+'Cairo-Black.ttf',64,layout_engine=ImageFont.Layout.RAQM)
def hook(img,t):
    if not (0.1<t<1.45): return img
    if AR:
        a=eo((t-0.15)/0.35)*(1-eo((t-1.2)/0.22)); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
        col=(255,255,255,int(255*a)); gap=18
        w1=d.textlength('600',font=fTA); w2=d.textlength('طفل',font=fTA,direction='rtl'); x0=(W-(w1+gap+w2))/2
        d.text((x0,805),'600',font=fTA,fill=col,anchor='ls'); d.text((x0+w1+gap+w2,805),'طفل',font=fTA,fill=col,anchor='rs',direction='rtl')
        d.text((W/2,885),'عاصفة واحدة',font=fTA,fill=col,anchor='ms',direction='rtl')
        sh=lay.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*0.7)); shadow=Image.new('RGBA',(W,H),(0,0,0,0)); shadow.putalpha(sh)
        img.alpha_composite(shadow,(0,4)); img.alpha_composite(lay)
        uw=int(150*eo((t-0.35)/0.4))
        if uw>2 and a>0: ImageDraw.Draw(img).rectangle([W/2-uw/2,912,W/2+uw/2,916],fill=(227,30,36,int(255*a)))
        return img
    a=eo((t-0.15)/0.35)*(1-eo((t-1.2)/0.22))
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    tr=4+10*(1-eo((t-0.15)/0.6))
    for txt,y in ((('600 BARN.',800),('ÉN STORM.',872)) if NO else (('600 CHILDREN.',800),('ONE STORM.',872))):
        tw=sum(d.textlength(c,font=fT)+tr for c in txt)-tr; x=(W-tw)/2
        for c in txt: d.text((x,y),c,font=fT,fill=(255,255,255,int(255*a)),anchor='ls'); x+=d.textlength(c,font=fT)+tr
    sh=lay.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*0.7))
    shadow=Image.new('RGBA',(W,H),(0,0,0,0)); shadow.putalpha(sh)
    img.alpha_composite(shadow,(0,4)); img.alpha_composite(lay)
    uw=int(150*eo((t-0.35)/0.4))
    if uw>2 and a>0: ImageDraw.Draw(img).rectangle([W/2-uw/2,900,W/2+uw/2,904],fill=(227,30,36,int(255*a)))
    return img
# ---- pool of stills for grid; cards
POOL=[]; POOL_T={23.3:'27',23.8:'28',24.4:'32',25.5:'19',27.2:'20',29.0:'35',30.3:'38',31.9:'38',32.9:'38',34.2:'10',36.2:'12',21.9:'52',22.6:'54'}
CARD_STILL={}; KIT=[None]
def card_frame(fr_live,t,cid):
    order=[('27',23.15,-3.0,(-10,-14)),('28',23.56,2.2,(12,-4)),('32',24.10,-1.2,(0,8))]
    live=Image.fromarray(np.clip(fr_live,0,255).astype(np.uint8)); CARD_STILL[cid]=live
    bg=live.resize((W//8,H//8)).resize((W,H),Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    bg=Image.fromarray((np.array(bg,np.float32)*0.55).astype(np.uint8)).convert('RGBA')
    for c,t0,rot,(ox,oy) in order:
        if t<t0 or c not in CARD_STILL: break
        im=CARD_STILL[c]; k=eo((t-t0)/0.2); sc=0.74
        cw,ch=int(W*sc),int(H*sc); cimg=im.resize((cw,ch),Image.BILINEAR).convert('RGBA')
        fr2=Image.new('RGBA',(cw+16,ch+16),(245,245,245,255)); fr2.alpha_composite(cimg,(8,8))
        r=fr2.rotate(rot*k+8*(1-k),resample=Image.BICUBIC,expand=True)
        shadow=Image.new('RGBA',r.size,(0,0,0,0)); shadow.putalpha(r.split()[3].point(lambda v:int(v*0.55)))
        x=int(W/2-r.width/2+ox); y=int(H/2-r.height/2+oy+(1-k)*900)
        bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)),(x+6,y+14)); bg.alpha_composite(r,(x,y))
    return np.array(bg.convert('RGB'),np.float32)
def grid_frame(t):
    lv=[(37.47,1),(37.79,2),(38.15,4),(38.60,8)]
    n=1; ts=37.47
    for a,b in lv:
        if t>=a: n,ts=b,a
    canvas=Image.new('RGB',(W,H),(8,10,18))
    cw,ch=W/n,H/n; k=eo((t-ts)/0.22)
    for r in range(n):
        for c in range(n):
            idx=(r*7+c*3+n)%len(POOL); im=POOL[idx] if n>1 else KIT[0]
            if (r+c)%2 and n>1: im=im.transpose(Image.FLIP_LEFT_RIGHT)
            gap=2 if n>1 else 0
            w=int(cw-gap); h=int(ch-gap)
            sc=1+0.25*(1-k)*(1 if n>1 else 0)
            tile=im.resize((max(1,int(w*sc)),max(1,int(h*sc))),Image.BILINEAR)
            tile=tile.crop(((tile.width-w)//2,(tile.height-h)//2,(tile.width-w)//2+w,(tile.height-h)//2+h))
            canvas.paste(tile,(int(c*cw+gap/2),int(r*ch+gap/2)))
    z=1.0+0.05*(t-37.47)/2.24
    big=canvas.resize((int(W*z),int(H*z)),Image.BILINEAR); x=(big.width-W)//2; y=(big.height-H)//2
    f=np.array(big.crop((x,y,x+W,y+H)),np.float32)
    yy=np.linspace(0,1,H)[:,None]; f*= (1-0.5*np.exp(-((yy-0.4)/0.2)**2))[...,None]
    return f
T_NUM={'six':37.47,'kits':38.15,'children':40.45,'four':41.84,'camps':42.19,'out':43.2}
if AR: T_NUM={'six':37.47,'kits':38.25,'children':40.64,'four':41.58,'camps':42.21,'out':43.2}
if NO: T_NUM={'six':37.47,'kits':38.28,'children':40.72,'four':41.57,'camps':41.95,'out':43.2}
def dark_tr(fr,t,ta,dur=0.22):
    # zoom-through darkness around cut ta
    d=t-ta
    if -dur<=d<0: k=(d+dur)/dur; return fr*(1-eio(k))
    if 0<=d<dur: k=d/dur; return fr*eio(k)
    return fr
out=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
END_CARD=60.9
raw_tail=open(BUILD+'mo/end_bg.raw','wb') if END>END_CARD+1e-3 else None   # frames after the end-card start feed the end card background
cur=None
for i in range(int(round(START*FPS)),int(round(END*FPS))):
    t=i/FPS
    s=[x for x in S if x.t0<=t<x.t1][0]
    if s is not cur:
        if cur is not None and cur.cid!='GRID': cur.F=None
        if s.cid!='GRID': s.load()
        cur=s
    if s.cid=='GRID':
        if not POOL: POOL=[Image.new('RGB',(W,H),(60,60,60))]
        fr=grade(grid_frame(t),'warm',i)
    else:
        img,z,ox,oy=s.frame(t,i)
        if s.cid=='38' and 33.25-0.22<t<33.25: z*=1+0.6*eio((t-(33.25-0.22))/0.22)
        if s.cid=='10' and 33.25<=t<33.25+0.25: z*=1+0.3*(1-eio((t-33.25)/0.25))
        fr=place(img,z,ox,oy)
        if s.whip_in and t-s.t0<s.whip_in:
            k=1-(t-s.t0)/s.whip_in; fr=np.roll(fr,int(-260*k**2),axis=1); fr=hblur(fr,180*k)
        if s.cid=='46' and t>s.t1-0.12:
            k=(t-(s.t1-0.12))/0.12; fr=np.roll(fr,int(260*k**2),axis=1); fr=hblur(fr,180*k)
        fr=grade(fr,s.pre,i)
        if s.cid in ('27','28','32'): fr=card_frame(fr,t,s.cid)
        if 33.0<t<33.5: fr=dark_tr(fr,t,33.25)
        if s.cid=='15' and s.t0==0: fr=fr*eo(t/0.35)
        if 11.03<=t<12.10: fr=fr*0
    for pt,cid in POOL_T.items():
        if abs(t-pt)<1/(2*FPS) and len(POOL)<20:
            POOL.append(Image.fromarray(np.clip(fr,0,255).astype(np.uint8)))
            if pt==32.9: KIT[0]=POOL[-1]
    if raw_tail and t>=60.9-1e-6: raw_tail.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
    if t<60.9:
        fr=fr*SCRIM[...,None]
        fr=ov.captions(fr,t)
    img=Image.fromarray(np.clip(fr,0,255).astype(np.uint8)).convert('RGBA')
    img=hook(img,t)
    if 37.2<t<43.6: img=M['number_block'](img,t,T_NUM) or img
    if 53.0<=t<59.5: img=M['lower_third'](img,t-53.15,('م. يوسف مصباح الزيان' if AR else 'Yousef M. Al Zayyan'),('المدير العام · مؤسسة دعوة الإغاثية' if AR else 'GENERALDIREKTØR  ·  DAWAH RELIEF D.R.F' if NO else 'DIRECTOR GENERAL  ·  DAWAH RELIEF D.R.F'),dur=6.2)
    if 53.0<=t<61.2:
        for txt,a,b in ((('في مؤسسة دعوة الإغاثية،',53.38,55.14),('كل قطعة ملابس نوزّعها',55.60,56.94),('هي وعدٌ بالدفء والأمل',57.37,58.90),('لهؤلاء الأطفال.',58.95,60.68)) if AR else (('Hos Dawah Relief Foundation',53.38,55.14),('er hvert plagg vi deler ut',55.60,56.94),('et løfte om varme og håp',57.37,58.90),('for disse barna.',58.95,60.68)) if NO else (('At Dawah Relief Foundation,',53.38,55.14),('every piece of clothing we distribute',55.60,56.94),('is a promise of warmth and hope',57.37,58.90),('for these children.',58.95,60.68))):
            img=M['subtitle'](img,t,txt,a,b)
    if t<60.9 and not (11.03<=t<12.10): img=ov.corner(img,t,wm_in=1.6,vipps_start=2.6,beat0=4.0,fade=1-eo((t-60.3)/0.5))
    if t<END_CARD-1e-6: out.stdin.write(img.convert('RGB').tobytes())
    if i%150==0: print(round(t,1),flush=True)
out.stdin.close(); out.wait()
if raw_tail: raw_tail.close()
