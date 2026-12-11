# end card: progress-line closing pulse over the first 1.2s, then final end card file
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cap
WK=os.environ.get('BISAN_WORK','/home/user/bisan')
W,H=1080,1920
dec=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',WK+'/mo/end.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','11','-preset','fast','-pix_fmt','yuv420p',WK+'/out/end_final.mp4'],stdin=subprocess.PIPE)
i=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32); t=i/30
    if t<1.2: fr=cap.progress(fr,cap.PROG_END+t,fade=1-cap.eo(t/1.0))
    enc.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('end frames',i)
