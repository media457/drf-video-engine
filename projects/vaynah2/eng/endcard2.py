# endcard2.py (Vaynah): textless 3D logo outro, 7.0 s, 30 fps. PREVIEW=1 renders 540x960.
# Idea "light gathers into the seal": the camera drifts through a deep green, foggy space full of defocused light.
# The seal's disc swings in on its edge with real thickness, the two hands slide in from both sides and cup,
# the crescent turns into place and the star ignites. On the lock: a shockwave of light, god rays, then a slow
# orbiting hero hold with a specular sweep, and a quiet fade to black.
import numpy as np, cv2, math, subprocess, sys, os
from PIL import Image
PV=bool(os.environ.get('PREVIEW'))
W,H=(540,960) if PV else (1080,1920)
s=W/1080.; FPS=30; DUR=7.0
OUT=sys.argv[1] if len(sys.argv)>1 else '/home/user/vaynah/endcard2.mp4'
LOGO='/mnt/project-files/vaina/brand/logo-original.png'
def cl(x,a=0.,b=1.): return min(max(x,a),b)
def eio(x): x=cl(x); return 0.5-0.5*math.cos(math.pi*x)
def eout(x,p=3): x=cl(x); return 1-(1-x)**p
def back(x,k=1.6): x=cl(x); x-=1; return x*x*((k+1)*x+k)+1
# ---------- logo layers ----------
LS=int(720*s)
src=np.array(Image.open(LOGO).convert('RGBA')).astype(np.float32)
src=cv2.resize(src,(LS,LS),interpolation=cv2.INTER_AREA)
rgb=src[...,:3]; al=src[...,3]/255.
ly,lx=np.mgrid[0:LS,0:LS].astype(np.float32); c0=LS/2
lr=np.hypot(lx-c0,ly-c0)/c0
ink=np.clip((235-rgb[...,0])/200.,0,1)              # how "green" a pixel is (anti-aliased)
inner=lr<0.50
WIN=np.clip((0.497-lr)/0.006,0,1).astype(np.float32)
# disc: everything, with the emblem area painted white
disc=rgb.copy(); disc[inner]=(254,254,254)
L_disc=np.dstack([disc,al*255]).astype(np.float32)
# emblem pieces by connected components
hard=((rgb[...,0]<150)&inner).astype(np.uint8)
n,lab,st,cen=cv2.connectedComponentsWithStats(hard,8)
groups={'star':[],'cres':[],'handL':[],'handR':[]}
for i in range(1,n):
    if st[i,4]<20: continue
    x,y=cen[i]/LS
    if y<0.40 and x>0.52 and st[i,4]<600*(LS/1254)**2*4: groups['star'].append(i)
    elif y<0.43 and abs(x-0.5)<0.10: groups['cres'].append(i)
    elif x<0.5: groups['handL'].append(i)
    else: groups['handR'].append(i)
G=np.array([8,104,52],np.float32)
EMB={}
for k,ids in groups.items():
    m=np.isin(lab,ids).astype(np.uint8)
    m=cv2.dilate(m,np.ones((3,3),np.uint8))
    a=ink*m*inner
    EMB[k]=np.dstack([np.broadcast_to(G,(LS,LS,3)),a*255]).astype(np.float32)
    ys,xs=np.where(m>0); EMB[k+'_c']=(xs.mean() if len(xs) else c0, ys.mean() if len(ys) else c0)
# ---------- 3D ----------
F=1500*s; CX,CY=W/2,H*0.46; Z0=F
def rot(yaw,pitch,roll):
    a,b,c=map(math.radians,(yaw,pitch,roll))
    Ry=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
    Rx=np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]])
    Rz=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    return Ry@Rx@Rz
CAM=dict(yaw=0,pitch=0,dz=0,dx=0)
def project(P):
    # P: Nx3 world (seal centre at 0,0,0); camera orbits around the seal and dollies
    R=rot(CAM['yaw'],CAM['pitch'],0); Q=P@R.T
    z=Q[:,2]+Z0+CAM['dz']; return np.stack([CX+CAM['dx']+F*Q[:,0]/z, CY+F*Q[:,1]/z],1).astype(np.float32), z
