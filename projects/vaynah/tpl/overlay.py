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
GREEN=np.array([12,128,64],np.float32); EMER=np.array([46,204,113],np.float32); KEYG=np.array([140,240,175],np.float32)
def back(x,k=1.7): x=cl(x)-1; return x*x*((k+1)*x+k)+1
# ---------- word sprites ----------
SS=2  # supersample text then downsample for clean edges
def font(path,size,var):
    f=ImageFont.truetype(path,int(size*SS)); f.set_variation_by_name(var); return f
FS=58*s; F=font(FONT,FS,'ExtraBold'); FK=font(KFONT,FS*1.18,'Black Italic')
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
        x_['x']=x-pad; x_['ww']=x_['a'].shape[1]-2*pad; x_['cx']=x+x_['ww']/2; x+=x_['a'].shape[1]-2*pad+SPACE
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

# ---------- green frame shapes (low opacity) ----------
def poly_mask(pts,thick):
    m=np.zeros((H,W),np.float32); cv2.polylines(m,[np.int32(pts)],True,1.0,max(1,int(thick)),cv2.LINE_AA); return m
TOPR=(0,int(0.16*H)); BOTR=(int(0.84*H),H)
def ribbons(f,t,qe):
    for (y0,y1),side in ((TOPR,0),(BOTR,1)):
        X=xx[y0:y1]; Y=yy[y0:y1]
        fade=np.clip(1-(X/W if side==0 else 1-X/W)/0.75,0,1)**1.4
        acc=np.zeros_like(X)
        for k,(base,amp,fr,sp,wd,op) in enumerate(((0.055,0.018,2.2,0.7,0.010,1.0),(0.075,0.026,1.6,-0.5,0.020,0.55),(0.040,0.012,3.1,1.1,0.004,0.9))):
            yc=(base if side==0 else 1-base)*H+amp*H*np.sin(X/W*fr*math.pi+t*sp+k)
            acc+=np.exp(-((Y-yc)/(wd*H))**2)*op
        a=np.clip(acc,0,1.4)*fade*qe*0.34
        col=GREEN[None,None,:]*(1-X[...,None]/W)+EMER[None,None,:]*(X[...,None]/W)
        f[y0:y1]=f[y0:y1]*(1-a[...,None])+col*a[...,None]
def brackets(f,t,qe):
    ins=30*s; L0=78*s*(1+0.08*math.sin(t*1.3)); th=3*s
    m=np.zeros((H,W),np.float32); paths=[]
    for cx,cy,dx,dy in ((ins,ins,1,1),(W-ins,ins,-1,1),(ins,H-ins,1,-1),(W-ins,H-ins,-1,-1)):
        L=L0*qe
        p=[(cx+dx*L,cy),(cx,cy),(cx,cy+dy*L)]; paths.append(p)
        cv2.polylines(m,[np.int32(p)],False,1.0,max(1,int(th)),cv2.LINE_AA)
    f[:]=f*(1-m[...,None]*0.62)+EMER*m[...,None]*0.62
    # a spark runs along each bracket every 4 s, corners offset in time
    for i,p in enumerate(paths):
        q=((t+i*1.0)%4.0)/1.2
        if 0<q<1:
            q=eio(q); (x0,y0),(x1,y1),(x2,y2)=p
            if q<0.5: x=x0+(x1-x0)*q*2; y=y0+(y1-y0)*q*2
            else: x=x1+(x2-x1)*(q-0.5)*2; y=y1+(y2-y1)*(q-0.5)*2
            pass
def star(f,t,qe,cx,cy,R,op,spd):
    for k,rr_ in ((0,1.0),(1,0.62)):
        a0=math.radians(t*spd*(1 if k==0 else -1.4))
        pts=[]
        for j in range(16):
            r_=R*rr_*(1 if j%2==0 else 0.72); an=a0+j*math.pi/8
            pts.append((cx+r_*math.cos(an),cy+r_*math.sin(an)))
        x0,x1,y0,y1=int(cx-R-4),int(cx+R+4),int(cy-R-4),int(cy+R+4)
        m=np.zeros((y1-y0,x1-x0),np.float32); cv2.polylines(m,[np.int32(np.array(pts)-[x0,y0])],True,1.0,max(1,int(2*s)),cv2.LINE_AA)
        f[y0:y1,x0:x1]=f[y0:y1,x0:x1]*(1-m[...,None]*op*qe)+EMER*m[...,None]*op*qe
ORN=[(0.10,0.055,30,40),(0.05,0.34,15,-48),(0.06,0.60,13,52),(0.13,0.905,44,-32),
     (0.87,0.915,28,36),(0.95,0.42,15,-45),(0.86,0.19,22,44)]   # last value = spin speed, deg/s, around own centre
