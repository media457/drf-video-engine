from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, subprocess, math, sys
W,H=720,1280; fps=30
D=FONT_INTER+''
def F(n,s): return ImageFont.truetype(D+f'InterDisplay-{n}.otf',s)
RED=(214,28,40); NAVY=(16,27,56)
def cl(x): return min(max(x,0),1)
def eo(x): x=cl(x); return 1-(1-x)**4
def eio(x): x=cl(x); return x*x*(3-2*x)
def eback(x):
    x=cl(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
dd=ImageDraw.Draw(Image.new('L',(1,1)))
def tw(s,f,sp): return sum(dd.textlength(c,font=f) for c in s)+sp*max(len(s)-1,0)
def text_layer(s,f,sp,fill=(255,255,255)):
    w=int(tw(s,f,sp))+20; a,d=f.getmetrics(); h=a+d+20
    im=Image.new('RGBA',(w,h),(0,0,0,0)); dr=ImageDraw.Draw(im); x=10
    for c in s: dr.text((x,10+a),c,font=f,fill=fill,anchor='ls'); x+=dr.textlength(c,font=f)+sp
    return im
def shine(im,p,width=0.18,base=0.55,warm=True):
    # silver base + sweeping highlight; p in 0..1 across
    a=np.array(im,float); h,w=a.shape[:2]; xs=np.arange(w)
    c=-0.2*w+p*1.4*w; band=np.exp(-((xs-c)/(width*w+20))**2)[None,:]
    grad=np.linspace(1.0,0.84,h)[:,None]
    lum=np.clip(base+band*(1-base),0,1)
    a[...,:3]=a[...,:3]*grad[...,None]*np.clip(0.78+0.22*band,0,1)[...,None]
    a[...,3]=a[...,3]*lum
    return Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'), band
def glow(fr,layer,xy,strength=0.6,color=(255,240,222),r=14):
    g=Image.new('L',fr.size,0); g.paste(layer.split()[3],xy)
    g1=np.array(g.filter(ImageFilter.GaussianBlur(r)),float)/255; g2=np.array(g.filter(ImageFilter.GaussianBlur(4)),float)/255
    a=np.array(fr.convert('RGB'),float)+np.array(color,float)*(g1*strength+g2*strength*0.4)[...,None]
    out=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA'); return out
def dshadow(fr,layer,xy,o=0.6,r=8):
    g=Image.new('L',fr.size,0); g.paste(layer.split()[3],(xy[0],xy[1]+3))
    g=np.array(g.filter(ImageFilter.GaussianBlur(r)),float)/255*o
    a=np.array(fr.convert('RGB'),float)*(1-g[...,None]); return Image.fromarray(a.astype(np.uint8)).convert('RGBA')
def place(fr,layer,xy,glow_s=0.5,gcol=(255,240,222)):
    fr=dshadow(fr,layer,xy); 
    if glow_s>0: fr=glow(fr,layer,xy,glow_s,gcol)
    fr.alpha_composite(layer,xy); return fr
ICON=Image.open(BRAND+'watermark-icon.png').convert('RGBA')
ICON=ICON.crop(ICON.split()[3].point(lambda v:255 if v>10 else 0).getbbox())
def icon(sz,col=RED):
    ic=ICON.resize((sz,int(ICON.height*sz/ICON.width)),Image.LANCZOS)
    s=Image.new('RGBA',ic.size,col+(255,)); s.putalpha(ic.split()[3]); return s

# ---------------- Lower third ----------------
def lower_third(fr,t,name,title,x=52,y=930,dur=6.0):
    out_t=t-(dur-0.7)  # exit
    LW=int(max(tw(name,F('Bold',38),1.0),tw(title,F('Medium',21),1.2))+130); PH=118
    line=eo(t/0.35)*(1-eio(out_t/0.45)) if out_t>0 else eo(t/0.35)
    lw=int(LW*line)
    panel=eo((t-0.25)/0.45)*(1-eo(out_t/0.35)) if out_t>0 else eo((t-0.25)/0.45)
    ph=int(PH*panel)
    if ph>2:
        reg=fr.crop((x,y-ph,x+LW,y)).filter(ImageFilter.GaussianBlur(16))
        reg=Image.alpha_composite(reg.convert('RGBA'),Image.new('RGBA',reg.size,NAVY+(165,)))
        m=Image.new('L',reg.size,0); ImageDraw.Draw(m).rectangle([0,0,lw,ph],fill=255)
        fr.paste(reg,(x,y-ph),m)
    d=ImageDraw.Draw(fr)
    if lw>0: d.rectangle([x,y,x+lw,y+4],fill=RED+(255,))
    # icon pop
    k=eback((t-0.1)/0.45)*(1-eo(out_t/0.3) if out_t>0 else 1)
    if k>0.02 and ph>40:
        ic=icon(max(4,int(52*k)),(255,255,255))
        fr.alpha_composite(ic,(x+22+26-ic.width//2,y-PH//2-ic.height//2))
    if ph>60:
        # name: rise from mask + shine
        a=eo((t-0.45)/0.5)*(1-eo(out_t/0.25) if out_t>0 else 1)
        nl=text_layer(name,F('Bold',38),1.0)
        nl2,_=shine(nl,(t-0.7)/0.9,base=0.75+0.25*cl((t-1.6)/0.3))
        off=int((1-a)*40)
        crop=Image.new('RGBA',nl2.size,(0,0,0,0)); crop.alpha_composite(nl2,(0,off))
        crop.putalpha(Image.fromarray((np.array(crop.split()[3],float)*a).astype(np.uint8)))
        fr=place(fr,crop,(x+92,y-PH+8),0.45)
        # title: tracking-in
        b=eo((t-0.65)/0.7)*(1-eo(out_t/0.25) if out_t>0 else 1)
        if b>0:
            parts=title
            tl=text_layer(parts,F('Medium',21),1.2+6*(1-b),(205,212,228))
            tl.putalpha(Image.fromarray((np.array(tl.split()[3],float)*b).astype(np.uint8)))
            fr=place(fr,tl,(x+92,y-PH+62),0.0)
    return fr

# ---------------- Subtitle (speaker) ----------------
def subtitle(fr,t,text,s,e,y=1060):
    if t<s-0.2 or t>e+0.4: return fr
    f=F('SemiBold',30); a=eo((t-(s-0.2))/0.25)*(1-eo((t-e)/0.35))
    L=text_layer(text,f,0.8); p=(t-s)/(e-s)
    L2,band=shine(L,p,width=0.16,base=0.55)
    L2.putalpha(Image.fromarray((np.array(L2.split()[3],float)*a).astype(np.uint8)))
    # dark soft plate
    x=(W-L2.width)//2
    pl=Image.new('RGBA',(L2.width+40,L2.height+10),(0,0,0,0)); ImageDraw.Draw(pl).rounded_rectangle([0,0,pl.width-1,pl.height-1],radius=10,fill=(8,12,26,int(120*a)))
    fr.alpha_composite(pl.filter(ImageFilter.GaussianBlur(3)),(x-20,y-5))
    return place(fr,L2,(x,y),0.35)

# ---------------- Numbers (restrained) ----------------
NF=F('Black',210)
def appear(t,s,d=0.35): return eo((t-s)/d)
DW=int(max(dd.textlength(str(i),font=NF) for i in range(10)))
def tab_layer(txt,slots):
    a_,d_=NF.getmetrics(); w=DW*slots+20; im=Image.new('RGBA',(w,a_+d_+20),(0,0,0,0)); dr=ImageDraw.Draw(im)
    for i,c in enumerate(txt.rjust(slots)):
        if c!=' ': dr.text((10+i*DW+DW/2,10+a_),c,font=NF,fill=(255,255,255),anchor='ms')
    return im
def num_layer(txt,a,blur,scale,shp,slots=None):
    L=tab_layer(txt,slots) if slots else text_layer(txt,NF,2)
    L,_=shine(L,shp,width=0.14,base=1.0)
    if scale!=1: L=L.resize((max(1,int(L.width*scale)),max(1,int(L.height*scale))),Image.LANCZOS)
    if blur>0.2: L=L.filter(ImageFilter.GaussianBlur(blur))
    L.putalpha(Image.fromarray((np.array(L.split()[3],float)*a).astype(np.uint8)))
    return L
def number_block(fr,t,T):
    y0=400; ex=eo((t-T['out'])/0.35) if t>T['out'] else 0
    def draw_num(fr,txt,s,e,cdur=0.45):
        if t<s or (e is not None and t>e+0.3): return fr
        a=appear(t,s)*(1-(eo((t-e)/0.3) if e is not None and t>e else 0))*(1-ex)
        if a<=0.01: return fr
        blur=8*(1-appear(t,s))+6*(eo((t-e)/0.3) if e is not None and t>e else 0)+6*ex
        sc=1.04-0.04*appear(t,s,0.5)
        val=int(txt); k=cl((t-s)/cdur); cur=int(round(val*(1-(1-k)**2.2)))
        L=num_layer(str(cur),a,blur*0.4,sc,(t-s-cdur)/0.9,slots=len(txt))
        return place(fr,L,((W-L.width)//2,y0),0.18)
    fr=draw_num(fr,'600',T['six'],T['four'])
    fr=draw_num(fr,'4',T['four'],None,cdur=0.25)
    labs=[('KITS',T['kits'],T['children'],(255,255,255)),('CHILDREN',T['children'],T['four'],(255,255,255)),('CAMPS',T['camps'],None,RED)]
    for txt,s0,e0,col in labs:
        if t<s0 or (e0 is not None and t>e0+0.3): continue
        a=appear(t,s0,0.3)*(1-(eo((t-e0)/0.25) if e0 is not None and t>e0 else 0))*(1-ex)
        L=text_layer(txt,F('Bold',46),10+6*(1-appear(t,s0,0.4)),col)
        L.putalpha(Image.fromarray((np.array(L.split()[3],float)*a).astype(np.uint8)))
        fr=place(fr,L,((W-L.width)//2,y0+250+int(10*(1-appear(t,s0,0.3)))),0.12,(255,60,70) if col==RED else (255,240,222))
    bw=int(110*eo((t-T['six']-0.1)/0.4)*(1-ex))
    if bw>0: ImageDraw.Draw(fr).rectangle([W/2-bw/2,y0+8,W/2+bw/2,y0+11],fill=RED+(255,))
    return fr

def run(bgpath,out,dur,fn,audio=None,aoff=None):
    src=subprocess.Popen(['ffmpeg','-v','error','-i',bgpath,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-']
    if audio: cmd+=['-i',audio]
    cmd+=['-t',str(dur),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p']+(['-c:a','aac','-b:a','192k'] if audio else [])+[out]
    o=subprocess.Popen(cmd,stdin=subprocess.PIPE); last=None
    for i in range(int(dur*fps)):
        raw=src.stdout.read(W*H*3)
        if len(raw)==W*H*3: last=raw
        fr=Image.frombytes('RGB',(W,H),last).convert('RGBA')
        # cinematic darken for legibility
        fr=fn(fr,i/fps)
        o.stdin.write(fr.convert('RGB').tobytes())
    o.stdin.close(); o.wait()
which=sys.argv[1]
if which=='dir':
    def fn(fr,t):
        fr=lower_third(fr,t-0.3,'[Director General Name]','DIRECTOR GENERAL  ·  DAWAH RELIEF D.R.F',dur=5.6)
        fr=subtitle(fr,t,'[English subtitle of his words]',1.2,3.4)
        fr=subtitle(fr,t,'[synced to his speech]',3.8,6.2)
        return fr
    run(BUILD+'mo/'+'dir_bg.mp4',WORK+'motion-director-preview.mp4',7.0,fn,audio=BUILD+'mo/'+'dir_bg.mp4')
else:
    B=36.0; T={'six':36.47-B,'kits':37.15-B,'children':39.45-B,'four':40.84-B,'camps':41.19-B,'out':42.2-B}
    def fn(fr,t):
        # focus vignette behind numbers
        a=np.array(fr.convert('RGB'),float)
        yy=np.linspace(0,1,H)[:,None]; v=1-0.45*np.exp(-((yy-0.43)/0.22)**2)
        fr=Image.fromarray((a*v[...,None]).astype(np.uint8)).convert('RGBA')
        return number_block(fr,t,T)
    run(BUILD+'mo/'+'num_bg.mp4',WORK+'motion-numbers-preview-v5-synced.mp4',6.8,fn,audio=BUILD+'mo/'+'num_vo2.wav')
