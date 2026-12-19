import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cap
src,t0,t1,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
W,H=1080,1920; n=int(round((t1-t0)*30))
dec=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',f'{t0:.4f}','-i',src,'-frames:v',str(n),'-vf','scale=1080:1920:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf',os.environ.get('OUT_VF','scale=540:960:flags=area'),'-c:v','libx264','-crf','11','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for i in range(n):
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3)
    enc.stdin.write(cap.frame(fr,t0+i/30,end=cap.END).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('done',n)
