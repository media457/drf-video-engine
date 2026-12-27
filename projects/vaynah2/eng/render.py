# render.py (Vaynah 1080x1920; Bisan quality grade, new Vaynah transitions): timeline -> graded, camera-moved, transitioned frames
import sys,os,math,subprocess,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from look import grade,lerp_look,shot_stats,LOOK,W,H
from prep import prep_d,key_of,retime_of,DW,DH
FPS=60
def cl(x,a=0.0,b=1.0): return min(max(x,a),b)
def eio(x): x=cl(x); return 0.5-0.5*math.cos(math.pi*x)
def interp_keys(keys,u):
    if u<=keys[0][0]: return keys[0][1]
    for (u0,v0),(u1,v1) in zip(keys,keys[1:]):
        if u<=u1: return v0+(v1-v0)*eio((u-u0)/max(u1-u0,1e-6))
    return keys[-1][1]
def pchip(keys,u):
    """monotone cubic through (u,v) keys: smooth speed changes for ramps"""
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
        s.p=None; s.pos=-1; s.cache={}
    def _open(s,start):
        if s.p: s.p.kill()
        s.p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',f'{start/FPS:.4f}','-i',s.path,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=DW*DH*3*2)
        s.pos=start-1
    def get(s,i):
        i=int(cl(i,0,s.n-1))
        if i in s.cache: return s.cache[i]
        if s.p is None or i<=s.pos-3 or i>s.pos+60: s._open(i)
        while s.pos<i:
            b=s.p.stdout.read(DW*DH*3)
            if len(b)<DW*DH*3:   # EOF: hold last frame
                return s.cache.get(s.pos) if s.pos in s.cache else np.zeros((DH,DW,3),np.uint8)
            s.pos+=1; s.cache[s.pos]=np.frombuffer(b,np.uint8).reshape(DH,DW,3)
            for k in [k for k in s.cache if k<s.pos-4]: del s.cache[k]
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
    s=z*W/DW
    half_x=W/2/s; half_y=H/2/s
    px=cl(fx*DW,half_x,DW-half_x); py=cl(fy*DH,half_y,DH-half_y)
    S=np.array([[s,0,W/2-s*px+dx],[0,s,H/2-s*py+dy],[0,0,1.]])
    return cv2.warpPerspective(img,S@Hm,(W,H),flags=cv2.INTER_CUBIC if z<1.6 else cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
class Shot:
    def __init__(s,d): s.d=d; s.R=None
    def load(s):
        d=s.d; p=prep_d(d)
        s.R=Reader(p)
        smp=[cv2.resize(s.R.get(int(s.R.n*k)),(270,480)) for k in (0.2,0.5,0.8)]
        s.R.close(); s.corr,s.gain=shot_stats(smp)
        s.gain*=d.get('gain',1.0)
    def frame(s,t,i):
        d=s.d; u=cl(t/d['dur'])
        if d.get('step'): t=math.floor(t*d['step']+1e-6)/d['step']   # stop-motion: held frames
        if d.get('hold'): t=min(t,d['dur']-d['hold']-1.0/FPS)        # freeze on the last real frame
        ramp=d.get('ramp')
        if ramp:   # 120 fps optical-flow master: position by absolute source time
            fi=cl(pchip(ramp,u))*(d['b']-d['a'])*120
        else:      # prep is already retimed to the output rate: strict 1:1 frame mapping
            fi=t*FPS
        fi=min(fi,s.R.n-1); k=int(fi); w=fi-k
        blend=False   # all retiming is done with optical flow in prep -> always take the nearest frame
        if not blend: img=s.R.get(int(round(fi)) if ramp else int(fi+1e-6))
        else:
            a=s.R.get(k)
            img=a if w<0.08 or w>0.92 or k+1>=s.R.n else cv2.addWeighted(a,1-w,s.R.get(k+1),w,0)
            if w>0.92 and k+1<s.R.n: img=s.R.get(k+1)
        if d['clip']=='TAS':
            import tasfx; img=tasfx.apply(img,d['a']+fi/FPS)
        z=interp_keys(d.get('z',[(0,1.04),(1,1.08)]),u)
        fx=interp_keys(d.get('fx',[(0,0.5)]),u); fy=interp_keys(d.get('fy',[(0,0.5)]),u)
        yaw=interp_keys(d.get('yaw',[(0,0)]),u); pitch=interp_keys(d.get('pitch',[(0,0)]),u); roll=interp_keys(d.get('roll',[(0,0)]),u)
        dx=dy=0; fl=0.0; xs=0.0
        if 'shake' in d:            # explosion: decaying multi-sine shake + flash
            tt=t; A=26*math.exp(-tt/0.55)+3*math.exp(-tt/2.5)
            dx=A*(math.sin(tt*47)*0.6+math.sin(tt*83+1)*0.4); dy=A*(math.sin(tt*59+2)*0.6+math.sin(tt*97)*0.4)
            roll+=0.9*math.exp(-tt/0.5)*math.sin(tt*41); fl=0.55*math.exp(-tt/0.10)
            xs=1.0 if z>1.5 else 0.0
        out=camera(img,z,fx,fy,yaw,pitch,roll,dx,dy)
        if xs>0:   # extra detail recovery on the digital zoom
            bl=cv2.GaussianBlur(out,(0,0),2.2); out=cv2.addWeighted(out,1.7,bl,-0.7,0)
        lk=d.get('look','mid')
        L=lerp_look(*lk,u) if isinstance(lk,(list,tuple)) else lk
        bloom=interp_keys(d.get('bloom',[(0,0)]),u)
        fr=out.astype(np.float32) if d.get('raw') else grade(out,L,s.corr,s.gain,i,bloom=bloom)
        if fl>0.003: fr=fr+255*fl*np.array([1.0,0.93,0.82],np.float32)
        return fr
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
DIAG=((xx/W)*0.45+(1-yy/H)*0.55)          # 0 bottom-left .. 1 top-right
def light_wipe(A,B,q):
    """warm light band sweeps bottom-left -> top-right; B revealed behind it"""
    pos=-0.25+1.5*eio(q); d=DIAG-pos
    m=np.clip(0.5-d/0.10,0,1)[...,None]          # revealed side
    band=np.exp(-(d/0.09)**2)[...,None]*math.sin(math.pi*cl(q))
    out=A*(1-m)+B*m
    glow=cv2.GaussianBlur(band,(0,0),40)
    if glow.ndim==2: glow=glow[...,None]
    return out+np.array([255,196,130],np.float32)*(band*0.55+glow*0.45)+30*math.sin(math.pi*cl(q))
def _zoomc(img,s):
    if abs(s-1)<1e-3: return img
    M=np.array([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]],np.float32)
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def whip(A,B,q,dirx=1):
    """fast horizontal whip-pan: both frames travel with directional motion blur"""
    e=eio(q); k=int(4+170*math.sin(math.pi*cl(q)))
    ker=np.zeros((1,k),np.float32); ker[0,:]=1/k
    sh=e*W*dirx
    MA=np.float32([[1,0,-sh],[0,1,0]]); MB=np.float32([[1,0,W*dirx-sh],[0,1,0]])
    a=cv2.warpAffine(A,MA,(W,H),borderMode=cv2.BORDER_REFLECT); b=cv2.warpAffine(B,MB,(W,H),borderMode=cv2.BORDER_REFLECT)
    m=np.clip((np.arange(W,dtype=np.float32)[None,:,None]-(W-sh if dirx>0 else -sh))/1.0,0,1) if dirx>0 else None
    out=np.where((np.arange(W)[None,:,None]>=W-sh),b,a) if dirx>0 else np.where((np.arange(W)[None,:,None]<-sh),b,a)
    return cv2.filter2D(out.astype(np.float32),-1,ker,borderType=cv2.BORDER_REFLECT)
