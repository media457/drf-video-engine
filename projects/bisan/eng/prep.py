# prep.py: per-shot 1080x1920 near-lossless intermediates: trim, temporal denoise, time-lapse, stabilisation
import subprocess,os,glob,sys,json
ROOT=os.environ.get('BISAN_FOOTAGE','/mnt/user-data/uploads/Downloads/بركس-20261209T110546Z-1-001/مخيم بيسان')
FILES={}
for x in sorted(glob.glob(ROOT+'/**/*.*',recursive=True)): FILES.setdefault(os.path.basename(x).rsplit('.',1)[0],x)
DW,DH=1080,1920
OUT=os.environ.get('BISAN_WORK','/home/user/bisan')+'/prep'; os.makedirs(OUT,exist_ok=True)
DN='hqdn3d=1.2:1.0:5:4'
def prep(key,clip,a,b,tl=1,stab=False,fps=30):
    out=f'{OUT}/{key}.mp4'
    if os.path.exists(out): return out
    tmp=out+'.tmp.mp4'
    sc=f"scale={DW}:{DH}:force_original_aspect_ratio=increase:flags=lanczos,crop={DW}:{DH}"
    pre=['ffmpeg','-nostdin','-v','error','-y','-ss',str(max(a-0.0,0)),'-to',str(b),'-i',FILES[clip]]
    st=''
    if stab:
        trf=f'{OUT}/{key}.trf'
        subprocess.run(pre+['-vf',f'scale=-2:960,vidstabdetect=shakiness=6:accuracy=15:result={trf}','-f','null','-'],check=True)
        st=f",vidstabtransform=input={trf}:smoothing={45 if tl>1 else 20}:zoom=3:optzoom=0:interpol=bicubic"
    if tl>1:
        # short shutter blur from consecutive SOURCE frames, then decimate (crisp hyperlapse, no ghosting)
        vf=f"{DN}{st},tmix=frames=2,setpts=(PTS-STARTPTS)/{tl},fps={fps},{sc}"
    else:
        vf=f"{DN}{st},fps={fps},{sc}"
    subprocess.run(pre+['-vf',vf,'-an','-c:v','libx264','-preset','fast','-crf','11','-pix_fmt','yuv420p',tmp],check=True)
    os.replace(tmp,out); return out
def key_of(d): return d.get('key') or f"{d['clip']}_{d['a']}_{d['b']}"
if __name__=='__main__':
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from timeline import S
    from concurrent.futures import ThreadPoolExecutor
    jobs=[d for d in S]
    jobs.sort(key=lambda d:-(d['b']-d['a']))
    def run(d): return prep(key_of(d),d['clip'],d['a'],d['b'],tl=d.get('tl',1),stab=d.get('stab',False))
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex:
        for r in ex.map(run,jobs): print(r,flush=True)
