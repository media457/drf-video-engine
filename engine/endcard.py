import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math, subprocess, random
W,H=720,1280; fps=30; DUR=8.0
D=FONT_INTER+''
def F(n,s): return ImageFont.truetype(D+f'InterDisplay-{n}.otf',s)
RED=(214,28,40)
def cl(x): return min(max(x,0),1)
def eo(x): x=cl(x); return 1-(1-x)**4
def eio(x): x=cl(x); return 0.5-0.5*math.cos(math.pi*x)
def eback(x,c=1.6):
    x=cl(x); return 1+(c+1)*(x-1)**3+c*(x-1)**2
yy,xx=np.mgrid[0:H,0:W]
d=np.sqrt(((xx-W/2)/W)**2+((yy-H*0.45)/H)**2)
c1=np.array([28.,44.,88.]);c0=np.array([6.,11.,26.])
tt=np.clip(d/0.62,0,1)[...,None]; NAVY=(c1*(1-tt)+c0*tt)
Lo=Image.open(BUILD+'mo/'+'N_outline.png'); Lf=Image.open(BUILD+'mo/'+'N_fill.png'); Lh1=Image.open(BUILD+'mo/'+'N_handL.png'); Lh2=Image.open(BUILD+'mo/'+'N_handR.png'); Lor=Image.open(BUILD+'mo/'+'N_orig.png')
lw,lh=Lo.size; HX=W//2-lw//2; HY=380
# polar angle map for outline (from bottom tip direction)
oy,ox=np.mgrid[0:lh,0:lw]; pcx,pcy=lw/2,lh*0.5
phi=np.abs(np.arctan2(ox-pcx,oy-pcy))/math.pi   # 0 at bottom, 1 at top
rad=np.sqrt((ox-pcx)**2+(oy-pcy)**2); RMAX=rad.max()
oa=np.array(Lo,float)
dd=ImageDraw.Draw(Image.new('L',(1,1)))
def tw(s,f,sp): return sum(dd.textlength(c,font=f) for c in s)+sp*max(len(s)-1,0)
random.seed(3)
P=[(random.uniform(0,W),random.uniform(0,H),random.uniform(1,3),random.uniform(-6,6),random.uniform(-16,-5),random.uniform(0.12,0.45),random.uniform(0.6,1.4)) for _ in range(80)]
bgraw=open(BUILD+'mo/'+'end_bg.raw','rb').read(); nbg=len(bgraw)//(W*H*3)
def blurmask(m,r): return np.array(Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),float)/255
def beat(u):
    p=lambda v,a,w=0.085: a*math.exp(-(v/w)**2)
    return p(u,1)+p(u-0.25,0.6)