def zoom_through(A,B,q):
    """push through A into B with a radial streak blur"""
    e=eio(q); s=math.sin(math.pi*cl(q))
    if q<0.5: base=A; sc=1+0.9*eio(q*2)
    else: base=B; sc=1.45-0.45*eio((q-0.5)*2)
    acc=np.zeros_like(base,np.float32); n=5
    for j in range(n): acc+=_zoomc(base,sc*(1+0.045*s*j))
    out=acc/n
    if 0.42<q<0.58: out=out*(1-0.2*(1-abs(q-0.5)/0.08))
    return out
def defocus(A,B,q):
    s=math.sin(math.pi*cl(q)); sig=0.5+26*s
    a=cv2.GaussianBlur(A,(0,0),sig); b=cv2.GaussianBlur(B,(0,0),sig); e=eio(q)
    return a*(1-e)+b*e
def light_leak(A,B,q,seed=0):
    """film light leak: warm organic blobs bloom over the cut, A dissolves to B under the light"""
    s_=math.sin(math.pi*cl(q)); e=eio(q)
    rng=np.random.RandomState(seed)
    cx=[rng.uniform(0.1,0.9) for _ in range(3)]; cy=[rng.uniform(0.1,0.9) for _ in range(3)]
    L=np.zeros((H,W),np.float32)
    for j in range(3):
        px=(cx[j]+0.18*(q-0.5)*(1 if j%2 else -1))*W; py=(cy[j]+0.12*(q-0.5))*H
        r=(0.35+0.15*j)*W
        L+=np.exp(-(((xx-px)**2+(yy-py)**2)/(2*r*r)))*(0.9-0.2*j)
    L=np.clip(L,0,1.4)[...,None]*s_
    base=A*(1-e)+B*e
    col=np.array([255,150,70],np.float32)   # amber
    out=base*(1+0.55*L)+col*0.62*L+30*s_*L
    return out
