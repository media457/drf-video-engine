# render.py (Zad Al-Bait): D.R.F engine (Bisan/Khalid core) + freeze/stop-motion time maps, silhouette light reveal,
# freeze cut-out, split x3, grid multiply, whip / spin / zoom-through transitions, kinetic labels + counter.
import sys,os,math,subprocess,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hebblur import heb_blur
from look import grade,lerp_look,shot_stats,LOOK,W,H
from prep import prep,key_of,retime_of,DW,DH
from PIL import Image,ImageDraw,ImageFont
FPS=30; SCL=W/1080
def cl(x,a=0.0,b=1.0): return min(max(x,a),b)
def eio(x): x=cl(x); return 0.5-0.5*math.cos(math.pi*x)
def eo(x,p=3): x=cl(x); return 1-(1-x)**p
def eback(x,c=1.7): x=cl(x); return 1+(c+1)*(x-1)**3+c*(x-1)**2
def ss(x): x=cl(x); return x*x*(3-2*x)
def interp_keys(keys,u):
    if u<=keys[0][0]: return keys[0][1]
    for (u0,v0),(u1,v1) in zip(keys,keys[1:]):
        if u<=u1: return v0+(v1-v0)*eio((u-u0)/max(u1-u0,1e-6))
    return keys[-1][1]
def lin_keys(keys,t,step=False):
    if t<=keys[0][0]: return keys[0][1]
    for (u0,v0),(u1,v1) in zip(keys,keys[1:]):
        if t<u1: return v0 if step else v0+(v1-v0)*(t-u0)/max(u1-u0,1e-6)
    return keys[-1][1]
def pchip(keys,u):
    x=np.array([k for k,_ in keys],float); y=np.array([v for _,v in keys],float)
    h=np.diff(x); d=np.diff(y)/h; n=len(x); m=np.zeros(n)
    m[0]=d[0]; m[-1]=d[-1]
    for i in range(1,n-1):
        if d[i-1]*d[i]<=0: m[i]=0
        else:
            w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    i=int(np.clip(np.searchsorted(x,u)-1,0,n-2)); t=(u-x[i])/h[i]
    h00=2*t**3-3*t**2+1; h10=t**3-2*t**2+t; h01=-2*t**3+3*t**2; h11=t**3-t**2
    return h00*y[i]+h10*h[i]*m[i]+h01*y[i+1]+h11*h[i]*m[i+1]
class Reader:
    def __init__(s,path):
        s.path=path; s.n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v:0','-show_entries','stream=nb_read_packets','-of','csv=p=0',path],capture_output=True,text=True).stdout.strip())
        r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate','-of','csv=p=0',path],capture_output=True,text=True).stdout.strip().split(',')[0]
        a_,b_=r.split('/'); s.fps=float(a_)/float(b_)
        s.p=None; s.pos=-1; s.cache={}
    def _open(s,start):
        if s.p: s.p.kill()
        s.p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',f'{max(start-0.5,0)/s.fps:.4f}','-i',s.path,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=DW*DH*3*2)
        s.pos=start-1
    def get(s,i):
        i=int(cl(i,0,s.n-1))
        if i in s.cache: return s.cache[i]
        if s.p is None or i<=s.pos-24 or i>s.pos+90: s._open(i)
        while s.pos<i:
            b=s.p.stdout.read(DW*DH*3)
            if len(b)<DW*DH*3:
                return s.cache.get(s.pos) if s.pos in s.cache else np.zeros((DH,DW,3),np.uint8)
            s.pos+=1; s.cache[s.pos]=np.frombuffer(b,np.uint8).reshape(DH,DW,3)
            for k in [k for k in s.cache if k<s.pos-24]: del s.cache[k]
        return s.cache[i]
    def close(s):
        if s.p: s.p.kill(); s.p=None
        s.cache={}
