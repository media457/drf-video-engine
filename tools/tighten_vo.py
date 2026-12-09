import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
import numpy as np, subprocess, sys
src=sys.argv[1]; out=sys.argv[2]
sr=24000
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','f32le','-ac','2','-ar',str(sr),'-'],capture_output=True).stdout
a=np.frombuffer(raw,dtype=np.float32).reshape(-1,2)
sil=[tuple(map(float,l.split())) for l in open(BUILD+'sil.txt')]
CAP=0.38; BREAK={6:1.1,21:1.1}; LEAD=0.4; TAIL=0.6; M=0.04
segs=[]; t=sil[0][1]-M
for i,(s,e) in enumerate(sil[1:],start=2):
    segs.append(a[int(t*sr):int((s+M)*sr)])
    g=BREAK.get(i,CAP)-2*M
    segs.append(np.zeros((max(int(g*sr),0),2),np.float32))
    t=e-M
segs.append(a[int(t*sr):])
y=np.concatenate([np.zeros((int(LEAD*sr),2),np.float32)]+segs)
# trim trailing silence then add tail
env=np.abs(y).max(1); last=np.where(env>0.01)[0][-1]
y=np.concatenate([y[:last+int(0.05*sr)],np.zeros((int(TAIL*sr),2),np.float32)])
p=subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','2','-ar',str(sr),'-i','-','-ar','48000','-c:a','pcm_s24le',out],input=y.tobytes())
print(len(y)/sr)
