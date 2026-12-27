# prep.py (Vaynah; quality pipeline from Bisan): per-shot 1080x1920 near-lossless intermediates: trim, temporal denoise, time-lapse, stabilisation
import subprocess,os,glob,sys,json
ROOT=os.environ.get('VAY_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001/فاينا')
WH=ROOT+' نورواي/بركس'
ML=os.path.dirname(ROOT)+'/ملحق فاينا'
FILES={}
for x in sorted(glob.glob(ROOT+'/**/*.*',recursive=True))+sorted(glob.glob(ML+'/**/*.*',recursive=True))+sorted(glob.glob(WH+'/**/*.*',recursive=True)): FILES.setdefault(os.path.basename(x).rsplit('.',1)[0],x)
FILES['REVEAL']='/home/user/vay3/src/REVEAL60.mp4'
FILES['KITS']='/home/user/vay3/src/KITS60.mp4'
FILES['TAS']=ROOT+'/كلمة تسنيم/IMG_7865.mp4'
FILES['ENDCARD']='/home/user/vaynah/endcard2.mp4'
DW,DH=720,1280
_fc={}
def SRCFPS(clip):
    if clip not in _fc:
        r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate','-of','csv=p=0',FILES[clip]],capture_output=True,text=True).stdout.strip().splitlines()[0].split(',')[0].split('/')
        _fc[clip]=float(r[0])/float(r[1] if len(r)>1 else 1)
        if _fc[clip]>250: _fc[clip]=60.0
    return _fc[clip]
OUT=os.environ.get('VAY_WORK','/home/user/vay3')+'/prep'; os.makedirs(OUT,exist_ok=True)
DN0='hqdn3d=1.2:1.0:5:4'
# HLG (iPhone HDR) clips are tone-mapped to SDR first (same curve as the DRF template plates.py)
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.4:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
def is_hlg(clip):
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=color_transfer','-of','csv=p=0',FILES[clip]],capture_output=True,text=True).stdout
    return 'b67' in r
def prep(key,clip,a,b,tl=1,stab=False,fps=60,retime=None,sharp=False):
    out=f'{OUT}/{key}.mp4'
    if os.path.exists(out): return out
    tmp=out+'.tmp.mp4'
    DN=(TM if is_hlg(clip) else '')+DN0
    sc=f"scale={DW}:{DH}:force_original_aspect_ratio=increase:flags=lanczos,crop={DW}:{DH}"
    pad=0 if tl>1 else 0.5      # tail padding: renderer maps 1 output frame -> 1 prep frame, never runs short
    pre=['ffmpeg','-nostdin','-v','error','-y','-ss',str(max(a-0.0,0)),'-to',str(b+pad),'-i',FILES[clip]]
    st=''
    if stab:
        trf=f'{OUT}/{key}.trf'
        subprocess.run(pre+['-vf',f'scale=-2:960,vidstabdetect=shakiness=6:accuracy=15:result={trf}','-f','null','-'],check=True)
        st=f",vidstabtransform=input={trf}:smoothing={45 if tl>1 else 20}:zoom=3:optzoom=0:interpol=bicubic"
    if tl>1:
        # short shutter blur from consecutive SOURCE frames, then decimate (crisp hyperlapse, no ghosting)
        vf=f"{DN}{st}{'' if sharp else ',tmix=frames=2'},setpts=(PTS-STARTPTS)/{tl},fps={fps},{sc}"
    elif retime and retime[0]=='const' and SRCFPS(clip)>50 and retime[1]<=0.55:
        # true slow motion from a 60 fps source: take every real frame
        vf=f"{DN}{st},fps=60,setpts=(PTS-STARTPTS)/{retime[1]*2:.5f},minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,{sc}" if abs(retime[1]-0.5)>0.02 else f"{DN}{st},fps=60,setpts=(PTS-STARTPTS)*2,fps={fps},{sc}"
    elif retime and retime[0]=='const':
        # constant speed change: retime then motion-compensated interpolation -> exactly 1 frame per output frame
        sp=retime[1]
        vf=f"{DN}{st},fps=30,setpts=(PTS-STARTPTS)/{sp:.5f},minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,{sc}"
    elif retime and retime[0]=='hi':
        # speed ramp: 120 fps optical-flow master, renderer picks the nearest frame
        vf=f"{DN}{st},fps={60 if SRCFPS(clip)>50 else 30},minterpolate=fps=120:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,{sc}"
    else:
        vf=f"{DN}{st},fps={fps},{sc}"
    subprocess.run(pre+['-vf',vf,'-an','-c:v','libx264','-preset','fast','-crf','11','-pix_fmt','yuv420p',tmp],check=True)
    os.replace(tmp,out); return out
def retime_of(d):
    if d.get('tl'): return None
    if d.get('ramp'): return ('hi',)
    sp=(d['b']-d['a'])/(d['dur']-d.get('hold',0))
    return ('const',sp) if abs(sp-1)>0.02 else None
def key_of(d):
    if d.get('key'): return d['key']
    if d.get('step'): return f"{d['clip']}_{d['a']}_{d['b']}_step{d['dur']}"
    r=retime_of(d); k=f"{d['clip']}_{d['a']}_{d['b']}"
    return k if r is None else k+(f"_c{r[1]:.3f}" if r[0]=='const' else '_hi')
def prep_args(d):
    tl=d.get('tl',1)
    if d.get('step'): tl=(d['b']-d['a'])/d['dur']
    return (key_of(d),d['clip'],d['a'],d['b']),dict(tl=tl,stab=d.get('stab',False),retime=None if d.get('step') else retime_of(d),sharp=bool(d.get('step')))
def prep_d(d):
    a,k=prep_args(d); return prep(*a,**k)
if __name__=='__main__':
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from timeline import S
    from concurrent.futures import ThreadPoolExecutor
    jobs=[d for d in S]
    jobs.sort(key=lambda d:-(d['b']-d['a']))
    def run(d): return prep_d(d)
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex:
        for r in ex.map(run,jobs): print(r,flush=True)