def camera(img,z,fx,fy,yaw,pitch,roll,dx=0,dy=0):
    f=1.15*DW; cx,cy=DW/2,DH/2
    K=np.array([[f,0,cx],[0,f,cy],[0,0,1.]])
    ry,rx,rz=np.radians([yaw,pitch,roll])
    Ry=np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]])
    Rx=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]])
    Rz=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]])
    Hm=K@(Rz@Ry@Rx)@np.linalg.inv(K)
    s=z*W/DW; half_x=W/2/s; half_y=H/2/s
    px=cl(fx*DW,half_x,DW-half_x); py=cl(fy*DH,half_y,DH-half_y)
    S=np.array([[s,0,W/2-s*px+dx],[0,s,H/2-s*py+dy],[0,0,1.]])
    return cv2.warpPerspective(img,S@Hm,(W,H),flags=cv2.INTER_CUBIC if z<1.6 else cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
# ---------- person masks (local rembg, cached on disk) ----------
_SESS=None
MDIR='/home/user/zad/masks'+('_lite' if W<1000 else ''); os.makedirs(MDIR,exist_ok=True)
def person_mask(img,tag):
    global _SESS
    fn=f'{MDIR}/{tag}.png'
    if os.path.exists(fn): return cv2.imread(fn,0).astype(np.float32)/255
    from rembg import remove,new_session
    if _SESS is None: _SESS=new_session('u2net_human_seg')
    m=np.array(remove(Image.fromarray(img.astype(np.uint8)),session=_SESS,only_mask=True))
    cv2.imwrite(fn,m); return m.astype(np.float32)/255
def zoom_about(img,s,cx=None,cy=None):
    cx=W/2 if cx is None else cx; cy=H/2 if cy is None else cy
    M=np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]])
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def radial_blur(img,amt,n=10):
    if amt<0.004: return img
    acc=img.copy()
    for k in range(1,n): acc+=zoom_about(img,1+amt*k/n)
    return acc/n
def dir_blur(img,px):
    k=int(abs(px))
    if k<3: return img
    ker=np.ones((1,k),np.float32)/k
    return cv2.filter2D(img,-1,ker,borderType=cv2.BORDER_REFLECT)
