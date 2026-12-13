# overlay.py (Vaynah template + captions), works at any res (lite 540x960 or 1080x1920).
# usage: python3 overlay.py IN.mp4 T0 T1 OUT.mp4   (T0/T1 = film time window of IN, IN starts at film time T0)
# Template: white seal watermark top-right with a living light (entrance ring trace, slow orbiting spark, periodic glint).
# Captions "the light thread": a fine light line draws under each caption; a spark rides the line to the word
# being spoken; each word rises out of the line, glows while spoken, then settles to ivory. Keywords switch to a
# gold italic serif with a glint. Exit: words lift and soften, the thread retracts into its centre.
import numpy as np, cv2, math, subprocess, sys, json, os
from PIL import Image, ImageDraw, ImageFont
IN,T0,T1,OUT=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
pr=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',IN],capture_output=True,text=True).stdout.split(',')
W,H=int(pr[0]),int(pr[1]); s=W/1080.; FPS=30
HERE=os.path.dirname(os.path.abspath(__file__))
CAP=json.load(open(os.path.join(HERE,'captions_no.json')))
FONT='/home/user/vaynah/fonts/Manrope.ttf'; KFONT='/home/user/vaynah/fonts/PlayfairItalic.ttf'
WM='/mnt/project-files/vaina/brand/watermark-white.png'
def cl(x,a=0.,b=1.): return min(max(x,a),b)
def eout(x,p=3): x=cl(x); return 1-(1-x)**p
def eio(x): x=cl(x); return 0.5-0.5*math.cos(math.pi*x)
IVORY=np.array([246,241,228],np.float32); WHITE=np.array([255,255,255],np.float32)
GOLD=np.array([242,214,150],np.float32); MINT=np.array([170,240,205],np.float32)
# ---------- word sprites ----------
SS=2  # supersample text then downsample for clean edges
def font(path,size,var):
    f=ImageFont.truetype(path,int(size*SS)); f.set_variation_by_name(var); return f
