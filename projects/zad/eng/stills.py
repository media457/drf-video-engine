import sys,os,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from timeline import S,overlay
from render import Shot,W,H,FPS
ts=[float(x) for x in sys.argv[2:]]; out=sys.argv[1]
for a_,b_ in zip(S,S[1:]): a_['tout']=b_.get('tin',{}).get('dur',0)
ims=[]
for t in ts:
    sh=[Shot(d) for d in S if d['start']<=t<d['start']+d['dur']][-1]; sh.load()
    fr=overlay(sh.frame(t-sh.d['start'],int(t*FPS)),t); sh.close()
    im=cv2.cvtColor(np.clip(fr,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR); im=cv2.resize(im,(270,480))
    cv2.putText(im,f'{t:.2f}',(5,20),0,0.6,(0,255,255),2); ims.append(im)
while len(ims)%6: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)]))