class Shot:
    def __init__(s,d): s.d=d; s.R=None; s.subs=None
    def load(s):
        d=s.d
        if 'split' in d:
            s.subs=[]
            for sd in d['split']:
                x=dict(sd); x.setdefault('dur',d['dur']); x.setdefault('look',d.get('look','warm')); sh=Shot(x); sh.load(); s.subs.append(sh)
            s.R=True; return
        p=prep(key_of(d),d['clip'],d['a'],d['b'],tl=d.get('tl',1),stab=d.get('stab',False),retime=retime_of(d),mfps=d.get('mfps',120))
        s.R=Reader(p)
        smp=[cv2.resize(s.R.get(int(s.R.n*k)),(270,480)) for k in (0.2,0.5,0.8)]
        s.R.close(); s.corr,s.gain=shot_stats(smp)
        s.gain*=d.get('gain',1.0)
    def close(s):
        if s.subs:
            for x in s.subs: x.close()
        elif s.R not in (None,True): s.R.close()
        s.R=None; s.subs=None
    def src_index(s,t):
        d=s.d; u=cl(t/d['dur'])
        if d.get('tmap'):
            return int(round(lin_keys(d['tmap'],t,d.get('step',False))*FPS)),False
        if d.get('ramp'):
            return int(round(cl(pchip(d['ramp'],u))*(d['b']-d['a'])*d.get('mfps',120))),True
        return int(t*FPS+1e-6),False
    def frame(s,t,i):
        d=s.d; u=cl(t/d['dur'])
        if s.subs: return s.split_frame(t,i)
        fi,_=s.src_index(t); fi=min(fi,s.R.n-1)
        img=s.R.get(fi)
        if d.get('heb'): img=heb_blur(img,SCL)
        if d.get('ramp'):   # 180-degree shutter from the 120 fps master: real motion blur where the ramp runs fast
            fn,_=s.src_index(min(t+1/FPS,d['dur'])); k=int(abs(fn-fi)*0.5)//2
            if k>=1:
                acc=img.astype(np.float32); c=1
                for j in range(1,k+1):
                    for q in (fi-j,fi+j):
                        if 0<=q<s.R.n: acc+=s.R.get(q).astype(np.float32); c+=1
                img=(acc/c).astype(np.uint8)
        z=interp_keys(d.get('z',[(0,1.02),(1,1.07)]),u)
        fx=interp_keys(d.get('fx',[(0,0.5)]),u); fy=interp_keys(d.get('fy',[(0,0.5)]),u)
        yaw=interp_keys(d.get('yaw',[(0,0)]),u); pitch=interp_keys(d.get('pitch',[(0,0)]),u); roll=interp_keys(d.get('roll',[(0,0)]),u)
        dx=dy=0
        if 'jolt' in d:
            tj=t-d['jolt']
            if tj>=0:
                A=d.get('jamp',10)*SCL*2*math.exp(-tj/0.18)
                dx+=A*math.sin(tj*61); dy+=A*math.sin(tj*73+1.3)
        if d.get('para'):   # 2.5D parallax: person cut out locally (rembg), background inpainted, layers move at different depths
            pk=d['para']; m=person_mask(img,f"{key_of(d)}_p_{fi}")
            m=np.clip(cv2.GaussianBlur(m,(0,0),1.6)*1.25-0.12,0,1)
            pm=getattr(s,'pm',None)
            if pm is not None and pm.shape==m.shape: m=0.55*m+0.45*pm     # temporal smoothing: no edge flicker
            s.pm=m
            hole=(cv2.dilate((m>0.1).astype(np.uint8),np.ones((21,21),np.uint8))*255)
            sm=cv2.resize(img,(DW//2,DH//2)); hs=cv2.resize(hole,(DW//2,DH//2),interpolation=cv2.INTER_NEAREST)
            bgi=cv2.resize(cv2.inpaint(sm,hs,6,cv2.INPAINT_TELEA),(DW,DH))
            bg=np.where(hole[...,None]>0,bgi,img)
            bz=interp_keys(pk.get('bz',[(0,1.0),(1,0.94)]),u); fz=interp_keys(pk.get('fz',[(0,1.0),(1,1.06)]),u)
            bdx=interp_keys(pk.get('bdx',[(0,0)]),u)*W; bb=interp_keys(pk.get('blur',[(0,0.0),(1,2.5)]),u)
            B=camera(bg,z*bz,fx,fy,yaw*1.6,pitch,roll,dx+bdx,dy)
            if bb>0.3: B=cv2.GaussianBlur(B,(0,0),bb*SCL*2)
            Fg=camera(img,z*fz,fx,fy,yaw,pitch,roll,dx,dy)
            Mk=camera((m*255).astype(np.uint8),z*fz,fx,fy,yaw,pitch,roll,dx,dy).astype(np.float32)[...,None]/255
            out=(B*(1-Mk)+Fg*Mk).astype(np.uint8)
        else: out=camera(img,z,fx,fy,yaw,pitch,roll,dx,dy)
        lk=d.get('look','mid')
        L=lerp_look(*lk,u) if isinstance(lk,(list,tuple)) else lk
        bloom=interp_keys(d.get('bloom',[(0,0)]),u)
        fr=grade(out,L,s.corr,s.gain,i,bloom=bloom)
        if d.get('desat'):
            a=interp_keys(d['desat'],u); g=fr.mean(2,keepdims=True); fr=fr*(1-a)+g*a
        if d.get('reveal'):   # silhouette light reveal (reference: glowing figure out of haze)
            rd=d['reveal'].get('dur',0.9); q=t/rd
            if q<1:
                m=person_mask(out,f"{key_of(d)}_{fi}_{int(z*100)}_{int(fy*100)}")
                m=cv2.GaussianBlur(m,(0,0),1.2*SCL*2)
                rm=getattr(s,'rm',None)
                if rm is not None and rm.shape==m.shape: m=0.7*m+0.3*rm
                s.rm=m
                col=np.array(d['reveal'].get('col',(255,214,160)),np.float32)
                glow=m*(1-ss(q/0.85))
                haze=cv2.GaussianBlur(fr,(0,0),max(0.5,(1-ss(q))*14*SCL*2))
                base=haze*(0.28+0.72*ss(q/0.9))+(1-ss(q))*np.array([60,62,70],np.float32)*0.35
                fr=base*(1-glow[...,None])+col*glow[...,None]*1.05
                b=cv2.GaussianBlur(glow,(0,0),26*SCL*2)
                fr=fr+col*(b*0.9)[...,None]
        if d.get('cutout'):   # freeze + paper cut-out pop
            c0,c1=d['cutout']
            if c0<=t<c1:
                k=ss((t-c0)/0.10)*(1-ss((t-c1+0.12)/0.12))
                m=person_mask(out,f"{key_of(d)}_cut_{fi}")
                m=np.clip(cv2.GaussianBlur(m,(0,0),1.0)*1.3-0.15,0,1)
                kk=max(3,int(9*SCL*2)|1)
                ring=np.clip(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kk,kk)))-m,0,1)
                sh=cv2.GaussianBlur(np.roll(np.roll(cv2.dilate(m,np.ones((kk,kk),np.uint8)),int(10*SCL*2),0),int(6*SCL*2),1),(0,0),8*SCL*2)
                g=fr.mean(2,keepdims=True)
                bg=(fr*0.25+g*0.75)*0.55+np.array([16,27,56],np.float32)*0.25
                bg=bg*(1-0.55*sh[...,None])
                pop=fr*(1+0.06*k)
                comp=bg*(1-m[...,None])+pop*m[...,None]
                comp=comp*(1-ring[...,None])+255*ring[...,None]
                fr=fr*(1-k)+comp*k
        return fr
    def split_frame(s,t,i):
        d=s.d; fr=np.zeros((H,W,3),np.float32)+np.array([10,16,34],np.float32)
        bh=H//3; gap=int(6*SCL*2)
        for j,sh in enumerate(s.subs):
            img=sh.frame(t,i)
            fy=sh.d.get('band',0.5); y0=int(cl(fy*H-bh/2,0,H-bh))
            band=img[y0:y0+bh-gap]
            e=eo((t-j*0.16)/0.45,4)
            ox=int((1-e)*W*(1 if j%2==0 else -1))
            ex=ss((t-(d['dur']-0.35+j*0.05))/0.3)
            ox+=int(ex*W*(-1 if j%2==0 else 1))
            yb=j*bh+gap//2
            xs0,xs1=max(0,ox),min(W,W+ox)
            if xs1>xs0: fr[yb:yb+band.shape[0],xs0:xs1]=band[:,xs0-ox:xs1-ox]
        return fr