FS=56*s; F=font(FONT,FS,'SemiBold'); FK=font(KFONT,FS*1.16,'SemiBold Italic')
def sprite(txt,key):
    f=FK if key else F
    l,t,r,b=f.getbbox(txt); pad=int(12*SS)
    im=Image.new('L',(r-l+2*pad,int(FS*SS*1.6)+2*pad),0)
    ImageDraw.Draw(im).text((pad-l,pad+int(FS*SS*0.15)),txt,font=f,fill=255)
    a=np.array(im).astype(np.float32)/255.
    a=cv2.resize(a,(a.shape[1]//SS,a.shape[0]//SS),interpolation=cv2.INTER_AREA)
    base=(pad+int(FS*SS*0.15)+f.getmetrics()[0])/SS      # baseline row inside the sprite
    return a,base
SPACE=F.getlength(' ')/SS
LINE_Y=0.755*H
lines=[]
for L in CAP:
    ws=[]
    for w in L['words']:
        a,bl=sprite(w['w'],w.get('k',False)); ws.append(dict(w=w['w'],t=w['t'],k=w.get('k',False),a=a,bl=bl))
    tot=sum(x['a'].shape[1] for x in ws)+SPACE*(len(ws)-1)-24*s*0  # sprite pads included; tighten below
    pad=12
    tot=sum(x['a'].shape[1]-2*pad for x in ws)+SPACE*(len(ws)-1)
    x=W/2-tot/2
    for x_ in ws:
        x_['x']=x-pad; x_['cx']=x+(x_['a'].shape[1]-2*pad)/2; x+=x_['a'].shape[1]-2*pad+SPACE
    lines.append(dict(ws=ws,t0=L['t0'],t1=L['t1'],w=tot))
# ---------- watermark ----------
wm=np.array(Image.open(WM).convert('RGBA')).astype(np.float32)/255.
WS=int(118*s); wm=cv2.resize(wm,(WS,int(WS*wm.shape[0]/wm.shape[1])),interpolation=cv2.INTER_AREA)
WX,WY=int(W-WS-52*s),int(64*s); WCX,WCY=WX+WS/2,WY+wm.shape[0]/2; WR=WS*0.53
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def glow_dot(f,x,y,r,col,a):
    R=int(r*4)+2; x0,x1,y0,y1=max(int(x)-R,0),min(int(x)+R,W),max(int(y)-R,0),min(int(y)+R,H)
    if x0>=x1 or y0>=y1: return
    g=np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(2*r*r))[...,None]
    f[y0:y1,x0:x1]+=g*col*a
def blit(f,a,x,y,col,op):
    h,w=a.shape; x=int(round(x)); y=int(round(y))
    x0,x1,y0,y1=max(x,0),min(x+w,W),max(y,0),min(y+h,H)
    if x0>=x1 or y0>=y1: return
    A=a[y0-y:y1-y,x0-x:x1-x][...,None]*op
    f[y0:y1,x0:x1]=f[y0:y1,x0:x1]*(1-A)+col*A
# ---------- render ----------
dec=subprocess.Popen(['ffmpeg','-v','error','-ss',str(0),'-i',IN,'-t',str(T1-T0),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
                      '-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',OUT+'.v.mp4'],stdin=subprocess.PIPE)
scrim=(np.clip((yy/H-0.60)/0.40,0,1)**1.6*0.42)[...,None]           # soft dark gradient for legibility
n=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    t=T0+n/FPS; n+=1
    f=np.frombuffer(buf,np.uint8).reshape(H,W,3).astype(np.float32)
    # captions
    act=[L for L in lines if L['t0']-0.5<t<L['t1']+0.45]
    if act: f*=1-scrim*max(cl((t-act[0]['t0']+0.5)/0.4)*cl((act[0]['t1']+0.7-t)/0.5) for _ in [0])
    for L in act:
        qi=eout((t-L['t0']+0.35)/0.55); qo=eio((t-L['t1'])/0.4)
        # the thread: draws out from the centre, retracts on exit
        half=(L['w']/2+40*s)*qi*(1-qo)
        if half>1:
            ty=LINE_Y+FS*0.30
            xs=np.arange(int(W/2-half),int(W/2+half))
            if len(xs):
                d=np.abs(xs-W/2)/max(half,1); a=(1-d**3)*0.55
                f[int(ty),xs]=f[int(ty),xs]*(1-a[:,None])+WHITE*a[:,None]
                f[int(ty)+1,xs]=f[int(ty)+1,xs]*(1-a[:,None]*0.5)+IVORY*a[:,None]*0.5
            # the spark rides to the spoken word
            spoken=[w for w in L['ws'] if w['t']<=t]
            if spoken and qo<1:
                cur=spoken[-1]; prev=spoken[-2] if len(spoken)>1 else cur
                k=eout((t-cur['t'])/0.28); sx=prev['cx']+(cur['cx']-prev['cx'])*k
                glow_dot(f,sx,ty,7*s,WHITE,0.9*(1-qo)); glow_dot(f,sx,ty,26*s,GOLD if cur['k'] else MINT,0.35*(1-qo))
        for w in L['ws']:
            if t<w['t']-0.05: continue
            q=eout((t-w['t']+0.05)/0.42)                       # rise out of the thread
            h=w['a'].shape[0]; rise=(1-q)*FS*0.55
            # clip under the thread so the word emerges from the line
            a=w['a'].copy(); y=LINE_Y-w['bl']+rise-qo*FS*0.35
            cut=int(LINE_Y+FS*0.30-y)
            if cut<h: a[max(cut,0):]=0
            if qo>0: a=cv2.GaussianBlur(a,(0,0),0.1+qo*3*s)
            hot=math.exp(-max(t-w['t'],0)/0.55)                   # glows while spoken
            col=(GOLD if w['k'] else IVORY)*(1-hot)+WHITE*hot
            op=q*(1-qo)
            sh=cv2.GaussianBlur(a,(0,0),3.5*s)
            blit(f,sh,w['x'],y+1.5*s,np.zeros(3,np.float32),op*0.7)
            if w['k'] or hot>0.05:
                gl=cv2.GaussianBlur(a,(0,0),9*s)
                blit(f,gl,w['x'],y,GOLD if w['k'] else MINT,op*(0.55*hot+(0.30 if w['k'] else 0)))
            blit(f,a,w['x'],y,col,op)
            if w['k']:                                           # glint sweeping through the keyword
                gq=(t-w['t']-0.15)/0.6
                if 0<gq<1:
                    ww=a.shape[1]; gx=np.arange(ww)[None,:]/ww; gy=np.arange(a.shape[0])[:,None]/a.shape[0]
                    band=np.exp(-(((gx+gy*0.3)-(-0.2+1.4*gq))/0.06)**2)
                    blit(f,a*band,w['x'],y,WHITE,op*0.9)
    # watermark: entrance (ring trace 0-1.2s of the window), then living light
    te=t-T0; qe=eout(te/0.9)
    wa=wm[...,3]*0.86*qe
    blit(f,wa,WX,WY+(1-qe)*10*s,np.array([255,255,255],np.float32),1.0)
    if te<1.4:                                                  # light ring draws around the seal
        ang=np.degrees(np.arctan2(xx-WCX,-(yy-WCY)))%360
        ring=np.exp(-((np.hypot(xx-WCX,yy-WCY)-WR)/(1.6*s))**2)*(ang<=eout(te/1.1)*360)*(1-eio((te-0.9)/0.5))
        f+=ring[...,None]*WHITE*0.8
    th=math.radians((te*45)%360)                                 # slow orbiting spark
    glow_dot(f,WCX+WR*math.sin(th),WCY-WR*math.cos(th),2.2*s,WHITE,0.7*qe)
    glow_dot(f,WCX+WR*math.sin(th),WCY-WR*math.cos(th),8*s,MINT,0.25*qe)
    gq=((te-1.5)%7.0)/0.9                                         # glint across the seal every 7 s
    if 0<gq<1:
        h,w_=wm.shape[:2]; gx=np.arange(w_)[None,:]/w_; gy=np.arange(h)[:,None]/h
        band=np.exp(-(((gx*0.7+gy*0.3)-(-0.2+1.4*eio(gq)))/0.07)**2)
        blit(f,wm[...,3]*band,WX,WY,GOLD,0.85*qe)
    enc.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
subprocess.run(['ffmpeg','-v','error','-y','-i',OUT+'.v.mp4','-ss','0','-i',IN,'-map','0:v','-map','1:a?','-c:v','copy','-c:a','copy','-shortest',OUT],check=True)
os.remove(OUT+'.v.mp4'); print(OUT,n)
