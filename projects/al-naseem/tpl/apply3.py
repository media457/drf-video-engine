import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
import sys,subprocess,numpy as np
sys.path.insert(0,_HERE+'/../tpl'); import capar3 as capar
src,t0,t1,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
W,H=720,1280; n=int(round((t1-t0)*30))
dec=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(t0),'-i',src,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for i in range(n):
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3)
    enc.stdin.write(capar.frame(fr,t0+i/30,end=float(sys.argv[5]) if len(sys.argv)>5 else None).tobytes())
enc.stdin.close(); enc.wait(); print('done',n)