# ---------- transitions ----------
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
DIAG=((xx/W)*0.45+(1-yy/H)*0.55)
def light_wipe(A,B,q):
    pos=-0.25+1.5*eio(q); d=DIAG-pos
    m=np.clip(0.5-d/0.10,0,1)[...,None]
    band=np.exp(-(d/0.09)**2)[...,None]*math.sin(math.pi*cl(q))
    out=A*(1-m)+B*m
    glow=cv2.GaussianBlur(band,(0,0),40*SCL)
    if glow.ndim==2: glow=glow[...,None]
    return out+np.array([255,196,130],np.float32)*(band*0.55+glow*0.45)+30*math.sin(math.pi*cl(q))
def whip(A,B,q,dirn=1):
    e=eio(q); off=e*W*dirn
    blur=math.sin(math.pi*q)*W*0.22
    a=np.roll(A,int(-off),1); b=np.roll(B,int(W*dirn-off),1)
    m=(xx<W-off) if dirn>0 else (xx>=-off)
    out=np.where(m[...,None],a,b)
    return dir_blur(out,blur)
def spin(A,B,q):
    ang=(eio(q)*180-180) if q>=0.5 else eio(q)*180
    src=A if q<0.5 else B
    a=ang if q<0.5 else ang
    M=cv2.getRotationMatrix2D((W/2,H/2),a,1+0.25*math.sin(math.pi*q))
    r=cv2.warpAffine(src,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    amt=math.sin(math.pi*q)
    if amt>0.05:   # rotational blur: average small rotations
        acc=r.copy()
        for k in range(1,12):
            M=cv2.getRotationMatrix2D((W/2,H/2),a-k*1.8*amt,1+0.25*math.sin(math.pi*q)); acc+=cv2.warpAffine(src,M,(W,H),borderMode=cv2.BORDER_REFLECT)
        r=acc/12
    return r
def zoomthru(A,B,q):
    if q<0.5:
        e=eio(q*2); return radial_blur(zoom_about(A,1+2.2*e**2),0.35*e)*(1+0.4*e)
    e=eio((q-0.5)*2); return radial_blur(zoom_about(B,1.6-0.6*e),0.30*(1-e))*(1.4-0.4*e)
# ---------- graphics ----------
THM='/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf'; THMB=THM.replace('Bold','Black')
CAIRO='/home/user/fonts_cairo/Cairo.ttf'
_FC={}
def F(path,size,var=None):
    k=(path,size,var)
    if k not in _FC:
        f=ImageFont.truetype(path,max(8,int(size*SCL)),layout_engine=ImageFont.Layout.RAQM)
        if var: f.set_variation_by_name(var)
        _FC[k]=f
    return _FC[k]
def text_layer(txt,font,track=0,direction=None):
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    if track:
        ws=[d.textlength(c,font=font) for c in txt]; tw=int(sum(ws)+track*SCL*(len(txt)-1))+8
    else: tw=int(d.textlength(txt,font=font,direction=direction))+8
    h=int(font.size*1.6); im=Image.new('L',(tw+int(40*SCL),h),0); dr=ImageDraw.Draw(im)
    x=int(20*SCL)
    if track:
        for c,w_ in zip(txt,ws): dr.text((x,int(font.size*1.2)),c,font=font,fill=255,anchor='ls'); x+=w_+track*SCL
    else: dr.text((x,int(font.size*1.2)),txt,font=font,fill=255,anchor='ls',direction=direction)
    return np.array(im,np.float32)/255
def paste(fr,m,col,cx,cy,alpha=1.0,scale=1.0,shadow=True,glow=None):
    if scale!=1.0: m=cv2.resize(m,(max(2,int(m.shape[1]*scale)),max(2,int(m.shape[0]*scale))),interpolation=cv2.INTER_CUBIC)
    h,w=m.shape; x=int(cx-w/2); y=int(cy-h/2)
    x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return fr
    mm=m[y0-y:y1-y,x0-x:x1-x]*alpha
    if shadow:
        big=np.zeros((H,W),np.float32); big[y0:y1,x0:x1]=mm
        sh=cv2.GaussianBlur(big,(0,0),10*SCL*2); fr*=(1-0.55*sh)[...,None]
    if glow is not None:
        big=np.zeros((H,W),np.float32); big[y0:y1,x0:x1]=mm
        fr+=np.asarray(glow,np.float32)*(cv2.GaussianBlur(big,(0,0),18*SCL*2)*0.6)[...,None]
    fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-mm[...,None])+np.asarray(col,np.float32)*mm[...,None]
    return fr