def subject_first(A,B,q,matte):
    """DRF main transition: the subject (cut out with her matte) lands first over the old shot with a small hit,
    then her own place opens around her from the centre."""
    m=matte.astype(np.float32)[...,None]/255
    if q<0.5:
        u=q/0.5; e=1-(1-u)**3
        dy=(1-e)*H*0.42; sc=0.86+0.14*e
        M=np.float32([[sc,0,W/2*(1-sc)],[0,sc,H*0.62*(1-sc)+dy]])
        Bs=cv2.warpAffine(B,M,(W,H),borderMode=cv2.BORDER_CONSTANT); ms=cv2.warpAffine(m,M,(W,H),borderMode=cv2.BORDER_CONSTANT)[...,None]
        ms=cv2.GaussianBlur(ms,(0,0),0.8)[...,None] if ms.ndim==2 else ms
        sh=cv2.GaussianBlur(ms[...,0],(0,0),18)[...,None]*0.45*e
        base=A*(1-0.25*e)*(1-sh)
        return base*(1-ms)+Bs*ms
    u=(q-0.5)/0.5; e=1-(1-u)**3
    A2=A*0.75
    ys,xs=np.nonzero(matte>128); cy=ys.mean() if len(ys) else H/2; cx=xs.mean() if len(xs) else W/2
    r=e*math.hypot(W,H)
    d=np.sqrt((xx-cx)**2+(yy-cy)**2)
    rev=np.clip((r-d)/60,0,1)[...,None]
    out=A2*(1-rev)+B*rev
    out=out*(1-m)+B*m
    k=math.exp(-u*7)*10                      # landing hit: short decaying shake
    if k>0.5:
        M=np.float32([[1,0,k*math.sin(u*90)],[0,1,k*math.cos(u*70)]]); out=cv2.warpAffine(out,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    return out
def render(timeline,out,t0=0,t1=None,crf=12):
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
            if sh not in act and sh.R is not None: sh.R.close(); sh.R=None
        layers=[]
        for sh in act:
            if sh.R is None: sh.load()
            lt=t-sh.d['start']; td=sh.d.get('tin',{}).get('dur',0)
            a=1.0
            if td>0 and lt<td/2: a=cl((lt+td/2)/td)
            layers.append((sh,sh.frame(cl(lt,0,sh.d['dur']),n),a))
        if not layers: frame=np.zeros((H,W,3),np.float32)
        else:
            frame=layers[0][1]
            for sh,img,a in layers[1:]:
                typ=sh.d.get('tin',{}).get('type','cut')
                if typ=='dissolve': frame=frame*(1-a)+img*a
                elif typ=='dip': k=1-abs(a*2-1); frame=(frame if a<0.5 else img)*(1-k)
                elif typ=='whip': frame=whip(frame,img,a,sh.d['tin'].get('dir',1))
                elif typ=='zoom': frame=zoom_through(frame,img,a)
                elif typ=='blur': frame=defocus(frame,img,a)
                elif typ=='subj':
                    import tasfx
                    if tasfx._m is None: tasfx._m=tasfx._M(W,H)
                    mt=tasfx._m.get(max(int(round((sh.d['a']-tasfx.M0)*tasfx.MF)),0))
                    frame=subject_first(frame,img,a,mt) if mt is not None else (img if a>=0.5 else frame)
                elif typ=='leak': frame=light_leak(frame,img,a,seed=int(sh.d['start']*10)%97)
                else: frame=img if a>=0.5 else frame
        for d in timeline:
            if d.get('fade_in') and d['start']<=t<d['start']+d['fade_in']: frame=frame*eio((t-d['start'])/d['fade_in'])
            if d.get('fade_out') and d['start']+d['dur']-d['fade_out']<=t<d['start']+d['dur']: frame=frame*eio((d['start']+d['dur']-t)/d['fade_out'])
        p.stdin.write(np.clip(frame,0,255).astype(np.uint8).tobytes())
        if n%30==0: print(f'{t:.1f}',flush=True)
    p.stdin.close(); p.wait()
    for sh in shots:
        if sh.R: sh.R.close()
if __name__=='__main__':
    from timeline import S
    t0,t1,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
    render(S,out,t0,t1)
