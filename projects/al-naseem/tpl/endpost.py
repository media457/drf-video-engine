import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
import sys,subprocess,numpy as np; sys.path.insert(0,_HERE+'/../tpl'); import capar3 as C
dec=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i','/tmp/drf-build/mo/end_v2.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','/tmp/end_final.mp4'],stdin=subprocess.PIPE)
i=0
while True:
    b=dec.stdout.read(720*1280*3)
    if len(b)<720*1280*3: break
    fr=np.frombuffer(b,np.uint8).reshape(1280,720,3).astype(np.float32); t=i/30
    if t<1.2: fr=C.progress(fr,C.PROG_END+t,fade=1-C.eo(t/1.0))
    enc.stdin.write(fr.astype(np.uint8).tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('end frames',i)
