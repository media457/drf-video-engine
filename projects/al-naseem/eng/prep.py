import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
# prep.py: make per-shot intermediates (792x1408, 30fps) incl. time-lapse + stabilisation
import subprocess,os,glob,sys,json
ROOT=_F
FILES={os.path.basename(x).rsplit('.',1)[0]:x for x in glob.glob(ROOT+'/**/*.*',recursive=True)}
DW,DH=792,1408
OUT=_W+'/prep'; os.makedirs(OUT,exist_ok=True)
def prep(key,clip,a,b,tl=1,stab=False,xoff=0.5,fps=30):
    out=f'{OUT}/{key}.mp4'
    if os.path.exists(out): return out
    crop=f"scale={DW}:{DH}:force_original_aspect_ratio=increase,crop={DW}:{DH}:(iw-{DW})*{xoff}:(ih-{DH})/2"
    pre=['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-to',str(b),'-i',FILES[clip]]
    if stab:
        trf=f'{OUT}/{key}.trf'
        subprocess.run(pre+['-vf',f'scale=-2:720,vidstabdetect=shakiness=8:accuracy=15:result={trf}','-f','null','-'],check=True)
        st=f",vidstabtransform=input={trf}:smoothing={40 if tl>1 else 20}:zoom=4:optzoom=0:interpol=bicubic"
    else: st=''
    if tl>1:
        # time-lapse: speed up with mild frame blending for motion blur
        k=max(2,min(6,int(tl/4)))
        vf=f"scale=-2:1440{st},setpts=(PTS-STARTPTS)/{tl},tmix=frames={k},fps={fps},{crop}"
    else:
        vf=f"scale=-2:1440{st},fps={fps},{crop}"
    subprocess.run(pre+['-vf',vf,'-an','-c:v','libx264','-preset','fast','-crf','14','-pix_fmt','yuv420p',out],check=True)
    return out
if __name__=='__main__':
    spec=json.loads(sys.argv[1]); print(prep(**spec))