def grid(fr,n):
    """n x n wall of the same frame (n float allowed between integer stages via scale)"""
    ni=max(1,int(round(n)))
    if ni==1: return fr
    tw,th=W//ni,H//ni
    t=cv2.resize(fr,(tw,th),interpolation=cv2.INTER_AREA)
    g=np.tile(t,(ni,ni,1)); g=cv2.resize(g,(W,H)) if g.shape[:2]!=(H,W) else g
    lw=max(1,int(3*SCL*2/ni**0.4))
    for k in range(1,ni):
        g[k*th-lw//2:k*th+lw//2+1,:]=g[k*th-lw//2:k*th+lw//2+1,:]*0.2
        g[:,k*tw-lw//2:k*tw+lw//2+1]=g[:,k*tw-lw//2:k*tw+lw//2+1]*0.2
    return g
_POOL=None
def face_grid(base,n,fno,A):
    global _POOL
    if _POOL is None:
        import glob
        fs=sorted(glob.glob('/home/user/zad/pool_lite/*.npy'),key=lambda x:int(os.path.basename(x)[:-4])); _POOL=[np.load(f) for f in fs]
    tw,th=W//n,H//n; g=np.zeros((th*n,tw*n,3),np.float32)
    for r in range(n):
        for c in range(n):
            if r==0 and c==0: t=cv2.resize(base,(tw,th),interpolation=cv2.INTER_AREA)
            else:
                P=_POOL[A[r][c]%len(_POOL)]; k=(fno+(r*10+c)*7)%(2*len(P)-2); k=k if k<len(P) else 2*len(P)-2-k
                t=cv2.resize(P[k],(tw,th),interpolation=cv2.INTER_AREA).astype(np.float32)
            g[r*th:(r+1)*th,c*tw:(c+1)*tw]=t
    g=cv2.resize(g,(W,H)) if g.shape[:2]!=(H,W) else g
    lw=max(1,int(4*SCL*2/n**0.5))
    for k in range(1,n):
        g[k*H//n-lw//2:k*H//n+lw//2+1,:]*=0.15; g[:,k*W//n-lw//2:k*W//n+lw//2+1]*=0.15
    return g
def render(timeline,overlay,out,t0=0,t1=None,crf=14):
    T=max(s['start']+s['dur'] for s in timeline) if t1 is None else t1
    for a_,b_ in zip(timeline,timeline[1:]): a_['tout']=b_.get('tin',{}).get('dur',0)
    shots=[Shot(d) for d in timeline]
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','fast','-crf',str(crf),'-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    n0=int(round(t0*FPS)); n1=int(round(T*FPS))
    for n in range(n0,n1):
        t=n/FPS
        act=[sh for sh in shots if sh.d['start']-sh.d.get('tin',{}).get('dur',0)/2-1e-6<=t<sh.d['start']+sh.d['dur']+sh.d.get('tout',0)/2]
        for sh in shots:
            if sh not in act and sh.R is not None: sh.close()
        layers=[]
        for sh in act:
            if sh.R is None: sh.load()
            lt=t-sh.d['start']; td=sh.d.get('tin',{}).get('dur',0)
            a=1.0
            if td>0 and lt<td/2: a=cl((lt+td/2)/td)
            layers.append((sh,sh.frame(cl(lt,0,sh.d['dur']-1/FPS),n),a))
        if not layers: frame=np.zeros((H,W,3),np.float32)
        else:
            frame=layers[0][1]
            for sh,img,a in layers[1:]:
                typ=sh.d.get('tin',{}).get('type','cut')
                if typ=='dissolve': frame=frame*(1-a)+img*a
                elif typ=='dip': k=1-abs(a*2-1); frame=(frame if a<0.5 else img)*(1-k)
                elif typ=='light': frame=light_wipe(frame,img,a)
                elif typ=='whip': frame=whip(frame,img,a,sh.d['tin'].get('dir',1))
                elif typ=='spin': frame=spin(frame,img,a)
                elif typ=='zoom': frame=zoomthru(frame,img,a)
                else: frame=img if a>=0.5 else frame
        for d in timeline:
            if d.get('fade_in') and d['start']<=t<d['start']+d['fade_in']: frame=frame*eio((t-d['start'])/d['fade_in'])
            if d.get('fade_out') and d['start']+d['dur']-d['fade_out']<=t<d['start']+d['dur']: frame=frame*eio((d['start']+d['dur']-t)/d['fade_out'])
        frame=overlay(frame,t)
        p.stdin.write(np.clip(frame,0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    for sh in shots: sh.close()
if __name__=='__main__':
    from timeline import S,overlay
    t0,t1,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
    render(S,overlay,out,t0,t1)
