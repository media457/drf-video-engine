import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
import sys,glob,os,subprocess,numpy as np,cv2
sys.path.insert(0,_HERE+'/../eng'); from look import *
ROOT=_F
FILES={os.path.basename(x).rsplit('.',1)[0]:x for x in glob.glob(ROOT+'/**/*.*',recursive=True)}
def frame(clip,t):
    vf=f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',FILES[clip],'-frames:v','1','-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(H,W,3)
if __name__=='__main__':
    specs=[('٢٠٢٦١٢٠٦_١٥٢٥٠٧',1,'cold'),('IMG_9688',1,'cold'),('IMG_9725',6,'cold'),('IMG_9742',1,'mid'),('IMG_9738',18,'mid'),('IMG_9739',32,'warm'),('IMG_9710',6.2,'warm'),('٢٠٢٦١٢٠٦_١٥٠٦٣٥',20,'mid')]
    rows=[]
    for c,t,lk in specs:
        a=frame(c,t); b=grade(a,lk,shot_gain(a))
        rows.append(np.concatenate([cv2.resize(a,(270,480)),cv2.resize(b,(270,480))],1))
    top=np.concatenate(rows[:4],1); bot=np.concatenate(rows[4:],1)
    cv2.imwrite('test/grade1.jpg',cv2.cvtColor(np.concatenate([top,bot],0),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,88])