TB=2.05
def frame(t):
    k=cl((t-0.35)/0.6)
    bi=min(int(t*fps),nbg-1); fb=np.frombuffer(bgraw[bi*W*H*3:(bi+1)*W*H*3],np.uint8).reshape(H,W,3).astype(float)
    if k<1:
        im=Image.fromarray(fb.astype(np.uint8)); s=1+0.06*t
        im=im.resize((int(W*s),int(H*s)),Image.BICUBIC).crop((int((W*s-W)/2),int((H*s-H)/2),int((W*s-W)/2)+W,int((H*s-H)/2)+H))
        if k>0: im=im.filter(ImageFilter.GaussianBlur(16*k))
        fb=np.array(im,float)*(1-0.4*k)
    arr=fb*(1-eo(k))+NAVY*eo(k)
    if k<=0: return arr
    glowW=np.zeros((H,W)); glowR=np.zeros((H,W))
    heart=Image.new('RGBA',(lw+200,lh+200),(0,0,0,0)); O=100   # local canvas with margin
    # 1) outline draw from bottom both sides
    th=eio((t-0.8)/0.8)
    if th>0:
        m=(phi<=th).astype(float)
        edge=np.exp(-((phi-th)/0.025)**2)*(th<1)
        o=oa.copy(); o[...,3]=o[...,3]*np.clip(m,0,1)
        heart.alpha_composite(Image.fromarray(o.astype(np.uint8),'RGBA'),(O,O))
        # glowing heads
        hm=np.zeros((lh+200,lw+200)); hm[O:O+lh,O:O+lw]=(oa[...,3]/255)*edge
        hm2=np.zeros((lh+200,lw+200)); hm2[O:O+lh,O:O+lw]=(oa[...,3]/255)*m*0.5
    else: hm=hm2=np.zeros((lh+200,lw+200))
    # 2) red fill radial reveal + scale
    fe=cl((t-1.3)/0.45)
    if fe>0:
        r=eo(fe)*RMAX*1.05
        fa=np.array(Lf,float); soft=np.clip((r-rad)/12+0.5,0,1); fa[...,3]*=soft
        sc=0.9+0.1*eback((t-1.3)/0.6)
        fim=Image.fromarray(fa.astype(np.uint8),'RGBA').resize((max(1,int(lw*sc)),max(1,int(lh*sc))),Image.LANCZOS)
        under=Image.new('RGBA',heart.size,(0,0,0,0)); under.alpha_composite(fim,(int(O+lw/2-fim.width/2),int(O+lh/2-fim.height/2)))
        under.alpha_composite(heart); heart=under
    # 3) hands slide in and meet
    for L,dx,dy,rot,st in ((Lh1,-55,30,-14,1.55),(Lh2,55,-30,14,1.62)):
        e=eo((t-st)/0.5)
        if e<=0: continue
        hh=L.rotate(rot*(1-e),resample=Image.BICUBIC,center=(lw/2,lh/2))
        if e<0.9: hh=hh.filter(ImageFilter.GaussianBlur(3*(1-e)))
        ha=np.array(hh,float); ha[...,3]*=cl(e*1.6); hh=Image.fromarray(ha.astype(np.uint8),'RGBA')
        heart.alpha_composite(hh,(int(O+dx*(1-e)),int(O+dy*(1-e))))
    xf=eio((t-2.1)/0.35)
    if xf>0:
        oo=np.array(Lor,float); oo[...,3]*=xf; heart.alpha_composite(Image.fromarray(oo.astype(np.uint8),'RGBA'),(O,O))
    # 4) heartbeat scale
    bt=beat(t-TB)+0.55*beat(t-4.6)
    drift=-6*cl((t-1)/6)
    sc=1+0.06*bt
    hs=heart.resize((int(heart.width*sc),int(heart.height*sc)),Image.LANCZOS)
    hx=int(HX-O-(hs.width-heart.width)/2); hy=int(HY-O-(hs.height-heart.height)/2+drift)
    layer=Image.new('RGBA',(W,H),(0,0,0,0)); layer.alpha_composite(hs,(hx,hy)) if hx>=0 else layer.paste(hs,(hx,hy),hs)
    ha=np.array(layer.split()[3],float)/255
    # red glow from fill area on beats + soft constant
    glowR+=ha*(0.25+0.9*bt)*cl((t-1.4)/0.5)
    # heads glow
    if hm.max()>0:
        hmF=np.zeros((H,W)); y0=max(hy,0); x0=max(hx,0)
        hmr=np.array(Image.fromarray((hm*255).astype(np.uint8)).resize(hs.size),float)/255
        hmF[y0:y0+hmr.shape[0],x0:x0+hmr.shape[1]]=hmr[:H-y0,:W-x0]
        glowW+=hmF*3.0
    # ring
    rr=cl((t-TB+0.03)/1.0)
    if 0<rr<1:
        ring=Image.new('L',(W,H),0); rd=ImageDraw.Draw(ring); R=150+300*eo(rr); cx,cy=W/2,HY+lh/2
        rd.ellipse([cx-R,cy-R*0.95,cx+R,cy+R*0.95],outline=int(230*(1-rr)**1.5),width=2)
        glowR+=np.array(ring.filter(ImageFilter.GaussianBlur(2)),float)/255
    # TEXT
    TY=HY+lh+95+int(-3*cl((t-1)/6))
    title='DAWAH RELIEF D.R.F'; f1=F('Bold',52); sp=4; x=(W-tw(title,f1,sp))/2
    tl=Image.new('RGBA',(W,H),(0,0,0,0))
    for i,ch in enumerate(title):
        cw=dd.textlength(ch,font=f1); a=cl((t-2.1-i*0.03)/0.45); e=eback(a,1.3)
        if a>0 and ch!=' ':
            g=Image.new('RGBA',(int(cw)+20,90),(0,0,0,0)); ImageDraw.Draw(g).text((10,70),ch,font=f1,fill=(255,255,255,255),anchor='ls')
            sy=max(0.05,0.35+0.65*e); g2=g.resize((g.width,max(1,int(g.height*sy))),Image.LANCZOS)
            if a<0.8: g2=g2.filter(ImageFilter.GaussianBlur(4*(1-a)))
            ga=np.array(g2,float); ga[...,3]*=cl(a*1.8); g2=Image.fromarray(ga.astype(np.uint8),'RGBA')
            # mask: only above baseline line (rise from line)
            yoff=int(70-70*sy)+int(18*(1-e))
            tl.alpha_composite(g2,(int(x-10),int(TY-70+yoff)))
        x+=cw+sp
    tA=np.array(tl.split()[3],float)/255
    s2=(t-3.0)/0.75
    if 0<s2<1:
        X=np.arange(W)[None,:]; c=W*0.12+s2*W*0.76; band=np.exp(-((X-c)/45)**2)
        glowW+=tA*band*1.2
        ta=np.array(tl,float); ta[...,:3]=255; tl=Image.fromarray(ta.astype(np.uint8),'RGBA')
    glowW+=tA*0.25
    layer.alpha_composite(tl)
    ld=ImageDraw.Draw(layer)
    # divider with bright tips
    dv=eo((t-2.85)/0.5); dw=int(95*dv)
    if dw>0:
        ld.rectangle([W/2-dw,TY+32,W/2+dw,TY+35],fill=RED+(255,))
        if dv<0.98:
            for sx in (W/2-dw,W/2+dw):
                tipm=np.exp(-(((xx-sx)/6)**2+((yy-(TY+33))/4)**2)); glowW+=tipm*2
    # slogan: words blur-in with tracking
    f2=F('Medium',24); words=['HOPE.','HELP.','HUMANITY']; base_sp=7; gap=dd.textlength('  ',font=f2)+base_sp
    full_w=sum(tw(w_,f2,base_sp) for w_ in words)+gap*2; x=(W-full_w)/2; starts=[3.2,3.45,3.7]
    for wi,wd in enumerate(words):
        a=eo((t-starts[wi])/0.5); wl=Image.new('RGBA',(W,60),(0,0,0,0)); wdr=ImageDraw.Draw(wl)
        spx=base_sp+10*(1-a); ww_=tw(wd,f2,spx); xx0=x+(tw(wd,f2,base_sp)-ww_)/2
        for ch in wd:
            col=(205,212,228)
            if ch=='.':
                pa=eback((t-starts[wi]-0.25)/0.4,2.2); 
                if pa>0: wdr.ellipse([xx0+2-3*pa,40-3*pa,xx0+2+3*pa,40+3*pa],fill=RED+(255,))
            else: wdr.text((xx0,44),ch,font=f2,fill=col+(255,),anchor='ls')
            xx0+=dd.textlength(ch,font=f2)+spx
        if a>0:
            if a<0.9: wl=wl.filter(ImageFilter.GaussianBlur(5*(1-a)))
            wa=np.array(wl,float); wa[...,3]*=a; wl=Image.fromarray(wa.astype(np.uint8),'RGBA')
            layer.alpha_composite(wl,(0,TY+42))
        x+=tw(wd,f2,base_sp)+gap
    # particles (parallax)
    pl=Image.new('RGBA',(W,H),(0,0,0,0)); pd=ImageDraw.Draw(pl)
    for (px,py,r,vx,vy,a,z) in P:
        X_=(px+vx*t*z)%W; Y_=(py+vy*t*z)%H; al=int(255*a*eo(k)*(0.6+0.4*math.sin(t*1.3+px)))
        pd.ellipse([X_-r*z,Y_-r*z,X_+r*z,Y_+r*z],fill=(255,222,210,al))
    pl=pl.filter(ImageFilter.GaussianBlur(1.0))
    arr=arr+np.array([200,20,35.])*(blurmask(glowR,30)*0.6)[...,None]+np.array([255,236,222.])*(blurmask(glowW,8)*0.55+blurmask(glowW,22)*0.35)[...,None]
    base=Image.fromarray(arr.clip(0,255).astype(np.uint8)).convert('RGBA'); base.alpha_composite(pl); base.alpha_composite(layer)
    arr=np.array(base.convert('RGB'),float)
    arr*=1-cl((t-7.4)/0.6)
    return arr
o=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',BUILD+'mo/'+'end_v2.mp4'],stdin=subprocess.PIPE)
for i in range(int(DUR*fps)):
    o.stdin.write(frame(i/fps).clip(0,255).astype(np.uint8).tobytes())
o.stdin.close(); o.wait()