# soft green light hugging the frame edges (breathes slowly)
_d=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy))
EDGE=(np.exp(-_d/(34*s))*0.85+np.exp(-_d/(110*s))*0.15)[...,None].astype(np.float32)
EDGECOL=(GREEN*0.45+EMER*0.55)
def orn(f,cx,cy,R,deg):
    # rub el hizb style ornament: two interlaced squares + inner ring, translucent green fill + crisp light outline
    if R<2: return
    x0,x1,y0,y1=int(cx-R-4),int(cx+R+5),int(cy-R-4),int(cy+R+5)
    if x0<0 or y0<0 or x1>W or y1>H: return
    m_fill=np.zeros((y1-y0,x1-x0),np.float32); m_line=np.zeros_like(m_fill)
    for k in (0,45):
        a0=math.radians(deg+k); pts=np.array([(cx-x0+R*0.92*math.cos(a0+j*math.pi/2),cy-y0+R*0.92*math.sin(a0+j*math.pi/2)) for j in range(4)])
        cv2.fillPoly(m_fill,[np.int32(pts*4)],1.0,cv2.LINE_AA,shift=2)
        cv2.polylines(m_line,[np.int32(pts*4)],True,1.0,max(1,int(1.6*s)),cv2.LINE_AA,shift=2)
    cv2.circle(m_line,(int((cx-x0)*4),int((cy-y0)*4)),int(R*0.42*4),1.0,max(1,int(1.4*s)),cv2.LINE_AA,shift=2)
    cv2.circle(m_fill,(int((cx-x0)*4),int((cy-y0)*4)),int(R*0.16*4),0.0,-1,cv2.LINE_AA,shift=2)
    reg=f[y0:y1,x0:x1]
    reg[:]=reg*(1-m_fill[...,None]*0.42)+GREEN*m_fill[...,None]*0.42
    reg[:]=reg*(1-m_line[...,None]*0.80)+KEYG*m_line[...,None]*0.80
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
    te0=t-T0; qf=eout(te0/1.1)
    ea=EDGE*qf*(0.34+0.06*math.sin(t*0.9))
    f[:]=f*(1-ea)+EDGECOL*ea
    brackets(f,t,qf)
    for i,(px,py,R,spd) in enumerate(ORN):
        qi=back((te0-0.15*i)/0.7,1.6)
        if qi>0: orn(f,px*W,py*H,1.8*R*s*qi*(1+0.04*math.sin(t*1.2+i)),t*spd+i*20)
    # captions
    act=[L for L in lines if L['t0']-0.5<t<L['t1']+0.75]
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
                for dy,cc,m in ((-1,EMER,0.5),(0,MINT,1.0),(1,EMER,0.8),(2,GREEN,0.5)):
                    f[int(ty)+dy,xs]=f[int(ty)+dy,xs]*(1-a[:,None]*m)+cc*a[:,None]*m
            # the spark rides to the spoken word
            spoken=[w for w in L['ws'] if w['t']<=t]
            if spoken and qo<1:
                cur=spoken[-1]; prev=spoken[-2] if len(spoken)>1 else cur
                k=eout((t-cur['t'])/0.28); sx=prev['cx']+(cur['cx']-prev['cx'])*k
                glow_dot(f,sx,ty,7*s,WHITE,0.9*(1-qo)); glow_dot(f,sx,ty,26*s,EMER,0.55*(1-qo))
        # green highlight capsule glides from word to word under the voice
        spoken=[w for w in L['ws'] if w['t']<=t]
        if spoken:
            cur=spoken[-1]; prev=spoken[-2] if len(spoken)>1 else cur
            k=eout((t-cur['t'])/0.24); pa=eout((t-L['ws'][0]['t'])/0.25)*(1-eio((t-L['t1'])/0.25))
            px=prev['cx']+(cur['cx']-prev['cx'])*k; pw=prev['ww']+(cur['ww']-prev['ww'])*k+26*s
            ph=FS*1.12; pcy=LINE_Y-FS*0.36
            if pa>0.01:
                x0,y0=int(px-pw/2),int(pcy-ph/2); r=int(ph/2)
                m=np.zeros((int(ph)+4,int(pw)+4),np.float32)
                cv2.rectangle(m,(r,0),(int(pw)-r,int(ph)),1.0,-1); cv2.circle(m,(r,r),r,1.0,-1,cv2.LINE_AA); cv2.circle(m,(int(pw)-r,r),r,1.0,-1,cv2.LINE_AA)
                blit(f,cv2.GaussianBlur(m,(0,0),10*s),x0,y0+3*s,EMER,pa*0.45)
                grad=np.linspace(1.15,0.85,m.shape[0])[:,None]
                blit(f,m,x0,y0,GREEN,pa*0.92)
                blit(f,m*np.clip(1-np.arange(m.shape[0])[:,None]/(m.shape[0]*0.45),0,1)*0.22,x0,y0,WHITE,pa)
        for i,w in enumerate(L['ws']):
            if t<w['t']-0.06: continue
            qw=cl((t-w['t']+0.06)/0.30)                         # left-to-right letter reveal
            q=back((t-w['t']+0.06)/0.45,1.9)                    # rise with a small bounce
            qx=eio((t-L['t1']-i*0.035)/0.35)                    # staggered exit
            h=w['a'].shape[0]; rise=(1-q)*FS*0.6
            a=w['a'].copy(); y=LINE_Y-w['bl']+rise-qx*FS*0.6
            cut=int(LINE_Y+FS*0.30-y)
            if cut<h and qx<=0: a[max(cut,0):]=0
            ww=a.shape[1]; edge=(np.arange(ww)/ww-(qw*1.3-0.15))/0.12
            a*=np.clip(1-edge,0,1)[None,:]
            if qx>0: a=cv2.GaussianBlur(a,(0,0),0.1+qx*4*s)
            on=(w is spoken[-1]) if spoken else False
            hot=math.exp(-max(t-w['t'],0)/0.5)
            col=WHITE if (on or not w['k']) else KEYG
            op=cl(q*1.3)*(1-qx)
            sh=cv2.GaussianBlur(a,(0,0),3.5*s)
            blit(f,sh,w['x'],y+2*s,np.zeros(3,np.float32),op*(0.35 if on else 0.75))
            if w['k'] and not on:
                blit(f,cv2.GaussianBlur(a,(0,0),9*s),w['x'],y,EMER,op*0.55)
            blit(f,a,w['x'],y,col,op)
            if w['k']:
                gq=(t-w['t']-0.15)/0.6
                if 0<gq<1:
                    gx=np.arange(ww)[None,:]/ww; gy=np.arange(h)[:,None]/h
                    band=np.exp(-(((gx+gy*0.3)-(-0.2+1.4*gq))/0.06)**2)
                    blit(f,a*band,w['x'],y,WHITE,op*0.9)
    # watermark: entrance (ring trace 0-1.2s of the window), then living light
    te=t-T0; qe=eout(te/0.9)
    wa=wm[...,3]*0.86*qe
    blit(f,cv2.GaussianBlur(wa,(0,0),5*s),WX,WY+(1-qe)*10*s+2*s,np.zeros(3,np.float32),0.45)
    blit(f,cv2.GaussianBlur(wa,(0,0),12*s),WX,WY+(1-qe)*10*s,EMER,0.35)
    blit(f,wa,WX,WY+(1-qe)*10*s,np.array([255,255,255],np.float32),1.0)
    if te<1.4:                                                  # light ring draws around the seal
        ang=np.degrees(np.arctan2(xx-WCX,-(yy-WCY)))%360
        ring=np.exp(-((np.hypot(xx-WCX,yy-WCY)-WR)/(1.6*s))**2)*(ang<=eout(te/1.1)*360)*(1-eio((te-0.9)/0.5))
        f+=ring[...,None]*EMER*1.0
    th=math.radians((te*45)%360)                                 # slow orbiting spark
    glow_dot(f,WCX+WR*math.sin(th),WCY-WR*math.cos(th),2.2*s,WHITE,0.7*qe)
    glow_dot(f,WCX+WR*math.sin(th),WCY-WR*math.cos(th),9*s,EMER,0.5*qe)
    gq=((te-1.5)%7.0)/0.9                                         # glint across the seal every 7 s
    if 0<gq<1:
        h,w_=wm.shape[:2]; gx=np.arange(w_)[None,:]/w_; gy=np.arange(h)[:,None]/h
        band=np.exp(-(((gx*0.7+gy*0.3)-(-0.2+1.4*eio(gq)))/0.07)**2)
        blit(f,wm[...,3]*band,WX,WY,KEYG,0.9*qe)
    enc.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
subprocess.run(['ffmpeg','-v','error','-y','-i',OUT+'.v.mp4','-ss','0','-i',IN,'-map','0:v','-map','1:a?','-c:v','copy','-c:a','copy','-shortest',OUT],check=True)
os.remove(OUT+'.v.mp4'); print(OUT,n)