def place(frame,layer,pos,yaw=0,pitch=0,roll=0,sc=1.0,zoff=0.0,mul=1.0,pivot=None):
    h,w=layer.shape[:2]; px,py=pivot if pivot else (w/2,h/2)
    loc=np.array([[0-px,0-py,zoff],[w-px,0-py,zoff],[w-px,h-py,zoff],[0-px,h-py,zoff]],np.float32)*[sc,sc,1]
    P=loc@rot(yaw,pitch,roll).T+np.array(pos,np.float32)
    dst,_=project(P)
    Hm=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),dst)
    wp=cv2.warpPerspective(layer,Hm,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    a=wp[...,3:4]/255.*mul
    frame[:]=frame*(1-a)+wp[...,:3]*a
    return a
# ---------- background: fog + depth bokeh ----------
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
rr=np.hypot(xx-CX,yy-CY)
bgA=np.array([4,18,11],np.float32); bgB=np.array([16,62,38],np.float32)
base=bgA+(bgB-bgA)*np.clip(1-(rr/(0.8*H))**1.3,0,1)[...,None]
rng=np.random.RandomState(7)
def fogtex(seed,sz):
    # periodic (tileable) smooth noise via FFT low-pass, so scrolling never shows a seam
    r=np.random.RandomState(seed); N=256; z=r.randn(N,N)
    fy=np.fft.fftfreq(N)[:,None]; fx=np.fft.fftfreq(N)[None,:]
    t=np.real(np.fft.ifft2(np.fft.fft2(z)*np.exp(-(fx**2+fy**2)/(2*(1.0/sz)**2)))).astype(np.float32)
    t=(t-t.min())/(t.max()-t.min()); return t
FOG=[fogtex(11,48),fogtex(12,32)]
def sprite(rad,blur):
    R=int(rad+blur*3+2); g=np.zeros((2*R+1,2*R+1),np.float32)
    cv2.circle(g,(R,R),int(rad),1.0,-1,cv2.LINE_AA)
    if blur>0.5: g=cv2.GaussianBlur(g,(0,0),blur)
    return g/g.max()
# bokeh in 3 depth bands: far (small, soft), mid, near (big, very defocused, fast parallax)
BOK=[]
for band,(cnt,zr,rad,bl,amp) in enumerate([(55,(900,1800),(2,4),1.0,0.55),(26,(250,800),(5,10),3,0.35),(9,(-350,-150),(28,60),14,0.16)]):
    for _ in range(cnt):
        z=rng.uniform(*zr); X=rng.uniform(-1.4,1.4)*W*(Z0+z)/F*0.55; Y=rng.uniform(-1.2,1.2)*H*(Z0+z)/F*0.55
        BOK.append(dict(p=np.array([X,Y,z]),spr=sprite(rad[0]+rng.rand()*(rad[1]-rad[0]),bl*s if band<2 else bl*s*2),
                        a=amp*rng.uniform(0.5,1),ph=rng.uniform(0,6.3),vy=rng.uniform(-30,-8)*s,warm=rng.rand()<0.35))
def add_sprite(f,spr,x,y,col,a):
    R=spr.shape[0]//2; x=int(x); y=int(y)
    x0,x1,y0,y1=max(x-R,0),min(x+R+1,W),max(y-R,0),min(y+R+1,H)
    if x0>=x1 or y0>=y1: return
    sp=spr[y0-(y-R):y1-(y-R),x0-(x-R):x1-(x-R)]
    f[y0:y1,x0:x1]+=sp[...,None]*col*a
MINT=np.array([170,240,200],np.float32); WARM=np.array([255,228,180],np.float32); IVORY=np.array([255,246,226],np.float32)
# ---------- god rays (radial blur at quarter res) ----------
q=4; qw,qh=W//q,H//q
def godrays(mask,strength,ang):
    m=cv2.resize(mask,(qw,qh)); acc=np.zeros_like(m); cx,cy=CX/q,CY/q
    for i in range(14):
        k=1+0.045*i; M=np.float32([[k,0,cx*(1-k)],[0,k,cy*(1-k)]])
        acc+=cv2.warpAffine(m,M,(qw,qh))*(1-i/14)
    # slowly turning streak pattern so the rays read as rays, not a blob
    ya,xa=np.mgrid[0:qh,0:qw].astype(np.float32); th=np.arctan2(ya-cy,xa-cx)
    pat=0.55+0.45*np.cos(th*9+ang)*np.cos(th*5-ang*0.7)
    acc=acc*pat/7.0
    return cv2.resize(cv2.GaussianBlur(acc,(0,0),2),(W,H))[...,None]*strength
# ---------- render ----------
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
                    '-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
LOCK=2.55
A_DISC=np.zeros((H,W,1),np.float32)
silh=(al>0.5).astype(np.float32)
for n_ in range(int(DUR*FPS)):
    t=n_/FPS
    # camera: dolly forward through the space, then a slow orbit on the hero hold
    CAM['dz']=900*s*(1-eout(t/3.2,3))-60*s*eio((t-LOCK)/4.4)
    CAM['yaw']=-9*(1-eout(t/3.0))+5*math.sin((t-LOCK)*0.55)*eio((t-LOCK)/1.5)
    CAM['pitch']=4*(1-eout(t/3.0))-1.5*math.sin(t*0.4)
    f=base.copy()
    (eu,ev),=project(np.array([[LS*0.435,0,0]],np.float32))[0]; RS=abs(eu-CX-CAM['dx'])
    # fog drifting at two depths (parallax)
    for i,(T,sp,amp) in enumerate(zip(FOG,(14,30),(22,14))):
        ox=int((t*sp*s+CAM['yaw']*8*s*(i+1))%T.shape[1]); oy=int((t*sp*0.4*s)%T.shape[0])
        tile=np.roll(np.roll(T,-ox,1),-oy,0); fg=cv2.resize(tile,(W,H))
        f+=fg[...,None]*np.array([30,90,60],np.float32)*amp/100
    # bokeh
    for b in BOK:
        P=b['p'].copy(); P[1]+=b['vy']*t
        (u,v),z=project(P[None])[0][0],project(P[None])[1][0]
        if z<50: continue
        a=b['a']*(0.6+0.4*math.sin(b['ph']+t*1.1))*eio(t/0.8)
        add_sprite(f,b['spr'],u,v,WARM if b['warm'] else MINT,a)
    # god rays + halo behind the seal (after the lock they bloom, then settle)
    lk=eio((t-LOCK+0.15)/0.25); burst=math.exp(-max(t-LOCK,0)/0.45)*(t>LOCK-0.1)
    # ----- disc: swings in on its edge, with thickness -----
    qd=eout((t-0.30)/1.30,3)          # disc lands flat by 1.6 s, before any emblem piece moves
    yaw=88*(1-qd); roll=-24*(1-qd); dz=1100*s*(1-qd)
    if t>0.3:
        th=int(14*s*2)+2
        shade=0.45+0.55*abs(math.cos(math.radians(yaw)))
        if yaw>2:
            sl=np.dstack([np.broadcast_to(np.array([6,70,36],np.float32),(LS,LS,3)),silh*255]).astype(np.float32)
            for k in range(th,0,-2):
                place(f,sl,(0,0,dz),yaw,0,roll,zoff=k*1.6,mul=cl((t-0.3)/0.3))
        face=L_disc.copy()
        # emblem pieces are composed IN the seal's own surface (clipped to the inner window), so they stay
        # perfectly registered to the disc in every frame, whatever the camera does
        def piece(k,t0,d,dx,dy,ang,sc0=1.0):
            if t<t0: return
            q=eout((t-t0)/d,3); cxp,cyp=EMB[k+'_c']
            M=cv2.getRotationMatrix2D((float(cxp),float(cyp)),ang*(1-q),sc0+(1-sc0)*q); M[0,2]+=dx*(1-q); M[1,2]+=dy*(1-q)
            wp=cv2.warpAffine(EMB[k],M,(LS,LS),flags=cv2.INTER_LINEAR)
            a=(wp[...,3]/255.*WIN*cl((t-t0)/0.3))[...,None]
            face[...,:3]=face[...,:3]*(1-a)+G*a
        piece('handL',1.45,0.85,-0.08*LS,0.30*LS,18)
        piece('handR',1.55,0.85, 0.08*LS,0.30*LS,-18)
        piece('cres',1.85,0.70,0,0,-110,0.7)
        piece('star',2.20,0.35,0,0,-72,0.0)
        face[...,:3]*=shade
        spec=np.exp(-((lx/LS*0.7+ly/LS*0.3)-(1.2-1.4*qd))**2/0.012)
        face[...,:3]=np.minimum(face[...,:3]+(IVORY*0.55)*spec[...,None]*(1-qd*0.6),255)
        A_DISC=place(f,face,(0,0,dz),yaw,0,roll,mul=cl((t-0.3)/0.3))
    # star ignition glint
    gl=math.exp(-((t-2.47)/0.10)**2)*0.9+math.exp(-((t-5.0)/0.10)**2)*0.6
    if gl>0.02:
        sx,sy=EMB['star_c']; (u,v),=project(np.array([[sx-c0,sy-c0,0]],np.float32))[0]
        for ang,ln in ((0,260),(90,260),(45,90),(135,90)):
            L=int(ln*s*gl); ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang))
            ov=np.zeros((H,W),np.float32); cv2.line(ov,(int(u-ca*L),int(v-sa*L)),(int(u+ca*L),int(v+sa*L)),1.0,max(1,int(2*s)),cv2.LINE_AA)
            f+=cv2.GaussianBlur(ov,(0,0),2*s)[...,None]*IVORY*gl*0.9
        add_sprite(f,sprite(10*s,8*s),u,v,IVORY,gl*0.9)
    # lock: god rays from behind + shockwave ring of light
    if t>LOCK-0.3:
        am=A_DISC[...,0]; ring_m=np.clip(am-cv2.erode(am,np.ones((9,9),np.uint8)),0,1)+am*0.25
        gr=godrays(ring_m,(0.9*burst+0.28*lk)*eio((DUR-t)/1.0),t*0.35)
        f+=gr*WARM*(1-A_DISC*0.9)
        if t>LOCK:
            R=RS+(t-LOCK)*900*s; w_=18*s+(t-LOCK)*60*s
            sw=np.exp(-((rr-R)/w_)**2)*math.exp(-(t-LOCK)/0.35)
            f+=sw[...,None]*IVORY*0.40
        f+=IVORY*0.07*math.exp(-max(t-LOCK,0)/0.12)*(t>LOCK)*np.exp(-(rr/(LS*0.7))**2)[...,None]
    # hero hold: soft warm sweep across the whole seal
    qs2=(t-3.5)/1.1
    if 0<qs2<1:
        pos=-0.4+1.8*eio(qs2); d=((xx-CX)/LS*0.65+(yy-CY)/LS*0.35)-pos+0.5
        band=np.exp(-(d/0.06)**2)*math.sin(math.pi*qs2)*A_DISC[...,0]
        f+=band[...,None]*IVORY*0.35
    # bloom, vignette, grain-free; fade in/out
    hi=np.clip(f-248,0,None); f+=cv2.GaussianBlur(hi,(0,0),18*s)*0.35
    vig=np.clip(1-(rr/(0.95*H))**2.0,0.25,1)[...,None]
    k=eio((DUR-t)/1.1)   # no fade from black: the outro dissolves in over the frozen last shot
    p.stdin.write(np.clip(f*vig*k,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(OUT)
