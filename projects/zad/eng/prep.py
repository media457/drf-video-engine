# prep.py: per-shot 1080x1920 near-lossless intermediates: trim, temporal denoise, time-lapse, stabilisation
import subprocess,os,glob,sys,json
ROOT='/mnt/user-data/uploads/Downloads/بركس-20261209T110546Z-1-001/مشروع زاد البيت'
FILES={}
for x in sorted(glob.glob(ROOT+'/**/*.*',recursive=True)): FILES.setdefault(os.path.basename(x).rsplit('.',1)[0][:12],x)
DW,DH=(540,960) if os.environ.get('PREVIEW') else (1080,1920)
OUT='/home/user/zad'+('/prep_lite' if os.environ.get('PREVIEW') else '/prep'); os.makedirs(OUT,exist_ok=True)
DN='hqdn3d=1.2:1.0:5:4'
def prep(key,clip,a,b,tl=1,stab=False,fps=30,retime=None,mfps=120):
    out=f'{OUT}/{key}.mp4'
    if os.path.exists(out): return out
    tmp=out+'.tmp.mp4'
    sc=f"scale={DW}:{DH}:force_original_aspect_ratio=increase:flags=lanczos,crop={DW}:{DH}"
    pad=0 if tl>1 else (0.12 if (retime and retime[0]=='const' and retime[1]<1.0) else 0.5)      # tail padding: renderer maps 1 output frame -> 1 prep frame, never runs short
    pre=['ffmpeg','-nostdin','-v','error','-y','-ss',str(max(a-0.0,0)),'-to',str(b+pad),'-i',FILES[clip]]
    st=''
    if stab:
        trf=f'{OUT}/{key}.trf'
        subprocess.run(pre+['-vf',f'scale=-2:960,vidstabdetect=shakiness=6:accuracy=15:result={trf}','-f','null','-'],check=True)
        st=f",vidstabtransform=input={trf}:smoothing={45 if tl>1 else 20}:zoom=3:optzoom=0:interpol=bicubic"
    if tl>1:
        # short shutter blur from consecutive SOURCE frames, then decimate (crisp hyperlapse, no ghosting)
        vf=f"{DN}{st},tmix=frames=2,setpts=(PTS-STARTPTS)/{tl},fps={fps},{sc}"
    elif retime and ((retime[0]=='const' and retime[1]<1.0) or retime[0]=='hi'):
        # RIFE v4.6 AI interpolation (fdel approved 2026-12-19): denoised 30 fps source -> exact output frames (const) or a 120 fps master (ramp)
        from rife import rife_retime
        vf=f"{DN}{st},fps=30,{sc}"
        if retime[0]=='const': rife_retime(pre,vf,1/retime[1],fps,tmp)
        else: rife_retime(pre,vf,mfps/30,mfps,tmp)
        os.replace(tmp,out); return out
    elif retime and retime[0]=='const':
        # constant speed change: retime then motion-compensated interpolation -> exactly 1 frame per output frame
        sp=retime[1]
        vf=f"{DN}{st},fps=30,setpts=(PTS-STARTPTS)/{sp:.5f},minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,{sc}"
    elif retime and retime[0]=='hi':
        # speed ramp: 120 fps optical-flow master, renderer picks the nearest frame
        vf=(f"{DN}{st},fps=30,minterpolate=fps={mfps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,{sc}" if mfps>30 else f"{DN}{st},fps=30,{sc}")
    else:
        vf=f"{DN}{st},fps={fps},{sc}"
    subprocess.run(pre+['-vf',vf,'-an','-c:v','libx264','-preset','fast','-crf','11','-pix_fmt','yuv420p',tmp],check=True)
    os.replace(tmp,out); return out
def retime_of(d):
    if d.get('tl') or d.get('tmap'): return None
    if d.get('ramp'): return ('hi',)
    sp=(d['b']-d['a'])/d['dur']
    return ('const',sp) if abs(sp-1)>0.02 else None
def key_of(d):
    if d.get('key'): return d['key']
    r=retime_of(d); k=f"{d['clip']}_{d['a']}_{d['b']}"
    return k if r is None else k+(f"_c{r[1]:.3f}" if r[0]=='const' else ('_hi' if d.get('mfps',120)==120 else f"_m{d['mfps']}"))
if __name__=='__main__':
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from timeline import S
    from concurrent.futures import ThreadPoolExecutor
    jobs=[d for d in S]
    jobs.sort(key=lambda d:-(d['b']-d['a']))
    def run(d): return prep(key_of(d),d['clip'],d['a'],d['b'],tl=d.get('tl',1),stab=d.get('stab',False),retime=retime_of(d),mfps=d.get('mfps',120))
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex:
        for r in ex.map(run,jobs): print(r,flush=True)
